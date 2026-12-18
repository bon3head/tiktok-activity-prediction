#!/usr/bin/env python3
"""
Independent ML model-asset and DEX/SO census for TikTok Android v47.9.3 XAPK.
Streaming sequential zip inspection; verifies SHA-256 pin before proceeding.
"""

import hashlib
import io
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import zipfile

XAPK_PATH = "/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk"
EXPECTED_SHA256 = "36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48"
OUT_JSON = "/home/hatch/workspace/tiktok-har-re/findings/hydrogen/census_output.json"

CANDIDATE_EXTS = (".model", ".tflite", ".onnx", ".bin", ".param", ".pt", ".pth", ".bytenn", ".rtttl", ".epmock")
EXTRA_NON_ML_CANDIDATES = {
    "assets/MetadataProto_default",
    "assets/na.czl",
    "assets/nd",
    "assets/ph_index",
    "assets/ph_raw",
    "assets/duet_default_layout.zip",
    "assets/reshape.zip",
    "assets/smooth.zip",
    "assets/ttlive_composer.zip",
    "assets/ttlive_smooth_local.zip",
}


def verify_pin(path: str, expected: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(4 * 1024 * 1024):
            h.update(chunk)
    actual = h.hexdigest()
    if actual != expected:
        raise SystemExit(f"PIN MISMATCH: expected {expected}, got {actual}")
    return actual


def iter_dex_strings(data: bytes):
    if data[:4] != b"dex\n":
        return
    str_sz, str_off = struct.unpack_from("<II", data, 56)
    for i in range(str_sz):
        soff, = struct.unpack_from("<I", data, str_off + i * 4)
        p = soff
        while data[p] & 0x80:
            p += 1
        p += 1
        end = data.find(b"\x00", p)
        if end != -1:
            yield data[p:end].decode("utf-8", "replace")


def classify_asset(apk: str, path: str, magic: bytes) -> tuple[str, str]:
    low = path.lower()
    if low == "assets/model/ttfacemodel/tt_face_v11.1.model":
        return "face/vision", "Bundled ByteDance EffectSDK face detection/landmark model (header: tt_fsnew_v2.1)"
    if low == "assets/model/ttfaceattrmodel/tt_face_attribute_age_v2.0.model":
        return "face/vision", "Bundled ByteDance EffectSDK face age-attribute model (header: tt_face_attribute_age_v2)"
    if low.startswith("assets/microblink/blinkcard/model_") and low.endswith(".rtttl"):
        return "face/vision", "Microblink BlinkCard OCR/detection/liveness neural model (obfuscated .rtttl extension; referenced by sha256 in libBlinkCard.so)"
    if low == "debugprobeskt.bin":
        return "non-ML blob", "Java classfile (0xCAFEBABE): kotlin/coroutines/jvm/internal/DebugProbesKt"
    if low == "assets/ep_plugin_mock.epmock":
        return "non-ML blob", "2,621,440-byte (2.5 MiB) mock/padding asset in df_camera_biz; zero references in DEX or native .so symbol/string tables"
    if low == "assets/metadataproto_default":
        return "non-ML blob", "Java serialized object (0xACED0005): libphonenumber metadata"
    if low in ("assets/ph_index", "assets/ph_raw"):
        return "non-ML blob", "Zstd-compressed libphonenumber PhoneNumberMetadataProto index/table"
    if low == "assets/nd":
        return "non-ML blob", "32-bit x86 ELF shared object (0x7F454C46)"
    if low == "assets/na.czl":
        return "non-ML blob", "XOR-encoded path/string table (anti-tamper/environment probe)"
    if low.endswith(".zip"):
        return "non-ML blob", "Effect/shader bundle archive (GLSL/Lua/JSON configs; reshape.zip algorithmConfig.json only references external alg_model names tt_face, tt_face_extra)"
    return "non-ML blob", f"Unclassified non-model asset (magic={magic[:8].hex()})"


def main():
    actual_sha = verify_pin(XAPK_PATH, EXPECTED_SHA256)
    print(f"PIN OK: {actual_sha}")

    assets_found = []
    sha_seen = {}
    splits_scanned = 0

    re_bytenn = re.compile(r"bytenn", re.I)
    re_model_ext = re.compile(r"([A-Za-z0-9_./-]+\.(?:model|tflite|onnx|param|pt|pth|bytenn))", re.I)
    re_ml_class = re.compile(r"^L(com/ss/android/ugc/aweme/ml/|com/ss/bytenn/|com/tiktok/android/bytenn/|com/google/ai/edge/litert/|com/ss/android/ugc/aweme/tars/)")

    bytenn_dex_strings = set()
    dex_model_refs = set()
    ml_classes = set()
    so_model_strings = {}
    har_evidence_strings = set()

    so_scan_targets = {
        "lib/arm64-v8a/libbytenn.so",
        "lib/arm64-v8a/libbytennwrapper.so",
        "lib/arm64-v8a/libbytennllm.so",
        "lib/arm64-v8a/libbytennllm-jni.so",
        "lib/arm64-v8a/libLiteRt.so",
        "lib/arm64-v8a/libeffect_plugin.so",
        "lib/arm64-v8a/libttvesdk_plugin.so",
        "lib/arm64-v8a/liblyrax.so",
        "lib/arm64-v8a/libBlinkCard.so",
        "lib/arm64-v8a/libAndroidPitayaCore.so",
    }

    with zipfile.ZipFile(XAPK_PATH, "r") as xz:
        for info in xz.infolist():
            apk_name = info.filename
            if not apk_name.endswith(".apk"):
                continue
            splits_scanned += 1
            with tempfile.NamedTemporaryFile(suffix=".apk") as tmp:
                with xz.open(info, "r") as src:
                    shutil.copyfileobj(src, tmp, 1024 * 1024)
                tmp.flush()
                with zipfile.ZipFile(tmp.name, "r") as az:
                    for ai in az.infolist():
                        fn = ai.filename
                        low = fn.lower()

                        # 1. Asset census
                        is_cand = low.endswith(CANDIDATE_EXTS) or fn in EXTRA_NON_ML_CANDIDATES or "bytenn" in low
                        if is_cand and not low.endswith(".so"):
                            h = hashlib.sha256()
                            head = b""
                            with az.open(ai, "r") as af:
                                while chunk := af.read(65536):
                                    if not head:
                                        head = chunk[:64]
                                    h.update(chunk)
                            fsha = h.hexdigest()
                            cat, reason = classify_asset(apk_name, fn, head)
                            dedupe_of = sha_seen.get(fsha)
                            if dedupe_of is None:
                                sha_seen[fsha] = f"{apk_name}::{fn}"
                            assets_found.append({
                                "name": os.path.basename(fn),
                                "split": apk_name,
                                "path": fn,
                                "size": ai.file_size,
                                "sha256": fsha,
                                "dedupe_of": dedupe_of,
                                "category": cat,
                                "reason": reason,
                            })

                        # 2. Inner zip inspection for hidden model files
                        if low.endswith(".zip") and low.startswith("assets/"):
                            zdata = az.read(ai)
                            try:
                                with zipfile.ZipFile(io.BytesIO(zdata), "r") as iz:
                                    for zi in iz.infolist():
                                        if zi.filename.lower().endswith(CANDIDATE_EXTS):
                                            ih = hashlib.sha256(iz.read(zi)).hexdigest()
                                            assets_found.append({
                                                "name": os.path.basename(zi.filename),
                                                "split": apk_name,
                                                "path": f"{fn}::{zi.filename}",
                                                "size": zi.file_size,
                                                "sha256": ih,
                                                "dedupe_of": sha_seen.get(ih),
                                                "category": "other",
                                                "reason": "Inner zip candidate",
                                            })
                            except zipfile.BadZipFile:
                                pass
                            del zdata

                        # 3. DEX scan (skip duplicate armeabi_v7a libdex_*.so)
                        if "armeabi_v7a" not in apk_name:
                            dex_list = []
                            if low.endswith(".dex"):
                                dex_list.append((fn, az.read(ai)))
                            elif low.endswith(".so") and "libdex_" in low:
                                sb = az.read(ai)
                                if sb[:2] == b"PK":
                                    with zipfile.ZipFile(io.BytesIO(sb), "r") as dz:
                                        for di in dz.infolist():
                                            if di.filename.endswith(".dex"):
                                                dex_list.append((f"{fn}::{di.filename}", dz.read(di)))
                                del sb
                            for dlabel, dbytes in dex_list:
                                for s in iter_dex_strings(dbytes):
                                    if re_ml_class.match(s) and "$" not in s:
                                        ml_classes.add(s)
                                    if re_bytenn.search(s) and len(s) < 200:
                                        bytenn_dex_strings.add(f"{apk_name}::{dlabel} | {s}")
                                    if any(k in s for k in ("lie_down_percent", "by_car_percent", "static_percent", "walking_percent", "cur_har_last_result", "SmartHAR", "HARService", "LiveHar", "har_service_android", "har_lie_bias", "DetectedActivity")):
                                        if len(s) < 160:
                                            har_evidence_strings.add(f"{apk_name}::{dlabel} | {s}")
                                    for m in re_model_ext.findall(s):
                                        if not m.startswith(("http", "www.", "androidx.", "com.", "org.", "java.", "kotlin.")) and len(m) < 120:
                                            dex_model_refs.add(f"{apk_name}::{dlabel} | {m}")
                                del dbytes

                        # 4. Native .so model-name string scan
                        if fn in so_scan_targets:
                            sb = az.read(ai)
                            mods = sorted(set(
                                m.decode("utf-8", "replace")
                                for m in re.findall(rb"[A-Za-z0-9_./-]{3,100}\.(?:model|tflite|onnx|bytenn|param|pt|pth)", sb)
                            ))
                            mods = [m for m in mods if not m.startswith(("ro.", "persist.", "debug."))]
                            so_model_strings[f"{apk_name}::{fn}"] = mods
                            del sb

    ml_models = [a for a in assets_found if a["category"] != "non-ML blob"]
    non_ml = [a for a in assets_found if a["category"] == "non-ML blob"]
    summary = {
        "xapk_path": XAPK_PATH,
        "xapk_sha256": actual_sha,
        "splits_scanned": splits_scanned,
        "total_assets_censused": len(assets_found),
        "bundled_ml_model_count": len(ml_models),
        "bundled_ml_model_unique_sha256": len({a["sha256"] for a in ml_models}),
        "bundled_non_ml_blob_count": len(non_ml),
        "dex_ml_class_count": len(ml_classes),
        "dex_bytenn_string_count": len(bytenn_dex_strings),
        "dex_model_ext_string_count": len(dex_model_refs),
        "so_model_string_counts": {k: len(v) for k, v in so_model_strings.items()},
    }

    out = {
        "summary": summary,
        "assets": assets_found,
        "bytenn_dex_strings": sorted(bytenn_dex_strings),
        "dex_model_refs": sorted(dex_model_refs),
        "har_evidence_strings": sorted(har_evidence_strings),
        "so_model_strings": so_model_strings,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

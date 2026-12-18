#!/usr/bin/env python3
"""Streaming anchor census for TikTok XAPK. Static only.
Searches every split APK entry: dex (raw + string-table neighbors),
native libs and assets (raw ASCII + UTF-16LE). Inventories model assets.
Usage: census.py <xapk> <out.json>
"""
import zipfile, io, json, sys, struct, hashlib, bisect, re

ANCHORS = ["lie_down_percent","walking_percent","static_percent","by_car_percent",
 "har_predict","real_time_client_info","play_time_predict","ActivityPrediction",
 "HandednessPrediction","enhance_drowsy","drowsy","lost_focus","live_pull",
 "rec_skip","rec_finish","rec_like","rec_follow","raw_keyword",
 "predicted_age_group","bytenn","ByteNN","har_","activity_predict",
 "emergency_batch","next_open","doze","sleep_detect"]
MODEL_EXT = (".model",".tflite",".onnx",".param",".bin",".pt",".pth",".mlmodel",".nb",".mnn",".tnnmodel")

def uleb(b, off):
    r = s = 0
    while True:
        x = b[off]; off += 1; r |= (x & 0x7f) << s
        if not x & 0x80: return r, off
        s += 7

def dex_string(b, data_off):
    try:
        ln, p = uleb(b, data_off)
        end = b.find(b"\x00", p, p + ln * 3 + 8)
        return b[p:end if end > 0 else p + ln].decode("utf-8", "replace")
    except Exception:
        return "<decode-error>"

def dex_neighbors(b, hit_off, ctx=10):
    if len(b) < 0x70 or b[:4] != b"dex\n":
        return None
    sids_size, sids_off = struct.unpack_from("<II", b, 0x38)
    offs = list(struct.unpack_from("<%dI" % sids_size, b, sids_off))
    # string data offsets are not sorted by value; build sorted map once per call is heavy.
    # Instead find id whose data range contains hit: nearest data_off <= hit_off.
    pairs = sorted((o, i) for i, o in enumerate(offs))
    keys = [p[0] for p in pairs]
    j = bisect.bisect_right(keys, hit_off) - 1
    if j < 0: return None
    sid = pairs[j][1]
    lo, hi = max(0, sid - ctx), min(sids_size, sid + ctx + 1)
    return {"string_id": sid, "string_ids_total": sids_size,
            "hit_string": dex_string(b, offs[sid]),
            "neighbors": [dex_string(b, offs[i]) for i in range(lo, hi)]}

def main():
    xapk, out = sys.argv[1], sys.argv[2]
    res = {"anchors": {a: [] for a in ANCHORS}, "model_assets": [],
           "splits": [], "dex_count": 0, "so_count": 0, "entries_scanned": 0,
           "bytes_scanned": 0, "utf16_hits": []}
    z = zipfile.ZipFile(xapk)
    for info in z.infolist():
        if not info.filename.endswith(".apk"):
            continue
        split_bytes = z.read(info.filename)
        res["splits"].append({"name": info.filename, "size": len(split_bytes),
                              "sha256": hashlib.sha256(split_bytes).hexdigest()})
        try:
            inner = zipfile.ZipFile(io.BytesIO(split_bytes))
        except zipfile.BadZipFile:
            continue
        for e in inner.infolist():
            name = e.filename
            low = name.lower()
            if low.endswith(MODEL_EXT) or "model" in low and not low.endswith((".png",".jpg",".json",".xml")):
                res["model_assets"].append({"split": info.filename, "path": name,
                                            "size": e.file_size})
            if not (low.endswith(".dex") or low.endswith(".so") or "/assets/" in low):
                continue
            if e.file_size > 160_000_000:
                continue
            data = inner.read(name)
            res["entries_scanned"] += 1
            res["bytes_scanned"] += len(data)
            if low.endswith(".dex"): res["dex_count"] += 1
            if low.endswith(".so"): res["so_count"] += 1
            for a in ANCHORS:
                ab = a.encode()
                start = 0; count = 0
                while True:
                    i = data.find(ab, start)
                    if i < 0: break
                    count += 1
                    if count <= 3:  # keep first 3 locations per anchor per entry
                        rec = {"split": info.filename, "entry": name, "offset": i}
                        if low.endswith(".dex"):
                            nb = dex_neighbors(data, i)
                            if nb: rec.update(nb)
                        res["anchors"][a].append(rec)
                    start = i + 1
                if count > 3:
                    res["anchors"][a].append({"split": info.filename, "entry": name,
                                              "extra_occurrences": count - 3})
                # UTF-16LE twin search only for key anchors
                if a in ("lie_down_percent","har_predict","real_time_client_info","raw_keyword"):
                    u = a.encode("utf-16-le")
                    i = data.find(u)
                    if i >= 0:
                        res["utf16_hits"].append({"anchor": a, "split": info.filename,
                                                  "entry": name, "offset": i})
            del data
        del split_bytes
    # dedupe model assets by path+size for census; keep raw list too
    seen = {}
    for m in res["model_assets"]:
        seen.setdefault((m["path"], m["size"]), []).append(m["split"])
    res["model_assets_deduped"] = [{"path": k[0], "size": k[1], "splits": v}
                                   for k, v in sorted(seen.items())]
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print("splits", len(res["splits"]), "dex", res["dex_count"], "so", res["so_count"],
          "entries", res["entries_scanned"], "bytes", res["bytes_scanned"])
    for a in ANCHORS:
        print(a, len(res["anchors"][a]))
    print("model_assets raw", len(res["model_assets"]), "deduped", len(res["model_assets_deduped"]))
    print("utf16_hits", len(res["utf16_hits"]))

if __name__ == "__main__":
    main()

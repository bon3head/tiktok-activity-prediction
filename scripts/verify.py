#!/usr/bin/env python3
"""Verify the headline claims against a TikTok Android 47.9.3 XAPK.

Usage: python3 verify.py /path/to/tiktok-47-9-3.xapk

Checks, in order:
1. XAPK sha256 matches the pinned hash from the Uptodown listing.
2. Base APK contains classes4.dex; its sha256 is printed.
3. Exact identifiers exist in the classes4.dex string table, at the
   recorded string indices where known.
4. enhance_drowsy exists in classes6.dex.
No code from the APK is executed. Stdlib only.
"""
import hashlib, io, struct, sys, zipfile

PINNED_XAPK_SHA256 = "36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48"

# identifier -> expected string-table index in classes4.dex (None = presence only)
CLASSES4 = {
    "lie_down_percent": 54532,
    "walking_percent": None,
    "static_percent": None,
    "by_car_percent": None,
    "har_predict": 51236,
    "enable_har_predict": None,
    "real_time_client_info_v2": None,
    "play_time_predict": None,
    "ohr_predict": None,
    "app_ads_detect_rsp": None,
    "detect_status_bitmap_part1": None,
    "install_status_bitmap_part1": None,
    "smart_har_ml": 64842,
    "Lcom/ss/android/ugc/aweme/ml/impl/har/SmartHARServiceImpl;": 31192,
}
# (apk, dex) -> identifier -> string index
EXTRA = {
    ("com.zhiliaoapp.musically.apk", "classes5.dex"): {"har_service_android": 57617},
    ("com.zhiliaoapp.musically.apk", "classes14.dex"): {"kairos_casper_next_open_predict": 58861},
    ("com.zhiliaoapp.musically.apk", "classes7.dex"): {"enable_pitaya_lost_focus": 46692},
    ("df_a_dex.apk", "classes24.dex"): {"lost_focus": 46154},
    ("df_a_dex.apk", "classes6.dex"): {"raw_keyword": 48424},
}
CLASSES6 = {"enhance_drowsy": None, "enhance_drowsy_confirm_count": None}

def dex_strings(data: bytes):
    """Parse a dex string table. Returns list of strings by index."""
    assert data[:4] == b"dex\n", "not a dex file"
    string_ids_size, string_ids_off = struct.unpack_from("<II", data, 0x38)
    out = []
    for i in range(string_ids_size):
        (off,) = struct.unpack_from("<I", data, string_ids_off + 4 * i)
        # uleb128 utf16 length, then MUTF-8 bytes, NUL terminated
        pos = off
        while data[pos] & 0x80:
            pos += 1
        pos += 1
        end = data.index(b"\x00", pos)
        out.append(data[pos:end].decode("utf-8", "replace"))
    return out

def main(path):
    blob = open(path, "rb").read()
    digest = hashlib.sha256(blob).hexdigest()
    print(f"XAPK sha256: {digest}")
    print("PIN MATCH" if digest == PINNED_XAPK_SHA256 else "PIN MISMATCH (different build; indices may differ)")

    xapk = zipfile.ZipFile(io.BytesIO(blob))
    base = zipfile.ZipFile(io.BytesIO(xapk.read("com.zhiliaoapp.musically.apk")))

    failures = 0
    checks = [(base, "com.zhiliaoapp.musically.apk", "classes4.dex", CLASSES4),
              (base, "com.zhiliaoapp.musically.apk", "classes6.dex", CLASSES6)]
    for (apk, dex_name), expected in EXTRA.items():
        checks.append((zipfile.ZipFile(io.BytesIO(xapk.read(apk))), apk, dex_name, expected))
    for archive, apk, dex_name, expected in checks:
        data = archive.read(dex_name)
        print(f"\n{apk}!{dex_name}: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()}")
        strings = dex_strings(data)
        print(f"string table: {len(strings)} entries")
        index = {s: i for i, s in enumerate(strings)}
        for ident, want_idx in expected.items():
            got = index.get(ident)
            if got is None:
                print(f"  FAIL  {ident}: not found"); failures += 1
            elif want_idx is not None and got != want_idx:
                print(f"  FAIL  {ident}: index {got}, expected {want_idx}"); failures += 1
            else:
                print(f"  PASS  {ident}: string index {got}")
    print(f"\n{'ALL CHECKS PASS' if failures == 0 else str(failures) + ' FAILURES'}")
    return 1 if failures else 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1]))

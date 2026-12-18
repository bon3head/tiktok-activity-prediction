#!/usr/bin/env python3
"""Dex type-descriptor + keyword string census for selected splits.
Usage: dex_types.py <xapk> <out.json> [split-substring ...]
"""
import zipfile, io, json, sys, struct, re

KEY = re.compile(r'(?i)(har|drowsy|pitaya|kairos|activity|predict|bytenn|lie_down|walking_percent|sleep|lost_?focus|handedness|real_time_client|play_time)')
STRKEY = re.compile(r'(?i)(\.model\b|model_name|model_id|bytenn|har_predict|enable_har|drowsy|next_open|lost_focus|raw_keyword|rec_skip|rec_finish|predicted_age)')

def uleb(b, off):
    r = s = 0
    while True:
        x = b[off]; off += 1; r |= (x & 0x7f) << s
        if not x & 0x80: return r, off
        s += 7

def dex_strings(b):
    n, off = struct.unpack_from("<II", b, 0x38)
    offs = struct.unpack_from("<%dI" % n, b, off)
    out = []
    for o in offs:
        ln, p = uleb(b, o)
        end = b.find(b"\x00", p, p + ln * 3 + 8)
        out.append(b[p:end if end > 0 else p + ln].decode("utf-8", "replace"))
    return out

def dex_types(b, strings):
    n, off = struct.unpack_from("<II", b, 0x40)
    idx = struct.unpack_from("<%dI" % n, b, off)
    return [strings[i] for i in idx if i < len(strings)]

def main():
    xapk, out = sys.argv[1], sys.argv[2]
    want = sys.argv[3:] or ["com.zhiliaoapp.musically.apk", "df_a_dex.apk"]
    res = {"types": [], "strings": [], "dex_scanned": []}
    z = zipfile.ZipFile(xapk)
    for info in z.infolist():
        if info.filename not in want:
            continue
        inner = zipfile.ZipFile(io.BytesIO(z.read(info.filename)))
        for e in inner.infolist():
            if not e.filename.endswith(".dex"):
                continue
            data = inner.read(e.filename)
            strings = dex_strings(data)
            types = dex_types(data, strings)
            res["dex_scanned"].append({"split": info.filename, "dex": e.filename,
                                       "strings": len(strings), "types": len(types)})
            for t in types:
                if KEY.search(t):
                    res["types"].append({"split": info.filename, "dex": e.filename, "type": t})
            for s in strings:
                if STRKEY.search(s) and len(s) < 220:
                    res["strings"].append({"split": info.filename, "dex": e.filename, "string": s})
            del data, strings, types
    # dedupe
    res["types"] = sorted({(t["type"], t["dex"]): t for t in res["types"]}.values(),
                          key=lambda t: t["type"])
    res["strings"] = sorted({(s["string"], s["dex"]): s for s in res["strings"]}.values(),
                            key=lambda s: s["string"])
    json.dump(res, open(out, "w"), indent=1)
    print("dex", len(res["dex_scanned"]), "types matched", len(res["types"]),
          "strings matched", len(res["strings"]))

if __name__ == "__main__":
    main()

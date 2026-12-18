#!/usr/bin/env python3
"""Lane3 obscured-info census: streaming, sequential, static only.
Outer XAPK -> inner split APKs (one in RAM at a time) -> entries streamed.
Outputs census.json next to this script; prints condensed summary."""
import zipfile, io, math, json, re, hashlib, os, collections, struct, sys

XAPK="/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"census.json")
ANCHORS=[b"SmartHAR",b"IByteNNSpi",b"bytenn",b"ByteNN",b"drowsy",b"Drowsy",
         b"lie_down",b"lie-down",b"lying",b"ml/impl/har",b"ByteAIDT",b"idle_detect",b"IdleDetect"]

def magic(b):
    if b.startswith(b"\x7fELF"): return "ELF"
    if b.startswith(b"PK\x03\x04") or b.startswith(b"PK\x05\x06") or b.startswith(b"PK\x07\x08"): return "ZIP"
    if b.startswith(b"dex\n"): return "DEX"
    if b.startswith(b"\x89PNG"): return "PNG"
    if b.startswith(b"\xff\xd8\xff"): return "JPEG"
    if b.startswith((b"GIF87a",b"GIF89a")): return "GIF"
    if b[:4]==b"RIFF" and b[8:12]==b"WEBP": return "WEBP"
    if b.startswith(b"\x00\x01\x00\x00") or b.startswith(b"true") or b.startswith(b"ttcf"): return "TTF/TTC"
    if b.startswith(b"OTTO"): return "OTF"
    if b.startswith(b"wOFF"): return "WOFF"
    if b.startswith(b"wOF2"): return "WOFF2"
    if b.startswith(b"\x1f\x8b"): return "GZIP"
    if b.startswith(b"BZh"): return "BZIP2"
    if b.startswith(b"\xfd7zXZ"): return "XZ"
    if b.startswith(b"7z\xbc\xaf"): return "7Z"
    if b.startswith(b"\x28\xb5\x2f\xfd"): return "ZSTD"
    if b.startswith(b"OggS"): return "OGG"
    if b[4:8]==b"ftyp": return "MP4-family"
    if b.startswith(b"ID3") or b.startswith(b"\xff\xfb"): return "MP3"
    if b.startswith(b"SQLite format 3"): return "SQLite"
    if b.startswith(b"\xca\xfe\xba\xbe"): return "CLASS/JAR-magic"
    s=b.lstrip(b"\xef\xbb\xbf \t\r\n")
    if s[:1] in (b"{",b"["): return "JSON-like"
    if s[:1]==b"<": return "XML/HTML-like"
    # text heuristic on head
    if b and all(9<=c<=13 or 32<=c<127 for c in b[:256]): return "TEXT"
    return "UNKNOWN/binary"

EXPECTED={".so":"ELF",".dex":"DEX",".png":"PNG",".jpg":"JPEG",".jpeg":"JPEG",".gif":"GIF",
 ".webp":"WEBP",".ttf":"TTF/TTC",".otf":"OTF",".woff":"WOFF",".woff2":"WOFF2",
 ".zip":"ZIP",".jar":"ZIP",".apk":"ZIP",".gz":"GZIP",".json":"JSON-like",
 ".mp4":"MP4-family",".mp3":"MP3",".ogg":"OGG",".db":"SQLite",".sqlite":"SQLite"}

def entropy_stream(f):
    counts=[0]*256; total=0; head=b""
    while True:
        chunk=f.read(1<<20)
        if not chunk: break
        if len(head)<64: head+=chunk[:64-len(head)]
        total+=len(chunk)
        for c in chunk: counts[c]+=1
    if total==0: return 0.0,head,total
    e=-sum((n/total)*math.log2(n/total) for n in counts if n)
    return e,head,total

def main():
    h=hashlib.sha256()
    with open(XAPK,"rb") as fh:
        for chunk in iter(lambda:fh.read(1<<20),b""): h.update(chunk)
    pin=h.hexdigest(); print("sha256",pin)
    assert pin=="36d59cd3010df0eb76f85dc901ba0b08a230addd2354889f97088c9ec5349c48","PIN MISMATCH"

    res={"pin":pin,"outer_apks":0,"inner_entries":0,"inner_bytes":0,
         "ext_counts":collections.Counter(),"magic_by_ext":collections.Counter(),
         "disguised":[],"asset_entropy_flags":[],"asset_entropy_hist":collections.Counter(),
         "assets_total":0,"assets_bytes":0,"config_assets":[],"dex_anchors":[],
         "so_total":0,"so_not_elf":[],"noext_assets":[],"double_ext":[]}
    outer=zipfile.ZipFile(XAPK)
    for oinfo in outer.infolist():
        res["outer_apks"]+=1
        data=outer.read(oinfo.filename)  # one split APK in RAM, sequential
        try: inner=zipfile.ZipFile(io.BytesIO(data))
        except Exception as e:
            res["disguised"].append({"apk":oinfo.filename,"entry":"<whole>","note":f"not-zip:{e}"}); continue
        for info in inner.infolist():
            name=info.filename
            if name.endswith("/"): continue
            res["inner_entries"]+=1; res["inner_bytes"]+=info.file_size
            base=name.rsplit("/",1)[-1]
            ext="."+base.rsplit(".",1)[-1].lower() if "." in base else "(none)"
            res["ext_counts"][ext]+=1
            if base.count(".")>=2 and re.search(r"\.(so|dex|zip|json|png)\.",base.lower()):
                res["double_ext"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size})
            is_asset=name.startswith("assets/")
            # read head (and full stream for assets for entropy)
            with inner.open(info) as f:
                if is_asset:
                    e,head,total=entropy_stream(f)
                    res["assets_total"]+=1; res["assets_bytes"]+=total
                    bucket=f"{int(e*2)/2:.1f}-{int(e*2)/2+0.5:.1f}"
                    res["asset_entropy_hist"][bucket]+=1
                    if total>=1024 and e>=7.5:
                        res["asset_entropy_flags"].append({"apk":oinfo.filename,"entry":name,
                            "size":total,"entropy":round(e,4),"magic":magic(head),"head_hex":head[:16].hex()})
                else:
                    head=f.read(64)
            m=magic(head)
            res["magic_by_ext"][f"{ext}|{m}"]+=1
            exp=EXPECTED.get(ext)
            lie=False; why=""
            if exp and m!=exp:
                # .json minified/binary json, .png nine-patch still PNG; xml binary AXML is legit
                lie=True; why=f"ext expects {exp}, magic {m}"
            if m in ("ZIP","DEX","ELF") and ext not in (".zip",".jar",".apk",".dex",".so"):
                lie=True; why=f"magic {m} under ext {ext}"
            if ext==".so":
                res["so_total"]+=1
                if m!="ELF":
                    res["so_not_elf"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size,"magic":m,"head_hex":head[:16].hex()})
            if lie:
                res["disguised"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size,
                    "ext":ext,"magic":m,"why":why,"head_hex":head[:16].hex()})
            if is_asset:
                if ext=="(none)": res["noext_assets"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size,"magic":m})
                if ext in (".json",".properties",".cfg",".ini",".yaml",".yml",".toml",".txt") or \
                   re.search(r"config|setting|prop",base,re.I):
                    res["config_assets"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size,"magic":m})
            # dex anchor scan: load one dex at a time
            if ext==".dex" and info.file_size>0:
                d=inner.read(name)
                hits={a.decode():d.count(a) for a in ANCHORS if d.count(a)}
                # case-insensitive drowsy/idle-ish extra
                low=d.lower()
                for pat in (b"drowsy",b"smart_har",b"smarthar",b"lie_down",b"lying_down"):
                    c=low.count(pat)
                    if c: hits["ci:"+pat.decode()]=c
                if hits:
                    res["dex_anchors"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size,"hits":hits})
                del d
        del data, inner
    for k in ("ext_counts","magic_by_ext","asset_entropy_hist"):
        res[k]=dict(res[k].most_common())
    res["asset_entropy_flags"].sort(key=lambda x:-x["entropy"])
    with open(OUT,"w") as fh: json.dump(res,fh,indent=1)
    print(json.dumps({k:(len(v) if isinstance(v,list) else v) for k,v in res.items()
          if k not in ("magic_by_ext",)},indent=1)[:6000])
    print("disguised sample",json.dumps(res["disguised"][:40],indent=1))
    print("so_not_elf",json.dumps(res["so_not_elf"],indent=1))
    print("entropy top",json.dumps(res["asset_entropy_flags"][:40],indent=1))
    print("dex_anchors",json.dumps(res["dex_anchors"],indent=1))
if __name__=="__main__": main()

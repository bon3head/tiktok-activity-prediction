#!/usr/bin/env python3
"""Lane3 pass2: nested ZIP-.so contents, dex string/type obfuscation near HAR anchors,
UTF-16LE-only strings twin-check, config-asset content search. Static, sequential."""
import zipfile, io, json, re, os, collections, struct
XAPK="/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"dex_scan.json")
ANCH=re.compile(r"smart_?har|drowsy|idle_?detect|bytenn|byteaidt|lie_?down|lying|/har/|harservice|har_service",re.I)

def dex_strings(d):
    if d[:4]!=b"dex\n": return [],[]
    s_size,s_off=struct.unpack_from("<II",d,0x38)
    t_size,t_off=struct.unpack_from("<II",d,0x40)
    strings=[]
    for i in range(s_size):
        off=struct.unpack_from("<I",d,s_off+4*i)[0]
        # uleb128 utf16 len
        p=off
        while d[p]&0x80: p+=1
        p+=1; end=d.find(b"\x00",p)
        strings.append(d[p:end].decode("utf-8","replace"))
    types=[]
    for i in range(t_size):
        idx=struct.unpack_from("<I",d,t_off+4*i)[0]
        if idx<len(strings): types.append(strings[idx])
    return strings,types

def main():
    outer=zipfile.ZipFile(XAPK)
    res={"zip_so":[],"elf_so_names":[],"asset_inventory":[],"config_hits":[],
         "dex_detail":[],"utf16":[]}
    seen_zipso=set()
    for oinfo in outer.infolist():
        data=outer.read(oinfo.filename)
        try: inner=zipfile.ZipFile(io.BytesIO(data))
        except Exception: continue
        for info in inner.infolist():
            name=info.filename; base=name.rsplit("/",1)[-1]
            if name.startswith("lib/") and base.endswith(".so"):
                with inner.open(info) as f: head=f.read(4)
                if head==b"\x7fELF":
                    if any(k in base.lower() for k in ("bytenn","byteai","har","nn","ai")):
                        res["elf_so_names"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size})
                elif head[:2]==b"PK":
                    key=(base,info.file_size)
                    if key in seen_zipso: continue
                    seen_zipso.add(key)
                    blob=inner.read(name)
                    rec={"apk":oinfo.filename,"entry":name,"size":info.file_size,"nested":[]}
                    try:
                        nz=zipfile.ZipFile(io.BytesIO(blob))
                        for ni in nz.infolist():
                            rec["nested"].append({"entry":ni.filename,"size":ni.file_size})
                            if ni.filename.endswith(".dex"):
                                nd=nz.read(ni.filename)
                                hits=[s for s in dex_strings(nd)[0] if ANCH.search(s)]
                                rec.setdefault("nested_dex_anchor_strings",[]).extend(hits[:50])
                                rec["nested_dex_anchor_count"]=rec.get("nested_dex_anchor_count",0)+len(hits)
                    except Exception as e: rec["error"]=str(e)
                    res["zip_so"].append(rec); del blob
            if name.startswith("assets/") and not name.endswith("/"):
                res["asset_inventory"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size})
                if re.search(r"\.(json|txt|properties|cfg|ini)$",base) and info.file_size<2_000_000:
                    txt=inner.read(name).decode("utf-8","replace")
                    for m in ANCH.finditer(txt):
                        res["config_hits"].append({"apk":oinfo.filename,"entry":name,
                            "match":m.group(0),"context":txt[max(0,m.start()-60):m.end()+60].replace("\n"," ")})
                        if len(res["config_hits"])>200: break
            # relevant dex: base + df_a_dex with SmartHAR/drowsy (pre-filter by bytes)
            if base.endswith(".dex") and oinfo.filename in ("com.zhiliaoapp.musically.apk","df_a_dex.apk"):
                d=inner.read(name)
                if b"SmartHAR" not in d and b"drowsy" not in d.lower() and b"IByteNNSpi" not in d:
                    del d; continue
                strings,types=dex_strings(d)
                anchor_strings=[s for s in strings if ANCH.search(s)]
                # type descriptors: package + simple name stats
                def simple(t):
                    t=t.strip("L;[]")
                    return t.rsplit("/",1)[-1].split("$")[0]
                short=[t for t in types if len(simple(t))<=2]
                ml_types=[t for t in types if "/ml/" in t or "aweme/ml" in t]
                har_types=[t for t in types if ANCH.search(t)]
                # packages of har types -> sibling types in same package, short-name ratio
                pkgs=collections.Counter(t.rsplit("/",1)[0] for t in har_types if "/" in t)
                siblings=[]
                for pkg,_ in pkgs.most_common(12):
                    sib=[t for t in types if t.rsplit("/",1)[0]==pkg]
                    siblings.append({"package":pkg,"types":len(sib),
                        "short_le2":sum(1 for t in sib if len(simple(t))<=2),
                        "examples":sorted(sib)[:25]})
                res["dex_detail"].append({"apk":oinfo.filename,"entry":name,"size":info.file_size,
                    "strings":len(strings),"types":len(types),
                    "short_type_names_le2":len(short),"short_ratio":round(len(short)/max(len(types),1),4),
                    "anchor_strings":anchor_strings[:120],"anchor_string_count":len(anchor_strings),
                    "ml_types_count":len(ml_types),"ml_types_sample":sorted(ml_types)[:60],
                    "har_package_siblings":siblings})
                # UTF-16LE scan + twin check
                u16=[m.group(0).decode("utf-16le") for m in re.finditer(rb"(?:[\x20-\x7e]\x00){6,}",d)]
                sset=set(strings)
                only=[s for s in u16 if s not in sset]
                res["utf16"].append({"apk":oinfo.filename,"entry":name,
                    "utf16le_strings_ge6":len(u16),"not_in_string_table":len(only),
                    "anchor_utf16":[s for s in u16 if ANCH.search(s)],
                    "examples_not_in_table":only[:30]})
                del d,strings,types
        del data,inner
    res["elf_so_names"]=sorted({(x["entry"].rsplit("/",1)[-1],x["size"]):x for x in res["elf_so_names"]}.values(),key=lambda x:x["entry"])
    with open(OUT,"w") as fh: json.dump(res,fh,indent=1)
    print("zip_so unique",len(res["zip_so"]))
    for r in res["zip_so"]:
        print(r["entry"],r["size"],"nested",[(n["entry"],n["size"]) for n in r["nested"]][:6],
              "anchor_cnt",r.get("nested_dex_anchor_count",0))
    print("\nelf ai-ish so",json.dumps(res["elf_so_names"],indent=1))
    print("\nconfig_hits",len(res["config_hits"]),json.dumps(res["config_hits"][:30],indent=1))
    for r in res["dex_detail"]:
        print("\nDEX",r["apk"],r["entry"],"strings",r["strings"],"types",r["types"],
              "short_ratio",r["short_ratio"],"anchor_strings",r["anchor_string_count"],"ml_types",r["ml_types_count"])
        print(" anchors:",r["anchor_strings"][:40])
        print(" siblings:",json.dumps(r["har_package_siblings"],indent=1)[:3000])
    print("\nUTF16",json.dumps(res["utf16"],indent=1)[:6000])
    # asset inventory summary
    inv=res["asset_inventory"]
    print("\nassets",len(inv),"by ext",collections.Counter(
        (x["entry"].rsplit(".",1)[-1].lower() if "." in x["entry"].rsplit("/",1)[-1] else "(none)") for x in inv).most_common(25))
    print("largest assets",sorted(inv,key=lambda x:-x["size"])[:25])
if __name__=="__main__": main()

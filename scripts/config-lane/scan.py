import zipfile, io, re, json, collections, sys
XAPK="/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk"
TERMS=[b"pitaya",b"Pitaya",b"SmartHAR",b"har_predict",b"har_status",b"lie_down",b"drowsy",b"enhance_drowsy",
b"SmartIdle",b"idle_detect",b"next_open",b"kairos",b"live_pull",b"lost_focus",b"TypingTracker",b"raw_keyword",
b"typing",b"sample_rate",b"sampleRate",b"sampling_rate",b"ab_test",b"experiment",b"config_key"]
# only scan splits likely to contain dex/code: base, df_a_dex, df_pitaya*, df_ship*, config.arm64
def want(name):
    return name in ("com.zhiliaoapp.musically.apk","df_a_dex.apk") or name.startswith(("df_pitaya","df_ship","config.arm64"))
hits=collections.defaultdict(list)  # term -> list of (split, entry, count)
contexts=[]
z=zipfile.ZipFile(XAPK)
for info in z.infolist():
    if not want(info.filename): continue
    data=z.read(info.filename)
    try: inner=zipfile.ZipFile(io.BytesIO(data))
    except Exception as e:
        print("bad inner",info.filename,e); continue
    for e in inner.infolist():
        if e.file_size>60_000_000: 
            print("skip big",info.filename,e.filename,e.file_size); continue
        if not (e.filename.endswith((".dex",".so",".json",".txt",".xml",".properties")) or "assets/" in e.filename):
            continue
        try: blob=inner.read(e.filename)
        except Exception: continue
        low=blob.lower()
        for t in TERMS:
            c=low.count(t.lower())
            if c: hits[t.decode()].append([info.filename,e.filename,c])
        # context strings for key terms in dex
        if e.filename.endswith(".dex"):
            for m in re.finditer(rb'[\x20-\x7e]{6,120}', blob):
                s=m.group()
                ls=s.lower()
                if any(k in ls for k in (b"pitaya",b"har_",b"drowsy",b"next_open",b"kairos",b"live_pull",b"lost_focus",b"smarthar",b"smartidle",b"typingtracker")):
                    contexts.append([info.filename,e.filename,s.decode(errors="replace")])
    del data
print(json.dumps({k:v for k,v in hits.items()},indent=1))
print("CONTEXTS",len(contexts))
seen=set()
for split,entry,s in contexts:
    if s in seen: continue
    seen.add(s)
    print(split,entry,s)
with open("/home/hatch/workspace/tiktok-har-re/findings/config-lane/hits.json","w") as f:
    json.dump({"hits":hits,"contexts":contexts},f)

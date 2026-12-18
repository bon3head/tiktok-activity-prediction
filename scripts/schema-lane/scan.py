import zipfile, struct, io, sys, re, json, os
X='/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk'
anchors=['real_time_client_info','har_predict','lie_down','play_time_predict','rec_skip','rec_finish','rec_like','rec_follow','pull_type','device_info','walking_percent','static_percent','by_car_percent','enhance_drowsy','drowsy_state','har_status','SmartHAR','ActivityPrediction']
def dex_strings(data):
    if data[:3]!=b'dex': return []
    size,off=struct.unpack_from('<II',data,0x38)
    out=[]
    for i in range(size):
        soff=struct.unpack_from('<I',data,off+4*i)[0]
        # uleb128 len
        p=soff; shift=0; ln=0
        while True:
            b=data[p]; p+=1; ln|=(b&0x7f)<<shift; shift+=7
            if not b&0x80: break
        end=data.find(b'\x00',p)
        try: s=data[p:end].decode('utf-8','replace')
        except: s=''
        out.append(s)
    return out

z=zipfile.ZipFile(X)
# inventory dex in all splits (nested zip via BytesIO of each apk; sequential, freed each loop)
dexmap=[]
for name in z.namelist():
    if not name.endswith('.apk'): continue
    try:
        inner=zipfile.ZipFile(io.BytesIO(z.read(name)))
    except Exception as e:
        print('ERR',name,e); continue
    for n in inner.namelist():
        if n.endswith('.dex'):
            dexmap.append((name,n,inner.getinfo(n).file_size))
    del inner
print('DEX INVENTORY',len(dexmap))
for d in dexmap: print(d)
# scan anchors in dexes of base + df_a_dex + any dex >1MB
hits=[]
for apk,dex,sz in dexmap:
    if sz<200000: continue
    inner=zipfile.ZipFile(io.BytesIO(z.read(apk)))
    data=inner.read(dex)
    strs=dex_strings(data)
    print(f'SCANNED {apk}!{dex} size={sz} strings={len(strs)}')
    for idx,s in enumerate(strs):
        for a in anchors:
            if a in s:
                hits.append((apk,dex,idx,s))
                break
    # save strings for main dexes for cluster work
    safe=(apk+'_'+dex).replace('/','_')
    with open(f'/home/hatch/workspace/tiktok-har-re/findings/schema-lane/strings_{safe}.txt','w') as f:
        for i,s in enumerate(strs): f.write(f'{i}\t{s}\n')
    del data,strs,inner
print('HITS',len(hits))
for h in hits: print(h)
with open('/home/hatch/workspace/tiktok-har-re/findings/schema-lane/hits.json','w') as f: json.dump(hits,f,indent=1)

import zipfile, io, re, json, struct, collections
X='/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk'
TERMS={
 'har':['lie_down','walking_percent','static_percent','by_car','har_predict','real_time_client_info','play_time_predict','ActivityPrediction','enhance_drowsy','drowsy'],
 'battery':['battery','charging','is_charging','battery_level','battery_percent'],
 'brightness':['brightness','screen_brightness'],
 'mute':['is_mute','mute_status','volume','audio_volume'],
 'motion':['gyroscope','accelerometer','SensorManager','TYPE_GYROSCOPE','TYPE_ACCELEROMETER','activity_recognition','step_counter','pedometer','motion_sensor'],
 'typing':['raw_keyword','keystroke','typing','draft','unsent','text_changed','input_text'],
 'clipboard':['clipboard','ClipboardManager','primary_clip'],
 'wifi':['ssid','bssid','WifiInfo','wifi_name'],
 'touch_idle':['last_touch','touch_time','idle_time','no_touch','screen_touch','inactivity'],
 'app_open':['next_open','open_predict','predict_open','keep_warm','prewarm','cold_start_predict'],
 'lost_focus':['lost_focus','live_pull','emergency_batch','skip_predict','predict_skip','rec_skip'],
}
def dex_strings(data):
    if data[:3]!=b'dex': return []
    size,off=struct.unpack_from('<II',data,0x38)
    out=[]
    for i in range(size):
        so,=struct.unpack_from('<I',data,off+4*i)
        # uleb128
        p=so; shift=0; ln=0
        while True:
            b=data[p]; p+=1; ln|=(b&0x7f)<<shift; shift+=7
            if not b&0x80: break
        end=data.find(b'\x00',p)
        try: s=data[p:end].decode('utf-8','replace')
        except: s=''
        out.append(s)
    return out
def so_strings(data):
    return [m.group().decode('utf-8','replace') for m in re.finditer(rb'[\x20-\x7e]{4,}',data)]
z=zipfile.ZipFile(X)
hits=collections.defaultdict(list); coverage=[]
for name in z.namelist():
    if not name.endswith('.apk'): continue
    # only splits likely containing dex/so: base, df_a_dex, arm64 configs, df_* with size>100k
    info=z.getinfo(name)
    if info.file_size<50000: continue
    try: inner=zipfile.ZipFile(io.BytesIO(z.read(name)))
    except Exception as e: continue
    for en in inner.namelist():
        if en.endswith('.dex') or en.endswith('.so'):
            data=inner.read(en)
            strs=dex_strings(data) if en.endswith('.dex') else so_strings(data)
            coverage.append((name,en,len(data),len(strs)))
            low=[s.lower() for s in strs]
            for cat,terms in TERMS.items():
                for t in terms:
                    tl=t.lower()
                    for idx,s in enumerate(low):
                        if tl in s and len(hits[(cat,t)])<12:
                            hits[(cat,t)].append({'split':name,'entry':en,'idx':idx,'string':strs[idx][:220],
                              'neighbors':[x[:140] for x in strs[max(0,idx-3):idx+4]]})
            del data,strs,low
print('COVERAGE entries',len(coverage))
for c in coverage: print(c)
out={f'{k[0]}:{k[1]}':v for k,v in hits.items()}
json.dump({'coverage':coverage,'hits':out},open('/home/hatch/workspace/tiktok-har-re/findings/telemetry-lane/census.json','w'),indent=1)
for k in sorted(out): print(k,len(out[k]), [h['string'] for h in out[k][:4]])

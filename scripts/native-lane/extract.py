import zipfile,io,os,hashlib
X="/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk"
want={"libbytenn.so","libbytennwrapper.so","libbytennllm.so","libbytennllm-jni.so","libAndroidPitayaCore.so","libTTNativeML.so","libByteAINN.so","libmotion.so","libclient_ai_impl_df_jni.so","libAndroidPitayaProxy.so","libPitayaBdComponent.so","libLiteRt.so"}
out="/home/hatch/workspace/tiktok-har-re/findings/native-lane/slices"; os.makedirs(out,exist_ok=True)
with zipfile.ZipFile(X) as z:
 for info in z.infolist():
  if not info.filename.endswith(".apk"): continue
  # only splits likely containing want, check via reading central dir cheaply? read all smallish + config/df_ship/df_pitaya
  if not any(k in info.filename for k in ("config.arm64","df_ship.config.arm64","df_pitaya.config.arm64")): continue
  data=z.read(info.filename)
  with zipfile.ZipFile(io.BytesIO(data)) as a:
   for ai in a.infolist():
    base=ai.filename.split("/")[-1]
    if base in want and "arm64" in ai.filename:
        b=a.read(ai.filename); p=os.path.join(out,base); open(p,"wb").write(b)
        print(base,len(b),hashlib.sha256(b).hexdigest(),info.filename)

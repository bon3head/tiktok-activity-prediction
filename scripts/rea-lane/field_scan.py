import zipfile,io,sys,struct
def uleb(b,o):
 r=s=0
 while True:
  x=b[o];o+=1;r|=(x&0x7f)<<s
  if not x&0x80:return r,o
  s+=7
targets=set(sys.argv[2:])
z=zipfile.ZipFile(sys.argv[1])
for split in ["com.zhiliaoapp.musically.apk","df_a_dex.apk"]:
 inner=zipfile.ZipFile(io.BytesIO(z.read(split)))
 for e in inner.infolist():
  if not e.filename.endswith(".dex"):continue
  b=inner.read(e.filename)
  def u32(o):return struct.unpack_from("<I",b,o)[0]
  sn,so=u32(0x38),u32(0x3c); tn,to=u32(0x40),u32(0x44)
  fn,fo=u32(0x50),u32(0x54); mn,mo=u32(0x58),u32(0x5c)
  def string(i):
   o=u32(so+4*i);ln,p=uleb(b,o);end=b.find(b"\x00",p,p+ln*3+8)
   return b[p:end if end>0 else p+ln].decode("utf-8","replace")
  strings=[string(i) for i in range(sn)]
  tids={strings.index(t):t for t in targets if t in strings}
  if not tids:continue
  def tname(i):return strings[u32(to+4*i)]
  for i in range(fn):
   cls,typ,name=struct.unpack_from("<HHI",b,fo+8*i)
   if name in tids:print("FIELD",split,e.filename,tids[name],tname(cls),tname(typ))
  for i in range(mn):
   cls,proto,name=struct.unpack_from("<HHI",b,mo+8*i)
   if name in tids:print("METHOD",split,e.filename,tids[name],tname(cls))
  # annotation/string-id references: count raw uleb encodings is noisy; skip

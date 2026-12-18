import zipfile, io, struct, re, collections
X='/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk'
TARGETS=[('com.zhiliaoapp.musically.apk','classes4.dex'),('com.zhiliaoapp.musically.apk','classes6.dex'),('com.zhiliaoapp.musically.apk','classes5.dex'),('df_a_dex.apk','classes24.dex'),('df_a_dex.apk','classes15.dex'),('com.zhiliaoapp.musically.apk','classes3.dex')]
def uleb(d,p):
    r=0;s=0
    while True:
        b=d[p];p+=1;r|=(b&0x7f)<<s;s+=7
        if not b&0x80:return r,p
class Dex:
    def __init__(self,data):
        self.d=data
        def pair(o): return struct.unpack_from('<II',data,o)
        self.str_sz,self.str_off=pair(0x38); self.type_sz,self.type_off=pair(0x40)
        self.proto_sz,self.proto_off=pair(0x48); self.field_sz,self.field_off=pair(0x50)
        self.meth_sz,self.meth_off=pair(0x58); self.class_sz,self.class_off=pair(0x60)
        self.strings=[]
        for i in range(self.str_sz):
            soff=struct.unpack_from('<I',data,self.str_off+4*i)[0]
            _,p=uleb(data,soff); end=data.find(b'\x00',p)
            self.strings.append(data[p:end].decode('utf-8','replace'))
        self.types=[self.strings[struct.unpack_from('<I',data,self.type_off+4*i)[0]] for i in range(self.type_sz)]
        self.fields=[]
        for i in range(self.field_sz):
            cls,typ,name=struct.unpack_from('<HHI',data,self.field_off+8*i)
            self.fields.append((self.types[cls],self.types[typ],self.strings[name]))
        self.methods=[]
        for i in range(self.meth_sz):
            cls,proto,name=struct.unpack_from('<HHI',data,self.meth_off+8*i)
            self.methods.append((self.types[cls],self.strings[name]))
        self.classdefs={}
        for i in range(self.class_sz):
            vals=struct.unpack_from('<8I',data,self.class_off+32*i)
            self.classdefs[self.types[vals[0]]]=vals  # class,access,super,interfaces,source,annotations,class_data,static_values
    def class_fields(self,cls):
        vals=self.classdefs.get(cls)
        if not vals or vals[6]==0: return []
        p=vals[6]; d=self.d
        sf,p=uleb(d,p); inf,p=uleb(d,p); dm,p=uleb(d,p); vm,p=uleb(d,p)
        out=[]; idx=0
        for _ in range(sf):
            diff,p=uleb(d,p); acc,p=uleb(d,p); idx+=diff; out.append(('static',)+self.fields[idx])
        idx=0
        for _ in range(inf):
            diff,p=uleb(d,p); acc,p=uleb(d,p); idx+=diff; out.append(('inst',)+self.fields[idx])
        return out
    def class_methods(self,cls):
        vals=self.classdefs.get(cls)
        if not vals or vals[6]==0: return []
        p=vals[6]; d=self.d
        sf,p=uleb(d,p); inf,p=uleb(d,p); dm,p=uleb(d,p); vm,p=uleb(d,p)
        for _ in range(sf+inf):
            _,p=uleb(d,p); _,p=uleb(d,p)
        out=[]; idx=0
        for _ in range(dm):
            diff,p=uleb(d,p); acc,p=uleb(d,p); code,p=uleb(d,p); idx+=diff; out.append(self.methods[idx][1])
        idx=0
        for _ in range(vm):
            diff,p=uleb(d,p); acc,p=uleb(d,p); code,p=uleb(d,p); idx+=diff; out.append(self.methods[idx][1])
        return out

z=zipfile.ZipFile(X)
pat=re.compile(r'^(rec_|.*_percent$|real_time.*|.*client_info.*|har_.*|.*drowsy.*|pull_type.*|play_time.*|device_info.*|.*_predict.*)$')
for apk,dexname in TARGETS:
    inner=zipfile.ZipFile(io.BytesIO(z.read(apk)))
    dx=Dex(inner.read(dexname))
    print(f'\n=== {apk}!{dexname} strings={dx.str_sz} types={dx.type_sz} fields={dx.field_sz} classes={dx.class_sz}')
    owners=collections.defaultdict(list)
    for cls,typ,name in dx.fields:
        if pat.match(name): owners[cls].append((name,typ))
    for cls in sorted(owners):
        print('FIELDOWNER',cls,owners[cls])
        cf=dx.class_fields(cls)
        if cf: print('  ALLFIELDS',[(c[3],c[2]) for c in cf])
        cm=dx.class_methods(cls)
        if cm: print('  METHODS',cm[:60])
    # string-only matches not field names
    fieldnames={n for _,_,n in dx.fields}
    sm=[s for s in dx.strings if pat.match(s)]
    print('STRINGMATCHES',sorted(set(sm)))
    print('STRING-ONLY (not a field name in this dex)',sorted(set(sm)-fieldnames))
    del dx,inner

# targeted dump
print("\n\nTARGETED")
for apk,dexname,classes in [
 ('com.zhiliaoapp.musically.apk','classes4.dex',['LX/064L;','LX/06j2;','LX/06Xe;','LX/06TX;','LX/06T6;','LX/06t1;','LX/06s3;']),
]:
    inner=zipfile.ZipFile(io.BytesIO(z.read(apk))); dx=Dex(inner.read(dexname))
    for cls in classes:
        print(apk,dexname,cls,'super=',dx.types[dx.classdefs[cls][2]] if cls in dx.classdefs else None)
        print(' FIELDS',[(c[3],c[2]) for c in dx.class_fields(cls)])
        print(' METHODS',dx.class_methods(cls))
    # rec_ field owners in this dex
    owners=collections.defaultdict(list)
    for cls,typ,name in dx.fields:
        if name.startswith('rec_'): owners[cls].append((name,typ))
    for cls in sorted(owners):
        print('RECOWNER',cls,owners[cls])
        print(' ALLFIELDS',[(c[3],c[2]) for c in dx.class_fields(cls)])

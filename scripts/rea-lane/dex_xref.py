#!/usr/bin/env python3
"""Find const-string xrefs in one dex inside XAPK.
Usage: dex_xref.py <xapk> <split> <dex> <string> [string...]
Prints containing class + method for each const-string load.
"""
import zipfile, io, sys, struct

def uleb(b, off):
    r = s = 0
    while True:
        x = b[off]; off += 1; r |= (x & 0x7f) << s
        if not x & 0x80: return r, off
        s += 7

def main():
    xapk, split, dexname, targets = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    z = zipfile.ZipFile(xapk)
    inner = zipfile.ZipFile(io.BytesIO(z.read(split)))
    b = inner.read(dexname)
    def u32(o): return struct.unpack_from("<I", b, o)[0]
    def u16(o): return struct.unpack_from("<H", b, o)[0]
    sids_n, sids_off = u32(0x38), u32(0x3c)
    tids_n, tids_off = u32(0x40), u32(0x44)
    mids_n, mids_off = u32(0x58), u32(0x5c)
    cdef_n, cdef_off = u32(0x60), u32(0x64)
    def string(i):
        o = u32(sids_off + 4 * i)
        ln, p = uleb(b, o)
        end = b.find(b"\x00", p, p + ln * 3 + 8)
        return b[p:end if end > 0 else p + ln].decode("utf-8", "replace")
    strings = [string(i) for i in range(sids_n)]
    target_ids = {strings.index(t): t for t in targets if t in strings}
    print("targets found:", target_ids)
    def type_name(i): return strings[u32(tids_off + 4 * i)]
    def method_name(i):
        cls, proto, name = struct.unpack_from("<HHI", b, mids_off + 8 * i)
        return type_name(cls) + "->" + strings[name]
    hits = []
    for ci in range(cdef_n):
        base = cdef_off + 32 * ci
        class_idx, class_data_off = u32(base), u32(base + 24)
        if class_data_off == 0: continue
        p = class_data_off
        sf, p = uleb(b, p); inf, p = uleb(b, p); dm, p = uleb(b, p); vm, p = uleb(b, p)
        for _ in range(sf + inf):  # fields: idx_diff, access
            _, p = uleb(b, p); _, p = uleb(b, p)
        for kind, count in (("direct", dm), ("virtual", vm)):
            midx = 0
            for _ in range(count):
                diff, p = uleb(b, p); access, p = uleb(b, p); code_off, p = uleb(b, p)
                midx += diff
                if code_off == 0: continue
                insns_size = u32(code_off + 12)
                insns = code_off + 16
                # scan 16-bit units for const-string 0x1a / const-string/jumbo 0x1b
                for u in range(insns_size - 1):
                    op = b[insns + 2 * u]
                    if op == 0x1a:
                        sid = u16(insns + 2 * u + 2)
                        if sid in target_ids:
                            hits.append((target_ids[sid], type_name(class_idx),
                                         method_name(midx), kind, u))
                    elif op == 0x1b and u + 2 < insns_size:
                        sid = u32(insns + 2 * u + 2)
                        if sid in target_ids:
                            hits.append((target_ids[sid], type_name(class_idx),
                                         method_name(midx), kind, u))
    for h in hits:
        print(h)
    print("total xrefs", len(hits))

if __name__ == "__main__":
    main()

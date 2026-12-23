import struct, sys

def needed(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'\x7fELF' and d[4] == 2
    e_phoff, = struct.unpack_from('<Q', d, 0x20)
    e_phentsize, e_phnum = struct.unpack_from('<HH', d, 0x36)
    segs = []
    for i in range(e_phnum):
        off = e_phoff + i * e_phentsize
        p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from('<IIQQQQQQ', d, off)
        segs.append((p_type, p_offset, p_vaddr, p_filesz))
    def v2o(v):
        for t, o, va, fs in segs:
            if t == 1 and va <= v < va + fs:
                return o + (v - va)
        return None
    dyn = None
    for t, o, va, fs in segs:
        if t == 2:
            dyn = (o, fs)
    o, fs = dyn
    needed_off, strtab, soname_off, strsz = [], None, None, None
    for i in range(0, fs, 16):
        tag, val = struct.unpack_from('<qQ', d, o + i)
        if tag == 0: break
        if tag == 1: needed_off.append(val)
        elif tag == 5: strtab = val
        elif tag == 14: soname_off = val
    so = v2o(strtab)
    def s(x):
        e = d.index(b'\0', so + x)
        return d[so + x:e].decode()
    out = [s(x) for x in needed_off]
    print("NEEDED:", out)
    if soname_off is not None:
        print("SONAME:", s(soname_off))

for p in sys.argv[1:]:
    print("==", p)
    needed(p)

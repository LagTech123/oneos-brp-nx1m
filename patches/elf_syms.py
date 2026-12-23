import struct, sys

def syms(path):
    d = open(path,'rb').read()
    e_shoff, = struct.unpack_from('<Q', d, 0x28)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from('<HHH', d, 0x3a)
    secs=[]
    for i in range(e_shnum):
        off=e_shoff+i*e_shentsize
        name,typ,flags,addr,offset,size,link,info,align,entsize = struct.unpack_from('<IIQQQQIIQQ', d, off)
        secs.append(dict(name=name,typ=typ,offset=offset,size=size,link=link,entsize=entsize))
    dynsym=None
    for s in secs:
        if s['typ']==11: dynsym=s
    ds=dynsym; strtab=secs[ds['link']]
    out=[]
    n = ds['size']//ds['entsize']
    for i in range(n):
        o=ds['offset']+i*ds['entsize']
        st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from('<IBBHQQ', d, o)
        so=strtab['offset']+st_name
        e=d.index(b'\0', so)
        nm=d[so:e].decode('utf-8','replace')
        out.append((nm, st_shndx, st_info>>4, st_info&0xf))
    return out

if __name__=='__main__':
    cmd=sys.argv[1]
    ss=syms(sys.argv[2])
    if cmd=='und':
        names=[n for n,sh,b,t in ss if sh==0 and n]
        print(len(names)); print('\n'.join(names))
    else:
        names=[n for n,sh,b,t in ss if sh!=0 and n]
        print(len(names)); print('\n'.join(names))

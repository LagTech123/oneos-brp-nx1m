import struct, re
d=open('/root/oneos/work/service.incremental.so','rb').read()
TARGET=0x618c1
# find adrp/add pairs referencing TARGET
hits=[]
for i in range(0,len(d)-8,4):
    w=struct.unpack_from('<I',d,i)[0]
    if (w & 0x9F000000)==0x90000000:
        rd=w&0x1f
        immlo=(w>>29)&3
        immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=1<<21
        page=(i & ~0xfff)+ (imm<<12)
        if abs(page-TARGET)<0x1000:
            w2=struct.unpack_from('<I',d,i+4)[0]
            # add (immediate) 64-bit: sf=1 op=0 S=0 100010 shift
            if (w2 & 0xFF800000)==0x91000000 and ((w2>>5)&0x1f)==rd:
                imm12=(w2>>10)&0xfff
                if (w2>>22)&1: imm12<<=12
                if page+imm12==TARGET:
                    hits.append(i)
print("xrefs to 0x618c1:", [hex(h) for h in hits])
for h in hits:
    print(hex(h), d[h-16:h+24].hex())

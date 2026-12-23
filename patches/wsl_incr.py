import hashlib, struct
p='/root/oneos/work/service.incremental.so'
d=open(p,'rb').read()
print("size",len(d),"sha256",hashlib.sha256(d).hexdigest())
# find "vold" occurrences
import re
for m in re.finditer(rb'vold', d):
    off=m.start()
    # print context string boundaries
    s=off
    while s>0 and 32<=d[s-1]<127: s-=1
    e=off+4
    while e<len(d) and 32<=d[e]<127: e+=1
    ctx=d[max(0,s-12):e+12]
    print(hex(off), "str:", d[s:e], "before:", d[max(0,s-8):s], "after:", d[e:e+8])

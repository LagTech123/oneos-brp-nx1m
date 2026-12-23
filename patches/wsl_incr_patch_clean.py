import hashlib
src='/root/oneos/work/service.incremental.so'
dst='/root/oneos/work/service.incremental_patched.so'
d=bytearray(open(src,'rb').read())
assert hashlib.sha256(bytes(d)).hexdigest()=='49c118a3907ff6e9c44b6f598329b95fdd50127aeb88ae310ca151836019c7fe', "unexpected GSI lib"
assert d[0x618c1:0x618c5]==b'vold', bytes(d[0x618c1:0x618c5])
d[0x618c1:0x618c5]=b'gvld'
open(dst,'wb').write(bytes(d))
print("patched size", len(d), "sha256", hashlib.sha256(bytes(d)).hexdigest())

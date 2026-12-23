import io, os, hashlib, struct

root = r"C:\Users\user\OneOS-BRP-NX1M"
work = os.path.join(root, "work")
base = os.path.join(work, "decoded-0.5.64")
assets = os.path.join(base, "assets", "oneos")
files_dir = os.path.join(assets, "files")

src = os.path.join(work, "vold_patched_mldsa.bin")
d = bytearray(open(src, "rb").read())
assert hashlib.sha256(d).hexdigest() == "f85d8d0247f2b6ce07acc90bdcd1cc9c2f9fba3149d3aa2b6d3cdf600817c091"

OLD = b"_ZN7android7BBinder21setTransactionCodeMapEPKNS_19TransactionCodeDataE"
NEW = b"_ZN7android12ProcessState22isDriverFeatureEnabledENS0_13DriverFeatureE"
assert len(OLD) == len(NEW) == 70
assert d.count(OLD) == 1
d = d.replace(OLD, NEW)

# tail calls in BnVold::BnVold() (both namespaces) -> ret (constructor is void)
for va, exp in ((0xecf10, 0x14002054), (0xf24f4, 0x14000adb)):
    w, = struct.unpack_from("<I", d, va)
    assert w == exp, hex(w)
    struct.pack_into("<I", d, va, 0xd65f03c0)

blob = bytes(d)
new_vold = hashlib.sha256(blob).hexdigest()
print("new vold_patched sha:", new_vold, "size", len(blob))
open(os.path.join(work, "vold_patched_txmap.bin"), "wb").write(blob)

# 1. embedded blob + index
open(os.path.join(files_dir, new_vold), "wb").write(blob)
idx_path = os.path.join(files_dir, "index.txt")
idx = open(idx_path, "rb").read()
line = ("%s %d\n" % (new_vold, len(blob))).encode()
if new_vold.encode() not in idx:
    idx += line
    open(idx_path, "wb").write(idx)
    print("index.txt: appended", line.decode().strip())

# 2. set file: vold_patched
set_path = os.path.join(assets, "sets", "lineage-a16.sha256")
s = open(set_path, "rb").read()
old_v = b"f85d8d0247f2b6ce07acc90bdcd1cc9c2f9fba3149d3aa2b6d3cdf600817c091  vold_patched\n"
new_v = (new_vold + "  vold_patched\n").encode()
assert s.count(old_v) == 1
s = s.replace(old_v, new_v)

# 3. guards.txt: vold_patched hash
g = open(os.path.join(work, "guards_new2.txt"), "rb").read()
assert hashlib.sha256(g).hexdigest() == "a52d60c3d478e279820bac95b1304a5de60be5cdbfd10cafdd5c42fd27be0b81"
og = b"f85d8d0247f2b6ce07acc90bdcd1cc9c2f9fba3149d3aa2b6d3cdf600817c091  vold_patched\n"
ng = (new_vold + "  vold_patched\n").encode()
assert g.count(og) == 1
g2 = g.replace(og, ng)
new_guards = hashlib.sha256(g2).hexdigest()
print("new guards.txt sha:", new_guards, "size", len(g2))
open(os.path.join(work, "guards_new3.txt"), "wb").write(g2)
open(os.path.join(files_dir, new_guards), "wb").write(g2)
idx = open(idx_path, "rb").read()
line = ("%s %d\n" % (new_guards, len(g2))).encode()
if new_guards.encode() not in idx:
    idx += line
    open(idx_path, "wb").write(idx)
    print("index.txt: appended", line.decode().strip())
old_g = b"a52d60c3d478e279820bac95b1304a5de60be5cdbfd10cafdd5c42fd27be0b81  guards.txt\n"
new_g = (new_guards + "  guards.txt\n").encode()
assert s.count(old_g) == 1
s = s.replace(old_g, new_g)
open(set_path, "wb").write(s)
set_sha = hashlib.sha256(s).hexdigest()
print("new lineage-a16.sha256 sha:", set_sha)

# 4. BuildConfig pin
bc = os.path.join(base, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
t = io.open(bc, "r", encoding="utf-8", newline="").read()
old_pin = "44e43cbf68e066d7a53f3a303fd12eb2daebfc5a7507965302f5aef145808726"
assert t.count(old_pin) == 1
t = t.replace(old_pin, set_sha)
io.open(bc, "w", encoding="utf-8", newline="").write(t)
print("BuildConfig.SET_LINEAGE_A16_SHA256 updated")

import io, os, hashlib, struct

root = r"C:\Users\user\OneOS-BRP-NX1M"
work = os.path.join(root, "work")
base = os.path.join(work, "decoded-0.5.64")
assets = os.path.join(base, "assets", "oneos")
files_dir = os.path.join(assets, "files")

src = os.path.join(work, "vold_patched_patched.bin")
d = bytearray(open(src, "rb").read())
assert hashlib.sha256(d).hexdigest() == "126716c007d0ac13dff4b96955e4b945e54d1841cc5c7a2e44201f6d9d0a4ecd"

OLD65 = b"MLDSA65_verify_message_representative"
OLD87 = b"MLDSA87_verify_message_representative"
NEW = b"EVP_PKEY_from_subject_public_key_info"
assert len(OLD65) == len(OLD87) == len(NEW) == 37
assert d.count(OLD65) == 1 and d.count(OLD87) == 1
d = d.replace(OLD65, NEW).replace(OLD87, NEW)

# bl #0xf4ed0 at 0xecc44, bl #0xf4ee0 at 0xecc80 -> mov w0, wzr (never call the substitute)
for va in (0xecc44, 0xecc80):
    w, = struct.unpack_from("<I", d, va)
    assert w in (0x940020a3, 0x94002098), hex(w)
    struct.pack_into("<I", d, va, 0x2a1f03e0)

blob = bytes(d)
new_vold = hashlib.sha256(blob).hexdigest()
print("new vold_patched sha:", new_vold, "size", len(blob))
open(os.path.join(work, "vold_patched_mldsa.bin"), "wb").write(blob)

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
old_v = b"126716c007d0ac13dff4b96955e4b945e54d1841cc5c7a2e44201f6d9d0a4ecd  vold_patched\n"
new_v = (new_vold + "  vold_patched\n").encode()
assert s.count(old_v) == 1
s = s.replace(old_v, new_v)

# 3. guards.txt: vold_patched hash
g = open(os.path.join(work, "guards_new.txt"), "rb").read()
assert hashlib.sha256(g).hexdigest() == "a735a679820e040926dfd4291759e2731f499fd0b3729d2ec93b86097e2b8df1"
og = b"126716c007d0ac13dff4b96955e4b945e54d1841cc5c7a2e44201f6d9d0a4ecd  vold_patched\n"
ng = (new_vold + "  vold_patched\n").encode()
assert g.count(og) == 1
g2 = g.replace(og, ng)
new_guards = hashlib.sha256(g2).hexdigest()
print("new guards.txt sha:", new_guards, "size", len(g2))
open(os.path.join(work, "guards_new2.txt"), "wb").write(g2)
open(os.path.join(files_dir, new_guards), "wb").write(g2)
idx = open(idx_path, "rb").read()
line = ("%s %d\n" % (new_guards, len(g2))).encode()
if new_guards.encode() not in idx:
    idx += line
    open(idx_path, "wb").write(idx)
    print("index.txt: appended", line.decode().strip())
old_g = b"a735a679820e040926dfd4291759e2731f499fd0b3729d2ec93b86097e2b8df1  guards.txt\n"
new_g = (new_guards + "  guards.txt\n").encode()
assert s.count(old_g) == 1
s = s.replace(old_g, new_g)
open(set_path, "wb").write(s)
set_sha = hashlib.sha256(s).hexdigest()
print("new lineage-a16.sha256 sha:", set_sha)

# 4. BuildConfig pin
bc = os.path.join(base, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
t = io.open(bc, "r", encoding="utf-8", newline="").read()
old_pin = "6032d3d48869151fcfe35c0701acca7e2289b1c49bbf213ae4d6dbe5aae26c4a"
assert t.count(old_pin) == 1
t = t.replace(old_pin, set_sha)
io.open(bc, "w", encoding="utf-8", newline="").write(t)
print("BuildConfig.SET_LINEAGE_A16_SHA256 updated")

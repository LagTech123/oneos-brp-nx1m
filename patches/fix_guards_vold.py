import io, os, hashlib

root = r"C:\Users\user\OneOS-BRP-NX1M"
base = os.path.join(root, "work", "decoded-0.5.64")
assets = os.path.join(base, "assets", "oneos")
files_dir = os.path.join(assets, "files")

OLD_VOLD = "edcf391437b107dc9a86a5c1435c7aba9a572373344aa62d9c972c7ab2d36dc2"
NEW_VOLD = "126716c007d0ac13dff4b96955e4b945e54d1841cc5c7a2e44201f6d9d0a4ecd"
OLD_GUARDS = "21dff7e26be23b1420c4deeb0096087dab22c986cd10451362f062fe2b65203e"
OLD_PIN = "f87a520c0ce11c94ffa5c3a2039d86d56a3059e24fc5ddb396f6a3f7697b63c6"

g = open(os.path.join(root, "work", "guards_phone.txt"), "rb").read()
assert hashlib.sha256(g).hexdigest() == OLD_GUARDS
old_line = (OLD_VOLD + "  vold_patched\n").encode()
new_line = (NEW_VOLD + "  vold_patched\n").encode()
assert g.count(old_line) == 1
g2 = g.replace(old_line, new_line)
new_guards = hashlib.sha256(g2).hexdigest()
print("new guards.txt sha:", new_guards, "size", len(g2))
open(os.path.join(root, "work", "guards_new.txt"), "wb").write(g2)

# 1. embedded blob
open(os.path.join(files_dir, new_guards), "wb").write(g2)

# 2. index.txt
idx_path = os.path.join(files_dir, "index.txt")
idx = open(idx_path, "rb").read()
line = ("%s %d\n" % (new_guards, len(g2))).encode()
if new_guards.encode() not in idx:
    idx += line
    open(idx_path, "wb").write(idx)
    print("index.txt: appended", line.decode().strip())
else:
    print("index.txt: already present")

# 3. set file
set_path = os.path.join(assets, "sets", "lineage-a16.sha256")
s = open(set_path, "rb").read()
old_s = ("%s  guards.txt\n" % OLD_GUARDS).encode()
new_s = ("%s  guards.txt\n" % new_guards).encode()
assert s.count(old_s) == 1, s.count(old_s)
s = s.replace(old_s, new_s)
open(set_path, "wb").write(s)
set_sha = hashlib.sha256(s).hexdigest()
print("new lineage-a16.sha256 sha:", set_sha)

# 4. BuildConfig pin
bc = os.path.join(base, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
t = io.open(bc, "r", encoding="utf-8", newline="").read()
assert t.count(OLD_PIN) == 1, t.count(OLD_PIN)
t = t.replace(OLD_PIN, set_sha)
io.open(bc, "w", encoding="utf-8", newline="").write(t)
print("BuildConfig.SET_LINEAGE_A16_SHA256 updated")

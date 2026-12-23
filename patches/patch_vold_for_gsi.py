import io, os, hashlib, sys

base = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64"
src = r"C:\Users\user\OneOS-BRP-NX1M\work\vold_patched_patched.bin"

blob = open(src, "rb").read()
assert len(blob) == 1074408, len(blob)
new_sha = hashlib.sha256(blob).hexdigest()
print("new vold_patched sha:", new_sha)

# 1. new embedded blob
files_dir = os.path.join(base, "assets", "oneos", "files")
open(os.path.join(files_dir, new_sha), "wb").write(blob)

# 2. index.txt: add "<sha> <size>" line (LF)
idx_path = os.path.join(files_dir, "index.txt")
idx = io.open(idx_path, "r", encoding="utf-8", newline="").read()
line = "%s %d\n" % (new_sha, len(blob))
if new_sha not in idx:
    if not idx.endswith("\n"):
        idx += "\n"
    idx += line
    io.open(idx_path, "w", encoding="utf-8", newline="").write(idx)
    print("index.txt: appended", line.strip())
else:
    print("index.txt: already present")

# 3. sets/lineage-a16.sha256: swap the vold_patched hash
set_path = os.path.join(base, "assets", "oneos", "sets", "lineage-a16.sha256")
s = io.open(set_path, "r", encoding="utf-8", newline="").read()
old_line = "edcf391437b107dc9a86a5c1435c7aba9a572373344aa62d9c972c7ab2d36dc2  vold_patched"
new_line = new_sha + "  vold_patched"
assert s.count(old_line) == 1, s.count(old_line)
s = s.replace(old_line, new_line)
io.open(set_path, "w", encoding="utf-8", newline="").write(s)
print("lineage-a16.sha256: vold_patched ->", new_sha)

# 4. BuildConfig pin for lineage-a16.sha256
set_sha = hashlib.sha256(io.open(set_path, "rb").read()).hexdigest()
print("new lineage-a16.sha256 sha:", set_sha)
bc = os.path.join(base, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
t = io.open(bc, "r", encoding="utf-8", newline="").read()
old_pin = "348dffd104e98f0ec434425d79e389d69274e0259d6e6554dedc787cc53e6a8a"
assert t.count(old_pin) == 1, t.count(old_pin)
t = t.replace(old_pin, set_sha)
io.open(bc, "w", encoding="utf-8", newline="").write(t)
print("BuildConfig.SET_LINEAGE_A16_SHA256 updated")

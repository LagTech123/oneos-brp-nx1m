import hashlib, os, shutil

W = r"C:\Users\user\OneOS-BRP-NX1M\work"
NEW = os.path.join(W, "newset")
DEC = os.path.join(W, "decoded-0.5.64")
A = os.path.join(DEC, "assets", "oneos")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

# 1. set manifest
entries = []
for n in sorted(os.listdir(NEW)):
    p = os.path.join(NEW, n)
    entries.append((n, sha(p), os.path.getsize(p)))
man = "".join("%s  %s\n" % (s, n) for n, s, _ in entries)
man_path = os.path.join(A, "sets", "lineage-a16.sha256")
with open(man_path, "w", newline="\n") as f:
    f.write(man)
man_sha = hashlib.sha256(man.encode()).hexdigest()
print("manifest sha:", man_sha, "entries:", len(entries))

# 2. BuildConfig pin
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = open(bc, "r", newline="").read()
import re
s2 = re.sub(r'(SET_LINEAGE_A16_SHA256:Ljava/lang/String; = ")[0-9a-f]{64}(")', r"\g<1>" + man_sha + r"\g<2>", s)
assert s2 != s
open(bc, "w", newline="").write(s2)

# 3. index.txt: add missing hashes, embed guards.txt blob
idx_path = os.path.join(A, "files", "index.txt")
idx_lines = open(idx_path, "r", newline="").read().replace("\r\n", "\n").rstrip("\n").split("\n")
have = set(l.split()[0] for l in idx_lines if l.strip())
added = 0
for n, s_, sz in entries:
    if s_ not in have:
        idx_lines.append("%s %d" % (s_, sz))
        have.add(s_)
        added += 1
    blob = os.path.join(A, "files", s_)
    if n == "guards.txt":
        shutil.copyfile(os.path.join(NEW, n), blob)
with open(idx_path, "w", newline="\n") as f:
    f.write("\n".join(idx_lines) + "\n")
print("index lines added:", added, "total:", len(idx_lines))
print("guards blob sha:", sha(os.path.join(A, "files", sha(os.path.join(NEW, "guards.txt")))))

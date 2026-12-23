import io, os, hashlib, shutil

ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin12", "orig")
os.makedirs(ORIG, exist_ok=True)

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD = {
 "framework_patched.jar": "b5e76f50d86c5c7df0755df546cd49981cc7099855e184e5954efc5f5b07d498",
 "framework_patched_oneui8.jar": "da7da5165927a53111aaf60f069e608ef9fce3e3251065a9e05eeba6594d2d62",
 "framework_patched_oneui85.jar": "c3a3a5fe4257e4a88f8b6a9a770117e49a8bd020ff86dc8bbcff4b0c3c62815d",
}
OLD_GUARDS = "3aa4d49aee95e6c2fb9353db1b96ac8c0e85e232fa8acef1f6b86e2aa47f1755"
OLD_SET = "c531ddec13898976b63dd47585ae6ae3743401a0df6ff653c84403df9c36df40"

PATCH = os.path.join(ROOT, "work", "coloros", "patched")
NEW = {}
for name, o in OLD.items():
    p = os.path.join(PATCH, o + ".jar")
    b = open(p, "rb").read()
    s = sha_bytes(b)
    assert s != o
    NEW[name] = (s, len(b), b)
    print(name, o[:12], "->", s[:12], len(b))

for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/x9u-in-1105-a16.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali"]:
    backup(rel)

# ---- guards.txt
gp = os.path.join(ROOT, "work", "coloros", "set", OLD_GUARDS)
g = open(gp, "rb").read()
assert sha_bytes(g) == OLD_GUARDS
for name, o in OLD.items():
    assert g.count(o.encode()) == 1, (name, g.count(o.encode()))
    g = g.replace(o.encode(), NEW[name][0].encode())
NEW_GUARDS = sha_bytes(g)
assert NEW_GUARDS not in [OLD_GUARDS] + [v[0] for v in NEW.values()]
open(os.path.join(DEC, "assets", "oneos", "files", NEW_GUARDS), "wb").write(g)
print("guards.txt", OLD_GUARDS[:12], "->", NEW_GUARDS[:12], len(g))

# ---- blobs + index.txt
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert idx.endswith("\n")
add = []
for name in OLD:
    s, n, b = NEW[name]
    assert s not in idx
    open(os.path.join(DEC, "assets", "oneos", "files", s), "wb").write(b)
    add.append((s, n))
assert NEW_GUARDS not in idx
add.append((NEW_GUARDS, len(g)))
for s, n in add:
    idx += "%s %d\n" % (s, n)
wr(idx_path, idx)
print("index.txt +%d lines" % len(add))

# ---- x9u-in-1105-a16.sha256
mp = os.path.join(DEC, "assets", "oneos", "sets", "x9u-in-1105-a16.sha256")
assert sha(mp) == OLD_SET, sha(mp)
m = rd(mp)
rows = []
seen = set()
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n in NEW:
        h = NEW[n][0]; seen.add(n)
    elif n == "guards.txt":
        h = NEW_GUARDS; seen.add(n)
    rows.append((n, h))
assert len(seen) == 4, seen
assert len(rows) == 56, len(rows)
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SET = sha(mp)
print("x9u-in-1105-a16.sha256", OLD_SET[:12], "->", NEW_SET, len(rows), "entries")

# ---- BuildConfig
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = rd(bc)
assert s.count('SET_X9U_IN_1105_A16_SHA256:Ljava/lang/String; = "%s"' % OLD_SET) == 1
s = s.replace('SET_X9U_IN_1105_A16_SHA256:Ljava/lang/String; = "%s"' % OLD_SET,
              'SET_X9U_IN_1105_A16_SHA256:Ljava/lang/String; = "%s"' % NEW_SET)
wr(bc, s)
print("BuildConfig SET_X9U_IN_1105_A16_SHA256 updated")
print("SUMMARY")
print("NEW_SET", NEW_SET)
print("NEW_GUARDS", NEW_GUARDS)
for n, (s2, l2, _) in NEW.items(): print(n, s2, l2)

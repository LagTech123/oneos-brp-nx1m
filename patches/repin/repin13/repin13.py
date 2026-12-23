import io, os, hashlib, shutil

ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin13", "orig")
os.makedirs(ORIG, exist_ok=True)

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_SVC = "8ce1c46c55b6ec8bcb5701cfb41c3fe305c31c0dc7011f03cb5369cb5c466751"
OLD_GUARDS = "0864fee4014113a63bed406c3bc8d03b5d4b36bcfc57234227c65b1dc75e9662"
OLD_SET = "5b029702253f531ec63e54fb26fed65a844cd0b1b5a4e96b8ef807d0af279fed"

svc = os.path.join(ROOT, "work", "coloros", "patched", "services_patched.jar")
b = open(svc, "rb").read()
NEW_SVC = sha_bytes(b)
assert NEW_SVC != OLD_SVC
print("services_patched.jar", OLD_SVC[:12], "->", NEW_SVC[:12], len(b))

for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/x9u-in-1105-a16.sha256",
            "assets/oneos/files/" + OLD_GUARDS,
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali"]:
    backup(rel)

# guards
gp = os.path.join(DEC, "assets", "oneos", "files", OLD_GUARDS)
g = open(gp, "rb").read()
assert sha_bytes(g) == OLD_GUARDS
assert g.count(OLD_SVC.encode()) == 1
g = g.replace(OLD_SVC.encode(), NEW_SVC.encode())
NEW_GUARDS = sha_bytes(g)
open(os.path.join(DEC, "assets", "oneos", "files", NEW_GUARDS), "wb").write(g)
print("guards.txt", OLD_GUARDS[:12], "->", NEW_GUARDS[:12], len(g))

# blobs + index
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert idx.endswith("\n")
add = [(NEW_SVC, len(b)), (NEW_GUARDS, len(g))]
for s, n in add:
    assert s not in idx, s
    idx += "%s %d\n" % (s, n)
wr(idx_path, idx)
open(os.path.join(DEC, "assets", "oneos", "files", NEW_SVC), "wb").write(b)
print("index.txt +2")

# manifest
mp = os.path.join(DEC, "assets", "oneos", "sets", "x9u-in-1105-a16.sha256")
assert sha(mp) == OLD_SET, sha(mp)
m = rd(mp)
rows = []
seen = set()
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "services_patched.jar": h = NEW_SVC; seen.add(n)
    elif n == "guards.txt": h = NEW_GUARDS; seen.add(n)
    rows.append((n, h))
assert seen == {"services_patched.jar", "guards.txt"}, seen
assert len(rows) == 56
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SET = sha(mp)
print("x9u-in-1105-a16.sha256", OLD_SET[:12], "->", NEW_SET)

# BuildConfig
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = rd(bc)
assert s.count('SET_X9U_IN_1105_A16_SHA256:Ljava/lang/String; = "%s"' % OLD_SET) == 1
s = s.replace('SET_X9U_IN_1105_A16_SHA256:Ljava/lang/String; = "%s"' % OLD_SET,
              'SET_X9U_IN_1105_A16_SHA256:Ljava/lang/String; = "%s"' % NEW_SET)
wr(bc, s)
print("SUMMARY")
print("NEW_SET", NEW_SET)
print("NEW_GUARDS", NEW_GUARDS)
print("NEW_SVC", NEW_SVC, len(b))

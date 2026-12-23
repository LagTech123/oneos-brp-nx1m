import io, os, hashlib, shutil
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin16", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_SVC = "0d2446558b5556ebfe18edd9a5f4cd90dfb505bce9447103afa0f869b118f679"
NEW_SVC = "a12c5c3b6da2dede2f7baab91d45e8eda9bbc972e5c3b082235c0e516ac88b28"
NEW_SIZE = 31534539
jar = os.path.join(ROOT, "work", "oneui95", "services_patched.jar")
b = open(jar, "rb").read()
assert len(b) == NEW_SIZE and sha_bytes(b) == NEW_SVC, (len(b), sha_bytes(b))

for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/oneui95-a16.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali"]:
    backup(rel)

# index.txt: add new blob (sha size)
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert idx.endswith("\n")
if ("%s " % NEW_SVC) not in idx:
    idx += "%s %d\n" % (NEW_SVC, NEW_SIZE)
    wr(idx_path, idx)
print("index ok")

# set manifest
mp = os.path.join(DEC, "assets", "oneos", "sets", "oneui95-a16.sha256")
OLD_SET_SHA = sha(mp)
print("old set sha", OLD_SET_SHA)
m = rd(mp)
rows = []
seen = False
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "services_patched.jar":
        assert h == OLD_SVC, h
        h = NEW_SVC; seen = True
    rows.append((n, h))
assert seen and len(rows) == 63, len(rows)
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SET_SHA = sha(mp)
print("new set sha", NEW_SET_SHA)
assert NEW_SET_SHA != OLD_SET_SHA

# BuildConfig
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = rd(bc)
oldf = 'SET_ONEUI95_A16_SHA256:Ljava/lang/String; = "%s"' % OLD_SET_SHA
assert s.count(oldf) == 1, s.count(oldf)
s = s.replace(oldf, 'SET_ONEUI95_A16_SHA256:Ljava/lang/String; = "%s"' % NEW_SET_SHA)
wr(bc, s)
print("BuildConfig SET_ONEUI95_A16_SHA256 ->", NEW_SET_SHA)

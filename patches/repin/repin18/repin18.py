import io, os, hashlib, shutil
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin18", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD = "63eccdd6c8431731b85eac7aed8423459d494800413dee1c3906f3c4558f748f"
OLD_SCRIPTS = "5a611b0105ef161453c5dc2cfc396b4fa2f18b9518eca24f6d7d3b220b357cd3"
src = os.path.join(ROOT, "work", "oneui95_audio", "guest_prepare_new.sh")
b = open(src, "rb").read()
NEW = sha_bytes(b)
print("guest_prepare.sh", OLD[:12], "->", NEW[:12], len(b))
assert NEW == "a852cf267c4407fc4e8784cbf7821a007ad8d25adfc1f7ed62a9c2631d3bf6c7"

for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
            "smali_classes8/com/fahadali/oneos/session/AppAssets.smali"]:
    backup(rel)

# new blob
open(os.path.join(DEC, "assets", "oneos", "files", NEW), "wb").write(b)

# index
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert idx.endswith("\n")
assert ("%s " % OLD) in idx
if ("%s " % NEW) not in idx:
    idx += "%s %d\n" % (NEW, len(b))
    wr(idx_path, idx)
print("index ok")

# scripts manifest
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
cur = sha(mp)
assert cur == OLD_SCRIPTS, cur
m = rd(mp)
rows = []
seen = False
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "guest_prepare.sh":
        assert h == OLD, h
        h = NEW; seen = True
    rows.append((n, h))
assert seen and len(rows) == 51, len(rows)
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SCRIPTS = sha(mp)
print("scripts.sha256 ->", NEW_SCRIPTS)
assert NEW_SCRIPTS != OLD_SCRIPTS

# BuildConfig
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = rd(bc)
oldf = 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % OLD_SCRIPTS
assert s.count(oldf) == 1, s.count(oldf)
s = s.replace(oldf, 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % NEW_SCRIPTS)
wr(bc, s)
print("BuildConfig SCRIPTS_SHA256 ->", NEW_SCRIPTS)

# AppAssets.smali (const-string for the "scripts" set id)
aa = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali")
s = rd(aa)
assert s.count('const-string v0, "%s"' % OLD_SCRIPTS) == 1, s.count('const-string v0, "%s"' % OLD_SCRIPTS)
s = s.replace('const-string v0, "%s"' % OLD_SCRIPTS, 'const-string v0, "%s"' % NEW_SCRIPTS)
wr(aa, s)
print("AppAssets.smali const-string ->", NEW_SCRIPTS)

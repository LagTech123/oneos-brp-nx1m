import io, os, hashlib, shutil
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin15", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD = "f9f7d3251bd59d64f63a21e19008cf77fee0cbcaa0fbd171f65a82d881a73d72"
OLD_SCRIPTS = "55552683f73abcc3e48a94218c6387d1a7e3225c4cc9a263e70aa8677f743e2a"
src = os.path.join(ROOT, "work", "oneui2", "guest_prepare.patched.sh")
b = open(src, "rb").read()
NEW = sha_bytes(b)
print("guest_prepare.sh", OLD[:12], "->", NEW[:12], len(b))
assert NEW == "63eccdd6c8431731b85eac7aed8423459d494800413dee1c3906f3c4558f748f"

for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali"]:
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
if cur == OLD_SCRIPTS:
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
    cur = sha(mp)
    print("scripts.sha256 ->", cur)
NEW_SCRIPTS = cur
assert NEW_SCRIPTS != OLD_SCRIPTS

# BuildConfig
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = rd(bc)
oldf = 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % OLD_SCRIPTS
if oldf in s:
    assert s.count(oldf) == 1
    s = s.replace(oldf, 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % NEW_SCRIPTS)
    wr(bc, s)
    print("BuildConfig SCRIPTS_SHA256 ->", NEW_SCRIPTS)
else:
    assert ('SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % NEW_SCRIPTS) in s
    print("BuildConfig already", NEW_SCRIPTS)

import io, os, hashlib, shutil, subprocess
ROOT = r"C:\Users\user\OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin32", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_GP = "219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a"
OLD_SCRIPTS = "ce995f19c5fc9bccbaa09e925d82c5fda7ad5847d04c1bfc09ff399830b8e203"

gp = open(os.path.join(ROOT, "work/repin32/guest_prepare_img.sh"), "rb").read()
NEW_GP = sha_bytes(gp)
assert NEW_GP == "99a3051dea52771837cbab2859ffcf3cec5ccdfb7606514baa199205551a2a08" and len(gp) == 1194503, (NEW_GP, len(gp))

files = ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
         "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
         "smali_classes8/com/fahadali/oneos/session/AppAssets.smali"]
for rel in files: backup(rel)

# 1. blob + index.txt
open(os.path.join(DEC, "assets", "oneos", "files", NEW_GP), "wb").write(gp)
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert ("%s 868359\n" % OLD_GP) in idx
if ("%s " % NEW_GP) not in idx:
    if not idx.endswith("\n"): idx += "\n"
    idx += "%s %d\n" % (NEW_GP, len(gp))
wr(idx_path, idx)
print("index.txt rows:", len(idx.strip().split("\n")))

# 2. scripts.sha256
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(mp) == OLD_SCRIPTS, sha(mp)
m = rd(mp); rows = []; seen = False
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "guest_prepare.sh":
        assert h == OLD_GP, h; h = NEW_GP; seen = True
    rows.append((n, h))
assert seen and len(rows) == 55, (seen, len(rows))
names = [n for n, _ in rows]
assert names == sorted(names), "scripts.sha256 not sorted"
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SCRIPTS = sha(mp)
print("scripts.sha256 ->", NEW_SCRIPTS, "rows", len(rows))

# 3. BuildConfig.smali
bc = os.path.join(DEC, "smali_classes7/com/fahadali/oneos/BuildConfig.smali")
s = rd(bc)
old = 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % OLD_SCRIPTS
assert s.count(old) == 1, s.count(old)
s = s.replace(old, 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % NEW_SCRIPTS)
wr(bc, s)

# 4. AppAssets.smali
aa = os.path.join(DEC, "smali_classes8/com/fahadali/oneos/session/AppAssets.smali")
s = rd(aa)
oldc = 'const-string v0, "%s"' % OLD_SCRIPTS
assert s.count(oldc) == 1, s.count(oldc)
s = s.replace(oldc, 'const-string v0, "%s"' % NEW_SCRIPTS)
wr(aa, s)

# 5. sanity: no stale references to old scripts sha / old guest_prepare blob in smali
for name, pat in (("SCRIPTS_SHA256", OLD_SCRIPTS), ("guest_prepare blob", OLD_GP)):
    out = subprocess.run(["grep", "-rl", pat, os.path.join(DEC, "smali_classes2"), os.path.join(DEC, "smali_classes7"), os.path.join(DEC, "smali_classes8")], capture_output=True, text=True)
    print("old %s refs left:" % name, out.stdout.strip() or "none")
    assert out.stdout.strip() == ""
print("ALL OK")

import io, os, hashlib, shutil
ROOT = "/mnt/c/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin31", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_GS = "dac593da8b4b0f30afc055f32dacf6a2659273f911adb051c690012a5f51d3c0"
OLD_SCRIPTS = "d377d63a8ba6ec51aa0ff50e6e95ef3f512975248ba50c1848087d768c900532"

gs = open(os.path.join(ROOT, "work/repin31/guest_start_sfretry.sh"), "rb").read()
NEW_GS = sha_bytes(gs)
assert NEW_GS == "df0c76ccf3ff31c8b8d7d525b4d8bfa741c84865708ed46fae92069b7f791892" and len(gs) == 266225, (NEW_GS, len(gs))

files = ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
         "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
         "smali_classes8/com/fahadali/oneos/session/AppAssets.smali"]
for rel in files: backup(rel)

# 1. blob + index.txt
open(os.path.join(DEC, "assets", "oneos", "files", NEW_GS), "wb").write(gs)
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert ("%s 264801\n" % OLD_GS) in idx
if ("%s " % NEW_GS) not in idx:
    if not idx.endswith("\n"): idx += "\n"
    idx += "%s %d\n" % (NEW_GS, len(gs))
wr(idx_path, idx)
print("index.txt rows:", len(idx.strip().split("\n")))

# 2. scripts.sha256
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(mp) == OLD_SCRIPTS, sha(mp)
m = rd(mp); rows = []; seen = False
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "guest_start.sh":
        assert h == OLD_GS, h; h = NEW_GS; seen = True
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

# 5. sanity: no stale reference to old scripts sha in smali
import subprocess
out = subprocess.run(["grep", "-rl", OLD_SCRIPTS, os.path.join(DEC, "smali_classes2"), os.path.join(DEC, "smali_classes7"), os.path.join(DEC, "smali_classes8")], capture_output=True, text=True)
print("old SCRIPTS_SHA256 refs left:", out.stdout.strip() or "none")
assert out.stdout.strip() == ""
print("ALL OK")

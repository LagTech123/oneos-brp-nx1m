import io, os, hashlib, shutil
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin23", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_SCRIPTS = "233cfc3e84a9004e1ca2625861f532bb59c2f82019ce7c83fa964704e1188613"
OLD_SW = "908c9fc468134755293242196132befa95d065fd7cdd0a6bb0ea2f32618fb6db"
b = open(os.path.join(ROOT, "work", "repin23", "oneos_switch.sh"), "rb").read()
NEW = sha_bytes(b)
assert NEW == "0df115d57663a29084258e1c725407cdcb99076cb5092e8f88839592e79e0e89", NEW
for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
            "smali_classes8/com/fahadali/oneos/session/AppAssets.smali"]:
    backup(rel)
open(os.path.join(DEC, "assets", "oneos", "files", NEW), "wb").write(b)
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert ("%s " % OLD_SW) in idx
if ("%s " % NEW) not in idx:
    if not idx.endswith("\n"): idx += "\n"
    idx += "%s %d\n" % (NEW, len(b)); wr(idx_path, idx)
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(mp) == OLD_SCRIPTS, sha(mp)
m = rd(mp); rows = []; seen = False
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "oneos_switch.sh":
        assert h == OLD_SW, h; h = NEW; seen = True
    rows.append((n, h))
assert seen and len(rows) == 52, len(rows)
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SCRIPTS = sha(mp); print("scripts.sha256 ->", NEW_SCRIPTS)
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = rd(bc); oldf = 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % OLD_SCRIPTS
assert s.count(oldf) == 1; s = s.replace(oldf, 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % NEW_SCRIPTS); wr(bc, s)
aa = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali")
s = rd(aa); oldc = 'const-string v0, "%s"' % OLD_SCRIPTS
assert s.count(oldc) == 1; s = s.replace(oldc, 'const-string v0, "%s"' % NEW_SCRIPTS); wr(aa, s)
print("BuildConfig + AppAssets ->", NEW_SCRIPTS)
print("oneos_switch bytes", len(b), "sha", NEW)

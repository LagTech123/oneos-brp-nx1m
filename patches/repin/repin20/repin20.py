import io, os, hashlib, shutil
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin20", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_SCRIPTS = "d70fed0e0e99c8d8d1a9d2696696f39b1aeaf07c3cb02eeb7cfe6d486395a82f"
OLD_GP = "5096c842d862dee3895ef4397a2b81bb5592af8da35b771a5ec531b3925d9730"
b = open(os.path.join(ROOT, "work", "oneui95_audio", "guest_prepare_netd2.sh"), "rb").read()
NEW = sha_bytes(b)
assert NEW == "be32ca7d279a11c3e4d40a495a1567ce2b45a1bb0ab9a8645ecfbdede836bf64"
for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
            "smali_classes8/com/fahadali/oneos/session/AppAssets.smali"]:
    backup(rel)
open(os.path.join(DEC, "assets", "oneos", "files", NEW), "wb").write(b)
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert ("%s " % OLD_GP) in idx
if ("%s " % NEW) not in idx:
    idx += "%s %d\n" % (NEW, len(b)); wr(idx_path, idx)
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(mp) == OLD_SCRIPTS, sha(mp)
m = rd(mp); rows = []; seen = False
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "guest_prepare.sh":
        assert h == OLD_GP, h; h = NEW; seen = True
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

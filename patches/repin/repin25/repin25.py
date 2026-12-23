import io, os, hashlib, shutil
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin25", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_SCRIPTS = "baef7bbc33fc7b61bdc12c9d0e13dbafb5c8d7afdaeaab3e16cc013ee865dda5"
OLD_RET = "b27fb246aa846457f558a570e856e1c755d341499f3d6ad7d8bab3278ee9fa8c"
b = open(os.path.join(ROOT, "work", "repin25", "return_to_oneui_patched.sh"), "rb").read()
NEW = sha_bytes(b)
assert NEW == "756aa695a93d5fbed1453a7c04b126ef29c9a96cc9f4e7b2f9e1e033116191a5", NEW
for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
            "smali_classes8/com/fahadali/oneos/session/AppAssets.smali"]:
    backup(rel)
open(os.path.join(DEC, "assets", "oneos", "files", NEW), "wb").write(b)
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert ("%s " % OLD_RET) in idx
if ("%s " % NEW) not in idx:
    if not idx.endswith("\n"): idx += "\n"
    idx += "%s %d\n" % (NEW, len(b)); wr(idx_path, idx)
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(mp) == OLD_SCRIPTS, sha(mp)
m = rd(mp); rows = []; seen = False
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "return_to_oneui.sh":
        assert h == OLD_RET, h; h = NEW; seen = True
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
print("return_to_oneui bytes", len(b), "sha", NEW)

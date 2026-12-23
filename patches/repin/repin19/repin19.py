import io, os, hashlib, shutil
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin19", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_SCRIPTS = "30e677c6f2f0f5b44ac5e9b0c8e86e27d28f6f44c2f6269966c90449f60b9ec4"
OLD_GP = "a852cf267c4407fc4e8784cbf7821a007ad8d25adfc1f7ed62a9c2631d3bf6c7"
OLD_RT = "da9002004b3d31a44c59a74248c87299f1b7d073ccf5e50d0e9fb65ba5446323"

gp = open(os.path.join(ROOT, "work", "oneui95_audio", "guest_prepare_netd.sh"), "rb").read()
rt = open(os.path.join(ROOT, "work", "ret13", "return_to_oneui_netd.sh"), "rb").read()
ng = open(os.path.join(ROOT, "work", "crash6", "libnetd_patched.so"), "rb").read()
GP = sha_bytes(gp); RT = sha_bytes(rt); NG = sha_bytes(ng)
print("guest_prepare.sh ->", GP, len(gp))
print("return_to_oneui.sh ->", RT, len(rt))
print("oneos_libnetd_updatable.so ->", NG, len(ng))
assert GP == "5096c842d862dee3895ef4397a2b81bb5592af8da35b771a5ec531b3925d9730"
assert RT == "3b3964762a11f5d790c710069ab19a462e5a1452fb366283b9c6d613649bc1a1"
assert NG == "c7d93543e872cca7a01b740419cc911a76c94d9b8eeda46cd966647dc165827a" and len(ng) == 102936

for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
            "smali_classes8/com/fahadali/oneos/session/AppAssets.smali"]:
    backup(rel)

# blobs
for b, h in [(gp, GP), (rt, RT), (ng, NG)]:
    open(os.path.join(DEC, "assets", "oneos", "files", h), "wb").write(b)

# index
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert idx.endswith("\n")
assert ("%s " % OLD_GP) in idx and ("%s " % OLD_RT) in idx
for b, h in [(gp, GP), (rt, RT), (ng, NG)]:
    if ("%s " % h) not in idx:
        idx += "%s %d\n" % (h, len(b))
wr(idx_path, idx)
print("index ok")

# scripts manifest
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(mp) == OLD_SCRIPTS, sha(mp)
m = rd(mp)
rows = []
seen_gp = seen_rt = False
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "guest_prepare.sh":
        assert h == OLD_GP, h; h = GP; seen_gp = True
    elif n == "return_to_oneui.sh":
        assert h == OLD_RT, h; h = RT; seen_rt = True
    rows.append((n, h))
assert seen_gp and seen_rt and len(rows) == 51, len(rows)
rows.append(("oneos_libnetd_updatable.so", NG))
rows.sort(key=lambda r: r[0])
assert len(rows) == 52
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

# AppAssets.smali
aa = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali")
s = rd(aa)
oldc = 'const-string v0, "%s"' % OLD_SCRIPTS
assert s.count(oldc) == 1, s.count(oldc)
s = s.replace(oldc, 'const-string v0, "%s"' % NEW_SCRIPTS)
wr(aa, s)
print("AppAssets.smali const-string ->", NEW_SCRIPTS)

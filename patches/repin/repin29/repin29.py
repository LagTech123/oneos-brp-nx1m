import io, os, hashlib, shutil
ROOT = "/mnt/c/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin29", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_SCRIPTS = "b9a18952744242653756a8743ff6a0503a7c0dea6cc0abdc49e0e42087ae016d"
OLD_GP = "a17b771126b81c11c727d79eb6eef201b81e70c78f039842a5a4f7022c65a0f5"
NEW_GP = "219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a"
OLD_ROOT = "af08e8caa50538e217eee450e544b8043acf09d333f8c56694d27c781d6c3559"
OLD_ROOT_LEN = 0x32cd0

gp = open(os.path.join(ROOT, "work", "repin29", "guest_prepare_battery.sh"), "rb").read()
assert sha_bytes(gp) == NEW_GP and len(gp) == 868359, (sha_bytes(gp), len(gp))
odex = open(os.path.join(ROOT, "work", "run32", "SystemUI.odex"), "rb").read()
vdex = open(os.path.join(ROOT, "work", "run32", "SystemUI.vdex"), "rb").read()
ODEX_SHA = sha_bytes(odex); VDEX_SHA = sha_bytes(vdex)
assert ODEX_SHA == "0e8cd8503c2b5f8459f63eceff567ee2d2fbed99f34d53ce09fbe01396581a32" and len(odex) == 623360
assert VDEX_SHA == "44f58006181c0144388bf0cea1771dfc7864568997faef2694e7a1218d120524" and len(vdex) == 1506472
ODEX_NAME = "oneos_sysui_oat.odex"; VDEX_NAME = "oneos_sysui_oat.vdex"

files = ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
         "assets/root/oneos_root.sh",
         "smali_classes2/com/fahadali/oneos/core/root/RootScript.smali",
         "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
         "smali_classes8/com/fahadali/oneos/session/AppAssets.smali",
         "smali_classes8/com/fahadali/oneos/session/RootVerbs.smali"]
for rel in files: backup(rel)

# 1. blobs
for b, h in [(gp, NEW_GP), (odex, ODEX_SHA), (vdex, VDEX_SHA)]:
    open(os.path.join(DEC, "assets", "oneos", "files", h), "wb").write(b)
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert ("%s " % OLD_GP) in idx
for b, h in [(gp, NEW_GP), (odex, ODEX_SHA), (vdex, VDEX_SHA)]:
    if ("%s " % h) not in idx:
        if not idx.endswith("\n"): idx += "\n"
        idx += "%s %d\n" % (h, len(b))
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
assert seen and len(rows) == 53, (seen, len(rows))
names = [n for n, _ in rows]
for n, h in [(ODEX_NAME, ODEX_SHA), (VDEX_NAME, VDEX_SHA)]:
    assert n not in names
    rows.append((n, h))
rows.sort(key=lambda r: r[0])
assert len(rows) == 55
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SCRIPTS = sha(mp)
print("scripts.sha256 ->", NEW_SCRIPTS, "rows", len(rows))

# 3. oneos_root.sh SCRIPTS whitelist + new sha/len
rp = os.path.join(DEC, "assets", "root", "oneos_root.sh")
r = rd(rp)
assert sha(rp) == OLD_ROOT and os.path.getsize(rp) == OLD_ROOT_LEN
oldw = 'oneos_libnetd_updatable.so"\n'
assert r.count(oldw) == 1, r.count(oldw)
r = r.replace(oldw, 'oneos_libnetd_updatable.so %s %s"\n' % (ODEX_NAME, VDEX_NAME))
wr(rp, r)
rb = r.encode("utf-8")
NEW_ROOT = sha_bytes(rb); NEW_ROOT_LEN = len(rb)
print("oneos_root.sh ->", NEW_ROOT, NEW_ROOT_LEN, hex(NEW_ROOT_LEN))

# 4. RootScript.smali array (CRLF!)
rs = os.path.join(DEC, "smali_classes2", "com", "fahadali", "oneos", "core", "root", "RootScript.smali")
s = rd(rs)
assert "\r\n" in s
oldcnt = "    const/16 v0, 0x33\r\n"
assert s.count(oldcnt) == 1, s.count(oldcnt)
s = s.replace(oldcnt, "    const/16 v0, 0x35\r\n", 1)
k = s.index('const-string v1, "oneos_libnetd_updatable.so"')
j = s.index("    .line 193\r\n", k)
ins = ("    const-string v1, \"%s\"\r\n\r\n    const/16 v2, 0x33\r\n\r\n    aput-object v1, v0, v2\r\n\r\n"
       "    .line 194\r\n    nop\r\n\r\n"
       "    const-string v1, \"%s\"\r\n\r\n    const/16 v2, 0x34\r\n\r\n    aput-object v1, v0, v2\r\n\r\n"
       "    .line 194\r\n    nop\r\n\r\n") % (ODEX_NAME, VDEX_NAME)
s = s[:j] + ins + s[j:]
wr(rs, s)
print("RootScript.smali: 0x33 -> 0x35, entries 0x33/0x34 added")

# 5. BuildConfig.smali
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = rd(bc)
for old, new in [
    ('SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % OLD_SCRIPTS, 'SCRIPTS_SHA256:Ljava/lang/String; = "%s"' % NEW_SCRIPTS),
    ("ROOT_SCRIPT_BYTES:J = 0x%xL" % OLD_ROOT_LEN, "ROOT_SCRIPT_BYTES:J = 0x%xL" % NEW_ROOT_LEN),
    ('ROOT_SCRIPT_SHA256:Ljava/lang/String; = "%s"' % OLD_ROOT, 'ROOT_SCRIPT_SHA256:Ljava/lang/String; = "%s"' % NEW_ROOT),
]:
    assert s.count(old) == 1, (old, s.count(old))
    s = s.replace(old, new)
wr(bc, s)
print("BuildConfig updated")

# 6. AppAssets.smali
aa = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali")
s = rd(aa)
oldc = 'const-string v0, "%s"' % OLD_SCRIPTS
assert s.count(oldc) == 1, s.count(oldc)
s = s.replace(oldc, 'const-string v0, "%s"' % NEW_SCRIPTS)
assert s.count(OLD_ROOT) == 2, s.count(OLD_ROOT)
s = s.replace(OLD_ROOT, NEW_ROOT)
oldlen = "const-wide/32 v3, 0x%x" % OLD_ROOT_LEN
assert s.count(oldlen) == 1, s.count(oldlen)
s = s.replace(oldlen, "const-wide/32 v3, 0x%x" % NEW_ROOT_LEN)
wr(aa, s)
print("AppAssets updated")

# 7. RootVerbs.smali
rv = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "RootVerbs.smali")
s = rd(rv)
assert s.count(OLD_ROOT) == 1, s.count(OLD_ROOT)
s = s.replace(OLD_ROOT, NEW_ROOT)
oldlen = "const-wide/32 v7, 0x%x" % OLD_ROOT_LEN
assert s.count(oldlen) == 1, s.count(oldlen)
s = s.replace(oldlen, "const-wide/32 v7, 0x%x" % NEW_ROOT_LEN)
wr(rv, s)
print("RootVerbs updated")

print("ALL OK")

import io, os, hashlib, shutil
ROOT = "/mnt/c/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin30", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_ROOT = "24df1f13c74bce3487dfa3ece88ff238c160524a3020b5e8b2db17af30de24ab"
OLD_ROOT_LEN = 0x32cfa
RRO = "OneOSFrameworkResBrightnessRRO.apk"

for rel in ["assets/root/oneos_root.sh",
            "smali_classes2/com/fahadali/oneos/core/root/RootScript.smali",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
            "smali_classes8/com/fahadali/oneos/session/AppAssets.smali",
            "smali_classes8/com/fahadali/oneos/session/RootVerbs.smali"]:
    backup(rel)

# 1. RootScript.smali: 0x35 -> 0x36, add RRO at 0x35
rs = os.path.join(DEC, "smali_classes2/com/fahadali/oneos/core/root/RootScript.smali")
s = rd(rs)
assert s.count("    const/16 v0, 0x35\r\n") == 1
s = s.replace("    const/16 v0, 0x35\r\n", "    const/16 v0, 0x36\r\n", 1)
k = s.index('const-string v1, "oneos_sysui_oat.vdex"')
j = s.index("    .line 193\r\n", k)
ins = ("    const-string v1, \"%s\"\r\n\r\n    const/16 v2, 0x35\r\n\r\n    aput-object v1, v0, v2\r\n\r\n"
       "    .line 194\r\n    nop\r\n\r\n") % RRO
s = s[:j] + ins + s[j:]
wr(rs, s)
print("RootScript: 0x35 -> 0x36, entry 0x35 =", RRO)

# 2. oneos_root.sh SCRIPTS whitelist
rp = os.path.join(DEC, "assets/root/oneos_root.sh")
r = rd(rp)
assert sha(rp) == OLD_ROOT and os.path.getsize(rp) == OLD_ROOT_LEN
oldw = 'oneos_sysui_oat.vdex"\n'
assert r.count(oldw) == 1, r.count(oldw)
r = r.replace(oldw, 'oneos_sysui_oat.vdex %s"\n' % RRO)
wr(rp, r)
rb = r.encode("utf-8")
NEW_ROOT = sha_bytes(rb); NEW_ROOT_LEN = len(rb)
print("oneos_root.sh ->", NEW_ROOT, NEW_ROOT_LEN, hex(NEW_ROOT_LEN))

# 3. BuildConfig
bc = os.path.join(DEC, "smali_classes7/com/fahadali/oneos/BuildConfig.smali")
s = rd(bc)
for old, new in [
    ("ROOT_SCRIPT_BYTES:J = 0x%xL" % OLD_ROOT_LEN, "ROOT_SCRIPT_BYTES:J = 0x%xL" % NEW_ROOT_LEN),
    ('ROOT_SCRIPT_SHA256:Ljava/lang/String; = "%s"' % OLD_ROOT, 'ROOT_SCRIPT_SHA256:Ljava/lang/String; = "%s"' % NEW_ROOT),
]:
    assert s.count(old) == 1, old
    s = s.replace(old, new)
wr(bc, s)

# 4. AppAssets
aa = os.path.join(DEC, "smali_classes8/com/fahadali/oneos/session/AppAssets.smali")
s = rd(aa)
assert s.count(OLD_ROOT) == 2
s = s.replace(OLD_ROOT, NEW_ROOT)
oldlen = "const-wide/32 v3, 0x%x" % OLD_ROOT_LEN
assert s.count(oldlen) == 1
s = s.replace(oldlen, "const-wide/32 v3, 0x%x" % NEW_ROOT_LEN)
wr(aa, s)

# 5. RootVerbs
rv = os.path.join(DEC, "smali_classes8/com/fahadali/oneos/session/RootVerbs.smali")
s = rd(rv)
assert s.count(OLD_ROOT) == 1
s = s.replace(OLD_ROOT, NEW_ROOT)
oldlen = "const-wide/32 v7, 0x%x" % OLD_ROOT_LEN
assert s.count(oldlen) == 1
s = s.replace(oldlen, "const-wide/32 v7, 0x%x" % NEW_ROOT_LEN)
wr(rv, s)

# 6. verify manifest names == SCRIPTS (parsed from smali) + host_installd_a16.txt
import re
sm = io.open(rs, newline="").read()
i = sm.index("const/16 v0, 0x36")
j2 = sm.index("invoke-static {v0}, Lkotlin/collections/CollectionsKt;->listOf", i)
blk = sm[i:j2]
entries = re.findall(r"const-string v\d+, \"([^\"]+)\"", blk)
m = io.open(os.path.join(DEC, "assets/oneos/sets/scripts.sha256")).read().split("\n")
names = [l.split("  ")[1] for l in m if l.strip()]
print("SCRIPTS entries:", len(entries), "manifest rows:", len(names))
assert len(entries) == 54, len(entries)
assert set(names) == set(entries) | {"host_installd_a16.txt"}, (set(names) - set(entries), set(entries) - set(names))
print("script list check OK: manifest == SCRIPTS + host_installd_a16.txt")
print("ALL OK")

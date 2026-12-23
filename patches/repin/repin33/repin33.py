import io, os, hashlib, shutil, subprocess
ROOT = r"C:\Users\user\OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin33", "orig")
os.makedirs(ORIG, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_RT = "3d5e61f5a2831be2eb7202bfaef03ebd852b8662aa8852cd5b01ff77396f86b4"
OLD_BUNDLE = "32b5c1758b27583b569066c23cc00e1fd8baa7812db83057b83d8844e1adbf5c"
OLD_SCRIPTS = "60aa082f400a05822e589d617d71ed2e5b340765898ad32223845e1d558c6f60"

rt = open(os.path.join(ROOT, "work/repin33/guest_runtime_new.sh"), "rb").read()
NEW_RT = sha_bytes(rt)
assert NEW_RT == "49dc2b411bcf5fba4e946a23430a2a69b6bf0fd480c339c12c5598d80bbd44be" and len(rt) == 27348, (NEW_RT, len(rt))
bundle = open(os.path.join(ROOT, "work/hmd/guest_vector_3120.bundle"), "rb").read()
NEW_BUNDLE = sha_bytes(bundle)
assert NEW_BUNDLE == "814024bc6b652562ec0251342c3c8c598ea2b842d73d79dd6b5a170a25fde2e2" and len(bundle) == 10714122, (NEW_BUNDLE, len(bundle))
# bundle must carry module.prop versionCode 3120, matching guest_runtime.sh vector_bundle_code
assert b"\nversionCode=3120\n" in bundle and b"vector_bundle_code=3120\n" in rt

files = ["assets/oneos/files/index.txt", "assets/oneos/sets/scripts.sha256",
         "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
         "smali_classes8/com/fahadali/oneos/session/AppAssets.smali",
         "assets/oneos/files/" + OLD_RT, "assets/oneos/files/" + OLD_BUNDLE]
for rel in files: backup(rel)

# 1. blobs + index.txt: replace old rows with new ones (remove old blobs)
fdir = os.path.join(DEC, "assets", "oneos", "files")
open(os.path.join(fdir, NEW_RT), "wb").write(rt)
open(os.path.join(fdir, NEW_BUNDLE), "wb").write(bundle)
idx_path = os.path.join(fdir, "index.txt")
idx = rd(idx_path)
rows = [ln for ln in idx.split("\n") if ln.strip()]
new_rows = []; rep = {OLD_RT: "%s %d" % (NEW_RT, len(rt)), OLD_BUNDLE: "%s %d" % (NEW_BUNDLE, len(bundle))}
seen = 0
for ln in rows:
    h = ln.split()[0]
    if h in rep:
        new_rows.append(rep[h]); seen += 1
    else:
        new_rows.append(ln)
assert seen == 2, seen
assert len(new_rows) == len(rows)
wr(idx_path, "\n".join(new_rows) + "\n")
for old in (OLD_RT, OLD_BUNDLE):
    p = os.path.join(fdir, old)
    if os.path.exists(p): os.remove(p)
print("index.txt rows:", len(new_rows))

# 2. scripts.sha256
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(mp) == OLD_SCRIPTS, sha(mp)
m = rd(mp); out_rows = []; seen = set()
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n == "guest_runtime.sh":
        assert h == OLD_RT, h; h = NEW_RT; seen.add(n)
    elif n == "guest_vector.bundle":
        assert h == OLD_BUNDLE, h; h = NEW_BUNDLE; seen.add(n)
    out_rows.append((n, h))
assert seen == {"guest_runtime.sh", "guest_vector.bundle"} and len(out_rows) == 55, (seen, len(out_rows))
names = [n for n, _ in out_rows]
assert names == sorted(names), "scripts.sha256 not sorted"
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in out_rows) + "\n")
NEW_SCRIPTS = sha(mp)
print("scripts.sha256 ->", NEW_SCRIPTS, "rows", len(out_rows))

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

# 5. sanity: no stale references to old shas in smali or manifests
for name, pat in (("SCRIPTS_SHA256", OLD_SCRIPTS), ("guest_runtime blob", OLD_RT), ("vector bundle blob", OLD_BUNDLE)):
    out = subprocess.run(["grep", "-rl", pat, os.path.join(DEC, "smali_classes2"), os.path.join(DEC, "smali_classes7"), os.path.join(DEC, "smali_classes8"), os.path.join(DEC, "assets", "oneos", "sets"), os.path.join(DEC, "assets", "oneos", "files", "index.txt")], capture_output=True, text=True)
    print("old %s refs left:" % name, out.stdout.strip() or "none")
    assert out.stdout.strip() == ""
print("ALL OK", NEW_SCRIPTS)

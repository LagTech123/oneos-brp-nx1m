import io, os, hashlib, shutil, re
ROOT = r"C:\Users\user\OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

new = {
    "guest_prepare.sh": os.path.join(ROOT, "staged-from-phone", "guest_prepare.sh"),
    "oneos_switch.sh": os.path.join(ROOT, "staged-from-phone", "oneos_switch.sh"),
    "return_to_oneui.sh": os.path.join(ROOT, "staged-from-phone", "return_to_oneui.sh"),
    "userpet_kick": os.path.join(ROOT, "work", "userpet", "userpet_kick"),
}
hashes = {}
for name, src in new.items():
    h = sha(src)
    size = os.path.getsize(src)
    hashes[name] = (h, size)
    dst = os.path.join(DEC, "assets", "oneos", "files", h)
    if not os.path.exists(dst):
        shutil.copyfile(src, dst)
    else:
        assert sha(dst) == h
    print(name, h, size)

# 1. scripts.sha256
mp = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
lines = io.open(mp, "r", encoding="utf-8", newline="").read().split("\n")
out = []
seen = set()
for ln in lines:
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n in hashes:
        h = hashes[n][0]
    out.append((n, h))
    seen.add(n)
assert set(hashes) <= seen | {"userpet_kick"}
if "userpet_kick" not in seen:
    out.append(("userpet_kick", hashes["userpet_kick"][0]))
out.sort(key=lambda x: x[0])
# keep original order? original is sorted by name already except libsec...; check sorted
txt = "\n".join("%s  %s" % (h, n) for n, h in out) + "\n"
io.open(mp, "w", encoding="utf-8", newline="").write(txt)
scripts_sha = sha(mp)
print("scripts.sha256", scripts_sha, len(out), "entries")

# 2. BuildConfig.SCRIPTS_SHA256
bp = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
b = io.open(bp, "rb").read()
m = re.search(rb'(\.field public static final SCRIPTS_SHA256:Ljava/lang/String; = ")([0-9a-f]{64})(")', b)
assert m, "SCRIPTS_SHA256 field not found"
b = b[:m.start(2)] + scripts_sha.encode() + b[m.end(2):]
io.open(bp, "wb").write(b)
print("BuildConfig.SCRIPTS_SHA256 ->", scripts_sha)

# 3. index.txt: append new blobs not listed
ip = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = io.open(ip, "r", encoding="utf-8", newline="").read()
have = set(l.split(" ")[0] for l in idx.split("\n") if l.strip())
add = []
for name, (h, size) in hashes.items():
    if h not in have:
        add.append("%s %d" % (h, size))
if add:
    if not idx.endswith("\n"):
        idx += "\n"
    idx += "\n".join(add) + "\n"
    io.open(ip, "w", encoding="utf-8", newline="").write(idx)
print("index.txt +%d lines" % len(add), "total", len([l for l in idx.split("\n") if l.strip()]))

# 4. stage files.sha256 (work/stage_files_new_lf.sha256)
sp = os.path.join(ROOT, "work", "stage_files_new_lf.sha256")
rows = []
for ln in io.open(sp, "r", encoding="utf-8", newline="").read().split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n in hashes:
        h = hashes[n][0]
    rows.append((n, h))
names = set(n for n, _ in rows)
if "userpet_kick" not in names:
    rows.append(("userpet_kick", hashes["userpet_kick"][0]))
rows.sort(key=lambda x: x[0])
txt = "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n"
io.open(sp, "w", encoding="utf-8", newline="").write(txt)
io.open(os.path.join(ROOT, "staged-from-phone", "files.sha256"), "w", encoding="utf-8", newline="").write(txt)
print("stage files.sha256", sha(sp), len(rows), "entries")

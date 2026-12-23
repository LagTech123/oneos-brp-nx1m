import io, os, hashlib

ROOT = r"C:\Users\user\OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
SF = os.path.join(ROOT, "staged-from-phone")

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha(p):
    return sha_bytes(open(p, "rb").read())

def rd(p):
    return io.open(p, "r", encoding="utf-8", newline="").read()

def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)

OLD_SW = "ada013c5978ba0d630c26d72aa4e69a146b482f5b990614fc6b8d8ae58895262"
OLD_SCRIPTS = "4e6c18fc3e77561da6ca2746b66857ceccb3111628212b124c2c26d6b9f60410"

# ---------------------------------------------------------------- oneos_switch.sh blob
sw_path = os.path.join(SF, "oneos_switch.sh")
b = open(sw_path, "rb").read()
SW_SHA = sha_bytes(b)
assert SW_SHA != OLD_SW
assert b"persist.log.tag I" in b and b"0.5.65" in b
wrb = lambda p, d: open(p, "wb").write(d)
wrb(os.path.join(DEC, "assets", "oneos", "files", SW_SHA), b)
print("blob oneos_switch.sh", SW_SHA, len(b))

# ---------------------------------------------------------------- index.txt
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert SW_SHA not in idx
if not idx.endswith("\n"):
    idx += "\n"
idx += "%s %d\n" % (SW_SHA, len(b))
wr(idx_path, idx)
print("index.txt", len([l for l in idx.split("\n") if l.strip()]), "lines")

# ---------------------------------------------------------------- stage files.sha256
fs_path = os.path.join(ROOT, "work", "stage_files_new_lf.sha256")
fs = rd(fs_path)
rows = []
for ln in fs.split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n == "oneos_switch.sh":
        h = SW_SHA
    rows.append((n, h))
assert len(rows) == 107, len(rows)
assert [h for n, h in rows if n == "oneos_switch.sh"] == [SW_SHA]
rows.sort(key=lambda x: x[0])
txt = "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n"
wr(fs_path, txt)
wr(os.path.join(SF, "files.sha256"), txt)
print("files.sha256", sha(fs_path), len(rows), "entries")

# ---------------------------------------------------------------- scripts.sha256
sc_path = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(sc_path) == OLD_SCRIPTS, "scripts.sha256 is not the pinned one"
sc = rd(sc_path)
rows = []
for ln in sc.split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n == "oneos_switch.sh":
        h = SW_SHA
    rows.append((n, h))
assert [h for n, h in rows if n == "oneos_switch.sh"] == [SW_SHA]
rows.sort(key=lambda x: x[0])
wr(sc_path, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
SCR_SHA = sha(sc_path)
print("scripts.sha256", SCR_SHA, len(rows), "entries")

# ---------------------------------------------------------------- BuildConfig
bc_path = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
bc = open(bc_path, "rb").read()
assert bc.count(OLD_SCRIPTS.encode()) == 1
bc = bc.replace(OLD_SCRIPTS.encode(), SCR_SHA.encode())
open(bc_path, "wb").write(bc)
print("BuildConfig SCRIPTS_SHA256 ->", SCR_SHA)

# ---------------------------------------------------------------- AppAssets pinned("scripts")
aa_path = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali")
aa = open(aa_path, "rb").read()
assert aa.count(OLD_SCRIPTS.encode()) == 1, aa.count(OLD_SCRIPTS.encode())
aa = aa.replace(OLD_SCRIPTS.encode(), SCR_SHA.encode())
open(aa_path, "wb").write(aa)
print("AppAssets scripts pin ->", SCR_SHA)
print("repin9 done")

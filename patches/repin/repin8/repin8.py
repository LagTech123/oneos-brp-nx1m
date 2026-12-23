import io, os, hashlib, re, shutil

ROOT = r"C:\Users\user\OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha(p):
    return sha_bytes(open(p, "rb").read())

OLD_SHA = "7c42b89b9319b5284ee92247fe63345b8f21aad7a921d34b09a45f4e7f571f9e"
OLD_BYTES = 0x32c93

# ---------------------------------------------------------------- oneos_root.sh
rs_path = os.path.join(DEC, "assets", "root", "oneos_root.sh")
b = open(rs_path, "rb").read()
assert sha_bytes(b) == OLD_SHA, "root script is not the pinned one"
assert len(b) == OLD_BYTES, "root script length is not the pinned one"
anchor = b'uwb_payload.img webapp_payload.img" ;;'
assert b.count(anchor) == 1, "anchor not found once"
assert b"libgui_patched" not in b
b = b.replace(anchor, b'uwb_payload.img webapp_payload.img libgui_patched.so" ;;')
open(rs_path, "wb").write(b)
NEW_SHA = sha_bytes(b)
NEW_BYTES = len(b)
print("oneos_root.sh", NEW_SHA, NEW_BYTES, "(0x%x)" % NEW_BYTES)

# quick sanity: the lineage-a16 set_files line now lists libgui_patched.so
line = [l for l in b.decode("utf-8").split("\n") if l.strip().startswith("lineage-a16) echo")][0]
assert " libgui_patched.so" in line

# ---------------------------------------------------------------- BuildConfig
bc_path = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
bc = open(bc_path, "rb").read()
assert bc.count(OLD_SHA.encode()) == 1
bc = bc.replace(OLD_SHA.encode(), NEW_SHA.encode())
old_bytes_f = ("ROOT_SCRIPT_BYTES:J = 0x%xL" % OLD_BYTES).encode()
new_bytes_f = ("ROOT_SCRIPT_BYTES:J = 0x%xL" % NEW_BYTES).encode()
assert bc.count(old_bytes_f) == 1, "BuildConfig bytes field"
bc = bc.replace(old_bytes_f, new_bytes_f)
open(bc_path, "wb").write(bc)
print("BuildConfig updated")

# ---------------------------------------------------------------- AppAssets
aa_path = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali")
aa = open(aa_path, "rb").read()
assert aa.count(OLD_SHA.encode()) == 2, "AppAssets sha count %d" % aa.count(OLD_SHA.encode())
aa = aa.replace(OLD_SHA.encode(), NEW_SHA.encode())
old_len = ("const-wide/32 v3, 0x%x" % OLD_BYTES).encode()
new_len = ("const-wide/32 v3, 0x%x" % NEW_BYTES).encode()
assert aa.count(old_len) == 1, "AppAssets length const"
aa = aa.replace(old_len, new_len)
open(aa_path, "wb").write(aa)
print("AppAssets updated")

# ---------------------------------------------------------------- RootVerbs
rv_path = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "RootVerbs.smali")
rv = open(rv_path, "rb").read()
assert rv.count(OLD_SHA.encode()) == 1
rv = rv.replace(OLD_SHA.encode(), NEW_SHA.encode())
old_len = ("const-wide/32 v7, 0x%x" % OLD_BYTES).encode()
new_len = ("const-wide/32 v7, 0x%x" % NEW_BYTES).encode()
assert rv.count(old_len) == 1, "RootVerbs length const"
rv = rv.replace(old_len, new_len)
open(rv_path, "wb").write(rv)
print("RootVerbs updated")

# ---------------------------------------------------------------- leftover check
for root, _, files in os.walk(DEC):
    for f in files:
        p = os.path.join(root, f)
        if os.path.splitext(f)[1].lower() not in (".smali", ".xml", ".json", ".txt", ".sh"):
            continue
        try:
            d = open(p, "rb").read()
        except Exception:
            continue
        if OLD_SHA.encode() in d or ("0x%x" % OLD_BYTES).encode() in d:
            print("LEFTOVER", p)
print("repin8 done")

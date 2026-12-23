import io, os, hashlib, sys

base = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64"

def rd(p):
    return io.open(p, "r", encoding="utf-8", newline="").read()

def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)

sh = os.path.join(base, "assets", "root", "oneos_root.sh")
b = io.open(sh, "rb").read()

old = (b'        in_list "$n" "$P_FILES system.raw system.raw.id files.sha256 session.env host_installd.table .oneos_update" && continue\n')
new = (b'        in_list "$n" "$P_FILES system.raw system.raw.id files.sha256 session.env host_installd.table .oneos_update custom_rom.meta custom_rom.meta.tmp" && continue\n')

c = b.count(old)
print("attic keep-list matches:", c)
if c != 1:
    print("ABORT")
    sys.exit(1)
b = b.replace(old, new)
io.open(sh, "wb").write(b)

old_sha = "ba1c6775b3b85276e9f106b167163894d0f0608b2e2a78c0c544daf2fb54b534"
old_hex = "0x32c62"
new_sha = hashlib.sha256(b).hexdigest()
new_hex = "0x%x" % len(b)
print("new root script size", len(b), new_hex, "sha", new_sha)

pin_files = [
    os.path.join(base, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali"),
    os.path.join(base, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali"),
    os.path.join(base, "smali_classes8", "com", "fahadali", "oneos", "session", "RootVerbs.smali"),
]
for p in pin_files:
    s = rd(p)
    c1 = s.count(old_sha)
    c2 = s.count(old_hex)
    s = s.replace(old_sha, new_sha).replace(old_hex, new_hex)
    wr(p, s)
    print(os.path.basename(p), "sha replaced", c1, "len replaced", c2)

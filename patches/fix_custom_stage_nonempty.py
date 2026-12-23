import io, os, hashlib

base = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64"

def rd(p):
    return io.open(p, "r", encoding="utf-8", newline="").read()

def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)

sh = os.path.join(base, "assets", "root", "oneos_root.sh")
b = io.open(sh, "rb").read()

old_sha = "33735a61424f3bd5590d7c3f9c1bc0c3eca71e8b3dd3fd3669065f153042ab87"
old_hex = "0x332d4"

old = b'entries=$(ls -A "$STAGE" 2>/dev/null | grep -v -x -e bin -e incoming -e attic | head -n 1)'
new = b'entries=$(ls -A "$STAGE" 2>/dev/null | grep -v -x -e bin -e incoming -e attic -e custom_rom.meta -e custom_rom.meta.tmp | head -n 1)'
if b.count(new) == 0:
    assert b.count(old) == 1, b.count(old)
    b = b.replace(old, new)
    io.open(sh, "wb").write(b)
    print("root script patched")
else:
    print("root script already patched")

new_sha = hashlib.sha256(b).hexdigest()
new_hex = "0x%x" % len(b)
print("root script size", len(b), new_hex, "sha", new_sha)

pin_files = [
    os.path.join(base, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali"),
    os.path.join(base, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali"),
    os.path.join(base, "smali_classes8", "com", "fahadali", "oneos", "session", "RootVerbs.smali"),
]
for p in pin_files:
    s = rd(p)
    c1 = s.count(old_sha)
    c2 = s.count(old_hex)
    if old_sha != new_sha:
        s = s.replace(old_sha, new_sha)
    if old_hex != new_hex:
        s = s.replace(old_hex, new_hex)
    wr(p, s)
    print(os.path.basename(p), "sha replaced", c1, "len replaced", c2)

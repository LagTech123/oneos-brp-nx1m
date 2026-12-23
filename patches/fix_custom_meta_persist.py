import io, os, hashlib

base = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64"

def rd(p):
    return io.open(p, "r", encoding="utf-8", newline="").read()

def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)

sh = os.path.join(base, "assets", "root", "oneos_root.sh")
b = io.open(sh, "rb").read()

old_block = (b'    if [ -n "$B_CUSTOM_META" ] && [ "$mode" != aside ]; then\n'
             b'        echo "$B_CUSTOM_META" > "$STAGE/custom_rom.meta.tmp" && own "$STAGE/custom_rom.meta.tmp" 0644 &&\n'
             b'            mv -f "$STAGE/custom_rom.meta.tmp" "$STAGE/custom_rom.meta" || die "could not write custom_rom.meta"\n'
             b'    elif [ "$mode" != aside ]; then\n'
             b'        rm -f "$STAGE/custom_rom.meta"\n'
             b'    fi\n')
new_block = (b'    if [ -f "$STAGE/custom_rom.meta" ] && [ ! -L "$STAGE/custom_rom.meta" ]; then\n'
             b'        own "$STAGE/custom_rom.meta" 0644 || die "could not secure custom_rom.meta"\n'
             b'    fi\n')

parts = b.split(old_block)
print("blocks found:", len(parts) - 1)
# keep the first block (do_begin pre-write), replace the rest
assert len(parts) - 1 == 10, len(parts) - 1
b = parts[0] + old_block + new_block.join(parts[1:])
# sanity: in do_begin only the first (pre) and the "aside" block keep B_CUSTOM_META writes
io.open(sh, "wb").write(b)
print("meta blocks replaced:", 9)

old_sha = "8117c7bef6e5367baae5c448a94d4f2378a2f76bfc2221e5a4fdb01fc7f35ed4"
old_hex = "0x332fe"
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

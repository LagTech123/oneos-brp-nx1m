import io, os, sys
base = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64"
script = os.path.join(base, "assets", "root", "oneos_root.sh")
size = os.path.getsize(script)
new_hex = "0x%x" % size
print("root script size", size, new_hex)

files = [
    os.path.join(base, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali"),
    os.path.join(base, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali"),
    os.path.join(base, "smali_classes8", "com", "fahadali", "oneos", "session", "RootVerbs.smali"),
]
for p in files:
    s = io.open(p, "r", encoding="utf-8", newline="").read()
    n = s.count("0x330c1")
    if n == 0:
        print(os.path.basename(p), "already updated or no match")
        continue
    s = s.replace("0x330c1", new_hex)
    io.open(p, "w", encoding="utf-8", newline="").write(s)
    print(os.path.basename(p), "replaced", n)

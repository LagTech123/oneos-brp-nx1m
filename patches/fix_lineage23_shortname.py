import io, sys

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model\Images.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()

anchor = 'const-string v3, "lineage24-infiniti"'
i = s.find(anchor)
if i < 0:
    print("ABORT: no lineage24 anchor")
    sys.exit(1)

block = s[i:i + 2600]
pairs = [
    ('const-string v4, "LineageOS 23"', 'const-string v4, "LineageOS 23 (Android 16)"'),
    ('const/4 v5, 0x0', 'const-string v5, "LineageOS 23"'),
]
for old, new in pairs:
    n = block.count(old)
    if n != 1:
        print("ABORT: expected 1 match in block, got %d for: %s" % (n, old))
        sys.exit(1)
    block = block.replace(old, new)

s = s[:i] + block + s[i + 2600:]
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("\n".join(l for l in block[:1300].splitlines() if l.strip())[:700])

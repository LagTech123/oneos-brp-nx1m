import io, sys

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model\Images.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()

pairs = [
    ('const-string v4, "LineageOS 24, OnePlus 15 build"', 'const-string v4, "LineageOS 23"'),
    ('const-string v5, "OnePlus 15"', 'const/4 v5, 0x0'),
    ('const-string v6, "LineageOS 24"', 'const-string v6, "LineageOS 23"'),
    ('const-string v8, "LineageOS 24 (Android 17) from the OnePlus 15. Experimental. Google apps come from One UI."',
     'const-string v8, "LineageOS 23 (Android 16) base for custom ROMs. Use Add your custom ROM to load any GSI you want."'),
]
for old, new in pairs:
    n = s.count(old)
    if n != 1:
        print("ABORT: expected 1 match, got %d for: %s" % (n, old))
        sys.exit(1)
    s = s.replace(old, new)

anchor = 'const-string v3, "lineage24-infiniti"'
i = s.find(anchor)
if i < 0:
    print("ABORT: no lineage24 anchor")
    sys.exit(1)
j = s.find('const/16 v10, 0x25', i, i + 1600)
if j < 0:
    print("ABORT: no sdk 0x25 after lineage24 anchor")
    sys.exit(1)
s = s[:j] + 'const/16 v10, 0x24' + s[j + len('const/16 v10, 0x25'):]

io.open(p, "w", encoding="utf-8", newline="").write(s)

i = s.find(anchor)
block = s[i:i+1500]
print("\n".join(l for l in block.splitlines() if l.strip())[:1000])

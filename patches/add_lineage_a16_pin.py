import sys
p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes7\com\fahadali\oneos\BuildConfig.smali"
s = open(p, "rb").read()
if b"SET_LINEAGE_A16_SHA256" in s:
    print("already present")
    sys.exit(0)
anchor = b'.field public static final SET_LINEAGE_SHA256:Ljava/lang/String;'
if s.count(anchor) != 1:
    print("ABORT anchor count", s.count(anchor)); sys.exit(1)
new = b'.field public static final SET_LINEAGE_A16_SHA256:Ljava/lang/String; = "348dffd104e98f0ec434425d79e389d69274e0259d6e6554dedc787cc53e6a8a"\r\n\r\n'
i = s.find(anchor)
s = s[:i] + new + s[i:]
open(p, "wb").write(s)
print("added SET_LINEAGE_A16_SHA256 pin")

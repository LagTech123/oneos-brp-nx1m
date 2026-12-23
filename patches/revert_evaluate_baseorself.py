import io, sys

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model\SwitchGates.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()
nl = "\r\n"

old = nl.join([
    "    invoke-virtual {v8}, Lcom/fahadali/oneos/core/model/ImageChoice;->getImageId()Ljava/lang/String;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-static {v2}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-virtual {v14, v2, v4}, Lcom/fahadali/oneos/core/model/Images;->byId(Ljava/lang/String;Ljava/util/List;)Lcom/fahadali/oneos/core/model/ImageRef;",
    "",
])
new = nl.join([
    "    invoke-virtual {v8}, Lcom/fahadali/oneos/core/model/ImageChoice;->getImageId()Ljava/lang/String;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-virtual {v14, v2, v4}, Lcom/fahadali/oneos/core/model/Images;->byId(Ljava/lang/String;Ljava/util/List;)Lcom/fahadali/oneos/core/model/ImageRef;",
    "",
])
c = s.count(old)
if c != 1:
    print("ABORT: found %d (expected 1)" % c); sys.exit(1)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("Reverted evaluate() image-resolution baseOrSelf (prepare regression)")

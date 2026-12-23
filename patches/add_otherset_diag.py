import io, sys

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model\Plain.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()
nl = "\r\n"

old = nl.join([
    "    .line 347",
    "    :cond_c",
    "    nop",
    "",
    "    .line 348",
    "    new-instance v0, Ljava/lang/StringBuilder;",
    "",
])
new = nl.join([
    "    .line 347",
    "    :cond_c",
    "    nop",
    "",
    "    const-string v1, \"ONEOS_OTHERSET\"",
    "",
    "    new-instance v2, Ljava/lang/StringBuilder;",
    "",
    "    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V",
    "",
    "    invoke-virtual {v2, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-static {v1, v2}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I",
    "",
    "    move-result v1",
    "",
    "    .line 348",
    "    new-instance v0, Ljava/lang/StringBuilder;",
    "",
])
c = s.count(old)
if c != 1:
    print("ABORT: found %d (expected 1)" % c); sys.exit(1)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("Diagnostic logging added to Plain.image() other-set branch")

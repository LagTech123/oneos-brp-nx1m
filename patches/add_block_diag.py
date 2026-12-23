import io, sys

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model\SwitchGates.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()
nl = "\r\n"

old = nl.join([
    "    .line 405",
    "    new-instance v0, Lcom/fahadali/oneos/core/model/Finding;",
    "",
])
new = nl.join([
    "    const-string v0, \"ONEOS_BLOCK\"",
    "",
    "    new-instance v1, Ljava/lang/StringBuilder;",
    "",
    "    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V",
    "",
    "    invoke-virtual {v1, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;",
    "",
    "    move-result-object v1",
    "",
    "    const-string v2, \" | \"",
    "",
    "    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;",
    "",
    "    move-result-object v1",
    "",
    "    invoke-virtual {v1, p3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;",
    "",
    "    move-result-object v1",
    "",
    "    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;",
    "",
    "    move-result-object v1",
    "",
    "    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I",
    "",
    "    move-result v0",
    "",
    "    .line 405",
    "    new-instance v0, Lcom/fahadali/oneos/core/model/Finding;",
    "",
])
c = s.count(old)
if c != 1:
    print("ABORT: found %d (expected 1)" % c); sys.exit(1)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("Temporary diagnostic logging added to SwitchGates.block()")

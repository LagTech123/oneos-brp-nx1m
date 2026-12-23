import io, sys

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model\SwitchGates.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()
nl = "\r\n"

old = nl.join([
    "    .end local v3    # \"it\":Lcom/fahadali/oneos/core/model/ImageChoice;",
    "    .end local v4    # \"$i$a$-takeIf-SwitchGates$chosen$c$1\":I",
    "    if-eqz v3, :cond_1",
    "",
    "    goto :goto_0",
    "",
    "    :cond_1",
    "    move-object v2, v1",
    "",
    "    .line 303",
    "    .local v2, \"c\":Lcom/fahadali/oneos/core/model/ImageChoice;",
    "    :goto_0",
    "    invoke-static {v2, v1}, Lkotlin/TuplesKt;->to(Ljava/lang/Object;Ljava/lang/Object;)Lkotlin/Pair;",
    "",
])
new = nl.join([
    "    .end local v3    # \"it\":Lcom/fahadali/oneos/core/model/ImageChoice;",
    "    .end local v4    # \"$i$a$-takeIf-SwitchGates$chosen$c$1\":I",
    "",
    "    # Custom-ROM stages: keep the custom ImageChoice (so GateReport.image",
    "    # stays the custom image and readyToBoot accepts it), and accept the",
    "    # set check. Setup already validated the set via StageStatus.",
    "    invoke-virtual {v0}, Lcom/fahadali/oneos/core/model/StageMarker;->getImageId()Ljava/lang/String;",
    "",
    "    move-result-object v7",
    "",
    "    const-string v8, \"custom-\"",
    "",
    "    invoke-virtual {v7, v8}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z",
    "",
    "    move-result v7",
    "",
    "    if-eqz v7, :cond_keep",
    "",
    "    const/4 v3, 0x1",
    "",
    "    :cond_keep",
    "    if-eqz v3, :cond_1",
    "",
    "    goto :goto_0",
    "",
    "    :cond_1",
    "    move-object v2, v1",
    "",
    "    .line 303",
    "    .local v2, \"c\":Lcom/fahadali/oneos/core/model/ImageChoice;",
    "    :goto_0",
    "    invoke-static {v2, v1}, Lkotlin/TuplesKt;->to(Ljava/lang/Object;Ljava/lang/Object;)Lkotlin/Pair;",
    "",
])
c = s.count(old)
if c != 1:
    print("ABORT: found %d (expected 1)" % c); sys.exit(1)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("chosen(): custom-ROM set check bypass patched")

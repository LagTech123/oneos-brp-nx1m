import io, sys

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model\SwitchGates.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()
nl = "\r\n"

def revert(name, old, new):
    global s
    c = s.count(old)
    if c != 1:
        print("ABORT %s: found %d (expected 1)" % (name, c)); sys.exit(1)
    s = s.replace(old, new)
    print("reverted %s" % name)

# 1. chosen() SWITCH: restore choice lookup by the marker's raw (custom) id so
#    GateReport.image stays the custom ImageRef (needed by readyToBoot).
old1 = nl.join([
    "    :cond_0",
    "    invoke-virtual {v0}, Lcom/fahadali/oneos/core/model/StageMarker;->getImageId()Ljava/lang/String;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-static {v2}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-virtual {p3, v2}, Lcom/fahadali/oneos/core/model/PhoneProfile;->choice(Ljava/lang/String;)Lcom/fahadali/oneos/core/model/ImageChoice;",
    "",
])
new1 = nl.join([
    "    :cond_0",
    "    invoke-virtual {v0}, Lcom/fahadali/oneos/core/model/StageMarker;->getImageId()Ljava/lang/String;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-virtual {p3, v2}, Lcom/fahadali/oneos/core/model/PhoneProfile;->choice(Ljava/lang/String;)Lcom/fahadali/oneos/core/model/ImageChoice;",
    "",
])
revert("chosen() SWITCH lookup", old1, new1)

# 2. stagedImage(): restore the known-image check by the raw (custom) id.
old2 = nl.join([
    "    invoke-virtual {v3}, Lcom/fahadali/oneos/core/model/StageMarker;->getImageId()Ljava/lang/String;",
    "",
    "    move-result-object v4",
    "",
    "    invoke-static {v4}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;",
    "",
    "    move-result-object v4",
    "",
    "    invoke-virtual {p2, v4}, Lcom/fahadali/oneos/core/model/PhoneProfile;->choice(Ljava/lang/String;)Lcom/fahadali/oneos/core/model/ImageChoice;",
    "",
])
new2 = nl.join([
    "    invoke-virtual {v3}, Lcom/fahadali/oneos/core/model/StageMarker;->getImageId()Ljava/lang/String;",
    "",
    "    move-result-object v4",
    "",
    "    invoke-virtual {p2, v4}, Lcom/fahadali/oneos/core/model/PhoneProfile;->choice(Ljava/lang/String;)Lcom/fahadali/oneos/core/model/ImageChoice;",
    "",
])
revert("stagedImage() known-image check", old2, new2)

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("SwitchGates.smali restored to pre-switchfix state")

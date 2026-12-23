import io, sys

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model\SwitchGates.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()
nl = "\r\n"

def patch(name, old, new, expected=1):
    global s
    c = s.count(old)
    if c != expected:
        print("ABORT %s: found %d (expected %d)" % (name, c, expected))
        sys.exit(1)
    s = s.replace(old, new)
    print("patched %s (%d)" % (name, c))

# 1. chosen() SWITCH phase: marker image id is a custom id; profile choices for
#    built-in sets are keyed by the base id. Use baseOrSelf() like the other
#    custom-ROM fixes (StageStatus.staged/verify, PrepareJob, gate-image).
old1 = nl.join([
    "    :cond_0",
    "    invoke-virtual {v0}, Lcom/fahadali/oneos/core/model/StageMarker;->getImageId()Ljava/lang/String;",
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
    "    invoke-static {v2}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;",
    "",
    "    move-result-object v2",
    "",
    "    invoke-virtual {p3, v2}, Lcom/fahadali/oneos/core/model/PhoneProfile;->choice(Ljava/lang/String;)Lcom/fahadali/oneos/core/model/ImageChoice;",
    "",
])
patch("chosen() SWITCH choice lookup", old1, new1)

# NOTE: a baseOrSelf() in evaluate()'s image resolution was tried and REVERTED
# (work/revert_evaluate_baseorself.py): it made the PREPARE step resolve a custom
# GSI to its base image, so system.raw was compared against the base image's
# rawBytes (2,327,068,672) instead of the custom file's 1,794,727,936. Patch 1
# already makes chosen() return a base-id choice in SWITCH, so patch 2 is
# unnecessary there and harmful in PREPARE.

# 3. stagedImage(): the internal 'does the profile know this image?' check must
#    also use the base id, otherwise a stage whose custom-ROM entry was removed
#    is reported as 'other-phone'/'other-set'.
old3 = nl.join([
    "    invoke-virtual {v3}, Lcom/fahadali/oneos/core/model/StageMarker;->getImageId()Ljava/lang/String;",
    "",
    "    move-result-object v4",
    "",
    "    invoke-virtual {p2, v4}, Lcom/fahadali/oneos/core/model/PhoneProfile;->choice(Ljava/lang/String;)Lcom/fahadali/oneos/core/model/ImageChoice;",
    "",
])
new3 = nl.join([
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
patch("stagedImage() known-image check", old3, new3)

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("SwitchGates.smali: SWITCH gate custom-ROM fixes applied")

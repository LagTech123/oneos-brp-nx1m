import io, re, sys

files = [
    (r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes8\com\fahadali\oneos\session\PrepareJob.smali", 1),
    (r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes2\com\fahadali\oneos\core\root\StageStatus.smali", 1),
]

for path, expected in files:
    s = io.open(path, "r", encoding="utf-8", newline="").read()
    lines = s.splitlines(keepends=True)
    # find lines with PackageSet;->getImageId
    setlines = [i for i, l in enumerate(lines) if "PackageSet;->getImageId" in l]
    done = 0
    for si in setlines:
        if done >= expected:
            break
        # find next ImageRef;->getId line within 40 lines
        gi = None
        for j in range(si + 1, min(si + 45, len(lines))):
            if "Lcom/fahadali/oneos/core/model/ImageRef;->getId()Ljava/lang/String;" in lines[j]:
                gi = j
                break
        if gi is None:
            continue
        # next non-empty line should be move-result-object vX
        k = gi + 1
        while k < len(lines) and lines[k].strip() == "":
            k += 1
        m = re.match(r'^(\s*)move-result-object (v\d+)\s*$', lines[k].rstrip("\r\n"))
        if not m:
            print("ABORT: no move-result after getId in %s line %d" % (path, gi + 1)); sys.exit(1)
        reg = m.group(2)
        # verify the following areEqual involves this register
        nxt = "".join(lines[k + 1:k + 6])
        if ("invoke-static" not in nxt or "Intrinsics;->areEqual" not in nxt):
            print("ABORT: areEqual check not found after getId in %s line %d" % (path, gi + 1)); sys.exit(1)
        if "Images;->baseOrSelf" in "".join(lines[gi:gi + 12]):
            done += 1
            continue
        indent = "    "
        nl = lines[k][len(lines[k].rstrip("\r\n")):]
        ins = [
            indent + "invoke-static {%s}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;" % reg + nl,
            nl,
            indent + "move-result-object %s" % reg + nl,
        ]
        lines[k + 1:k + 1] = ins
        done += 1
    if done != expected:
        print("ABORT: patched %d of %d in %s" % (done, expected, path)); sys.exit(1)
    io.open(path, "w", encoding="utf-8", newline="").write("".join(lines))
    print("patched", path, "(" + str(done) + ")")

# show excerpt
p = files[0][0]
s = io.open(p, "r", encoding="utf-8", newline="").read()
i = s.find("baseOrSelf")
print("\n".join(x for x in s[i-700:i+400].splitlines() if x.strip()))

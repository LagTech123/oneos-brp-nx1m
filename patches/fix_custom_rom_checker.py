import io, re, sys

base = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes3\com\fahadali\oneos\core\model"
images_p = base + r"\Images.smali"
gates_p = base + r"\SwitchGates.smali"

# --- 1. Images.smali: add static helper baseOrSelf(String)String ---
s = io.open(images_p, "r", encoding="utf-8", newline="").read()
nl = "\r\n"
if ".method public static final baseOrSelf(" in s:
    print("Images.smali already has baseOrSelf")
else:
    anchor = ".method public final byId(Ljava/lang/String;Ljava/util/List;)Lcom/fahadali/oneos/core/model/ImageRef;"
    if s.count(anchor) != 1:
        print("ABORT: byId anchor count", s.count(anchor)); sys.exit(1)
    helper = nl.join([
        ".method public static final baseOrSelf(Ljava/lang/String;)Ljava/lang/String;",
        "    .locals 2",
        "",
        "    sget-object v0, Lcom/fahadali/oneos/core/model/Images;->INSTANCE:Lcom/fahadali/oneos/core/model/Images;",
        "",
        "    invoke-virtual {v0, p0}, Lcom/fahadali/oneos/core/model/Images;->baseImageId(Ljava/lang/String;)Ljava/lang/String;",
        "",
        "    move-result-object v1",
        "",
        "    if-eqz v1, :use_id",
        "",
        "    return-object v1",
        "",
        "    :use_id",
        "",
        "    return-object p0",
        ".end method",
        "",
        "",
        "",
    ])
    i = s.find(anchor)
    # step back to the start of that line
    s = s[:i] + helper + s[i:]
    io.open(images_p, "w", encoding="utf-8", newline="").write(s)
    print("Images.smali: baseOrSelf added")

# --- 2. SwitchGates.smali: custom choice set imageId check uses base image id ---
g = io.open(gates_p, "r", encoding="utf-8", newline="").read()
pat = re.compile(
    r"(invoke-virtual/range \{v27 \.\. v27\}, Lcom/fahadali/oneos/core/model/ImageRef;->getId\(\)Ljava/lang/String;"
    r"(\s+)move-result-object v1)(\s+)"
    r"(invoke-static \{v5, v1\}, Lkotlin/jvm/internal/Intrinsics;->areEqual\(Ljava/lang/Object;Ljava/lang/Object;\)Z)"
)
ms = pat.findall(g)
if len(ms) == 0:
    print("ABORT: SwitchGates pattern not found (already patched?)"); sys.exit(1)
if len(ms) != 1:
    print("ABORT: SwitchGates pattern count", len(ms)); sys.exit(1)
m = pat.search(g)
ws = m.group(2)   # separator between getId and move-result (blank line style)
insert = (
    "invoke-static {v1}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;"
    + ws + "move-result-object v1"
)
g = g[:m.end(1)] + ws + insert + m.group(3) + m.group(4) + g[m.end(4):]
io.open(gates_p, "w", encoding="utf-8", newline="").write(g)

i = g.find("baseOrSelf")
print(g[i - 600:i + 350].replace("\r", ""))
print("SwitchGates.smali: baseOrSelf used in gate-image check")

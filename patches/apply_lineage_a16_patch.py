#!/usr/bin/env python3
"""Add the lineage-a16 file set from 0.5.78 to the decoded patched 0.5.64 tree."""
import pathlib, re, shutil

ROOT = pathlib.Path(__file__).resolve().parent
D64 = ROOT / "decoded-0.5.64"
D78 = ROOT / "decoded-0.5.78"

# ---------- 1. smali: PackageSets ----------
ps64 = D64 / "smali_classes3/com/fahadali/oneos/core/model/PackageSets.smali"
ps78 = D78 / "smali_classes3/com/fahadali/oneos/core/model/PackageSets.smali"
s = ps64.read_text(encoding="utf-8").replace("\r\n", "\n")
s78 = ps78.read_text(encoding="utf-8").replace("\r\n", "\n")

if "LINEAGE_A16" in s:
    raise SystemExit("already patched")

# field: ID_LINEAGE_A16 (next to ID_LINEAGE)
anchor = '.field public static final ID_LINEAGE:Ljava/lang/String; = "lineage"\n'
assert anchor in s
s = s.replace(
    anchor,
    anchor + '.field public static final ID_LINEAGE_A16:Ljava/lang/String; = "lineage-a16"\n',
    1,
)

# field: LINEAGE_A16 (next to LINEAGE)
anchor = ".field private static final LINEAGE:Lcom/fahadali/oneos/core/model/PackageSet;\n"
assert anchor in s
s = s.replace(
    anchor,
    anchor + ".field private static final LINEAGE_A16:Lcom/fahadali/oneos/core/model/PackageSet;\n",
    1,
)

# <clinit>: create LINEAGE_A16 before the ALL array is built
all_start = s.index("    .line 1317\n    const/16 v0, 0x1b\n")
init = """    .line 1236
    sget-object v3, Lcom/fahadali/oneos/core/model/PackageSets;->INSTANCE:Lcom/fahadali/oneos/core/model/PackageSets;

    sget-object v4, Lcom/fahadali/oneos/core/model/PackageSets;->LINEAGE:Lcom/fahadali/oneos/core/model/PackageSet;

    const-string v5, "lineage-a16"

    const-string v6, "out/overlays_lineage_a16_r6"

    const-wide/32 v7, 0x2afd5cce

    invoke-direct/range {v3 .. v8}, Lcom/fahadali/oneos/core/model/PackageSets;->aospA16(Lcom/fahadali/oneos/core/model/PackageSet;Ljava/lang/String;Ljava/lang/String;J)Lcom/fahadali/oneos/core/model/PackageSet;

    move-result-object v3

    sput-object v3, Lcom/fahadali/oneos/core/model/PackageSets;->LINEAGE_A16:Lcom/fahadali/oneos/core/model/PackageSet;

"""
s = s[:all_start] + init + s[all_start:]

# ALL array: 0x1b -> 0x1c entries, append LINEAGE_A16 at index 0x1b
i = s.index("    const/16 v0, 0x1b\n\n    new-array v0, v0, [Lcom/fahadali/oneos/core/model/PackageSet;")
s = s[:i] + "    const/16 v0, 0x1c\n" + s[i + len("    const/16 v0, 0x1b\n"):]

anchor_tail = "    const/16 v1, 0x1a\n\n    sget-object v2, Lcom/fahadali/oneos/core/model/PackageSets;->PIXEL18_A16:Lcom/fahadali/oneos/core/model/PackageSet;\n\n    aput-object v2, v0, v1\n"
assert anchor_tail in s
add = (
    "    const/16 v1, 0x1b\n\n"
    "    sget-object v2, Lcom/fahadali/oneos/core/model/PackageSets;->LINEAGE_A16:Lcom/fahadali/oneos/core/model/PackageSet;\n\n"
    "    aput-object v2, v0, v1\n"
)
s = s.replace(anchor_tail, anchor_tail + "\n" + add, 1)

# aospA16 helper from 0.5.78
m = re.search(r"\.method private final aospA16\(.*?\n\.end method\n", s78, re.S)
assert m
aosp = m.group(0)
anchor = ".method public static synthetic byId$default("
assert anchor in s
s = s.replace(anchor, aosp + "\n" + anchor, 1)

# getter
getter = """.method public final getLINEAGE_A16()Lcom/fahadali/oneos/core/model/PackageSet;
    .locals 1

    sget-object v0, Lcom/fahadali/oneos/core/model/PackageSets;->LINEAGE_A16:Lcom/fahadali/oneos/core/model/PackageSet;

    return-object v0
.end method

"""
anchor = ".method public final getN6_F8U()"
assert anchor in s
s = s.replace(anchor, getter + anchor, 1)

ps64.write_text(s, encoding="utf-8", newline="\n")
print("PackageSets.smali patched")

# ---------- 2. assets ----------
a64 = D64 / "assets/oneos"
a78 = D78 / "assets/oneos"

# set checksum list
shutil.copyfile(a78 / "sets/lineage-a16.sha256", a64 / "sets/lineage-a16.sha256")

def merge_list(name):
    p64, p78 = a64 / "files" / name, a78 / "files" / name
    lines = p64.read_text(encoding="utf-8").splitlines()
    have = {ln.split()[0] for ln in lines if ln.strip()}
    added = 0
    for ln in p78.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        h = ln.split()[0]
        if h not in have:
            lines.append(ln)
            have.add(h)
            added += 1
    p64.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{name}: +{added} lines -> {len(lines)}")

merge_list("index.txt")
merge_list("remote.txt")

# embedded small files new in 0.5.78
copied = 0
for f in (a78 / "files").iterdir():
    if f.name in ("index.txt", "remote.txt") or not f.is_file():
        continue
    dst = a64 / "files" / f.name
    if not dst.exists():
        shutil.copyfile(f, dst)
        copied += 1
print(f"embedded files copied: {copied}")

# ---------- 3. verify coverage ----------
index = {ln.split()[0] for ln in (a64 / "files/index.txt").read_text().splitlines() if ln.strip()}
remote = {ln.split()[0] for ln in (a64 / "files/remote.txt").read_text().splitlines() if ln.strip()}
embedded = {f.name for f in (a64 / "files").iterdir() if f.is_file() and f.name not in ("index.txt", "remote.txt")}
bad = []
for sf in (a64 / "sets").glob("*.sha256"):
    for ln in sf.read_text().splitlines():
        if not ln.strip():
            continue
        h = ln.split()[0]
        if h not in index:
            bad.append(f"index missing {h} ({sf.name})")
        if h not in remote and h not in embedded:
            bad.append(f"remote missing {h} ({sf.name})")
print("coverage problems:", len(bad))
for b in bad[:10]:
    print(" ", b)

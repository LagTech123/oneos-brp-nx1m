import io, os, hashlib

base = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64"

def rd(p):
    return io.open(p, "r", encoding="utf-8", newline="").read()

def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)

# 1. RootScript.smali: relax ID regex (custom ROM ids are up to 37 chars)
rs = os.path.join(base, "smali_classes2", "com", "fahadali", "oneos", "core", "root", "RootScript.smali")
s = rd(rs)
old = 'const-string v1, "^[a-z0-9][a-z0-9-]{0,31}$"'
new = 'const-string v1, "^[a-z0-9][a-z0-9-]{0,39}$"'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)

# 2. RootScript.problems$need: allow 9 args when 5 are expected (begin custom ROM)
old2 = (".method private static final problems$need(Ljava/util/List;Ljava/util/List;Lcom/fahadali/oneos/core/root/RootScript$Verb;I)V\r\n"
        "    .locals 4\r\n")
assert s.count(old2) == 1
idx = s.index(old2)
old3 = ("    invoke-interface {p0}, Ljava/util/List;->size()I\r\n\r\n"
        "    move-result v0\r\n\r\n"
        "    if-eq v0, p3, :cond_0\r\n")
j = s.index(old3, idx)
assert j - idx < 2000
new3 = ("    invoke-interface {p0}, Ljava/util/List;->size()I\r\n\r\n"
        "    move-result v0\r\n\r\n"
        "    const/16 v1, 0x9\r\n\r\n"
        "    if-ne v0, v1, :cond_sizecheck\r\n\r\n"
        "    const/4 v1, 0x5\r\n\r\n"
        "    if-ne p3, v1, :cond_0\r\n\r\n"
        "    :cond_sizecheck\r\n"
        "    if-eq v0, p3, :cond_0\r\n")
s = s[:j] + new3 + s[j + len(old3):]
wr(rs, s)
print("RootScript.smali patched")

# 3. root shell script: is_id max 40
sh = os.path.join(base, "assets", "root", "oneos_root.sh")
b = io.open(sh, "rb").read()
oldsh = b"is_id() {\n    case \"$1\" in ''|-*|*[!a-z0-9-]*) return 1 ;; esac\n    [ ${#1} -le 32 ]\n}"
newsh = b"is_id() {\n    case \"$1\" in ''|-*|*[!a-z0-9-]*) return 1 ;; esac\n    [ ${#1} -le 40 ]\n}"
assert b.count(oldsh) == 1
b = b.replace(oldsh, newsh)
io.open(sh, "wb").write(b)

new_sha = hashlib.sha256(b).hexdigest()
new_len = len(b)
new_len_hex = "0x%x" % new_len
print("root script size", new_len, new_len_hex, "sha", new_sha)

# 4. update pins (old sha + old length 0x332d4)
old_sha = "309088a5e62688e714521608ea84fec5a9577f0789ae7a5bd0f2aaf1d5a477f0"
pin_files = [
    os.path.join(base, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali"),
    os.path.join(base, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali"),
    os.path.join(base, "smali_classes8", "com", "fahadali", "oneos", "session", "RootVerbs.smali"),
]
for p in pin_files:
    s = rd(p)
    c1 = s.count(old_sha)
    c2 = s.count("0x332d4")
    s = s.replace(old_sha, new_sha).replace("0x332d4", new_len_hex)
    wr(p, s)
    print(os.path.basename(p), "sha replaced", c1, "len replaced", c2)

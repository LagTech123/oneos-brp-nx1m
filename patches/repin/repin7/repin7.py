import io, os, hashlib, re, shutil

ROOT = r"C:\Users\user\OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
SF = os.path.join(ROOT, "staged-from-phone")

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha(p):
    return sha_bytes(open(p, "rb").read())

def rd(p):
    return io.open(p, "r", encoding="utf-8", newline="").read()

def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)

def wrb(p, b):
    io.open(p, "wb").write(b)

# ---------------------------------------------------------------- new blob
LIBGUI = os.path.join(ROOT, "work", "guifix", "libgui_patched.so")
b = open(LIBGUI, "rb").read()
assert len(b) == 1778112
LIBGUI_SHA = sha_bytes(b)
assert LIBGUI_SHA == "127e63f78d45725c0dca10567a045034a5d9d32f0f11b93ad0155e4e12426d7c"
dst = os.path.join(DEC, "assets", "oneos", "files", LIBGUI_SHA)
wrb(dst, b)
print("blob libgui_patched.so", LIBGUI_SHA, len(b))

# ---------------------------------------------------------------- guest_prepare.sh
gp_path = os.path.join(SF, "guest_prepare.sh")
gp = rd(gp_path)

old1 = ('                                        $2 == "libcamera_client_patched.so" || $2 == "libcameracompatbilityinfo_patched.so" ||\n')
new1 = old1 + ('                                        $2 == "libgui_patched.so" || $2 == "libsensorservice_patched.so" ||\n')
assert gp.count(old1) == 1, "need line not found once"
gp = gp.replace(old1, new1)

old2 = ('# libsensorservice_patched.so (vivo OriginOS): One UI\'s light and hinge events as\n'
        '# scalars (make-overlays.sh; system_server aborted on the first one).\n'
        'for pair in $CAM_CL:libcamera_client.so ${CAM_CI:+$CAM_CI:libcameracompatbilityinfo.so} \\\n'
        '            libsensorservice_patched.so:libsensorservice.so; do\n')
new2 = ('# libsensorservice_patched.so (vivo OriginOS): One UI\'s light and hinge events as\n'
        '# scalars (make-overlays.sh; system_server aborted on the first one).\n'
        '# libgui_patched.so: the guest\'s own libgui.so with epoll_pwait2 (syscall 441, Linux 5.11+)\n'
        '# replaced by epoll_pwait (syscall 22, timeout in ms) on older kernels (android12-5.10):\n'
        '# BLASTBufferQueue\'s BufferReleaseReader got ENOSYS in a loop, logging "epoll_wait error\n'
        '# while waiting for buffer release" thousands of times a minute and saturating logd\n'
        '# (touch lag and held touches in the guest). guards.txt lists it, checked above.\n'
        'for pair in $CAM_CL:libcamera_client.so ${CAM_CI:+$CAM_CI:libcameracompatbilityinfo.so} \\\n'
        '            libsensorservice_patched.so:libsensorservice.so libgui_patched.so:libgui.so; do\n')
assert gp.count(old2) == 1, "bind loop not found once"
gp = gp.replace(old2, new2)
wr(gp_path, gp)
GP_SHA = sha(gp_path)
print("guest_prepare.sh", GP_SHA, os.path.getsize(gp_path))

# ---------------------------------------------------------------- guards.txt
gd_path = os.path.join(SF, "guards.txt")
gd = rd(gd_path)
assert "libgui_patched.so" not in gd
if not gd.endswith("\n"):
    gd += "\n"
gd += ('# libgui_patched.so: the guest\'s libgui.so with epoll_pwait2 replaced by epoll_pwait (syscall 22)\n'
       '# for kernels before 5.11 (android12-5.10): BLASTBufferQueue\'s buffer release wait\n'
       '%s  libgui_patched.so\n' % LIBGUI_SHA)
wr(gd_path, gd)
GUARDS_SHA = sha(gd_path)
wrb(os.path.join(DEC, "assets", "oneos", "files", GUARDS_SHA), open(gd_path, "rb").read())
print("guards.txt", GUARDS_SHA, os.path.getsize(gd_path))

# ---------------------------------------------------------------- set manifest
man_path = os.path.join(DEC, "assets", "oneos", "sets", "lineage-a16.sha256")
man = rd(man_path)
OLD_GUARDS_SHA = "8290d5cd3c9d81f7c5b491ee10c99ba155e5d02f2283508788b9ed3363aec1b7"
assert man.count(OLD_GUARDS_SHA + "  guards.txt\n") == 1
rows = []
for ln in man.split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n == "guards.txt":
        h = GUARDS_SHA
    rows.append((n, h))
assert "libgui_patched.so" not in [n for n, _ in rows]
rows.append(("libgui_patched.so", LIBGUI_SHA))
rows.sort(key=lambda x: x[0])
wr(man_path, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
MAN_SHA = sha(man_path)
print("manifest", MAN_SHA, len(rows), "entries")

# ---------------------------------------------------------------- index.txt
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert LIBGUI_SHA not in idx
if not idx.endswith("\n"):
    idx += "\n"
idx += "%s %d\n" % (LIBGUI_SHA, len(b))
wr(idx_path, idx)
print("index.txt", len([l for l in idx.split("\n") if l.strip()]), "lines")

# ---------------------------------------------------------------- stage files.sha256
fs_path = os.path.join(ROOT, "work", "stage_files_new_lf.sha256")
fs = rd(fs_path)
rows = []
for ln in fs.split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n == "guards.txt":
        h = GUARDS_SHA
    if n == "guest_prepare.sh":
        h = GP_SHA
    rows.append((n, h))
assert "libgui_patched.so" not in [n for n, _ in rows]
rows.append(("libgui_patched.so", LIBGUI_SHA))
rows.sort(key=lambda x: x[0])
txt = "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n"
wr(fs_path, txt)
wr(os.path.join(SF, "files.sha256"), txt)
print("files.sha256", sha(fs_path), len(rows), "entries")

# ---------------------------------------------------------------- scripts.sha256
sc_path = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
sc = rd(sc_path)
rows = []
for ln in sc.split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n == "guest_prepare.sh":
        h = GP_SHA
    rows.append((n, h))
rows.sort(key=lambda x: x[0])
wr(sc_path, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
SCR_SHA = sha(sc_path)
print("scripts.sha256", SCR_SHA, len(rows), "entries")

# ---------------------------------------------------------------- BuildConfig
bc_path = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
bc = open(bc_path, "rb").read()
def repl_field(buf, name, newval):
    pat = re.compile(rb'(\.field public static final ' + name + rb':Ljava/lang/String; = ")([0-9a-f]{64})(")')
    m = pat.search(buf)
    assert m, name
    return buf[:m.start(2)] + newval.encode() + buf[m.end(2):]
bc = repl_field(bc, b"SET_LINEAGE_A16_SHA256", MAN_SHA)
bc = repl_field(bc, b"SCRIPTS_SHA256", SCR_SHA)
open(bc_path, "wb").write(bc)
print("BuildConfig: SET_LINEAGE_A16_SHA256 ->", MAN_SHA, "; SCRIPTS_SHA256 ->", SCR_SHA)

# ---------------------------------------------------------------- AppAssets pinned("scripts")
aa_path = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali")
aa = open(aa_path, "rb").read()
OLD_SCR = b"448c9b8d3c3ad73b62727e4e82835dfc9346367652160068efad2136f38cf895"
assert aa.count(OLD_SCR) == 1
aa = aa.replace(OLD_SCR, SCR_SHA.encode())
open(aa_path, "wb").write(aa)
print("AppAssets scripts pin ->", SCR_SHA)

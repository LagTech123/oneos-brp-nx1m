import io, os, hashlib, shutil

ROOT = r"C:\Users\user\OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
SF = os.path.join(ROOT, "staged-from-phone")
ORIG = os.path.join(ROOT, "work", "repin10", "orig")
os.makedirs(ORIG, exist_ok=True)

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha(p):
    return sha_bytes(open(p, "rb").read())

def rd(p):
    return io.open(p, "r", encoding="utf-8", newline="").read()

def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)

def backup(rel):
    src = os.path.join(DEC, rel)
    dst = os.path.join(ORIG, rel.replace("/", "__"))
    if not os.path.exists(dst):
        shutil.copy2(src, dst)

OLD_ROOT = "411a9af2a99a5cc21b8bfa25e0eed5adffb231e64138ba12484248d9f74f3553"
OLD_ROOT_BYTES = 0x32ca5
OLD_SCRIPTS = "eebcfd61d37cd8e893b71fb70e10eada8a341b510b594698e72575d72f3e20b4"
OLD_SET = "2f4bfe59c1b3425fa3f3957d90de55febd9fcaa1bda8a78459c27a3f6b97e541"
OLD_GP = "f0111ed53f29ea2a1cdefdcb8b9c5f21ae4d8c9405c0b174cbb9ba44720f11a2"
OLD_FS = "8b23cb538a65296036009e35852fdf3ad4293afc71a57ac6c64b832e0f9a0b26"

# ---------------------------------------------------------------- inputs
nav_apk = os.path.join(ROOT, "work", "gest", "rro", "OneOSNavBar.apk")
nav_b = open(nav_apk, "rb").read()
NAV_SHA = sha_bytes(nav_b)
assert NAV_SHA == "082edf8d2ea3c7c704ecee3d0b03e3256da6d87b67aa1d3072aba6fa1a71fb85", NAV_SHA
assert len(nav_b) == 8538

for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/lineage-a16.sha256",
            "assets/oneos/sets/scripts.sha256", "assets/root/oneos_root.sh",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali",
            "smali_classes8/com/fahadali/oneos/session/AppAssets.smali",
            "smali_classes8/com/fahadali/oneos/session/RootVerbs.smali"]:
    backup(rel)
shutil.copy2(os.path.join(SF, "guest_prepare.sh"), os.path.join(ORIG, "staged__guest_prepare.sh"))
shutil.copy2(os.path.join(SF, "files.sha256"), os.path.join(ORIG, "staged__files.sha256"))

# ---------------------------------------------------------------- OneOSNavBar.apk blob + index
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert NAV_SHA not in idx
if not idx.endswith("\n"):
    idx += "\n"
idx += "%s %d\n" % (NAV_SHA, len(nav_b))
wr(idx_path, idx)
open(os.path.join(DEC, "assets", "oneos", "files", NAV_SHA), "wb").write(nav_b)
print("blob OneOSNavBar.apk", NAV_SHA, len(nav_b))

# ---------------------------------------------------------------- guest_prepare.sh
gp_path = os.path.join(SF, "guest_prepare.sh")
gp = open(gp_path, "rb").read()
assert sha_bytes(gp) == OLD_GP, "guest_prepare.sh is not the pinned one"
anchor = b'        echo "Refresh rate: framework default 120 Hz (OneOSDefaultRefresh.apk)"\nfi\n'
assert gp.count(anchor) == 1, gp.count(anchor)
block = (
b'# Navigation bar and back gesture (0.5.66, switcher/overlays/navbar): the LineageOS 24 GSI\'s framework-res has\n'
b'# config_showNavigationBar=false. DisplayPolicy reads it once when system_server starts (mHasNavigationBar=false):\n'
b'# no NavigationBar window is created, EdgeBackGestureHandler is never attached and the back gesture does nothing\n'
b'# (only Launcher3\'s own swipe-up monitor works). A static RRO in the guest\'s /oem/overlay turns the bar on; the\n'
b'# framework-res declares no overlayable resources, so /oem may override it. Only on the framework-res.apk the\n'
b'# overlay was linked against. ONEOS_GUEST_NAVBAR=0 leaves it out.\n'
b'NAVBAR_FWR=e91bf9656aa48db3e858c32c7cbc8aea14475ba72de48f1e743d12168aac422d\n'
b'if [ -f "$STAGE/OneOSNavBar.apk" ] && [ ! -L "$STAGE/OneOSNavBar.apk" ] && [ "${ONEOS_GUEST_NAVBAR:-1}" = 1 ]; then\n'
b'    NAVBAR_FWR_NOW=$($BB sha256sum "$ROOTFS/system/framework/framework-res.apk" 2>/dev/null | cut -d\' \' -f1)\n'
b'    if [ "$NAVBAR_FWR_NOW" = "$NAVBAR_FWR" ]; then\n'
b'        mkdir -p "$STAGE/oem/overlay" &&\n'
b'            cp "$STAGE/OneOSNavBar.apk" "$STAGE/oem/overlay/" &&\n'
b'            chmod 755 "$STAGE/oem" "$STAGE/oem/overlay" && chmod 644 "$STAGE/oem/overlay/OneOSNavBar.apk" &&\n'
b'            OEM_FILES="$OEM_FILES overlay/OneOSNavBar.apk" &&\n'
b'            echo "Navigation bar: config_showNavigationBar=true for the back gesture (OneOSNavBar.apk)"\n'
b'    fi\n'
b'fi\n'
)
gp = gp.replace(anchor, anchor + block)
open(gp_path, "wb").write(gp)
GP_SHA = sha_bytes(gp)
assert GP_SHA != OLD_GP
open(os.path.join(DEC, "assets", "oneos", "files", GP_SHA), "wb").write(gp)
idx = rd(idx_path)
assert GP_SHA not in idx
if not idx.endswith("\n"):
    idx += "\n"
idx += "%s %d\n" % (GP_SHA, len(gp))
wr(idx_path, idx)
print("guest_prepare.sh", GP_SHA, len(gp))

# ---------------------------------------------------------------- oneos_root.sh (set_files lineage-a16)
rs_path = os.path.join(DEC, "assets", "root", "oneos_root.sh")
rs = open(rs_path, "rb").read()
assert sha_bytes(rs) == OLD_ROOT and len(rs) == OLD_ROOT_BYTES
anchor = b'uwb_payload.img webapp_payload.img libgui_patched.so" ;;'
assert rs.count(anchor) == 1
assert b"OneOSNavBar" not in rs
rs = rs.replace(anchor, b'uwb_payload.img webapp_payload.img libgui_patched.so OneOSNavBar.apk" ;;')
open(rs_path, "wb").write(rs)
NEW_ROOT = sha_bytes(rs)
NEW_ROOT_BYTES = len(rs)
print("oneos_root.sh", NEW_ROOT, NEW_ROOT_BYTES, "(0x%x)" % NEW_ROOT_BYTES)

# ---------------------------------------------------------------- lineage-a16.sha256
la_path = os.path.join(DEC, "assets", "oneos", "sets", "lineage-a16.sha256")
la = rd(la_path)
assert sha(la_path) == OLD_SET
assert NAV_SHA not in la
rows = []
for ln in la.split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    rows.append((n, h))
assert len(rows) == 57, len(rows)
rows.append(("OneOSNavBar.apk", NAV_SHA))
rows.sort(key=lambda x: x[0])
wr(la_path, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SET = sha(la_path)
print("lineage-a16.sha256", NEW_SET, len(rows), "entries")

# ---------------------------------------------------------------- scripts.sha256
sc_path = os.path.join(DEC, "assets", "oneos", "sets", "scripts.sha256")
assert sha(sc_path) == OLD_SCRIPTS
sc = rd(sc_path)
rows = []
for ln in sc.split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n == "guest_prepare.sh":
        h = GP_SHA
    rows.append((n, h))
assert [h for n, h in rows if n == "guest_prepare.sh"] == [GP_SHA]
rows.sort(key=lambda x: x[0])
wr(sc_path, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SCRIPTS = sha(sc_path)
print("scripts.sha256", NEW_SCRIPTS, len(rows), "entries")

# ---------------------------------------------------------------- stage files.sha256
fs_path = os.path.join(ROOT, "work", "stage_files_new_lf.sha256")
assert sha(fs_path) == OLD_FS
fs = rd(fs_path)
rows = []
for ln in fs.split("\n"):
    if not ln.strip():
        continue
    h, n = ln.split("  ")
    if n == "guest_prepare.sh":
        h = GP_SHA
    rows.append((n, h))
assert len(rows) == 107, len(rows)
assert [h for n, h in rows if n == "guest_prepare.sh"] == [GP_SHA]
assert not any(n == "OneOSNavBar.apk" for n, h in rows)
rows.append(("OneOSNavBar.apk", NAV_SHA))
rows.sort(key=lambda x: x[0])
txt = "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n"
wr(fs_path, txt)
wr(os.path.join(SF, "files.sha256"), txt)
print("files.sha256", sha(fs_path), len(rows), "entries")

# ---------------------------------------------------------------- BuildConfig
bc_path = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
bc = open(bc_path, "rb").read()
assert bc.count(OLD_ROOT.encode()) == 1
bc = bc.replace(OLD_ROOT.encode(), NEW_ROOT.encode())
old_bytes_f = ("ROOT_SCRIPT_BYTES:J = 0x%xL" % OLD_ROOT_BYTES).encode()
new_bytes_f = ("ROOT_SCRIPT_BYTES:J = 0x%xL" % NEW_ROOT_BYTES).encode()
assert bc.count(old_bytes_f) == 1
bc = bc.replace(old_bytes_f, new_bytes_f)
assert bc.count(OLD_SCRIPTS.encode()) == 1
bc = bc.replace(OLD_SCRIPTS.encode(), NEW_SCRIPTS.encode())
assert bc.count(OLD_SET.encode()) == 1
bc = bc.replace(OLD_SET.encode(), NEW_SET.encode())
open(bc_path, "wb").write(bc)
print("BuildConfig updated")

# ---------------------------------------------------------------- AppAssets
aa_path = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "AppAssets.smali")
aa = open(aa_path, "rb").read()
assert aa.count(OLD_SCRIPTS.encode()) == 1, aa.count(OLD_SCRIPTS.encode())
aa = aa.replace(OLD_SCRIPTS.encode(), NEW_SCRIPTS.encode())
assert aa.count(OLD_ROOT.encode()) == 2, aa.count(OLD_ROOT.encode())
aa = aa.replace(OLD_ROOT.encode(), NEW_ROOT.encode())
old_len = ("const-wide/32 v3, 0x%x" % OLD_ROOT_BYTES).encode()
new_len = ("const-wide/32 v3, 0x%x" % NEW_ROOT_BYTES).encode()
assert aa.count(old_len) == 1
aa = aa.replace(old_len, new_len)
open(aa_path, "wb").write(aa)
print("AppAssets updated")

# ---------------------------------------------------------------- RootVerbs
rv_path = os.path.join(DEC, "smali_classes8", "com", "fahadali", "oneos", "session", "RootVerbs.smali")
rv = open(rv_path, "rb").read()
assert rv.count(OLD_ROOT.encode()) == 1
rv = rv.replace(OLD_ROOT.encode(), NEW_ROOT.encode())
old_len = ("const-wide/32 v7, 0x%x" % OLD_ROOT_BYTES).encode()
new_len = ("const-wide/32 v7, 0x%x" % NEW_ROOT_BYTES).encode()
assert rv.count(old_len) == 1
rv = rv.replace(old_len, new_len)
open(rv_path, "wb").write(rv)
print("RootVerbs updated")

# ---------------------------------------------------------------- leftover check
olds = [OLD_ROOT, OLD_SCRIPTS, OLD_SET, OLD_GP, OLD_FS]
for root, _, files in os.walk(DEC):
    for f in files:
        p = os.path.join(root, f)
        if os.path.splitext(f)[1].lower() not in (".smali", ".xml", ".json", ".txt", ".sh", ".sha256"):
            continue
        try:
            d = open(p, "rb").read()
        except Exception:
            continue
        for o in olds:
            if o.encode() in d:
                print("LEFTOVER", o[:12], p)
        if ("0x%x" % OLD_ROOT_BYTES).encode() in d and p.endswith(".smali"):
            print("LEFTOVER size", p)
print("repin10 done")

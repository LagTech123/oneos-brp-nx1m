import hashlib, os, shutil, subprocess, sys, glob

W = r"C:\Users\user\OneOS-BRP-NX1M\work"
OV = os.path.join(W, "overlay_out")
OLD = os.path.join(W, "set_old")
NEW = os.path.join(W, "newset")
OUT2 = os.path.join(W, "out2")  # services_patched.jar after guest_own_vold patch

if os.path.isdir(NEW):
    shutil.rmtree(NEW)
os.makedirs(NEW)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def cp(src, name=None):
    dst = os.path.join(NEW, name or os.path.basename(src))
    shutil.copyfile(src, dst)
    return dst

# 1. new GSI-derived files
for n in ["framework_patched.jar", "telephony-common_patched.jar", "libcamera_client_patched.so",
          "oneos-telephony.jar", "oneos-telephony.sha256", "OneOSPhoneInjection.apk",
          "OneOSPixelStatusBar.apk", "OneOSFoldCutout.apk", "OneOSTabletQs.apk"]:
    cp(os.path.join(OV, n))
for p in glob.glob(os.path.join(OV, "*_payload.img")):
    cp(p)
cp(os.path.join(OV, "libbootanimation_patched.so"), "libbootanimation_preapex_patched.so")
# services_patched.jar with guest_own_vold patch
cp(os.path.join(OUT2, "services_patched.jar"))

# 2. copies for oneui8/oneui85 camera jars (never bound on a non-One-UI host)
for n in ["framework_patched_oneui8.jar", "framework_patched_oneui85.jar"]:
    cp(os.path.join(OV, "framework_patched.jar"), n)

# 3. kept files from the old set
for n in ["OneOSGuest.apk", "OneOSPixelDoze.apk", "samcam_a.tar", "samcam_bar.tar",
          "ims-ext-common_patched.jar", "tethering_connectivity_native_a17.so",
          "vold_patched", "service.incremental_patched.so",
          "npumanager_payload.img", "webapp_payload.img"]:
    cp(os.path.join(OLD, n))

# 4. oneos-apex-requires.txt over every payload
sevenz = r"C:\Program Files\7-Zip\7z.exe"
lines = []
for p in sorted(glob.glob(os.path.join(NEW, "*_payload.img"))):
    b = subprocess.run([sevenz, "e", "-so", p, "apex_manifest.pb"], capture_output=True).stdout
    if not b:
        print("no manifest:", os.path.basename(p)); continue
    def varint(i):
        r = s = 0
        while True:
            x = b[i]; i += 1; r |= (x & 0x7f) << s; s += 7
            if x < 0x80:
                return r, i
    i, f = 0, {}
    while i < len(b):
        k, i = varint(i)
        n, w = k >> 3, k & 7
        if w == 0:
            v, i = varint(i)
        elif w == 2:
            l, i = varint(i); v = b[i:i + l]; i += l
        elif w == 1:
            v = b[i:i + 8]; i += 8
        elif w == 5:
            v = b[i:i + 4]; i += 4
        else:
            sys.exit("apex_manifest.pb: wire type %d" % w)
        f.setdefault(n, []).append(v)
    name = f[1][0].decode()
    req = [x.decode() for x in f.get(8, [])]
    if req:
        lines.append("%s %s %s" % (name, name.replace(".", "_"), " ".join(req)))
lines.sort()
with open(os.path.join(NEW, "oneos-apex-requires.txt"), "w", newline="\n") as fh:
    fh.write("".join(l + "\n" for l in lines))
print("requires lines:", len(lines))

# 5. guards.txt
g = open(os.path.join(OV, "guards.txt"), "r", newline="").read().replace("\r\n", "\n")
gl = g.rstrip("\n").split("\n")
# insert gvld comment after the charger comment line
out = []
for l in gl:
    out.append(l)
    if l.startswith("# charger power from Samsung"):
        out.append("# guest vold name: gvld (vold_patched, service.incremental_patched.so and services_patched.jar)")
extra = ["vold_patched", "service.incremental_patched.so", "framework_patched_oneui8.jar", "framework_patched_oneui85.jar"]
for n in extra:
    out.append("%s  %s" % (sha(os.path.join(NEW, n)), n))
with open(os.path.join(NEW, "guards.txt"), "w", newline="\n") as fh:
    fh.write("\n".join(out) + "\n")

# 6. report
files = sorted(os.listdir(NEW))
print("files:", len(files))
for n in files:
    print("%s %10d %s" % (sha(os.path.join(NEW, n)), os.path.getsize(os.path.join(NEW, n)), n))

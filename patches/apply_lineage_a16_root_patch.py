#!/usr/bin/env python3
"""Teach assets/root/oneos_root.sh about the lineage-a16 set (set_files, set_image, profile_set)
and update the root-script SHA-256 constants that the app checks."""
import hashlib, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
D64 = ROOT / "decoded-0.5.64"
script = D64 / "assets/root/oneos_root.sh"

raw = script.read_bytes()
CRLF = b"\r\n" in raw
s = raw.decode("utf-8").replace("\r\n", "\n")
old_hash = hashlib.sha256(raw).hexdigest()
if "lineage-a16" in s:
    raise SystemExit("root script already patched")
print("old root script sha256:", old_hash)

# 1. profile_set: universal + lineage24-infiniti -> lineage-a16 on SDK 36
a = '        "universal lineage24-infiniti") echo lineage ;;\n'
assert a in s
s = s.replace(
    a,
    '        "universal lineage24-infiniti") [ "$(getprop ro.build.version.sdk)" = 36 ] && echo lineage-a16 || echo lineage ;;\n',
    1,
)

# 2. set_files: allow the lineage-a16 extra files (same list as 0.5.78)
a = '        lineage) echo "$SET_LINEAGE framework_patched_oneui95.jar libcamera_client_patched_oneui95.so" ;;\n'
assert a in s
row = (
    '        lineage-a16) echo "$SET_LINEAGE devicelock_payload.img framework_patched_oneui8.jar '
    'framework_patched_oneui85.jar ipsec_payload.img media.swcodec_payload.img media_payload.img '
    'neuralnetworks_payload.img npumanager_payload.img os.statsd_payload.img resolv_payload.img '
    'scheduling_payload.img tethering_connectivity_native_a17.so tzdata_payload.img '
    'uprobestats_payload.img uwb_payload.img webapp_payload.img" ;;\n'
)
s = s.replace(a, a + row, 1)

# 3. set_image: lineage-a16 was built from lineage24-infiniti
a = "        lineage) echo lineage24-infiniti ;;\n"
assert a in s
s = s.replace(a, a + "        lineage-a16) echo lineage24-infiniti ;;\n", 1)

out = s.replace("\n", "\r\n").encode("utf-8") if CRLF else s.encode("utf-8")
script.write_bytes(out)
new_hash = hashlib.sha256(out).hexdigest()
print("new root script sha256:", new_hash)

# 4. update the pinned hash in the smali constants
changed = 0
for f in D64.glob("smali_classes*/**/*.smali"):
    t = f.read_text(encoding="utf-8", errors="replace")
    if old_hash in t:
        f.write_text(t.replace(old_hash, new_hash), encoding="utf-8")
        print("updated", f.relative_to(D64))
        changed += 1
print("smali files updated:", changed)

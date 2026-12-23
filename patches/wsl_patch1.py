p = "/root/oneos/upstream/scripts/patch-framework-camera.sh"
s = open(p).read()
a = 'RD=$(python3 -I "$ROOT/switcher/patches/guest_secims_ready.py" "$WORK/fw")'
b = 'RD=$(python3 -I "$ROOT/switcher/patches/guest_secims_ready.py" "$WORK/fw" || true)'
c = 'SD=$(python3 -I "$ROOT/switcher/patches/guest_secims_members.py" "$WORK/fw")'
d = 'SD=$(python3 -I "$ROOT/switcher/patches/guest_secims_members.py" "$WORK/fw" || true)'
assert a in s and c in s
s = s.replace(a, b).replace(c, d)
open(p, "w").write(s)
print("patched")

import io, os, hashlib
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"

# ---- guest_prepare.sh: netd guard block after the audioserver block ----
src = os.path.join(ROOT, "work", "oneui95_audio", "guest_prepare_new.sh")
b = open(src, "rb").read()
assert hashlib.sha256(b).hexdigest() == "a852cf267c4407fc4e8784cbf7821a007ad8d25adfc1f7ed62a9c2631d3bf6c7"
assert b.count(b"\r\n") == 0
lines = b.split(b"\n")
assert lines[10161] == b"fi", lines[10161]
assert lines[10162].startswith(b"# The guest's apps compiled by the guest's own artd"), lines[10162]
block = r'''# Host netd guard (BRP-NX1M): OneOS restarts the HOST netd for the guest's fresh DNS resolver
# (guest_start.sh "setprop ctl.restart netd"). With the session's global props saying SDK 37.x,
# the host's libnetd_updatable.so (/apex/com.android.tethering/lib64/, sha256 24a9085c...)
# takes the "26Q3+ platform" branch and aborts on this 5.10.252 kernel ("kernel version <
# 5.15.0 is unsupported"); netd then crash-loops every 5 s and host init's bootfail watchdog
# reboots the phone (boot 6: tombstones every 5 s from 20:26:59, reboot 20:31). Bind the
# patched lib (cmp w8,#0x50e -> #0x500, so 5.10 passes the gate; sha256 c7d93543...) over the
# host's file for the session; return_to_oneui.sh takes it off before netd starts again. Only
# while the guest's rootfs is mounted (not when the app restages files on One UI).
NG_TGT=/apex/com.android.tethering/lib64/libnetd_updatable.so
NG_SRC="$STAGE/oneos_libnetd_updatable.so"
if alive && [ -f "$NG_SRC" ]; then
    ng_t=$($BB sha256sum "$NG_TGT" 2>/dev/null | cut -d' ' -f1)
    ng_s=$($BB sha256sum "$NG_SRC" 2>/dev/null | cut -d' ' -f1)
    if [ "$ng_t" = 24a9085c909758794dd241d1928632f82eca42403f408c5595a896940a4004ca ] &&
        [ "$ng_s" = c7d93543e872cca7a01b740419cc911a76c94d9b8eeda46cd966647dc165827a ]; then
        if $BB mount --bind "$NG_SRC" "$NG_TGT" && grep -q " $NG_TGT " /proc/mounts; then
            echo "netd guard: host libnetd_updatable.so patched for this session (5.10 passes the 26Q3+ gate)"
        else
            echo "!!! netd guard: the bind of the patched libnetd_updatable.so failed; host netd will crash-loop"
        fi
    else
        echo "!!! netd guard: libnetd_updatable.so is not the expected one (host $ng_t, staged $ng_s); not binding"
    fi
fi'''.split("\n")
out = b"\n".join(lines[:10162] + [x.encode("ascii") for x in block] + lines[10162:])
p1 = os.path.join(ROOT, "work", "oneui95_audio", "guest_prepare_netd.sh")
open(p1, "wb").write(out)
print("guest_prepare_netd.sh", len(out), hashlib.sha256(out).hexdigest())

# ---- return_to_oneui.sh: take the bind off before netd restarts ----
src = os.path.join(ROOT, "work", "ret13", "return_to_oneui.sh")
b = open(src, "rb").read()
assert hashlib.sha256(b).hexdigest() == "da9002004b3d31a44c59a74248c87299f1b7d073ccf5e50d0e9fb65ba5446323"
assert b.count(b"\r\n") == 0
lines = b.split(b"\n")
assert lines[1511] == b"setprop ctl.restart netd", lines[1511]
block = r'''# BRP-NX1M: guest_prepare.sh binds a patched libnetd_updatable.so over the host's tethering
# apex lib for the session (the session's SDK 37 props make the original take the 26Q3+ branch
# and abort with "kernel version < 5.15.0 is unsupported" on this 5.10.252 kernel; netd then
# crash-loops and the bootfail watchdog reboots the phone, boot 6). Take it off before netd
# starts again, so One UI runs its own.
NG_LIB=/apex/com.android.tethering/lib64/libnetd_updatable.so
if zs_bound "$NG_LIB"; then
    n=0
    while [ $n -lt 5 ] && zs_bound "$NG_LIB"; do
        if [ -n "$BB" ]; then in_init_ns "$BB" umount -l "$NG_LIB" 2>/dev/null; else in_init_ns umount -D -l "$NG_LIB" 2>/dev/null; fi
        n=$((n + 1))
    done
    zs_bound "$NG_LIB" || say "netd guard: patched libnetd_updatable.so unmounted"
fi
setprop ctl.restart netd'''.split("\n")
out = b"\n".join(lines[:1511] + [x.encode("ascii") for x in block] + lines[1512:])
p2 = os.path.join(ROOT, "work", "ret13", "return_to_oneui_netd.sh")
open(p2, "wb").write(out)
print("return_to_oneui_netd.sh", len(out), hashlib.sha256(out).hexdigest())

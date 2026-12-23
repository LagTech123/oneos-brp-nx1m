import io, sys, hashlib, os
ROOT = r"C:\Users\user\OneOS-BRP-NX1M"

def rd(p):
    return io.open(os.path.join(ROOT, p), "rb").read().decode("utf-8")

def wr(p, s):
    io.open(os.path.join(ROOT, p), "wb").write(s.encode("utf-8"))

# 1. guest_prepare.sh: new feeder heredoc + marker v3
gp = rd("staged-from-phone/guest_prepare.sh")
assert gp.count("'^# oneos_wdog_v2$'") == 1
gp = gp.replace("'^# oneos_wdog_v2$'", "'^# oneos_wdog_v3$'")
hdr = 'cat > "$STAGE/oneos_wdog_feeder.sh" <<\'WDOG\'\n'
i = gp.index(hdr) + len(hdr)
j = gp.index("\nWDOG\n", i)
feeder = rd("staged-from-phone/oneos_wdog_feeder.sh")
assert feeder.endswith("done\n")
gp = gp[:i] + feeder + gp[j + 1:]
wr("staged-from-phone/guest_prepare.sh", gp)

# 2. oneos_switch.sh: kick userpet right after the framework stop
sw = rd("staged-from-phone/oneos_switch.sh")
a = ('[ -w /sys/kernel/hungtask/vm_heart ] && echo kick > /sys/kernel/hungtask/vm_heart 2>/dev/null || true\n'
     '[ -w /sys/kernel/init_watchdog/init ] && echo kick > /sys/kernel/init_watchdog/init 2>/dev/null || true\n'
     'echo "After the stop: CPU max/hw kHz: $(cpu_caps); skin: $(skin_temp)"\n')
assert sw.count(a) == 1
b = ('[ -w /sys/kernel/hungtask/vm_heart ] && echo kick > /sys/kernel/hungtask/vm_heart 2>/dev/null || true\n'
     '[ -w /sys/kernel/init_watchdog/init ] && echo kick > /sys/kernel/init_watchdog/init 2>/dev/null || true\n'
     '# Honor hangdetect_userpet (/dev/RT_Monitor): host system_server\'s watchdog thread\n'
     '# petted it every 15 s; not petted for 150 s the kernel SIGABRTs the process\n'
     '# named system_server and reboots (boot 12). guest_prepare.sh\'s watchdog feeder\n'
     '# keeps petting it with userpet_kick; kick once here too, now that host\n'
     '# system_server is stopping.\n'
     'if [ -f "$STAGE/userpet_kick" ] && [ ! -L "$STAGE/userpet_kick" ]; then\n'
     '    [ -x "$STAGE/userpet_kick" ] || chmod 700 "$STAGE/userpet_kick" 2>/dev/null || true\n'
     '    if "$STAGE/userpet_kick" 2>/dev/null; then echo "Userpet: /dev/RT_Monitor kicked"\n'
     '    else echo "Userpet: kick failed (the watchdog feeder retries)"; fi\n'
     'fi\n'
     'echo "After the stop: CPU max/hw kHz: $(cpu_caps); skin: $(skin_temp)"\n')
sw = sw.replace(a, b)
wr("staged-from-phone/oneos_switch.sh", sw)

# 3. return_to_oneui.sh: put userpet_disable back to 0 if the feeder's fallback set it
rt = rd("staged-from-phone/return_to_oneui.sh")
c = ('    done < "$S/host_hungtask_orig"\n'
     '    rm -f "$S/host_hungtask_orig"\n'
     'fi\n')
assert rt.count(c) == 1
d = c + ('# Honor hangdetect_userpet fallback (oneos_wdog_feeder.sh): put the reboot bite back on.\n'
         '[ -w /proc/hangdetect/userpet_disable ] && [ "$(cat /proc/hangdetect/userpet_disable 2>/dev/null)" = 1 ] &&\n'
         '    echo 0 > /proc/hangdetect/userpet_disable 2>/dev/null && echo "Userpet: reboot bite back on"\n')
rt = rt.replace(c, d)
wr("staged-from-phone/return_to_oneui.sh", rt)

for p in ["staged-from-phone/guest_prepare.sh", "staged-from-phone/oneos_switch.sh",
          "staged-from-phone/return_to_oneui.sh", "staged-from-phone/oneos_wdog_feeder.sh",
          "work/userpet/userpet_kick"]:
    b2 = io.open(os.path.join(ROOT, p), "rb").read()
    print(hashlib.sha256(b2).hexdigest(), len(b2), p, "crlf" if b"\r" in b2 else "lf")

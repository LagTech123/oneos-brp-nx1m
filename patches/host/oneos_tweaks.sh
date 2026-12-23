#!/system/bin/sh
# OneOS host-side tweaks for the ColorOS guest on BRP-NX1M (started as root).
# Idempotent: each helper has its own pidfile/single-instance check.
echo "$(date +%T) oneos_tweaks start (pid $$)" >> /data/local/tmp/oneos_tweaks.log
# 4 GB disk swapfile (priority -3, overflow behind zram -2); created once.
SWF=/data/local/tmp/guest.swap
if [ -f "$SWF" ] && ! grep -q "$SWF" /proc/swaps 2>/dev/null; then
  swapon "$SWF" 2>/dev/null && echo "$(date +%T) swapfile $SWF enabled" >> /data/local/tmp/oneos_tweaks.log
fi
for s in thermal_guard brightness_bridge lmkd_guest; do
  [ -f /data/local/tmp/$s.sh ] || continue
  if [ -f /data/local/tmp/$s.pid ]; then
    read p < /data/local/tmp/$s.pid 2>/dev/null
    case "$p" in ''|*[!0-9]*) ;; *) [ -d /proc/$p ] && grep -q "$s" /proc/$p/cmdline 2>/dev/null && continue ;; esac
  fi
  setsid sh /data/local/tmp/$s.sh </dev/null >/dev/null 2>&1 &
done

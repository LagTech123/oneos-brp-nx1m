#!/system/bin/sh
# OneOS host-side brightness bridge v2 for the ColorOS guest on Honor (BRP-NX1M).
# ColorOS's screen_brightness (0..8191) reaches the Honor panel node mapped to
# only 758/4095 at the slider top (8191 -> 758, 4000 -> 223), so the screen looks
# dim. This maps the slider position onto the full 0..4095 panel range.
# v2: reads the guest's settings XML directly (fast, no binder) and polls every
# 0.15 s, so ColorOS's own dim write is corrected almost immediately (no visible
# dip when waking or switching apps). Only acts while the panel node is > 0, so
# the screen-off value (0) is left to the guest.
LOG=/data/local/tmp/brightness_bridge.log
NOW=/data/local/tmp/brightness_bridge.now
PIDF=/data/local/tmp/brightness_bridge.pid
NODE=/sys/class/backlight/panel0-backlight/brightness
GSET=${BB_GSET:-/data/local/tmp/oneos/data/system/users/0/settings_system.xml}
MAXN=$(cat /sys/class/backlight/panel0-backlight/max_brightness 2>/dev/null)
case "$MAXN" in ''|*[!0-9]*) MAXN=4095 ;; esac
GUEST_MAX=${BB_GUEST_MAX:-8191}
[ -f /data/local/tmp/brightness_bridge.conf ] && . /data/local/tmp/brightness_bridge.conf

if [ -f "$PIDF" ]; then
  read old < "$PIDF" 2>/dev/null
  case "$old" in ''|*[!0-9]*) ;; *)
    if [ "$old" != "$$" ] && [ -d "/proc/$old" ] && grep -q brightness_bridge "/proc/$old/cmdline" 2>/dev/null; then exit 0; fi ;;
  esac
fi
echo $$ > "$PIDF"
log() { echo "$(date +%T) $*" >> "$LOG"; }
[ -f "$LOG" ] && [ "$(stat -c %s "$LOG" 2>/dev/null || echo 0)" -gt 131072 ] && tail -n 300 "$LOG" > "$LOG.tmp" && mv -f "$LOG.tmp" "$LOG"
echo "=== brightness_bridge v3 start $(date) node=$NODE max=$MAXN guest_max=$GUEST_MAX set=$GSET ===" >> "$LOG"
GN=/data/local/tmp/oneos/guest_mntns
guest_active() {
  read gns < "$GN" 2>/dev/null
  hdev=$(stat -L -c %d / 2>/dev/null)
  pids=""
  for n in system_server zygote64 zygote surfaceflinger bootanim; do
    pids="$pids $(pidof $n 2>/dev/null)"
  done
  for p in $pids; do
    [ -n "$gns" ] && [ "$(readlink /proc/$p/ns/mnt 2>/dev/null)" = "$gns" ] && return 0
    d=$(stat -L -c %d /proc/$p/root/ 2>/dev/null)
    [ -n "$d" ] && [ -n "$hdev" ] && [ "$d" != "$hdev" ] && return 0
  done
  return 1
}

last=-1
# One UI 9.5 (Samsung) stores screen_brightness 0..255; ColorOS/HyperOS 0..8191.
# Detected from the guest's own settings file (Samsung keys/packages), re-checked
# when the file is replaced (each session). v3 (BRP-NX1M, 2026-12-22): with the
# old fixed 8191, One UI's 255 mapped to node 127/4095, so the screen went dark
# whenever the bridge wrote after the user stopped dragging the slider.
gm=${GUEST_MAX:-8191}
gsid=""

while :; do
  if ! guest_active; then
    last=0
    gsid=""
    printf '%s guest=0 (MagicOS: idle)\n' "$(date +%H:%M:%S)" > "$NOW"
    sleep 0.5
    continue
  fi
  read cur < "$NODE" 2>/dev/null
  case "$cur" in ''|*[!0-9]*) cur=0 ;; esac
  b=""
  if [ "$cur" -gt 0 ]; then
    line=$(grep -m1 'name="screen_brightness"' "$GSET" 2>/dev/null)
    b=$(printf '%s' "$line" | sed -n 's/.*value="\([0-9]*\)".*/\1/p')
    case "$b" in
      '') b="" ;;
      *)
        gid=$(stat -c '%i:%Y' "$GSET" 2>/dev/null)
        if [ "$gid" != "$gsid" ]; then
          gsid=$gid
          if [ -n "$BB_GUEST_MAX" ]; then gm=$BB_GUEST_MAX
          elif grep -q 'com.samsung' "$GSET" 2>/dev/null; then gm=255
          else gm=8191; fi
          log "guest brightness scale: 0..$gm"
        fi
        tgt=$((b * MAXN / gm))
        [ "$tgt" -gt "$MAXN" ] && tgt=$MAXN
        [ "$tgt" -lt 0 ] && tgt=0
        if [ "$tgt" -gt 0 ] && [ "$cur" != "$tgt" ]; then
          echo "$tgt" > "$NODE" 2>/dev/null
          if [ "$tgt" != "$last" ]; then
            log "guest=$b -> node $tgt (was $cur)"
            last=$tgt
          fi
        fi
        ;;
    esac
  else
    last=0
  fi
  printf '%s setting=%s node=%s\n' "$(date +%H:%M:%S)" "${b:-?}" "$(cat $NODE 2>/dev/null)" > "$NOW"
  sleep 0.15
done

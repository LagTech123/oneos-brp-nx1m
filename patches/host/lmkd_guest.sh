#!/system/bin/sh
# lmkd_guest.sh - give the guest OS its own lmkd (userspace low-memory killer).
#
# Why: /dev is shared between MagicOS and the guest, so the guest's
# system_server connects to the HOST lmkd. The two lmkds speak different
# LMK_PROCS_PRIO packet formats ("invalid packet format"), so guest process
# priority updates are dropped and guest apps are never killed on memory
# pressure.
#
# What: inside the guest mount namespace only, overmount /dev/socket with a
# mirror of all host sockets (symlinks) minus lmkd, then start the guest's own
# /system/bin/lmkd on a private /dev/socket/lmkd. lmkd_boot creates the
# seqpacket+passcred socket like init would and execs lmkd. Host lmkd is
# untouched. If the guest system_server is still attached to host lmkd
# (guest lmkd has no accepted connection), restart host lmkd once so both
# sides reconnect to their own lmkd (init respawns host lmkd immediately).

HOSTROOTDEV=$(stat -L -c %d / 2>/dev/null)
LOG=/data/local/tmp/lmkd_guest.log
NOW=/data/local/tmp/lmkd_guest.now
echo $$ > /data/local/tmp/lmkd_guest.pid
log() { echo "$(date +%T) $*" >> "$LOG"; }
log "lmkd_guest start hostrootdev=$HOSTROOTDEV"

guest_pid() {
  gs=""; other=""
  for p in /proc/[0-9]*; do
    d=$(stat -L -c %d "$p/root/" 2>/dev/null) || continue
    [ "$d" = "$HOSTROOTDEV" ] && continue
    n=$(cat "$p/comm" 2>/dev/null)
    case "$n" in
      system_server) gs=${p#/proc/}; break ;;
      zygote64|zygote|surfaceflinger|bootanim|servicemanager) [ -z "$other" ] && other=${p#/proc/} ;;
    esac
  done
  if [ -n "$gs" ]; then echo "$gs"; else echo "$other"; fi
}

guest_lmkd_pid() {
  for p in $(pidof lmkd 2>/dev/null); do
    d=$(stat -L -c %d "/proc/$p/root/" 2>/dev/null)
    [ "$d" = "$HOSTROOTDEV" ] && continue
    echo "$p"; return
  done
}

host_lmkd_pid() {
  for p in $(pidof lmkd 2>/dev/null); do
    d=$(stat -L -c %d "/proc/$p/root/" 2>/dev/null)
    [ "$d" = "$HOSTROOTDEV" ] && { echo "$p"; return; }
  done
}

kill_stale_guest_lmkd() {
  for p in $(pidof lmkd 2>/dev/null); do
    d=$(stat -L -c %d "/proc/$p/root/" 2>/dev/null)
    [ "$d" = "$HOSTROOTDEV" ] && continue
    kill -9 "$p" 2>/dev/null
  done
}

# 1 if guest lmkd has an accepted (state 03) /dev/socket/lmkd connection
lmkd_connected() {
  for f in /proc/$1/fd/*; do
    l=$(readlink "$f" 2>/dev/null)
    case "$l" in
      socket:\[*\])
        ino=${l#socket:[}; ino=${ino%]}
        grep -q " 03 $ino /dev/socket/lmkd" /proc/net/unix 2>/dev/null && { echo 1; return; }
        ;;
    esac
  done
  echo 0
}

last_nudge=0
while true; do
  gpid=$(guest_pid)
  if [ -z "$gpid" ]; then
    kill_stale_guest_lmkd
    echo "$(date +%T) guest=0 (MagicOS)" > "$NOW"
    sleep 2
    continue
  fi
  gns=$(readlink "/proc/$gpid/ns/mnt" 2>/dev/null)
  glmk=$(guest_lmkd_pid)
  if [ -n "$glmk" ] && [ "$(readlink "/proc/$glmk/ns/mnt" 2>/dev/null)" != "$gns" ]; then
    kill -9 "$glmk" 2>/dev/null
    log "killed stale guest lmkd $glmk (old ns)"
    glmk=""
  fi
  if [ -z "$glmk" ]; then
    mirrored=$(nsenter -t "$gpid" -m /system/bin/sh /data/local/tmp/gsocket.sh status 2>/dev/null | grep -c orig_socket)
    if [ "$mirrored" = 0 ]; then
      nsenter -t "$gpid" -m /system/bin/sh /data/local/tmp/gsocket.sh setup >> "$LOG" 2>&1
      log "socket mirror set up for guest pid=$gpid ns=$gns"
    fi
    setsid nsenter -t "$gpid" -m /data/local/tmp/lmkd_boot /dev/socket/lmkd /system/bin/lmkd </dev/null >/dev/null 2>&1 &
    sleep 1
    glmk=$(guest_lmkd_pid)
    log "started guest lmkd pid=$glmk (guest system_server=$gpid)"
    last_nudge=0
  fi
  conn=0
  [ -n "$glmk" ] && conn=$(lmkd_connected "$glmk")
  if [ "$conn" = 0 ] && [ -n "$glmk" ]; then
    now=$(date +%s)
    if [ $((now - last_nudge)) -ge 60 ]; then
      hl=$(host_lmkd_pid)
      if [ -n "$hl" ]; then
        kill "$hl" 2>/dev/null
        last_nudge=$now
        log "guest lmkd $glmk not connected: restarted host lmkd $hl to force guest reconnect"
      fi
    fi
  fi
  echo "$(date +%T) guest=1 gpid=$gpid lmkd=$glmk connected=$conn" > "$NOW"
  sleep 2
done

#!/system/bin/sh
# OneOS thermal governor for the ColorOS guest (v4, 2026-12-21).
#
# Why this exists: OneOS's own heat cap (oneos_switch.sh) reads the guest's
# SKIN temperature through `dumpsys thermalservice`. In this ColorOS guest the
# thermal HAL never comes up ("HAL Ready: false", no SKIN line), so the guest
# reports skin=-, the built-in cap stays at level 0 and the CPU runs at full
# clock through a whole guest boot (82-94 C CPU zones, 44 C battery).
#
# This runs on the host and reads the shared kernel zones directly:
#   shell_front / shell_back  -> skin (mC)
#   /sys/class/power_supply/battery/temp -> battery (0.1 C)
#   cpu* / cpuss* thermal zones -> hottest CPU sensor (mC)
#
# While a guest session is active (a system_server runs in the guest's mount
# namespace):
#   CPU cap (like OneOS's heat cap, small hysteresis):
#     skin    >= 42 / 45 / 48 C  -> every cpufreq policy at 90 / 75 / 60 %
#     CPU     >= 68 / 76 / 84 C
#     battery >= 41 / 44 / 47 C (charging)  or 42 / 45 / 48 C (not charging)
#   v4.1: hold/down logic only applies while capped (lvl > 0) and can only step
#   down (before, level 0 could "drop" to dlvl=1 at CPU >= 66 C and level 1
#   could escalate to level 2 at 72 C, capping clocks for no reason).
#   v4.2: CPU threshold 72 -> 75 C (CPU zones spike to 72-74 C during short
#   app-switch bursts while skin stays 37-40 C; skin/battery/cut-off still guard).
#   v4.4: CPU ladder lowered/early mild trim: 68/76/84 C (step 8 C) with 90 %
#   at level 1 so quick app-opening bursts get trimmed just before 70 C;
#   release thresholds 65/73/81 C (3 C below trigger).
#   v4.3: level 1 is now a light 90 % trim (was 80 %), CPU release threshold
#   3 C below the trigger (72/78/84 instead of 69/75/81), battery-while-charging
#   level 1 at 41 C (was 40 C). At ~70 C CPU zones the old 80 % cap stayed
#   latched (battery >= 38 C while charging held it too) and launcher frames
#   took 12-38 ms -> stuttery close/launch animations; 90 % trim + earlier
#   release keeps them smooth while level 2/3 and the 88 C cut-off stay.
#   Hard safety cut-off: CPU sensor >= 88 C or battery >= 48 C for 3 polls
#   -> sync + power off (sys.powerctl shutdown, then reboot -p, sysrq o).
# When no guest is active the governor leaves the clocks alone (MagicOS's own
# thermal service owns them) and only keeps monitoring.
# When a guest session ends after a cap was applied, full clocks are restored
# once (as OneOS's heat cap does on return).
#
# Optional config: /data/local/tmp/thermal_guard.conf (sh syntax), e.g.
#   TG_THRESH=86000; TG_BATT_OFF=47000; TG_POLL=2; TG_NEED=3
LOG=/data/local/tmp/thermal_guard.log
NOW=/data/local/tmp/thermal_guard.now
PIDF=/data/local/tmp/thermal_guard.pid
GN=/data/local/tmp/oneos/guest_mntns

TG_THRESH=${TG_THRESH:-88000}      # CPU zone cut-off, mC
TG_BATT_OFF=${TG_BATT_OFF:-48000}  # battery cut-off, mC
TG_NEED=${TG_NEED:-3}              # consecutive polls over threshold
TG_POLL=${TG_POLL:-2}
TG_FORCE_GUEST=${TG_FORCE_GUEST:-0} # 1 = treat guest as active (testing)
TG_SKIN_LO=${TG_SKIN_LO:-42000}    # level 1 skin threshold; level 2 +3000, level 3 +6000
TG_BATT_CHG=${TG_BATT_CHG:-41000}  # level 1 battery threshold while charging
TG_BATT_DIS=${TG_BATT_DIS:-42000}  # level 1 battery threshold otherwise
TG_CPU_LO=${TG_CPU_LO:-68000}       # level 1 CPU zone threshold; level 2 +8000, level 3 +16000
TG_TEST=${TG_TEST:-0}              # 1 = cap regardless of temperature (test)
TG_HOLD=${TG_HOLD:-15}              # seconds at a level before it may drop

[ -f /data/local/tmp/thermal_guard.conf ] && . /data/local/tmp/thermal_guard.conf

# single instance
if [ -f "$PIDF" ]; then
  read old < "$PIDF" 2>/dev/null
  case "$old" in ''|*[!0-9]*) ;; *)
    if [ "$old" != "$$" ] && [ -d "/proc/$old" ] && grep -q thermal_guard "/proc/$old/cmdline" 2>/dev/null; then
      exit 0
    fi ;;
  esac
fi
echo $$ > "$PIDF"

log() { echo "$(date +%T) $*" >> "$LOG"; }
[ -f "$LOG" ] && [ "$(stat -c %s "$LOG" 2>/dev/null || echo 0)" -gt 262144 ] && tail -n 400 "$LOG" > "$LOG.tmp" && mv -f "$LOG.tmp" "$LOG"

# one-time zone discovery (no per-poll scans)
CPUZ=""; Z_FRONT=""; Z_BACK=""
for z in /sys/class/thermal/thermal_zone*; do
  read t < "$z/type" 2>/dev/null || continue
  case "$t" in
    cpu*|cpuss*) CPUZ="$CPUZ $z" ;;
    shell_front) Z_FRONT=$z ;;
    shell_back)  Z_BACK=$z ;;
  esac
done

guest_active() {
  [ "$TG_FORCE_GUEST" = 1 ] && return 0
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

set_clocks() { # pct (100 = full)
  out=""
  for p in /sys/devices/system/cpu/cpufreq/policy*; do
    read hw < "$p/cpuinfo_max_freq" 2>/dev/null || continue
    case "$hw" in ''|*[!0-9]*) continue ;; esac
    if [ "$1" -ge 100 ]; then tgt=$hw; else tgt=$((hw / 100 * $1)); fi
    [ "$tgt" -ge 691200 ] || tgt=691200
    echo "$tgt" > "$p/scaling_max_freq" 2>/dev/null
    read cur < "$p/scaling_max_freq" 2>/dev/null
    out="$out ${p##*/}=$cur/$hw"
  done
  printf '%s' "$out"
}

clocks_at() { # pct -> 0 if all policies already at that cap
  for p in /sys/devices/system/cpu/cpufreq/policy*; do
    read hw < "$p/cpuinfo_max_freq" 2>/dev/null || continue
    case "$hw" in ''|*[!0-9]*) continue ;; esac
    read cur < "$p/scaling_max_freq" 2>/dev/null
    if [ "$1" -ge 100 ]; then tgt=$hw; else tgt=$((hw / 100 * $1)); fi
    [ "$tgt" -ge 691200 ] || tgt=691200
    [ "$cur" = "$tgt" ] || return 1
  done
  return 0
}

poweroff_now() {
  log "POWER OFF: $*"
  echo "$(date +%T) POWER OFF: $*" > "$NOW"
  sync
  setprop sys.powerctl shutdown
  sleep 2
  reboot -p
  sleep 2
  echo o > /proc/sysrq-trigger
  sleep 5
}

echo "=== thermal_guard v4.4 start $(date) thresh=$TG_THRESH batt_off=$TG_BATT_OFF need=$TG_NEED poll=$TG_POLL skin_lo=$TG_SKIN_LO cpu_zones=$(echo $CPUZ | wc -w) ===" >> "$LOG"

lvl=0; over=0; bover=0; capped=0; last_chg=0

while :; do
  cpumax=0; cpucpu=""
  for z in $CPUZ; do
    read v < "$z/temp" 2>/dev/null || continue
    case "$v" in ''|*[!0-9-]*) continue ;; esac
    if [ "$v" -gt "$cpumax" ]; then cpumax=$v; read cpucpu < "$z/type" 2>/dev/null; fi
  done

  skin=0
  if [ -n "$Z_FRONT" ]; then read v < "$Z_FRONT/temp" 2>/dev/null; case "$v" in ''|*[!0-9-]*) ;; *) skin=$v ;; esac; fi
  if [ -n "$Z_BACK" ]; then read v < "$Z_BACK/temp" 2>/dev/null; case "$v" in ''|*[!0-9-]*) ;; *) [ "$v" -gt "$skin" ] && skin=$v ;; esac; fi

  read batt < /sys/class/power_supply/battery/temp 2>/dev/null
  case "$batt" in ''|*[!0-9-]*) batt=0 ;; *) batt=$((batt * 100)) ;; esac
  read bstat < /sys/class/power_supply/battery/status 2>/dev/null

  ga=0; guest_active && ga=1

  # --- hard cut-off (guest sessions only) ---
  if [ "$ga" = 1 ]; then
    if [ "$cpumax" -ge "$TG_THRESH" ]; then over=$((over + 1)); else over=0; fi
    if [ "$batt" -ge "$TG_BATT_OFF" ]; then bover=$((bover + 1)); else bover=0; fi
    if [ "$over" -ge "$TG_NEED" ] || [ "$bover" -ge "$TG_NEED" ]; then
      poweroff_now "cpu=$cpumax($cpucpu) battery=$batt over=$over bover=$bover"
      over=0; bover=0
    fi
  else
    over=0; bover=0
  fi

  # --- CPU cap level ---
  # up: raise immediately when a threshold is crossed; down: only after
  # TG_HOLD seconds at the level and only once below the lowered thresholds
  # (CPU -6000, skin/battery -2000), so the fast sensor swing from our own
  # clock change does not flap the level every poll.
  nlvl=0; dlvl=0
  now_s=$(date +%s)
  if [ "$ga" = 1 ]; then
    if [ "$TG_TEST" = 1 ]; then
      nlvl=1
    else
      for k in 3 2 1; do
        t=$((TG_SKIN_LO + (k - 1) * 3000))
        [ "$skin" -ge "$t" ] && [ "$k" -gt "$nlvl" ] && nlvl=$k
        [ "$skin" -ge $((t - 2000)) ] && [ "$k" -gt "$dlvl" ] && dlvl=$k
      done
      if [ "$bstat" = "Charging" ]; then blo=$TG_BATT_CHG; else blo=$TG_BATT_DIS; fi
      for k in 3 2 1; do
        t=$((blo + (k - 1) * 3000))
        [ "$batt" -ge "$t" ] && [ "$k" -gt "$nlvl" ] && nlvl=$k
        [ "$batt" -ge $((t - 2000)) ] && [ "$k" -gt "$dlvl" ] && dlvl=$k
      done
      # hottest CPU zone: 68 / 76 / 84 C -> 90 / 75 / 60 %
      for k in 3 2 1; do
        t=$((TG_CPU_LO + (k - 1) * 8000))
        [ "$cpumax" -ge "$t" ] && [ "$k" -gt "$nlvl" ] && nlvl=$k
        [ "$cpumax" -ge $((t - 3000)) ] && [ "$k" -gt "$dlvl" ] && dlvl=$k
      done
      if [ "$nlvl" -le "$lvl" ]; then
        if [ "$lvl" -gt 0 ] && [ $((now_s - last_chg)) -ge "$TG_HOLD" ]; then
          # only ever step DOWN from the current level; dlvl can be > lvl
          if [ "$dlvl" -lt "$lvl" ]; then nlvl=$dlvl; else nlvl=$lvl; fi
        else nlvl=$lvl; fi
      fi
    fi
  fi

  case "$nlvl" in 0) pct=100 ;; 1) pct=90 ;; 2) pct=75 ;; *) pct=60 ;; esac

  if [ "$nlvl" != "$lvl" ]; then
    if [ "$ga" = 1 ]; then
      c=$(set_clocks "$pct")
      [ "$pct" -lt 100 ] && capped=1
      log "level $lvl -> $nlvl: ${pct}%:$c (skin=$skin battery=$batt $bstat cpu=$cpumax)"
    else
      log "level $lvl -> $nlvl (no guest active: clocks untouched)"
    fi
    lvl=$nlvl; last_chg=$(date +%s)
  elif [ "$ga" = 1 ]; then
    clocks_at "$pct" || { c=$(set_clocks "$pct"); log "re-assert ${pct}%:$c (skin=$skin battery=$batt cpu=$cpumax)"; }
  fi

  # guest ended after we capped: give the clocks back once, like OneOS's heat cap
  if [ "$ga" = 0 ] && [ "$capped" = 1 ]; then
    c=$(set_clocks 100)
    capped=0; lvl=0
    log "guest ended: full clock:$c"
  fi

  printf '%s guest=%s cpu=%s(%s) skin=%s batt=%s(%s) level=%s over=%s/%s bover=%s/%s\n' \
    "$(date +%H:%M:%S)" "$ga" "$cpumax" "$cpucpu" "$skin" "$batt" "$bstat" "$lvl" "$over" "$TG_NEED" "$bover" "$TG_NEED" > "$NOW"
  sleep "$TG_POLL"
done

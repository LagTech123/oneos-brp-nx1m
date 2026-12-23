R=/data/local/tmp/repin6
S=/data/local/tmp/oneos
cp "$R/guest_prepare.sh" "$S/guest_prepare.sh"
cp "$R/oneos_switch.sh" "$S/oneos_switch.sh"
cp "$R/return_to_oneui.sh" "$S/return_to_oneui.sh"
cp "$R/userpet_kick" "$S/userpet_kick"
cp "$R/stage_files_new_lf.sha256" "$S/files.sha256"
chown root:root "$S/guest_prepare.sh" "$S/oneos_switch.sh" "$S/return_to_oneui.sh" "$S/userpet_kick" "$S/files.sha256"
chmod 755 "$S/guest_prepare.sh" "$S/oneos_switch.sh" "$S/return_to_oneui.sh"
chmod 700 "$S/userpet_kick"
chmod 644 "$S/files.sha256"
mkdir -p /data/local/tmp/oneos_strays
for f in logcat_capture.sh oneos_exynos_steady.sh; do
  if [ -e "$S/$f" ]; then mv -f "$S/$f" /data/local/tmp/oneos_strays/ && echo "moved stray $f"; fi
done
cd "$S" || exit 1
bad=0
while read -r sum name; do
  [ -z "$sum" ] && continue
  got=$(sha256sum "$name" 2>/dev/null | cut -d' ' -f1)
  if [ "$got" != "$sum" ]; then echo "MISMATCH $name got=$got want=$sum"; bad=$((bad+1)); fi
done < files.sha256
echo "verify done: $bad mismatches"
sha256sum guest_prepare.sh oneos_switch.sh return_to_oneui.sh userpet_kick files.sha256
ls -l guest_prepare.sh oneos_switch.sh return_to_oneui.sh userpet_kick files.sha256 oneos_wdog_feeder.sh

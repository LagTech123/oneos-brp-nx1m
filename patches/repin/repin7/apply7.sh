R=/data/local/tmp/repin7
S=/data/local/tmp/oneos
cp "$R/guest_prepare.sh" "$S/guest_prepare.sh" || exit 1
cp "$R/guards.txt" "$S/guards.txt" || exit 1
cp "$R/libgui_patched.so" "$S/libgui_patched.so" || exit 1
cp "$R/files.sha256" "$S/files.sha256" || exit 1
chown root:root "$S/guest_prepare.sh" "$S/guards.txt" "$S/libgui_patched.so" "$S/files.sha256"
chmod 755 "$S/guest_prepare.sh"
chmod 644 "$S/guards.txt" "$S/libgui_patched.so" "$S/files.sha256"
mkdir -p /data/local/tmp/oneos_strays
for f in logcat_capture.sh oneos_exynos_steady.sh; do
  if [ -e "$S/$f" ]; then mv -f "$S/$f" /data/local/tmp/oneos_strays/ && echo "moved stray $f"; fi
done
cd "$S" || exit 1
bad=0; n=0
while read -r sum name; do
  [ -z "$sum" ] && continue
  n=$((n+1))
  got=$(sha256sum "$name" 2>/dev/null | cut -d' ' -f1)
  if [ "$got" != "$sum" ]; then echo "MISMATCH $name got=$got want=$sum"; bad=$((bad+1)); fi
done < files.sha256
echo "verify done: $n files, $bad mismatches"
sha256sum guest_prepare.sh guards.txt libgui_patched.so files.sha256
ls -l guest_prepare.sh guards.txt libgui_patched.so files.sha256

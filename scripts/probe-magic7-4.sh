#!/system/bin/sh
echo '=== DFROOT LOG ==='
cat /sdcard/Download/DirtyFrag/dfroot_runlog.txt 2>&1
echo '=== GHOSTLOCK STATUS FILES ==='
for f in /data/local/tmp/.ghostlock_ksu.status /data/local/tmp/.ghostlock_root.log /data/local/tmp/.ghostlock_ksud.log /data/local/tmp/.ghostlock_policy.log /data/local/tmp/a/adb_port; do
  echo "--- $f ---"
  cat "$f" 2>&1 | tail -n 60
done
echo '=== RESUKISU PRESENT? ==='
pm list packages 2>/dev/null | grep -Ei 'resukisu|kernelsu-next|kowx|bakasu' || echo 'none'
echo '=== ADB/KSU FILES ==='
ls -la /data/adb/ksu /data/adb/ksu/bin 2>&1 | head -40
echo '=== DONE ==='

#!/system/bin/sh
echo '=== DF ROOT APK PATH ==='
pm path df.root 2>&1
echo '=== LOGCAT FILTER ==='
logcat -d -t 3000 2>/dev/null | grep -iE 'dfroot|dirtyfrag|exploit|ksud|no su|su daemon|libksud|grant_root|cve' | tail -n 160
echo '=== KSU SOCKETS ==='
grep -i ksu /proc/net/unix 2>/dev/null | head -20 || echo 'no-ksu-socket'
echo '=== ADB DATA ==='
ls -la /sdcard/Android/data/df.root/files 2>&1 | head -30
echo '=== DONE ==='

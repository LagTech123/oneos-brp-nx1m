#!/system/bin/sh
echo '=== PLAIN SHELL ==='
id
getenforce
echo '=== KERNEL MODULE ==='
grep -i kernelsu /proc/modules 2>&1 || echo 'no-kernelsu-module'
echo '=== SU BINARY ==='
ls -l /system/bin/su /data/adb/ksu/bin/su /data/adb/ksud 2>&1
echo '=== SU CHECK ==='
if [ -x /system/bin/su ]; then /system/bin/su -c 'id; getenforce' 2>&1; else echo 'no /system/bin/su'; fi
echo '=== KSU DIR ==='
ls -la /data/adb/ksu /data/adb/modules 2>&1 | head -40
echo '=== PROP ==='
echo "persist.log.tag=[$(getprop persist.log.tag)]"
echo '=== DONE ==='

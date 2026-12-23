#!/system/bin/sh
echo '=== STATE ==='
uname -r
getprop ro.build.display.id
getenforce
grep -i kernelsu /proc/modules 2>&1 || echo 'no-kernelsu-module'
id
ls -l /system/bin/su 2>&1
echo "persist.log.tag=[$(getprop persist.log.tag)]"
echo '=== PACKAGES ==='
pm list packages 2>/dev/null | grep -Ei 'dirtyfrag|dfroot|kernelsu|sukisu|shizuku' || echo 'none'
echo '=== VERSIONS ==='
dumpsys package df.root 2>/dev/null | grep -m1 versionName
dumpsys package me.weishu.kernelsu 2>/dev/null | grep -m1 versionName
echo '=== RECENT LOG ==='
logcat -d -t 400 2>/dev/null | grep -iE 'dirtyfrag|dfroot|ksud|No su|su daemon|grant' | tail -n 80
echo '=== LOG FILES ==='
ls -la /sdcard/Download/DirtyFrag 2>&1 | head -30
echo '=== DONE ==='

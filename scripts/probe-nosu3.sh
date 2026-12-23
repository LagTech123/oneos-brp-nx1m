#!/system/bin/sh
echo '=== RECENT DOWNLOAD FILES ==='
ls -lt /sdcard/Download 2>&1 | head -40
echo '=== LOCAL TMP DF FILES ==='
ls -la /data/local/tmp 2>&1 | grep -iE 'df|ksu|su|ko|log' | head -60
echo '=== DF ROOT INFO ==='
dumpsys package df.root 2>/dev/null | grep -E 'versionName|firstInstallTime|lastUpdateTime|targetSdk' | head -10
echo '=== ALL SU-ish BINARIES ==='
ls -l /system/bin/su /system/xbin/su /data/adb/ksu/bin/su /data/adb/ksud 2>&1
echo '=== LOGCAT AROUND DF ==='
logcat -d 2>/dev/null | grep -iE 'df.root|dfroot|DFRoot|dirtyfrag|ExploitRunner|ksud|su_daemon' | tail -n 100
echo '=== DONE ==='

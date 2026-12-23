#!/system/bin/sh
echo '=== FILESYSTEM ==='
df -h /sdcard 2>&1
echo '=== MEDIA FOLDERS ==='
du -sh /sdcard/DCIM /sdcard/Pictures /sdcard/Movies /sdcard/DCIM/Camera /sdcard/Download 2>&1
echo '=== ALL SDCARD ==='
du -sh /sdcard 2>&1
echo '=== FILE COUNTS ==='
echo -n 'DCIM files: '; find /sdcard/DCIM -type f 2>/dev/null | wc -l
echo -n 'Pictures files: '; find /sdcard/Pictures -type f 2>/dev/null | wc -l
echo -n 'Movies files: '; find /sdcard/Movies -type f 2>/dev/null | wc -l
echo '=== DONE ==='

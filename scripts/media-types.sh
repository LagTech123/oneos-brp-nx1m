#!/system/bin/sh
echo '=== EXTENSION COUNTS (DCIM) ==='
find /sdcard/DCIM -type f 2>/dev/null | sed 's/.*\.//' | tr 'A-Z' 'a-z' | sort | uniq -c | sort -rn | head -25
echo '=== VIDEO COUNT / PHOTO COUNT ==='
echo -n 'videos: '; find /sdcard/DCIM -type f 2>/dev/null | grep -icE '\.(mp4|mov|mkv|3gp|webm|avi)$'
echo -n 'photos: '; find /sdcard/DCIM -type f 2>/dev/null | grep -icE '\.(jpg|jpeg|png|heic|webp|dng|raw)$'
echo '=== DONE ==='

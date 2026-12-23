#!/system/bin/sh
find /sdcard/DCIM /sdcard/Pictures /sdcard/Movies -type f 2>/dev/null | grep -iE '\.(mp4|mov|mkv|3gp|webm|avi)$' | sort

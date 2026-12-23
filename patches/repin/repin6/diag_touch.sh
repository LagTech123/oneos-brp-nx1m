#!/system/bin/sh
F=/data/local/tmp/oneos_logs/boot.log
tail -c 2000000 "$F" > /data/local/tmp/last2m.txt
echo "--- top tags"
awk '{print $6}' /data/local/tmp/last2m.txt | sort | uniq -c | sort -rn | head -15
echo "--- InputDispatcher messages"
awk '$6=="InputDispatcher:" {print $7}' /data/local/tmp/last2m.txt | sort | uniq -c | sort -rn | head -8
echo "--- log levels of InputDispatcher"
awk '$6=="InputDispatcher:" {print $5}' /data/local/tmp/last2m.txt | sort | uniq -c
echo "--- props"
getprop log.tag.InputDispatcher
getprop persist.log.tag.InputDispatcher
getprop debug.hwui.* 2>/dev/null | head

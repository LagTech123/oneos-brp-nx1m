#!/system/bin/sh
F=/data/local/tmp/last2m.txt
echo "--- BLASTBufferQueue by pid/tid"
awk '$6=="BLASTBufferQueue:" {print $3, $4}' "$F" | sort | uniq -c | sort -rn | head -5
echo "--- BLAST sample"
awk '$6=="BLASTBufferQueue:"' "$F" | head -3 | cut -c1-170
echo "--- liblog sample"
awk '$6=="liblog" || $7=="liblog"' "$F" | head -6 | cut -c1-170
echo "--- pid names"
for p in 3114 3858 1174 28719 28246; do printf "%s %s\n" "$p" "$(cat /proc/$p/comm 2>/dev/null)"; done
echo "--- input reader thread cpu"
top -b -n 1 -H -p 1174 2>/dev/null | head -25

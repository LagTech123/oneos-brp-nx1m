#!/system/bin/sh
find /sdcard/DCIM -type f -exec ls -l {} + 2>/dev/null | awk '
{
  sz=$5; line=$0;
  if (match(line, /\.[A-Za-z0-9]+$/)) {
    ext=tolower(substr(line, RSTART+1));
    sum[ext]+=sz; cnt[ext]++
  }
}
END {
  for (e in sum) printf "%10.2f GB  %6d files  %s\n", sum[e]/1073741824, cnt[e], e
}
' | sort -rn | head -20

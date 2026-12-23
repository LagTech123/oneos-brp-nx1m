#!/system/bin/sh
echo "dynamic_partitions=$(getprop ro.boot.dynamic_partitions)"
echo "system_root=$(getprop ro.build.system_root_image)"
echo "--- DSU feature ---"
pm list features 2>/dev/null | grep -i dsu || echo none
echo "--- super partition ---"
ls -l /dev/block/by-name/super 2>&1
echo "--- dsu scratch ---"
ls /dev/block/by-name/ 2>/dev/null | grep -i scratch || echo none
echo "--- DSU props ---"
getprop | grep -i dsu || echo none

#!/system/bin/sh
for c in losetup mke2fs mkfs.ext4 resize2fs dd; do
  p=$(command -v $c 2>/dev/null)
  echo "$c = ${p:-MISSING}"
done
echo "--- busybox applets ---"
for a in losetup mke2fs dd mount; do
  /data/adb/ksu/bin/busybox --list 2>/dev/null | grep -qx "$a" && echo "$a = busybox" || echo "$a = no-busybox"
done

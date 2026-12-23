#!/system/bin/sh
echo "=== CMDLINE ==="
cat /proc/cmdline 2>/dev/null | tr ' ' '\n' | grep -i -E 'locked|verified|vbmeta|verity|unlock|bootloader|slot|device' 
echo "=== VENDOR UNLOCK PROPS ==="
getprop | grep -i -E 'unlock|flash.locked|verifiedboot|vbmeta|oem' | head -60
echo "=== UNLOCK PACKAGES ==="
pm list packages 2>/dev/null | grep -i -E 'unlock|bootloader|honor.*service|device.*unlock' | head -40
echo "=== UNLOCK BINARIES ==="
ls -l /system/bin/*unlock* /vendor/bin/*unlock* /system_ext/bin/*unlock* /product/bin/*unlock* 2>/dev/null
echo "=== FASTBOOT/ADB ==="
which fastboot adbd 2>/dev/null
echo "=== DEVINFO/BLOCK ==="
ls -l /dev/block/bootdevice/by-name/ 2>/dev/null | grep -i -E 'frp|bootloader|vbmeta|devinfo|misc|persist|abl|lk' | head -40

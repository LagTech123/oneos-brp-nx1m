#!/system/bin/sh
# Read-only feasibility probe for HONOR Magic7 Lite (BRP-NX1/NX1M).
# No partition writes, no root, no exploit execution.
echo '=== DEVICE ==='
getprop ro.product.model
getprop ro.product.name
getprop ro.product.device
getprop ro.build.version.release
getprop ro.build.version.sdk
getprop ro.build.version.security_patch
getprop ro.build.display.id
getprop ro.build.fingerprint
echo '=== BOOT / VERITY ==='
getprop ro.boot.flash.locked
getprop ro.boot.verifiedbootstate
getprop ro.boot.veritymode
echo '=== KERNEL ==='
uname -r
cat /proc/version
echo '=== IDENTITY ==='
id
getenforce
grep Cpus_allowed /proc/self/status
echo '=== TOGGLES ==='
cat /proc/sys/kernel/kptr_restrict 2>/dev/null || echo 'kptr_restrict-denied'
cat /proc/sys/kernel/perf_event_paranoid 2>/dev/null || echo 'paranoid-denied'
head -c 96 /proc/kallsyms 2>/dev/null || echo 'kallsyms-denied'
echo ''
echo '=== FACILITIES ==='
ls -l /dev/uhid 2>&1
ls -ld /sys/kernel/tracing 2>&1
ls -ld /sys/kernel/debug/tracing 2>&1
cat /proc/modules 2>/dev/null | grep -i wacom || echo 'no-wacom-module'
if [ -r /proc/config.gz ]; then
  zcat /proc/config.gz | grep -E 'CONFIG_HID_WACOM|CONFIG_KASAN|CONFIG_KASAN_HW_TAGS|CONFIG_SLAB_FREELIST|CONFIG_MODULE_SIG|CONFIG_CFI_CLANG|CONFIG_KPROBES' || echo 'no-matching-config'
else
  echo 'no-config.gz'
fi
echo '=== ROOT / EXPLOIT APPS ==='
pm list packages 2>/dev/null | grep -Ei 'kernelsu|sukisu|bakasu|kowx|dirtyfrag|sesame|ghostlock|shizuku' || echo 'none-installed'
echo '=== DONE ==='

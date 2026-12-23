#!/system/bin/sh
# OneOS host-facts probe for BRP-NX1M. Run as root on the device.
D=/data/local/tmp/oneos/host_probe_brp
mkdir -p "$D"
exec > "$D/report.txt" 2>&1
echo "=== DATE/BUILD ==="
date
getprop ro.product.model
getprop ro.product.name
getprop ro.product.device
getprop ro.hardware
getprop ro.board.platform
getprop ro.chipname
getprop ro.build.display.id
getprop ro.build.version.release
getprop ro.build.version.sdk
getprop ro.build.version.security_patch
uname -r

echo "=== FRAMEWORK JARS ==="
ls -l /system/framework/*.jar /system_ext/framework/*.jar /product/framework/*.jar 2>/dev/null

echo "=== APEX (dirs) ==="
ls -d /apex/* /product/apex/* /system/apex/* 2>/dev/null

echo "=== BINDER SERVICES (selected) ==="
service list 2>/dev/null | grep -i -E 'vold|installd|gatekeeper|weaver|fingerprint|face|ims|ril|audio|bluetooth|fingerprint|biometric|gatekeeper|keystore|apex|surface|display|power|thermal|sensors|wifi|nfc|telephony' | sort

echo "=== HAL SERVICES ==="
lshal 2>/dev/null | grep -i -E '^[[:space:]]*[a-zA-Z0-9_.]+@|vold|install|gatekeeper|weaver|fingerprint|face|ims|audio|bluetooth|display|power|thermal|sensors|wifi|nfc|telephony|firmware' | sort

echo "=== VINTF MANIFESTS ==="
for m in /vendor/etc/vintf/manifest.xml /vendor/etc/vintf/manifest/*.xml /odm/etc/vintf/manifest.xml /odm/etc/vintf/manifest/*.xml /system/etc/vintf/manifest.xml /product/etc/vintf/manifest.xml; do
  [ -f "$m" ] && { echo "--- $m ---"; grep -E '<name>|<interface>' "$m" 2>/dev/null | head -200; }
done

echo "=== DISPLAY ==="
dumpsys display 2>/dev/null | grep -i -E 'DisplayDeviceInfo|mBaseDisplayInfo|width|height|refreshRate|cutout|density|mode|HDR|color' | head -160

echo "=== SURFACEFLINGER MODES ==="
dumpsys SurfaceFlinger --display-id 2>/dev/null | head -40
dumpsys SurfaceFlinger 2>/dev/null | grep -i -E 'refresh|mode|display|fps|vsync' | head -120

echo "=== POWER / BACKLIGHT / THERMAL ==="
dumpsys power 2>/dev/null | grep -i -E 'brightness|display power|screen state|wakefulness' | head -80
ls -l /sys/class/backlight/*/brightness /sys/class/leds/lcd-backlight/brightness 2>/dev/null
cat /sys/class/thermal/thermal_zone*/type 2>/dev/null | head -60

echo "=== AUDIO HAL ==="
lshal 2>/dev/null | grep -i 'audio' | head -120
dumpsys media.audio_policy 2>/dev/null | grep -i -E 'module|device|HAL' | head -100

echo "=== BIOMETRIC / FINGERPRINT ==="
lshal 2>/dev/null | grep -i -E 'fingerprint|face|biometric' | head -80
ls -l /vendor/etc/permissions/android.hardware.fingerprint.xml /system/etc/permissions/android.hardware.fingerprint.xml 2>/dev/null

echo "=== RIL / IMS / SMS ==="
ls -l /vendor/lib64/*ril*.so /vendor/lib64/*ims*.so /vendor/lib64/libsec* 2>/dev/null
service list 2>/dev/null | grep -i -E 'ims|ril|telephony|sms' | sort

echo "=== WATCHDOG / HUNGTASK ==="
ls -l /dev/watchdog* /dev/softdog* 2>/dev/null
ls -l /sys/class/watchdog/watchdog* 2>/dev/null
for f in /proc/sys/kernel/hung_task_panic /sys/kernel/hungtask/ctl_hung_task_panic /sys/kernel/hungtask/enable /sys/kernel/hungtask/vm_heart /sys/kernel/init_watchdog/init; do
  [ -e "$f" ] && echo "$f = $(cat "$f" 2>/dev/null)"
done

echo "=== SELINUX POLICY TYPES ==="
getenforce
which seinfo sesearch 2>/dev/null
seinfo -t 2>/dev/null | head -200

echo "=== SEAPP CONTEXTS ==="
for f in /system/etc/selinux/plat_seapp_contexts /system_ext/etc/selinux/system_ext_seapp_contexts /product/etc/selinux/product_seapp_contexts /vendor/etc/selinux/vendor_seapp_contexts /odm/etc/selinux/odm_seapp_contexts; do
  [ -f "$f" ] && { echo "--- $f ($(wc -l < "$f") lines) ---"; head -40 "$f"; }
done

echo "=== KEY / FRP / GATEKEEPER ==="
ls -l /dev/block/bootdevice/by-name/frp 2>/dev/null
ls -l /data/misc/gatekeeper 2>/dev/null

echo "=== DATA LAYOUT ==="
df -h /data
ls -ld /data /data/app /data/data /data/user /data/user_de /data/media /data/misc /data/dalvik-cache /data/adb 2>/dev/null

echo "=== INSTALLD ==="
ls -l /system/bin/installd /system/bin/vold /system/lib64/libinstalld* 2>/dev/null
service list 2>/dev/null | grep -i -E 'installd|vold' | sort

echo "=== DONE ==="

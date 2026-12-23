#!/system/bin/sh
echo "=== DEVICE POLICY ==="
dumpsys device_policy 2>/dev/null | grep -i -E 'device owner|profile owner|deviceOwner|profileOwner|owner|admin|lock|unlock' | head -60
echo "=== DEVICE OWNER ==="
dumpsys device_policy 2>/dev/null | grep -i -E 'DeviceOwner|ProfileOwner' | head -30
echo "=== MDM PACKAGES ==="
pm list packages -3 2>/dev/null | head -100
echo "=== SETTINGS unlock ==="
settings list global 2>/dev/null | grep -i -E 'unlock|oem|device_owner|mdm' | head -40
settings list secure 2>/dev/null | grep -i -E 'unlock|oem|device_owner|mdm' | head -40
echo "=== USERLOCK ==="
getprop | grep -i -E 'userlock|frp|device.*lock|simlock|networklock' | head -40
echo "=== PRODUCT ==="
getprop ro.product.carrier; getprop ro.carrier; getprop gsm.operator.numeric; getprop gsm.sim.operator.numeric

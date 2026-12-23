#!/bin/bash
# Install gsiset9 and push the updated stage files to the phone.
set -e
export MSYS2_ARG_CONV_EXCL='*' MSYS_NO_PATHCONV=1
ADB="/c/Users/user/AppData/Local/Android/Sdk/platform-tools/adb.exe"
ROOT="/c/Users/user/OneOS-BRP-NX1M"
cd "$ROOT"

echo "== devices"; "$ADB" devices -l
echo "== install"
"$ADB" install -r apks/OneOS-0.5.64-gsiset9.apk

echo "== stage push"
"$ADB" push work/repin10/push/guest_prepare.sh /data/local/tmp/repin10_guest_prepare.sh
"$ADB" push work/repin10/push/OneOSNavBar.apk /data/local/tmp/repin10_OneOSNavBar.apk
"$ADB" push work/repin10/push/files.sha256 /data/local/tmp/repin10_files.sha256
"$ADB" push work/repin10/push/oneos_root.sh /data/local/tmp/repin10_oneos_root.sh

"$ADB" shell 'su -c "set -e
S=/data/local/tmp/oneos
cp /data/local/tmp/repin10_guest_prepare.sh \$S/guest_prepare.sh
chmod 755 \$S/guest_prepare.sh
chown root:root \$S/guest_prepare.sh
chcon --reference=\$S/oneos_switch.sh \$S/guest_prepare.sh 2>/dev/null || true
cp /data/local/tmp/repin10_OneOSNavBar.apk \$S/OneOSNavBar.apk
chmod 644 \$S/OneOSNavBar.apk
chown root:root \$S/OneOSNavBar.apk
chcon --reference=\$S/OneOSPixelDoze.apk \$S/OneOSNavBar.apk 2>/dev/null || true
cp /data/local/tmp/repin10_files.sha256 \$S/files.sha256
chmod 644 \$S/files.sha256
chown root:root \$S/files.sha256
chcon --reference=\$S/guards.txt \$S/files.sha256 2>/dev/null || true
cp /data/local/tmp/repin10_oneos_root.sh \$S/bin/oneos_root.sh
chmod 755 \$S/bin/oneos_root.sh
chown root:root \$S/bin/oneos_root.sh
chcon --reference=\$S/oneos_switch.sh \$S/bin/oneos_root.sh 2>/dev/null || true
rm -f /data/local/tmp/repin10_guest_prepare.sh /data/local/tmp/repin10_OneOSNavBar.apk /data/local/tmp/repin10_files.sha256 /data/local/tmp/repin10_oneos_root.sh /data/local/tmp/OneOSNavBar.apk
echo PUSHED
sha256sum \$S/guest_prepare.sh \$S/OneOSNavBar.apk \$S/files.sha256 \$S/bin/oneos_root.sh
wc -l \$S/files.sha256
ls -laZ \$S/guest_prepare.sh \$S/OneOSNavBar.apk \$S/files.sha256 \$S/bin/oneos_root.sh
"'

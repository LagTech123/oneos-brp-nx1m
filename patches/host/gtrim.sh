#!/system/bin/sh
PKGS="com.heytap.pictorial com.heytap.colorfulengine com.coloros.assistantscreen com.heytap.accessory com.oplus.metis com.google.android.googlequicksearchbox com.android.vending com.google.android.apps.messaging"
for p in $PKGS; do
  echo "== $p"
  pm disable-user --user 0 "$p" 2>&1
done
echo ---state
dis=$(pm list packages -d 2>/dev/null)
for p in $PKGS; do
  echo "$dis" | grep -q "package:$p\$" && echo "disabled: $p" || echo "STILL ENABLED: $p"
done

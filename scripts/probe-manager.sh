#!/system/bin/sh
echo '=== MANAGERSelection LOGS ==='
logcat -d 2>/dev/null | grep -iE 'manager|sukisu|baka|kowx|kernelsu|libksud|df.root' | grep -viE 'adbd|AppFastHibernation|artd' | tail -n 120
echo '=== MANAGER APKs IN DOWNLOAD ==='
ls /sdcard/Download 2>/dev/null | grep -iE 'ksu|suki|baka|kow|kernelsu|root|apatch|magisk' | head -40
echo '=== INSTALLED MANAGERS ==='
pm list packages 2>/dev/null | grep -Ei 'kernelsu|sukisu|baka|kowx|apatch|magisk' || echo 'none-extra'
echo '=== DONE ==='

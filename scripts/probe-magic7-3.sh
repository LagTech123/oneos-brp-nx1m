#!/system/bin/sh
echo '=== TRACE TRIGGER ==='
ls -l /sys/kernel/tracing/events/kmem/rss_stat/ 2>&1
cat /sys/kernel/tracing/events/kmem/rss_stat/trigger 2>&1
test -w /sys/kernel/tracing/events/kmem/rss_stat/trigger && echo 'trigger writable' || echo 'trigger NOT writable'
echo '=== LOCAL TMP /a ==='
ls -la /data/local/tmp/a 2>&1
echo '=== .ghostlock_root.sh ==='
cat /data/local/tmp/.ghostlock_root.sh 2>&1
echo '=== .ghostlock_fixpol.sh ==='
cat /data/local/tmp/.ghostlock_fixpol.sh 2>&1
echo '=== SD DOWNLOAD DirtyFrag DIR ==='
ls -la /sdcard/Download/DirtyFrag 2>&1 | head -40
echo '=== DONE ==='

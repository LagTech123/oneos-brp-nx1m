#!/system/bin/sh
echo '=== TRACEFS (read-only checks) ==='
ls /sys/kernel/tracing/events/kmem/ 2>&1 | head -40
cat /sys/kernel/tracing/tracing_on 2>&1
test -w /sys/kernel/tracing/tracing_on && echo 'tracing_on writable' || echo 'tracing_on NOT writable'
test -w /sys/kernel/tracing/events/kmem/enable && echo 'kmem enable writable' || echo 'kmem enable NOT writable'
echo '=== BUFFER / PERF ==='
cat /proc/sys/kernel/perf_event_paranoid 2>&1
echo '=== INSTALLED VERSIONS ==='
dumpsys package me.weishu.kernelsu 2>/dev/null | grep -m1 versionName
dumpsys package com.ghostlock.app 2>/dev/null | grep -m1 versionName
dumpsys package moe.shizuku.privileged.api 2>/dev/null | grep -m1 versionName
echo '=== SDDOWNLOAD ==='
ls -la /sdcard/Download 2>&1 | head -60
echo '=== LOCAL TMP ==='
ls -la /data/local/tmp 2>&1 | head -60
echo '=== DONE ==='

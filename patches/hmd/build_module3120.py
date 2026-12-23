#!/usr/bin/env python3
"""Build the OneOS Vector 3120 module tree and ONEOS1 bundle.

Mirrors the layout OneOS used for Vector 3080 (verified file by file against
the module installed in the guest on 2026-12-23):
  lib/arm64-v8a/libzygisk.so   -> zygisk/arm64-v8a.so
  bin/arm64-v8a/dex2oat        -> bin/dex2oat64
  bin/armeabi-v7a/dex2oat      -> bin/dex2oat32
  bin/arm64-v8a/liboat_hook.so -> bin/liboat_hook64.so
  bin/armeabi-v7a/liboat_hook.so -> bin/liboat_hook32.so
  everything else              -> same relative path
  daemon                       -> OneOS variant: no /data/local/tmp/daemon.apk
                                  override, debug=false (as installed for 3080)
  .oneos-framework             -> "vector" mode 600
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "v3120")
OUT = os.path.join(HERE, "installed3120")
BUNDLE = os.path.join(HERE, "guest_vector_3120.bundle")

# (archive path in module, source path relative to zip root, mode string)
FILES = [
    ("action.sh", "action.sh", "755"),
    ("bin/dex2oat32", "bin/armeabi-v7a/dex2oat", "755"),
    ("bin/dex2oat64", "bin/arm64-v8a/dex2oat", "755"),
    ("bin/liboat_hook32.so", "bin/armeabi-v7a/liboat_hook.so", "644"),
    ("bin/liboat_hook64.so", "bin/arm64-v8a/liboat_hook.so", "644"),
    ("cli", "cli", "755"),
    ("daemon", None, "755"),  # generated below
    ("daemon.apk", "daemon.apk", "644"),
    ("framework/vector.dex", "framework/vector.dex", "644"),
    ("manager.apk", "manager.apk", "644"),
    ("module.prop", "module.prop", "644"),
    ("service.sh", "service.sh", "755"),
    ("uninstall.sh", "uninstall.sh", "755"),
    ("zygisk/arm64-v8a.so", "lib/arm64-v8a/libzygisk.so", "644"),
    (".oneos-framework", None, "600"),  # generated below
]

OLD_DAEMON_HEAD = b'''dir="${0%/*}"
tmpDaemonApk="/data/local/tmp/daemon.apk"
debug="false"

# Safely check for debug APK and set classpath
if [ -r "$tmpDaemonApk" ]; then
  java_options="-Djava.class.path=$tmpDaemonApk"
  debug="true"
else
  java_options="-Djava.class.path=$dir/daemon.apk"
fi
'''
NEW_DAEMON_HEAD = b'''dir="${0%/*}"
debug=false
java_options="-Djava.class.path=$dir/daemon.apk"
'''


def daemon_bytes():
    raw = open(os.path.join(SRC, "daemon"), "rb").read()
    if raw.count(OLD_DAEMON_HEAD) != 1:
        sys.exit("daemon: expected OneOS classpath block not found exactly once")
    out = raw.replace(OLD_DAEMON_HEAD, NEW_DAEMON_HEAD)
    # The rest of the daemon (resource-cache bind, zygote wait, exec) stays stock 3120.
    return out


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    entries = []
    for name, rel, mode in FILES:
        if name == "daemon":
            data = daemon_bytes()
        elif name == ".oneos-framework":
            data = b"vector"
        else:
            data = open(os.path.join(SRC, rel), "rb").read()
        dst = os.path.join(OUT, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(data)
        os.chmod(dst, int(mode, 8))
        entries.append((name, data, mode))
        print("%-24s %8d %s %s" % (name, len(data), mode, hashlib.sha256(data).hexdigest()[:16]))

    with open(BUNDLE, "wb") as f:
        f.write(b"ONEOS1\n")
        for name, data, mode in entries:
            nb = name.encode()
            f.write(b"%d %d %s\n" % (len(nb), len(data), mode.encode()))
            f.write(nb)
            f.write(data)
        f.write(b"0 0 0\n")
    b = open(BUNDLE, "rb").read()
    print("bundle %s %d %s" % (BUNDLE, len(b), hashlib.sha256(b).hexdigest()))


if __name__ == "__main__":
    main()

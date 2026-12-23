"""Patch OneOS guest_prepare.sh for BRP-NX1M overlayfs/xattr limitation.

On this android12-5.10 Snapdragon kernel, an overlayfs upperdir on /data
(or on tmpfs backed by /data) is refused: "upper fs does not support xattr"
then "Operation not supported on transport endpoint".  The script already
falls back to bind-copies, which silently drops several guest framework edits.

Fix: back $OV (the system_ext overlay staging dir) with a small ext4 loop
image, which supports xattr.  guest_prepare.sh only checks whether $OV is a
mount point before mounting tmpfs, so an ext4 mount there is used as-is.

Usage: python make_brp_guest_prepare.py <guest_prepare.sh> <out.sh>
"""
import sys, pathlib

OLD = '''        OV="$STAGE/system_ext_ov"
        mkdir -p "$OV"
        mount | grep -q " $OV " || $BB mount -t tmpfs -o size=1m,mode=755 tmpfs "$OV"
'''

NEW = '''        OV="$STAGE/system_ext_ov"
        mkdir -p "$OV"
        # --- BRP-NX1M port: ext4 loop upperdir for overlayfs ---
        # Stock: an upperdir on /data (or tmpfs on /data) is refused by this
        # kernel ("upper fs does not support xattr" / "Operation not supported
        # on transport endpoint"), and the bind-copy fallback silently drops
        # guest framework edits.  ext4 supports xattr, so use a 256 MB loop.
        if ! mount | grep -q " $OV "; then
            OV_IMG="$STAGE/ov_ext4.img"
            if [ ! -f "$OV_IMG" ]; then
                dd if=/dev/zero of="$OV_IMG" bs=1M count=256 2>/dev/null
                /system/bin/mkfs.ext4 -F -O ^has_journal "$OV_IMG" >/dev/null 2>&1 || \\
                    /system/bin/mke2fs -t ext4 -F -O ^has_journal "$OV_IMG" >/dev/null 2>&1 || true
            fi
            OV_LOOP=$(/system/bin/losetup -f 2>/dev/null | head -n 1)
            if [ -z "$OV_LOOP" ]; then
                for n in 100 101 102 103 104 105 106 107 108 109; do
                    [ -e /dev/block/loop$n ] || continue
                    OV_LOOP="/dev/block/loop$n"; break
                done
            fi
            if [ -n "$OV_LOOP" ] && /system/bin/losetup "$OV_LOOP" "$OV_IMG" 2>/dev/null &&
               $BB mount -t ext4 "$OV_LOOP" "$OV" 2>/dev/null; then
                echo "BRP-NX1M: ext4 loop upperdir mounted at $OV ($OV_LOOP)"
            else
                $BB mount -t tmpfs -o size=1m,mode=755 tmpfs "$OV" 2>/dev/null || true
                echo "BRP-NX1M: ext4 upperdir failed; fell back to tmpfs"
            fi
            unset OV_LOOP OV_IMG n
        fi
        # --- end BRP-NX1M port ---
'''

src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
text = src.read_text(encoding="utf-8", errors="surrogateescape")
if text.count(OLD) != 1:
    raise SystemExit(f"expected exactly one match, found {text.count(OLD)}")
out = text.replace(OLD, NEW)
dst.write_text(out, encoding="utf-8", errors="surrogateescape")
print(f"patched {src} -> {dst} ({len(text)} -> {len(out)} bytes)")

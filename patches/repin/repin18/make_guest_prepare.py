import io, os, hashlib
ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
src = os.path.join(ROOT, "work", "ret13", "guest_prepare.sh")
b = open(src, "rb").read()
assert hashlib.sha256(b).hexdigest() == "63eccdd6c8431731b85eac7aed8423459d494800413dee1c3906f3c4558f748f"
assert b.count(b"\r\n") == 0, "CRLF present"
lines = b.split(b"\n")
# line 10133 (1-based) is the 'fi' closing the ONE UI 9.5 libaudiopolicycomponents block
assert lines[10132] == b"fi", lines[10132]
assert lines[10133].startswith(b"# The guest's apps compiled by the guest's own artd"), lines[10133]
block = r'''# One UI 9.5 audio (BRP-NX1M): the guest image has no /vendor or /odm, so the guest audioserver's
# EffectsConfig finds no audio_effects.xml it can parse; AudioPolicyEffects then marks the XML config
# invalid and aborts on the first output ("Failed to load XML effect configuration"), killing the
# guest's system_server (boot 5: auto-return, then the host audio gate's failsafe reboot).
# NOP the LOG_ALWAYS_FATAL_IF in addOutputSessionEffects (0x2a0f2c: tbz w8,#0 -> nop), bound over the
# guest's file. Only when audioserver is beta 2's (sha256 be00565e...), checked against the patched
# sha256. ONEOS_GUEST_AUDIOSERVER_PATCH=0 leaves the binary as it is.
if [ "$ONEUI95_IMAGE" = 1 ] && [ "${ONEOS_GUEST_AUDIOSERVER_PATCH:-1}" = 1 ]; then
    as_src="$ROOTFS/system/bin/audioserver"
    as_dst="$STAGE/oneui95_audioserver"
    as_sum=$($BB sha256sum "$as_src" 2>/dev/null | cut -d' ' -f1)
    if [ "$as_sum" = be00565e91f705ad911843406c582965091dcff1fa3ffaf640d2f33502e830c9 ]; then
        rm -f "$as_dst"
        if cp "$as_src" "$as_dst" &&
            $BB printf '\037\040\003\325' | $BB dd of="$as_dst" bs=1 seek=2756396 conv=notrunc 2>/dev/null &&
            [ "$($BB sha256sum "$as_dst" | cut -d' ' -f1)" = eb84466b902e6b62fc15d7b4de907adb26d867aee76395de00f33c6ac7504194 ]; then
            chown 0:2000 "$as_dst"; chmod 0755 "$as_dst"
            $BB chcon u:object_r:audioserver_exec:s0 "$as_dst" 2>/dev/null || true
            $BB mount --bind "$as_dst" "$as_src" &&
                echo "One UI 9.5 audio: audioserver survives a missing XML effect configuration" ||
                echo "!!! One UI 9.5 audio: the bind of the patched audioserver failed"
        else
            rm -f "$as_dst"
            echo "!!! One UI 9.5 audio: patching audioserver failed; the image's own"
        fi
    elif [ -n "$as_sum" ]; then
        echo "One UI 9.5 audio: audioserver is not beta 2's ($as_sum); left as it is"
    fi
fi'''.split("\n")
out = b"\n".join(lines[:10133] + [x.encode("ascii") for x in block] + lines[10133:])
dst = os.path.join(ROOT, "work", "oneui95_audio", "guest_prepare_new.sh")
open(dst, "wb").write(out)
print("written", len(out), hashlib.sha256(out).hexdigest())

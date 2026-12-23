import io, hashlib
SRC = r"C:/Users/user/OneOS-BRP-NX1M/work/repin25/return_to_oneui_src.sh"
DST = r"C:/Users/user/OneOS-BRP-NX1M/work/repin25/return_to_oneui_patched.sh"
s = io.open(SRC, "r", encoding="utf-8", newline="").read()

old_audio = '''# Audio: a fresh HAL for One UI (the guest's audioserver drove it), then One
# UI's audioserver. AudioService waits for the policy service with no timeout.
setprop ctl.stop audioserver
AHAL=$(cat $S/host_audio_hal_svcs 2>/dev/null)
for s in $AHAL; do setprop ctl.stop $s; done
[ -n "$AHAL" ] && sleep 1
for s in $AHAL; do setprop ctl.start $s; done
rm -f $S/host_audio_hal_svcs
setprop ctl.start audioserver
# 0.5.63 (A36 ColorOS pr456test5): after an audio HAL restart loop in the session One UI's audioserver did not
# register in 20 s and the failsafe rebooted (temp root lost). Once more from a clean state before that: both
# stopped, the HAL started alone, then the audioserver.
if ! wait_found media.audio_policy 20; then
    say "audio: One UI's audioserver did not register in 20 s (audioserver $(getprop init.svc.audioserver), HAL ${AHAL:-?}); both once more"
    [ -n "$AHAL" ] || AHAL=$(getprop | sed -n 's/^\\[init\\.svc\\.\\(vendor\\.audio-hal[^]]*\\)\\]: \\[\\(running\\|restarting\\)\\]$/\\1/p' | tr '\\n' ' ')
    setprop ctl.stop audioserver
    for s in $AHAL; do setprop ctl.stop $s; done
    sleep 2
    for s in $AHAL; do setprop ctl.start $s; done
    sleep 1
    setprop ctl.start audioserver
    wait_found media.audio_policy 20 || failsafe "One UI's audioserver did not register (also after a second start)"
    say "audio: One UI's audioserver registered at the second start"
fi
'''
new_audio = '''# Audio: a fresh HAL for One UI (the guest's audioserver drove it), then One
# UI's audioserver. AudioService waits for the policy service with no timeout.
setprop ctl.stop audioserver
AHAL=$(cat $S/host_audio_hal_svcs 2>/dev/null)
for s in $AHAL; do setprop ctl.stop $s; done
[ -n "$AHAL" ] && sleep 1
for s in $AHAL; do setprop ctl.start $s; done
rm -f $S/host_audio_hal_svcs
setprop ctl.start audioserver
# BRP-NX1M (Honor): One UI's audioserver (libaudiopolicymanager.honor.so) blocks in its policy manager init
# until the "activity" service (system_server) exists: "ServiceManagerCppClient: Waited one second for
# activity". At boot zygote starts alongside it; at the in-place return zygote only starts below this point.
# Waiting 20 s for media.audio_policy here and restarting HAL+audioserver failed every return after a real
# One UI 9.5 session (runs 23-25: "One UI's audioserver did not register (also after a second start)"; run 25:
# audioserver up 22:45:21, blocked on activity from 22:45:32). So wait 5 s here; if the audioserver is alive
# but not registered yet, go on and start the framework, then wait for it after zygote (below).
if wait_found media.audio_policy 5; then
    :
elif [ "$(getprop init.svc.audioserver)" = running ]; then
    say "audio: One UI's audioserver is running, media.audio_policy not registered yet (waiting for the framework); checked again after zygote"
else
    # 0.5.63 (A36 ColorOS pr456test5): after an audio HAL restart loop in the session One UI's audioserver did not
    # register in 20 s and the failsafe rebooted (temp root lost). Once more from a clean state before that: both
    # stopped, the HAL started alone, then the audioserver.
    say "audio: One UI's audioserver did not register in 5 s (audioserver $(getprop init.svc.audioserver), HAL ${AHAL:-?}); both once more"
    [ -n "$AHAL" ] || AHAL=$(getprop | sed -n 's/^\\[init\\.svc\\.\\(vendor\\.audio-hal[^]]*\\)\\]: \\[\\(running\\|restarting\\)\\]$/\\1/p' | tr '\\n' ' ')
    setprop ctl.stop audioserver
    for s in $AHAL; do setprop ctl.stop $s; done
    sleep 2
    for s in $AHAL; do setprop ctl.start $s; done
    sleep 1
    setprop ctl.start audioserver
    if wait_found media.audio_policy 20; then
        say "audio: One UI's audioserver registered at the second start"
    elif [ "$(getprop init.svc.audioserver)" = running ]; then
        say "audio: One UI's audioserver is running, media.audio_policy not registered yet (waiting for the framework); checked again after zygote"
    else
        failsafe "One UI's audioserver did not register (also after a second start)"
    fi
fi
'''
assert s.count(old_audio) == 1, ("old_audio", s.count(old_audio))
s = s.replace(old_audio, new_audio)

old_gateb = '''for name in vold SurfaceFlinger media.audio_policy media.audio_flinger installd; do
    wait_found "$name" 5 || failsafe "$name is not registered"
done
'''
new_gateb = '''# media.audio_policy/media.audio_flinger are checked after zygote starts (Honor's audioserver waits for
# the "activity" service; see the audio block above).
for name in vold SurfaceFlinger installd; do
    wait_found "$name" 5 || failsafe "$name is not registered"
done
'''
assert s.count(old_gateb) == 1, ("old_gateb", s.count(old_gateb))
s = s.replace(old_gateb, new_gateb)

old_zyg = '''# One UI's zygote_next if anything stopped it (0.4.25-hyperos's switch did).
if [ "$(base_prop init.svc.zygote_next)" = running ] && [ "$(getprop init.svc.zygote_next)" != running ]; then
    setprop ctl.start zygote_next
    say "One UI's zygote_next started"
fi
'''
new_zyg = old_zyg + '''
# Audio gate after zygote: Honor's audioserver publishes media.audio_policy only once the "activity" service
# (system_server) exists (see the audio block above).
wait_found media.audio_policy 30 || failsafe "One UI's audioserver did not register after the framework started"
wait_found media.audio_flinger 10 || failsafe "media.audio_flinger is not registered"
say "audio: One UI's audioserver registered (media.audio_policy, media.audio_flinger)"
'''
assert s.count(old_zyg) == 1, ("old_zyg", s.count(old_zyg))
s = s.replace(old_zyg, new_zyg)

io.open(DST, "w", encoding="utf-8", newline="").write(s)
b = open(DST, "rb").read()
print("bytes", len(b), "sha", hashlib.sha256(b).hexdigest())

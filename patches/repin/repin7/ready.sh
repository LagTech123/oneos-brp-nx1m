cd /data/local/tmp/oneos || exit 1
ls -l libgui_patched.so guest_prepare.sh guards.txt files.sha256
echo ---
grep -c . files.sha256
grep libgui files.sha256
grep libgui guards.txt
echo ---
pgrep -af kmsg_capture | head -2
grep -E "FULL_LOGS|RETURN_MODE|PROFILE" session.env

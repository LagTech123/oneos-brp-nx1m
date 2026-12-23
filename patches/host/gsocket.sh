#!/system/bin/sh
# Runs INSIDE the guest mount namespace (via nsenter -t <guest_pid> -m).
# Gives the guest its own /dev/socket/lmkd: mirrors every other host socket
# as a symlink into a private dir and overmounts /dev/socket with it.
ORIG=/data/local/tmp/orig_socket
SOCKDIR=/data/local/tmp/lmkd_sock
case "$1" in
setup)
  umount /dev/socket 2>/dev/null
  umount $ORIG 2>/dev/null
  rm -rf $SOCKDIR
  mkdir -p $ORIG $SOCKDIR
  mount -o bind /dev/socket $ORIG || { echo "orig bind fail"; exit 1; }
  n=0
  for e in $ORIG/*; do
    b=${e##*/}
    [ "$b" = lmkd ] && continue
    ln -s "$e" "$SOCKDIR/$b"
    n=$((n+1))
  done
  mount -o bind $SOCKDIR /dev/socket || { echo "sockdir bind fail"; exit 1; }
  echo "mirrored $n entries"
  echo "guest lmkd in view: $(ls /dev/socket/lmkd 2>&1)"
  echo "guest logd -> $(readlink /dev/socket/logd 2>&1)"
  ;;
undo)
  umount /dev/socket 2>/dev/null
  umount $ORIG 2>/dev/null
  rm -rf $SOCKDIR
  echo "undo done: $(ls -l /dev/socket/lmkd 2>&1)"
  ;;
status)
  echo "guest view lmkd: $(ls -l /dev/socket/lmkd 2>&1)"
  echo "guest view logd -> $(readlink /dev/socket/logd 2>&1)"
  ;;
esac

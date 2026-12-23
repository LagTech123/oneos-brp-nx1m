oneui95_usbprop_patch() ( # <source services_patched.jar> <output JAR>
    case "$($BB sha256sum "$1" 2>/dev/null | cut -d' ' -f1)" in
        a12c5c3b6da2dede2f7baab91d45e8eda9bbc972e5c3b082235c0e516ac88b28)
            cp "$1" "$2" &&
            printf '\022\063\376\017' | $BB dd of="$2" bs=1 seek=1109048 conv=notrunc 2>/dev/null &&
            printf '\242\360\353\035\032\340\036\070\323\073\014\025\177\060\135\272\277\105\376\254\365\277\314\015' | $BB dd of="$2" bs=1 seek=1109111 conv=notrunc 2>/dev/null &&
            printf '\146\147\060\060\061' | $BB dd of="$2" bs=1 seek=6717533 conv=notrunc 2>/dev/null &&
            printf '\134\324\152\040' | $BB dd of="$2" bs=1 seek=16220097 conv=notrunc 2>/dev/null &&
            printf '\325' | $BB dd of="$2" bs=1 seek=16220161 conv=notrunc 2>/dev/null &&
            printf '\147\077\230\125\305\046\336\166\322\273\220\165\164\213\335\172\100\170\362\153\232\271' | $BB dd of="$2" bs=1 seek=16220163 conv=notrunc 2>/dev/null &&
            printf '\146\147\060\060\061' | $BB dd of="$2" bs=1 seek=22269069 conv=notrunc 2>/dev/null &&
            printf '\150' | $BB dd of="$2" bs=1 seek=22269092 conv=notrunc 2>/dev/null &&
            printf '\155' | $BB dd of="$2" bs=1 seek=22269118 conv=notrunc 2>/dev/null &&
            printf '\144' | $BB dd of="$2" bs=1 seek=22626495 conv=notrunc 2>/dev/null &&
            printf '\165' | $BB dd of="$2" bs=1 seek=22627326 conv=notrunc 2>/dev/null &&
            printf '\165' | $BB dd of="$2" bs=1 seek=22627342 conv=notrunc 2>/dev/null &&
            printf '\165' | $BB dd of="$2" bs=1 seek=22627362 conv=notrunc 2>/dev/null &&
            printf '\166' | $BB dd of="$2" bs=1 seek=22627382 conv=notrunc 2>/dev/null &&
            printf '\167' | $BB dd of="$2" bs=1 seek=22627397 conv=notrunc 2>/dev/null &&
            printf '\167' | $BB dd of="$2" bs=1 seek=22627418 conv=notrunc 2>/dev/null &&
            printf '\022\063\376\017' | $BB dd of="$2" bs=1 seek=31527377 conv=notrunc 2>/dev/null &&
            printf '\134\324\152\040' | $BB dd of="$2" bs=1 seek=31527458 conv=notrunc 2>/dev/null &&
            [ "$($BB sha256sum "$2" 2>/dev/null | cut -d' ' -f1)" = "261d23e70321b0a4f41e4d4618c890a1a4a94a427e04e0cc5591452a835a41a1" ]
            ;;
        *) return 1 ;;
    esac
)

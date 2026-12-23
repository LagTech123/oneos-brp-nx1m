import io, hashlib
SRC = r"C:/Users/user/OneOS-BRP-NX1M/work/repin24/guest_prepare_usbprop.sh"
DST = r"C:/Users/user/OneOS-BRP-NX1M/work/repin26/guest_prepare_ddcfallback.sh"
s = io.open(SRC, "r", encoding="utf-8", newline="").read()

old = '''    if $BB mount -t overlay overlay -o "ro,lowerdir=$DOV/up:$PETC" "$PETC"; then
        echo "Display config: product/etc/displayconfig/display_port_ for ports ${DDC_PORTS:-none} (One UI's nits curve$([ "$DDC_LIGHTS" = 1 ] && echo " on the lights HAL's scale"), brightnessMaximum${DDC_MAX:- none}$([ $DDC_PROX = 1 ] && echo ", Samsung's IR proximity")$([ $DDC_AUTO = 1 ] && echo ", One UI-like auto brightness"))"
    else
        echo "Display config: read-only overlay on product/etc refused, left out"
    fi
'''
new = '''    if $BB mount -t overlay overlay -o "ro,lowerdir=$DOV/up:$PETC" "$PETC"; then
        echo "Display config: product/etc/displayconfig/display_port_ for ports ${DDC_PORTS:-none} (One UI's nits curve$([ "$DDC_LIGHTS" = 1 ] && echo " on the lights HAL's scale"), brightnessMaximum${DDC_MAX:- none}$([ $DDC_PROX = 1 ] && echo ", Samsung's IR proximity")$([ $DDC_AUTO = 1 ] && echo ", One UI-like auto brightness"))"
    else
        # BRP-NX1M (Honor, kernel 5.10.252): overlayfs is refused here ("Operation not
        # supported on transport endpoint", as on the android12-5.10 kernels the system_ext
        # fallbacks were made for). Without our display_port_<port>.xml One UI keeps the
        # image's own brightness map (brightnessMaximum 5.0, 468 nits per float): its
        # SurfaceFlinger then gets the brightness over brightnessMaximum and Honor's composer
        # writes only a fifth of the panel's range (slider top 20 %, node 819 of 4095), which
        # is why the host brightness bridge had to map the setting onto the node. Bound copies
        # instead (farm_dir, like system_ext): product/etc gets a displayconfig folder holding
        # our files, read-only; the image's own displayconfig entries are bound beside them.
        DDC_FARM=0
        if [ -d "$PETC/displayconfig" ]; then
            DDC_PTS=""
            for f in "$DOV/up/displayconfig/"*.xml; do [ -f "$f" ] || continue; DDC_PTS="$DDC_PTS ${f##*/}"; done
            # shellcheck disable=SC2086
            if [ -n "$DDC_PTS" ] && farm_dir "$PETC/displayconfig" "$STAGE/product_etc_ddc_farm" $DDC_PTS; then
                DDC_FARM=1
                for f in "$DOV/up/displayconfig/"*.xml; do
                    [ -f "$f" ] || continue
                    $BB mount --bind "$f" "$PETC/displayconfig/${f##*/}" || { DDC_FARM=0; break; }
                done
            fi
        elif farm_dir "$PETC" "$STAGE/product_etc_farm" displayconfig/; then
            $BB mount --bind "$DOV/up/displayconfig" "$PETC/displayconfig" && DDC_FARM=1
        fi
        if [ "$DDC_FARM" = 1 ]; then
            echo "Display config: product/etc/displayconfig/display_port_ for ports ${DDC_PORTS:-none} (One UI's nits curve$([ "$DDC_LIGHTS" = 1 ] && echo " on the lights HAL's scale"), brightnessMaximum${DDC_MAX:- none}$([ $DDC_PROX = 1 ] && echo ", Samsung's IR proximity")$([ $DDC_AUTO = 1 ] && echo ", One UI-like auto brightness")) - bound copies, no overlayfs"
        else
            echo "Display config: read-only overlay on product/etc refused, and the bound copy failed; left out"
        fi
    fi
'''
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(DST, "w", encoding="utf-8", newline="").write(s)
b = open(DST, "rb").read()
print("bytes", len(b), "sha", hashlib.sha256(b).hexdigest())

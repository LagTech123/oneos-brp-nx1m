import io, os, hashlib
ROOT = "/mnt/c/Users/user/OneOS-BRP-NX1M"
SRC = os.path.join(ROOT, "work/decoded-0.5.64/assets/oneos/files/dac593da8b4b0f30afc055f32dacf6a2659273f911adb051c690012a5f51d3c0")
OUT = os.path.join(ROOT, "work/repin31/guest_start_sfretry.sh")

s = io.open(SRC, "r", encoding="utf-8", newline="").read()
assert hashlib.sha256(s.encode("utf-8")).hexdigest() == "dac593da8b4b0f30afc055f32dacf6a2659273f911adb051c690012a5f51d3c0"

OLD = '''else
    service call SurfaceFlinger 1008 i32 1 > /data/sf_1008.log 2>&1
    echo "[Pivoted Root] SurfaceFlinger HW overlays disabled: $(cat /data/sf_1008.log)"
fi
'''
NEW = '''else
    # Fix K (oneuifix23): the call used to run once right after the 5 s wait for
    # the service name. In the oneuifix22 boot SurfaceFlinger registered later
    # than that: /data/sf_1008.log said "service: Service SurfaceFlinger does
    # not exist", nothing was forced, and the status/nav bars (SDE overlay
    # planes) stayed hidden under the full-screen GPU_TARGET layer on the
    # physical panel. Retry in the background until the transaction returns
    # Parcel(NULL); boot continues meanwhile. Re-assert a few times while the
    # guest finishes booting in case SF display setup or a restart clears it.
    (
        n=0
        out=""
        while [ $n -lt 900 ]; do
            out=$(service call SurfaceFlinger 1008 i32 1 2>&1)
            case "$out" in
                *"Parcel(NULL)"*) break ;;
            esac
            n=$((n + 1)); sleep 0.5
        done
        case "$out" in
            *"Parcel(NULL)"*)
                printf '%s\\n' "$out" > /data/sf_1008.log
                echo "[Pivoted Root] SurfaceFlinger HW overlays disabled after $((n / 2))s: $out"
                for w in 5 10 15 30; do
                    sleep $w
                    out=$(service call SurfaceFlinger 1008 i32 1 2>&1)
                    case "$out" in *"Parcel(NULL)"*) printf '%s\\n' "$out" > /data/sf_1008.log ;; esac
                done
                ;;
            *)
                echo "[Pivoted Root] WARNING: SurfaceFlinger HW overlays could not be disabled (transaction 1008 failed: $out)"
                ;;
        esac
    ) </dev/null 2>/dev/null &
fi
'''
assert s.count(OLD) == 1, s.count(OLD)
s = s.replace(OLD, NEW)
assert s.count("service call SurfaceFlinger 1008 i32 1 > /data/sf_1008.log 2>&1") == 1
# the only remaining direct call is the run-44 auto-force branch (unchanged)
assert s.count("service call SurfaceFlinger 1008 i32 1") == 3, s.count("service call SurfaceFlinger 1008 i32 1")
io.open(OUT, "w", encoding="utf-8", newline="").write(s)
b = s.encode("utf-8")
print("new guest_start.sh:", hashlib.sha256(b).hexdigest(), len(b))

import io, os, hashlib, textwrap

ROOT = r"C:\Users\user\OneOS-BRP-NX1M"
SRC = os.path.join(ROOT, r"work\decoded-0.5.64\assets\oneos\files\219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a")
OUT = os.path.join(ROOT, r"work\repin32\guest_prepare_img.sh")
IMG = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "device_image.png"))

OLD_SHA = "219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a"
img = open(IMG, "rb").read()
IMG_SHA = hashlib.sha256(img).hexdigest()
assert len(img) == 239205 and IMG_SHA == "8452e86b623a0255c7e1e4acd5f621621c75e513d6edcd9c48351d87683a59b5", (len(img), IMG_SHA)
b64 = "\n".join(textwrap.wrap(base64_str := __import__("base64").b64encode(img).decode("ascii"), 76))

s = io.open(SRC, "r", encoding="utf-8", newline="").read()
assert hashlib.sha256(s.encode("utf-8")).hexdigest() == OLD_SHA

ANCHOR = 'echo "=== 5.10 $(date +%T) realign ==="\n'
assert s.count(ANCHOR) == 1, s.count(ANCHOR)

BLOCK = '''# One UI 9.5: the About phone header's device image (oneuifix24). SecSettings draws
# files/DeviceImage.png from its device-protected data dir beside the device name
# (DeviceInfoHeader.initDeviceImage); Samsung normally downloads it through its SCPM
# service for the model's product code, which never answers here, so the stock
# One UI 9.5 header has no picture. A user picture wins (internal storage OneOS folder,
# see the list below), else the built-in one (the owner's pick) is decoded here.
# Runs after the realign above so owner/mode/context stay 1000:1000 0644
# system_app_data_file. The mtime is put ahead of now: SecMyDeviceInfoFragment.onCreate
# treats a file older than a day as stale and starts DeviceImageManager (SCPM request).
if [ "$ONEUI95_IMAGE" = 1 ]; then
    oneui95_img_dir="$STAGE/data/user_de/0/com.android.settings/files"
    oneui95_img_dst="$oneui95_img_dir/DeviceImage.png"
    if [ -d "$oneui95_img_dir" ] && [ ! -L "$oneui95_img_dir" ] && [ ! -L "$oneui95_img_dst" ]; then
        oneui95_img_src=""
        for oneui95_img_c in \\
            /data/media/0/OneOS/device_image.png /data/media/0/OneOS/device_image.jpg \\
            /data/media/0/OneOS/device_image.jpeg /data/media/0/OneOS/device_image.webp \\
            /sdcard/OneOS/device_image.png /sdcard/OneOS/device_image.jpg \\
            "$STAGE/data/media/0/OneOS/device_image.png" "$STAGE/data/media/0/OneOS/device_image.jpg" \\
            "$STAGE/device_image.png"; do
            if [ -s "$oneui95_img_c" ] && [ ! -d "$oneui95_img_c" ]; then oneui95_img_src=$oneui95_img_c; break; fi
        done
        oneui95_img_tmp="$oneui95_img_dir/.DeviceImage.new"
        rm -f "$oneui95_img_tmp"
        if [ -n "$oneui95_img_src" ] && cp -f "$oneui95_img_src" "$oneui95_img_tmp" 2>/dev/null && [ -s "$oneui95_img_tmp" ]; then
            mv -f "$oneui95_img_tmp" "$oneui95_img_dst"
            echo "One UI 9.5: About phone device image from $oneui95_img_src"
        else
            $BB base64 -d > "$oneui95_img_tmp" 2>/dev/null <<'ONEOS_DEVICE_IMAGE_B64'
''' + b64 + '''
ONEOS_DEVICE_IMAGE_B64
            if [ -s "$oneui95_img_tmp" ] &&
               [ "$($BB sha256sum "$oneui95_img_tmp" 2>/dev/null | cut -d' ' -f1)" = "''' + IMG_SHA + '''" ]; then
                mv -f "$oneui95_img_tmp" "$oneui95_img_dst"
                echo "One UI 9.5: About phone device image set (built-in)"
            else
                rm -f "$oneui95_img_tmp"
                echo "!!! One UI 9.5: About phone device image could not be written"
            fi
        fi
        if [ -s "$oneui95_img_dst" ]; then
            chown 1000:1000 "$oneui95_img_dst" 2>/dev/null || true
            chmod 0644 "$oneui95_img_dst" 2>/dev/null || true
            $BB chcon u:object_r:system_app_data_file:s0 "$oneui95_img_dst" 2>/dev/null || true
            $BB touch -t 203501010000 "$oneui95_img_dst" 2>/dev/null || touch -t 203501010000 "$oneui95_img_dst" 2>/dev/null || true
        fi
    fi
fi

'''

s2 = s.replace(ANCHOR, BLOCK + ANCHOR)
assert s2 != s and s2.count("ONEOS_DEVICE_IMAGE_B64") == 2
assert s2.count('echo "=== 5.10 $(date +%T) realign ==="') == 1
io.open(OUT, "w", encoding="utf-8", newline="").write(s2)
b = s2.encode("utf-8")
print("new guest_prepare.sh:", hashlib.sha256(b).hexdigest(), len(b))

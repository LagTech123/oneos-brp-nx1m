# AGENTS.md — OneOS on Honor Magic 7 Lite (BRP-NX1M)

Read this before touching anything. `HANDOFF.md` has the long session history;
this file is the short, mandatory checklist and the traps that have bitten us.

## What this project is

- Phone: Honor Magic 7 Lite (BRP-NX1M / HNBRP-Q1), MagicOS 10.0.0.169,
  Android 16 / SDK 36, kernel 5.10.252, temp root (DFRoot/KernelSU, RAM-only,
  re-root each boot).
- Goal: OneOS app `com.fahadali.oneos` 0.5.64 (patched) boots a guest
  **One UI 9.5 beta 2** (set `oneui95-a16`, image `oneui95-s948b`,
  stage `/data/local/tmp/oneos`) on top of MagicOS, and returns in place.
- Delivery rule (owner): **only the APK** — every patch must be packed in the
  APK assets, nothing may depend on files pushed by hand.
- Phone is going to warranty for OLED burn-in soon: everything must be
  stock-safe / removable. Root is RAM-only; all fixes are bind-mounts.

## Tooling

- adb: `/d/platform-tools/adb.exe`. **Always** `export MSYS_NO_PATHCONV=1`
  before adb push/pull/shell with paths, or Git Bash mangles them.
- Root: `adb shell su -c '...'` (uid 0, context `u:r:ksu:s0`). adb drops while
  the guest runs (guest takes over USB); it comes back after return or reboot.
- APK pipeline (run from repo root):
  - decode: already decoded at `work/decoded-0.5.64` (do not re-decode, edits
    are made in place there)
  - build: `java -jar C:/Users/user/Documents/SecSettings_work/apktool2121.jar b work/decoded-0.5.64 -o work/OneOS-0.5.64-<name>-unsigned.apk` (~2 min)
  - align: `C:/Users/user/AppData/Local/Android/Sdk/build-tools/36.0.0/zipalign.exe -p -f 4 <unsigned> <aligned>`
  - sign: `C:/Users/user/AppData/Local/Android/Sdk/build-tools/36.0.0/apksigner.bat sign --ks C:/Users/user/.android/debug.keystore --ks-pass pass:android --key-pass pass:android --ks-key-alias androiddebugkey --out apks/<name>.apk <aligned>`
  - install: `adb install -r apks/<name>.apk`
  - then the user taps **Update One UI 9.5** in the app to restage, and boots.
- WSL (`/c/Windows/System32/wsl.exe -e sh -c '...'`): python3.9,
  aarch64-linux-gnu-objdump, readelf, strings, debugfs. Use `/mnt/c/...`
  paths inside WSL.
- gh CLI: `/d/tools/gh/bin/gh.exe`, logged in as your GitHub account.
- Phone-side busybox: `/data/adb/ksu/bin/busybox` (has base64, uudecode, dd,
  printf, sha256sum, mount, chcon, nsenter...).

## How the app validates its assets (and how to repin)

The app refuses to stage anything if a pin does not match. Every change to a
script or blob MUST update all of these, then be built into the APK:

1. Put the blob in `work/decoded-0.5.64/assets/oneos/files/<sha256>` and append
   `<sha256> <bytes>` to `assets/oneos/files/index.txt`.
2. Update the row in `assets/oneos/sets/scripts.sha256` (format
   `<sha256>  <name>`, **sorted by name**) — or the set manifest
   `assets/oneos/sets/<set>.sha256` for image-set blobs (e.g. `oneui95-a16`).
3. **If you add or remove a script name** (new row in `scripts.sha256`), you
   MUST also edit **two** hardcoded lists, or the update aborts:
   - `smali_classes2/com/fahadali/oneos/core/root/RootScript.smali`:
     `const/16 v0, 0x36` (array size, 54 names) → increment; add
     `const-string v1, "<name>"` + `const/16 v2, <index>` +
     `aput-object v1, v0, v2` after the last entry (`OneOSFrameworkResBrightnessRRO.apk`,
     index 0x35). **smali files are CRLF — edit bytes, not text lines.**
     **Trap:** `AppAssets.files()` (smali ~line 75) requires an **exact set
     equality**: `scripts.sha256` names == `toSet(RootScript.SCRIPTS)` +
     `"host_installd_a16.txt"`. Any row added to `scripts.sha256` — including
     blobs like the Fix J RRO — must be in this list (and in `oneos_root.sh`),
     otherwise the update fails with `Broken: the app's script list is not
     [...]` before anything is staged. repin27 added the RRO row to
     `scripts.sha256` without the two lists; fixed in repin30/oneuifix22.
     Missing this gives: `Broken: the app's script list is not [...]`.
   - `assets/root/oneos_root.sh` line 167, the `SCRIPTS="..."` string: append
     ` <name>`. This is the root-side staging whitelist (`P_FILES="$SCRIPTS
     $(set_files "$P_SET")"`, checked in `do_receive` / `do_finish`).
     Missing this gives: `OneOS files and session scripts: <name> is not a
     file of <set>`. (This file's sha is computed at runtime from the asset;
     nothing else to repin, just rebuild the APK.)
   - Also remember `assets/root/oneos_root.sh` is packed in the APK, not in the
     scripts set; it is written to `$STAGE/bin/oneos_root.sh` at update time.
   - **Repin `oneos_root.sh` itself** (length + sha256) in every place it is
     pinned, or the update fails with `Broken: the root script in the app is
     not the pinned one`:
     - `BuildConfig.smali`: `ROOT_SCRIPT_BYTES:J = 0x32cfaL` (current) and
       `ROOT_SCRIPT_SHA256`
     - `AppAssets.smali`: `rootScript()` length `const-wide/32` + sha
       const-string, AND the `bin/oneos_root.sh` sha in the stage map (~line 921)
     - `RootVerbs.smali`: `launcher$default` args sha const-string + length
       `const-wide/32`
     - grep for the old sha / `0x32d1d` across `smali*/` to catch them all
       (current values: len 208157 = `0x32d1d`, sha `3baec2fe…`).
4. Update `smali_classes7/com/fahadali/oneos/BuildConfig.smali`:
   - `SCRIPTS_SHA256` = sha256 of the new `sets/scripts.sha256` file
   - `SET_<SET>_SHA256` (e.g. `SET_ONEUI95_A16_SHA256`) = sha256 of the new
     set manifest file when a set blob changed.
5. Update `smali_classes8/com/fahadali/oneos/session/AppAssets.smali`:
   - `const-string v0, "<old scripts.sha256 sha>"` → new sha (there is exactly
     one occurrence; it is the "scripts" set id branch of `shaFor(set)`).
6. If a set blob is listed in `assets/oneos/sets/guards.txt`, update that row
   too and repin the set manifest + `SET_*_SHA256`.
7. Build → align → sign → install → have the user run **Update One UI 9.5**.
8. Verify on the phone before booting:
   - `/data/local/tmp/oneos/<script>` sha256 matches
   - `/data/local/tmp/oneos/files.sha256` lists the new script/blob
   - for a set blob: `/data/data/com.fahadali.oneos/files/oneos-files/<sha>`
     exists or the blob is packed in APK assets (the app `prune`s cache entries
     not in the current set — never rely on a pushed cache file alone).
9. The app re-runs Prepare on linger/Boot and **deletes generated files and
   restores scripts from APK assets**. Never edit scripts on the phone only.

Template repin scripts: `work/repin15/repin15.py` (script repin),
`work/repin17/repin17.py` (set blob repin), `work/repin18/repin18.py`
(script + AppAssets), `work/repin19/` (new script name + RootScript + libnetd),
`work/repin29/` (script + two new script names + RootScript/oneos_root.sh
whitelist + full oneos_root.sh repin, Fix L), `work/repin30/` (adds the
missing `OneOSFrameworkResBrightnessRRO.apk` name to both whitelists + root
script repin), `work/repin31/` (guest_start.sh content change only: Fix K
boot retry; updates blob + index.txt + scripts.sha256 + BuildConfig/AppAssets
`SCRIPTS_SHA256`, no RootScript/oneos_root.sh change).
Always back up the original decoded files to `work/repinNN/orig/` first.

## Current patches in the APK (all packed, all APK-only)

- **Netd guard** (host netd crash loop, boot 6):
  - Problem: during a One UI 9.5 session the global props report SDK 37.x, so
    the host `/apex/com.android.tethering/lib64/libnetd_updatable.so` takes the
    "26Q3+ platform" branch and aborts with "kernel version < 5.15.0 is
    unsupported" on kernel 5.10.252; host `netd` crash-loops every 5 s and the
    host bootfail watchdog hard-reboots the phone (~2 min after first crash).
  - Fix: patched lib (`cmp w8,#0x50e` → `#0x500` at 0xa354, sha256
    `c7d93543e872cca7a01b740419cc911a76c94d9b8eeda46cd966647dc165827a`,
    102,936 B, original host lib sha256 `24a9085c...`) packed as
    `oneos_libnetd_updatable.so` in the scripts set.
  - `guest_prepare.sh` verifies both hashes and bind-mounts it over the host
    lib only while the guest rootfs is mounted (inline `grep -q "
    $STAGE/rootfs " /proc/mounts` — **do not call `alive`**: that function is
    defined inside the `bring_watch.sh` heredoc, not in guest_prepare.sh, and
    calling it fails with `alive: inaccessible or not found`).
  - `oneos_switch.sh` snapshots One UI's `/apex` mounts before/after the
    container setup (`host_apex.before` / `host_apex.after`, awk on
    `/proc/1/mountinfo`) and aborts the takeover if they differ. The netd guard
    bind at `/apex/com.android.tethering/lib64/libnetd_updatable.so` is on
    purpose and **must be excluded from both snapshots** (run 22, 21:31:28:
    `ERROR: the container setup changed One UI's /apex mounts: +/apex/
    com.android.tethering/lib64/libnetd_updatable.so`, auto-return before the
    guest started). Fixed in oneuifix15: `&& $5 != "/apex/com.android.
    tethering/lib64/libnetd_updatable.so"` on both awk lines.
  - `return_to_oneui.sh` unmounts it **early**, in step `[2/4] Unmounting
    Container Overlays` right after the `system_ext_ov` umount (`zs_bound` +
    `in_init_ns umount -l`). It must happen before the "stage still mounted"
    failsafe (which scans every process's mountinfo for sources under
    `/data/local/tmp/oneos`); a bind left there fails the in-place return with
    `FAILSAFE: stage still mounted: ... oneos_libnetd_updatable.so` and reboots
    (boot 7 return, 21:10:31). The second copy of the unmount right before
    `setprop ctl.restart netd` is only a safety net.
- **Fix D — guest audioserver (return-to-MagicOS crash, boot 5)**:
  - Guest has no `/vendor` or `/odm`, so `EffectsConfig` finds no parseable
    `audio_effects.xml`; `AudioPolicyEffects` marks the XML config invalid and
    aborts on the first audio output (`Failed to load XML effect configuration`,
    SIGABRT in `addOutputSessionEffects`) → guest system_server dies →
    auto-return → host audio gate failsafe.
  - Fix: NOP the `LOG_ALWAYS_FATAL_IF` in guest `/system/bin/audioserver`
    (offset `0x2a0f2c`: `tbz w8,#0` → `nop`, bytes `1f 20 03 d5`). In
    `guest_prepare.sh`: only if the guest binary is beta 2's
    (`be00565e...`), patched sha `eb84466b...`, owner 0:2000, 0755, context
    `audioserver_exec`, bind over `$ROOTFS/system/bin/audioserver`.
  - Success line in `takeover_app.log`: `One UI 9.5 audio: audioserver survives
    a missing XML effect configuration`.
- **Fix F — USB gadget guard (adb lost during One UI 9.5, boot 7)**:
  - Problem: the phone has ONE USB gadget (the host's, `ffs.mtp` + adb).
    Honor has no `android.hardware.usb.gadget` HIDL HAL, so the guest's
    `UsbDeviceManager` uses the legacy sysfs handler and writes
    `/sys/class/android_usb/android0/functions` / `enable` (when its
    system_server starts and when `adb_enabled` is set — `fix_app_dirs.sh`
    does `settings put global adb_enabled 1`). At 21:01:27 in boot 7 the guest
    switched the shared kernel gadget `sec_charging,adb` → `rndis,adb` →
    empty; the host's `ffs.mtp`/adb function was torn down, host adbd looped on
    `/dev/usb-ffs/adb/ep0`, and the adb watchdog's `sys.usb.config` toggles lost
    against the guest (`adb_watchdog.log`: `gadget lost adb, toggling` then
    `restarted adbd (was: stopped, usb.state=sec_charging)`).
  - Fix: `guest_prepare.sh` (repin22, sha `bfc9650b…`, 852,992 B) creates
    `$STAGE/fake_android_usb/android0/{functions,state,enable,idVendor,
    idProduct,bDevice*,f_rndis/ethaddr}` and bind-mounts that directory over
    `$ROOTFS/sys/class/android_usb` right after `mount --make-rprivate
    "$ROOTFS"`. Guest reads see `CONFIGURED`; guest writes land in regular
    files; the host `/sys` is untouched; the return script unmounts it with
    the other stage mounts (source under `/data/local/tmp/oneos`). Success
    line in `takeover_app.log`: `USB gadget: guest gets a private fake
    /sys/class/android_usb (host USB config is left alone)`.
- **Fix G — USB property isolation (oneuifix16; adb still dropped in run 23
  despite Fix F)**:
  - Run 23 evidence: the guest's Samsung `UsbDeviceManager` does **not**
    mainly drive the gadget through sysfs — it uses **properties**:
    `setUsbConfig()` writes `sys.usb.config`; `waitForState(cfg)` polls
    `sys.usb.state`; the constructor reads `persist.sys.usb.config` (and if it
    contains `mtp`, rewrites it from `getPersistProp()` =
    `persist.sys.usb.q_config` if non-"none" else `persist.sys.usb.config`).
    Other props: `sys.usb.configured`, `sys.usb.controller`, `sys.usb.is_aa`,
    `sys.usb.scrlck_stat`, `sys.acm.enable`, `persist.sys.usb.speed_limit`.
    Guest and One UI share the property service, so guest
    `sys.usb.config=sec_charging,adb` reached One UI's init and tore down the
    gadget. Guest log 21:43:06.833–06.836: `UsbGadgetHalInstance.getInstance`
    NoSuchElementException / `usb gadget hidl hal service not found`; host adbd
    7173 `UsbFfs: connection terminated: read 49858 failed … transport endpoint
    shutdown`; 21:43:19.071 `waitForState(sec_charging,adb) FAILED: got none,
    waitLoops 40`; 21:43:19.087 `Failed to switch USB config to
    sec_charging,adb`; `Failsafe 1: Restoring previous USB functions.` The
    fake sysfs did receive a guest write (`fake_android_usb/android0/f_rndis/
    ethaddr` = `02:xx:xx:xx:xx:xx`), so Fix F works but was insufficient.
  - Fix G: patched copy of the guest's `services_patched.jar` (from blob
    `a12c5c3b…`), same length 31,534,539 B, sha256 `261d23e7…`
    (`work/repin24/services_usbprop_patched.jar`): same-length renames of the
    USB property strings inside the STORE entries `classes2.dex`/`classes.dex`
    (CRC in local header + central dir, dex sha1 [12:32] + adler32 [8:12] fixed):
    `sys.usb.config→sys.usb.uonfig`, `sys.usb.configured→sys.usb.uonfigured`,
    `sys.usb.controller→sys.usb.uontroller`, `sys.usb.is_aa→sys.usb.vs_aa`,
    `sys.usb.scrlck_stat→sys.usb.wcrlck_stat`, `sys.usb.state→sys.usb.wtate`,
    `sys.acm.enable→sys.acm.enabld`, `persist.sys.usb.config→persist.sys.usb.cfg001`,
    `persist.sys.usb.q_config→persist.sys.usb.h_config`,
    `persist.sys.usb.speed_limit→persist.sys.usb.mpeed_limit`.
    **Dex string_ids must stay sorted** — any rename must sort exactly in
    place (prefix names like `zzz.`/`oneosxx.` fail dexdump "Out-of-order
    string_ids"). Generated in `guest_prepare.sh` by
    `oneui95_usbprop_patch()` (18 `printf '<octal>' | $BB dd … conv=notrunc`
    regions at offsets 0x10ec38, 0x10ec77, 0x66805d, 0xf77fc1, 0xf78001,
    0xf78003, 0x153cc8d, 0x153cca4, 0x153ccbe, 0x15940bf, 0x15943fe, 0x159440e,
    0x1594422, 0x1594436, 0x1594445, 0x159445a, 0x1e111d1, 0x1e11222; source
    guarded_services must be `a12c5c3b…`); output
    `$STAGE/oneos_services_usbprop.jar`, bound over `$ROOTFS/system/framework/
    services.jar`; clears guest dalvik-cache for services when fresh; disable
    with `ONEOS_GUEST_USBPROP=0`. Success line in `takeover_app.log`: `One UI
    9.5 services.jar: USB properties isolated from One UI (guest sys.usb.config
    no longer drops adb)`.
  - Mirror: `guest_prepare.sh` writes `$STAGE/oneos_usbprop_mirror.sh` and
    starts it with `nohup $BB sh … &` right before the rootfs `/dev` bind.
    Every 0.2 s while `$STAGE/rootfs` is mounted it reads `sys.usb.uonfig`;
    when non-empty and changed it does `setprop sys.usb.wtate "$c"` (plays the
    gadget side so the guest's `waitForState` passes immediately instead of
    failing after 2 s and running the failsafe); on exit it clears
    `sys.usb.uonfig wtate uonfigured uontroller vs_aa wcrlck_stat
    sys.acm.enabld`. Host `sys.usb.config/state` is never touched by the guest.
  - `guest_props.sh` already has a `ONEOS_GUEST_USB_CONFIG` block that
    overrides a host `sec_*` `persist.sys.usb.config` to `sys.usb.config` or
    `adb` (resetprop `-n`, memory only) — unchanged; the guest now sees
    `persist.sys.usb.cfg001` instead.
  - **Verified in run 24 (22:16–22:19):** adb stayed connected through the
    guest system_server start (guest system_server 6234, guest adbd 7122 served
    the shell over the shared `/dev/usb-ffs/adb`); host `sys.usb.config`/`state`
    stayed `hisuite,mtp,mass_storage,adb`; guest boot completed 22:19:08;
    `sys.usb.uonfigured=configured`, `sys.usb.wtate=none`. The guest
    `UsbDeviceManager` still ran its internal failsafes 3× (Failsafe 2 default
    functions → Failsafe 3 empty+ADB → `Failed to switch USB config to ` /
    `waitForState FAILED: got none, waitLoops 30` / `Unable to set any USB
    functions!`) and then stopped retrying — harmless, all on private props.
  - Hashes (oneuifix16): `guest_prepare.sh` `72b44d50a7c17fda957dd3754c665c3d2d28ec817d2f41808df015530a476f53`
    (859,383 B), `scripts.sha256` `baef7bbc33fc7b61bdc12c9d0e13dbafb5c8d7afdaeaab3e16cc013ee865dda5`,
    `apks/oneuifix16.apk` `b0fa7de319480eb15f0b33fe2bbaf0e701b56408794fad80bfe80e8db86d1a87`
    (247,996,362 B), installed 22:10. No new script names, so RootScript /
    oneos_root.sh / root pins unchanged.
- **Fix H — in-place return audio gate deadlock on Honor (oneuifix17; runs
  23–25 failed "One UI's audioserver did not register (also after a second
  start)" → failsafe reboot)**:
  - Root cause (run 25 capture): One UI's audioserver (Honor,
    `libaudiopolicymanager.honor.so`) blocks in AudioPolicyManager init until
    the `activity` service (system_server) exists —
    `ServiceManagerCppClient: Waited one second for activity` from 22:45:32.26
    until killed; it had started 22:45:21.79 and loaded the HAL fine. On a
    normal boot audioserver waits for `activity` too (22:46:34–37) but zygote
    starts alongside so it registers ~4 s later (media.audio_policy obtained
    22:46:38). In `return_to_oneui.sh` the audio gate (`wait_found
    media.audio_policy 20`, retry, failsafe) ran **before** zygote was started
    → deadlock (audioserver waits for system_server, script waits for
    audioserver). Not guest-specific: in-place return could never pass on
    Honor. Also seen at 07:26, 07:37, 21:47, 22:30, 22:45.
  - Fix (return_to_oneui.sh, sha256 `756aa695a93d5fbed1453a7c04b126ef29c9a96cc9f4e7b2f9e1e033116191a5`,
    98,444 B): audio block waits only 5 s for `media.audio_policy`; if not
    registered but `init.svc.audioserver=running`, logs `One UI's audioserver
    is running, media.audio_policy not registered yet (waiting for the
    framework); checked again after zygote` and continues (HAL+audioserver
    retry/failsafe kept only for audioserver not running). Gate B no longer
    waits for `media.audio_policy`/`media.audio_flinger` before zygote (only
    vold, SurfaceFlinger, installd). After zygote/zygote_secondary/zygote_next
    start: `wait_found media.audio_policy 30 || failsafe`, `wait_found
    media.audio_flinger 10 || failsafe`, success line `audio: One UI's
    audioserver registered (media.audio_policy, media.audio_flinger)`.
  - **Verified in run 26 (23:04–23:07):** first successful in-place return
    from One UI 9.5 on this phone — no reboot (uptime continuous), root kept,
    adb alive. Log sequence: `audio: One UI's audioserver is running,
    media.audio_policy not registered yet (waiting for the framework); checked
    again after zygote` (23:06:19) → `One UI's zygote started (running)`
    (23:06:26) → `audio: One UI's audioserver registered (media.audio_policy,
    media.audio_flinger)` (23:06:32) → `One UI's system_server 27899` →
    `One UI restored in place (Enforcing).` (23:07:23). Note adb briefly drops
    twice during return (guest adbd killed at start, host adbd re-enumerates
    at zygote start) and comes back within ~10 s. Minor leftover:
    `!!! ip rules differ from the switch` — guest wlan0 rules (e.g. fwmark
    0x67/28000, uidrange 29040) stay after return; return still passes.
  - Hashes (oneuifix17): `scripts.sha256`
    `726138e3c6e03ab028155a6eb6eca8c3d7e86cf0586796f32e2f8ccc5bd6d104`,
    `apks/oneuifix17.apk`
    `a0d09f90ff6ff3521cebbb5d515d2a4013d0f6fcaa90921d90bcd713e123e119`
    (248,029,259 B), installed 22:57. Repin: `work/repin25/` (source blob
    `b27fb246…`, patched copy `work/repin25/return_to_oneui_patched.sh`). No
    new script names, so RootScript / oneos_root.sh / root pins unchanged.
- **Fix I — native brightness, display config bound copies (oneuifix18; run 27,
  06:37–)**:
  - Brightness without the host bridge. Root cause of the bridge: overlayfs is
    refused on this kernel, so `product/etc/displayconfig/display_port_130.xml`
    (One UI nits curve, `DDC_MAX 130:1.0`) never reached the guest and One UI
    sent `brightness / 5.0` to SurfaceFlinger.
  - Fix (`guest_prepare.sh` display-config `else` branch): when the overlay
    mount fails, `farm_dir "$PETC" "$STAGE/product_etc_farm" displayconfig/`
    then bind `$DOV/up/displayconfig` onto `$PETC/displayconfig` (or, if the
    image had its own `displayconfig`, farm that dir and bind each xml). Log:
    `Display config: product/etc/displayconfig/display_port_ for ports 130  (One
    UI's nits curve, brightnessMaximum 130:1.0) - bound copies, no overlayfs`.
    Host bridge disabled (renamed `brightness_bridge.sh.off`).
  - **Run 27 result: the file is applied but One UI does not read it.** Guest
    `dumpsys display`: `DisplayDeviceConfig{mLoadedFrom=<config.xml>,
    mBacklightMaximum=1.0, mBacklightDefault=0.10039216 …}`, ramps
    `display_xml:MISSING`, `DisplayDeviceInfo … brightnessMaximum 5.0,
    brightnessDefault 0.5019608, brightnessDim 0.050980393`. Samsung's
    `services.jar` (`com/android/server/display/DisplayDeviceConfig`) has **no**
    `display_port_`/`display_id_` loader: `LocalDisplayDevice.getDisplayDeviceConfig`
    calls `initFromGlobalXml()` for internal displays, which reads framework
    resources (`config_screenBrightnessNits`/`Backlight`/`ExtendedMaximum`),
    and the vendor `display_id_*.xml` files are ignored. So the display config
    file only helps non-One UI guests.
  - Native path itself works: no bridge process; node follows the guest's own
    float (`setDisplayBrightness 0.320000` → node 1311 = round(0.32×4095),
    doze 0.031373 → node 129; `float = brt / brightnessMaximum`).
  - Hashes (oneuifix18): `guest_prepare.sh`
    `7db663ed67f1bc418619139a276f051e67caf3be8531e612c2250e1b8266d728`
    (861,463 B), `scripts.sha256`
    `ffc1aa4bb77f9b0fd8dde74330dfa65cf3e7b01d59366a6a63e3e565ef3ed92d`,
    `apks/oneuifix18.apk`
    `ac64be7dece1d8b4a9cc86cbf2269d1227f300e7a442284759c2ad8f7bba995f`
    (248,275,148 B). Repin: `work/repin26/`.
  - Loop/SELinux note: `system.raw` in `/data/local/tmp/oneos` must carry
    `u:object_r:system_file:s0` or loop mounts fail (`blk_update_request: I/O
    error`, `EXT4-fs: unable to read superblock`) because `shell_data_file` is
    unreadable by the loop worker; relabeled on the phone during run 27 prep.
- **Fix J — One UI brightness scale, framework-res RRO (oneuifix19; built
  07:01, not yet booted)**:
  - One UI's brightness float = `brt / (config_screenBrightnessExtendedMaximum /
    255)`. Samsung's product RRO
    `$GUEST_PRODUCT/overlay/framework-res__m3qxxx__auto_generated_rro_product.apk`
    (sha256 `7141dcf950d1287d03f632443d4fab4d1e542e3e82b792219b1d8257f57dd0a2`,
    package `android.auto_generated_rro_product__`) sets
    `config_screenBrightnessExtendedMaximum=1275` → brightnessMaximum 5.0:
    slider top = 800 nits → `brt=1.6` → float 0.32 → node 1311 of 4095.
  - Fix: `OneOSFrameworkResBrightnessRRO.apk` (asset blob `ed290db8…`, 115,622
    B, package `oneos.overlay.oneui95.frameworkbrightness`, static, target
    `android`, priority 1) = a rebuild of that Samsung RRO with
    `config_screenBrightnessExtendedMaximum=408` (→ 1.6); all arrays kept
    (1252-point nits/backlight, 257-point nits privacy). `guest_prepare.sh`
    binds it over the Samsung file (hash-checked) before zygote. Expected:
    brightnessMaximum 1.6, slider top float 1.0 → node 4095; HBM clamps to
    4095. `ONEOS_GUEST_FRAMEWORK_RRO=0` disables.
  - Hashes (oneuifix19): `guest_prepare.sh`
    `677b3325b1bf47a452249c483e4346824ac3d7dc7db88018b6afad2fb84f8593`
    (863,572 B), `scripts.sha256`
    `65b892eddea4d08a2cf76abbf071597d6b965e90c68d686ca9e8973f1d53a79c`
    (53 rows), `apks/oneuifix19.apk`
    `bffa319be0bae004c8fa4b45b3762c114ee858338e1e10d494eb58b3aa5db982`
    (248,594,894 B). Repin: `work/repin27/`; RRO build: `work/run27/frrro/`.
- **Fix K — status bar / nav bar invisible on the physical panel (oneuifix20;
  boot-call retry in oneuifix23)**:
  - Symptom (run 28): on the One UI 9.5 guest the status bar and nav pill were
    absent from the phone's screen (user photo) while `screencap` in the guest
    showed them, and the lock screen did show them. SystemUI was healthy
    (pid 26792, `dumpsys statusbar` mDisabled1/2=0, StatusBar window
    `[0,0][1224,121]` visible, HAS_DRAWN); guest `dumpsys SurfaceFlinger`
    listed `VRI-StatusBar$_26792#91` (1224x121) and NavigationBar0, all HWC
    layers DEVICE.
  - Root cause: Honor/QTI composer (SDM) z-order. `setprop
    vendor.display.enable_verbose_log 1` → SDM pipe table:
    `SDE Pipe-1 1280x128 [StatusBar] Z=0`, `SDE Pipe-1 1280x160 [NavBar] Z=1`,
    `GPU_TARGET 1280x2704 full-screen app Z=2` — the GPU target is scanned
    above the SDE overlay planes, so DEVICE-composed StatusBar/NavBar never
    reach the panel. Lock screen works because the blur forces CLIENT/GPU
    composition (only `GPU_TARGET` in SDM).
  - Workaround (verified by owner: status bar visible on the physical phone):
    force GPU composition in the guest namespace: `service call
    SurfaceFlinger 1008 i32 1` (legacy `forceClientComposition`; `i32 0`
    restores). AIDL equivalent: `service call SurfaceFlingerAIDL 73 i32 1`
    (transaction code 0x49 from `BpSurfaceComposer::forceClientComposition` in
    guest `/system/bin/surfaceflinger`). `guest_start.sh` already does this
    when `$STAGE/data/oneos_hwc` is absent.
  - Fix: in `guest_prepare.sh`, `if [ "$ONEUI95_IMAGE" = 1 ]; then HWC_DEF=0;
    fi` so `data/oneos_hwc` is not created for the One UI 9.5 image and
    `guest_start.sh` forces GPU composition at start (`Guest HW overlays: off
    (GPU composition)`). `ONEOS_GUEST_HWC=1` re-enables overlays. Trade-off:
    GPU composition costs some missed frames (guest_start comments ~2/s on
    Pixel).
  - **Boot-time regression (oneuifix22 boot, 11:04–11:10) — fixed in
    oneuifix23:** brightness (Fix J) and the charging pill (Fix L) worked but
    the status bar was gone again. `guest_prepare.sh` logged `Guest HW
    overlays: off (GPU composition)` and `data/oneos_hwc` was absent, yet
    `rootfs/data/sf_1008.log` said `service: Service SurfaceFlinger does not
    exist`: `guest_start.sh` waited at most 5 s for the `SurfaceFlinger`
    service name and then called transaction 1008 once; in this boot the guest
    SurfaceFlinger registered later, so the call failed silently and no layer
    was forced to CLIENT. Manual `service call SurfaceFlinger 1008 i32 1` in
    the guest ns (after SF was up) returned `Result: Parcel(NULL)` and the
    owner confirmed the status bar came back; `dumpsys SurfaceFlinger` then
    showed `forceClientComposition=true` and `hwc: layer=… composition=CLIENT
    (1)`. Output formats: success `Result: Parcel(NULL)`; service not yet
    registered `service: Service SurfaceFlinger does not exist`; bad
    transaction `Result: Parcel(Error: 0xffffffffffffffff "Operation not
    permitted")`. Fix: `guest_start.sh` else-branch now retries transaction
    1008 in the background (0.5 s steps, up to 450 s) until it returns
    `Result: Parcel(NULL)`, logs `[Pivoted Root] SurfaceFlinger HW overlays
    disabled after Ns: …`, then re-asserts at +5/+10/+15/+30 s in case SF
    display setup or a restart clears the flag (boot continues meanwhile).
    New `guest_start.sh` `df0c76ccf3ff31c8b8d7d525b4d8bfa741c84865708ed46fae92069b7f791892`
    (266,225 B), `scripts.sha256`
    `ce995f19c5fc9bccbaa09e925d82c5fda7ad5847d04c1bfc09ff399830b8e203` (55
    rows, no new names), BuildConfig/AppAssets `SCRIPTS_SHA256` updated,
    `apks/oneuifix23.apk`
    `a056771adc46020f3b3ad7cf61f09cac6deee51db3267405aae54bab28af0ec2`
    (249,979,987 B). Repin: `work/repin31/`. **Verified on the oneuifix23
    boot 2026-12-23 11:59–12:00 (owner: "yep works"):** staged
    `guest_start.sh` `df0c76cc…`, `rootfs/data/sf_1008.log` =
    `Result: Parcel(NULL)`, `dumpsys SurfaceFlinger` 6 layers
    `forceClientComposition=true` / `composition=CLIENT (1)`, status bar + nav
    pill visible on the physical panel with no manual call, charging pill 100,
    brightness works; screenshot `work/run32/gs11.png`. One UI 9.5 boot from
    oneuifix22 confirmed Fix J + L from the APK; status bar needed the manual
    call there.
  - Hashes (oneuifix20): `guest_prepare.sh`
    `a17b771126b81c11c727d79eb6eef201b81e70c78f039842a5a4f7022c65a0f5`
    (864,215 B), `scripts.sha256`
    `b9a18952744242653756a8743ff6a0503a7c0dea6cc0abdc49e0e42087ae016d`
    (53 rows), `apks/oneuifix20.apk`
    `c57146387196e770c7f71365c8fd7335c91b3362d9a9f815f01e1ed3d463ef56`
    (248,840,783 B; includes oneuifix19's Fix J RRO blob `ed290db8…`).
    Repin: `work/repin28/`.
- **Fix L — status bar battery pill shows slashed battery + "0" — SOLVED
  (oneuifix21, built 10:47; live-verified by hand 10:31, not yet booted from
  the APK)**:
  - Root cause: guest `BATTERY_CHANGED` has `online=0` (guest health HAL reports
    `mBatteryOnline=0` while host sysfs battery online=1). `BatteryControllerImpl.onReceive`
    stores it in `mBatteryOnline`; `SamsungBatteryInteractor.map$1` computes
    `isIncompatibleCharger = (batteryOnline == 0)`; `batteryAttributionType$1`
    then picks `ChargingError` (drawable `stat_sys_battery_charging_error`,
    slashed bolt) and `SamsungBattery` zeroes `displayLevel` ("0"). Battery
    screen / notification read level/status directly, so they were correct.
  - Patch: 4 bytes at APK 10507338 in the dex-041 `classes.dex` container:
    `39 04 04 00` (`if-nez v4, +4`) → `12 04 28 03` (`const/4 v4, 0` +
    `goto +3`), forcing `isIncompatibleCharger=false`; also dex section 1
    adler32 at APK 8282808, section 1 sha1 at 8282812, `classes.dex` zip CRC
    at 14808 (local) and 89514811 (central dir). Result sha256
    `988b1d8f17fad6bd61fce73b97bb3e7c9349e24c1a86030ad69b3011943e6c64`
    (builder: `work/run31/mkpatch.py`).
  - ART/oat side (why the patched APK first crash-looped SystemUI): with a
    modified APK ART rejects the in-image odex/vdex (`dex file checksum
    0xd9deb015 does not match checksum 0x2ef06f25`), and `artd` cannot write
    fresh ones because `/system/system_ext/priv-app/SystemUI/oat` is on the
    read-only system_ext (`ArtService: Failed to chmod directory ... Read-only
    file system` → `cmd package compile` "Failure"). Fix: two new scripts-set
    blobs `oneos_sysui_oat.odex` (`0e8cd850…`, 623,360 B) and
    `oneos_sysui_oat.vdex` (`44f58006…`, 1,506,472 B), the verify-filter
    artifacts dex2oat produced from the patched APK; `guest_prepare.sh` copies
    them to `$STAGE/oneui95-sysui-oat/arm64/SystemUI.{odex,vdex}` and binds
    that writable dir over `$GUEST_SYSTEM_EXT/priv-app/SystemUI/oat` pre-boot.
    Note: the old in-image odex/vdex in the rootfs image are NOT modified.
  - `guest_prepare.sh` functions: `oneui95_battery_online_patch()`,
    `oneui95_stage_systemui_oat()`, `oneui95_bind_systemui_oat()`; applied in
    the SystemUI block when `media_bound=0` and `systemui_source` is the stock
    APK (`6fd61af4…`); knob `ONEOS_ONEUI95_BATTERY_ONLINE=0`; if the APK bind
    fails the oat bind is unmounted. Log line: `One UI 9.5: battery pill shows
    the charging level and icon`.
  - Namespace findings (why live binds were tricky): host-side binds on
    `$ROOTFS` after guest start never reach the guest; pre-boot binds in
    `guest_prepare.sh` do. Fresh app processes (forked from zygote, then
    unshare) inherit binds made in zygote's ns (verified: Settings pid 6742 saw
    the bound APK). A SystemUI started before the bind keeps its old view.
  - Live verification (10:31, manual binds via `nsenter`): `cmd package compile
    -m verify -f com.android.systemui` → Success, SystemUI restarted (pid
    20254) with patched APK + fresh oat, owner confirmed the pill shows a
    normal charging icon + "100" (`work/run32/gs10.png`).
  - Hashes (oneuifix21): `guest_prepare.sh`
    `219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a`
    (868,359 B), `scripts.sha256`
    `d377d63a8ba6ec51aa0ff50e6e95ef3f512975248ba50c1848087d768c900532`
    (55 rows), `oneos_root.sh`
    `3baec2fe9d74e8c1996b85801fc1e1ec8bcaeaefbc68bcd4836660ec617d535e`
    (208,157 B), `apks/oneuifix22.apk`
    `69b5971dffee87e92faee4c173418d2212f7773d32c826d96c4af90728a203d8`
    (249,897,938 B). Repins: `work/repin29/` (Fix L; note: its Python must use
    `/mnt/c/...` paths under WSL) + `work/repin30/` (fixes the script list:
    repin27 had added the RRO row to `scripts.sha256` without adding
    `OneOSFrameworkResBrightnessRRO.apk` to RootScript.SCRIPTS and
    `oneos_root.sh` SCRIPTS, so oneuifix21 aborted with `Broken: the app's
    script list is not [...]`; RootScript array is 0x36 now = 54 names, last
    entry RRO at 0x35).
  - Next: install oneuifix21 → **Update One UI 9.5** → boot → check
    `takeover_app.log` for the success line and the pill on a fresh boot.
- **Original investigation notes (run 28/29, kept for reference) — status bar
  battery pill shows slashed battery + "0"**:
  - Owner report: status bar shows 0 % not charging while the charging
    notification / Battery screen show 91–93 %. Guest `dumpsys battery`: AC
    powered true, status 2 (CHARGING), level 90–93, voltage 4323; guest
    `lshal`: `android.hardware.health@2.0/2.1::IHealth/default` (HIDL, pid
    1698). SystemUI logs (`AODBatteryManager`, `PowerUI.ChargingInfoCtrl`,
    charging notification) show correct level/status/plug; ACTION_BATTERY_CHANGED
    reaches SystemUI 26792 (broadcast log: `level:90, status:2, ac:true, …
    present:true`).
  - **Ruled out (run 29): `BatteryPropertiesRegistrar.getProperty` works.**
    `service call batteryproperties 1 i32 4` → result 0, long 90 (CAPACITY);
    `i32 6` → 2 (STATUS); `i32 1` → 5516 (CHARGE_COUNTER); `i32 2` → 1114
    (CURRENT_NOW). Only id 5 (ENERGY_COUNTER) and id 7 (PLUG_TYPE) return 1
    (unsupported in the HIDL wrapper). So the 30 s STATUS/CAPACITY poller
    (boot.log thread 25738) gets valid data; the `prop.long:-9223372036854775808`
    line is just the pre-call default. In SystemUI the only
    `BatteryManager.getIntProperty` caller is
    `com.android.keyguard.KeyguardUpdateMonitor$$ExternalSyntheticLambda4`
    (CAPACITY, id 4) — not the pill.
  - Guest SystemUI pulled (run 29): `work/run29/SystemUI.apk`, 90,165,047 B,
    sha256 `6fd61af4e951006a26bcab1704df793f3d4d5fc7759a574493295d1984d0365f`
    (the running patched copy; its dex header checksums are stale, zip CRC OK).
    It is an Android 16 **dex container**: one `classes.dex` with 5 dex 041
    sections (offsets 0, 8267956, 16771748, 24808084, 32248960, sharing one
    string table at 32249080; 14585+18040+15872+15180+10972 = 74,649 classes).
    androguard 4.1.4 can't read dex 041: `work/run29/dump_class.py` and
    `ana_all.py` copy a section header to offset 0, rewrite magic to `039`,
    header_size 112, file_size = len, data_size/off = 0 and fix both adler32
    fields (`b[8:12] = adler32(b[12:])`, `b[o+8:o+12] = adler32(b[o+12:])`).
  - **Pill data path found (SystemUI section 1/3):**
    - `com.android.systemui.battery.SamsungBatteryRepository.batteryState`
      (`batteryState$1` callbackFlow) merges 3 sources:
      `SamsungBatteryRepository$batteryState$1$batteryCallback$1`
      (`onBatteryLevelChanged(I,Z,Z)`, `onBatteryLevelChanged(I,Z,Z,I,I,I,Z,I,I)`,
      `onPowerSaveChanged(Z)`) added via
      `BatteryControllerImpl.addCallback(Object)`;
      `configCallback$1` via `BatteryConfigurationControllerImpl.addCallback`;
      and `chargerTypeReceiver$1` = BroadcastReceiver for
      `android.intent.action.BATTERY_CHANGED` (`registerReceiver`).
    - `SamsungBatteryCallbackState` fields: `level`, `pluggedIn`, `charging`,
      `batteryStatus`, `batteryHealth`, `batteryOnline`, `isDirectPowerMode`,
      `miscEvent`, `protectionState` (+ config flags).
    - `BatteryControllerImpl.onReceive` (section 3) reads extras `level`,
      `scale`, `plugged`, `status`, `present`, `android.os.extra.CHARGING_STATUS`
      (5 = defender), `health`, `online`, `protection`, `misc_event`
      (0x4000 = direct power mode) and sets `mLevel`, `mPluggedIn`, `mCharging`,
      `mCharged`, `mBatteryStatus`, `mBatteryHealth`, `mBatteryOnline`,
      `mProtectionState`, `mMiscEvent`, `mIsDirectPowerMode`, `mStateUnknown`
      (`present` false), then `dispatchSafeChange(...)` to callbacks; logs to
      `BatteryControllerLog`.
    - `SamsungBatteryInteractor` maps state → flows `showBackground`, `level`,
      `isFull`, `isBatteryCharging`, `criticalLevel`, `isIncompatibleCharger`,
      `isBatteryProtectionActive`, `isPowerSaveModeAndAboveCriticalLevel`,
      `iconDisplayLogic`, `shouldShowPercentageIcon`, `shouldShowChargingIcon`,
      `shouldDrawIcon`, `batteryAttributionType`; `IconDisplayLogic` =
      (showWarningText, shouldShowPercentageIcon,
      shouldDrawTintIconWithoutBackground, shouldDrawIcon).
    - `BatteryMeterView.onBatteryLevelChanged(SamsungBatteryState)` is the
      view side; `SamsungBatteryViewBinder` binds Compose.
  - Resolved as **Fix L** above: `online=0` → `isIncompatibleCharger` →
    `ChargingError` + `displayLevel` 0. `mBatteryOnline`/`protection`/
    `misc_event` in the guest broadcast were `online:0, protection:0, misc:0x0`.
- **Fix C — WifiService NPE**: `oneui95-a16` set's `services_patched.jar`
  (blob `a12c5c3b...`, 31,534,539 B): `ApexManager$ActiveApexInfo` prepends
  `/system` when `preinstalledModulePath` starts with `/product/`.
- **Fix A — guest linker**: `guest_prepare.sh` adds
  `/apex/com.samsung.android.media.imagecodec.system/${LIB}` to the `[system]`
  default namespace in `ld.config.guest.txt`.
- **Fix B — guest lmkd**: `lmkd_guest.sh`, `gsocket.sh`, `lmkd_boot` copied to
  `/data/local/tmp/oneos/data/local/tmp/` (log `/data/local/tmp/lmkd_guest.log`).
- Existing upstream patches kept in `guest_prepare.sh`:
  `ONEOS_GUEST_APM_SKIP` (`libaudiopolicycomponents.so` port/route skip) etc.

## Boot / return / verification

- User boots from the app (**Boot into One UI 9.5**). Boot takeover runs
  `guest_prepare.sh`; its output goes to `/data/local/tmp/oneos/takeover_app.log`.
  `=== TAKEOVER LAUNCHED SUCCESSFULLY ===` means the guest is launching.
- adb normally drops while the guest runs. Guest logs:
  `/data/local/tmp/oneos_logs/boot.log` (rotates; the active one can be lost on a
  hard reboot). Guest tombstones land in host `/data/tombstones/`.
- Auto-return / failsafe log: `/data/local/tmp/oneos/auto_return.log`.
- Return in place: app "Back to One UI" or hold Vol Up + Vol Down 3 s.
  `return_to_oneui.sh` log: `/data/local/tmp/oneos/return_inplace.log`.
- Boot crash triage:
  - host `ro.boot.bootreason=reboot` + fresh uptime = hard reboot (watchdog or
    bootfail). Check `/data/tombstones/` timestamps and `Cmdline` — netd
    SIGABRT in `libnetd_updatable_init` every 5 s = missing netd guard bind.
  - guest `system_server` death with no host netd tombstones → check guest
    `boot.log` for `AudioPolicyEffects` / `Fatal signal`.
  - `dmesg` grep for `panic|watchdog|reboot|hung|thermal` (host dmesg is
    current boot only).

## Thermals

- `/data/local/tmp/thermal_guard.sh` (started by
  `/data/adb/service.d/99-oneos-tweaks.sh` along with brightness_bridge and
  lmkd_guest): levels 0→100 %, 1→90 % (CPU ≥68 °C), 2→75 % (≥76 °C), 3→60 %
  (≥84 °C), release at 65/73/81. Log `/data/local/tmp/thermal_guard.log`.
- Skin temp zone: `/sys/class/thermal/thermal_zone0/temp`; battery:
  `/sys/class/power_supply/battery/temp`; CPU zones are the 14 zones in the
  guard's list (the guard logs the max as `cpu=`).

## Brightness bridge (host) — DISABLED, brightness is native now

- `/data/local/tmp/brightness_bridge.sh` was renamed to
  `brightness_bridge.sh.off` (process killed, pid file removed) before run 27;
  `thermal_guard` and `lmkd_guest` still run from
  `/data/adb/service.d/99-oneos-tweaks.sh`'s loop. To re-enable: rename back
  and restart the loop.
- Local copy `work/brightness_bridge_v3.sh`, sha256 `599ea6a7…`: polled the
  guest's `settings_system.xml` (`screen_brightness`) every 0.15 s and wrote
  the Honor panel node `/sys/class/backlight/panel0-backlight/brightness`
  (0..4095). v3: One UI 9.5 stores 0..255, ColorOS/HyperOS 0..8191.
- Native path: guest SF → Honor composer (`float × 4095`), node follows the
  guest's own writes with no script. One UI's scale still needs Fix J
  (framework-res RRO, `config_screenBrightnessExtendedMaximum 408`) or the
  slider top stays at 32 % (node 1311); the display-config bound copies (Fix
  I) are only used by non-One UI guests.

## WiFi in One UI 9.5 — status: working (owner confirmed)

- The owner reports **WiFi was working** in the guest; do not treat WiFi as a
  blocker and do not change WiFi-related code without a new symptom. Run 23's
  guest log agrees: WifiService / SemWifiService / `SupplicantStaIfaceHalHidlImpl
  Service version: 1.4` started, guest wpa_supplicant 29337 started 21:43:08 on
  `wlan0`, `createClientInterface: wiphy_index 0 iface_name wlan0`,
  `WifiScanRequestProxy: Scanning is enabled`, `CTRL-EVENT-REGDOM-CHANGE …
  alpha2=**` 21:43:14.951, and **zero** `WificondScannerImpl` scan timeouts.
- Earlier boot 7 observation (kept for reference only, not reproducing): every
  scan timed out at 15 s (`Timed out waiting for scan result from wificond`,
  `Scan failure received. reason: -10 (Timeout)`, `No networks`), guest
  `wificond` logging `Failed to get NL80211_ATTR_MAX_NUM_AKM_SUITES` 3× ~2.0 s
  after each timeout. That diagnosis was wrong or boot-specific.
- Host facts still true: MagicOS has `vendor.honor.hardware.wifi@1.2-service`,
  `wpa_supplicant`, `wificond`; Honor HAL says `wifi_get_usable_channels:
  Error -5` and `GSCAN is not supported`; Samsung HAL extension (`ISehWifi`) is
  absent (`SemWifiHalHidlImpl: mSehWifi is null`, caught, not fatal).

## Safety rules (warranty / personal data)

- Personal files (Desktop/Downloads/Documents/Home): read-only scan only;
  never move/delete without explicit confirmation of each path, backup first,
  small batches, trash not rm.
- On the phone, before warranty: clean everything under `/data/local/tmp/oneos*`,
  `/data/local/tmp/oneos_netd`, `/data/adb/service.d/99-oneos-tweaks.sh`,
  `/data/adb/modules` (root solution), the OneOS app, `/sdcard` ROM files —
  scan and list first, confirm with the owner, then remove.
- Do not modify `/apex`, `/system`, `/vendor` on disk: only bind-mounts.
- Never expose secrets or push private keys. Debug keystore is the signing key
  for all APKs in `apks/`.

## Memory

- Session notes: `.workbuddy-ai/memory/YYYY-MM-DD.md` (append-only) and
  `.workbuddy-ai/memory/MEMORY.md` (curated). Append substantive findings
  (fixes, hashes, build names, crash root causes) after each session.

- **Vector framework 3120 / Hide My Device crash fix (oneuifix25, repin33):**
  - Guest `com.android.settings` SIGSEGV at start with HMD enabled: Vector 3080
    `HookBridge.makeFieldWritable` dereferences a tagged jfieldID (Android 17)
    → fixed upstream in `c4a701aadb`, shipped in `canary-3120`.
  - `work/hmd/build_module3120.py` builds `work/hmd/installed3120/` and
    `guest_vector_3120.bundle` (`ONEOS1` format; `lib/<abi>/libzygisk.so` →
    `zygisk/<abi>.so`, `bin/<abi>/dex2oat` → `bin/dex2oat64|32`,
    `bin/<abi>/liboat_hook.so` → `bin/liboat_hook64|32.so`, `daemon` = OneOS
    variant without `/data/local/tmp/daemon.apk`, `.oneos-framework` = `vector`
    mode 600).
  - `guest_runtime.sh` (blob `49dc2b41…`, 27,348 B) unpacks the bundle into
    `modules_update/zygisk_vector` whenever the installed `module.prop`
    `versionCode` (max over `modules/` and `modules_update/`) is below
    `vector_bundle_code=3120`; `guest_modules.sh` promotes it. lspd state lives
    in `adb/oneos/framework-state/zygisk_vector/lspd` (not touched). Bundle blob
    `814024bc…` (10,714,122 B); old blobs `3d5e61f5…`/`32b5c175…` removed from
    `files/` + `index.txt`. `scripts.sha256` `37bb7d07…`; `apks/oneuifix25.apk`
    sha `26f40234…` (249,488,596 B). No new script names (RootScript /
    `oneos_root.sh` untouched).
- **About-phone device image (oneuifix24, repin32):** `guest_prepare.sh` blob
  `99a3051d…` (1,194,503 B) writes
  `$STAGE/data/user_de/0/com.android.settings/files/DeviceImage.png` (owner
  1000:1000, 0644, `system_app_data_file`, mtime 2035-01-01) when
  `ONEUI95_IMAGE=1`; user override `/data/media/0/OneOS/device_image.{png,jpg,jpeg,webp}`,
  else embedded base64 render (`1.png`, 239,205 B, sha `8452e86b…`).
  `scripts.sha256` `60aa082f…` (oneuifix24) → `37bb7d07…` (oneuifix25).

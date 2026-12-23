# OneOS → BRP-NX1M (Honor Magic 7 Lite) porting checklist

> **Status note (2026-12-23):** this document is the historical diagnosis of the
> failed OxygenOS 16 session (2026-12-19) and the early porting constraints
> (overlayfs refusal, xattr, SELinux, universal-mode limits). It is still
> accurate about the device's limitations, but the current working setup is
> **One UI 9.5 beta 2** on the `oneui95-a16` set — see `AGENTS.md`
> (patch catalog, hashes, repin rules, open issues) and `HANDOFF.md`
> ("CURRENT STATE" + session log) for what is current.

Evidence base: the **actual staged scripts and patched binaries** pulled from the
phone at `/data/local/tmp/oneos` after the failed `oxygenos16-cph2745` session
(2026-12-19). This is the unpublished "Universal mode" implementation itself,
not the public repo and not just strings scraped from the APK.

Host: `BRP-NX1M` / `BRP-NX1MEEA` (`HNBRP-Q1`), `qcom` / `parrot`
(Snapdragon 6 Gen 1), MagicOS 10 build `10.0.0.169`, Android 16 / SDK 36,
kernel `5.10.252-android12-9-...`, patch level `2026-09-01`.

---

## 1. Why the OxygenOS 16 guest died — concrete causes

From `takeover_app.log` (session `1417d502479f5f81`):

| # | Observation (log line) | Consequence |
|---|---|---|
| 1 | `image oxygenos16-cph2745` | This is a **OnePlus 13** system image. It is not a GSI and not built for this host. |
| 2 | `oplus-services_patched.jar`, `oplus-telephony-common_patched.jar`, `ims-ext-common_patched.jar` bound into the guest framework | Guest `system_server` starts OPlus/Oppo services that need Oppo HALs/vendor jars. On `parrot` those services crash-loop. |
| 3 | `system_ext_seapp_contexts`: 22 rules commented out — types the host policy lacks: `opluscamera_app`, `oplus_game_service`, `oplus_sandbox`, `oplus_backuprestore_app`, `mosey_app`, `oslg_app`, `subsdm`, … | OPlus components run in wrong/absent SELinux contexts. |
| 4 | `cannot replace .../NetworkStack with .../NetworkStackGoogle` and same for `CaptivePortalLogin` | Guest networking/captive-portal stack is the host's, not the image's. |
| 5 | `hid guest .../NfcNci` — "OxygenOS's NFC app dies without OPPO's NFC HAL" | No NFC in guest (deliberate). |
| 6 | `hid guest .../EuiccGoogle` — "the eSIM chip is One UI's" | eSIM assumption is Samsung-specific and wrong here. |
| 7 | `config.disable_cameraservice=true` — "universal non-One UI host: camera off" | Camera deliberately disabled — universal mode knows it cannot bridge it. |
| 8 | `libsec-ril.so is missing; not patching` → "the guest will not receive SMS" | SMS patch is Samsung-specific; host has no such lib. |
| 9 | `no vendor manifest declares Samsung's Bluetooth audio HAL`; `no single-manifest hyper VINTF fragment` | BT audio/HyPer bridges are Samsung-only. |
| 10 | `overlay ... system_ext failed: Operation not supported on transport endpoint`; `upper fs does not support xattr`; `product/etc` overlay refused, `tmpfs on .../system/xbin failed` | `/data` cannot host an overlayfs upperdir with xattr. Several guest overlays silently fell back to bind-mounted copies, so parts of the guest framework were never applied. `/system/xbin/su` bridge was not created. |
| 11 | `SELinux mode: Permissive` during takeover, then never restored because no return happened | Guest ran permissive; this is a symptom of the aborted handoff. |
| 12 | `=== TAKEOVER LAUNCHED SUCCESSFULLY ===` at `23:14:47`, then `honor_reboot` hard reset; apex_watch still alive at `23:16:18` | Guest lived ~90 s, then a hardware reset. |

**Not proven as the cause:** the watchdog. `oneos_wdog_feeder.sh` only appends a
line when the watchdog *state changes*, so the single `/dev/watchdog written`
line at `23:14:17` means "first kick logged", not "died". No thermal throttling
was recorded either (`heat_cap.log` has only its header). The most likely
trigger is the guest `system_server` crashing/restarting in a loop while the
host safety nets (`hung_task_panic`, `softdog`) were disabled — so nothing
recovered it and the hardware watchdog eventually fired.

---

## 2. What has to be ported

Two independent halves:

### A. Host-side (BRP-NX1M) knowledge
OneOS needs to know this phone's real HAL/service/storage/layout to pivot safely:

- framework jars to patch (`services.jar`, `framework.jar`)
- `installd` opcode table and vold service names
- vendored APEX set and versioned APEX names
- SELinux types + seapp_contexts
- display panel geometry, camera cutout, refresh rates, brightness
- audio HAL services, fingerprint sensor, IMS/SMS RIL library names
- watchdog/hungtask nodes
- key/FRP/gatekeeper handling (data isolation)

### B. Guest-side (image)
The image must be **Treble-GSI-shaped** and free of vendor-specific OEM
services. The current image fails because it is a vendor firmware, not a GSI.

---

## 3. File-by-file porting checklist

### 3.1 Files that must be rebuilt or replaced

| Staged file | What it is built from | BRP-NX1M action |
|---|---|---|
| `services_patched.jar` (40 MB) | Samsung One UI `services.jar`, patched for storage/installd/power/sysrq/weaver/biometric/gatekeeper/pdb/apexd/appid15000/nousers/nativeservices/wipesecrets/ksuappid guards | **Rebuild** from MagicOS 10 `services.jar`. Decompile with apktool, apply the same guards to the smali, recompile, sign with the stage's test key. This is the single hardest item and the one that determines whether the guest can use host storage without corrupting host data. |
| `oplus-services_patched.jar` (28 MB) | OnePlus/OPlus | **Drop it** if using a vanilla GSI. If you insist on an OPlus guest, it must be rebuilt from the guest image's own `oplus-services.jar` with the same guards. |
| `vold_patched` | Samsung vold; registers guest as `gvld` while host keeps `vold` and `android.system.vold.IVold/default` | **Rebuild** from AOSP 16 vold sources / MagicOS vold blob bridge. Need to discover the host's vold binder names with `service list`. |
| `service.incremental_patched.so` | Samsung | Rebuild for SDK 36 AOSP incremental service. |
| `surfaceflinger_patched` (11 MB) | OnePlus 13 binary | Replace with a patched **Pixel/AOSP 16** SurfaceFlinger built from the guest GSI, or drop the patch if the GSI's SF works with host HWC. |
| `libbluetooth_jni_patched.so` (17 MB) | Bluetooth stack lib with Samsung callback removed | Rebuild from AOSP 16 `libbluetooth_jni.so` matching the guest GSI. |
| `zygote_exec`, `guest_zygisk*`, `oneos_bpf_ringbuf`, `oneos_btaudio` | Samsung/One UI-era helpers | Verify SDK 36 compatibility; likely rebuild from upstream. |
| `oneos_plat_seapp_contexts`, `oneos_system_ext_seapp_contexts`, `oneos_product_seapp_contexts` | Samsung/OPlus type sets | Regenerate from MagicOS's own seapp_contexts; map host types with `seinfo`/`getseapp`. The 22 missing OPlus types show what happens when you don't. |
| `host_installd.table`, `host_installd.txt` | Samsung `installd` opcode numbering (75 codes recorded) | Dump MagicOS `installd` opcodes (`/system/bin/installd`, sdk 36) and regenerate the table. Wrong codes = silent install/corruption. |
| `guest_props.added` (511 props) | Guest build.prop values | Regenerate from your chosen guest GSI's `build.prop`/`vendor.prop`/`product.prop`. |
| `oplus_features_config.xml`, `oneos_config_processor.xml`, `oneos_my_stock_app_v2.xml`, `samcam_oneui_compat.txt` | OnePlus/Samsung UI compatibility | Drop or rewrite for Honor. |
| `oneos_devices.tsv` | **100 % Samsung model codes** (s938, f966, x910 …), zero Honor entries | Add `BRP-NX1M` / `parrot` with the correct image/profile. Purely app-side metadata but required to stop the app calling it "universal fallback". |
| `system.raw` (12.27 GB) | OnePlus 13 OxygenOS 16 system image | Replace with the guest GSI of your choice. |

### 3.2 Files to read/verify on the host (no rebuild needed, just discovery)

| Item | How to discover on BRP-NX1M |
|---|---|
| host framework jars | `ls /system/framework/*.jar /system_ext/framework/*.jar /product/framework/*.jar` |
| vold/installd binder names | `su -c 'service list | grep -i -E "vold|installd"'`, `lshal | grep -i -E "vold|install"` |
| APEX set | `pm list packages -apex` / `ls /apex /product/apex /system/apex` |
| HAL services | `lshal`, `odm/etc/vintf/manifest.xml`, `vendor/etc/vintf/manifest*.xml` |
| SELinux types | `seinfo -t`, `cat /sys/fs/selinux/policy` via `sesearch` on a pulled policy |
| display geometry | `dumpsys display`, `dumpsys SurfaceFlinger --display-id`, `/sys/class/drm/*/modes` |
| refresh rates | `dumpsys display | grep -i refresh`, `display_modes_host.log` pattern |
| camera cutout | `dumpsys display | grep -i cutout`, `display_host.txt` pattern |
| brightness | `dumpsys power | grep -i brightness`, sysfs backlight nodes |
| audio HAL | `lshal | grep -i audio`, `dumpsys media.audio_policy` |
| fingerprint | `lshal | grep -i fingerprint`, `android.hardware.fingerprint.xml` |
| SMS/RIL | `ls /vendor/lib64/libsec-ril.so /vendor/lib64/libril*` (absent here — confirm alternate) |
| watchdog nodes | `ls -l /dev/watchdog* /sys/class/watchdog/watchdog*`, `cat /proc/sys/kernel/hung_task_panic` |
| key/FRP/gatekeeper | `ls /dev/block/bootdevice/by-name/frp /data/misc/gatekeeper` |

### 3.3 Kernel/filesystem blocker — must be solved regardless of ROM

`overlayfs: upper fs does not support xattr` on `/data` means the upperdir
cannot live directly on `/data`. Two fixes:

1. Create an ext4 loop image in `/data/local/tmp/oneos/` (e.g. 2 GB,
   `mke2fs -t ext4 -O ^has_journal`), mount it on a directory, and use that as
   the overlay upperdir. ext4 supports xattr, so overlayfs works.
2. Or rewrite the setup to always use the "farm/copy" fallback that already
   exists (`product_farm`, `system_ext_ov`) — but that loses writable overlays
   and several guest framework edits never take effect.

Option 1 is the real fix. The stage already has plenty of loop-capable payload
images; repurposing one as an ext4 upperdir is straightforward.

---

## 4. Recommended guest image

Use a **vanilla Treble GSI**, not OxygenOS/HyperOS:

- Android 16 (SDK 36) arm64-only GSI (the host is already SDK 36)
- AOSP/LineageOS GSI `arm64_bvN` or `arm64_vN` build
- no `oplus-services.jar`, no `miui-services.jar`, no vendor jars at all

Why: it removes every OPlus-specific failure in section 1 (items 2, 3, 5, 6,
9), and `guest_props.sh` already has a `ONEOS_PROFILE=universal` path that
disables camera and avoids One UI assumptions. With a GSI,
`oplus-services_patched.jar` is simply not needed.

Caveats that remain even with a GSI: overlayfs/xattr (§3.3), framework patch
rebuild (§3.1), vold/installd tables, SELinux contexts, watchdog reliability,
and the fact that temp root must be re-established after every reboot.

---

## 5. Practical next steps (in order)

1. **Enable full logs.** In OneOS app settings turn on full session logcat
   (`ONEOS_FULL_LOGS=1`) *before* any switch. The current bundle has
   `ONEOS_FULL_LOGS=0`, so the actual `system_server` crash was never captured.
2. **Pick an Android 16 arm64 GSI** and test it with "+ Add your custom ROM"
   rather than another OEM image. Set `ONEOS_PROFILE=universal`.
3. **Solve the overlay upperdir** (ext4 loop) so `system_ext` / `product/etc`
   overlays apply instead of silently falling back.
4. **Rebuild `services_patched.jar`** from MagicOS `services.jar` — this is the
   gating item for safe data isolation, not a nice-to-have.
5. **Generate BRP-NX1M host tables** (installd, seapp, APEX, HAL, display).
6. Only then worry about camera/IMS/BT audio/fingerprint bridges.

## 6. Honest effort estimate

This is the reverse-engineering work a real OneOS device port entails:
extracting and patching framework jars, rebuilding native helpers, deriving
SELinux contexts and service tables from the vendor firmware, and iterating on
a physical device with full logs. It is a multi-week project, not a
configuration change, and there is no guarantee the container approach works
on a locked-BL Snapdragon Honor even when every item above is complete.

What we have now — the staged scripts, patched jars, prop tables, and failed
session log — is the complete blueprint of what to change. That is the
practical value pulled from this session.

---

## 7. Custom ROM (GSI) flow fixes in patched OneOS 0.5.64

The OneOS-All-phones 0.5.64 custom ROM code assumes every package set has
`set.imageId == image.id`. Custom ROM images (`custom-...`) break that:
their package set is a built-in set whose `imageId` is the base image id
(`lineage24-infiniti`), not the custom id. Fixes in
`apks/OneOS-0.5.64-patched-lineage23.apk`:

1. `Images.baseOrSelf(String id)` helper: returns `baseImageId(id) ?: id`.
2. `SwitchGates.evaluate` gate-image check: compare `set.imageId` with
   `Images.baseOrSelf(image.id)` instead of `image.id`. Fixes
   `No image for this phone. Profile universal names an image or file set
   this build does not have.`
3. `PrepareJob.run` set check and `StageStatus.staged` set check: same
   `baseOrSelf` comparison. Fixes `No file set for the <image> image on the
   <phone>.`
4. `BuildConfig.SET_LINEAGE_A16_SHA256` field added, equal to the SHA-256
   of `assets/oneos/sets/lineage-a16.sha256`. `AppAssets.pinned()` finds it
   by reflection; missing field gives `Broken: no pin for lineage-a16`.
5. Lineage base image (`lineage24-infiniti`) relabelled
   `LineageOS 23 (Android 16)` with `sdk = 36` so the custom ROM dialog has
   an Android 16 Lineage base.
6. Root script pin: the app checks the byte length and SHA-256 of
   `assets/root/oneos_root.sh` in 4 places (`BuildConfig.ROOT_SCRIPT_BYTES` /
   `ROOT_SCRIPT_SHA256`, `AppAssets.rootScript`, `AppAssets.expectedStageHashes`,
   `RootVerbs`). After any root-script patch, update both values in all 4
   places. The length constant was stale (`0x330c1`), which gave
   `Broken: the root script in the app is not the pinned one`.
7. Custom ROM ids are up to 37 chars (`custom-` + 24-char slug + `-` +
   4-5 hex from `CustomRomCodec.makeId`). `oneos_root.sh` `is_id()` and the
   `RootScript.ID` regex were raised to 40 chars. `RootScript.problems$need`
   accepts the 9-arg form of `begin`. Fixes `begin takes 5 arguments, got 9;
   begin: 'custom-...' is not an image id`.
8. `do_begin` in `oneos_root.sh` writes `$STAGE/custom_rom.meta` before the
   "stage is not empty" check, so the `entries` filter must skip
   `custom_rom.meta` and `custom_rom.meta.tmp`. Fixes
   `Stage folder: the stage is not empty (keep it or move it aside)`.
9. `$B_CUSTOM_META` is set only inside `do_begin`. The blocks in `do_receive`,
   `do_keep_raw`, `do_keep_files`, `do_finish`, `one_system_checks` and
   `do_bring_*` tested it, saw it empty and deleted `$STAGE/custom_rom.meta`.
   They now keep and re-own an existing `custom_rom.meta`. Fixes
   `OneOS files and session scripts: the plan is not well formed` after Step 4
   (`Preparing the system`) passes.
10. `StageStatus.verify` set check (`oxygen16 is not the ... set for universal`):
    use `Images.baseOrSelf(image.id)` for `profile.choice(...)` and
    `set.imageId == ...`, like `staged()`. For a custom image `choice(custom-...)`
    is null and `set.imageId` is the base id. Script:
    `work/fix_stage_verify_custom.py`.
11. Test result with the AOSP 16 GSI (`BP4A.251205.006-gsi_arm64-bp4a-userdebug.img`,
    custom id `custom-bp4a-251205-006-gsi-arm6-4f58`): all 9 steps pass.
    The app shows `Ready to switch · Android 16` / `Your phone is ready` /
    `4 of 4 checks`. The switch was not started.
    Note: prefs hold 3 custom entries for this file. Entry `...-4f58` has base
    `oxygenos16-cph2745` (set `oxygen16`); entries `...-1681a` and `...-de91f`
    have base `lineage24-infiniti` (LineageOS 23 / Android 16, set
    `lineage-a16`). Delete the oxygen entry to get the Lineage base.
    Scripts: `work/fix_root_script_size.py`, `work/fix_custom_begin_validator.py`,
    `work/fix_custom_stage_nonempty.py`, `work/fix_custom_meta_persist.py`,
    `work/fix_stage_verify_custom.py`.
12. `SwitchGates.smali` SWITCH phase: the stage marker's **custom id** was
    passed directly to `PhoneProfile.choice()` and `Images.byId()`, while
    choices/sets are keyed by the base image id. `chosen()` therefore returned
    a null choice/image, and `stagedImage()` emitted `R_IMAGE_OTHER_SET`
    ("Prepared with another file set") → the "Finish updating … OneOS was
    updated" boot dialog on both OxygenOS- and Lineage-based custom ROM
    entries. `work/fix_switch_gate_custom.py` inserts `Images.baseOrSelf(...)`
    in the SWITCH-only `chosen()` lookup and `stagedImage()` known-image check —
    the same fix used in `StageStatus.staged/verify` and `PrepareJob`. A third
    insertion in `evaluate()`'s image resolution was reverted
    (`work/revert_evaluate_baseorself.py`): it broke PREPARE by resolving the
    custom GSI to its base image, so `system.raw` was compared against
    LineageOS's raw size (2,327,068,672) instead of the file's 1,794,727,936
    bytes. Final APK: `apks/OneOS-0.5.64-switchfix2.apk` (pushed + installed).
    Retest pending: redo setup, then "Boot into …".

---

## 8. First real guest boot (session 6) and the GSI-consistent overlay rebuild

### 8.1 What the boot showed (`work/cap6_logcat.txt`, `work/takeover_s6.log`)
- Takeover launched; guest mounts applied: `services_patched.jar`, `vold_patched`,
  `service.incremental_patched.so`, `framework_patched.jar`,
  `telephony-common_patched.jar`, all APEX payloads (incl. telephonycore,
  conscrypt, profiling, npumanager, webapp).
- Guest `vold` started OK: `VoldNativeService::start() completed OK` (binder name `gvld`).
- Then guest `odrefresh`/`dex2oat64` SIGABRT; `crash_dump64`:
  `CANNOT LINK EXECUTABLE "crash_dump64": cannot locate symbol "_ZN11unwindstack9RegsArm644ReadEPKvi"`;
  `dex2oat64: Class not found: "Landroid/util/MemoryIntArray;"`;
  `zygote64` died with `NoSuchMethodError: ... Landroid/util/MemoryIntArray;.nativeOpen(IZ)J`;
  hard reset (`honor_reboot`) ~12:20:30.
- **Cause**: the set's patched files were built from a different Android 16 build
  (LineageOS), not from this GSI. The GSI's `libandroid_runtime` registers its own
  `MemoryIntArray` JNI signatures, and the GSI runtime's `crash_dump64` imports
  `RegsArm64::Read(void const*, int)`. Binding foreign patched jars/APEX payloads
  over the GSI breaks JNI/linker consistency.

### 8.2 Rebuilding the overlays from the GSI (WSL `crb`)
- `scripts/make-overlays.sh /root/oneos/gsi.img /root/oneos/out` (env: `APKTOOL`,
  `ANDROID_HOME=/root/android-sdk` with build-tools 36.0.0 + platforms/android-36,
  `debugfs`, `python3`, `java`, `~/.android/debug.keystore`,
  `switcher/patches/host_installd_a16.txt`). WSL copy of
  `scripts/patch-framework-camera.sh` patched so `guest_secims_ready.py` /
  `guest_secims_members.py` failures are non-fatal (`|| true`).
- `make-overlays.sh` does not patch vold for this GSI (hash `3d8f63abf74d` not in its
  table → `VOLD_GVLD=0`), so `guest_own_vold.py` was applied separately via
  `scripts/patch-built-jar.sh` → `work/out2/services_patched.jar` (`4d15040f…`).
- `work/wsl_extra.sh` extracted 11 extra payloads (devicelock, ipsec, media,
  media.swcodec, neuralnetworks, os.statsd, resolv, scheduling, tzdata, uprobestats,
  uwb) from `/system/apex/com.android.<name>.apex` (`debugfs dump` + `unzip -p`).
- surfaceflinger (no QTI composer) and libsensorservice not patched.

### 8.3 New set, pins, stage
- `work/build_newset.py` → `work/newset/` (56 files, `work/newset_report.txt`):
  46 changed vs old stage, 10 kept. `guards.txt` `f69ce800…` (1849 B): services
  4d15040f, framework 212c10bb, telephony-common 32b2668c, libcamera_client
  ffd6f01f, vold_patched b6e6ad48, service.incremental_patched.so 0235d231,
  framework_patched_oneui8/85 = copies of framework_patched.jar, `gvld` comment.
- `work/apply_gsi_set.py`: set manifest sha **5da951a5…** = `BuildConfig.SET_LINEAGE_A16_SHA256`,
  `index.txt` +44 lines, guards blob `f69ce800…` embedded.
- APK `apks/OneOS-0.5.64-gsiset.apk` (sha256 `44694006…`) installed; stage replaced
  manually with the 46 files + `work/stage_files_new_lf.sha256`; `sha256sum -c` OK.

### 8.4 App-side gate mechanics learned here
- `StageStatus.verify()` flags stage files matching
  `^(.*_patched.*|.*_payload\.img|.*\.apk|.*\.jar|.*\.so|.*\.sh|.*\.tar|Fold8AngleRelay\.dex|zygote_exec|oneos_btaudio|oneos_essential_key|socket_exec|clean_apex_info_list\.xml|oneui_floating_add\.txt|oneos-.*)$`
  that are not in `files.sha256` and not in `RUNTIME` (`oneos_wdog_feeder.sh`,
  `bring_watch.sh`, `guest_panel_fit.sh`) → `"X is in the stage but was not prepared"`.
  Session 6's diagnostic scripts `logcat_capture.sh` and `oneos_exynos_steady.sh`
  caused the `gate-image` `files-changed` block after the stage swap.
- `StageStatus.stageState()`: `filesVerified = verify().isEmpty() &&
  expectedHashes.all { hashes[name] == sha }`; `stage.hashes` comes from the probe
  `assets/root/status.list` (`sha256sum` of every top-level file + `bin/oneos_root.sh`).
- `AppAssets.toDownload()`: every set file not embedded in the APK and not in the app
  cache `files/oneos-files/<sha>` is downloaded from the patch download list. Rebuilt
  custom files are not on that list → app Update fails with `Broken: services_patched.jar
  is neither in the app nor on its download list`. Do not use Update for custom sets.

### 8.5 Alternative: bake patched jars into the GSI image
Feasible (the patched jars now match the GSI): `debugfs -w` on `system.raw` replacing
the guest paths `guest_prepare.sh` binds (e.g. `/system/system_ext/framework/services.jar`,
`/system/framework/framework.jar`, telephony-common, vold), `e2fsck -f`. Must then
update the image pins: `shared_prefs/oneos_custom_roms.xml` `rawSha256` and
`/data/local/tmp/oneos/system.raw.id` (sha + `size:dev:inode:size:mtime` identity),
and trim `guards.txt`/set manifest. Kept as fallback if bind-mount boot still fails.

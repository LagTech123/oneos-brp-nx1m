# OneOS on Honor Magic 7 Lite (BRP-NX1M)

Working notes, patch scripts and a prebuilt patched APK for running a second
Android system as an OneOS guest on the **Honor Magic 7 Lite** (BRP-NX1M /
HNBRP-Q1, Snapdragon 6 Gen 1, MagicOS 10, Android 16), returning in place to
MagicOS. Two guests have been booted to a working UI:

- **One UI 9.5 beta 2** (Galaxy S26 Ultra, S948B — image `oneui95-s948b`, set
  `oneui95-a16`) — the current, most complete target. WiFi and the rest of the
  UI work; **the SIM card is not recognised** (so no mobile data) and
  **calls / call audio do not work**.
- **ColorOS 17** (OPPO Find X9 Ultra IN 1105 — set `x9u-in-1105-a16`) — first
  booted on 2026-12-20; its fixes are kept in the current APK. WiFi, mobile data
  and the rest of the UI work; **calls / call audio do not work yet**.

This is an unofficial, community-style port built on
[OneOS All Phones 0.5.64](https://github.com/ibrahem107890-commits/OneOS-All-phones)
(Apache-2.0). Nothing is flashed: OneOS runs the guest image from `/data` next
to your stock system.

> **No personal data in this repo.** Device serials, IMEIs, screenshots, logs
> and host user paths were removed before publishing. Scripts contain the
> placeholder path `C:\Users\user\...` — edit `ROOT` at the top of a script to
> your own checkout if you want to re-run it.

## Download

The ready-to-install APK is in **Releases**:

| | |
| --- | --- |
| File | `oneuifix25.apk` |
| Size | 249,488,596 bytes |
| SHA-256 | `26f40234ca91663ac42d45f26cae8632de74a913d0ab031416b2510eb6e027b6` |
| Base | OneOS All Phones 0.5.64 (patched) |
| Signing | Android debug key (`CN=Android Debug`) |

Because it is signed with a debug key, installing over an official or
differently signed OneOS build fails with `INSTALL_FAILED_UPDATE_INCOMPATIBLE`.
Uninstall the old OneOS first (this clears the app's custom-ROM entries) or
keep using the same key across builds. Always install with:

```bat
adb install -r --no-incremental oneuifix25.apk
```

The default incremental install can lose the package on a USB reset.

## Guests tested

| Guest | Image / set | Status |
| --- | --- | --- |
| One UI 9.5 beta 2 (S26 Ultra S948B) | `oneui95-s948b` / `oneui95-a16` | Boots to UI. Works: WiFi and the rest of the UI; status + nav bars on the physical panel, native brightness, charging pill, adb across boot, in-place return to MagicOS, About-phone device image, Hide My Device working with Vector 3120 — verified. **Does not work: SIM card is not recognised (no mobile data), calls / call audio** (in-call voice) |
| ColorOS 17 (Find X9 Ultra IN 1105) | `x9u-in-1105-a16` | Boots to UI (Settings shows OPPO Find X9 Ultra, ColorOS 17.0.1). Works: WiFi, mobile data and the rest of the UI. **Does not work: calls / call audio** (in-call voice). Honor `IApexService` remap + wifi-apex fix; host helpers for guest lmkd, thermal guard, brightness bridge, 120 Hz, bloat trim |
| AOSP 16 GSI (historical) | `lineage-a16` | Earlier experiment (2026-12-20), superseded by One UI 9.5 |

## What the APK does

Everything is inside the APK — installing it and tapping **Update One UI 9.5**
(which re-stages the guest scripts) is all that is needed; no manual `adb`
edits to `/data/local/tmp/oneos` are required.

Highlights of the fixes carried by `oneuifix25.apk`:

- **Hide My Device crash fixed** — the Xposed module
  `io.github.imkamaran.hidemydevice` crashed `com.android.settings` at every
  start with SIGSEGV in Vector 3080's native `HookBridge.makeFieldWritable`
  (tagged `jfieldID` on Android 17 dereferenced as an `ArtField*`). The APK
  bundles **Vector canary-3120**, which contains upstream fix `c4a701aadb`
  ("Decode a jfieldID before dereferencing it as an ArtField"), and
  `guest_runtime.sh` upgrades the guest's `zygisk_vector` module automatically
  when its `module.prop` `versionCode` is below 3120. lspd module/scope state
  (`adb/oneos/framework-state/zygisk_vector/lspd`) is preserved.
- **About phone device image** — `guest_prepare.sh` writes
  `$STAGE/data/user_de/0/com.android.settings/files/DeviceImage.png` for the
  One UI 9.5 image: a built-in Honor Magic 7 Lite render (from
  `assets/device_image.png`, 239,205 bytes) or your own image placed at
  `/data/media/0/OneOS/device_image.{png,jpg,jpeg,webp}`.
- **Boot / display / power fixes** — status bar and nav bar visible on the
  physical panel (`forceClientComposition` retry at boot), status-bar charging
  pill (battery `online` patch), native brightness with the One UI scale RRO,
  adb kept alive across the guest boot, in-place return to MagicOS, WiFi.
- **OneOS app fixes** — custom-ROM / GSI gate fixes, asset re-pinning so the
  patched guest scripts pass the app's integrity checks.
- **ColorOS 17 support** — Honor `IApexService` transaction-code remap in the
  ColorOS `framework_patched*.jar` files and `/product/apex` path normalization
  in `services_patched.jar` (the fix for the `WifiInjector` NPE on first boot),
  re-pinned into the `x9u-in-1105-a16` set. Host-side helpers used with
  ColorOS 17 (guest `lmkd` socket bridge, thermal guard, brightness bridge,
  120 Hz, bloat trim) are in `patches/host/`.

Full technical detail, hashes and evidence are in [`docs/AGENTS.md`](docs/AGENTS.md)
and [`docs/HANDOFF.md`](docs/HANDOFF.md).

## Quick start

1. On the Honor phone: enable USB debugging, get root (KernelSU / temporary
   root), and make sure `adb` works.
2. `adb install -r --no-incremental oneuifix25.apk`, open the app, grant root.
3. Add a guest image — One UI 9.5 (S26 Ultra S948B, set `oneui95-a16`) or
   ColorOS 17 (Find X9 Ultra IN 1105, set `x9u-in-1105-a16`). The app downloads
   the image and set files. (The About-phone device image in step 6 applies to
   the One UI 9.5 guest.)
4. Tap **Update One UI 9.5** so the new `guest_prepare.sh` / `guest_runtime.sh`
   and the Vector 3120 bundle are staged.
5. Tap **Boot One UI 9.5**. The guest boots to the One UI UI; returning in
   place brings MagicOS back without a reboot.
6. Optional: change the About-phone render by copying an image to
   `/data/media/0/OneOS/device_image.png` (also `.jpg`, `.jpeg`, `.webp`) before
   the next Update One UI 9.5.

## FAQ

**Does it work only with the APK?**
Yes. `oneuifix25.apk` is self-contained: the patched app, the guest scripts,
the Vector 3120 module bundle and the device image are all inside it. Installing
it and running **Update One UI 9.5** applies every fix. The scripts in this repo
are the patch history / reproduction material, not a separate install step.
(If you already staged the older runtime manually, tapping Update One UI 9.5
after installing the APK re-stages it.)

**Does it work normally on a phone that wasn't tested?**
Not guaranteed. The guest-side parts are generic — Vector 3120, the
`guest_runtime.sh` upgrade logic and the About-phone image hook work on any
OneOS 0.5.64 install that runs the `oneui95-s948b` / `oneui95-a16` guest. But
the host-side fixes (status-bar composition, battery `online`, brightness,
adb survival) were developed and verified only on the **Honor Magic 7 Lite
(BRP-NX1M) with MagicOS 10.0.0.169**, and the About-phone image targets the
S948B `com.android.settings`. The ColorOS 17 set fixes (Honor apex
remap + wifi-apex normalization) are likewise specific to the Find X9 Ultra IN
1105 image on this Honor host. On another phone or MagicOS build, expect OneOS
itself to decide whether the guest boots; these fixes have not been tested
there. Use at your own risk — keep a backup and know how to recover.

**Why is the APK signed with a debug key?**
It is a locally rebuilt OneOS 0.5.64 with patched smali and re-pinned assets,
signed with the standard Android debug keystore so it installs on a rooted
phone without a Play/OneOS release key.

## Repository layout

- `docs/` — `AGENTS.md` (patch catalog, hashes, repin rules, verification
  evidence), `HANDOFF.md` (session log), `OneOS-DESIGN.md`,
  `OneOS-patch-catalog.md`, `OneOS-patch-engine.md`,
  `BRP-NX1M-porting-checklist.md` (device limits, failed OxygenOS session).
- `patches/` — Python scripts that patch the decoded OneOS APK, re-pin its
  assets and build the Vector 3120 module bundle (`patches/repin/`,
  `patches/hmd/build_module3120.py`), plus host-side helpers used with the
  guests (`patches/host/`: `thermal_guard.sh`, `lmkd_boot.c`,
  `lmkd_guest.sh`, `gsocket.sh`, `brightness_bridge*.sh`, `gtrim.sh`,
  `oneos_tweaks.sh`).
- `port/` — BRP-NX1M port helpers (`make_brp_guest_prepare.py`,
  `guest_prepare_brp.sh`, `apk-assets/` checksum lists).
- `scripts/` — device probe and setup shell scripts.
- `analysis/` — small dex/string analysis helpers.
- `assets/device_image.png` — built-in About-phone render (Honor Magic 7 Lite).
- `LICENSE` — Apache-2.0 (same license as the upstream OneOS project).

## Credits and legal

- [OneOS All Phones](https://github.com/ibrahem107890-commits/OneOS-All-phones)
  by its authors — Apache-2.0; see its `NOTICE` for the OneLineage-derived
  session scripts, which keep their own terms.
- [Vector](https://github.com/JingMatrix/Vector) by JingMatrix (canary-3120)
  and the Xposed / LSPosed ecosystem.
- `One UI`, `Galaxy` and `Samsung` are trademarks of Samsung Electronics;
  `Android` of Google LLC; `MagicOS` and `HONOR` of Honor Device Co., Ltd.
  This project is not affiliated with or endorsed by any of them.
- The prebuilt APK is a modified build of OneOS and therefore includes OneOS
  and OneLineage-derived material; it is provided for personal/experimental use
  and is not an official OneOS release.

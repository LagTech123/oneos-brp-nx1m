import io
ROOT = "/mnt/c/Users/user/OneOS-BRP-NX1M"
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)

# HANDOFF
p = ROOT + "/HANDOFF.md"; s = rd(p)
old_i = s.index("## CURRENT STATE"); old_j = s.index("## Environment / tooling")
new_state = '''## CURRENT STATE — 2026-12-23 12:00

- **ALL FIXES G–L WORK FROM THE APK — owner-confirmed "yep works" on the oneuifix23 boot (11:59).**
- **Latest APK: `apks/oneuifix23.apk`** — 249,979,987 B, sha256 `a056771adc46020f3b3ad7cf61f09cac6deee51db3267405aae54bab28af0ec2`, debug-signed. **Built/signed 11:18, installed on the phone 11:20** and hash-verified on device. Content = oneuifix22 + Fix K boot-time retry in `guest_start.sh`.
  - `guest_start.sh` `df0c76ccf3ff31c8b8d7d525b4d8bfa741c84865708ed46fae92069b7f791892` (266,225 B), `scripts.sha256` `ce995f19c5fc9bccbaa09e925d82c5fda7ad5847d04c1bfc09ff399830b8e203` (55 rows, no new names), `guest_prepare.sh` `219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a` (868,359 B), `oneos_root.sh` `3baec2fe9d74e8c1996b85801fc1e1ec8bcaeaefbc68bcd4836660ec617d535e` (208,157 B); blobs unchanged from oneuifix22 (`OneOSFrameworkResBrightnessRRO.apk`, `oneos_sysui_oat.{odex,vdex}`).
- **Verified on the phone (fresh boot 11:59, owner-confirmed "yep works"):** One UI 9.5 boots to UI; **status bar + nav pill visible on the physical panel without any manual call** (Fix K retry); **status-bar battery pill shows charging icon + 100** (Fix L); **brightness works** (Fix J); adb alive through the guest boot (Fix G); WiFi. Evidence: staged `/data/local/tmp/oneos/guest_start.sh` = `df0c76cc…`; guest `rootfs/data/sf_1008.log` = `Result: Parcel(NULL)` (11:59); `dumpsys SurfaceFlinger` → 6 layers `forceClientComposition=true`, `composition=CLIENT (1)`; `takeover_app.log`: `One UI 9.5: battery pill shows the charging level and icon`, `One UI 9.5: framework-res brightness RRO … bound over product/overlay`, `Guest HW overlays: off (GPU composition)`; guest screenshot `work/run32/gs11.png` (12:00, status bar 12:00 + USB + wifi + signal + charging 100, nav pill).
- **Install note:** the 11:19 default incremental `adb install -r` was cut by a USB reset; Android removed the package and the 11:20 `--no-incremental` install was fresh (`firstInstallTime=11:19:25`), wiping app data/prefs/cache. The app then re-found the ROM (`OneOS_OneUI9.5b2_S26Ultra.img.gz`, 7,922,328,828 B, in its external `files/systems/`), was restaged via **Update One UI 9.5**, and booted. **Always use `adb install -r --no-incremental`** on this phone (USB resets every ~81 s).
- **Fix K history:** run 28 found SDM z-order (GPU_TARGET above SDE overlay planes); oneuifix20 defaulted HWC off for One UI 9.5; oneuifix22 boot showed the status bar gone again because `guest_start.sh` called `service call SurfaceFlinger 1008 i32 1` once after a 5 s wait and SF registered later (`sf_1008.log` = `service: Service SurfaceFlinger does not exist`); oneuifix23 retries in the background until `Result: Parcel(NULL)` and re-asserts at +5/+10/+15/+30 s.
- **USB drops (owner asked 11:10):** still happening. Host dmesg: gadget pullup off/on at 1713 s and 1794 s (~81 s apart; `DWC3_CONTROLLER_PULLUP_ENTER 0` → ~4 s → `… PULLUP_ENTER 1`, `CONNDONE_EVENT`); host `adb_watchdog.log` has no new entries. Earlier notes: resets matched PC-side VMware hcmon events and stop on wall charger; PC-side suspects usbipd / Parsec virtual USB / UsbDk / hcmon, still open.
- **Live-test leftovers to clean (all binds vanish on return/reboot; plain files only):** `/data/local/tmp/SystemUI_battonline2.apk`, `/data/local/tmp/SystemUI_noop.apk`, `/data/local/tmp/d2o_out.txt`, `/data/local/tmp/oneos/rootfs/data/local/tmp/{SystemUI_battonline2.apk,oat_sysui,gs*.png,d2.png}` (local copies/screenshots in `work/run32/`).
- **Warranty note:** phone goes to warranty for OLED burn-in soon; before that clean `/data/local/tmp/oneos*`, `/data/local/tmp/oneos_netd`, `/data/adb/service.d/99-oneos-tweaks.sh`, `/data/adb/modules`, the OneOS app, `/sdcard` ROM files (scan + list first, confirm with owner).
- **Detail reference:** `AGENTS.md` (repo root) has the full patch catalog, hashes, repin procedure and Fix L evidence. Daily logs: `.workbuddy-ai/memory/2026-12-2x.md`.

'''
s = s[:old_i] + new_state + s[old_j:]
s = s.rstrip("\n") + '''

## Session 33 (2026-12-23 11:37–12:00): app data reset by interrupted incremental install; oneuifix23 verified
- Owner noticed the OneOS app was reset ("i think u reseted oneos"): the 11:19 default incremental `adb install -r` was cut by a USB reset and Android removed the package; the 11:20 `--no-incremental` install was a fresh install (`firstInstallTime=11:19:25`), wiping prefs/cache. Guest image `system.raw` (14,280,736,768 B) and the stage were intact; stage still held old `guest_start.sh` `dac593da…`.
- App setup dialog "Set up One UI 9.5 — Have you downloaded the file?" → owner answered Yes; app found `OneOS_OneUI9.5b2_S26Ultra.img.gz` (7,922,328,828 B) in `/sdcard/Android/data/com.fahadali.oneos/files/systems/`, saved `image_name/image_uri/image_bytes/image_source=DOWNLOAD` in `shared_prefs/oneos.xml`; owner tapped Update One UI 9.5 and booted.
- **Verified (12:00):** staged `guest_start.sh` `df0c76cc…`; guest `rootfs/data/sf_1008.log` = `Result: Parcel(NULL)` (11:59); `dumpsys SurfaceFlinger`: 6 layers `forceClientComposition=true`, `composition=CLIENT (1)`; `takeover_app.log` has `One UI 9.5: battery pill shows the charging level and icon`, `One UI 9.5: framework-res brightness RRO … bound over product/overlay`, `Guest HW overlays: off (GPU composition)`; guest screenshot `work/run32/gs11.png` shows status bar (12:00, USB, wifi, signal, charging 100) + nav pill. **Owner: "yep works"** — all fixes G–L now work from the APK, including status bar at boot with no manual call.
- Lesson recorded: always `adb install -r --no-incremental` (USB resets ~81 s).
'''
wr(p, s)

# README
p = ROOT + "/README.md"; s = rd(p)
i = s.index("- **Latest APK"); j = s.index("- **Full detail:**")
new_block = '''- **Latest APK (installed 11:20, verified on device 12:00):** `apks/oneuifix23.apk` — 249,979,987 B, sha256 `a056771adc46020f3b3ad7cf61f09cac6deee51db3267405aae54bab28af0ec2`. Same as oneuifix22 (`guest_prepare.sh` `219208a5…`, `oneos_root.sh` `3baec2fe…`) plus the Fix K boot retry in `guest_start.sh` (`df0c76cc…`, 266,225 B) and `scripts.sha256` `ce995f19…` (55 rows).
- **Working (owner-confirmed from the APK, fresh boot 2026-12-23 11:59–12:00, "yep works"):** One UI 9.5 boots to UI; **status bar + nav pill visible on the physical panel with no manual call** (Fix K retry; `sf_1008.log` = `Result: Parcel(NULL)`, `dumpsys SurfaceFlinger` `forceClientComposition=true`, `composition=CLIENT (1)`, screenshot `work/run32/gs11.png`); **status-bar battery pill shows the charging icon and level** (Fix L); **brightness** (Fix J, slider top reaches node 4095); adb survives the guest boot (Fix G); in-place return to MagicOS without reboot (Fix H); WiFi.
- **Fix K summary:** Honor/QTI SDM scans the full-screen `GPU_TARGET` above the SDE overlay planes (StatusBar/NavBar), so DEVICE-composed bars never reach the panel. Workaround: force GPU composition (`service call SurfaceFlinger 1008 i32 1`, i.e. `forceClientComposition(true)`) in the guest namespace; `guest_start.sh` does it at boot when `$STAGE/data/oneos_hwc` is absent (One UI 9.5 default). oneuifix23 retries in the background until `Result: Parcel(NULL)` and re-asserts at +5/+10/+15/+30 s (oneuifix22 called it once after a 5 s wait and missed because SF registered later).
- **Fix L summary:** guest `BATTERY_CHANGED` has `online=0` → `SamsungBatteryInteractor.map$1` sets `isIncompatibleCharger=true` → `ChargingError` drawable + `displayLevel` 0. Patch: 4 bytes at APK 10507338 (`39 04 04 00` → `12 04 28 03`) + dex-041 section 1 checksum/sig + zip CRC; ART rejects the stale in-image odex/vdex and artd cannot write on the read-only system_ext, so `guest_prepare.sh` binds a writable staged oat dir with verify-filter `SystemUI.{odex,vdex}` built from the patched APK. Knob `ONEOS_ONEUI95_BATTERY_ONLINE=0`.
- **Install note:** always `adb install -r --no-incremental` — a USB reset during a default incremental install removed the package and the retry wiped app data (11:19); the app re-found the ROM and restaged fine.
'''
s = s[:i] + new_block + s[j:]
wr(p, s)

# AGENTS Fix K: add verified line
p = ROOT + "/AGENTS.md"; s = rd(p)
old = '''    (249,979,987 B). Repin: `work/repin31/`. One UI 9.5 boot confirmed
    working from oneuifix22: brightness, charging pill; status bar only after
    the manual call.'''
new = '''    (249,979,987 B). Repin: `work/repin31/`. **Verified on the oneuifix23
    boot 2026-12-23 11:59–12:00 (owner: "yep works"):** staged
    `guest_start.sh` `df0c76cc…`, `rootfs/data/sf_1008.log` =
    `Result: Parcel(NULL)`, `dumpsys SurfaceFlinger` 6 layers
    `forceClientComposition=true` / `composition=CLIENT (1)`, status bar + nav
    pill visible on the physical panel with no manual call, charging pill 100,
    brightness works; screenshot `work/run32/gs11.png`. One UI 9.5 boot from
    oneuifix22 confirmed Fix J + L from the APK; status bar needed the manual
    call there.'''
assert s.count(old) == 1; s = s.replace(old, new); wr(p, s)

# memory
p = ROOT + "/.workbuddy-ai/memory/2026-12-23.md"; s = rd(p)
s = s.rstrip("\n") + '''

## 11:37–12:00 — app data reset + oneuifix23 verified ("yep works")
- App data reset cause: 11:19 default incremental `adb install -r` cut by USB reset → package removed → 11:20 `--no-incremental` install was fresh (`firstInstallTime=11:19:25`). Guest image `system.raw` + stage intact. App dialog "Set up One UI 9.5 — Have you downloaded the file?" → Yes → found `OneOS_OneUI9.5b2_S26Ultra.img.gz` (7,922,328,828 B) in `/sdcard/Android/data/com.fahadali.oneos/files/systems/` (prefs `image_name/image_uri/image_bytes/image_source=DOWNLOAD`); owner tapped Update One UI 9.5.
- Verified 12:00: staged `guest_start.sh` `df0c76cc…`; `rootfs/data/sf_1008.log` = `Result: Parcel(NULL)` (11:59); SF `forceClientComposition=true` ×6, `composition=CLIENT (1)`; takeover log: battery pill line, brightness RRO line, `Guest HW overlays: off (GPU composition)`; screenshot `work/run32/gs11.png` (status bar 12:00, USB, wifi, signal, charging 100; nav pill). Owner: "yep works" → fixes G–L all verified from the APK.
- Always `adb install -r --no-incremental` on this phone.
'''
wr(p, s)
print("docs updated")

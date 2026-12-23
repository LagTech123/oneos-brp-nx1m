import io, re
ROOT = "/mnt/c/Users/user/OneOS-BRP-NX1M"
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)

# ---------------- HANDOFF.md ----------------
p = ROOT + "/HANDOFF.md"
s = rd(p)
i = s.index("## CURRENT STATE")
j = s.index("## Environment / tooling")
new_state = '''## CURRENT STATE — 2026-12-23 11:20

- **Latest APK: `apks/oneuifix23.apk`** — 249,979,987 B, sha256 `a056771adc46020f3b3ad7cf61f09cac6deee51db3267405aae54bab28af0ec2`, debug-signed. **Built/signed 11:18, not yet installed** (owner returned to MagicOS 11:17). Content = oneuifix22 + Fix K boot-time retry in `guest_start.sh`.
  - `guest_start.sh` `df0c76ccf3ff31c8b8d7d525b4d8bfa741c84865708ed46fae92069b7f791892` (266,225 B), `scripts.sha256` `ce995f19c5fc9bccbaa09e925d82c5fda7ad5847d04c1bfc09ff399830b8e203` (55 rows, no new names), `guest_prepare.sh` `219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a` (868,359 B), `oneos_root.sh` `3baec2fe9d74e8c1996b85801fc1e1ec8bcaeaefbc68bcd4836660ec617d535e` (208,157 B); blobs unchanged from oneuifix22 (`OneOSFrameworkResBrightnessRRO.apk`, `oneos_sysui_oat.{odex,vdex}`).
- **Verified working on the phone with oneuifix22 (fresh boot 11:04, owner-confirmed):** One UI 9.5 boots to UI; adb alive (Fix G); WiFi; **brightness works (Fix J)**; **status-bar battery pill shows charging icon + level (Fix L, charging at 100)**; in-place return to MagicOS works (owner returning 11:17). **Status bar + nav bar were NOT visible at boot** — Fix K's boot call failed (see Session 32); fixed in oneuifix23.
- **Fix K boot regression (oneuifix22 boot):** `guest_prepare.sh` logged `Guest HW overlays: off (GPU composition)` and `data/oneos_hwc` was absent, but `rootfs/data/sf_1008.log` = `service: Service SurfaceFlinger does not exist` — `guest_start.sh` waited at most 5 s for the `SurfaceFlinger` service name then called transaction 1008 once; in this boot guest SurfaceFlinger registered later. Manual `service call SurfaceFlinger 1008 i32 1` in the guest ns returned `Result: Parcel(NULL)` and the owner confirmed the status bar came back; `dumpsys SurfaceFlinger` then shows `forceClientComposition=true` and `hwc: layer=… composition=CLIENT (1)`. oneuifix23: background retry (0.5 s, up to 450 s) until `Result: Parcel(NULL)`, logs `[Pivoted Root] SurfaceFlinger HW overlays disabled after Ns: …`, then re-asserts at +5/+10/+15/+30 s.
- **Next:** install `apks/oneuifix23.apk` (`adb install -r`) → user taps **Update One UI 9.5** → boot → verify status bar + nav bar visible without manual call: guest `rootfs/data/sf_1008.log` should read `Result: Parcel(NULL)`, `dumpsys SurfaceFlinger` should show `forceClientComposition=true` / `composition=CLIENT (1)`; pill = charging icon + level; brightness slider top = node 4095; return works.
- **USB drops (owner asked 11:10):** still happening. Kernel dmesg on the host: gadget pullup off/on at 1713 s and 1794 s (~81 s apart; `DWC3_CONTROLLER_PULLUP_ENTER 0` → ~4 s → `… PULLUP_ENTER 1`, `CONNDONE_EVENT`); host `adb_watchdog.log` has no new entries (not the watchdog). Earlier notes (Session ~15): resets matched PC-side VMware hcmon events and stop on wall charger; PC-side suspects usbipd / Parsec virtual USB / UsbDk / hcmon, still open.
- **Live-test leftovers to clean (all binds vanish on return/reboot; plain files only):** `/data/local/tmp/SystemUI_battonline2.apk`, `/data/local/tmp/SystemUI_noop.apk`, `/data/local/tmp/d2o_out.txt`, `/data/local/tmp/oneos/rootfs/data/local/tmp/{SystemUI_battonline2.apk,oat_sysui,gs*.png,d2.png}` (local copies/screenshots in `work/run32/`).
- **Warranty note:** phone goes to warranty for OLED burn-in soon; before that clean `/data/local/tmp/oneos*`, `/data/local/tmp/oneos_netd`, `/data/adb/service.d/99-oneos-tweaks.sh`, `/data/adb/modules`, the OneOS app, `/sdcard` ROM files (scan + list first, confirm with owner).
- **Detail reference:** `AGENTS.md` (repo root) has the full patch catalog, hashes, repin procedure and Fix L evidence. Daily logs: `.workbuddy-ai/memory/2026-12-2x.md`.

'''
s = s[:i] + new_state + s[j:]
s = s.rstrip("\n") + '''

## Session 32 (2026-12-23 11:04–11:20): oneuifix22 boot verified (Fix J + L), Fix K boot regression → oneuifix23
- Owner booted One UI 9.5 from oneuifix22 and tapped Update: staged OK (no script-list error). Result: **"yep brightness works, charging bar works but the statusbar disapeared again"** → Fix J and Fix L work from the APK; Fix K did not.
- Diagnostics (guest ns via `work/run32/run.sh`, system_server 28245, SF 12832, SystemUI 1034): guest `screencap` (`work/run32/d2.png`) shows status bar + nav pill + charging pill 100; guest SF layer tree lists `VRI-StatusBar$_1034#91` and `VRI-NavigationBar0$_1034#89`; takeover log ends with `Guest HW overlays: off (GPU composition)`; `rootfs/data/sf_1008.log` (11:04) = **`service: Service SurfaceFlinger does not exist`** → the boot call in `guest_start.sh` ran before SF registered (5 s wait too short), so nothing was forced to CLIENT.
- Probe: in guest ns `service list | grep Surface` → `SurfaceFlinger`, `SurfaceFlingerAIDL`; `service call SurfaceFlinger 1008 i32 1` → `Result: Parcel(NULL)` (AIDL `SurfaceFlingerAIDL 73 i32 1` also OK); invalid code → `Result: Parcel(Error: 0xffffffffffffffff "Operation not permitted")`; missing service → `service: Service … does not exist`. Owner confirmed **"after probing the guest and surfaceflinger service and forceclientcomposition call the status bar came back"**; `dumpsys SurfaceFlinger` now shows `forceClientComposition=true`, `usesClientComposition=true`, `hwc: layer=… composition=CLIENT (1)`.
- Fix (`work/repin31/`): `guest_start.sh` else-branch (no `data/oneos_hwc`) runs the 1008 call in a background subshell, retrying every 0.5 s (up to 450 s) until output matches `Parcel(NULL)`, writes `/data/sf_1008.log`, logs `[Pivoted Root] SurfaceFlinger HW overlays disabled after Ns: …` (or a WARNING), then re-asserts at +5/+10/+15/+30 s. Content change only (no new script name): blob `df0c76cc…` (266,225 B), index.txt row, scripts.sha256 row → `ce995f19…` (55 rows), BuildConfig + AppAssets `SCRIPTS_SHA256` updated; RootScript/oneos_root.sh unchanged. Built → aligned → signed `apks/oneuifix23.apk` (`a056771a…`, 249,979,987 B); pins verified inside the APK with `unzip -p`.
- USB check: still re-enumerating every ~81 s (dmesg 1713 s, 1794 s); not the host adb watchdog; PC-side suspects remain.
- Docs updated: AGENTS.md (Fix K section + repin template list), HANDOFF.md (this block + CURRENT STATE), README.md, `.workbuddy-ai/memory/2026-12-23.md`.
'''
wr(p, s)
print("HANDOFF.md updated,", len(s), "bytes")

# ---------------- README.md ----------------
p = ROOT + "/README.md"
s = rd(p)
i = s.index("- **Latest APK")
j = s.index("- **Full detail:**")
new_block = '''- **Latest APK (built 11:18, not yet installed):** `apks/oneuifix23.apk` — 249,979,987 B, sha256 `a056771adc46020f3b3ad7cf61f09cac6deee51db3267405aae54bab28af0ec2`. Same as oneuifix22 (`guest_prepare.sh` `219208a5…`, `oneos_root.sh` `3baec2fe…`) plus the Fix K boot retry in `guest_start.sh` (`df0c76cc…`, 266,225 B) and `scripts.sha256` `ce995f19…` (55 rows).
- **Working (owner-confirmed on the oneuifix22 boot, 2026-12-23 11:04):** One UI 9.5 boots to UI; adb survives the guest boot (Fix G); in-place return to MagicOS without reboot (Fix H); WiFi; **brightness** (Fix J, slider top reaches node 4095); **status-bar battery pill shows the charging icon and level** (Fix L, packed in APK); status bar + nav pill visible on the physical panel with GPU composition (Fix K, but the boot call failed on that boot — fixed in oneuifix23).
- **Fix K boot regression (fixed in oneuifix23):** `guest_start.sh` called `service call SurfaceFlinger 1008 i32 1` once after a 5 s wait for the service; on the oneuifix22 boot SF registered later, `/data/sf_1008.log` said `service: Service SurfaceFlinger does not exist`, so layers stayed DEVICE-composed and the status/nav bars (SDE overlay planes) stayed hidden under the full-screen GPU_TARGET layer. Manual call returned `Result: Parcel(NULL)` and brought the status bar back (`dumpsys SurfaceFlinger`: `forceClientComposition=true`, `composition=CLIENT (1)`). oneuifix23 retries in the background until `Result: Parcel(NULL)` and re-asserts at +5/+10/+15/+30 s.
- **Not yet verified:** oneuifix23 install + Update One UI 9.5 + boot → status bar visible without manual call, pill, brightness, return.
- **Fix L summary:** guest `BATTERY_CHANGED` has `online=0` → `SamsungBatteryInteractor.map$1` sets `isIncompatibleCharger=true` → `ChargingError` drawable + `displayLevel` 0. Patch: 4 bytes at APK 10507338 (`39 04 04 00` → `12 04 28 03`) + dex-041 section 1 checksum/sig + zip CRC; ART rejects the stale in-image odex/vdex and artd cannot write on the read-only system_ext, so `guest_prepare.sh` binds a writable staged oat dir with verify-filter `SystemUI.{odex,vdex}` built from the patched APK. Knob `ONEOS_ONEUI95_BATTERY_ONLINE=0`.
'''
s = s[:i] + new_block + s[j:]
wr(p, s)
print("README.md updated")

# ---------------- memory ----------------
p = ROOT + "/.workbuddy-ai/memory/2026-12-23.md"
s = rd(p)
s = s.rstrip("\n") + '''

## 11:04–11:20 — oneuifix22 boot: Fix J/L OK, Fix K boot call failed → oneuifix23
- Owner booted One UI 9.5 from oneuifix22: brightness works (Fix J), charging pill works (Fix L), status bar gone. Guest screencap (work/run32/d2.png) shows status bar + nav pill; guest SF layers present; takeover log `Guest HW overlays: off (GPU composition)`; `rootfs/data/sf_1008.log` = `service: Service SurfaceFlinger does not exist` → boot-time `service call SurfaceFlinger 1008 i32 1` in guest_start.sh ran before SF registered (5 s wait too short).
- Manual probe in guest ns: `service call SurfaceFlinger 1008 i32 1` → `Result: Parcel(NULL)`; owner confirmed status bar came back; `dumpsys SurfaceFlinger` → `forceClientComposition=true`, `hwc: layer=… composition=CLIENT (1)`. Output formats: success `Result: Parcel(NULL)`, missing `service: Service X does not exist`, bad code `Result: Parcel(Error: 0xffffffffffffffff "Operation not permitted")`.
- Fix (work/repin31): guest_start.sh else-branch retries 1008 in background every 0.5 s until `Parcel(NULL)` (max 450 s), logs `[Pivoted Root] SurfaceFlinger HW overlays disabled after Ns: …`, re-asserts +5/+10/+15/+30 s. New guest_start.sh `df0c76cc…` 266,225 B; scripts.sha256 `ce995f19…`; BuildConfig+AppAssets SCRIPTS_SHA256 updated; RootScript/oneos_root.sh untouched. apks/oneuifix23.apk `a056771a…` 249,979,987 B built/signed 11:18, not yet installed.
- USB drops: still re-enumerate ~81 s (dmesg 1713 s, 1794 s; pullup off ~4 s then on + CONNDONE); host adb_watchdog.log no new entries; PC-side suspects still open.
'''
wr(p, s)
print("memory updated")

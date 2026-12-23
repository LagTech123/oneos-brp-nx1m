import io

p = "/mnt/c/Users/user/OneOS-BRP-NX1M/README.md"
s = io.open(p, encoding="utf-8", newline="").read()
i = s.index("## State (2026-12-23")
j = s.index("## State (2026-12-20")
new = """## State (2026-12-23 — One UI 9.5 beta 2 guest running on BRP-NX1M)

- **Current target:** One UI 9.5 beta 2 (S26 Ultra S948B, image `oneui95-s948b`, set `oneui95-a16`) in the OneOS guest, returning in place to MagicOS. The AOSP 16 GSI and ColorOS 17 experiments below are historical.
- **Latest APK (not yet installed):** `apks/oneuifix21.apk` — 249,897,938 B, sha256 `0df115233a3f4b64afd54b5d29c86111d9b96601675856c194479b4ad7b4b2ad`. Contains all fixes G–L; supersedes `oneuifix20.apk` (Fix J RRO blob `ed290db8…` and Fix K kept, plus Fix L: `guest_prepare.sh` `219208a5…` 868,359 B, `scripts.sha256` `d377d63a…` 55 rows, `oneos_root.sh` `24df1f13…` 208,122 B, new blobs `oneos_sysui_oat.odex` `0e8cd850…` / `oneos_sysui_oat.vdex` `44f58006…`).
- **Working (owner-confirmed):** One UI 9.5 boots to UI; adb survives the guest boot (Fix G, USB property isolation); in-place return to MagicOS without reboot (Fix H, audio gate after zygote); WiFi; status bar + nav pill visible on the physical panel with GPU composition (Fix K); status-bar battery pill shows the charging icon and level (Fix L — live-verified by hand on 2026-12-23 10:31 with a patched SystemUI + fresh oat, screenshot `work/run32/gs10.png`).
- **Built, not yet verified on device:** Fix J (framework-res brightness RRO, `config_screenBrightnessExtendedMaximum` 408 → `brightnessMaximum 1.6`, slider top → node 4095), Fix K as boot default, and Fix L packed in the APK (fresh boot with oneuifix21) — install oneuifix21, tap **Update One UI 9.5**, boot, check `takeover_app.log` for `One UI 9.5: battery pill shows the charging level and icon` and `Guest HW overlays: off (GPU composition)`.
- **Fix L summary:** guest `BATTERY_CHANGED` has `online=0` → `SamsungBatteryInteractor.map$1` sets `isIncompatibleCharger=true` → `ChargingError` drawable + `displayLevel` 0. Patch: 4 bytes at APK 10507338 (`39 04 04 00` → `12 04 28 03`) + dex-041 section 1 checksum/sig + zip CRC; ART rejects the stale in-image odex/vdex and artd cannot write on the read-only system_ext, so `guest_prepare.sh` binds a writable staged oat dir with verify-filter `SystemUI.{odex,vdex}` built from the patched APK. Knob `ONEOS_ONEUI95_BATTERY_ONLINE=0`.
- **Full detail:** `AGENTS.md` (patch catalog, hashes, repin rules, Fix L evidence), `HANDOFF.md` (session log + current state), `.workbuddy-ai/memory/2026-12-2x.md` (daily notes).

"""
s = s[:i] + new + s[j:]
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("README updated")

import io

p = "/mnt/c/Users/user/OneOS-BRP-NX1M/HANDOFF.md"
s = io.open(p, encoding="utf-8", newline="").read()
i = s.index("## CURRENT STATE")
j = s.index("## Environment / tooling")
new = """## CURRENT STATE — 2026-12-23 10:52

- **Latest APK: `apks/oneuifix21.apk`** — 249,897,938 B, sha256 `0df115233a3f4b64afd54b5d29c86111d9b96601675856c194479b4ad7b4b2ad`, debug-signed. **Built 10:47, not yet installed on the phone.** It contains everything from oneuifix20 plus Fix L (battery pill).
  - `guest_prepare.sh` `219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a` (868,359 B), `scripts.sha256` `d377d63a8ba6ec51aa0ff50e6e95ef3f512975248ba50c1848087d768c900532` (55 rows), `oneos_root.sh` `24df1f13c74bce3487dfa3ece88ff238c160524a3020b5e8b2db17af30de24ab` (208,122 B).
  - New scripts-set blobs: `oneos_sysui_oat.odex` `0e8cd850…` (623,360 B), `oneos_sysui_oat.vdex` `44f58006…` (1,506,472 B) — verify-filter artifacts for the patched SystemUI. Two new script names, so RootScript.smali (0x33→0x35) and `oneos_root.sh` SCRIPTS were extended and the root script repinned (`work/repin29/`).
- **Fixes in oneuifix21, in order:** G (oneuifix16, USB property isolation → adb survives guest boot), H (oneuifix17, audio gate after zygote → in-place return works), I (oneuifix18, native brightness / display-config bound copies), J (oneuifix19, framework-res brightness RRO `config_screenBrightnessExtendedMaximum` 1275→408 → brightnessMaximum 1.6), K (oneuifix20, One UI 9.5 image default HWC off → GPU composition, status/nav bar visible), L (oneuifix21, battery pill: 4-byte patch in SystemUI `SamsungBatteryInteractor.map$1` forcing `isIncompatibleCharger=false`, plus a writable oat dir bound with fresh odex/vdex → charging icon + level instead of slashed bolt + "0").
- **Fix L live-verified by hand 10:31** (manual binds via nsenter, not yet from the APK): `cmd package compile -m verify -f com.android.systemui` → Success, SystemUI restarted with patched APK (pid 20254) + fresh oat, owner confirmed the pill shows a normal charging icon + 100 (`work/run32/gs10.png`). Root cause: guest BATTERY_CHANGED `online=0` → `isIncompatibleCharger` → `ChargingError` drawable + displayLevel 0. ART rejected the stale in-image odex/vdex (dex checksum 0xd9deb015 vs 0x2ef06f25) and artd could not write next to the read-only system_ext — hence the staged writable oat dir.
- **Verified working on the phone (runs 26–28 + manual run 32):** One UI 9.5 boots to UI; adb stays alive (Fix G); in-place return to MagicOS without reboot (Fix H, run 26); WiFi working (owner confirmed); status bar + nav bar visible with GPU composition (Fix K / manual SF call, owner confirmed); battery pill fixed (manual test).
- **Not yet verified:** Fix J (brightness RRO), Fix K as boot default, and Fix L packed in the APK (fresh boot with oneuifix21) — all need oneuifix21 installed + "Update One UI 9.5" + boot.
- **When the phone is back / after return:** `adb install -r apks/oneuifix21.apk` → user taps **Update One UI 9.5** → boot → check `takeover_app.log` lines `One UI 9.5: battery pill shows the charging level and icon`, `Guest HW overlays: off (GPU composition)`, `[Pivoted Root] SurfaceFlinger HW overlays disabled`; pill shows charging icon + level; brightness node 4095 at slider top; return works.
- **Live-test leftovers to clean (all binds vanish on return/reboot; plain files only):** `/data/local/tmp/SystemUI_battonline2.apk`, `/data/local/tmp/SystemUI_noop.apk`, `/data/local/tmp/d2o_out.txt`, `/data/local/tmp/oneos/rootfs/data/local/tmp/{SystemUI_battonline2.apk,oat_sysui,gs*.png}` (local copies/screenshots in `work/run32/`).
- **Warranty note:** phone goes to warranty for OLED burn-in soon; before that clean `/data/local/tmp/oneos*`, `/data/local/tmp/oneos_netd`, `/data/adb/service.d/99-oneos-tweaks.sh`, `/data/adb/modules`, the OneOS app, `/sdcard` ROM files (scan + list first, confirm with owner).
- **Detail reference:** `AGENTS.md` (repo root) has the full patch catalog, hashes, repin procedure and Fix L evidence. Daily logs: `.workbuddy-ai/memory/2026-12-2x.md`.

"""
s = s[:i] + new + s[j:]
s = s.rstrip("\n") + """

## Session 29 (2026-12-23 09:30–10:10): battery fix debugging — checksum fix, namespaces, black screen
- Fixed `work/run31/mkpatch.py` ordering (dex-041 section sha1 signature written before its adler32 checksum; zip CRC in local header + central dir) → `work/run31/SystemUI_battonline2.apk` sha256 `988b1d8f…`.
- `cmd package compile -m verify -f com.android.systemui` → "Failure" with any modified APK. Guest logcat showed ART rejects the stale in-image odex/vdex (dex checksum 0xd9deb015 vs 0x2ef06f25) and artd fails `Failed to chmod directory '/system/system_ext/priv-app/SystemUI/oat': Read-only file system`.
- Namespace facts: host binds on `$ROOTFS` after guest start don't reach the guest; binds via `nsenter -t <pid> -m` only affect that namespace tree; fresh apps forked from zygote (then unshare) DO inherit zygote-ns binds (verified with Settings pid 6742); a SystemUI started before the bind keeps its old view. Earlier in-zygote bind had SystemUI crash-looping (stale oat → `NoClassDefFoundError StatusBarHeadline`) = black screen; reverted.

## Session 30 (2026-12-23 10:10–10:50): Fix L live-verified + packaged (oneuifix21)
- Live test (owner approved): copied image oat dir to guest `/data/local/tmp/oat_sysui` (chcon system_file), bound it over `/system/system_ext/priv-app/SystemUI/oat` in launcher/system_server/zygote/artd namespaces; bound patched APK in system_server + zygote namespaces; `cmd package compile -m verify -f com.android.systemui` → Success (dex2oat 1.9 s, verify; 623,360 B odex + 1,506,472 B vdex written to the bound dir); killed SystemUI → restarted pid 20254 with patched APK + fresh oat → **owner: "holy shit it works"**; screenshot `work/run32/gs10.png` shows charging icon + 100.
- Fresh artifacts pulled to `work/run32/SystemUI.{odex,vdex}` (`0e8cd850…`, `44f58006…`). Screenshot must be taken in guest ns (`nsenter -t <system_server> -m -- screencap -p /data/local/tmp/gsX.png`, pull from host `.../rootfs/data/local/tmp/gsX.png`); host screencap returns 0 bytes. adb push/pull need Windows paths (`cygpath -m`); USB re-enumerates every ~85 s (retry helper `work/run32/run.sh`).
- Packaged Fix L (`work/repin29/`): `oneui95_battery_online_patch()`, `oneui95_stage_systemui_oat()`, `oneui95_bind_systemui_oat()` in `guest_prepare.sh`; applied in the SystemUI block when `media_bound=0` and stock APK (`6fd61af4…`), knob `ONEOS_ONEUI95_BATTERY_ONLINE=0`; rollback of oat bind if APK bind fails. Added blobs `oneos_sysui_oat.odex`/`.vdex` to scripts.sha256 (55 rows) + index.txt + files/; RootScript.smali 0x33→0x35 (entries 0x33/0x34); oneos_root.sh SCRIPTS whitelist + repin (208,122 B, `24df1f13…`) in BuildConfig/AppAssets/RootVerbs.
- Built/signed `apks/oneuifix21.apk` (`0df11523…`, 249,897,938 B). Not yet installed: install → Update One UI 9.5 → boot to verify.
- Docs updated: AGENTS.md (Fix L + repin pins + resolved open issue), HANDOFF.md (this block + Sessions 29–30), `.workbuddy-ai/memory/2026-12-23.md`.
"""
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("HANDOFF updated", len(s))

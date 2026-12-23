import io

# HANDOFF.md
p = "/mnt/c/Users/user/OneOS-BRP-NX1M/HANDOFF.md"
s = io.open(p, encoding="utf-8", newline="").read()

a = """- **Latest APK: `apks/oneuifix21.apk`** — 249,897,938 B, sha256 `0df115233a3f4b64afd54b5d29c86111d9b96601675856c194479b4ad7b4b2ad`, debug-signed. **Built 10:47, not yet installed on the phone.** It contains everything from oneuifix20 plus Fix L (battery pill)."""
b = """- **Latest APK: `apks/oneuifix22.apk`** — 249,897,938 B, sha256 `69b5971dffee87e92faee4c173418d2212f7773d32c826d96c4af90728a203d8`, debug-signed. **Built 10:58, installed on the phone 10:59.** Contains oneuifix21 (Fix L) plus the script-list fix: oneuifix21 aborted with `Broken: the app's script list is not [...]` because repin27 had added `OneOSFrameworkResBrightnessRRO.apk` to `scripts.sha256` without adding it to `RootScript.SCRIPTS` / `oneos_root.sh` SCRIPTS (the app requires exact set equality: manifest names == SCRIPTS + `host_installd_a16.txt`). Repin30 fixed it."""
assert s.count(a) == 1
s = s.replace(a, b)

a = """  - `guest_prepare.sh` `219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a` (868,359 B), `scripts.sha256` `d377d63a8ba6ec51aa0ff50e6e95ef3f512975248ba50c1848087d768c900532` (55 rows), `oneos_root.sh` `24df1f13c74bce3487dfa3ece88ff238c160524a3020b5e8b2db17af30de24ab` (208,122 B)."""
b = """  - `guest_prepare.sh` `219208a572dcc46f7c1eb1cdec182d7fe775d08f7e3fa24ca183919d1094649a` (868,359 B), `scripts.sha256` `d377d63a8ba6ec51aa0ff50e6e95ef3f512975248ba50c1848087d768c900532` (55 rows), `oneos_root.sh` `3baec2fe9d74e8c1996b85801fc1e1ec8bcaeaefbc68bcd4836660ec617d535e` (208,157 B)."""
assert s.count(a) == 1
s = s.replace(a, b)

a = """- **When the phone is back / after return:** `adb install -r apks/oneuifix21.apk` → user taps **Update One UI 9.5** → boot → check `takeover_app.log` lines"""
b = """- **When the phone is back / after return:** `oneuifix22.apk` is already installed (10:59) → user taps **Update One UI 9.5** → boot → check `takeover_app.log` lines"""
assert s.count(a) == 1
s = s.replace(a, b)

s = s.rstrip("\n") + """

## Session 31 (2026-12-23 10:54–11:00): script-list trap — oneuifix22
- Owner tapped Update One UI 9.5 with oneuifix21 → `Broken: the app's script list is not [guest_runtime.sh, guest_root, ...]`.
- Cause: `AppAssets.files()` requires exact set equality `scripts.sha256` names == `toSet(RootScript.SCRIPTS)` + `host_installd_a16.txt`. repin27 (Fix J) added `OneOSFrameworkResBrightnessRRO.apk` to `scripts.sha256` + index + blob but never to `RootScript.SCRIPTS` nor `oneos_root.sh` SCRIPTS (latent since oneuifix19/20, which were never installed). oneuifix21's own two names were correctly added, so the diff was exactly the RRO row.
- Fix (`work/repin30/`): RootScript.smali array 0x35 → 0x36, entry 0x35 = `OneOSFrameworkResBrightnessRRO.apk`; oneos_root.sh SCRIPTS appends the RRO name → 208,157 B = `0x32d1d`, sha `3baec2fe…`; root-script pins updated in BuildConfig/AppAssets/RootVerbs; verified manifest (55) == SCRIPTS (54) + `host_installd_a16.txt`.
- Built/signed `apks/oneuifix22.apk` (`69b5971d…`, 249,897,938 B), installed 10:59 and hash-verified on device. Docs updated (AGENTS.md trap note + pins, HANDOFF, README, memory log).
"""
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("HANDOFF updated")

# README.md
p = "/mnt/c/Users/user/OneOS-BRP-NX1M/README.md"
s = io.open(p, encoding="utf-8", newline="").read()
a = """- **Latest APK (not yet installed):** `apks/oneuifix21.apk` — 249,897,938 B, sha256 `0df115233a3f4b64afd54b5d29c86111d9b96601675856c194479b4ad7b4b2ad`. Contains all fixes G–L; supersedes `oneuifix20.apk` (Fix J RRO blob `ed290db8…` and Fix K kept, plus Fix L: `guest_prepare.sh` `219208a5…` 868,359 B, `scripts.sha256` `d377d63a…` 55 rows, `oneos_root.sh` `24df1f13…` 208,122 B, new blobs `oneos_sysui_oat.odex` `0e8cd850…` / `oneos_sysui_oat.vdex` `44f58006…`)."""
b = """- **Latest APK (installed 10:59, awaiting "Update One UI 9.5" + boot):** `apks/oneuifix22.apk` — 249,897,938 B, sha256 `69b5971dffee87e92faee4c173418d2212f7773d32c826d96c4af90728a203d8`. Contains all fixes G–L plus the script-list fix (adds the Fix J RRO blob `OneOSFrameworkResBrightnessRRO.apk` to `RootScript.SCRIPTS` / `oneos_root.sh`, which oneuifix21 missed → `Broken: the app's script list is not [...]`): `guest_prepare.sh` `219208a5…` 868,359 B, `scripts.sha256` `d377d63a…` 55 rows, `oneos_root.sh` `3baec2fe…` 208,157 B, new blobs `oneos_sysui_oat.odex` `0e8cd850…` / `oneos_sysui_oat.vdex` `44f58006…`."""
assert s.count(a) == 1
s = s.replace(a, b)
a = """— install oneuifix21, tap **Update One UI 9.5**, boot,"""
b = """— install oneuifix22 (done), tap **Update One UI 9.5**, boot,"""
assert s.count(a) == 1
s = s.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("README updated")

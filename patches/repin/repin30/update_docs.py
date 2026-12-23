import io

p = "/mnt/c/Users/user/OneOS-BRP-NX1M/AGENTS.md"
s = io.open(p, encoding="utf-8", newline="").read()

a = """     - grep for the old sha / `0x32cfa` across `smali*/` to catch them all
       (current values: len 208122 = `0x32cfa`, sha `24df1f13…`)."""
b = """     - grep for the old sha / `0x32d1d` across `smali*/` to catch them all
       (current values: len 208157 = `0x32d1d`, sha `3baec2fe…`)."""
assert s.count(a) == 1
s = s.replace(a, b)

a = """`work/repin29/` (script + two new script names + RootScript/oneos_root.sh
whitelist + full oneos_root.sh repin, Fix L)."""
b = """`work/repin29/` (script + two new script names + RootScript/oneos_root.sh
whitelist + full oneos_root.sh repin, Fix L), `work/repin30/` (adds the
missing `OneOSFrameworkResBrightnessRRO.apk` name to both whitelists + root
script repin)."""
assert s.count(a) == 1
s = s.replace(a, b)

a = """    (55 rows), `oneos_root.sh`
    `24df1f13c74bce3487dfa3ece88ff238c160524a3020b5e8b2db17af30de24ab`
    (208,122 B), `apks/oneuifix21.apk`
    `0df115233a3f4b64afd54b5d29c86111d9b96601675856c194479b4ad7b4b2ad`
    (249,897,938 B). Repin: `work/repin29/` (note: its Python must use
    `/mnt/c/...` paths under WSL). New script names → RootScript.smali array
    0x33 → 0x35, `oneos_root.sh` SCRIPTS whitelist, root script pins updated."""
b = """    (55 rows), `oneos_root.sh`
    `3baec2fe9d74e8c1996b85801fc1e1ec8bcaeaefbc68bcd4836660ec617d535e`
    (208,157 B), `apks/oneuifix22.apk`
    `69b5971dffee87e92faee4c173418d2212f7773d32c826d96c4af90728a203d8`
    (249,897,938 B). Repins: `work/repin29/` (Fix L; note: its Python must use
    `/mnt/c/...` paths under WSL) + `work/repin30/` (fixes the script list:
    repin27 had added the RRO row to `scripts.sha256` without adding
    `OneOSFrameworkResBrightnessRRO.apk` to RootScript.SCRIPTS and
    `oneos_root.sh` SCRIPTS, so oneuifix21 aborted with `Broken: the app's
    script list is not [...]`; RootScript array is 0x36 now = 54 names, last
    entry RRO at 0x35)."""
assert s.count(a) == 1
s = s.replace(a, b)

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("AGENTS updated")

import io
ROOT = "/mnt/c/Users/user/OneOS-BRP-NX1M"
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
for rel, pairs in [
    ("HANDOFF.md", [
        ("**Built/signed 11:18, not yet installed** (owner returned to MagicOS 11:17).",
         "**Built/signed 11:18, installed on the phone 11:20 and hash-verified** (`base.apk` sha256 matches, 249,979,987 B) after the owner returned to MagicOS 11:17."),
        ("- **Next:** install `apks/oneuifix23.apk` (`adb install -r`) → user taps **Update One UI 9.5** → boot →",
         "- **Next:** `oneuifix23.apk` is installed (11:20) → user taps **Update One UI 9.5** → boot →"),
    ]),
    ("README.md", [
        ("- **Latest APK (built 11:18, not yet installed):**",
         "- **Latest APK (installed 11:20, awaiting \"Update One UI 9.5\" + boot):**"),
        ("- **Not yet verified:** oneuifix23 install + Update One UI 9.5 + boot →",
         "- **Not yet verified:** oneuifix23 Update One UI 9.5 + boot →"),
    ]),
    (".workbuddy-ai/memory/2026-12-23.md", [
        ("apks/oneuifix23.apk `a056771a…` 249,979,987 B built/signed 11:18, not yet installed.",
         "apks/oneuifix23.apk `a056771a…` 249,979,987 B built/signed 11:18, installed 11:20 (hash-verified on device via pm path + sha256sum) after owner returned to MagicOS; awaiting Update One UI 9.5 + boot."),
    ]),
]:
    p = ROOT + "/" + rel
    s = rd(p)
    for old, new in pairs:
        assert s.count(old) == 1, (rel, old, s.count(old))
        s = s.replace(old, new)
    wr(p, s)
    print("updated", rel)

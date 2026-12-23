import io
ROOT = "/mnt/c/Users/user/OneOS-BRP-NX1M"
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
p = ROOT + "/HANDOFF.md"; s = rd(p)
old = "- **Next:** `oneuifix23.apk` is installed (11:20) → user taps **Update One UI 9.5** → boot →"
new = "- **App data reset by the 11:19 install attempt:** the default incremental `adb install -r` was cut by a USB reset; Android removed the package and the 11:20 `--no-incremental` install was a fresh install (`firstInstallTime=11:19:25`), so app prefs/cache were wiped. Guest image (`system.raw` 14,280,736,768 B) and `/data/local/tmp/oneos` stage are intact (stage still has old `guest_start.sh` `dac593da…` from 11:01 until the next Update). **Always use `adb install -r --no-incremental`** on this phone (USB resets every ~81 s).\n- **Next:** `oneuifix23.apk` is installed (11:20), app data fresh → user re-selects One UI 9.5 and taps **Update One UI 9.5** (restages new `guest_start.sh` `df0c76cc…`) → boot →"
assert s.count(old) == 1; s = s.replace(old, new); wr(p, s)
p = ROOT + "/.workbuddy-ai/memory/2026-12-23.md"; s = rd(p)
s = s.rstrip("\n") + "\n- 11:19 default incremental `adb install -r` for oneuifix23 was cut by a USB reset → package removed → 11:20 `--no-incremental` install was fresh (`firstInstallTime=11:19:25`), wiping OneOS app data/prefs/cache (owner noticed: \"i think u reseted oneos\"). Guest image system.raw and /data/local/tmp/oneos stage intact; stage still old guest_start.sh `dac593da…` until next Update One UI 9.5. Always use `adb install -r --no-incremental`.\n"
wr(p, s)
print("ok")

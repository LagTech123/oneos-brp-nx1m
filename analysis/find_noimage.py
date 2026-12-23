import zipfile, logging, sys
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

NEEDLES = ["names an image or file set", "No image for this phone"]
for apk in sys.argv[1:]:
    print("==", apk)
    z = zipfile.ZipFile(apk)
    for e in z.namelist():
        if not e.endswith(".dex"):
            continue
        d = DEX(z.read(e))
        for c in d.get_classes():
            for m in c.get_methods():
                code = m.get_code()
                if not code:
                    continue
                try:
                    insns = list(code.get_bc().get_instructions())
                except Exception:
                    continue
                for i, ins in enumerate(insns):
                    s = ins.get_output()
                    if any(n in s for n in NEEDLES):
                        print("  xref:", c.get_name(), m.get_name(), m.get_descriptor(), "dex", e)
                        for j in range(max(0, i - 40), min(len(insns), i + 10)):
                            print("     ", insns[j].getName(), insns[j].get_output())
                        break

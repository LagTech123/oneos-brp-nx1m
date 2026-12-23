import zipfile, logging, sys
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

apk = sys.argv[1]
target = sys.argv[2]
z = zipfile.ZipFile(apk)
for e in z.namelist():
    if not e.endswith(".dex"):
        continue
    d = DEX(z.read(e))
    for c in d.get_classes():
        if c.get_name() != target:
            continue
        for m in c.get_methods():
            if m.get_name() != sys.argv[3]:
                continue
            print("DEX", e, c.get_name(), m.get_name(), m.get_descriptor())
            for ins in m.get_code().get_bc().get_instructions():
                print(f"{ins.get_name():28s} {ins.get_output()}")

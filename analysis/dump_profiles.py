import zipfile, logging, sys
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

apk = sys.argv[1]
needle = sys.argv[2]
z = zipfile.ZipFile(apk)
for e in z.namelist():
    if not e.endswith(".dex"):
        continue
    d = DEX(z.read(e))
    for c in d.get_classes():
        n = c.get_name()
        if needle not in n:
            continue
        print("CLASS", n, e)
        for m in c.get_methods():
            if m.get_code():
                print("  METHOD", m.get_name(), m.get_descriptor())

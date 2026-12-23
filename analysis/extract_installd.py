import sys, logging, zipfile
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

path, out = sys.argv[1], sys.argv[2]
fields = {}
methods = []
with zipfile.ZipFile(path) as z:
    for entry in z.namelist():
        if not (entry == "classes.dex" or (entry.startswith("classes") and entry.endswith(".dex"))):
            continue
        d = DEX(z.read(entry))
        for cls in d.get_classes():
            if cls.get_name() != "Landroid/os/IInstalld$Stub;":
                continue
            for f in cls.get_fields():
                fn = f.get_name()
                if fn.startswith("TRANSACTION_"):
                    val = f.get_value()
                    try:
                        code = int(val, 0) if isinstance(val, str) else int(val)
                    except Exception:
                        continue
                    fields[fn[len("TRANSACTION_"):]] = code
            for m in cls.get_methods():
                mn = m.get_name()
                if mn in ("<init>", "asInterface", "onTransact", "getTransactionName", "DESCRIPTOR"):
                    continue
                methods.append((mn, m.get_descriptor()))

rows = sorted((code, name, desc) for name, code in fields.items() for n, desc in methods if n == name)
with open(out, "w", encoding="utf-8") as fh:
    fh.write("# host IInstalld: name code signature (from the host's services.jar)\n")
    fh.write("# BRP-NX1M / BRP-N21M 10.0.0.169(C430E7R2P1), Android 16 SDK 36\n")
    for code, name, desc in rows:
        fh.write(f"{name} {code} {desc}\n")
print(f"wrote {len(rows)} IInstalld methods to {out}")

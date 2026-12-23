import zipfile, logging, sys
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

apk, target, meth = sys.argv[1], sys.argv[2], sys.argv[3]
z = zipfile.ZipFile(apk)
for e in z.namelist():
    if not e.endswith(".dex"):
        continue
    d = DEX(z.read(e))
    for c in d.get_classes():
        if c.get_name() != target:
            continue
        for m in c.get_methods():
            if m.get_name() != meth:
                continue
            print("DEX", e, c.get_name(), m.get_name(), m.get_descriptor())
            bc = m.get_code().get_bc()
            insns = list(bc.get_instructions())
            for i, ins in enumerate(insns):
                off = ins.get_offset()
                tgt = ""
                if ins.get_name() in ("if-eqz", "if-nez", "if-ne", "if-eq", "goto", "goto/16", "if-lt", "if-ge"):
                    try:
                        raw = ins.get_output()
                        rel = int(raw.split(",")[-1].strip().replace("h", ""), 16) if raw.split(",")[-1].strip().startswith("+") or raw.split(",")[-1].strip().startswith("-") else None
                    except Exception:
                        rel = None
                print(f"{off:6x} {ins.get_name():26s} {ins.get_output()}")

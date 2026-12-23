# Honor MagicOS 10's apexd (host daemon) implements IApexService with three extra
# Hep methods (installHep/getInstalledHepInfo/uninstallHepPackage) at codes 2, 10, 11,
# so every AOSP method after submitStagedSession has a different transaction code.
# Remap the guest framework's IApexService$Stub$Proxy transaction codes to Honor's.
import glob, re, sys
fw = sys.argv[1]
MAP = {1:1, 2:3, 3:4, 4:5, 5:6, 6:7, 7:8, 8:9, 9:12, 10:13, 11:14, 12:15, 13:16, 14:17, 15:18, 16:19, 17:20, 18:21, 19:22, 20:23, 21:24, 22:25, 23:26}
files = glob.glob(fw + '/*/android/apex/IApexService$Stub$Proxy.smali')
assert len(files) == 1, files
p = files[0]
lines = open(p, encoding='utf-8').read().split('\n')
changed = 0
seen = {}
for i, ln in enumerate(lines):
    if 'IBinder;->transact(ILandroid/os/Parcel;Landroid/os/Parcel;I)Z' not in ln or 'invoke-interface' not in ln:
        continue
    m = re.search(r'invoke-interface \{([^}]*)\}', ln)
    regs = [r.strip() for r in m.group(1).split(',')]
    code_reg = regs[1]
    for j in range(i - 1, max(0, i - 12), -1):
        cm = re.match(r'^(\s*)const/(4|16) ' + re.escape(code_reg) + r', (0x[0-9a-fA-F]+|\d+)\s*$', lines[j])
        if cm:
            old = int(cm.group(3), 0)
            assert old in MAP, (j, old)
            new = MAP[old]
            seen[old] = seen.get(old, 0) + 1
            op = 'const/4' if -8 <= new <= 7 else 'const/16'
            lines[j] = '%s%s %s, 0x%x' % (cm.group(1), op, code_reg, new)
            changed += 1
            break
    else:
        raise SystemExit('no const found for code reg %s at line %d' % (code_reg, i))
open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('patched', changed, 'transact codes in', p, 'distinct old codes:', len(seen))
assert changed == 23 and sorted(seen) == list(range(1, 24)), (changed, seen)

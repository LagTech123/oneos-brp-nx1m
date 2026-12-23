import re, sys
p = r"C:\Users\user\OneOS-BRP-NX1M\work\res.arsc"
b = open(p, 'rb').read()
for pat in [b'No file set', 'No file set'.encode('utf-16le'), b'file set for', 'file set for'.encode('utf-16le')]:
    idxs = [m.start() for m in re.finditer(re.escape(pat), b)][:5]
    print(pat, len(idxs), idxs)
i = b.find(b'No file set')
if i >= 0:
    print(b[i-100:i+260])

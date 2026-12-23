import io, os, hashlib, shutil

ROOT = r"C:/Users/user/OneOS-BRP-NX1M"
DEC = os.path.join(ROOT, "work", "decoded-0.5.64")
ORIG = os.path.join(ROOT, "work", "repin14", "orig")
os.makedirs(ORIG, exist_ok=True)

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(p): return sha_bytes(open(p, "rb").read())
def rd(p): return io.open(p, "r", encoding="utf-8", newline="").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
def backup(rel):
    src = os.path.join(DEC, rel); dst = os.path.join(ORIG, rel.replace("/", "__"))
    if os.path.exists(src) and not os.path.exists(dst): shutil.copy2(src, dst)

OLD_JARS = {
    "framework_patched.jar": "737bff2adedb94e0c3693c2dc01f25f5337e437cc7d8fdd32beb937242e22eb3",
    "framework_patched_oneui8.jar": "2c0255146b3e2b0268977050674dcf6d0971338e2dd1af247d8048d7297e97cc",
    "framework_patched_oneui85.jar": "c8119c470da8a83677e9b8d2af09c809852bf37735e5ba752c6a833438f7142d",
}
NEW_JARS = {}
for name, old in OLD_JARS.items():
    src = os.path.join(ROOT, "work", "oneui95", "patched", old + ".jar")
    b = open(src, "rb").read()
    ns = sha_bytes(b)
    assert ns != old
    NEW_JARS[name] = (ns, b)
    print(name, old[:12], "->", ns[:12], len(b))

OLD_GUARDS = "c26bdde2e88c00a82aa5fe6f6606c499954923517e8a9ce4a32a925e6b329f27"
OLD_SET = "83f0ab0fe9d50168fe00a8baa7de829db64b8c4dbb8161e5fe415360d140070d"

for rel in ["assets/oneos/files/index.txt", "assets/oneos/sets/oneui95-a16.sha256",
            "smali_classes7/com/fahadali/oneos/BuildConfig.smali"]:
    backup(rel)

# guards
gp = os.path.join(ROOT, "work", "oneui95", "set", "guards.txt")
g = open(gp, "rb").read()
assert sha_bytes(g) == OLD_GUARDS, sha_bytes(g)
for name, old in OLD_JARS.items():
    assert g.count(old.encode()) == 1, (name, g.count(old.encode()))
    g = g.replace(old.encode(), NEW_JARS[name][0].encode())
NEW_GUARDS = sha_bytes(g)
open(os.path.join(DEC, "assets", "oneos", "files", NEW_GUARDS), "wb").write(g)
print("guards.txt", OLD_GUARDS[:12], "->", NEW_GUARDS[:12], len(g))

# blobs + index
idx_path = os.path.join(DEC, "assets", "oneos", "files", "index.txt")
idx = rd(idx_path)
assert idx.endswith("\n")
add = [(NEW_GUARDS, len(g))] + [(NEW_JARS[n][0], len(NEW_JARS[n][1])) for n in OLD_JARS]
for s, n in add:
    assert s not in idx, s
    idx += "%s %d\n" % (s, n)
wr(idx_path, idx)
open(os.path.join(DEC, "assets", "oneos", "files", NEW_GUARDS), "wb").write(g)
for n in OLD_JARS:
    s, b = NEW_JARS[n]
    open(os.path.join(DEC, "assets", "oneos", "files", s), "wb").write(b)
print("index.txt +%d" % len(add))

# manifest
mp = os.path.join(DEC, "assets", "oneos", "sets", "oneui95-a16.sha256")
assert sha(mp) == OLD_SET, sha(mp)
m = rd(mp)
rows = []
seen = set()
repl = {n: NEW_JARS[n][0] for n in OLD_JARS}
repl["guards.txt"] = NEW_GUARDS
for ln in m.split("\n"):
    if not ln.strip(): continue
    h, n = ln.split("  ")
    if n in repl:
        assert h == (OLD_JARS[n] if n in OLD_JARS else OLD_GUARDS), (n, h)
        h = repl[n]; seen.add(n)
    rows.append((n, h))
assert seen == set(repl), seen
assert len(rows) == 63, len(rows)
wr(mp, "\n".join("%s  %s" % (h, n) for n, h in rows) + "\n")
NEW_SET = sha(mp)
print("oneui95-a16.sha256", OLD_SET[:12], "->", NEW_SET)

# BuildConfig
bc = os.path.join(DEC, "smali_classes7", "com", "fahadali", "oneos", "BuildConfig.smali")
s = rd(bc)
oldf = 'SET_ONEUI95_A16_SHA256:Ljava/lang/String; = "%s"' % OLD_SET
assert s.count(oldf) == 1
s = s.replace(oldf, 'SET_ONEUI95_A16_SHA256:Ljava/lang/String; = "%s"' % NEW_SET)
wr(bc, s)
print("SUMMARY")
print("NEW_SET", NEW_SET)
print("NEW_GUARDS", NEW_GUARDS)
for n in OLD_JARS: print(n, NEW_JARS[n][0], len(NEW_JARS[n][1]))

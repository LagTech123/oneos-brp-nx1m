import hashlib, os
P = 'work/decoded-0.5.64/smali_classes3/com/fahadali/oneos/core/model/PackageSets.smali'
b = open(P, 'rb').read()
assert b'OneOSNavBar.apk' not in b
anchor = (
    b'    .line 1233\n'
    b'    new-instance v0, Lcom/fahadali/oneos/core/model/PackageFile;\n'
    b'\n'
    b'    const-string v1, "libgui_patched.so"\n'
    b'\n'
    b'    sget-object v2, Lcom/fahadali/oneos/core/model/FileRole;->GUARD_LIBRARY:Lcom/fahadali/oneos/core/model/FileRole;\n'
    b'\n'
    b'    invoke-direct {v0, v1, v2}, Lcom/fahadali/oneos/core/model/PackageFile;-><init>(Ljava/lang/String;Lcom/fahadali/oneos/core/model/FileRole;)V\n'
    b'\n'
    b'    .line 1228\n'
    b'    invoke-static {p0, v0}, Lkotlin/collections/CollectionsKt;->plus(Ljava/util/Collection;Ljava/lang/Object;)Ljava/util/List;\n'
    b'\n'
    b'    move-result-object v7\n'
)
assert b.count(anchor) == 1, b.count(anchor)
new = (
    b'    .line 1233\n'
    b'    new-instance v0, Lcom/fahadali/oneos/core/model/PackageFile;\n'
    b'\n'
    b'    const-string v1, "libgui_patched.so"\n'
    b'\n'
    b'    sget-object v2, Lcom/fahadali/oneos/core/model/FileRole;->GUARD_LIBRARY:Lcom/fahadali/oneos/core/model/FileRole;\n'
    b'\n'
    b'    invoke-direct {v0, v1, v2}, Lcom/fahadali/oneos/core/model/PackageFile;-><init>(Ljava/lang/String;Lcom/fahadali/oneos/core/model/FileRole;)V\n'
    b'\n'
    b'    .line 1228\n'
    b'    invoke-static {p0, v0}, Lkotlin/collections/CollectionsKt;->plus(Ljava/util/Collection;Ljava/lang/Object;)Ljava/util/List;\n'
    b'\n'
    b'    move-result-object p0\n'
    b'\n'
    b'    check-cast p0, Ljava/util/Collection;\n'
    b'\n'
    b'    .line 1234\n'
    b'    new-instance v0, Lcom/fahadali/oneos/core/model/PackageFile;\n'
    b'\n'
    b'    const-string v1, "OneOSNavBar.apk"\n'
    b'\n'
    b'    sget-object v2, Lcom/fahadali/oneos/core/model/FileRole;->RRO:Lcom/fahadali/oneos/core/model/FileRole;\n'
    b'\n'
    b'    invoke-direct {v0, v1, v2}, Lcom/fahadali/oneos/core/model/PackageFile;-><init>(Ljava/lang/String;Lcom/fahadali/oneos/core/model/FileRole;)V\n'
    b'\n'
    b'    .line 1228\n'
    b'    invoke-static {p0, v0}, Lkotlin/collections/CollectionsKt;->plus(Ljava/util/Collection;Ljava/lang/Object;)Ljava/util/List;\n'
    b'\n'
    b'    move-result-object v7\n'
)
b2 = b.replace(anchor, new)
open(P, 'wb').write(b2)
print('PackageSets.smali updated:', len(b), '->', len(b2), 'sha', hashlib.sha256(b2).hexdigest()[:16])

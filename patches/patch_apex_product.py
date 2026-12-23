import sys, os, re, glob

root = sys.argv[1]
found = None
for d in glob.glob(os.path.join(root, 'smali*')):
    f = os.path.join(d, 'com', 'android', 'server', 'pm', 'ApexManager$ActiveApexInfo.smali')
    if os.path.isfile(f):
        found = f
        break
assert found, 'ActiveApexInfo.smali not found'
s = open(found, 'r', newline='').read()
old = """    new-instance v3, Ljava/io/File;

    iget-object v0, p1, Landroid/apex/ApexInfo;->preinstalledModulePath:Ljava/lang/String;

    invoke-direct {v3, v0}, Ljava/io/File;-><init>(Ljava/lang/String;)V"""
new = """    iget-object v0, p1, Landroid/apex/ApexInfo;->preinstalledModulePath:Ljava/lang/String;

    const-string v3, "/product/"

    invoke-virtual {v0, v3}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v3

    if-eqz v3, :cond_oneos_product

    new-instance v3, Ljava/lang/StringBuilder;

    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V

    const-string v4, "/system"

    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v3, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    :cond_oneos_product
    new-instance v3, Ljava/io/File;

    invoke-direct {v3, v0}, Ljava/io/File;-><init>(Ljava/lang/String;)V"""
assert s.count(old) == 1, s.count(old)
s2 = s.replace(old, new)
open(found, 'w', newline='\n').write(s2)
print('patched', found)

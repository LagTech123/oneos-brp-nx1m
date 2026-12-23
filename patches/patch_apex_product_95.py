import sys, os, glob

root = sys.argv[1]
found = None
for d in glob.glob(os.path.join(root, 'smali*')):
    f = os.path.join(d, 'com', 'android', 'server', 'pm', 'ApexManager$ActiveApexInfo.smali')
    if os.path.isfile(f):
        found = f
        break
assert found, 'ActiveApexInfo.smali not found'
s = open(found, 'r', newline='').read()
old = """    new-instance v2, Ljava/io/File;

    iget-object v3, p1, Landroid/apex/ApexInfo;->preinstalledModulePath:Ljava/lang/String;

    invoke-direct {v2, v3}, Ljava/io/File;-><init>(Ljava/lang/String;)V"""
new = """    iget-object v3, p1, Landroid/apex/ApexInfo;->preinstalledModulePath:Ljava/lang/String;

    const-string v4, "/product/"

    invoke-virtual {v3, v4}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v4

    if-eqz v4, :cond_oneos_product

    new-instance v4, Ljava/lang/StringBuilder;

    invoke-direct {v4}, Ljava/lang/StringBuilder;-><init>()V

    const-string v5, "/system"

    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v4, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v4}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    :cond_oneos_product
    new-instance v2, Ljava/io/File;

    invoke-direct {v2, v3}, Ljava/io/File;-><init>(Ljava/lang/String;)V"""
if s.count(old) != 1:
    print('PATTERN COUNT', s.count(old)); sys.exit(1)
s2 = s.replace(old, new)
open(found, 'w', newline='\n').write(s2)
print('patched', found)

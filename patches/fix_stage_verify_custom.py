import io

p = r"C:\Users\user\OneOS-BRP-NX1M\work\decoded-0.5.64\smali_classes2\com\fahadali\oneos\core\root\StageStatus.smali"
s = io.open(p, "r", encoding="utf-8", newline="").read()

base_call = "    invoke-static {%s}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;\n"  # placeholder

old1 = ("    :cond_4\r\n"
        "    invoke-virtual {v6}, Lcom/fahadali/oneos/core/model/ImageRef;->getId()Ljava/lang/String;\r\n\r\n"
        "    move-result-object v3\r\n\r\n"
        "    invoke-virtual {v1, v3}, Lcom/fahadali/oneos/core/model/PhoneProfile;->choice(Ljava/lang/String;)Lcom/fahadali/oneos/core/model/ImageChoice;\r\n")
new1 = ("    :cond_4\r\n"
        "    invoke-virtual {v6}, Lcom/fahadali/oneos/core/model/ImageRef;->getId()Ljava/lang/String;\r\n\r\n"
        "    move-result-object v3\r\n\r\n"
        "    invoke-static {v3}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;\r\n\r\n"
        "    move-result-object v3\r\n\r\n"
        "    invoke-virtual {v1, v3}, Lcom/fahadali/oneos/core/model/PhoneProfile;->choice(Ljava/lang/String;)Lcom/fahadali/oneos/core/model/ImageChoice;\r\n")
print("old1", s.count(old1))
assert s.count(old1) == 1
s = s.replace(old1, new1)

old2 = ("    invoke-virtual {v9}, Lcom/fahadali/oneos/core/model/PackageSet;->getImageId()Ljava/lang/String;\r\n\r\n"
        "    move-result-object v3\r\n\r\n"
        "    invoke-virtual {v6}, Lcom/fahadali/oneos/core/model/ImageRef;->getId()Ljava/lang/String;\r\n\r\n"
        "    move-result-object v4\r\n\r\n"
        "    invoke-static {v3, v4}, Lkotlin/jvm/internal/Intrinsics;->areEqual(Ljava/lang/Object;Ljava/lang/Object;)Z\r\n")
new2 = ("    invoke-virtual {v9}, Lcom/fahadali/oneos/core/model/PackageSet;->getImageId()Ljava/lang/String;\r\n\r\n"
        "    move-result-object v3\r\n\r\n"
        "    invoke-virtual {v6}, Lcom/fahadali/oneos/core/model/ImageRef;->getId()Ljava/lang/String;\r\n\r\n"
        "    move-result-object v4\r\n\r\n"
        "    invoke-static {v4}, Lcom/fahadali/oneos/core/model/Images;->baseOrSelf(Ljava/lang/String;)Ljava/lang/String;\r\n\r\n"
        "    move-result-object v4\r\n\r\n"
        "    invoke-static {v3, v4}, Lkotlin/jvm/internal/Intrinsics;->areEqual(Ljava/lang/Object;Ljava/lang/Object;)Z\r\n")
print("old2", s.count(old2))
assert s.count(old2) == 1
s = s.replace(old2, new2)

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("StageStatus.verify patched")

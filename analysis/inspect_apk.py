import sys, hashlib, logging
logging.getLogger("androguard").setLevel(logging.ERROR)
from androguard.core.apk import APK

path = sys.argv[1]
a = APK(path)
print("FILE:", path)
print("SHA256:", hashlib.sha256(open(path, "rb").read()).hexdigest())
print("PACKAGE:", a.get_package())
print("VERSION:", a.get_androidversion_name(), a.get_androidversion_code())
print("MIN/TARGET SDK:", a.get_min_sdk_version(), a.get_target_sdk_version())
print("--- SIGNER ---")
for c in a.get_certificates():
    print("subject :", c.subject)
    print("issuer  :", c.issuer)
    print("sha1    :", c.sha1_fingerprint)
    print("valid   :", c.not_valid_before, "->", c.not_valid_after)
print("--- DECLARED PERMISSIONS (custom) ---")
for p in a.get_declared_permissions():
    print(" ", p)
print("--- USED PERMISSIONS ---")
for p in sorted(a.get_permissions()):
    print(" ", p)

# -*- coding: utf-8 -*-
import zipfile
import UnityPy

z = zipfile.ZipFile(r"mod_build\orig\base.apk")
# Check AnimatorController e94ba2f86cb459b4c8a8e592191d86e9
env = UnityPy.load(z.read("assets/bin/Data/e94ba2f86cb459b4c8a8e592191d86e9"))
print("=== AnimatorController objects ===")
for o in env.objects:
    print(" ", o.path_id, o.type.name)
ac = [o for o in env.objects if o.type.name == "AnimatorController"][0].read_typetree()
tos = ac["m_TOS"]
print("m_TOS entries:", len(tos))
for h, name in tos:
    if any(k in name.lower() for k in ("scar", "ks23", "m249", "srsa", "reload", "fire", "cock")):
        print(f"  0x{h:08x}: {name!r}")
# Also show animation clip names & state names!
print("AnimationClips:", len(ac["m_AnimationClips"]))
print("Controller params:", [(p["m_Name"], p["m_Type"]) for p in ac["m_Controller"]["m_Values"]["data"]["m_ValueArray"] if "m_Name" in p] if "m_ValueArray" in str(ac.keys()) else "check")
# Check string hashes directly
import zlib
for s in ("reloadSCARH", "ReloadSCARH", "reloadKS23", "ReloadKS23", "reloadM249", "ReloadM249", "reloadSRSA2", "ReloadSRSA2", "reloadTacVortex", "ReloadTacVortex"):
    hits = [n for h, n in tos if n.lower() == s.lower()]
    if hits:
        print("  EXACT MATCH:", s, "->", hits)
print("Sample m_TOS:", tos[:15])

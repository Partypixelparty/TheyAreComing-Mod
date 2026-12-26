# -*- coding: utf-8 -*-
import zipfile
import UnityPy

APK = r"mod_build\orig\base.apk"
z = zipfile.ZipFile(APK)
ggm = z.read("assets/bin/Data/globalgamemanagers")
env = UnityPy.load(ggm)
f = list(env.files.values())[0]
print("Unity version:", f.unity_version)
print("Externals count:", len(f.externals))
rm = [o for o in env.objects if o.type.name == "ResourceManager"][0].read_typetree()
print("Container entries:", len(rm["m_Container"]))
print("DependentAssets entries:", len(rm["m_DependentAssets"]))

targets = {
    "items/roadblock", "items/roadblock2", "items/turret", "items/spikebarrier",
    "items/scarh", "items/scarhu", "items/ks23", "items/srsa2", "items/srsa2u",
    "items/m249", "items/aa12", "items/proximitymine", "items/claymoremine",
    "items/benellim4", "items/aug", "items/p90", "items/rpg7", "items/m32",
    "items/flamethrower2", "items/lasergun", "items/animaltrap", "items/vss",
}
print("\n=== Target base items ===")
for k, v in rm["m_Container"]:
    if k in targets:
        fid = v["m_FileID"]
        pid = v["m_PathID"]
        path = f.externals[fid - 1].path if fid > 0 else "(self)"
        print(f"  {k:22s} fid={fid:3d} pid={pid:3d} file={path}")
        try:
            raw = z.read(f"assets/bin/Data/{path}")
            print(f"      size={len(raw)} bytes")
        except Exception as e:
            print(f"      err={e}")

print("\n=== Checking sample item asset (items/turret) ===")
for k, v in rm["m_Container"]:
    if k == "items/turret":
        path = f.externals[v["m_FileID"] - 1].path
        raw = z.read(f"assets/bin/Data/{path}")
        sub = UnityPy.load(raw)
        sf = list(sub.files.values())[0]
        print("  externals:", [(i+1, e.path) for i, e in enumerate(sf.externals)])
        print("  objects:", [(o.path_id, o.type.name) for o in sub.objects])

# -*- coding: utf-8 -*-
import struct, zipfile
import UnityPy

APK = r"mod_build\orig\base.apk"
z = zipfile.ZipFile(APK)
ggm = z.read("assets/bin/Data/globalgamemanagers")
env = UnityPy.load(ggm)
f = list(env.files.values())[0]
rm = [o for o in env.objects if o.type.name == "ResourceManager"][0].read_typetree()

# Check Weapon, Tool, Turret MonoScript pathIDs in globalgamemanagers.assets
# Actually just find each prefab from item's externals[2] (index 2 = 3rd external)
def inspect_prefab(item_key):
    for k, v in rm["m_Container"]:
        if k != item_key:
            continue
        ipath = f.externals[v["m_FileID"] - 1].path
        isub = UnityPy.load(z.read(f"assets/bin/Data/{ipath}"))
        isf = list(isub.files.values())[0]
        ppath = isf.externals[2].path
        praw = z.read(f"assets/bin/Data/{ppath}")
        psub = UnityPy.load(praw)
        psf = list(psub.files.values())[0]
        print(f"\n=== {item_key} -> prefab {ppath} ({len(praw)} B) ===")
        for o in psub.objects:
            if o.type.name == "GameObject":
                tt = o.read_typetree()
                if o.path_id == 1:
                    print(f"  ROOT GO pid=1 name={tt['m_Name']!r} layer={tt['m_Layer']}")
            elif o.type.name == "MonoBehaviour":
                rd = o.get_raw_data()
                script_pid = struct.unpack_from("<q", rd, 20)[0]
                mname_len = struct.unpack_from("<i", rd, 28)[0]
                print(f"  MB pid={o.path_id:2d} script_pid={script_pid:4d} len={len(rd):4d} mname_len={mname_len}")
            elif o.type.name == "SpriteRenderer":
                tt = o.read_typetree()
                print(f"  SR pid={o.path_id:2d} color={tt['m_Color']}")

for name in ("items/scarh", "items/ks23", "items/m249", "items/srsa2", "items/roadblock2", "items/turret"):
    inspect_prefab(name)

# Verify exact field offsets inside Weapon MB (using scarh)
for k, v in rm["m_Container"]:
    if k == "items/scarh":
        ipath = f.externals[v["m_FileID"] - 1].path
        isf = list(UnityPy.load(z.read(f"assets/bin/Data/{ipath}")).files.values())[0]
        ppath = isf.externals[2].path
        psub = UnityPy.load(z.read(f"assets/bin/Data/{ppath}"))
        for o in psub.objects:
            if o.type.name == "MonoBehaviour":
                rd = o.get_raw_data()
                if len(rd) > 200:
                    print(f"\nSCARH Weapon MB hex (first 260 B, pid={o.path_id}):")
                    # Find floats near offset 160..240 that look like Weapon stats (damage, recoil, shake, capacity, reload, rpm, pen, stopping, burst, range)
                    for off in range(0, min(len(rd) - 4, 340), 4):
                        fv = struct.unpack_from("<f", rd, off)[0]
                        iv = struct.unpack_from("<i", rd, off)[0]
                        if (0.01 < abs(fv) < 5000.0 and fv == fv) or (0 < iv < 2000):
                            print(f"  +{off:3d} (0x{off:03x}): i32={iv:6d}  f32={fv:10.3f}  hex={rd[off:off+4].hex()}")
        break

# -*- coding: utf-8 -*-
import struct, zipfile
import UnityPy

APK = r"mod_build\orig\base.apk"
z = zipfile.ZipFile(APK)
ggm = z.read("assets/bin/Data/globalgamemanagers")
env = UnityPy.load(ggm)
f = list(env.files.values())[0]
rm = [o for o in env.objects if o.type.name == "ResourceManager"][0].read_typetree()

def inspect_item(item_key):
    for k, v in rm["m_Container"]:
        if k == item_key:
            path = f.externals[v["m_FileID"] - 1].path
            raw = z.read(f"assets/bin/Data/{path}")
            sub = UnityPy.load(raw)
            sf = list(sub.files.values())[0]
            print(f"\n=== {item_key} ({path}, {len(raw)} B) ===")
            print("  has_typetree:", getattr(sf, "enable_type_tree", getattr(sf.header, "enable_type_tree", "?")))
            print("  externals:", [(i+1, e.path) for i, e in enumerate(sf.externals)])
            for o in sub.objects:
                if o.type.name == "MonoBehaviour":
                    rd = o.get_raw_data()
                    print(f"  MB pid={o.path_id} len={len(rd)}: {rd[:80].hex()}")
                    print(f"     ascii={''.join(chr(b) if 32<=b<127 else '.' for b in rd)}")
                elif o.type.name == "GameObject":
                    tt = o.read_typetree()
                    print(f"  GO pid={o.path_id} name={tt['m_Name']!r} comps={len(tt['m_Component'])}")
                elif o.type.name == "SpriteRenderer":
                    tt = o.read_typetree()
                    print(f"  SR pid={o.path_id} sprite={tt['m_Sprite']} color={tt['m_Color']}")
            # Check prefab external if present
            if len(sf.externals) >= 2:
                ppath = sf.externals[1].path
                try:
                    praw = z.read(f"assets/bin/Data/{ppath}")
                    psub = UnityPy.load(praw)
                    psf = list(psub.files.values())[0]
                    print(f"  PREFAB {ppath} ({len(praw)} B), exts={len(psf.externals)}")
                    for po in psub.objects:
                        if po.type.name == "MonoBehaviour":
                            prd = po.get_raw_data()
                            print(f"    PMB pid={po.path_id} len={len(prd)}")
                        elif po.type.name == "SpriteRenderer":
                            ptt = po.read_typetree()
                            print(f"    PSR pid={po.path_id} sprite={ptt['m_Sprite']} color={ptt['m_Color']}")
                except Exception as e:
                    print("  prefab err:", e)

for name in ("items/roadblock2", "items/turret", "items/scarh", "items/ks23", "items/m249", "items/srsa2"):
    inspect_item(name)

# Also check if ResourceManager has an entry in m_DependentAssets for items/roadblock2
print("\n=== DependentAssets sample ===")
print(rm["m_DependentAssets"][:3])

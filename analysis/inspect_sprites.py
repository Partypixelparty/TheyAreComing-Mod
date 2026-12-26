# -*- coding: utf-8 -*-
import os, zipfile
import UnityPy

APK = r"mod_build\orig\base.apk"
z = zipfile.ZipFile(APK)
ggm = UnityPy.load(z.read("assets/bin/Data/globalgamemanagers"))
ggm_sf = list(ggm.files.values())[0]
rm = [o for o in ggm.objects if o.type.name == "ResourceManager"][0].read_typetree()
cmap = dict(rm["m_Container"])

OUT = r"analysis\orig_sprites"
os.makedirs(OUT, exist_ok=True)

def dump_sprites(item_key):
    e = cmap[item_key]
    ipath = ggm_sf.externals[e["m_FileID"] - 1].path
    ienv = UnityPy.load(z.read(f"assets/bin/Data/{ipath}"))
    isf = list(ienv.files.values())[0]
    atlas_path = isf.externals[1].path
    aenv = UnityPy.load(z.read(f"assets/bin/Data/{atlas_path}"))
    objs = {o.path_id: o for o in aenv.objects}
    tex_objs = [o for o in aenv.objects if o.type.name == "Texture2D"]
    print(f"\n=== {item_key} (atlas={atlas_path}, textures={len(tex_objs)}) ===")
    for t in tex_objs[:1]:
        tt = t.read_typetree()
        print(f"  TEX pid={t.path_id} name={tt['m_Name']!r} {tt['m_Width']}x{tt['m_Height']} fmt={tt['m_TextureFormat']} mips={tt['m_MipCount']} filter={tt['m_TextureSettings']['m_FilterMode']}")
    for o in ienv.objects:
        if o.type.name == "SpriteRenderer":
            stt = o.read_typetree()
            spid = stt["m_Sprite"]["m_PathID"]
            sfid = stt["m_Sprite"]["m_FileID"]
            if sfid == 2 and spid in objs:
                so = objs[spid]
                sp = so.read()
                st = so.read_typetree()
                r = st["m_Rect"]
                piv = st["m_Pivot"]
                ppu = st["m_PixelsToUnits"]
                print(f"  SR pid={o.path_id} -> Sprite pid={spid} name={st['m_Name']!r} rect=({r['x']:.0f},{r['y']:.0f},{r['width']:.0f},{r['height']:.0f}) ppu={ppu} pivot=({piv['x']:.2f},{piv['y']:.2f}) off={st['m_Offset']} tex={st['m_RD']['texture']}")
                try:
                    img = sp.image
                    fn = os.path.join(OUT, f"{item_key.replace('/', '_')}_pid{spid}_{st['m_Name']}.png")
                    img.save(fn)
                    print(f"     saved {img.size} -> {fn}")
                except Exception as ex:
                    print("     save err:", ex)

for k in ("items/scarh", "items/ks23", "items/m249", "items/srsa2", "items/roadblock2", "items/turret"):
    dump_sprites(k)

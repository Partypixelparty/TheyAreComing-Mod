# -*- coding: utf-8 -*-
import os, zipfile
import UnityPy
from PIL import Image, ImageDraw

z = zipfile.ZipFile(r"mod_build\orig\base.apk")
ggm = UnityPy.load(z.read("assets/bin/Data/globalgamemanagers"))
sf = list(ggm.files.values())[0]
rm = [o for o in ggm.objects if o.type.name == "ResourceManager"][0].read_typetree()
cmap = dict(rm["m_Container"])

# 1. Dump top real weapon sprites for style reference
atlas = UnityPy.load(z.read("assets/bin/Data/f82e09f3a5d69a74482c7ada06376c72"))
aobjs = {o.path_id: o for o in atlas.objects}
sp_names = [
    "WeaponSCARHU", "WeaponAUG", "WeaponP90", "WeaponBarrettM107",
    "WeaponBenelliM4b", "WeaponM240L", "WeaponLasergun", "WeaponVSS",
    "WeaponSRSA2U", "WeaponM4", "WeaponAKM", "WeaponAA12",
]
items = []
for o in atlas.objects:
    if o.type.name == "Sprite":
        tt = o.read_typetree()
        if tt["m_Name"] in sp_names:
            im = o.read().image.convert("RGBA")
            items.append((tt["m_Name"], im, tt["m_Rect"]))
items.sort(key=lambda x: x[0])

scale = 6
sheet_h = sum(max(im.height * scale, 30) + 22 for _, im, _ in items) + 20
sheet = Image.new("RGBA", (420, sheet_h), (34, 40, 50, 255))
dr = ImageDraw.Draw(sheet)
y = 10
for nm, im, r in items:
    dr.text((12, y), f"{nm} ({im.width}x{im.height})", fill=(220, 230, 240, 255))
    y += 14
    zi = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    sheet.alpha_composite(zi, (12, y))
    y += max(zi.height, 30) + 8
out_p = os.path.join(ROOT, "analysis", "orig_sprites", "vanilla_weapons_style.png")
sheet.save(out_p)
print("Saved style ref:", out_p)

# 2. Inspect Sprite m_RD structure for WeaponSCARH (pid=66)
tt66 = aobjs[66].read_typetree()
print("\nWeaponSCARH Sprite keys:", list(tt66.keys()))
print("m_Rect:", tt66["m_Rect"])
print("m_Offset:", tt66["m_Offset"])
print("m_PixelsToUnits:", tt66["m_PixelsToUnits"])
print("m_Pivot:", tt66["m_Pivot"])
rd = tt66["m_RD"]
print("m_RD textureRect:", rd["textureRect"])
print("m_RD textureRectOffset:", rd["textureRectOffset"])
print("m_RD atlasRectOffset:", rd["atlasRectOffset"])
print("m_RD uvTransform:", rd["uvTransform"])
print("m_RD downscaleMultiplier:", rd["downscaleMultiplier"])

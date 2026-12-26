# -*- coding: utf-8 -*-
import os, zipfile
import UnityPy
from PIL import Image, ImageDraw

APK = r"mod_build\orig\base.apk"
z = zipfile.ZipFile(APK)
ggm = UnityPy.load(z.read("assets/bin/Data/globalgamemanagers"))
ggm_sf = list(ggm.files.values())[0]
rm = [o for o in ggm.objects if o.type.name == "ResourceManager"][0].read_typetree()
cmap = dict(rm["m_Container"])

# Inspect prefab SpriteRenderers
for key in ("items/scarh", "items/ks23", "items/m249", "items/srsa2", "items/roadblock2", "items/turret"):
    e = cmap[key]
    ipath = ggm_sf.externals[e["m_FileID"] - 1].path
    ienv = UnityPy.load(z.read(f"assets/bin/Data/{ipath}"))
    isf = list(ienv.files.values())[0]
    atlas_path = isf.externals[1].path
    ppath = isf.externals[2].path
    aenv = UnityPy.load(z.read(f"assets/bin/Data/{atlas_path}"))
    aobjs = {o.path_id: o for o in aenv.objects}
    penv = UnityPy.load(z.read(f"assets/bin/Data/{ppath}"))
    pobjs = {o.path_id: o for o in penv.objects}
    print(f"\n=== PREFAB {key} ({ppath}) ===")
    for o in penv.objects:
        if o.type.name == "SpriteRenderer":
            st = o.read_typetree()
            go = pobjs[st["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
            sfid, spid = st["m_Sprite"]["m_FileID"], st["m_Sprite"]["m_PathID"]
            sname = "?"
            if sfid == 2 and spid in aobjs:
                sname = aobjs[spid].read_typetree()["m_Name"]
            print(f"  SR pid={o.path_id:2d} GO={go!r:20s} fid={sfid} pid={spid:3d} sprite={sname!r}")

# Build zoomed-in contact sheet of original sprites (10x nearest-neighbor)
src_dir = r"analysis\orig_sprites"
files = sorted(f for f in os.listdir(src_dir) if f.endswith(".png"))
scale = 10
pad = 12
row_h = 34 * scale // 10 + 36
# Better: calculate exact height per sprite
sheet_w = 520
y = 12
rows = []
for fn in files:
    im = Image.open(os.path.join(src_dir, fn)).convert("RGBA")
    rows.append((fn, im, max(im.height * scale, 40)))
sheet_h = sum(r[2] + 28 for r in rows) + 20
sheet = Image.new("RGBA", (sheet_w, sheet_h), (38, 44, 54, 255))
draw = ImageDraw.Draw(sheet)
for fn, im, rh in rows:
    draw.text((12, y), f"{fn} ({im.width}x{im.height})", fill=(230, 236, 244, 255))
    y += 16
    zi = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    # Checkerboard bg
    for cy in range(0, zi.height, 10):
        for cx in range(0, zi.width, 10):
            col = (58, 66, 78, 255) if ((cx // 10 + cy // 10) % 2 == 0) else (46, 52, 62, 255)
            draw.rectangle([12 + cx, y + cy, 12 + cx + 9, y + cy + 9], fill=col)
    sheet.alpha_composite(zi, (12, y))
    y += rh + 12

out_png = os.path.join(ROOT, "analysis", "orig_sprites", "orig_sprites_ref.png")
sheet.save(out_png)
print("\nSaved ref sheet:", out_png)

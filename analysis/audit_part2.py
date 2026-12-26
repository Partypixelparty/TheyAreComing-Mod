# -*- coding: utf-8 -*-
"""Part 2 deep audit: Item::get_Title/get_Description, Weapon::Reload/TakeMagazion/MagazineChanged/SendDamage,
custom weapon child transforms (muzzle/hands/mag) vs custom sprite bounds, and patches 0..39 check."""
import json
import os
import re
import struct
import zipfile
import UnityPy
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO_PATH = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
BASE_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
CUSTOM_DATA = os.path.join(ROOT, "mod_build", "custom_assets", "assets", "bin", "Data")
SPRITE_DIR = os.path.join(ROOT, "mod_build", "custom_sprites")
DUMP = os.path.join(ROOT, "analysis", "Il2CppDumper", "dump.cs")

so = open(SO_PATH, "rb").read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

def dis(va_start, n):
    out = []
    for i in range(n):
        va = va_start + i * 4
        w = struct.unpack_from("<I", so, va - 0x4000)[0]
        ins = next(md.disasm(struct.pack("<I", w), va), None)
        s = f"{ins.mnemonic:8s} {ins.op_str}" if ins else f"{w:#010x}"
        out.append(f"  {va:08x}: {w:08x}  {s}")
        if ins and ins.mnemonic == "ret" and i > 4:
            break
    return "\n".join(out)

# Find RVAs from dump.cs for Item.get_Title, Item.get_Description, Weapon.Reload, Weapon.TakeMagazion, Weapon.MagazineChanged, Weapon.SendDamage, PlayerBody.Hurt/Player.Hurt
dump_txt = open(DUMP, encoding="utf-8", errors="ignore").read()
for pat in (
    r"RVA: (0x[0-9A-Fa-f]+) Offset: [^\n]+\n\tpublic string get_Title\(\)",
    r"RVA: (0x[0-9A-Fa-f]+) Offset: [^\n]+\n\tpublic string get_Description\(\)",
    r"RVA: (0x[0-9A-Fa-f]+) Offset: [^\n]+\n\tpublic void TakeMagazion",
    r"RVA: (0x[0-9A-Fa-f]+) Offset: [^\n]+\n\tpublic void MagazineChanged",
    r"RVA: (0x[0-9A-Fa-f]+) Offset: [^\n]+\n\tpublic void StopAnimator",
    r"RVA: (0x[0-9A-Fa-f]+) Offset: [^\n]+\n\tpublic void SendDamage",
    r"RVA: (0x[0-9A-Fa-f]+) Offset: [^\n]+\n\tpublic void Cocked",
):
    m = re.search(pat, dump_txt)
    print("RVA match:", pat.split("\\n\\t")[1], "->", m.group(1) if m else "NOT FOUND")

print("\n=== Item::get_Title (0x10BCB50) ===")
print(dis(0x010BCB50, 55))

m_desc = re.search(r"RVA: (0x[0-9A-Fa-f]+) Offset: [^\n]+\n\tpublic string get_Description\(\)", dump_txt)
if m_desc:
    va_d = int(m_desc.group(1), 16)
    print(f"\n=== Item::get_Description ({va_d:#x}) ===")
    print(dis(va_d, 55))

print("\n=== Weapon::Reload tail (0x10D5E34..0x10D60E0) ===")
print(dis(0x010D5E34, 175))

print("\n=== Weapon::TakeMagazion (0x10E781C) ===")
print(dis(0x010E781C, 90))

print("\n=== Weapon::MagazineChanged (0x10E79CC) ===")
print(dis(0x010E79CC, 70))

print("\n=== Weapon::SendDamage (0x10E8440..0x10E8700) ===")
print(dis(0x010E8440, 176))

print("\n=== CUSTOM WEAPON SPRITE FILL / BOUNDING BOX CHECK vs ORIGINAL ===")
z = zipfile.ZipFile(BASE_APK)
orig_env = UnityPy.load(z.read("assets/bin/Data/f82e09f3a5d69a74482c7ada06376c72"))
orig_sp = {o.path_id: o.read().image.convert("RGBA") for o in orig_env.objects if o.type.name == "Sprite"}

from gen_custom_items import ATLAS_SPRITES
for pid, png in ATLAS_SPRITES.items():
    oimg = orig_sp[pid]
    cimg = Image.open(os.path.join(SPRITE_DIR, png)).convert("RGBA")
    obbox = oimg.getbbox()
    cbbox = cimg.getbbox()
    print(f"  pid={pid:3d} {png:22s}: orig={oimg.size} bbox={obbox} | cust={cimg.size} bbox={cbbox}")

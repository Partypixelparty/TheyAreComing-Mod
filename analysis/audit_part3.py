# -*- coding: utf-8 -*-
"""Part 3 audit: Item.get_Description, CampaignPrepare.AddItemPic, Weapon.MagazineChanged/Cocked/StopAnimator,
custom weapon prefab hierarchy & handler positions, and remaining patches 0..39."""
import json
import os
import re
import struct
import zipfile
import UnityPy
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO_PATH = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
CUSTOM_DATA = os.path.join(ROOT, "mod_build", "custom_assets", "assets", "bin", "Data")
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
        if ins and ins.mnemonic == "ret" and i > 3:
            break
    return "\n".join(out)

dump_txt = open(DUMP, encoding="utf-8", errors="ignore").read()
item_blk = dump_txt.split("public class Item : MonoBehaviour // TypeDefIndex: 6728")[1].split("public class KeyboardHandler")[0]
print("=== Item methods in dump.cs ===")
print(item_blk)

for m in re.finditer(r"RVA:\s*(0x[0-9A-Fa-f]+)[^\n]*\n\tpublic string get_(\w+)\(\)", item_blk):
    va = int(m.group(1), 16)
    print(f"\n--- Item::get_{m.group(2)} ({va:#x}) ---")
    print(dis(va, 50))

print("\n--- CampaignPrepare::AddItemPic (0x10BC95C) ---")
print(dis(0x010BC95C, 80))

print("\n--- Weapon::MagazineChanged tail (0x10E7A30) ---")
print(dis(0x010E7A30, 65))

print("\n--- Weapon::Cocked (0x10E7B18) ---")
print(dis(0x010E7B18, 25))

print("\n--- Weapon::StopAnimator (0x10E8DD0) ---")
print(dis(0x010E8DD0, 25))

print("\n=== CHECK CUSTOM PREFAB WEAPON MB FIELDS & AUDIO REFERENCES ===")
manifest = json.load(open(os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json"), encoding="utf-8"))
for m in manifest:
    pe = UnityPy.load(open(os.path.join(CUSTOM_DATA, m["prefab_file"]), "rb").read())
    psf = list(pe.files.values())[0]
    pobjs = {o.path_id: o for o in pe.objects}
    exts = [e.path for e in psf.externals]
    for o in pe.objects:
        if o.type.name == "MonoBehaviour":
            rd = o.get_raw_data()
            if struct.unpack_from("<q", rd, 20)[0] == 1118:
                # Parse key PPtrs in Weapon MonoBehaviour!
                # Header is 28 bytes (m_GameObject 12, m_Enabled 4, m_Script 12) + m_Name (4 = empty) = 32 bytes (0x20)!
                # Wait: let's check offset difference between memory (+0x20 player) and serialized MB!
                # In memory: 0x20 player (HideInInspector, still serialized if public!), let's check offsets!
                fire_fid, fire_pid = struct.unpack_from("<iq", rd, 0x8C)
                last_fid, last_pid = struct.unpack_from("<iq", rd, 0x98)
                auto_cock, stay, rh_rel, no_relpos = struct.unpack_from("<BBBB", rd, 0xD4)
                dmg, rec, shk, cap = struct.unpack_from("<fffi", rd, 0xE4)
                auto_b = struct.unpack_from("<B", rd, 0xF4)[0]
                rel_t, rpm, pen, stop_p = struct.unpack_from("<ffff", rd, 0xF8)
                # Wait: why did gen_custom_items.py unpack/pack 5 floats at 0xF8?!
                # CHECK THIS!! Look at line 310 of gen_custom_items.py:
                # struct.pack_into("<fffff", buf, 0xF8, reloadTime, rpm, penetration, stoppingPower, 0.0)
                # WHAT IS AT 0x108?! burstCount!!
                # 0xF8 + 4*4 = 0x108!!
                # Let's check 0xF8..0x120!!
                burst, drange = struct.unpack_from("<if", rd, 0x108)
                warm_fid, warm_pid = struct.unpack_from("<iq", rd, 0x110)
                loop_fid, loop_pid = struct.unpack_from("<iq", rd, 0x11C)
                fire_ext = exts[fire_fid - 1] if 1 <= fire_fid <= len(exts) else str(fire_fid)
                print(f"  {m['go_name']:12s}: fireAudio=({fire_fid}:{fire_ext[:8]}={fire_ext==m['audio_file']}) autoCock={auto_cock} stay={stay} cap={cap} auto={auto_b} rpm={rpm} pen={pen} stop={stop_p} burst={burst} range={drange} warm={warm_fid} loop={loop_fid}")

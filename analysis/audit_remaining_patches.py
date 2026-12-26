# -*- coding: utf-8 -*-
"""Audit remaining patches (0..18, 22..24, 27, 30, 33..37, 50..52, 60) with +/-5 instructions of context."""
import os, re, struct, zipfile
import UnityPy
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO_PATH = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
MODTAC = os.path.join(ROOT, "mod_build", "menu", "native", "modtac.c")
BASE_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")

so = open(SO_PATH, "rb").read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
c_txt = open(MODTAC, encoding="utf-8").read()
pat_re = re.compile(r"\{\s*(0x[0-9A-Fa-f]+)u,\s*(0x[0-9A-Fa-f]+)u,\s*(0x[0-9A-Fa-f]+)u\s*\},\s*/\*\s*(\d+)\s+([^\*]+)\*/")

check_idxs = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 22, 23, 24, 27, 30, 33, 34, 37, 51, 60}
for va_s, orig_s, pat_s, idx_s, comment in pat_re.findall(c_txt):
    idx = int(idx_s)
    if idx in check_idxs:
        va = int(va_s, 16)
        pat = int(pat_s, 16)
        pi = next(md.disasm(struct.pack("<I", pat), va), None)
        pstr = f"{pi.mnemonic} {pi.op_str}" if pi else f"{pat:#x}"
        print(f"\n--- Patch {idx:2d} ({comment.strip()}) -> {pstr} ---")
        for d in range(-4, 5):
            a = va + d * 4
            w = struct.unpack_from("<I", so, a - 0x4000)[0]
            ins = next(md.disasm(struct.pack("<I", w), a), None)
            mark = ">>>" if d == 0 else "   "
            print(f"  {mark} {a:08x}: {w:08x}  {ins.mnemonic:8s} {ins.op_str}")

# Also inspect original sprites 34, 151, 26 in WeaponAtlas
z = zipfile.ZipFile(BASE_APK)
env = UnityPy.load(z.read("assets/bin/Data/f82e09f3a5d69a74482c7ada06376c72"))
print("\n=== UNCUSTOMIZED SHELL SPRITES IN WEAPON ATLAS ===")
for o in env.objects:
    if o.type.name == "Sprite" and o.path_id in (34, 151, 26, 138, 90, 173):
        tt = o.read_typetree()
        print(f"  pid={o.path_id:3d}: name={tt['m_Name']:24s} orig_rect={tt['m_Rect']}")

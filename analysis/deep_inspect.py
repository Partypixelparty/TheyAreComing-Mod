# -*- coding: utf-8 -*-
"""Inspect Sprite m_RD (uvTransform + VertexData), FSB5 headers, all 63 patch contexts,
and Assembly-CSharp (TypeDefIndex 6632..6799) in dump.cs."""
import json
import os
import re
import struct
import zipfile
import UnityPy
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
SO_PATH = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
CUSTOM_DATA = os.path.join(ROOT, "mod_build", "custom_assets", "assets", "bin", "Data")
DUMP = os.path.join(ROOT, "analysis", "Il2CppDumper", "dump.cs")

z = zipfile.ZipFile(BASE_APK)

print("=== 1. SPRITE m_RD EXACT INSPECTION (ORIG vs CUSTOM 2x) ===")
orig_env = UnityPy.load(z.read("assets/bin/Data/f82e09f3a5d69a74482c7ada06376c72"))
manifest = json.load(open(os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json"), encoding="utf-8"))
cust_env = UnityPy.load(open(os.path.join(CUSTOM_DATA, manifest[0]["atlas_file"]), "rb").read())

os66 = [o for o in orig_env.objects if o.path_id == 66][0].read_typetree()
cs66 = [o for o in cust_env.objects if o.path_id == 66][0].read_typetree()

for label, st in (("ORIG SCARH (600x64, PPU=16)", os66), ("CUST TacVortex (1200x128, PPU=32)", cs66)):
    print(f"\n--- {label} ---")
    print("  m_Rect:", st["m_Rect"])
    print("  m_Offset:", st["m_Offset"])
    print("  m_Pivot:", st["m_Pivot"])
    print("  m_PixelsToUnits:", st["m_PixelsToUnits"])
    rd = st["m_RD"]
    print("  RD.textureRect:", rd["textureRect"])
    print("  RD.textureRectOffset:", rd["textureRectOffset"])
    print("  RD.settingsRaw:", rd["settingsRaw"])
    print("  RD.uvTransform:", rd["uvTransform"])
    print("  RD.downscaleMultiplier:", rd["downscaleMultiplier"])
    vd = bytes(rd["m_VertexData"]["m_DataSize"])
    print(f"  RD.m_VertexData ({len(vd)} bytes), channels={rd['m_VertexData']['m_Channels']}:")
    floats = struct.unpack(f"<{len(vd)//4}f", vd)
    for i in range(0, len(floats), 4):
        print(f"    f[{i:2d}..{i+3:2d}]:", [round(x, 6) for x in floats[i:i+4]])

print("\n=== 2. COMPARE ORIGINAL AUDIO FSB5 HEADER vs CUSTOM FSB5 HEADER ===")
# Find an original AudioClip with m_Resource in base.apk
for name in z.namelist():
    if name.startswith("assets/bin/Data/") and not name.endswith(".resource") and len(os.path.basename(name)) == 32:
        raw = z.read(name)
        try:
            e = UnityPy.load(raw)
            for o in e.objects:
                if o.type.name == "AudioClip":
                    tt = o.read_typetree()
                    res = tt["m_Resource"]
                    if res["m_Source"] and f"assets/bin/Data/{res['m_Source']}" in z.namelist():
                        rb = z.read(f"assets/bin/Data/{res['m_Source']}")
                        off = res["m_Offset"]
                        chunk = rb[off:off+64]
                        print("Orig AudioClip:", tt["m_Name"], "fmt=", tt["m_CompressionFormat"],
                              "ch=", tt["m_Channels"], "freq=", tt["m_Frequency"], "bits=", tt["m_BitsPerSample"])
                        print("  Orig FSB5 hdr u32s:", struct.unpack_from("<4sIIIIIIII", chunk, 0))
                        break
            else:
                continue
            break
        except Exception:
            pass

cust_res = open(os.path.join(CUSTOM_DATA, manifest[0]["audio_resource"]), "rb").read()
print("Cust FSB5 hdr u32s:", struct.unpack_from("<4sIIIIIIII", cust_res, 0))

print("\n=== 3. CHECK CONTEXT OF ALL NEW/RECENT PATCHES (40..62) ===")
so = open(SO_PATH, "rb").read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
c_txt = open(os.path.join(ROOT, "mod_build", "menu", "native", "modtac.c"), encoding="utf-8").read()
pat_re = re.compile(r"\{\s*(0x[0-9A-Fa-f]+)u,\s*(0x[0-9A-Fa-f]+)u,\s*(0x[0-9A-Fa-f]+)u\s*\},\s*/\*\s*(\d+)\s+([^\*]+)\*/")
for va_s, orig_s, pat_s, idx_s, comment in pat_re.findall(c_txt):
    idx = int(idx_s)
    if idx >= 40 or idx in (19, 20, 21, 25, 26, 28, 29, 31, 32, 33, 38, 39):
        va = int(va_s, 16)
        pat = int(pat_s, 16)
        pi = next(md.disasm(struct.pack("<I", pat), va), None)
        pstr = f"{pi.mnemonic} {pi.op_str}" if pi else f"{pat:#x}"
        print(f"\n--- Patch {idx} ({comment.strip()}) -> {pstr} ---")
        for d in range(-3, 5):
            a = va + d * 4
            w = struct.unpack_from("<I", so, a - 0x4000)[0]
            ins = next(md.disasm(struct.pack("<I", w), a), None)
            mark = ">>>" if d == 0 else "   "
            print(f"  {mark} {a:08x}: {w:08x}  {ins.mnemonic:8s} {ins.op_str}")

print("\n=== 4. ASSEMBLY-CSHARP CLASSES (TypeDefIndex 6632..6799) ===")
txt = open(DUMP, encoding="utf-8", errors="ignore").read()
lines = txt.splitlines()
out_ac = []
i = 0
while i < len(lines):
    m = re.search(r"// TypeDefIndex:\s*(\d+)", lines[i])
    if m:
        tidx = int(m.group(1))
        if 6632 <= tidx < 6800:
            block = [lines[i]]
            i += 1
            while i < len(lines) and not lines[i].startswith("// Namespace:"):
                block.append(lines[i])
                i += 1
            out_ac.append((tidx, "\n".join(block)))
            continue
    i += 1

with open(os.path.join(ROOT, "analysis", "ac_classes_dump.txt"), "w", encoding="utf-8") as f:
    f.write(f"Total Assembly-CSharp types: {len(out_ac)}\n\n")
    for tidx, blk in out_ac:
        first = blk.splitlines()[0].strip()
        f.write(f"[{tidx}] {first}\n")
    f.write("\n" + "="*60 + "\n")
    for tidx, blk in out_ac:
        clean = [ln for ln in blk.splitlines() if not ln.strip().startswith("// RVA") and not ln.strip().startswith("[CompilerGenerated")]
        f.write("\n".join(clean) + "\n\n")
print(f"Wrote {len(out_ac)} Assembly-CSharp types to analysis/ac_classes_dump.txt")

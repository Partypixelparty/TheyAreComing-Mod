# -*- coding: utf-8 -*-
"""Verify exact serialized offsets of Weapon MonoBehaviour in original SCARH & KS23,
plus Item::get_Description tail and Weapon::Fire reload call sites."""
import os, struct, zipfile
import UnityPy
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO_PATH = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
BASE_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")

so = open(SO_PATH, "rb").read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

def dis(va_start, n):
    out = []
    for i in range(n):
        va = va_start + i * 4
        w = struct.unpack_from("<I", so, va - 0x4000)[0]
        ins = next(md.disasm(struct.pack("<I", w), va), None)
        out.append(f"  {va:08x}: {w:08x}  {ins.mnemonic:8s} {ins.op_str}")
    return "\n".join(out)

print("=== Item::get_Description tail (0x10C2DF0..0x10C2E90) ===")
print(dis(0x010C2DF0, 42))

print("\n=== Weapon::Fire empty-mag / reload sites (0x10D3D50..0x10D3DA0 & 0x10D4108..0x10D41F0) ===")
print(dis(0x010D3D50, 20))
print("---")
print(dis(0x010D4108, 58))

print("\n=== EXACT SERIALIZED LAYOUT OF Weapon MonoBehaviour (ORIG SCARH & KS23) ===")
z = zipfile.ZipFile(BASE_APK)
ggm = UnityPy.load(z.read("assets/bin/Data/globalgamemanagers"))
ggm_sf = list(ggm.files.values())[0]
rm = [o for o in ggm.objects if o.type.name == "ResourceManager"][0].read_typetree()
cmap = dict(rm["m_Container"])

for key in ("items/scarh", "items/ks23", "items/srsa2"):
    ent = cmap[key]
    ipath = ggm_sf.externals[ent["m_FileID"] - 1].path
    ie = UnityPy.load(z.read(f"assets/bin/Data/{ipath}"))
    isf = list(ie.files.values())[0]
    ppath = isf.externals[2].path
    pe = UnityPy.load(z.read(f"assets/bin/Data/{ppath}"))
    psf = list(pe.files.values())[0]
    exts = [e.path for e in psf.externals]
    for o in pe.objects:
        if o.type.name == "MonoBehaviour":
            rd = o.get_raw_data()
            if struct.unpack_from("<q", rd, 20)[0] == 1118:
                print(f"\n--- {key} Weapon MB ({len(rd)} bytes) ---")
                # Walk sequentially from 0x00 according to dump.cs fields!
                pos = [0]
                def take_pptr(name):
                    fid, pid = struct.unpack_from("<iq", rd, pos[0])
                    ep = exts[fid-1][:12] if 1 <= fid <= len(exts) else "local"
                    print(f"  0x{pos[0]:03X}: {name:20s} = fid={fid} ({ep}) pid={pid}")
                    pos[0] += 12
                take_pptr("m_GameObject")
                en = struct.unpack_from("<I", rd, pos[0])[0]; print(f"  0x{pos[0]:03X}: m_Enabled            = {en}"); pos[0] += 4
                take_pptr("m_Script")
                nl = struct.unpack_from("<i", rd, pos[0])[0]; pos[0] += 4 + ((nl + 3) & ~3)
                print(f"  (fields start at 0x{pos[0]:03X})")
                for pname in ("player", "animator", "rightHandHandler", "leftHandHandler",
                              "magazineHandler", "bulletFire", "bulletLine", "bulletShell",
                              "magazineWell", "magazinePos", "audioSource", "fireAudio",
                              "lastAmmoAudio", "bulletClip", "shake"):
                    take_pptr(pname)
                b4 = struct.unpack_from("<BBBB", rd, pos[0])
                print(f"  0x{pos[0]:03X}: autoCock/stay/rh/noR = {b4}"); pos[0] += 4
                dmg, rec, shk, cap = struct.unpack_from("<fffi", rd, pos[0])
                print(f"  0x{pos[0]:03X}: dmg/rec/shk/cap      = {dmg}, {rec}, {shk}, {cap}"); pos[0] += 16
                ab = struct.unpack_from("<BBBB", rd, pos[0])
                print(f"  0x{pos[0]:03X}: automatic (+3 pad)   = {ab}"); pos[0] += 4
                rt, rpm, pen, sp = struct.unpack_from("<ffff", rd, pos[0])
                print(f"  0x{pos[0]:03X}: rel/rpm/pen/stop     = {rt}, {rpm}, {pen}, {sp}"); pos[0] += 16
                bc, dr = struct.unpack_from("<if", rd, pos[0])
                print(f"  0x{pos[0]:03X}: burstCount/dmgRange  = {bc}, {dr}"); pos[0] += 8
                for pname in ("warmupAudio", "fireLoopAudio", "sleepAudio", "projectileObject"):
                    take_pptr(pname)
                pf = struct.unpack_from("<f", rd, pos[0])[0]
                print(f"  0x{pos[0]:03X}: projectileForce      = {pf}"); pos[0] += 4
                for pname in ("createObjectOnFire", "attachObjectOnHit", "launcherSmoke"):
                    take_pptr(pname)
                cc_len = struct.unpack_from("<i", rd, pos[0])[0]
                print(f"  0x{pos[0]:03X}: chargeConfigs.len    = {cc_len}")

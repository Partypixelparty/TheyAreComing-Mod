# -*- coding: utf-8 -*-
"""Comprehensive deep bug audit across native patches, caves, custom Unity assets,
FSB5 audio, AnimatorControllers, Sprites, Prefabs, and dump.cs capabilities."""
import glob
import json
import os
import re
import struct
import zipfile
import zlib
import UnityPy
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO_PATH = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
BASE_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
CUSTOM_DATA = os.path.join(ROOT, "mod_build", "custom_assets", "assets", "bin", "Data")
MODTAC_C = os.path.join(ROOT, "mod_build", "menu", "native", "modtac.c")
DUMP_CS = os.path.join(ROOT, "analysis", "Il2CppDumper", "dump.cs")

so_bytes = open(SO_PATH, "rb").read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

def va2off(va):
    return va - 0x4000

def read_u32(va):
    return struct.unpack_from("<I", so_bytes, va2off(va))[0]

def dis_range(va_start, count):
    lines = []
    for i in range(count):
        va = va_start + i * 4
        w = read_u32(va)
        ins = next(md.disasm(struct.pack("<I", w), va), None)
        s = f"{ins.mnemonic:8s} {ins.op_str}" if ins else f".word 0x{w:08x}"
        lines.append(f"  {va:08x}: {w:08x}  {s}")
    return "\n".join(lines)

print("=== 1. CHECK DO::Income (0x10AF5E8) FOR PATCH 34 (x1 register usage) ===")
print(dis_range(0x010AF5E8, 28))

print("\n=== 2. CHECK Weapon::Fire (0x10D3F90..0x10D4130) & Weapon::Reload (0x10D5BC4..0x10D5E40) ===")
print("--- Weapon::Fire tail ---")
print(dis_range(0x010D3F90, 96))
print("--- Weapon::Reload ---")
print(dis_range(0x010D5BC4, 160))

print("\n=== 3. CHECK Weapon::BulletOut (0x10E8810) & Turret::ShowWeaponList (0x10E56DC) ===")
print("--- Weapon::BulletOut ---")
print(dis_range(0x010E8810, 80))
print("--- Turret::ShowWeaponList ---")
print(dis_range(0x010E56DC, 75))

print("\n=== 4. CHECK ALL PATCHES IN modtac.c ===")
c_txt = open(MODTAC_C, encoding="utf-8").read()
pat_re = re.compile(r"\{\s*(0x[0-9A-Fa-f]+)u,\s*(0x[0-9A-Fa-f]+)u,\s*(0x[0-9A-Fa-f]+)u\s*\},\s*/\*\s*(\d+)\s+([^\*]+)\*/")
patches = pat_re.findall(c_txt)
print(f"Found {len(patches)} patches in modtac.c")
for va_s, orig_s, pat_s, idx_s, comment in patches:
    va = int(va_s, 16)
    orig = int(orig_s, 16)
    pat = int(pat_s, 16)
    act = read_u32(va)
    assert act == orig, f"MISMATCH patch {idx_s} @ {va:#x}: actual={act:#x} != {orig:#x}"
    oi = next(md.disasm(struct.pack("<I", orig), va), None)
    pi = next(md.disasm(struct.pack("<I", pat), va), None)
    os_str = f"{oi.mnemonic} {oi.op_str}" if oi else "???"
    ps_str = f"{pi.mnemonic} {pi.op_str}" if pi else "???"
    # Flag suspicious patches
    if int(idx_s) in (19, 20, 21, 34, 39, 40, 41, 42, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60):
        print(f"  [{int(idx_s):2d}] {va:08x}: {os_str:28s} -> {ps_str:28s} | {comment.strip()}")

print("\n=== 5. CHECK CUSTOM ASSETS: SPRITES, PREFABS, ANIMATORS, AUDIOCLIPS ===")
z = zipfile.ZipFile(BASE_APK)
manifest = json.load(open(os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json"), encoding="utf-8"))

# 5a. Check Sprite VertexData UVs vs Rect in original vs custom 2x atlas
orig_atlas_env = UnityPy.load(z.read("assets/bin/Data/f82e09f3a5d69a74482c7ada06376c72"))
cust_atlas_path = os.path.join(CUSTOM_DATA, manifest[0]["atlas_file"])
cust_atlas_env = UnityPy.load(open(cust_atlas_path, "rb").read())

orig_sprites = {o.path_id: o.read_typetree() for o in orig_atlas_env.objects if o.type.name == "Sprite"}
cust_sprites = {o.path_id: o.read_typetree() for o in cust_atlas_env.objects if o.type.name == "Sprite"}

for pid in (66, 106, 45, 149, 30, 29, 5, 145, 171, 150, 112, 58):
    os_tt = orig_sprites[pid]
    cs_tt = cust_sprites[pid]
    vd = bytes(cs_tt["m_RD"]["m_VertexData"]["m_DataSize"])
    vc = cs_tt["m_RD"]["m_VertexData"]["m_VertexCount"]
    pos_floats = struct.unpack_from(f"<{vc*3}f", vd, 0)
    uv_floats = struct.unpack_from(f"<{vc*2}f", vd, vc * 12)
    r = cs_tt["m_Rect"]
    tr = cs_tt["m_RD"]["textureRect"]
    exp_u0, exp_u1 = tr["x"] / 1200.0, (tr["x"] + tr["width"]) / 1200.0
    exp_v0, exp_v1 = tr["y"] / 128.0, (tr["y"] + tr["height"]) / 128.0
    us = [uv_floats[2*i] for i in range(vc)]
    vs = [uv_floats[2*i+1] for i in range(vc)]
    du = max(abs(min(us) - exp_u0), abs(max(us) - exp_u1))
    dv = max(abs(min(vs) - exp_v0), abs(max(vs) - exp_v1))
    if du > 0.002 or dv > 0.002 or vc != 4:
        print(f"  SPRITE UV/MESH DIFF pid={pid} ({cs_tt['m_Name']}): vc={vc} rect={r} tr={tr} uv=({min(us):.4f}..{max(us):.4f}, {min(vs):.4f}..{max(vs):.4f}) exp=({exp_u0:.4f}..{exp_u1:.4f}, {exp_v0:.4f}..{exp_v1:.4f})")
    else:
        print(f"  SPRITE OK pid={pid:3d} ({cs_tt['m_Name']:18s}): vc={vc} tr=({tr['x']},{tr['y']},{tr['width']}x{tr['height']}) du={du:.6f} dv={dv:.6f}")

# 5b. Check Prefabs, Items, Animators, and AudioClips for all 10 custom weapons
orig_anim_env = UnityPy.load(z.read("assets/bin/Data/e94ba2f86cb459b4c8a8e592191d86e9"))
orig_ac = [o for o in orig_anim_env.objects if o.type.name == "AnimatorController"][0].read_typetree()
print(f"\nOriginal AnimatorController clips count: {len(orig_ac['m_AnimationClips'])}")

# Map clip index -> clip name & events from base.apk
ggm_orig = UnityPy.load(z.read("assets/bin/Data/globalgamemanagers"))
orig_anim_sf = list(orig_anim_env.files.values())[0]
clip_info = []
for idx, cptr in enumerate(orig_ac["m_AnimationClips"]):
    fid, pid = cptr["m_FileID"], cptr["m_PathID"]
    ext_p = orig_anim_sf.externals[fid - 1].path
    ce = UnityPy.load(z.read(f"assets/bin/Data/{ext_p}"))
    for co in ce.objects:
        if co.path_id == pid:
            ctt = co.read_typetree()
            evs = [(e["time"], e["functionName"]) for e in ctt.get("m_Events", [])]
            clip_info.append((idx, ctt["m_Name"], ctt["m_MuscleClipSize"], evs))
            break

tos_orig = dict(orig_ac["m_TOS"])

for m in manifest:
    # Check Item + Prefab
    ie = UnityPy.load(open(os.path.join(CUSTOM_DATA, m["item_file"]), "rb").read())
    pe = UnityPy.load(open(os.path.join(CUSTOM_DATA, m["prefab_file"]), "rb").read())
    ae = UnityPy.load(open(os.path.join(CUSTOM_DATA, m["anim_file"]), "rb").read())

    # Check prefab GameObjects and Weapon MB references
    pobjs = {o.path_id: o for o in pe.objects}
    go_names = [o.read_typetree()["m_Name"] for o in pe.objects if o.type.name == "GameObject"]
    w_mb = None
    for o in pe.objects:
        if o.type.name == "MonoBehaviour":
            rd = o.get_raw_data()
            if struct.unpack_from("<q", rd, 20)[0] == 1118:
                w_mb = rd

    # Check Item child names/structure (used as Shop Pic!)
    item_gos = []
    for o in ie.objects:
        if o.type.name == "GameObject":
            item_gos.append(o.read_typetree()["m_Name"])
    item_srs = []
    for o in ie.objects:
        if o.type.name == "SpriteRenderer":
            stt = o.read_typetree()
            item_srs.append((stt["m_Sprite"]["m_FileID"], stt["m_Sprite"]["m_PathID"]))

    # Check Animator states & transitions
    ac = [o for o in ae.objects if o.type.name == "AnimatorController"][0].read_typetree()
    tos = dict(ac["m_TOS"])
    sm = ac["m_Controller"]["m_StateMachineArray"][0]["data"]
    states = sm["m_StateConstantArray"]
    mag_h = zlib.crc32(f"Magazine{m['go_name']}".encode()) & 0xFFFFFFFF
    cock_h = zlib.crc32(f"Cock{m['go_name']}".encode()) & 0xFFFFFFFF
    found_mag = None
    found_cock = None
    for si, s in enumerate(states):
        d = s["data"]
        if d["m_NameID"] == mag_h:
            found_mag = (si, d, [t["data"] for t in d["m_TransitionConstantArray"]])
        if d["m_NameID"] == cock_h:
            found_cock = (si, d, [t["data"] for t in d["m_TransitionConstantArray"]])

    # Check AudioClip via UnityPy!
    aud_path = os.path.join(CUSTOM_DATA, m["audio_file"])
    # Load from CUSTOM_DATA directory so UnityPy resolves .resource sidecar!
    aud_env = UnityPy.load(aud_path)
    aud_obj = [o for o in aud_env.objects if o.type.name == "AudioClip"][0]
    aud_read = aud_obj.read()
    try:
        samps = aud_read.samples
        samp_keys = list(samps.keys())
        samp_lens = [len(v) for v in samps.values()]
        samp_status = f"OK ({samp_keys} -> {samp_lens} B)"
    except Exception as ex:
        samp_status = f"ERR: {ex}"

    mag_clip_idx = found_mag[1]["m_BlendTreeConstantArray"][0]["data"]["m_NodeArray"][0]["data"]["m_ClipID"] if found_mag else -1
    mag_clip = clip_info[mag_clip_idx] if 0 <= mag_clip_idx < len(clip_info) else None
    cock_state = f"idx={found_cock[0]}" if found_cock else "NONE(no cock anim on base)"
    print(f"  {m['go_name']:12s}: itemGOs={item_gos} itemSRs={item_srs} prefabGOs={len(go_names)} magState=idx{found_mag[0] if found_mag else -1}(clip={mag_clip[1] if mag_clip else '?'}, ev={mag_clip[3] if mag_clip else '?'}) cock={cock_state} audio={samp_status}")

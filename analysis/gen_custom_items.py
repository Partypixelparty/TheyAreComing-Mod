# -*- coding: utf-8 -*-
"""Generate the Custom Tactical Weapons Pack v3 (10 brand-new weapons built with custom art,
custom synthesized FMOD-verified firing sounds, custom ammo/casings, custom flashes/glows,
and custom AnimatorControllers that fix BOTH reload AND full-magazine firing!).

Outputs (never modifies mod_build/orig/):
  mod_build/custom_assets/assets/bin/Data/globalgamemanagers
  mod_build/custom_assets/assets/bin/Data/<32-hex files + .resource audio files>
  mod_build/custom_assets/manifest.json
"""
import copy
import hashlib
import json
import os
import struct
import zipfile
import zlib
import UnityPy
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG_BASE_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
SPRITE_DIR = os.path.join(ROOT, "mod_build", "custom_sprites")
AUDIO_DIR = os.path.join(ROOT, "mod_build", "custom_audio")
OUT_ROOT = os.path.join(ROOT, "mod_build", "custom_assets")
OUT_DATA = os.path.join(OUT_ROOT, "assets", "bin", "Data")

WEAPON_ATLAS_ORIG = "f82e09f3a5d69a74482c7ada06376c72"
WEAPON_ANIM_ORIG  = "e94ba2f86cb459b4c8a8e592191d86e9"
ATLAS_SCALE = 2
SCRIPT_WEAPON = 1118

# Every single custom 2x HD sprite inside TacWeaponAtlas2x (1200x128 RGBA32, PPU=32)
ATLAS_SPRITES = {
    66:  "tacvortex_body.png",    # 56x14  MK-9 Viper Carbine
    112: "tacvortex_mag.png",     # 6x10
    106: "tacbreach_body.png",    # 40x8   Riot-X12 Flak Cannon
    58:  "tacbreach_pump.png",    # 16x4
    45:  "tacaegis_body.png",     # 50x16  Vulcan-7 SAW
    15:  "tacaegis_cock.png",     # 18x6
    126: "tacaegis_mag.png",      # 6x10
    149: "tacrail_body.png",      # 42x14  Helios-50 Railgun
    12:  "tacrail_mag.png",       # 6x8
    30:  "tacspectre_body.png",   # 30x12  Spectre-9K PDW
    4:   "tacspectre_mag.png",    # 18x4
    29:  "tacwraith_body.png",    # 32x10  Wraith-44 Vector
    172: "tacwraith_mag.png",     # 4x14
    5:   "tactitan_body.png",     # 78x20  Titan-108 AMR
    8:   "tactitan_mag.png",      # 10x10
    145: "tacphantom_body.png",   # 50x14  Phantom-VSS Blackout
    47:  "tacphantom_mag.png",    # 6x10
    171: "tacnova_body.png",      # 46x18  Nova-12 Drum Auto
    173: "tacnova_cock.png",      # 12x4
    124: "tacnova_mag.png",       # 6x12
    150: "tachyperion_body.png",  # 42x14  Hyperion-X Pulse
    7:   "tachyperion_mag.png",   # 4x10
    138: "tacshell_rifle.png",    # 6x2    Custom rifle casing
    90:  "tacshell_flak.png",     # 10x4   Custom 4-gauge flak shell
    34:  "tacshell_pdw.png",      # 4x2    Custom PDW/pulse compact casing
    26:  "tacshell_12g.png",      # 6x2    Custom 12-gauge brass-yellow hull
    151: "tacshell_amr.png",      # 8x2    Custom .50 AMR heavy anti-tank casing
}

ITEMS = [
    {
        "res_key": "items/tacvortex",
        "go_name": "TacVortex",
        "base_key": "items/scarh",
        "base_name": "SCARH",
        "audio_key": "viper",
        "gun_audio_orig": "e00b6fa97b8597343a6a8b4788939ff9",
        "reload_speed": 1.35,
        "cock_speed": 1.35,
        "title": "MK-9 Viper Carbine",
        "desc": "Suppressed OD-green tactical DMR with green holo optic, 30-round AP mag, and custom suppressed snap audio.",
        "cost": 2600,
        "weight": 3.3,
        "flash_color": (0.58, 1.0, 0.64, 1.0),
        "glow_color":  (0.42, 1.0, 0.56, 0.42),
        "shell_color": (0.72, 1.0, 0.58, 1.0),
        "weapon": dict(damage=14.0, recoil=5.5, shakePower=0.8, capacity=30, automatic=1,
                       reloadTime=4.4, rpm=720.0, penetration=220.0, stoppingPower=140.0,
                       burstCount=0, damageRange=24.0),
    },
    {
        "res_key": "items/tacbreach",
        "go_name": "TacBreach",
        "base_key": "items/ks23",
        "base_name": "KS23",
        "audio_key": "riot",
        "gun_audio_orig": None,  # auto-detected from prefab externals!
        "reload_speed": 1.45,
        "cock_speed": 1.45,
        "title": "Riot-X12 Flak Cannon",
        "desc": "Crimson-shrouded CQB auto-breacher firing custom 4-gauge flak hulls (8 pellets) with booming flak audio.",
        "cost": 1950,
        "weight": 3.8,
        "flash_color": (1.0, 0.52, 0.24, 1.0),
        "glow_color":  (1.0, 0.42, 0.18, 0.48),
        "shell_color": (1.0, 1.0, 1.0, 1.0),
        "weapon": dict(damage=12.0, recoil=9.0, shakePower=2.2, capacity=8, automatic=1,
                       reloadTime=3.8, rpm=240.0, penetration=140.0, stoppingPower=220.0,
                       burstCount=8, damageRange=16.0),
    },
    {
        "res_key": "items/tacaegis",
        "go_name": "TacAegis",
        "base_key": "items/m249",
        "base_name": "M249",
        "audio_key": "vulcan",
        "gun_audio_orig": None,
        "reload_speed": 1.25,
        "cock_speed": 1.35,
        "title": "Vulcan-7 SAW",
        "desc": "Slate-titanium suppression LMG feeding a 160-round amber tracer belt at 940 RPM with custom SAW roar audio.",
        "cost": 3900,
        "weight": 6.0,
        "flash_color": (1.0, 0.90, 0.48, 1.0),
        "glow_color":  (1.0, 0.80, 0.32, 0.42),
        "shell_color": (1.0, 0.88, 0.46, 1.0),
        "weapon": dict(damage=8.5, recoil=9.0, shakePower=1.3, capacity=160, automatic=1,
                       reloadTime=5.5, rpm=940.0, penetration=180.0, stoppingPower=135.0,
                       burstCount=0, damageRange=22.0),
    },
    {
        "res_key": "items/tacrail",
        "go_name": "TacRail",
        "base_key": "items/srsa2",
        "base_name": "SRSA2",
        "audio_key": "helios",
        "gun_audio_orig": None,
        "reload_speed": 1.35,
        "cock_speed": 1.40,
        "title": "Helios-50 Railgun",
        "desc": "Titanium-copper electromagnetic rifle firing cyan tungsten slugs with hyper-velocity rail crack audio.",
        "cost": 3400,
        "weight": 4.4,
        "flash_color": (0.36, 0.96, 1.0, 1.0),
        "glow_color":  (0.24, 0.88, 1.0, 0.55),
        "shell_color": (0.42, 0.96, 1.0, 1.0),
        "weapon": dict(damage=32.0, recoil=7.0, shakePower=1.7, capacity=10, automatic=1,
                       reloadTime=4.2, rpm=195.0, penetration=750.0, stoppingPower=320.0,
                       burstCount=0, damageRange=30.0),
    },
    {
        "res_key": "items/tacspectre",
        "go_name": "TacSpectre",
        "base_key": "items/p90",
        "base_name": "P90",
        "audio_key": "spectre",
        "gun_audio_orig": "ce5163ae",
        "reload_speed": 1.40,
        "cock_speed": 1.40,
        "title": "Spectre-9K PDW",
        "desc": "Stealth graphite PDW with arctic-teal top mag, integrated suppressor, and silky 1150 RPM whisper-pop audio.",
        "cost": 2100,
        "weight": 2.4,
        "flash_color": (0.48, 0.95, 1.0, 1.0),
        "glow_color":  (0.35, 0.86, 0.95, 0.36),
        "shell_color": (0.58, 0.92, 0.98, 1.0),
        "weapon": dict(damage=7.0, recoil=4.2, shakePower=0.6, capacity=60, automatic=1,
                       reloadTime=3.5, rpm=1150.0, penetration=130.0, stoppingPower=95.0,
                       burstCount=0, damageRange=19.0),
    },
    {
        "res_key": "items/tacwraith",
        "go_name": "TacWraith",
        "base_key": "items/mac11",
        "base_name": "MAC11",
        "audio_key": "wraith",
        "gun_audio_orig": "a1b9c3af",
        "reload_speed": 1.50,
        "cock_speed": 1.45,
        "title": "Wraith-44 Vector",
        "desc": "Desert-FDE hyper-burst tactical SMG with extended 45-round stick mag and punchy sub-bass rattle audio.",
        "cost": 2250,
        "weight": 2.1,
        "flash_color": (1.0, 0.80, 0.36, 1.0),
        "glow_color":  (1.0, 0.72, 0.22, 0.42),
        "shell_color": (1.0, 0.82, 0.42, 1.0),
        "weapon": dict(damage=9.0, recoil=5.8, shakePower=0.9, capacity=45, automatic=1,
                       reloadTime=3.2, rpm=1280.0, penetration=120.0, stoppingPower=105.0,
                       burstCount=0, damageRange=18.0),
    },
    {
        "res_key": "items/tactitan",
        "go_name": "TacTitan",
        "base_key": "items/barrettm107",
        "base_name": "BarrettM107",
        "audio_key": "titan",
        "gun_audio_orig": "9f489c0b",
        "reload_speed": 1.25,
        "cock_speed": 1.35,
        "title": "Titan-108 AMR",
        "desc": "Heavy gunmetal anti-tank cannon with burnt-orange muzzle brake, 12-round mag, and thunderous boom audio.",
        "cost": 4800,
        "weight": 8.2,
        "flash_color": (1.0, 0.56, 0.18, 1.0),
        "glow_color":  (1.0, 0.44, 0.10, 0.60),
        "shell_color": (1.0, 0.68, 0.32, 1.0),
        "weapon": dict(damage=55.0, recoil=12.0, shakePower=3.2, capacity=12, automatic=1,
                       reloadTime=5.4, rpm=165.0, penetration=950.0, stoppingPower=480.0,
                       burstCount=0, damageRange=35.0),
    },
    {
        "res_key": "items/tacphantom",
        "go_name": "TacPhantom",
        "base_key": "items/vss",
        "base_name": "VSS",
        "audio_key": "phantom",
        "gun_audio_orig": "fe41c95f",
        "reload_speed": 1.40,
        "cock_speed": 1.40,
        "title": "Phantom-VSS Blackout",
        "desc": "Obsidian integrally suppressed marksman rifle with crimson-walnut stock and muffled subsonic thud audio.",
        "cost": 2950,
        "weight": 3.0,
        "flash_color": (0.48, 0.98, 0.62, 1.0),
        "glow_color":  (0.32, 0.88, 0.52, 0.34),
        "shell_color": (0.76, 0.92, 0.72, 1.0),
        "weapon": dict(damage=18.0, recoil=4.0, shakePower=0.7, capacity=24, automatic=1,
                       reloadTime=4.0, rpm=520.0, penetration=320.0, stoppingPower=175.0,
                       burstCount=0, damageRange=26.0),
    },
    {
        "res_key": "items/tacnova",
        "go_name": "TacNova",
        "base_key": "items/aa12",
        "base_name": "AA12",
        "audio_key": "nova",
        "gun_audio_orig": "79d5bc65",
        "reload_speed": 1.35,
        "cock_speed": 1.35,
        "title": "Nova-12 Drum Auto",
        "desc": "Arctic-steel industrial drum auto-shotgun with yellow hazard trim, 24-shell drum, and heavy gas-thump audio.",
        "cost": 3300,
        "weight": 4.9,
        "flash_color": (1.0, 0.86, 0.28, 1.0),
        "glow_color":  (1.0, 0.78, 0.18, 0.46),
        "shell_color": (1.0, 0.88, 0.32, 1.0),
        "weapon": dict(damage=10.0, recoil=8.0, shakePower=1.8, capacity=24, automatic=1,
                       reloadTime=4.6, rpm=340.0, penetration=160.0, stoppingPower=200.0,
                       burstCount=6, damageRange=17.0),
    },
    {
        "res_key": "items/tachyperion",
        "go_name": "TacHyperion",
        "base_key": "items/aug",
        "base_name": "AUG",
        "audio_key": "hyperion",
        "gun_audio_orig": "0fb86acf",
        "reload_speed": 1.40,
        "cock_speed": 1.40,
        "title": "Hyperion-X Pulse",
        "desc": "Experimental brushed-silver bullpup pulse repeater firing violet plasma bolts with sci-fi chirp audio.",
        "cost": 4200,
        "weight": 3.5,
        "flash_color": (0.86, 0.42, 1.0, 1.0),
        "glow_color":  (0.76, 0.28, 1.0, 0.56),
        "shell_color": (0.88, 0.52, 1.0, 1.0),
        "weapon": dict(damage=19.0, recoil=4.8, shakePower=1.0, capacity=40, automatic=1,
                       reloadTime=3.8, rpm=680.0, penetration=420.0, stoppingPower=195.0,
                       burstCount=0, damageRange=28.0),
    },
]

def fake_guid_hex(tag: str) -> str:
    return hashlib.md5(f"tac-re-v9:{tag}".encode("utf-8")).hexdigest()

def crc32_hash(s: str) -> int:
    return zlib.crc32(s.encode("utf-8")) & 0xFFFFFFFF

def pack_str(s: str) -> bytes:
    b = s.encode("utf-8")
    pad = (4 - (len(b) % 4)) % 4
    return struct.pack("<i", len(b)) + b + (b"\x00" * pad)

def read_str(buf: bytes, off: int):
    ln = struct.unpack_from("<i", buf, off)[0]
    s = buf[off + 4 : off + 4 + ln].decode("utf-8")
    off = (off + 4 + ln + 3) & ~3
    return s, off

def patch_item_mb(rd: bytes, spec: dict) -> bytes:
    header = rd[:28]
    mname, pos = read_str(rd, 28)
    _title, pos = read_str(rd, pos)
    pos += 16 + 12
    pf_fid, pf_pid, _, _ = struct.unpack_from("<iqiq", rd, pos)
    pos += 24
    _desc, pos = read_str(rd, pos)
    pos += 12
    assert pos == len(rd), f"Item MB overrun {pos} != {len(rd)}"

    out = bytearray(header)
    out += pack_str(mname)
    out += pack_str(spec["title"])
    out += struct.pack("<iiiB3x", spec["cost"], 0, 0, 1)  # Day 1, showable
    out += struct.pack("<fiB3x", spec["weight"], 0, 1)     # Weapon, turretUsable=1
    out += struct.pack("<iqiq", pf_fid, pf_pid, 0, 0)
    out += pack_str(spec["desc"])
    out += struct.pack("<iii", 0, 1, 1)                    # limit=0, qty=1, priority=1
    return bytes(out)

def patch_weapon_mb(rd: bytes, wcfg: dict) -> bytes:
    buf = bytearray(rd)
    # CRITICAL FIX: force autoCocking = 1 so every weapon smoothly fires its ENTIRE magazine!
    struct.pack_into("<B", buf, 0xD4, 1)
    struct.pack_into("<fff", buf, 0xE4, wcfg["damage"], wcfg["recoil"], wcfg["shakePower"])
    struct.pack_into("<i", buf, 0xF0, wcfg["capacity"])
    struct.pack_into("<B", buf, 0xF4, wcfg["automatic"])
    struct.pack_into("<ffff", buf, 0xF8, wcfg["reloadTime"], wcfg["rpm"],
                     wcfg["penetration"], wcfg["stoppingPower"])
    struct.pack_into("<i", buf, 0x108, wcfg["burstCount"])
    struct.pack_into("<f", buf, 0x10C, wcfg["damageRange"])
    return bytes(buf)

def find_root_go_pid(env) -> int:
    objs = {o.path_id: o for o in env.objects}
    for o in env.objects:
        if o.type.name == "GameObject":
            tt = o.read_typetree()
            for comp in tt["m_Component"]:
                co = objs.get(comp["component"]["m_PathID"])
                if co and co.type.name in ("Transform", "RectTransform"):
                    if co.read_typetree()["m_Father"]["m_PathID"] == 0:
                        return o.path_id
    raise RuntimeError("root GameObject not found")

def build_2x_weapon_atlas(z: zipfile.ZipFile):
    raw = z.read(f"assets/bin/Data/{WEAPON_ATLAS_ORIG}")
    env = UnityPy.load(raw)
    sf = list(env.files.values())[0]
    tex_obj = [o for o in env.objects if o.type.name == "Texture2D"][0]
    orig_img = tex_obj.read().image.convert("RGBA")
    ow, oh = orig_img.size
    nw, nh = ow * ATLAS_SCALE, oh * ATLAS_SCALE
    atlas_img = orig_img.resize((nw, nh), Image.NEAREST)

    pasted = []
    for o in env.objects:
        if o.type.name != "Sprite":
            continue
        st = o.read_typetree()
        r = st["m_Rect"]
        r["x"] *= ATLAS_SCALE; r["y"] *= ATLAS_SCALE
        r["width"] *= ATLAS_SCALE; r["height"] *= ATLAS_SCALE
        st["m_Offset"]["x"] *= ATLAS_SCALE; st["m_Offset"]["y"] *= ATLAS_SCALE
        st["m_PixelsToUnits"] *= ATLAS_SCALE
        rd = st["m_RD"]
        tr = rd["textureRect"]
        tr["x"] *= ATLAS_SCALE; tr["y"] *= ATLAS_SCALE
        tr["width"] *= ATLAS_SCALE; tr["height"] *= ATLAS_SCALE
        rd["textureRectOffset"]["x"] *= ATLAS_SCALE
        rd["textureRectOffset"]["y"] *= ATLAS_SCALE
        rd["uvTransform"]["x"] *= ATLAS_SCALE; rd["uvTransform"]["y"] *= ATLAS_SCALE
        rd["uvTransform"]["z"] *= ATLAS_SCALE; rd["uvTransform"]["w"] *= ATLAS_SCALE
        o.save_typetree(st)

        if o.path_id in ATLAS_SPRITES:
            png_name = ATLAS_SPRITES[o.path_id]
            rx, ry, rw, rh = int(round(r["x"])), int(round(r["y"])), int(round(r["width"])), int(round(r["height"]))
            pil_x = rx
            pil_y = nh - (ry + rh)
            new_sp = Image.open(os.path.join(SPRITE_DIR, png_name)).convert("RGBA")
            assert new_sp.size == (rw, rh), f"{png_name}: {new_sp.size} != {(rw, rh)}"
            atlas_img.paste(Image.new("RGBA", (rw, rh), (0, 0, 0, 0)), (pil_x, pil_y))
            atlas_img.paste(new_sp, (pil_x, pil_y))
            pasted.append((o.path_id, png_name, new_sp))

    tt = tex_obj.read_typetree()
    tt["m_Name"] = "TacWeaponAtlas2x"
    tt["m_Width"] = nw
    tt["m_Height"] = nh
    img_bytes = atlas_img.transpose(Image.FLIP_TOP_BOTTOM).tobytes("raw", "RGBA")
    assert len(img_bytes) == nw * nh * 4
    tt["image data"] = img_bytes
    tt["m_CompleteImageSize"] = len(img_bytes)
    tex_obj.save_typetree(tt)

    new_hex = fake_guid_hex("atlas:weapon:2x")
    out_bytes = sf.save()
    with open(os.path.join(OUT_DATA, new_hex), "wb") as f:
        f.write(out_bytes)

    chk = UnityPy.load(out_bytes)
    cobjs = {o.path_id: o for o in chk.objects}
    for spid, png_name, exp in pasted:
        got = cobjs[spid].read().image.convert("RGBA")
        assert got.size == exp.size and got.tobytes() == exp.tobytes(), f"RT PIXEL mismatch {png_name}"
    print(f"OK TacWeaponAtlas2x -> {new_hex[:8]} ({len(out_bytes)} B, {nw}x{nh}, {len(pasted)} sprites PIXEL-VERIFIED)")
    return new_hex

def build_custom_animator(z: zipfile.ZipFile, spec: dict):
    """Clone AnimatorController and rename BOTH Magazine<Base> AND Cock<Base>
    (plus full Base Layer paths + transition strings!) so full-mag fire & reload work 100%."""
    raw = z.read(f"assets/bin/Data/{WEAPON_ANIM_ORIG}")
    env = UnityPy.load(raw)
    sf = list(env.files.values())[0]
    ac_obj = [o for o in env.objects if o.type.name == "AnimatorController"][0]
    ac = ac_obj.read_typetree()
    bn, cn = spec["base_name"], spec["go_name"]

    rename_pairs = [
        (f"Magazine{bn}", f"Magazine{cn}", spec["reload_speed"]),
        (f"Cock{bn}",     f"Cock{cn}",     spec["cock_speed"]),
    ]
    hash_remap = {}
    name_remap = {}
    for old_s, new_s, _ in rename_pairs:
        old_f, new_f = f"Base Layer.{old_s}", f"Base Layer.{new_s}"
        hash_remap[crc32_hash(old_s)] = (crc32_hash(new_s), _)
        hash_remap[crc32_hash(old_f)] = (crc32_hash(new_f), _)
        name_remap[old_s] = new_s
        name_remap[old_f] = new_f

    ac["m_Name"] = f"{cn}AC"
    states = ac["m_Controller"]["m_StateMachineArray"][0]["data"]["m_StateConstantArray"]
    renamed_mag = 0
    renamed_cock = 0
    h_mag_old = crc32_hash(f"Magazine{bn}")
    h_cock_old = crc32_hash(f"Cock{bn}")
    for s in states:
        d = s["data"]
        nid = d["m_NameID"]
        if nid == h_mag_old:
            d["m_NameID"] = crc32_hash(f"Magazine{cn}")
            d["m_PathID"] = hash_remap.get(d["m_PathID"], (d["m_PathID"], 0))[0]
            if "m_FullPathID" in d:
                d["m_FullPathID"] = hash_remap.get(d["m_FullPathID"], (d["m_FullPathID"], 0))[0]
            d["m_Speed"] = float(spec["reload_speed"])
            renamed_mag += 1
        elif nid == h_cock_old:
            d["m_NameID"] = crc32_hash(f"Cock{cn}")
            d["m_PathID"] = hash_remap.get(d["m_PathID"], (d["m_PathID"], 0))[0]
            if "m_FullPathID" in d:
                d["m_FullPathID"] = hash_remap.get(d["m_FullPathID"], (d["m_FullPathID"], 0))[0]
            d["m_Speed"] = float(spec["cock_speed"])
            renamed_cock += 1
    assert renamed_mag == 1, f"{cn}: renamed_mag={renamed_mag}"

    # Rebuild m_TOS replacing both exact state strings and transition display names
    new_tos = []
    for h, nm in ac["m_TOS"]:
        if nm in name_remap:
            nn = name_remap[nm]
            new_tos.append((crc32_hash(nn), nn))
        elif f"Magazine{bn}" in nm or f"Cock{bn}" in nm:
            nn = nm.replace(f"Magazine{bn}", f"Magazine{cn}").replace(f"Cock{bn}", f"Cock{cn}")
            new_tos.append((crc32_hash(nn), nn))
        else:
            new_tos.append((h, nm))
    ac["m_TOS"] = new_tos
    ac_obj.save_typetree(ac)

    new_hex = fake_guid_hex(f"anim:{cn}")
    out_bytes = sf.save()
    with open(os.path.join(OUT_DATA, new_hex), "wb") as f:
        f.write(out_bytes)
    print(f"    anim {cn:12s}AC -> {new_hex[:8]} mag={renamed_mag} ({spec['reload_speed']:.2f}x) cock={renamed_cock}")
    return new_hex

def find_gunshot_ext(z: zipfile.ZipFile, psf):
    for ext in psf.externals:
        if ext.path in ("globalgamemanagers.assets", "sharedassets0.assets", WEAPON_ATLAS_ORIG, WEAPON_ANIM_ORIG):
            continue
        try:
            ee = UnityPy.load(z.read(f"assets/bin/Data/{ext.path}"))
            for eo in ee.objects:
                if eo.type.name == "AudioClip":
                    nm = eo.read_typetree()["m_Name"]
                    if ("shot" in nm.lower() or "fire" in nm.lower() or "gun" in nm.lower()) and \
                       "mag" not in nm.lower() and "shell" not in nm.lower():
                        return ext.path, nm
        except Exception:
            pass
    raise RuntimeError("GunShot AudioClip not found in prefab externals")

def build_custom_audioclip(z: zipfile.ZipFile, orig_audio_path: str, spec: dict, audio_meta: dict):
    akey = spec["audio_key"]
    am = audio_meta[akey]
    fsb_bytes = open(os.path.join(AUDIO_DIR, am["file"]), "rb").read()

    env = UnityPy.load(z.read(f"assets/bin/Data/{orig_audio_path}"))
    sf = list(env.files.values())[0]
    co = [o for o in env.objects if o.type.name == "AudioClip"][0]
    tt = co.read_typetree()

    new_hex = fake_guid_hex(f"audio:{spec['go_name']}")
    res_name = f"{new_hex}.resource"
    tt["m_Name"] = f"TacShot{spec['go_name']}"
    tt["m_LoadType"] = 0
    tt["m_Channels"] = am["channels"]
    tt["m_Frequency"] = am["sr"]
    tt["m_BitsPerSample"] = 16
    tt["m_Length"] = float(am["length_sec"])
    tt["m_PreloadAudioData"] = True
    tt["m_LoadInBackground"] = False
    tt["m_CompressionFormat"] = 0  # PCM16 (FSB5 mode=2)
    tt["m_Resource"] = {
        "m_Source": res_name,
        "m_Offset": 0,
        "m_Size": len(fsb_bytes),
    }
    co.save_typetree(tt)

    out_asset = sf.save()
    with open(os.path.join(OUT_DATA, new_hex), "wb") as f:
        f.write(out_asset)
    with open(os.path.join(OUT_DATA, res_name), "wb") as f:
        f.write(fsb_bytes)
    return new_hex, res_name, len(fsb_bytes)

def set_sr_color(obj, rgba):
    tt = obj.read_typetree()
    tt["m_Color"] = {"r": rgba[0], "g": rgba[1], "b": rgba[2], "a": rgba[3]}
    obj.save_typetree(tt)

def main():
    os.makedirs(OUT_DATA, exist_ok=True)
    for fn in os.listdir(OUT_DATA):
        os.remove(os.path.join(OUT_DATA, fn))

    audio_meta = json.load(open(os.path.join(AUDIO_DIR, "audio_manifest.json"), encoding="utf-8"))
    z = zipfile.ZipFile(ORIG_BASE_APK)
    ggm_bytes = z.read("assets/bin/Data/globalgamemanagers")
    ggm_env = UnityPy.load(ggm_bytes)
    ggm_sf = list(ggm_env.files.values())[0]
    rm_obj = [o for o in ggm_env.objects if o.type.name == "ResourceManager"][0]
    rm = rm_obj.read_typetree()

    container_map = {k: v for k, v in rm["m_Container"]}
    ext_index = {e.path: i + 1 for i, e in enumerate(ggm_sf.externals)}
    orig_deps = list(rm["m_DependentAssets"])

    # 1. Build 2x HD Weapon Atlas
    new_atlas_hex = build_2x_weapon_atlas(z)
    orig_atlas_fid = ext_index[WEAPON_ATLAS_ORIG]
    fi_atlas = copy.copy(ggm_sf.externals[orig_atlas_fid - 1])
    fi_atlas.path = new_atlas_hex
    ggm_sf.externals.append(fi_atlas)
    new_atlas_fid = len(ggm_sf.externals)
    orig_anim_fid = ext_index.get(WEAPON_ANIM_ORIG)

    # 2. Build all 10 custom weapons!
    manifest = []
    for spec in ITEMS:
        base_entry = container_map[spec["base_key"]]
        base_item_fid = base_entry["m_FileID"]
        base_item_path = ggm_sf.externals[base_item_fid - 1].path
        base_item_pid = base_entry["m_PathID"]

        item_env = UnityPy.load(z.read(f"assets/bin/Data/{base_item_path}"))
        item_sf = list(item_env.files.values())[0]
        base_prefab_path = item_sf.externals[2].path
        base_prefab_fid = ext_index[base_prefab_path]

        prefab_env = UnityPy.load(z.read(f"assets/bin/Data/{base_prefab_path}"))
        prefab_sf = list(prefab_env.files.values())[0]
        pobjs = {o.path_id: o for o in prefab_env.objects}

        # Find exact original GunShot AudioClip external
        orig_audio_path, orig_audio_name = find_gunshot_ext(z, prefab_sf)
        orig_audio_fid = ext_index.get(orig_audio_path)

        # Build custom AnimatorController + custom synthesized FSB5 AudioClip
        new_anim_hex = build_custom_animator(z, spec)
        new_audio_hex, new_res_name, audio_sz = build_custom_audioclip(z, orig_audio_path, spec, audio_meta)

        fi_anim = copy.copy(ggm_sf.externals[(orig_anim_fid or orig_atlas_fid) - 1])
        fi_anim.path = new_anim_hex
        ggm_sf.externals.append(fi_anim)
        new_anim_fid = len(ggm_sf.externals)

        fi_aud = copy.copy(ggm_sf.externals[(orig_audio_fid or orig_atlas_fid) - 1])
        fi_aud.path = new_audio_hex
        ggm_sf.externals.append(fi_aud)
        new_audio_fid = len(ggm_sf.externals)

        new_item_hex = fake_guid_hex(spec["res_key"])
        new_prefab_hex = fake_guid_hex(spec["res_key"] + ":prefab")

        # Remap prefab externals (atlas, animator, gunshot audio)
        ra = rb = rc = 0
        for ext in prefab_sf.externals:
            if ext.path == WEAPON_ATLAS_ORIG:
                ext.path = new_atlas_hex; ra += 1
            elif ext.path == WEAPON_ANIM_ORIG:
                ext.path = new_anim_hex; rb += 1
            elif ext.path == orig_audio_path:
                ext.path = new_audio_hex; rc += 1
        assert ra == 1 and rb == 1 and rc == 1, f"{spec['go_name']}: remap atlas={ra} anim={rb} audio={rc}"

        root_pid = find_root_go_pid(prefab_env)
        mb_patched = 0
        for o in prefab_env.objects:
            if o.type.name == "GameObject" and o.path_id == root_pid:
                tt = o.read_typetree()
                tt["m_Name"] = spec["go_name"]
                o.save_typetree(tt)
            elif o.type.name == "SpriteRenderer":
                stt = o.read_typetree()
                gn = pobjs[stt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
                if gn == "BulletFire":
                    set_sr_color(o, spec["flash_color"])
                elif gn == "Glow":
                    set_sr_color(o, spec["glow_color"])
                elif gn == "BulletShell":
                    set_sr_color(o, spec["shell_color"])
            elif o.type.name == "MonoBehaviour":
                rd = o.get_raw_data()
                if struct.unpack_from("<q", rd, 20)[0] == SCRIPT_WEAPON:
                    o.set_raw_data(patch_weapon_mb(rd, spec["weapon"]))
                    mb_patched += 1
        assert mb_patched == 1
        with open(os.path.join(OUT_DATA, new_prefab_hex), "wb") as f:
            f.write(prefab_sf.save())

        # Item asset
        assert item_sf.externals[1].path == WEAPON_ATLAS_ORIG
        item_sf.externals[1].path = new_atlas_hex
        item_sf.externals[2].path = new_prefab_hex
        item_root_pid = find_root_go_pid(item_env)
        for o in item_env.objects:
            if o.type.name == "GameObject" and o.path_id == item_root_pid:
                tt = o.read_typetree()
                tt["m_Name"] = spec["go_name"]
                o.save_typetree(tt)
            elif o.type.name == "MonoBehaviour":
                o.set_raw_data(patch_item_mb(o.get_raw_data(), spec))
        with open(os.path.join(OUT_DATA, new_item_hex), "wb") as f:
            f.write(item_sf.save())

        # Register item + prefab in globalgamemanagers
        fi_item = copy.copy(ggm_sf.externals[base_item_fid - 1])
        fi_item.path = new_item_hex
        ggm_sf.externals.append(fi_item)
        new_fid = len(ggm_sf.externals)

        fi_pref = copy.copy(ggm_sf.externals[base_prefab_fid - 1])
        fi_pref.path = new_prefab_hex
        ggm_sf.externals.append(fi_pref)
        new_pf_fid = len(ggm_sf.externals)

        rm["m_Container"].append((spec["res_key"], {"m_FileID": new_fid, "m_PathID": base_item_pid}))

        fid_remap = {
            base_item_fid: new_fid,
            base_prefab_fid: new_pf_fid,
            orig_atlas_fid: new_atlas_fid,
        }
        if orig_anim_fid is not None:
            fid_remap[orig_anim_fid] = new_anim_fid
        if orig_audio_fid is not None:
            fid_remap[orig_audio_fid] = new_audio_fid

        deps_added = 0
        for dep in orig_deps:
            obj_fid = dep["m_Object"]["m_FileID"]
            if obj_fid in (base_item_fid, base_prefab_fid):
                rm["m_DependentAssets"].append({
                    "m_Object": {"m_FileID": fid_remap[obj_fid], "m_PathID": dep["m_Object"]["m_PathID"]},
                    "m_Dependencies": [
                        {"m_FileID": fid_remap.get(d["m_FileID"], d["m_FileID"]), "m_PathID": d["m_PathID"]}
                        for d in dep["m_Dependencies"]
                    ],
                })
                deps_added += 1

        manifest.append({
            "res_key": spec["res_key"],
            "go_name": spec["go_name"],
            "title": spec["title"],
            "cost": spec["cost"],
            "type": 0,
            "atlas_file": new_atlas_hex,
            "atlas_fid": new_atlas_fid,
            "anim_file": new_anim_hex,
            "anim_fid": new_anim_fid,
            "audio_file": new_audio_hex,
            "audio_fid": new_audio_fid,
            "audio_resource": new_res_name,
            "audio_bytes": audio_sz,
            "item_file": new_item_hex,
            "prefab_file": new_prefab_hex,
            "ggm_fid": new_fid,
            "ggm_prefab_fid": new_pf_fid,
            "deps_added": deps_added,
        })
        print(f"OK {spec['res_key']:18s} '{spec['title']:22s}' ${spec['cost']:4d} audio={new_res_name[:8]}.res ({audio_sz}B)")

    rm["m_Container"].sort(key=lambda kv: kv[0])
    rm_obj.save_typetree(rm)
    ggm_out = ggm_sf.save()
    with open(os.path.join(OUT_DATA, "globalgamemanagers"), "wb") as f:
        f.write(ggm_out)

    # Round-trip verify globalgamemanagers
    ggm_chk = UnityPy.load(ggm_out)
    ggm_csf = list(ggm_chk.files.values())[0]
    rm_chk = [o for o in ggm_chk.objects if o.type.name == "ResourceManager"][0].read_typetree()
    keys_chk = [k for k, _ in rm_chk["m_Container"]]
    assert keys_chk == sorted(keys_chk)
    cmap_chk = dict(rm_chk["m_Container"])
    for m in manifest:
        assert ggm_csf.externals[cmap_chk[m["res_key"]]["m_FileID"] - 1].path == m["item_file"]
        assert ggm_csf.externals[m["atlas_fid"] - 1].path == m["atlas_file"]
        assert ggm_csf.externals[m["anim_fid"] - 1].path == m["anim_file"]
        assert ggm_csf.externals[m["audio_fid"] - 1].path == m["audio_file"]
        assert os.path.exists(os.path.join(OUT_DATA, m["audio_resource"]))
    print(f"\nOK globalgamemanagers: {len(ggm_out)} B ({len(ggm_csf.externals)} externals, {len(rm_chk['m_Container'])} container, {len(rm_chk['m_DependentAssets'])} deps)")

    with open(os.path.join(OUT_ROOT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

if __name__ == "__main__":
    main()

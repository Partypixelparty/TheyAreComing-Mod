# -*- coding: utf-8 -*-
"""Curated Elite 48-Entity Re-TACCED Roster (True TAC-10 Quality Standard).

  10 TAC Vault Prototypes + 12 Elite Firearms + 8 Elite Melee + 6 Elite Suits
  + 6 Elite Tools + 3 Elite Pets/Support + 3 Iconic Sector-07 Infected = 48 entities.

Every single entity has:
  - Hand-crafted 2x HD pixel art (zero lazy recolors, zero duplicate filler variants)
  - From-scratch hand-tuned ABSOLUTE stats (zero percentage multipliers)
  - Custom BulletShell casings + 3-channel muzzle/glow/shell FX on every firearm
  - Dedicated AnimatorController & FMOD-verified FSB5 audio

Everything here reads from mod_build/orig/base.apk and never writes to it.
"""
import io
import os
import struct
import zipfile

import UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG_BASE_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
SPRITE_DIR = os.path.join(ROOT, "mod_build", "custom_sprites")
ELITE_SPRITE_DIR = os.path.join(SPRITE_DIR, "elite")
EXP_SPRITE_DIR = ELITE_SPRITE_DIR  # backwards-compatible alias
AUDIO_DIR = os.path.join(ROOT, "mod_build", "custom_audio")
DOCS_IMG = os.path.join(ROOT, "docs", "images")

WEAPON_ATLAS_ORIG = "f82e09f3a5d69a74482c7ada06376c72"
TOOLS_ATLAS_ORIG = "22c23957eebc47345b7a05851b49d74f"
PLAYERBODY_ATLAS_ORIG = "6cef6c6eb14bcaa4596a4bd56ede896c"
DOGCLAF_ATLAS_ORIG = "2a3cee1b49334f94893d2cc4200da570"
WEAPON_ANIM_ORIG = "e94ba2f86cb459b4c8a8e592191d86e9"

EXCL_ROLES = {"BulletFire", "Glow", "BulletShell", "Placeholder", "Flash", "Light", "Laser"}


def excluded_sprite_name(nm: str) -> bool:
    return nm.startswith("Bullet") or nm == "Dot" or nm.startswith("MagazineEmpty") or nm == "Tools_14"


def exp_res_suffix(suf: str) -> str:
    """Container key suffix — strictly lowercase, no underscore, matches go_name.lower()."""
    return "exp" + suf.lower()


def exp_go_name(suf: str) -> str:
    """Unity GameObject root name — matches res_suffix case-insensitively like TacVortex/tacvortex."""
    s = suf.lower()
    return "Exp" + s[0].upper() + s[1:]


# ---------------------------------------------------------------------------
# TAC 10 Vault Prototypes — shop unlock days (stats/sprites/audio 100% preserved)
# ---------------------------------------------------------------------------
TAC_DAYS = {
    "tacbreach":   5,
    "tacwraith":   6,
    "tacspectre":  7,
    "tacphantom":  8,
    "tacvortex":   9,
    "tacnova":     9,
    "tacrail":    10,
    "tacaegis":   11,
    "tachyperion": 12,
    "tactitan":   16,
}

TAC_KEYS = [
    "tacvortex", "tacbreach", "tacaegis", "tacrail", "tacspectre",
    "tacwraith", "tactitan", "tacphantom", "tacnova", "tachyperion",
]

# ---------------------------------------------------------------------------
# 12 Hand-Crafted Elite Firearms & Bows (100% from-scratch ABSOLUTE stats & FX)
# ---------------------------------------------------------------------------
ELITE_WEAPONS = [
    {
        "suffix": "p9",
        "base": "glock17",
        "title": "Kestrel-9 Tactical",
        "arch": "pistol",
        "audio": "pistol",
        "cost": 550,
        "day": 1,
        "weight": 1.1,
        "reload_speed": 1.35,
        "cock_speed": 1.35,
        "flash_color": (1.0, 0.88, 0.56, 1.0),
        "glow_color":  (0.95, 0.72, 0.32, 0.36),
        "shell_color": (0.94, 0.86, 0.62, 1.0),
        "weapon": dict(damage=4.8, recoil=4.2, shakePower=0.75, capacity=19, automatic=0,
                       reloadTime=3.8, rpm=820.0, penetration=35.0, stoppingPower=42.0,
                       burstCount=0, damageRange=18.0),
    },
    {
        "suffix": "sheriff",
        "base": "remington870",
        "title": "Precinct-9 Breacher",
        "arch": "shotgun",
        "audio": "pump",
        "cost": 900,
        "day": 2,
        "weight": 3.5,
        "reload_speed": 1.35,
        "cock_speed": 1.35,
        "flash_color": (1.0, 0.62, 0.28, 1.0),
        "glow_color":  (1.0, 0.48, 0.18, 0.44),
        "shell_color": (0.95, 0.34, 0.34, 1.0),
        "weapon": dict(damage=5.2, recoil=10.5, shakePower=2.4, capacity=6, automatic=0,
                       reloadTime=4.2, rpm=135.0, penetration=45.0, stoppingPower=155.0,
                       burstCount=6, damageRange=16.5),
    },
    {
        "suffix": "chicago",
        "base": "m1928",
        "title": "Chicago Typewriter",
        "arch": "smg",
        "audio": "smg",
        "cost": 1950,
        "day": 4,
        "weight": 4.7,
        "reload_speed": 1.25,
        "cock_speed": 1.30,
        "flash_color": (1.0, 0.84, 0.44, 1.0),
        "glow_color":  (1.0, 0.70, 0.28, 0.40),
        "shell_color": (0.98, 0.84, 0.44, 1.0),
        "weapon": dict(damage=5.2, recoil=4.4, shakePower=1.1, capacity=42, automatic=1,
                       reloadTime=4.5, rpm=810.0, penetration=40.0, stoppingPower=58.0,
                       burstCount=0, damageRange=19.0),
    },
    {
        "suffix": "basilisk",
        "base": "deserteagle",
        "title": "Basilisk .50 AE",
        "arch": "pistol",
        "audio": "magnum",
        "cost": 2200,
        "day": 5,
        "weight": 1.8,
        "reload_speed": 1.30,
        "cock_speed": 1.30,
        "flash_color": (1.0, 0.74, 0.36, 1.0),
        "glow_color":  (1.0, 0.56, 0.22, 0.46),
        "shell_color": (1.0, 0.86, 0.42, 1.0),
        "weapon": dict(damage=12.5, recoil=13.0, shakePower=2.5, capacity=8, automatic=0,
                       reloadTime=4.0, rpm=390.0, penetration=175.0, stoppingPower=210.0,
                       burstCount=0, damageRange=21.0),
    },
    {
        "suffix": "goliath",
        "base": "m500",
        "title": "Goliath .500 Hunter",
        "arch": "revolver",
        "audio": "heavy50",
        "cost": 2500,
        "day": 7,
        "weight": 2.1,
        "reload_speed": 1.25,
        "cock_speed": 1.30,
        "flash_color": (1.0, 0.68, 0.28, 1.0),
        "glow_color":  (1.0, 0.52, 0.18, 0.50),
        "shell_color": (0.98, 0.76, 0.38, 1.0),
        "weapon": dict(damage=16.0, recoil=17.0, shakePower=2.8, capacity=5, automatic=0,
                       reloadTime=4.4, rpm=260.0, penetration=260.0, stoppingPower=290.0,
                       burstCount=0, damageRange=23.0),
    },
    {
        "suffix": "falcon",
        "base": "m4",
        "title": "Falcon-C4 Operator",
        "arch": "rifle",
        "audio": "carbine",
        "cost": 3100,
        "day": 9,
        "weight": 2.9,
        "reload_speed": 1.35,
        "cock_speed": 1.35,
        "flash_color": (1.0, 0.82, 0.42, 1.0),
        "glow_color":  (1.0, 0.66, 0.24, 0.40),
        "shell_color": (0.96, 0.80, 0.48, 1.0),
        "weapon": dict(damage=7.2, recoil=5.0, shakePower=1.1, capacity=34, automatic=1,
                       reloadTime=3.9, rpm=810.0, penetration=115.0, stoppingPower=115.0,
                       burstCount=0, damageRange=23.0),
    },
    {
        "suffix": "marauder",
        "base": "benellim4",
        "title": "Marauder M4 Combat",
        "arch": "shotgun",
        "audio": "pump",
        "cost": 4200,
        "day": 9,
        "weight": 3.8,
        "reload_speed": 1.35,
        "cock_speed": 1.35,
        "flash_color": (1.0, 0.70, 0.32, 1.0),
        "glow_color":  (1.0, 0.54, 0.20, 0.46),
        "shell_color": (0.92, 0.80, 0.56, 1.0),
        "weapon": dict(damage=6.4, recoil=10.0, shakePower=2.2, capacity=7, automatic=1,
                       reloadTime=4.1, rpm=210.0, penetration=90.0, stoppingPower=195.0,
                       burstCount=7, damageRange=17.5),
    },
    {
        "suffix": "ural",
        "base": "akm",
        "title": "Ural-74M Recon",
        "arch": "rifle",
        "audio": "battlerifle",
        "cost": 2850,
        "day": 10,
        "weight": 3.5,
        "reload_speed": 1.30,
        "cock_speed": 1.30,
        "flash_color": (0.96, 0.78, 0.40, 1.0),
        "glow_color":  (0.62, 0.96, 0.68, 0.36),
        "shell_color": (0.88, 0.60, 0.36, 1.0),
        "weapon": dict(damage=8.8, recoil=9.5, shakePower=1.3, capacity=32, automatic=1,
                       reloadTime=4.2, rpm=660.0, penetration=145.0, stoppingPower=140.0,
                       burstCount=0, damageRange=24.0),
    },
    {
        "suffix": "ironwall",
        "base": "m240l",
        "title": "Ironwall-240 GPMG",
        "arch": "lmg",
        "audio": "lmg",
        "cost": 7400,
        "day": 13,
        "weight": 9.4,
        "reload_speed": 1.25,
        "cock_speed": 1.30,
        "flash_color": (1.0, 0.86, 0.44, 1.0),
        "glow_color":  (1.0, 0.74, 0.28, 0.44),
        "shell_color": (0.98, 0.84, 0.42, 1.0),
        "weapon": dict(damage=9.2, recoil=11.5, shakePower=1.7, capacity=120, automatic=1,
                       reloadTime=5.2, rpm=800.0, penetration=185.0, stoppingPower=145.0,
                       burstCount=0, damageRange=24.0),
    },
    {
        "suffix": "ravenbow",
        "base": "bow2",
        "title": "Raven Carbon Bow",
        "arch": "bow",
        "audio": "bow_med",
        "cost": 14500,
        "day": 18,
        "weight": 2.0,
        "reload_speed": 1.25,
        "cock_speed": 1.25,
        "flash_color": (0.48, 0.98, 0.68, 1.0),
        "glow_color":  (0.32, 0.90, 0.56, 0.40),
        "shell_color": (0.56, 0.96, 0.72, 1.0),
        "weapon": dict(damage=265.0, recoil=3.8, shakePower=0.35, capacity=1, automatic=0,
                       reloadTime=4.6, rpm=135.0, penetration=420.0, stoppingPower=160.0,
                       burstCount=0, damageRange=28.0),
    },
    {
        "suffix": "ironclad",
        "base": "flintmk1",
        "title": "Ironclad .50 BMG",
        "arch": "sniper",
        "audio": "sniper",
        "cost": 31000,
        "day": 22,
        "weight": 11.2,
        "reload_speed": 1.25,
        "cock_speed": 1.30,
        "flash_color": (1.0, 0.64, 0.26, 1.0),
        "glow_color":  (0.56, 0.92, 1.0, 0.50),
        "shell_color": (1.0, 0.74, 0.36, 1.0),
        "weapon": dict(damage=68.0, recoil=16.5, shakePower=3.1, capacity=10, automatic=0,
                       reloadTime=4.8, rpm=175.0, penetration=1450.0, stoppingPower=420.0,
                       burstCount=0, damageRange=36.0),
    },
    {
        "suffix": "dragon",
        "base": "flamethrower2",
        "title": "Foundry Incinerator",
        "arch": "flamer",
        "audio": "flamer",
        "cost": 36500,
        "day": 35,
        "weight": 8.4,
        "reload_speed": 1.25,
        "cock_speed": 1.25,
        "flash_color": (1.0, 0.52, 0.16, 1.0),
        "glow_color":  (1.0, 0.40, 0.10, 0.55),
        "shell_color": (1.0, 0.72, 0.24, 1.0),
        "weapon": dict(damage=5.4, recoil=0.0, shakePower=0.35, capacity=65, automatic=1,
                       reloadTime=5.0, rpm=560.0, penetration=420.0, stoppingPower=135.0,
                       burstCount=0, damageRange=18.5),
    },
]
assert len(ELITE_WEAPONS) == 12

# ---------------------------------------------------------------------------
# 8 Hand-Crafted Elite Melee Weapons — ABSOLUTE (damage, range, knockback)
# ---------------------------------------------------------------------------
ELITE_MELEE = [
    ("pryking",   "crowbar",     "Foundry Prybar",           "melee_metal",  420,  1, (14.0, 0.55,  68.0)),
    ("bowie",     "combatknife", "Sector-7 Bowie",           "melee_slash", 1200,  3, (25.0, 0.56,  18.0)),
    ("forgemaul", "hammer",      "Anvil Sledge",             "melee_blunt", 1050,  5, (21.0, 0.40, 260.0)),
    ("bearded",   "vikingaxe",   "Ironwood Bearded Axe",     "melee_chop",  2300,  8, (27.0, 0.42,  82.0)),
    ("ripper",    "chainsaw",    "Hazard Ripper Saw",        "melee_saw",   4200, 12, (38.0, 0.88,  95.0)),
    ("odachi",    "muramasa",    "Crimson Odachi",           "melee_slash",17500, 19, (48.0, 1.12,  65.0)),
    ("obsidian",  "darksaber",   "Obsidian Resonance Blade", "melee_energy",21000, 26, (56.0, 1.30, 185.0)),
    ("halberd",   "spear2",      "Site-09 Halberd",          "melee_chop", 20500, 30, (42.0, 1.05,  95.0)),
]
assert len(ELITE_MELEE) == 8

# ---------------------------------------------------------------------------
# 6 Hand-Crafted Elite Combat Suits — ABSOLUTE (armor, strength, speed, kick, vres)
# ---------------------------------------------------------------------------
ELITE_SUITS = [
    ("scavenger",  "survivorsuit",         "Highway Scavenger Coat",   "step_light",   380,  1, ( 60.0, 0.5,  0.12, 0, 0.10)),
    ("precinct",   "riotsuit",             "Precinct-9 Riot Armor",    "step_heavy",  2100,  7, (475.0, 0.5, -0.05, 1, 0.25)),
    ("cbrn",       "militarychemicalsuit", "SPECTER CBRN Rig",         "step_tac",    3200, 10, (375.0, 0.5,  0.04, 0, 0.99)),
    ("titanexo",   "poweredsuit",          "Site-09 Exo Frame",        "step_heavy", 11500, 15, (620.0, 7.5,  0.05, 1, 0.30)),
    ("nightwatch", "azsuit",               "Nightwatch Ballistic Suit","step_heavy", 12000, 18, (820.0, 1.0, -0.18, 1, 0.50)),
    ("bastion",    "juggernautsuit",       "Bastion EOD Juggernaut",   "step_heavy", 21500, 28, (1520.0, 1.5, -1.10, 2, 0.45)),
]
assert len(ELITE_SUITS) == 6

# ---------------------------------------------------------------------------
# 6 Hand-Crafted Elite Tactical Tools (zero walls/turrets)
# ---------------------------------------------------------------------------
ELITE_TOOLS = [
    ("caltrops",   "banana",     "Steel Caltrop Pouch",    "tool_pop",     260,  1, 1.20),
    ("wristpad",   "smartwatch", "Site-09 Telemetry Pad",  "tool_beep",   1200,  3, 1.00),
    ("jawtrap",    "animaltrap", "Serrated Bear Trap",     "tool_metal",  1150,  6, 1.25),
    ("buzzsaw",    "groundsaw",  "Foundry Floor Saw",      "tool_saw",    3500,  9, 1.22),
    ("thermite",   "molotov",    "Thermite Breach Charge", "tool_flame",  1500, 13, 1.35),
    ("smokeflare", "airsupport", "Artillery Signal Flare", "tool_strike", 3100, 14, 1.25),
]
assert len(ELITE_TOOLS) == 6

# ---------------------------------------------------------------------------
# 3 Hand-Crafted Elite Pets & Support Units
# ---------------------------------------------------------------------------
ELITE_PETS = [
    ("rex",     "pet1",   "Rex (Precinct-9 K9)",  "pet_dog",     2500,  5, 1.20),
    ("hawkeye", "drone1", "Hawkeye Recon Drone",  "pet_drone",  25500, 20, 1.22),
    ("longbow", "mortar", "Site-09 Auto-Mortar",  "pet_mortar", 39500, 34, 1.20),
]
assert len(ELITE_PETS) == 3

# ---------------------------------------------------------------------------
# 3 Iconic Sector-07 Infected & Apex Boss — ABSOLUTE (day, hp, dmg, money, speed, weight, scale)
# ---------------------------------------------------------------------------
ELITE_ZOMBIES = [
    ("shieldhusk",   "zombieshieldwalking",    "Precinct-9 Shield Husk", "zmb_armor", 12, (280.0, 48.0,  95, 1.02), None, 1.00, (56, 118, 128)),
    ("toxictrooper", "zombiegearvomiter",      "Orphanage Sump Trooper", "zmb_spit",  16, (290.0, 52.0, 105, 1.04), None, 1.00, (88, 124, 72)),
    ("overlord",     "zombieheavygearwalking", "Overlord Dreadnought",   "zmb_heavy", 10, (1050.0, 92.0, 350, 0.86), 1,    1.26, (152, 48, 54)),
]
assert len(ELITE_ZOMBIES) == 3


# ---------------------------------------------------------------------------
# Unity helpers
# ---------------------------------------------------------------------------
def read_str(buf: bytes, off: int):
    ln = struct.unpack_from("<i", buf, off)[0]
    s = buf[off + 4: off + 4 + ln].decode("utf-8")
    return s, (off + 4 + ln + 3) & ~3


def pack_str(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack("<i", len(b)) + b + b"\x00" * ((4 - len(b) % 4) % 4)


def parse_item_mb(rd: bytes):
    d = {}
    d["mname"], p = read_str(rd, 28)
    d["title"], p = read_str(rd, p)
    d["cost"], d["bad"], d["uad"], d["show"] = struct.unpack_from("<iiiB3x", rd, p); p += 16
    d["weight"], d["type"], d["tur"] = struct.unpack_from("<fiB3x", rd, p); p += 12
    d["pf_fid"], d["pf_pid"], d["rq_fid"], d["rq_pid"] = struct.unpack_from("<iqiq", rd, p); p += 24
    d["desc"], p = read_str(rd, p)
    d["lim"], d["qty"], d["prio"] = struct.unpack_from("<iii", rd, p); p += 12
    assert p == len(rd), f"Item MB parse {p} != {len(rd)}"
    return d


def build_item_mb(rd: bytes, title, desc, cost, day, weight=None, **over):
    d = parse_item_mb(rd)
    out = bytearray(rd[:28])
    out += pack_str(d["mname"])
    out += pack_str(title)
    out += struct.pack("<iiiB3x", int(cost), int(day), int(over.get("uad", 0)), int(over.get("show", 1)))
    out += struct.pack("<fiB3x", float(weight if weight is not None else d["weight"]),
                       int(over.get("type", d["type"])), int(over.get("tur", d["tur"])))
    out += struct.pack("<iqiq", d["pf_fid"], d["pf_pid"], 0, 0)
    out += pack_str(desc)
    out += struct.pack("<iii", int(over.get("lim", d["lim"])), int(over.get("qty", d["qty"])), int(over.get("prio", d["prio"])))
    return bytes(out)


class Base:
    """Lazy access to the original base.apk asset files."""

    def __init__(self):
        self.z = zipfile.ZipFile(ORIG_BASE_APK)
        raw = self.z.read("assets/bin/Data/globalgamemanagers")
        self.ggm_env = UnityPy.load(raw)
        self.ggm_sf = list(self.ggm_env.files.values())[0]
        self.rm_obj = [o for o in self.ggm_env.objects if o.type.name == "ResourceManager"][0]
        self.rm = self.rm_obj.read_typetree()
        self.cmap = {k: v for k, v in self.rm["m_Container"]}
        self._atlas = {}
        self._sa0_raw = None

    def read(self, path):
        return self.z.read(f"assets/bin/Data/{path}")

    def read_sharedassets0(self):
        if self._sa0_raw is None:
            splits = sorted(
                [n for n in self.z.namelist() if n.startswith("assets/bin/Data/sharedassets0.assets")],
                key=lambda s: int(s.split(".split")[1]) if ".split" in s else -1,
            )
            self._sa0_raw = b"".join(self.z.read(n) for n in splits)
        return self._sa0_raw

    def load(self, path):
        env = UnityPy.load(self.read(path))
        return env, list(env.files.values())[0]

    def load_dogclaf(self):
        env = UnityPy.Environment()
        env.load_file(io.BytesIO(self.read_sharedassets0()), name="sharedassets0.assets")
        env.load_file(io.BytesIO(self.read(DOGCLAF_ATLAS_ORIG)), name=DOGCLAF_ATLAS_ORIG)
        return env, env.files[DOGCLAF_ATLAS_ORIG], env.files["sharedassets0.assets"]

    def ggm_path(self, key):
        ent = self.cmap[key]
        return self.ggm_sf.externals[ent["m_FileID"] - 1].path, ent["m_PathID"]

    def atlas_info(self, atlas_hex):
        if atlas_hex not in self._atlas:
            if atlas_hex == DOGCLAF_ATLAS_ORIG:
                _, sf, _ = self.load_dogclaf()
                objs = list(sf.objects.values())
            else:
                env, _ = self.load(atlas_hex)
                objs = list(env.objects)
            rects, names, imgs = {}, {}, {}
            for o in objs:
                if o.type.name == "Sprite":
                    sp = o.read()
                    tt = o.read_typetree()
                    r = tt["m_Rect"]
                    rects[o.path_id] = (int(round(r["width"])), int(round(r["height"])))
                    names[o.path_id] = tt["m_Name"]
                    try:
                        imgs[o.path_id] = sp.image.convert("RGBA")
                    except Exception:
                        imgs[o.path_id] = None
            self._atlas[atlas_hex] = (rects, names, imgs)
        return self._atlas[atlas_hex]

    def item_files(self, base_item):
        ipath, ipid = self.ggm_path("items/" + base_item)
        ienv, isf = self.load(ipath)
        mb = [o for o in ienv.objects if o.type.name == "MonoBehaviour"][0]
        d = parse_item_mb(mb.get_raw_data())
        ppath = isf.externals[d["pf_fid"] - 1].path
        return ipath, ipid, ppath

    def discover(self, base_item, allowed_atlases=None):
        if allowed_atlases is None:
            allowed_atlases = (WEAPON_ATLAS_ORIG, TOOLS_ATLAS_ORIG, PLAYERBODY_ATLAS_ORIG, DOGCLAF_ATLAS_ORIG)
        ipath, _, ppath = self.item_files(base_item)
        ienv, isf = self.load(ipath)
        penv, psf = self.load(ppath)
        iexts = [e.path for e in isf.externals]
        pexts = [e.path for e in psf.externals]
        all_exts = set(iexts) | set(pexts)
        atlas = next((a for a in allowed_atlases if a in all_exts), None)
        if atlas is None:
            return None, {}, set()
        rects, names, _ = self.atlas_info(atlas)
        painted, referenced = {}, set()
        for env, exts, src in ((penv, pexts, "prefab"), (ienv, iexts, "item")):
            if atlas not in exts:
                continue
            afid = exts.index(atlas) + 1
            objs = {o.path_id: o for o in env.objects}
            for o in env.objects:
                if o.type.name != "SpriteRenderer":
                    continue
                tt = o.read_typetree()
                sp = tt["m_Sprite"]
                if sp["m_FileID"] != afid or sp["m_PathID"] not in rects:
                    continue
                pid = sp["m_PathID"]
                referenced.add(pid)
                role = objs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
                nm = names[pid]
                if role in EXCL_ROLES or excluded_sprite_name(nm):
                    continue
                if pid not in painted:
                    w, h = rects[pid]
                    painted[pid] = (role if src == "prefab" else "Icon", nm, 2 * w, 2 * h)
        return atlas, painted, referenced

    def discover_zombie_dogclaf(self, base_zombie):
        zpath, _ = self.ggm_path("zombies/" + base_zombie)
        zenv, zsf = self.load(zpath)
        zexts = [e.path for e in zsf.externals]
        if DOGCLAF_ATLAS_ORIG not in zexts:
            return None, {}, set()
        rects, names, _ = self.atlas_info(DOGCLAF_ATLAS_ORIG)
        afid = zexts.index(DOGCLAF_ATLAS_ORIG) + 1
        objs = {o.path_id: o for o in zenv.objects}
        painted, referenced = {}, set()
        for o in zenv.objects:
            if o.type.name != "SpriteRenderer":
                continue
            tt = o.read_typetree()
            sp = tt["m_Sprite"]
            if sp["m_FileID"] != afid or sp["m_PathID"] not in rects:
                continue
            pid = sp["m_PathID"]
            referenced.add(pid)
            role = objs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
            nm = names[pid]
            if pid not in painted:
                w, h = rects[pid]
                painted[pid] = (role, nm, 2 * w, 2 * h)
        return DOGCLAF_ATLAS_ORIG, painted, referenced

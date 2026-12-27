# -*- coding: utf-8 -*-
"""Hand-Crafted 106-Entity Re-TAC Roster (True TAC-10 Quality Standard).

  10 TAC Vault Prototypes + 12 Elite Firearms + 24 Real-World Firearms (46 weapons)
  + 20 Hand-Pixelled Melee Weapons (8 Elite + 12 Real-World)
  + 12 Combat Suits (6 Elite + 6 Real-World)
  + 14 Tactical Tools (6 Elite + 8 Real-World)
  + 3  Pets & Support Units
  + 11 Realistic, Gritty, Lore-Integrated Zombies & Apex Boss
  = 106 Total Entities (95 Shop Items + 11 Zombies).

Every single entity has:
  - Hand-crafted 2x HD pixel art from scratch (zero lazy recolors, zero vanilla copies)
  - From-scratch hand-tuned ABSOLUTE stats (zero percentage multipliers)
  - Custom BulletShell casings + 3-channel muzzle/glow/shell FX on every firearm
  - Dedicated AnimatorController & FMOD-verified FSB5 audio
  - Clean item names & immersive lore descriptions (zero sector/faction prefix tags)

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


def _w(suffix, base, title, arch, audio, cost, day, weight, rspd, cspd, flash, glow, shell, **wpn):
    return {
        "suffix": suffix, "base": base, "title": title, "arch": arch, "audio": audio,
        "cost": cost, "day": day, "weight": weight, "reload_speed": rspd, "cock_speed": cspd,
        "flash_color": flash, "glow_color": glow, "shell_color": shell, "weapon": wpn,
    }


# ---------------------------------------------------------------------------
# 36 Hand-Crafted Firearms & Bows (12 Elite + 24 Real-World) — ABSOLUTE stats
# ---------------------------------------------------------------------------
ELITE_WEAPONS = [
    # --- 12 Elite Tactical Firearms & Bow ---
    _w("p9", "glock17", "Kestrel-9 Tactical", "pistol", "pistol", 550, 1, 1.1, 1.35, 1.35,
       (1.0, 0.88, 0.56, 1.0), (0.95, 0.72, 0.32, 0.36), (0.94, 0.86, 0.62, 1.0),
       damage=4.8, recoil=4.2, shakePower=0.75, capacity=19, automatic=0, reloadTime=3.8, rpm=820.0,
       penetration=35.0, stoppingPower=42.0, burstCount=0, damageRange=18.0),
    _w("sheriff", "remington870", "M870 Police", "shotgun", "pump", 900, 2, 3.5, 1.35, 1.35,
       (1.0, 0.62, 0.28, 1.0), (1.0, 0.48, 0.18, 0.44), (0.95, 0.34, 0.34, 1.0),
       damage=5.2, recoil=10.5, shakePower=2.4, capacity=6, automatic=0, reloadTime=4.2, rpm=135.0,
       penetration=45.0, stoppingPower=155.0, burstCount=6, damageRange=16.5),
    _w("chicago", "m1928", "Chicago Typewriter", "smg", "smg", 1950, 4, 4.7, 1.25, 1.30,
       (1.0, 0.84, 0.44, 1.0), (1.0, 0.70, 0.28, 0.40), (0.98, 0.84, 0.44, 1.0),
       damage=5.2, recoil=4.4, shakePower=1.1, capacity=42, automatic=1, reloadTime=4.5, rpm=810.0,
       penetration=40.0, stoppingPower=58.0, burstCount=0, damageRange=19.0),
    _w("basilisk", "deserteagle", "Basilisk .50 AE", "pistol", "magnum", 2200, 5, 1.8, 1.30, 1.30,
       (1.0, 0.74, 0.36, 1.0), (1.0, 0.56, 0.22, 0.46), (1.0, 0.86, 0.42, 1.0),
       damage=12.5, recoil=13.0, shakePower=2.5, capacity=8, automatic=0, reloadTime=4.0, rpm=390.0,
       penetration=175.0, stoppingPower=210.0, burstCount=0, damageRange=21.0),
    _w("goliath", "m500", "Goliath .500 Hunter", "revolver", "heavy50", 2500, 7, 2.1, 1.25, 1.30,
       (1.0, 0.68, 0.28, 1.0), (1.0, 0.52, 0.18, 0.50), (0.98, 0.76, 0.38, 1.0),
       damage=16.0, recoil=17.0, shakePower=2.8, capacity=5, automatic=0, reloadTime=4.4, rpm=260.0,
       penetration=260.0, stoppingPower=290.0, burstCount=0, damageRange=23.0),
    _w("falcon", "m4", "Falcon-C4 Operator", "rifle", "carbine", 3100, 9, 2.9, 1.35, 1.35,
       (1.0, 0.82, 0.42, 1.0), (1.0, 0.66, 0.24, 0.40), (0.96, 0.80, 0.48, 1.0),
       damage=7.2, recoil=5.0, shakePower=1.1, capacity=34, automatic=1, reloadTime=3.9, rpm=810.0,
       penetration=115.0, stoppingPower=115.0, burstCount=0, damageRange=23.0),
    _w("marauder", "benellim4", "Marauder M4 Combat", "shotgun", "pump", 4200, 9, 3.8, 1.35, 1.35,
       (1.0, 0.70, 0.32, 1.0), (1.0, 0.54, 0.20, 0.46), (0.92, 0.80, 0.56, 1.0),
       damage=6.4, recoil=10.0, shakePower=2.2, capacity=7, automatic=1, reloadTime=4.1, rpm=210.0,
       penetration=90.0, stoppingPower=195.0, burstCount=7, damageRange=17.5),
    _w("ural", "akm", "Ural-74M Recon", "rifle", "battlerifle", 2850, 10, 3.5, 1.30, 1.30,
       (0.96, 0.78, 0.40, 1.0), (0.96, 0.68, 0.32, 0.36), (0.88, 0.60, 0.36, 1.0),
       damage=8.8, recoil=9.5, shakePower=1.3, capacity=32, automatic=1, reloadTime=4.2, rpm=660.0,
       penetration=145.0, stoppingPower=140.0, burstCount=0, damageRange=24.0),
    _w("ironwall", "m240l", "Ironwall-240 GPMG", "lmg", "lmg", 7400, 13, 9.4, 1.25, 1.30,
       (1.0, 0.86, 0.44, 1.0), (1.0, 0.74, 0.28, 0.44), (0.98, 0.84, 0.42, 1.0),
       damage=9.2, recoil=11.5, shakePower=1.7, capacity=120, automatic=1, reloadTime=5.2, rpm=800.0,
       penetration=185.0, stoppingPower=145.0, burstCount=0, damageRange=24.0),
    _w("ravenbow", "bow", "Raven Carbon Bow", "bow", "bow_med", 2400, 7, 2.0, 1.25, 1.25,
       (0.48, 0.98, 0.68, 1.0), (0.32, 0.90, 0.56, 0.40), (0.56, 0.96, 0.72, 1.0),
       damage=9.5, recoil=3.5, shakePower=0.30, capacity=1, automatic=0, reloadTime=4.2, rpm=140.0,
       penetration=55.0, stoppingPower=48.0, burstCount=0, damageRange=24.0),
    _w("ironclad", "flintmk1", "Ironclad .50 BMG", "sniper", "sniper", 31000, 22, 11.2, 1.25, 1.30,
       (1.0, 0.64, 0.26, 1.0), (0.92, 0.68, 0.36, 0.48), (1.0, 0.74, 0.36, 1.0),
       damage=68.0, recoil=16.5, shakePower=3.1, capacity=10, automatic=0, reloadTime=4.8, rpm=175.0,
       penetration=1450.0, stoppingPower=420.0, burstCount=0, damageRange=36.0),
    _w("dragon", "flamethrower2", "M2 Incinerator", "flamer", "flamer", 36500, 35, 8.4, 1.25, 1.25,
       (1.0, 0.52, 0.16, 1.0), (1.0, 0.40, 0.10, 0.55), (1.0, 0.72, 0.24, 1.0),
       damage=5.4, recoil=0.0, shakePower=0.35, capacity=65, automatic=1, reloadTime=5.0, rpm=560.0,
       penetration=420.0, stoppingPower=135.0, burstCount=0, damageRange=18.5),

    # --- 24 Brand-New Hand-Pixelled Real-World Firearms ---
    _w("rwpython", "m686", "Colt Python .357", "revolver", "revolver", 950, 2, 1.3, 1.25, 1.30,
       (1.0, 0.76, 0.36, 1.0), (1.0, 0.58, 0.22, 0.44), (0.96, 0.82, 0.46, 1.0),
       damage=9.8, recoil=10.5, shakePower=1.9, capacity=6, automatic=0, reloadTime=4.1, rpm=310.0,
       penetration=115.0, stoppingPower=145.0, burstCount=0, damageRange=21.0),
    _w("rwm9a3", "glock17", "Beretta M9A3", "pistol", "pistol", 480, 1, 1.0, 1.35, 1.35,
       (1.0, 0.86, 0.50, 1.0), (0.95, 0.72, 0.34, 0.34), (0.94, 0.82, 0.54, 1.0),
       damage=4.5, recoil=3.8, shakePower=0.70, capacity=17, automatic=0, reloadTime=3.6, rpm=840.0,
       penetration=32.0, stoppingPower=38.0, burstCount=0, damageRange=18.0),
    _w("rwusp45", "m1911", "USP .45 Tactical", "pistol", "pistol_45", 780, 2, 1.1, 1.35, 1.35,
       (1.0, 0.80, 0.44, 1.0), (0.96, 0.64, 0.28, 0.38), (0.94, 0.80, 0.48, 1.0),
       damage=6.4, recoil=5.8, shakePower=1.05, capacity=12, automatic=0, reloadTime=3.7, rpm=680.0,
       penetration=52.0, stoppingPower=76.0, burstCount=0, damageRange=19.0),
    _w("rwskorpion", "mac11", "Skorpion vz. 61", "smg", "smg_fast", 1150, 3, 1.6, 1.35, 1.35,
       (1.0, 0.86, 0.48, 1.0), (0.96, 0.70, 0.30, 0.34), (0.94, 0.84, 0.52, 1.0),
       damage=3.6, recoil=3.6, shakePower=0.75, capacity=20, automatic=1, reloadTime=3.6, rpm=950.0,
       penetration=28.0, stoppingPower=34.0, burstCount=0, damageRange=16.5),
    _w("rwmp7", "p90", "MP7A1", "smg", "smg_fast", 2350, 6, 2.0, 1.35, 1.35,
       (1.0, 0.84, 0.46, 1.0), (0.94, 0.72, 0.34, 0.38), (0.96, 0.84, 0.50, 1.0),
       damage=5.4, recoil=4.2, shakePower=0.90, capacity=40, automatic=1, reloadTime=3.8, rpm=950.0,
       penetration=88.0, stoppingPower=62.0, burstCount=0, damageRange=20.0),
    _w("rwump45", "mp40", "UMP-45", "smg", "smg", 1650, 4, 2.5, 1.30, 1.30,
       (1.0, 0.82, 0.42, 1.0), (0.96, 0.66, 0.28, 0.38), (0.94, 0.80, 0.46, 1.0),
       damage=6.2, recoil=4.9, shakePower=1.10, capacity=25, automatic=1, reloadTime=3.9, rpm=650.0,
       penetration=52.0, stoppingPower=86.0, burstCount=0, damageRange=19.0),
    _w("rwppsh41", "m1928u", "PPSh-41", "smg", "smg_fast", 2100, 5, 3.6, 1.25, 1.25,
       (1.0, 0.82, 0.40, 1.0), (0.98, 0.66, 0.26, 0.40), (0.96, 0.82, 0.44, 1.0),
       damage=4.6, recoil=4.6, shakePower=1.00, capacity=35, automatic=1, reloadTime=4.3, rpm=980.0,
       penetration=42.0, stoppingPower=52.0, burstCount=0, damageRange=18.5),
    _w("rwsks", "m1", "SKS Carbine", "rifle", "ww2rifle", 1550, 4, 3.8, 1.25, 1.30,
       (1.0, 0.78, 0.38, 1.0), (0.98, 0.62, 0.24, 0.42), (0.92, 0.74, 0.42, 1.0),
       damage=10.8, recoil=8.2, shakePower=1.45, capacity=10, automatic=0, reloadTime=4.1, rpm=420.0,
       penetration=135.0, stoppingPower=145.0, burstCount=0, damageRange=25.0),
    _w("rwenfield", "rifle2", "Lee-Enfield No.4", "rifle", "ww2rifle", 1850, 5, 4.1, 1.25, 1.35,
       (1.0, 0.74, 0.34, 1.0), (1.0, 0.58, 0.22, 0.46), (0.96, 0.82, 0.44, 1.0),
       damage=17.5, recoil=10.5, shakePower=1.85, capacity=10, automatic=0, reloadTime=4.2, rpm=195.0,
       penetration=215.0, stoppingPower=210.0, burstCount=0, damageRange=28.0),
    _w("rwwin94", "rifle1", "Winchester 1894", "rifle", "ww2rifle", 1350, 3, 3.1, 1.30, 1.35,
       (1.0, 0.78, 0.38, 1.0), (0.98, 0.62, 0.24, 0.42), (0.98, 0.84, 0.46, 1.0),
       damage=14.2, recoil=9.0, shakePower=1.60, capacity=7, automatic=0, reloadTime=4.0, rpm=230.0,
       penetration=165.0, stoppingPower=185.0, burstCount=0, damageRange=25.0),
    _w("rwg36c", "m4", "G36C", "rifle", "carbine", 2950, 8, 2.8, 1.35, 1.35,
       (1.0, 0.84, 0.44, 1.0), (0.96, 0.68, 0.28, 0.40), (0.96, 0.82, 0.46, 1.0),
       damage=6.9, recoil=4.7, shakePower=1.05, capacity=30, automatic=1, reloadTime=3.8, rpm=780.0,
       penetration=108.0, stoppingPower=110.0, burstCount=0, damageRange=22.5),
    _w("rwfnfal", "scarh", "FN FAL", "rifle", "battlerifle", 4650, 11, 4.3, 1.25, 1.30,
       (1.0, 0.74, 0.32, 1.0), (1.0, 0.58, 0.20, 0.46), (0.98, 0.82, 0.42, 1.0),
       damage=12.4, recoil=10.5, shakePower=1.75, capacity=20, automatic=1, reloadTime=4.2, rpm=650.0,
       penetration=225.0, stoppingPower=195.0, burstCount=0, damageRange=26.5),
    _w("rwfamas", "aug", "FAMAS F1", "rifle", "carbine", 3400, 9, 3.6, 1.30, 1.30,
       (1.0, 0.84, 0.42, 1.0), (0.96, 0.68, 0.28, 0.40), (0.96, 0.82, 0.46, 1.0),
       damage=6.6, recoil=5.4, shakePower=1.10, capacity=25, automatic=1, reloadTime=4.0, rpm=940.0,
       penetration=105.0, stoppingPower=105.0, burstCount=0, damageRange=22.5),
    _w("rwasval", "vss", "AS VAL", "rifle", "smg_sub", 5200, 12, 2.5, 1.35, 1.35,
       (0.84, 0.90, 0.96, 0.75), (0.70, 0.78, 0.86, 0.24), (0.86, 0.74, 0.48, 1.0),
       damage=10.2, recoil=5.8, shakePower=0.95, capacity=20, automatic=1, reloadTime=3.8, rpm=880.0,
       penetration=195.0, stoppingPower=155.0, burstCount=0, damageRange=23.5),
    _w("rwm14ebr", "m16a1", "M14 EBR", "rifle", "battlerifle", 5800, 13, 5.1, 1.25, 1.30,
       (1.0, 0.76, 0.34, 1.0), (1.0, 0.60, 0.22, 0.46), (0.98, 0.84, 0.44, 1.0),
       damage=14.5, recoil=10.8, shakePower=1.80, capacity=20, automatic=0, reloadTime=4.2, rpm=460.0,
       penetration=255.0, stoppingPower=215.0, burstCount=0, damageRange=28.5),
    _w("rwspas12", "ks23", "SPAS-12", "shotgun", "pump", 3850, 9, 4.4, 1.30, 1.35,
       (1.0, 0.64, 0.28, 1.0), (1.0, 0.48, 0.18, 0.46), (0.94, 0.34, 0.34, 1.0),
       damage=7.0, recoil=11.5, shakePower=2.5, capacity=8, automatic=0, reloadTime=4.3, rpm=190.0,
       penetration=105.0, stoppingPower=225.0, burstCount=7, damageRange=17.5),
    _w("rwithaca", "remington870", "Ithaca 37 Trench", "shotgun", "pump", 1250, 3, 3.2, 1.35, 1.40,
       (1.0, 0.68, 0.30, 1.0), (1.0, 0.52, 0.20, 0.44), (0.44, 0.76, 0.48, 1.0),
       damage=5.8, recoil=10.0, shakePower=2.2, capacity=5, automatic=0, reloadTime=4.0, rpm=165.0,
       penetration=55.0, stoppingPower=170.0, burstCount=6, damageRange=16.5),
    _w("rwwin1887", "browningcitori", "Winchester 1887", "shotgun", "doublebarrel", 1600, 4, 3.4, 1.35, 1.40,
       (1.0, 0.66, 0.28, 1.0), (1.0, 0.50, 0.18, 0.46), (0.92, 0.36, 0.34, 1.0),
       damage=6.8, recoil=12.0, shakePower=2.5, capacity=5, automatic=0, reloadTime=4.2, rpm=150.0,
       penetration=70.0, stoppingPower=195.0, burstCount=7, damageRange=16.0),
    _w("rwsaiga12k", "saiga12", "Saiga-12K Tactical", "shotgun", "pump", 6400, 14, 3.9, 1.35, 1.35,
       (1.0, 0.68, 0.30, 1.0), (1.0, 0.50, 0.18, 0.48), (0.94, 0.34, 0.34, 1.0),
       damage=6.6, recoil=11.0, shakePower=2.3, capacity=10, automatic=1, reloadTime=4.1, rpm=285.0,
       penetration=115.0, stoppingPower=210.0, burstCount=7, damageRange=18.0),
    _w("rwrpd", "m1922", "RPD Machine Gun", "lmg", "lmg", 6900, 12, 7.4, 1.25, 1.30,
       (1.0, 0.82, 0.40, 1.0), (1.0, 0.68, 0.26, 0.44), (0.94, 0.78, 0.40, 1.0),
       damage=8.6, recoil=9.8, shakePower=1.55, capacity=100, automatic=1, reloadTime=5.0, rpm=720.0,
       penetration=155.0, stoppingPower=145.0, burstCount=0, damageRange=24.0),
    _w("rwmg3", "mg42", "MG3", "lmg", "minigun", 11800, 17, 11.5, 1.20, 1.25,
       (1.0, 0.84, 0.42, 1.0), (1.0, 0.70, 0.26, 0.48), (0.98, 0.84, 0.42, 1.0),
       damage=9.8, recoil=12.5, shakePower=1.85, capacity=120, automatic=1, reloadTime=5.4, rpm=1120.0,
       penetration=210.0, stoppingPower=165.0, burstCount=0, damageRange=25.5),
    _w("rwsvd", "srsa2", "SVD Dragunov", "sniper", "sniper", 7800, 14, 4.3, 1.30, 1.30,
       (1.0, 0.72, 0.30, 1.0), (1.0, 0.56, 0.20, 0.48), (0.96, 0.80, 0.42, 1.0),
       damage=28.0, recoil=12.5, shakePower=2.2, capacity=10, automatic=0, reloadTime=4.3, rpm=280.0,
       penetration=480.0, stoppingPower=275.0, burstCount=0, damageRange=32.0),
    _w("rwm200", "barrettm107", "CheyTac M200", "sniper", "sniper", 26500, 20, 13.8, 1.25, 1.30,
       (1.0, 0.68, 0.28, 1.0), (1.0, 0.52, 0.18, 0.50), (0.98, 0.82, 0.42, 1.0),
       damage=62.0, recoil=15.5, shakePower=2.9, capacity=7, automatic=0, reloadTime=4.7, rpm=165.0,
       penetration=1350.0, stoppingPower=395.0, burstCount=0, damageRange=38.0),
    _w("rwm202", "m32", "M202 FLASH", "launcher", "rocket", 24000, 19, 12.0, 1.20, 1.25,
       (1.0, 0.54, 0.18, 1.0), (1.0, 0.40, 0.12, 0.55), (0.86, 0.40, 0.34, 1.0),
       damage=44.0, recoil=14.0, shakePower=3.2, capacity=4, automatic=0, reloadTime=5.4, rpm=120.0,
       penetration=320.0, stoppingPower=360.0, burstCount=0, damageRange=28.0),

    # --- 4 Brand-New Original Custom-Animated Endgame Weapons (Native TAC Density) ---
    _w("eghydra", "minigun", "Hydra-800 Rotary Cannon", "lmg", "minigun", 32000, 25, 13.5, 1.25, 1.30,
       (1.0, 0.72, 0.30, 1.0), (1.0, 0.54, 0.18, 0.52), (0.98, 0.82, 0.42, 1.0),
       damage=11.5, recoil=-2.5, shakePower=1.35, capacity=240, automatic=1, reloadTime=5.4, rpm=2600.0,
       penetration=210.0, stoppingPower=155.0, burstCount=0, damageRange=22.0),
    _w("egvalkyrie", "bow3", "Valkyrie Arc-Bow", "bow", "helios", 39500, 28, 2.8, 1.35, 1.35,
       (0.46, 0.90, 1.0, 1.0), (0.34, 0.80, 0.98, 0.52), (0.58, 0.94, 1.0, 1.0),
       damage=18.5, recoil=5.5, shakePower=0.45, capacity=1, automatic=0, reloadTime=3.9, rpm=165.0,
       penetration=420.0, stoppingPower=180.0, burstCount=0, damageRange=32.0),
    _w("egragnarok", "rpg7", "Ragnarok Siege Launcher", "launcher", "rocket", 44000, 30, 11.0, 1.25, 1.30,
       (1.0, 0.58, 0.22, 1.0), (1.0, 0.42, 0.14, 0.58), (0.88, 0.44, 0.34, 1.0),
       damage=950.0, recoil=22.0, shakePower=2.8, capacity=1, automatic=0, reloadTime=5.2, rpm=72.0,
       penetration=550.0, stoppingPower=420.0, burstCount=0, damageRange=30.0),
    _w("egaetherion", "pir4", "Aetherion Singularity Cannon", "rifle", "hyperion", 48000, 32, 9.6, 1.25, 1.30,
       (0.76, 0.56, 1.0, 1.0), (0.52, 0.86, 1.0, 0.56), (0.76, 0.62, 1.0, 1.0),
       damage=38.0, recoil=4.2, shakePower=0.40, capacity=120, automatic=1, reloadTime=5.0, rpm=480.0,
       penetration=650.0, stoppingPower=190.0, burstCount=0, damageRange=26.0),
]
assert len(ELITE_WEAPONS) == 40

# ---------------------------------------------------------------------------
# 20 Hand-Pixelled Melee Weapons (8 Elite + 12 Real-World) — ABSOLUTE (dmg, rng, kb)
# ---------------------------------------------------------------------------
ELITE_MELEE = [
    # 8 Polished Elite Melee (clean names!)
    ("pryking",    "crowbar",       "Heavy Prybar",            "melee_metal",  420,  1, (14.0, 0.55,  68.0)),
    ("bowie",      "combatknife",   "Bowie Knife",             "melee_slash", 1200,  3, (25.0, 0.56,  18.0)),
    ("forgemaul",  "hammer",        "Anvil Sledge",            "melee_blunt", 1050,  5, (21.0, 0.40, 260.0)),
    ("bearded",    "vikingaxe",     "Bearded Axe",             "melee_chop",  2300,  8, (27.0, 0.42,  82.0)),
    ("ripper",     "chainsaw",      "Hazard Ripper Saw",       "melee_saw",   4200, 12, (38.0, 0.88,  95.0)),
    ("odachi",     "muramasa",      "Crimson Odachi",          "melee_slash",17500, 19, (48.0, 1.12,  65.0)),
    ("obsidian",   "darksaber",     "Obsidian Resonance Blade","melee_energy",21000,26, (56.0, 1.30, 185.0)),
    ("halberd",    "spear2",        "Steel Halberd",           "melee_chop", 20500, 30, (42.0, 1.05,  95.0)),
    # 12 Brand-New Real-World Melee Weapons
    ("rwkabar",    "combatknife",   "Ka-Bar USMC",             "melee_slash",  680,  1, (20.0, 0.52,  16.0)),
    ("rwbat",      "baseballbat",   "Aluminum Bat",            "melee_blunt",  360,  1, (13.0, 0.58, 125.0)),
    ("rwhalligan", "crowbar",       "Fireman's Halligan",      "melee_metal",  620,  2, (17.0, 0.60,  84.0)),
    ("rwetool",    "spoon",         "Combat E-Tool",           "melee_chop",   880,  3, (19.0, 0.64,  95.0)),
    ("rwkukri",    "axe",           "Kukri Machete",           "melee_slash", 1450,  4, (26.0, 0.58,  42.0)),
    ("rwboltcut",  "pruningshear",  "Bolt Cutters",            "melee_metal", 1100,  4, (22.0, 0.52,  58.0)),
    ("rwfireaxe",  "vikingaxe",     "Fire Axe",                "melee_chop",  1950,  6, (29.0, 0.56,  92.0)),
    ("rwiceaxe",   "pickaxe",       "Ice Axe",                 "melee_metal", 1650,  6, (26.0, 0.54,  74.0)),
    ("rwmace",     "hammer",        "Trench Mace",             "melee_blunt", 2150,  7, (28.0, 0.48, 220.0)),
    ("rwsledge",   "waraxe",        "Sledgehammer",            "melee_blunt", 3400, 10, (36.0, 0.72, 310.0)),
    ("rwkatana",   "japanesesword", "Shirasaya Katana",        "melee_slash", 8900, 15, (42.0, 0.98,  52.0)),
    ("rwnaginata", "spear",         "Naginata",                "melee_slash", 6200, 14, (34.0, 1.15,  72.0)),
    # 1 Brand-New Original Custom-Animated Endgame Melee Weapon
    ("egeclipse",  "lightsaber",    "Eclipse Void-Blade",      "melee_energy",46000,34, (72.0, 1.35, 210.0)),
]
assert len(ELITE_MELEE) == 21

# ---------------------------------------------------------------------------
# 12 Hand-Crafted Combat Suits (6 Elite + 6 Real-World) — ABSOLUTE (arm, str, spd, kick, vres)
# ---------------------------------------------------------------------------
ELITE_SUITS = [
    # 6 Polished Existing Suits
    ("scavenger",  "survivorsuit",         "Highway Scavenger Coat",    "step_light",   380,  1, (  60.0, 0.5,  0.12, 0, 0.10)),
    ("precinct",   "riotsuit",             "SWAT Riot Armor",           "step_heavy",  2100,  7, ( 475.0, 0.5, -0.05, 1, 0.25)),
    ("cbrn",       "militarychemicalsuit", "Military CBRN Suit",        "step_tac",    3200, 10, ( 375.0, 0.5,  0.04, 0, 0.99)),
    ("titanexo",   "poweredsuit",          "Powered Exo Frame",         "step_heavy", 11500, 15, ( 620.0, 7.5,  0.05, 1, 0.30)),
    ("nightwatch", "azsuit",               "Nightwatch Ballistic Suit", "step_heavy", 12000, 18, ( 820.0, 1.0, -0.18, 1, 0.50)),
    ("bastion",    "juggernautsuit",       "Bastion EOD Juggernaut",    "step_heavy", 21500, 28, (1520.0, 1.5, -1.10, 2, 0.45)),
    # 6 Brand-New Real-World Suits
    ("rwfire",     "buildersuit",          "Firefighter Turnout Gear",  "step_tac",     650,  2, ( 135.0, 0.5,  0.02, 0, 0.35)),
    ("rwghillie",  "survivorsuit",         "Ghillie Sniper Suit",       "step_light",  1450,  5, ( 165.0, 0.5,  0.22, 0, 0.20)),
    ("rwmedic",    "chemicalsuit",         "Paramedic Trauma Rig",      "step_light",  1950,  8, ( 225.0, 0.5,  0.10, 0, 0.85)),
    ("rwgign",     "riotsuit",             "GIGN Tactical Suit",        "step_heavy",  4600, 12, ( 590.0, 0.8, -0.08, 1, 0.35)),
    ("rwaltyn",    "azsuit",               "Altyn Heavy Armor",         "step_heavy",  8900, 16, ( 760.0, 1.0, -0.16, 1, 0.45)),
    ("rweod9",     "juggernautsuit",       "Bomb Disposal EOD-9",       "step_heavy", 17500, 24, (1320.0, 1.2, -0.92, 2, 0.50)),
]
assert len(ELITE_SUITS) == 12

# ---------------------------------------------------------------------------
# 14 Hand-Pixelled Tactical Tools (6 Elite + 8 Real-World)
# ---------------------------------------------------------------------------
ELITE_TOOLS = [
    # 6 Polished Existing Tools
    ("caltrops",   "banana",        "Steel Caltrop Pouch",    "tool_pop",     260,  1, 1.20),
    ("wristpad",   "smartwatch",    "Tactical Wrist Pad",     "tool_beep",   1200,  3, 1.00),
    ("jawtrap",    "animaltrap",    "Serrated Bear Trap",     "tool_metal",  1150,  6, 1.25),
    ("buzzsaw",    "groundsaw",     "Industrial Floor Saw",   "tool_saw",    3500,  9, 1.22),
    ("thermite",   "molotov",       "Thermite Breach Charge", "tool_flame",  1500, 13, 1.35),
    ("smokeflare", "airsupport",    "Artillery Signal Flare", "tool_strike", 3100, 14, 1.25),
    # 8 Brand-New Real-World Tools
    ("rwmre",      "milk",          "MRE Ration Pack",        "tool_pop",     320,  1, 1.15),
    ("rwbarbed",   "banana",        "Barbed Wire Roll",       "tool_metal",   380,  2, 1.25),
    ("rwflare",    "molotov",       "Road Flare",             "tool_flame",   460,  2, 1.10),
    ("rwm67",      "grenade",       "M67 Frag Grenade",       "tool_blast",   750,  4, 1.22),
    ("rwm84",      "flashbang",     "M84 Stun Grenade",       "tool_stun",    680,  5, 1.20),
    ("rwradio",    "cellphone",     "Tactical Walkie-Talkie", "tool_beep",   1650,  7, 1.15),
    ("rwclaymore", "claymoremine",  "M18A1 Claymore",         "tool_blast",  1350,  8, 1.28),
    ("rwc4",       "impactgrenade", "C4 Satchel Charge",      "tool_blast",  1950, 11, 1.35),
]
assert len(ELITE_TOOLS) == 14

# ---------------------------------------------------------------------------
# 3 Hand-Crafted Pets & Support Units (clean names!)
# ---------------------------------------------------------------------------
ELITE_PETS = [
    ("rex",     "pet1",   "Rex",                 "pet_dog",     2500,  5, 1.20),
    ("hawkeye", "drone1", "Hawkeye Recon Drone", "pet_drone",  25500, 20, 1.22),
    ("longbow", "mortar", "Heavy Auto-Mortar",   "pet_mortar", 39500, 34, 1.20),
]
assert len(ELITE_PETS) == 3

# ---------------------------------------------------------------------------
# 11 Realistic, Gritty, Lore-Integrated Zombies & Apex Boss
# Format: (suf, base, title, audio, day, (hp, dmg, money, spd, rspd_or_None, vomit_or_None), wt, scale, body_rgb)
# ---------------------------------------------------------------------------
ELITE_ZOMBIES = [
    ("zwalker",   "zombieriderwalking",    "Highway Walker",      "zmb_groan",  3, ( 135.0, 32.0,  50, 1.00, None, None), None, 1.00, (166, 170, 164)),
    ("zmedic",    "zombievomiterwalking",  "Infected Paramedic",  "zmb_spit",   5, ( 120.0, 32.0,  55, 1.05, None, 0.28), None, 1.00, (148, 168, 188)),
    ("zsprinter", "zombierunning",         "Quarantine Sprinter", "zmb_rush",   6, ( 115.0, 24.0,  60, 3.15, None, None), None, 1.00, (164, 182, 166)),
    ("zbiker",    "zombieriderruning",     "Outbreak Biker",      "zmb_rush",   9, ( 145.0, 26.0,  70, 3.55, None, None), None, 1.00, (152, 146, 144)),
    ("zfireman",  "zombiefirefighter",     "Foundry Fireman",     "zmb_heavy", 11, ( 340.0, 38.0,  75, 2.85, None, None), None, 1.04, (144, 142, 138)),
    ("zhound",    "zombiedog",             "Feral K9 Hound",      "zmb_dog",   12, (  95.0, 26.0,  55, 3.65, None, None), None, 1.02, (168, 158, 148)),
    ("zswat",     "zombiegearwalking",     "SWAT Breacher",       "zmb_armor", 14, ( 240.0, 44.0,  80, 1.05, None, None), None, 1.02, (142, 152, 168)),
    ("ztrooper",  "zombiegearrunning",     "Perimeter Trooper",   "zmb_rush",  16, ( 230.0, 42.0,  85, 3.10, None, None), None, 1.00, (152, 164, 142)),
    ("zshield",   "zombieshieldwalking",   "Riot Shield Officer", "zmb_armor", 18, ( 290.0, 46.0,  95, 1.00, None, None), None, 1.02, (144, 150, 162)),
    ("zcbrn",     "zombiegearvomiter",     "CBRN Spitter",        "zmb_spit",  21, ( 260.0, 48.0, 100, 1.02, None, 0.55), None, 1.02, (156, 166, 136)),
    ("overlord",  "zombieheavygearwalking","Overlord Dreadnought","zmb_heavy", 10, (1050.0, 90.0, 350, 0.88, None, None), 1,    1.22, (136, 128, 130)),
]
assert len(ELITE_ZOMBIES) == 11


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

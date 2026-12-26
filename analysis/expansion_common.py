# -*- coding: utf-8 -*-
"""Shared roster + asset discovery for the +100% content expansion.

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
EXP_SPRITE_DIR = os.path.join(SPRITE_DIR, "exp")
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
# Palettes tuned to match the borderless mil-spec pixel art of TAC 10 & Vanilla
# (body_mid rgb, accent rgb, metal_mid rgb)
# ---------------------------------------------------------------------------
PAL = {
    "graphite": ((66, 72, 82), (236, 126, 48), (112, 120, 132)),
    "sand":     ((172, 144, 98), (58, 198, 192), (96, 102, 110)),
    "olive":    ((86, 106, 62), (238, 198, 52), (88, 94, 102)),
    "walnut":   ((122, 74, 44), (218, 178, 86), (138, 144, 154)),
    "gold":     ((48, 48, 54), (236, 190, 68), (186, 150, 66)),
    "chrome":   ((160, 168, 180), (214, 58, 56), (196, 204, 214)),
    "blued":    ((52, 62, 88), (184, 198, 216), (88, 98, 122)),
    "steel":    ((102, 108, 118), (234, 92, 54), (144, 152, 162)),
    "black":    ((46, 50, 58), (88, 224, 128), (94, 100, 110)),
    "navy":     ((48, 64, 98), (196, 212, 232), (106, 114, 128)),
    "rust":     ((128, 68, 46), (216, 188, 136), (98, 92, 90)),
    "arctic":   ((186, 194, 206), (62, 164, 238), (116, 124, 138)),
    "forest":   ((58, 86, 56), (196, 150, 78), (86, 92, 100)),
    "crimson":  ((124, 38, 44), (238, 196, 104), (96, 100, 108)),
    "tan":      ((182, 158, 118), (92, 72, 50), (96, 100, 108)),
    "plum":     ((84, 54, 94), (234, 186, 82), (104, 108, 118)),
    "teal":     ((42, 102, 112), (240, 156, 62), (96, 106, 116)),
    "orange":   ((196, 102, 38), (242, 204, 72), (92, 96, 104)),
    "copper":   ((148, 90, 56), (78, 214, 208), (124, 114, 104)),
    "bone":     ((186, 176, 152), (158, 44, 44), (112, 108, 104)),
}

# ---------------------------------------------------------------------------
# TAC 10 shop-progression day placement (stats/costs/sprites/audio untouched!)
# Aligned with their base-weapon progression so they fit naturally in the shop.
# ---------------------------------------------------------------------------
TAC_DAYS = {
    "tacbreach":   5,   # base ks23 (d4 $1300) -> $1950
    "tacwraith":   6,   # base mac11 (d1 $1100, high-RPM vector) -> $2250
    "tacspectre":  7,   # base p90 (d7 $2000) -> $2100
    "tacphantom":  8,   # base vss (d6 $2000) -> $2950
    "tacvortex":   9,   # base scarh (d10 $3500) -> $2600
    "tacnova":     9,   # base aa12 (d7 $2800) -> $3300
    "tacrail":    10,   # base srsa2 (d6 $1800) -> $3400
    "tacaegis":   11,   # base m249 (d10 $4200) -> $3900
    "tachyperion": 12,  # base aug (d9 $3000) -> $4200
    "tactitan":   16,   # base barrettm107 (d17 $16000) -> $4800
}

# ---------------------------------------------------------------------------
# Rebalanced Expansion Roster — aligned with Vanilla Day + Cost + Power Curve
# ---------------------------------------------------------------------------
# Weapons: (suffix, base, title, desc, arch, palette, audio, cost, day, mults)
# mults: (dmg, cap, rpm, reload_time_factor, pen)
# Trade-off philosophy: modest +5%..+12% refinement or clear role trade-off vs base.
W = [
    # --- sidearms (Vanilla: m686 d0 $400, m1911 d1 $390, glock17 d1 $400, glock17sfa d2 +$200,
    #               deserteagle d4 $1800, m500 d5 $2000, glock17u2 d6 +$300, thunder50 d8 $2800, m1911cm d19 $9807) ---
    ("rangersix",    "m686",        "Ranger Six",        "Blued six-shot revolver with a heavy underlug barrel.",           "revolver", "blued",    "revolver",    480,  1, (1.10, 1.00, 0.95, 0.94, 1.10)),
    ("kestrelp9",    "glock17",     "Kestrel P9",        "Light polymer 9mm with an orange slide insert. Crisp handling.",  "pistol",   "graphite", "pistol",      520,  1, (1.05, 1.12, 1.04, 0.92, 1.00)),
    ("warden45",     "m1911",       "Warden .45",        "Single-stack .45 with walnut grips. Punchy, steady follow-ups.",  "pistol",   "walnut",   "pistol_45",   500,  2, (1.12, 1.00, 0.96, 0.95, 1.10)),
    ("kestrellong",  "glock17sfa",  "Kestrel P9 Long",   "Stretched Kestrel frame with an extended 36-round stick mag.",    "pistol",   "sand",     "pistol",      950,  3, (1.04, 1.09, 1.03, 0.96, 1.00)),
    ("kestrelauto",  "glock17",     "Kestrel Auto",      "Converted select-fire Kestrel in navy. High ROF, snappy recoil.", "pistol",   "navy",     "smg_fast",   1250,  4, (0.95, 1.24, 1.25, 0.95, 1.00)),
    ("basilisk50",   "deserteagle", "Basilisk .50",      "Brushed chrome gas-operated hand cannon with match sights.",      "pistol",   "chrome",   "magnum",     2100,  5, (1.10, 1.00, 0.98, 0.94, 1.12)),
    ("goliath500",   "m500",        "Goliath .500",      "Ported steel magnum revolver built to crack heavy skulls.",       "revolver", "steel",    "magnum",     2350,  6, (1.12, 1.00, 0.95, 0.95, 1.15)),
    ("hornetdrum",   "glock17u2",   "Hornet Drum",       "Compact machine pistol feeding from a 55-round olive drum.",      "pistol",   "olive",    "smg_fast",   1650,  7, (0.95, 1.10, 1.12, 1.04, 1.00)),
    ("tempest50",    "thunder50",   "Tempest .50",       "Single-shot breech hand cannon with reinforced rust receiver.",   "revolver", "rust",     "heavy50",    3200,  9, (1.12, 1.00, 1.00, 0.90, 1.12)),
    ("wardencustom", "m1911cm",     "Warden .45 Custom", "Competition black-and-gold Warden with match trigger and stock.", "pistol",   "gold",     "pistol_45", 10800, 20, (1.14, 1.14, 1.08, 0.90, 1.15)),

    # --- smgs (Vanilla: sterling d3 $1200, m1928 d4 $1700, mp40 d5 $1800, m1928u d5 +$800, mp5k d7 $1800, m1918 d7 $3000, m1918u d9 +$1000) ---
    ("foxhound",     "sterling",    "Foxhound L2",       "Side-fed stamped SMG in desert tan. Controllable and light.",     "smg",      "tan",      "smg_sub",    1400,  4, (1.06, 1.06, 1.05, 0.94, 1.00)),
    ("chicagodrum",  "m1928",       "Chicago Drum",      "Walnut and blued steel submachine gun with finned barrel.",       "smg",      "walnut",   "smg",        1950,  5, (1.06, 1.07, 1.06, 0.96, 1.00)),
    ("grenadiermp",  "mp40",        "Grenadier MP",      "Forest-painted open-bolt SMG with folding wire stock.",           "smg",      "forest",   "smg_sub",    2050,  6, (1.08, 1.06, 1.04, 0.94, 1.00)),
    ("chicagoxl",    "m1928u",      "Chicago XL",        "Crimson heavy-drum Chicago built for sustained corridor fire.",   "smg",      "crimson",  "smg",        2850,  7, (1.05, 1.10, 1.05, 1.02, 1.00)),
    ("viperk",       "mp5k",        "Viper-K",           "Compact roller-delayed PDW with crisp green night sights.",       "smg",      "black",    "smg_fast",   2150,  8, (1.08, 1.07, 1.06, 0.92, 1.05)),
    ("harrowbar",    "m1918",       "Harrow BAR",        "Olive automatic rifle built for anchoring a chokepoint.",         "rifle",    "olive",    "battlerifle", 3400, 8, (1.08, 1.10, 1.04, 0.95, 1.10)),
    ("harrowdrum",   "m1918u",      "Harrow Drum",       "Plum-furnished Harrow fed from a heavy high-capacity mag.",       "rifle",    "plum",     "battlerifle", 4400, 10, (1.08, 1.12, 1.04, 0.98, 1.10)),

    # --- rifles & marksman (Vanilla: rifle2 d4 $1200, m1 d5 $1200, rifle1 d7 $3800, srsa2u d7 +$400, akm d8 $2200, m4 d8 $2600, m16a1 d10 $2700, scarhu d11 +$1000, flintmk1 d22 $30000, flintmk2 d42) ---
    ("huntsman",     "rifle2",      "Huntsman 30-06",    "Bolt-action hunting rifle with a oiled rust-walnut stock.",       "rifle",    "rust",     "ww2rifle",   1450,  5, (1.10, 1.00, 1.05, 0.92, 1.12)),
    ("liberator",    "m1",          "Liberator",         "Eight-round en-bloc semi-auto in forest woodland finish.",        "rifle",    "forest",   "ww2rifle",   1500,  6, (1.10, 1.00, 1.06, 0.92, 1.10)),
    ("pioneer",      "rifle1",      "Pioneer Lever",     "Heavy lever-action trail rifle with brass receiver trim.",        "rifle",    "walnut",   "ww2rifle",   4200,  8, (1.10, 1.00, 1.08, 0.92, 1.12)),
    ("ural7",        "akm",         "Ural-7",            "Stamped receiver with plum furniture and ribbed 34-round mag.",   "rifle",    "plum",     "battlerifle", 2550, 9, (1.08, 1.13, 1.03, 0.95, 1.10)),
    ("falconc4",     "m4",          "Falcon C4",         "Flat-top graphite carbine with orange mag indicator.",            "rifle",    "graphite", "carbine",    2950,  9, (1.08, 1.10, 1.05, 0.92, 1.10)),
    ("longshot",     "srsa2u",      "Longshot SR",       "Bullpup precision rifle with gold optic ring and extended mag.",  "sniper",   "gold",     "sniper",     3400,  9, (1.12, 1.10, 1.05, 0.92, 1.15)),
    ("falconnight",  "m4",          "Falcon Night",      "Short-barrel black carbine tuned for fast low-light handling.",   "rifle",    "black",    "carbine",    3350, 10, (1.10, 1.13, 1.08, 0.90, 1.12)),
    ("delta16",      "m16a1",       "Delta-16",          "Navy triangular-handguard rifle. Steady and flat-shooting.",      "rifle",    "navy",     "carbine",    3100, 11, (1.08, 1.07, 1.05, 0.94, 1.10)),
    ("uralmarksman", "akm",         "Ural Marksman",     "Scoped tan Ural DMR trading fire rate for stopping power.",       "sniper",   "tan",      "battlerifle", 3500, 11, (1.28, 0.80, 0.72, 0.96, 1.25)),
    ("deltadmr",     "m16a1",       "Delta DMR",         "Heavy-barrel forest DMR with precision optic and slow cycle.",    "sniper",   "forest",   "carbine",    3800, 12, (1.28, 0.80, 0.75, 0.95, 1.25)),
    ("brigand",      "scarhu",      "Brigand Drum",      "Sand-finished battle rifle with teal trim and 55-round drum.",    "rifle",    "sand",     "battlerifle", 4900, 12, (1.08, 1.10, 1.05, 0.96, 1.10)),
    ("ironclad1",    "flintmk1",    "Ironclad MK1",      "Heavy forged-steel anti-materiel rifle. Deliberate and loud.",    "sniper",   "steel",    "sniper",    32500, 23, (1.10, 1.10, 1.05, 0.94, 1.12)),
    ("ironclad2",    "flintmk2",    "Ironclad MK2",      "Copper-sleeved Ironclad with tuned action and faster cycle.",     "sniper",   "copper",   "sniper",    39500, 43, (1.12, 1.10, 1.08, 0.90, 1.15)),

    # --- shotguns (Vanilla: supershorty d0 $400, remington870 d1 $700, browningcitori d2 $800, mossberg590m d3 $1300,
    #               saiga12 d6 $2100, benellim4 d8 $3800, bp12 d9 $2400, bp12u d9 +$600, benellim4b d15 $6800) ---
    ("stubby",       "supershorty",  "Stubby",           "Compact rust-steel breacher pump. Three shells, tight kick.",     "shotgun",  "rust",     "doublebarrel", 500,  1, (1.08, 1.50, 1.04, 0.94, 1.00)),
    ("sheriff870",   "remington870", "Sheriff 870",      "Police navy pump shotgun with reinforced steel receiver.",        "shotgun",  "navy",     "pump",         850,  2, (1.08, 1.20, 1.04, 0.94, 1.00)),
    ("gamekeeper",   "browningcitori", "Gamekeeper O/U", "Engraved walnut over-under with gold receiver inlays.",           "shotgun",  "walnut",   "doublebarrel", 950,  3, (1.10, 1.00, 1.06, 0.92, 1.10)),
    ("bulldog590",   "mossberg590m", "Bulldog 590",      "Olive box-fed trench pump with high-visibility yellow accents.",  "shotgun",  "olive",    "pump",        1550,  4, (1.08, 1.10, 1.05, 0.92, 1.00)),
    ("taiga12",      "saiga12",      "Taiga-12",         "Forest-camo mag-fed auto shotgun on a rugged stamped body.",      "shotgun",  "forest",   "pump",        2450,  7, (1.08, 1.10, 1.06, 0.94, 1.00)),
    ("marauder",     "benellim4",    "Marauder Semi-12", "Desert-tan tactical semi-auto twelve gauge with fast cycling.",   "shotgun",  "tan",      "pump",        4300,  9, (1.08, 1.20, 1.06, 0.92, 1.00)),
    ("breacherbp",   "bp12",         "Breacher BP",      "Compact bullpup twelve gauge with teal vented handguard.",        "shotgun",  "teal",     "pump",        2800, 10, (1.08, 1.20, 1.05, 0.94, 1.08)),
    ("breacherlong", "bp12u",        "Breacher Long",    "Crimson bullpup shotgun with extended high-capacity stick mag.",  "shotgun",  "crimson",  "pump",        3600, 11, (1.08, 1.10, 1.05, 0.96, 1.08)),
    ("maraudertac",  "benellim4b",   "Marauder Tactical","Hazard-orange tactical Marauder with extended tube and rails.",   "shotgun",  "orange",   "pump",        7600, 16, (1.10, 1.20, 1.08, 0.92, 1.05)),

    # --- lmgs (Vanilla: m1922 d7 $3500, pkm d10 $5800, m240l d12 $6800, m1922u d13 +$2500, minigun d25 $20000, mg42 d26 $22000, m2hb d32 $30000) ---
    ("rattler",      "m1922",        "Rattler Drum MG",  "Copper-jacketed vintage machine gun with top pan feed.",          "lmg",      "copper",   "lmg",         3950,  8, (1.08, 1.10, 1.04, 0.95, 1.10)),
    ("volga",        "pkm",          "Volga GPMG",       "Belt-fed plum general-purpose machine gun with steel bipod.",     "lmg",      "plum",     "lmg",         6500, 11, (1.08, 1.10, 1.04, 0.95, 1.10)),
    ("ironwall",     "m240l",        "Ironwall 240",     "Sand-shrouded belt-fed LMG built for sustained wave defense.",    "lmg",      "sand",     "lmg",         7500, 13, (1.08, 1.10, 1.04, 0.95, 1.10)),
    ("rattlerbelt",  "m1922u",       "Rattler Belt MG",  "Teal water-cooled Rattler converted to a 110-round belt.",        "lmg",      "teal",     "lmg",         6800, 14, (1.08, 1.10, 1.04, 0.96, 1.10)),
    ("ironwallarctic","m240l",       "Ironwall Arctic",  "Winter-camo Ironwall with tuned gas block and quicker reload.",   "lmg",      "arctic",   "lmg",         8800, 15, (1.10, 1.15, 1.08, 0.92, 1.12)),
    ("gatling",      "minigun",      "Gatling Storm",    "Six-barrel rotary cannon in brushed steel with red trim.",        "minigun",  "steel",    "minigun",    22500, 26, (1.06, 1.10, 1.04, 0.95, 1.08)),
    ("bonesaw",      "mg42",         "Bonesaw 42",       "Bone-painted buzzsaw MG with blistering cyclic rate.",            "lmg",      "bone",     "lmg",        24500, 27, (1.08, 1.10, 1.05, 0.95, 1.08)),
    ("madeuce",      "m2hb",         "Ma Deuce",         "Olive heavy .50-caliber machine gun that punches through armor.", "lmg",      "olive",    "heavy50",    33500, 33, (1.08, 1.10, 1.04, 0.95, 1.12)),

    # --- launchers / flamers (Vanilla: flamethrower1 d8 $2300, rpg7 d15 $8000, m79 d21 $12000, m32 d35 $35000, flamethrower2 d38 $38000) ---
    ("infernof1",    "flamethrower1","Inferno F1",       "Hazard-orange pressurized flamer with reinforced fuel nozzle.",   "flamer",   "orange",   "flamer",      2650,  9, (1.10, 1.10, 1.00, 0.94, 1.00)),
    ("sledge",       "rpg7",         "Sledge RPG",       "Shoulder-fired rocket tube with copper-banded warhead.",          "rocket",   "copper",   "rocket",      9000, 16, (1.10, 1.00, 1.00, 0.92, 1.00)),
    ("thumper40",    "m79",          "Thumper 40",       "Break-action 40mm grenade launcher in orange and walnut.",        "launcher", "orange",   "launcher",   13500, 22, (1.10, 1.00, 1.00, 0.92, 1.00)),
    ("hailstorm",    "m32",          "Hailstorm Six",    "Olive six-chamber revolving 40mm launcher for late hordes.",      "launcher", "olive",    "launcher",   38500, 36, (1.08, 1.00, 1.05, 0.92, 1.00)),
    ("dragonbreath", "flamethrower2","Dragon's Breath",  "Crimson high-pressure industrial flamer with deeper tank.",       "flamer",   "crimson",  "flamer",     41500, 39, (1.10, 1.12, 1.00, 0.92, 1.00)),

    # --- bows (Vanilla: bow d2 $800, bow2 d22 $14000, bow3 d36 $37000) ---
    ("hunterrecurve","bow",          "Hunter Recurve",   "Quiet walnut recurve bow with brass-tipped hunting arrows.",      "bow",      "walnut",   "bow_light",    950,  3, (1.12, 1.00, 1.06, 0.92, 1.15)),
    ("ravencomposite","bow2",        "Raven Composite",  "Matte-black tactical composite bow with emerald string dampener.","bow",      "black",    "bow_med",    15500, 23, (1.10, 1.00, 1.05, 0.92, 1.15)),
    ("wardenlongbow","bow3",         "Warden Longbow",   "Heavy rust-and-bone war bow delivering deep armor-piercing hits.","bow",      "rust",     "bow_heavy",  40000, 37, (1.12, 1.00, 1.06, 0.92, 1.15)),
]
assert len(W) == 55, len(W)

# Melee: (suffix, base, title, desc, shape, palette, audio, cost, day, (dmg, range, knock))
# Aligned strictly with Vanilla Melee (d0 fruitknife -> d44 spoon)
M = [
    ("boxcutter",    "fruitknife",    "Box Cutter",         "Retractable orange utility blade. Light, fast backup knife.",     "knife",    "orange",  "melee_slash",   220,  1, (1.10, 1.00, 1.00)),
    ("pryking",      "crowbar",       "Pry King",           "Crimson forged pry bar with beveled claw and sturdy grip.",       "crowbar",  "crimson", "melee_metal",   420,  2, (1.10, 1.02, 1.08)),
    ("slugger",      "baseballbat",   "Spiked Slugger",     "Walnut ash bat banded with steel rings and iron studs.",          "bat",      "walnut",  "melee_blunt",   950,  3, (1.10, 1.00, 1.08)),
    ("bowie",        "combatknife",   "Ranger Bowie",       "Clip-point survival bowie with stacked leather grip.",            "knife",    "walnut",  "melee_slash",  1250,  3, (1.10, 1.02, 1.00)),
    ("minerspick",   "pickaxe",       "Miner's Pick",       "Heavy tan-hafted steel pick made to split helmets.",              "pick",     "tan",     "melee_metal",   850,  4, (1.10, 1.02, 1.08)),
    ("forgemaul",    "hammer",        "Forge Maul",         "Copper-collared blacksmith maul with massive knockback.",         "hammer",   "copper",  "melee_blunt",   980,  6, (1.10, 1.00, 1.10)),
    ("hedgesnap",    "pruningshear",  "Hedge Snapper",      "Forest-gripped dual steel shears with keen cutting jaws.",        "shears",   "forest",  "melee_shear",   950,  6, (1.12, 1.00, 1.00)),
    ("pike",         "spear",         "Pike",               "Long ash-shafted pike with tapered spearhead and tassel.",        "spear",    "walnut",  "melee_slash",  1400,  7, (1.10, 1.04, 1.06)),
    ("splitter",     "axe",           "Lumberjack Splitter","Heavy splitting axe with orange wedge head and ash haft.",        "axe",      "orange",  "melee_chop",   1750,  8, (1.10, 1.02, 1.08)),
    ("bearded",      "vikingaxe",     "Bearded Axe",        "Hooked steel beard blade on a leather-wrapped wood haft.",        "axe",      "walnut",  "melee_chop",   2300,  8, (1.10, 1.02, 1.08)),
    ("ronin",        "japanesesword", "Ronin Blade",        "Balanced navy-wrapped katana with dark steel hamon edge.",        "sword",    "navy",    "melee_slash",  3400, 10, (1.10, 1.04, 1.00)),
    ("barbedbat",    "lucille",       "Barbed Wire Bat",    "Rust-wrapped heavy hardwood bat laced with razor wire.",          "bat",      "rust",    "melee_blunt",  9800, 11, (1.08, 1.00, 1.08)),
    ("ripper",       "chainsaw",      "Ripper Saw",         "Olive two-stroke chainsaw with long toothed guide bar.",          "chainsaw", "olive",   "melee_saw",    4100, 12, (1.10, 1.04, 1.00)),
    ("executioner",  "waraxe",        "Executioner",        "Double-bit bone-hilted war axe with deep steel bevels.",          "axe",      "bone",    "melee_chop",   4100, 12, (1.10, 1.04, 1.10)),
    ("framer",       "clawhammer",    "Framer's Claw",      "Precision milled steel framing hammer with ribbed grip.",         "hammer",   "steel",   "melee_metal",  8800, 12, (1.12, 1.02, 1.08)),
    ("colossus",     "gratesword",    "Colossus Greatsword","Two-handed slab of forged steel with bone-wrapped hilt.",         "sword",    "bone",    "melee_chop",   9000, 14, (1.10, 1.04, 1.08)),
    ("twinreapers",  "pruningshearx", "Twin Reapers",       "Plum-handled heavy twin blades for clean crowd decaps.",          "shears",   "plum",    "melee_shear", 11000, 17, (1.10, 1.04, 1.00)),
    ("odachi",       "muramasa",      "Crimson Odachi",     "Extended crimson-lacquered great katana with lethal reach.",      "sword",    "crimson", "melee_slash", 17800, 20, (1.08, 1.04, 1.00)),
    ("bleacher",     "foldingchair",  "Bleacher Stool",     "Welded teal steel folding frame. Heavy, loud, effective.",        "chair",    "teal",    "melee_blunt", 17500, 22, (1.08, 1.00, 1.10)),
    ("gilded",       "lightsaber",    "Gilded Broadsword",  "Tempered gold-hilted broadsword with channeled steel blade.",     "sword",    "gold",    "melee_energy",17800, 24, (1.08, 1.04, 1.04)),
    ("obsidian",     "darksaber",     "Obsidian Katana",    "Black-forged carbon katana with gold tsuba and razor spine.",     "sword",    "gold",    "melee_energy",19800, 28, (1.08, 1.04, 1.00)),
    ("halberd",      "spear2",        "Halberd",            "Steel-headed poleaxe combining spear tip, axe bit, and hook.",    "halberd",  "steel",   "melee_chop",  19800, 31, (1.08, 1.04, 1.08)),
    ("trenchshovel", "spoon",         "Trench Shovel",      "Sharpened olive entrenching spade with reinforced D-grip.",       "shovel",   "olive",   "melee_metal", 41500, 45, (1.08, 1.02, 1.08)),
]
assert len(M) == 23

# Suits: (suffix, base, title, desc, palette, audio, cost, day, (armor_mult, str_bonus, spd_delta, kick_bonus, vres_bonus))
# Aligned strictly with Vanilla Suits (d0 survivorsuit -> d28 juggernautsuit)
S = [
    ("scavenger",   "survivorsuit",         "Scavenger Coat",    "Patched brown survival coat with reinforced leather pads.",    "walnut",   "step_light",   350,  1, (1.00, 0.0,  0.10, 0, 0.05)),
    ("biohazard",   "chemicalsuit",         "Biohazard Mk2",     "Sealed olive-lime containment suit with filtered hood.",       "olive",    "step_light",   750,  3, (1.12, 0.0,  0.00, 0, 0.10)),
    ("contractor",  "mercenarysuit",        "Desert Contractor", "Desert-tan plate carrier with chest rig and combat boots.",    "tan",      "step_tac",     950,  5, (1.10, 0.0,  0.05, 0, 0.05)),
    ("courier",     "hitmansuit",           "Courier Suit",      "Tailored crimson-charcoal suit built for agile footwork.",     "crimson",  "step_light",  1750,  6, (1.00, 0.5,  0.15, 0, 0.00)),
    ("steelworker", "buildersuit",          "Steelworker Rig",   "Hi-vis orange foundry rig with steel-capped boots.",           "orange",   "step_tac",    2300,  7, (1.15, 0.5,  0.00, 0, 0.05)),
    ("precinct",    "riotsuit",             "Precinct Riot Gear","Navy armored riot gear with visor helmet and shin plates.",    "navy",     "step_heavy",  1950,  8, (1.10, 0.0,  0.02, 0, 0.05)),
    ("cbrnranger",  "militarychemicalsuit", "CBRN Ranger",       "Woodland military hazmat rig with twin-canister mask.",        "forest",   "step_tac",    2900, 10, (1.12, 0.0,  0.00, 0, 0.04)),
    ("lineman",     "shocksuit",            "Lineman Armor",     "Insulated teal arc-plate suit that jolts attackers back.",     "teal",     "step_heavy",  4800, 11, (1.12, 0.0,  0.00, 0, 0.05)),
    ("titanexo",    "poweredsuit",          "Titan Exo Frame",   "Graphite powered exosuit with burnt-orange hydraulic struts.", "graphite", "step_heavy", 11000, 15, (1.10, 1.0,  0.00, 0, 0.05)),
    ("nightwatch",  "azsuit",               "Nightwatch Armor",  "Deep blued anti-zombie armor with silver ballistic plates.",   "blued",    "step_heavy", 11200, 17, (1.10, 0.0,  0.05, 0, 0.05)),
    ("shogun",      "samuraisuit",          "Shogun Lacquer",    "Black-and-gold lacquered lamellar armor with horned kabuto.",  "gold",     "step_heavy", 13500, 19, (1.10, 0.5,  0.00, 0, 0.05)),
    ("foreman",     "buildersuit2",         "Foreman Harness",   "Heavy yellow-amber industrial harness and reinforced helmet.", "sand",     "step_heavy", 14500, 19, (1.10, 0.5,  0.00, 0, 0.05)),
    ("templar",     "knightsuit",           "Templar Plate",     "Brushed chrome full plate with crimson surcoat trim.",         "chrome",   "step_heavy", 14500, 21, (1.10, 0.5,  0.10, 0, 0.05)),
    ("bastion",     "juggernautsuit",       "Bastion EOD",       "Desert-sand bomb-disposal armor built to weather any wave.",   "sand",     "step_heavy", 20000, 29, (1.10, 0.0,  0.15, 0, 0.05)),
]
assert len(S) == 14

# Tools: (suffix, base, title, desc, palette, audio, cost, day, power_mult)
# Aligned strictly with Vanilla Tools (d0 banana -> d24 cellphone)
T = [
    ("caltrops",     "banana",        "Caltrop Pouch",     "Canvas pouch of steel caltrops that trip rushing hordes.",       "tan",      "tool_pop",     260,  1, 1.10),
    ("wristpad",     "smartwatch",    "Tactical Wristpad", "Rugged teal wrist terminal displaying crisp wave intel.",        "teal",     "tool_beep",   1150,  3, 1.00),
    ("firebottle",   "molotov",       "Firebottle",        "Wrapped glass incendiary bottle that burns steadily.",           "walnut",   "tool_flame",   480,  4, 1.12),
    ("spikestrip",   "spikebarrier",  "Spike Strip",       "Steel folding road spikes that bog down advancing zombies.",     "steel",    "tool_metal",   480,  4, 1.12),
    ("rallyflag",    "checkpoint",    "Rally Flag",        "Navy tactical beacon pole to mark your defensive line.",         "navy",     "tool_beep",    580,  6, 1.10),
    ("pineapple",    "grenade",       "Pineapple Frag",    "Ribbed olive fragmentation grenade with wider shrapnel.",        "olive",    "tool_blast",   600,  6, 1.12),
    ("jawtrap",      "animaltrap",    "Jaw Trap",          "Heavy spring-steel bear trap with serrated clamping jaws.",      "steel",    "tool_metal",  1150,  6, 1.12),
    ("fragmine",     "claymoremine",  "Fragment Mine",     "Forest directional charge packed with steel pellets.",           "forest",   "tool_blast",   620,  7, 1.12),
    ("tripwire",     "proximitymine", "Tripwire Mine",     "Matte-black low-profile mine triggered on close approach.",      "black",    "tool_blast",   520,  9, 1.12),
    ("stuncan",      "flashbang",     "Stun Canister",     "Arctic-white concussive canister that blinds nearby packs.",     "arctic",   "tool_stun",    720,  9, 1.15),
    ("buzzsaw",      "groundsaw",     "Buzzsaw Trap",      "Floor-mounted high-RPM steel disc saw on orange rails.",         "steel",    "tool_saw",    3400,  9, 1.12),
    ("clusterfrag",  "grenade",       "Cluster Frag",      "Heavy plum fragmentation charge for dense late-wave packs.",     "plum",     "tool_blast",   950, 10, 1.22),
    ("decoy",        "duckgrenade",   "Decoy Grenade",     "Hazard-orange noisemaker charge that draws zombies together.",   "orange",   "tool_blast",   950, 11, 1.12),
    ("napalmjar",    "molotov2",      "Napalm Jar",        "Sealed orange jelly-fuel canister with extended burn pool.",     "orange",   "tool_flame",  3400, 11, 1.15),
    ("contact",      "impactgrenade", "Contact Grenade",   "Crimson percussion grenade that detonates on first impact.",     "crimson",  "tool_blast",   950, 12, 1.12),
    ("smokeflare",   "airsupport",    "Smoke Flare Strike","Crimson artillery smoke flare calling in a heavy barrage.",      "crimson",  "tool_strike", 2900, 13, 1.12),
    ("thermite",     "molotov",       "Thermite Canister", "Copper-cased white-hot incendiary canister for armored packs.",  "copper",   "tool_flame",  1450, 14, 1.22),
    ("breachermine", "claymoremine",  "Breacher Mine",     "Rust-cased shaped charge delivering focused blast damage.",      "rust",     "tool_blast",  1350, 14, 1.24),
    ("ration",       "milk",          "Field Ration",      "Sealed tan MRE ration tin packed with emergency supplies.",      "tan",      "tool_pop",    3400, 19, 1.12),
    ("radiobeacon",  "cellphone",     "Radio Beacon",      "Olive field transceiver broadcasting a loud lure signal.",       "olive",    "tool_beep",  19500, 25, 1.10),
]
assert len(T) == 20

# Pets: (suffix, base, title, desc, palette, audio, cost, day, power_mult)
# Aligned strictly with Vanilla Pets (d4 pet1 -> d37 pet4)
P = [
    ("rex",           "pet1",   "Rex",            "German shepherd guard dog with tactical collar and quick lunge.",  "walnut",   "pet_dog",    2400,  5, 1.12),
    ("nugget",        "pet3",   "Nugget",         "Crested golden bantam hen that lays bonus eggs steadily.",         "gold",     "pet_chick",  3500,  8, 1.12),
    ("sabre",         "pet2",   "Sabre",          "Arctic white tiger prowler with sleek dark stripes.",              "arctic",   "pet_tiger", 18500, 19, 1.12),
    ("hawkeye",       "drone1", "Hawkeye Drone",  "Steel-blue tactical quad-drone with crisp burst fire.",            "navy",     "pet_drone", 25000, 22, 1.12),
    ("shadow",        "pet5",   "Shadow",         "Obsidian black cat with glowing green eyes and quiet stride.",     "black",    "pet_cat",   31000, 27, 1.00),
    ("rosie",         "penny",  "Rosie Mk2",      "Crimson-plated sentry bot with upgraded precision rifle.",         "crimson",  "pet_penny", 36000, 31, 1.12),
    ("longbowmortar", "mortar", "Longbow Mortar", "Olive heavy auto-mortar with improved shell reload cadence.",      "olive",    "pet_mortar",39500, 36, 1.12),
    ("grizzly",       "pet4",   "Grizzly",        "Massive Kodiak brown bear built to maul frontline brutes.",        "rust",     "pet_bear",  39500, 39, 1.12),
]
assert len(P) == 8

# Zombies: (suffix, base, title, palette, audio, day_shift, (hp, dmg, money, speed), weight, scale)
Z = [
    ("roadghoul",       "zombieriderwalking",     "Road Ghoul",           "navy",     "zmb_groan", 3, (1.18, 1.10, 1.25, 1.00), None, 1.00),
    ("bilespitter",     "zombievomiterwalking",   "Bile Spitter",         "olive",    "zmb_spit",  3, (1.18, 1.10, 1.25, 1.00), None, 1.00),
    ("feralrunner",     "zombierunning",          "Feral Runner",         "crimson",  "zmb_rush",  3, (1.15, 1.10, 1.25, 1.08), None, 1.00),
    ("bikerrusher",     "zombieriderruning",      "Biker Rusher",         "rust",     "zmb_rush",  3, (1.18, 1.12, 1.25, 1.06), None, 1.00),
    ("bloatedtank",     "zombiewalkingbeefy",     "Bloated Tank",         "plum",     "zmb_heavy", 4, (1.25, 1.15, 1.35, 0.96), None, 1.04),
    ("charredfireman",  "zombiefirefighter",      "Charred Fireman",      "orange",   "zmb_heavy", 3, (1.20, 1.12, 1.30, 1.00), None, 1.00),
    ("rabidhound",      "zombiedog",              "Rabid Hound",          "crimson",  "zmb_dog",   3, (1.20, 1.12, 1.30, 1.08), None, 1.00),
    ("patrolwalker",    "zombiegearwalking",      "Patrol Walker",        "blued",    "zmb_armor", 3, (1.20, 1.12, 1.30, 1.00), None, 1.00),
    ("sprintersoldier", "zombiegearrunning",      "Sprinter Soldier",     "forest",   "zmb_armor", 3, (1.15, 1.12, 1.30, 1.08), None, 1.00),
    ("shieldhusk",      "zombieshieldwalking",    "Riot Shield Husk",     "teal",     "zmb_armor", 3, (1.25, 1.12, 1.30, 0.98), None, 1.00),
    ("armoredbrute",    "zombieheavygearwalking", "Armored Brute",        "steel",    "zmb_armor", 4, (1.30, 1.18, 1.40, 0.95), None, 1.05),
    ("toxictrooper",    "zombiegearvomiter",      "Toxic Trooper",        "olive",    "zmb_spit",  3, (1.22, 1.15, 1.30, 1.00), None, 1.00),
    ("overlord",        "zombieheavygearwalking", "Overlord Dreadnought", "crimson",  "zmb_heavy", 10,(2.50, 1.40, 4.00, 0.85), 1,    1.26),
]
assert len(Z) == 13

TAC_KEYS = ["tacvortex", "tacbreach", "tacaegis", "tacrail", "tacspectre",
            "tacwraith", "tactitan", "tacphantom", "tacnova", "tachyperion"]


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
        """Load 2a3cee1b together with sharedassets0.assets so sprites & ZombieBody Texture2D resolve."""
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
        """Return (atlas_hex, painted{pid:(role,name,w2,h2)}, referenced set)."""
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
        """Return (DOGCLAF_ATLAS_ORIG, painted{pid:(role,name,w2,h2)}, referenced set) for a zombie prefab."""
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

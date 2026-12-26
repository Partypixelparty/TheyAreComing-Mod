# -*- coding: utf-8 -*-
"""Shared roster + asset discovery for the +100% content expansion.

Everything here reads from mod_build/orig/base.apk and never writes to it.
"""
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
WEAPON_ANIM_ORIG = "e94ba2f86cb459b4c8a8e592191d86e9"

EXCL_ROLES = {"BulletFire", "Glow", "BulletShell", "Placeholder", "Flash", "Light", "Laser"}


def excluded_sprite_name(nm: str) -> bool:
    return nm.startswith("Bullet") or nm == "Dot" or nm.startswith("MagazineEmpty") or nm == "Tools_14"


# ---------------------------------------------------------------------------
# Roster
# ---------------------------------------------------------------------------
# Palettes: (body rgb, accent rgb, metal rgb)
PAL = {
    "graphite": ((70, 76, 86), (236, 132, 52), (120, 128, 138)),
    "sand":     ((176, 150, 106), (64, 196, 184), (96, 100, 106)),
    "olive":    ((96, 112, 70), (238, 202, 60), (92, 96, 100)),
    "walnut":   ((128, 82, 50), (214, 176, 96), (150, 156, 164)),
    "gold":     ((52, 50, 54), (232, 186, 74), (196, 160, 72)),
    "chrome":   ((170, 176, 186), (206, 58, 58), (210, 216, 224)),
    "blued":    ((58, 66, 92), (190, 200, 214), (90, 100, 124)),
    "steel":    ((112, 118, 126), (232, 92, 60), (150, 156, 164)),
    "black":    ((44, 46, 52), (110, 220, 120), (98, 104, 112)),
    "navy":     ((50, 64, 96), (240, 240, 240), (110, 118, 130)),
    "rust":     ((132, 76, 50), (220, 200, 160), (104, 96, 92)),
    "arctic":   ((210, 216, 222), (60, 150, 230), (120, 128, 140)),
    "forest":   ((62, 90, 60), (180, 140, 80), (88, 94, 100)),
    "crimson":  ((128, 38, 44), (240, 200, 120), (96, 98, 106)),
    "tan":      ((196, 174, 132), (90, 70, 50), (100, 104, 110)),
    "plum":     ((88, 58, 96), (236, 190, 90), (110, 112, 122)),
    "teal":     ((40, 104, 112), (240, 160, 70), (100, 108, 118)),
    "orange":   ((214, 112, 40), (40, 40, 44), (96, 100, 106)),
    "copper":   ((154, 96, 60), (90, 220, 210), (128, 120, 112)),
    "bone":     ((214, 204, 180), (130, 40, 40), (120, 116, 110)),
}

# (suffix, base, title, desc, arch, palette, audio, cost, day, mults)
# mults: dmg, cap, rpm, reload(time factor), pen
W = [
    # sidearms
    ("kestrelp9", "glock17", "Kestrel P9", "Light polymer 9mm with an orange slide insert. Cheap, reliable, quick to reload.", "pistol", "graphite", "pistol", 450, 0, (1.15, 1.2, 1.1, 0.85, 1.1)),
    ("kestrellong", "glock17sfa", "Kestrel P9 Long", "Same Kestrel frame with a stretched 33-round mag and a teal grip wrap.", "pistol", "sand", "pistol", 900, 2, (1.1, 1.15, 1.1, 0.9, 1.1)),
    ("hornetdrum", "glock17u2", "Hornet Drum", "Machine pistol on a 50-round drum. Sprays a lot, hits less.", "pistol", "olive", "smg", 1600, 5, (0.9, 1.1, 1.3, 0.95, 1.0)),
    ("warden45", "m1911", "Warden .45", "Old-school single stack with walnut panels. Slow and heavy-hitting.", "pistol", "walnut", "pistol", 700, 1, (1.3, 1.0, 1.0, 0.9, 1.2)),
    ("wardencustom", "m1911cm", "Warden .45 Custom", "Hand-fitted competition Warden in black and gold. Faster follow-up shots.", "pistol", "gold", "pistol", 1800, 6, (1.35, 1.2, 1.2, 0.85, 1.3)),
    ("basilisk50", "deserteagle", "Basilisk .50", "Chromed gas-operated hand cannon. Seven rounds that each count.", "pistol", "chrome", "revolver", 2100, 7, (1.25, 1.0, 1.0, 0.9, 1.3)),
    ("rangersix", "m686", "Ranger Six", "Blued six-shot revolver with a heavy underlug barrel.", "revolver", "blued", "revolver", 1100, 3, (1.25, 1.0, 1.1, 0.85, 1.2)),
    ("goliath500", "m500", "Goliath .500", "Steel magnum that kicks like a mule and drops almost anything.", "revolver", "steel", "heavy50", 2600, 9, (1.3, 1.0, 1.0, 0.9, 1.4)),
    ("tempest50", "thunder50", "Tempest .50", "Single-shot hand cannon. Reload after every shot, aim carefully.", "revolver", "rust", "heavy50", 3000, 11, (1.3, 1.0, 1.0, 0.8, 1.3)),
    ("kestrelauto", "glock17", "Kestrel Auto", "Full-auto Kestrel conversion in navy and white. Burns through mags.", "pistol", "navy", "smg", 1300, 4, (0.95, 1.3, 1.5, 0.9, 1.0)),
    # smgs
    ("viperk", "mp5k", "Viper-K", "Stubby roller-locked SMG. Steady, accurate and easy to control.", "smg", "black", "smg", 1500, 3, (1.15, 1.2, 1.1, 0.85, 1.1)),
    ("grenadiermp", "mp40", "Grenadier MP", "Stamped steel open-bolt SMG with a folding stock.", "smg", "forest", "smg", 1200, 2, (1.15, 1.1, 1.1, 0.9, 1.1)),
    ("chicagodrum", "m1928", "Chicago Drum", "Walnut and blued steel, finned barrel, roaring rate of fire.", "smg", "walnut", "smg", 1900, 6, (1.1, 1.2, 1.15, 0.9, 1.1)),
    ("chicagoxl", "m1928u", "Chicago XL", "The Chicago with a 100-round drum. Bring a friend to carry it.", "smg", "crimson", "smg", 2700, 10, (1.1, 1.25, 1.15, 0.9, 1.1)),
    ("foxhound", "sterling", "Foxhound L2", "Side-fed British style SMG. Mag sticks out left, nobody minds.", "smg", "tan", "smg", 1100, 1, (1.15, 1.2, 1.1, 0.85, 1.1)),
    ("harrowbar", "m1918", "Harrow BAR", "Heavy automatic rifle for holding a doorway all night.", "rifle", "olive", "battlerifle", 2900, 8, (1.15, 1.2, 1.1, 0.9, 1.2)),
    ("harrowdrum", "m1918u", "Harrow Drum", "Harrow BAR fed from a fat drum. Weighs a ton, fires forever.", "rifle", "plum", "battlerifle", 3600, 12, (1.15, 1.2, 1.1, 0.9, 1.2)),
    # rifles
    ("falconc4", "m4", "Falcon C4", "Flat-top carbine with an orange-tipped mag. Does everything well.", "rifle", "graphite", "carbine", 2200, 4, (1.15, 1.2, 1.1, 0.85, 1.15)),
    ("ural7", "akm", "Ural-7", "Stamped receiver, plum furniture, a mag that always feeds.", "rifle", "plum", "battlerifle", 2000, 3, (1.15, 1.1, 1.05, 0.9, 1.2)),
    ("delta16", "m16a1", "Delta-16", "Triangle-handguard rifle in navy. Light, long, accurate.", "rifle", "navy", "carbine", 1900, 3, (1.15, 1.1, 1.1, 0.9, 1.15)),
    ("brigand", "scarhu", "Brigand Drum", "Battle rifle on a drum mag with a sand finish and teal trim.", "rifle", "sand", "battlerifle", 3800, 12, (1.15, 1.2, 1.1, 0.9, 1.2)),
    ("pioneer", "rifle1", "Pioneer Lever", "Lever-action trail rifle with brass furniture. Each shot hits hard.", "rifle", "walnut", "ww2rifle", 800, 0, (1.3, 1.2, 1.15, 0.85, 1.2)),
    ("huntsman", "rifle2", "Huntsman 30-06", "Bolt-action hunting rifle with a rust-red stock.", "rifle", "rust", "ww2rifle", 1000, 1, (1.3, 1.2, 1.1, 0.85, 1.3)),
    ("liberator", "m1", "Liberator", "Eight-round semi-auto with the famous ping. Forest green wood.", "rifle", "forest", "ww2rifle", 1400, 2, (1.25, 1.0, 1.1, 0.85, 1.2)),
    ("ironclad1", "flintmk1", "Ironclad MK1", "Big-bore sniper built from scrap steel. Loud and slow.", "sniper", "steel", "sniper", 3400, 9, (1.2, 1.2, 1.1, 0.9, 1.3)),
    ("ironclad2", "flintmk2", "Ironclad MK2", "Refined Ironclad with a copper-wrapped barrel and quicker bolt.", "sniper", "copper", "sniper", 4600, 14, (1.3, 1.2, 1.2, 0.85, 1.4)),
    ("falconnight", "m4", "Falcon Night", "Short-barrel Falcon in black with a green night sight.", "rifle", "black", "carbine", 3100, 9, (1.25, 1.3, 1.2, 0.8, 1.25)),
    # shotguns
    ("gamekeeper", "browningcitori", "Gamekeeper O/U", "Engraved over-under. Two barrels, two very bad days for zombies.", "shotgun", "walnut", "doublebarrel", 900, 0, (1.2, 1.0, 1.1, 0.85, 1.1)),
    ("sheriff870", "remington870", "Sheriff 870", "Pump gun with a black-and-white police finish.", "shotgun", "navy", "pump", 1000, 1, (1.2, 1.25, 1.1, 0.85, 1.1)),
    ("bulldog590", "mossberg590m", "Bulldog 590", "Box-fed pump with an olive finish and yellow follower.", "shotgun", "olive", "pump", 2000, 6, (1.2, 1.2, 1.1, 0.85, 1.1)),
    ("marauder", "benellim4", "Marauder Semi-12", "Semi-auto twelve gauge in tan. Fast cycling, strong spread.", "shotgun", "tan", "pump", 2300, 7, (1.2, 1.2, 1.1, 0.85, 1.1)),
    ("maraudertac", "benellim4b", "Marauder Tactical", "Marauder with an orange receiver and a longer tube.", "shotgun", "orange", "pump", 2900, 10, (1.25, 1.3, 1.1, 0.85, 1.15)),
    ("taiga12", "saiga12", "Taiga-12", "Mag-fed auto shotgun on an AK-style frame. Forest camo.", "shotgun", "forest", "pump", 3100, 11, (1.2, 1.2, 1.15, 0.85, 1.1)),
    ("breacherbp", "bp12", "Breacher BP", "Bullpup twelve gauge with a short teal handguard.", "shotgun", "teal", "pump", 2700, 9, (1.2, 1.2, 1.1, 0.85, 1.1)),
    ("breacherlong", "bp12u", "Breacher Long", "Breacher BP with an extended box mag.", "shotgun", "crimson", "pump", 3400, 13, (1.2, 1.25, 1.1, 0.85, 1.1)),
    ("stubby", "supershorty", "Stubby", "Pistol-grip pump for tight corners. Three shells, big push.", "shotgun", "rust", "doublebarrel", 700, 0, (1.25, 1.3, 1.1, 0.85, 1.1)),
    # lmgs
    ("volga", "pkm", "Volga GPMG", "Belt-fed general purpose MG with a plum stock.", "lmg", "plum", "lmg", 4200, 12, (1.15, 1.2, 1.05, 0.9, 1.15)),
    ("ironwall", "m240l", "Ironwall 240", "Heavy belt-fed with a sand-colored shroud and bipod.", "lmg", "sand", "lmg", 4500, 13, (1.15, 1.2, 1.05, 0.9, 1.15)),
    ("bonesaw", "mg42", "Bonesaw 42", "Ridiculous rate of fire and the sound to go with it.", "lmg", "bone", "lmg", 4800, 14, (1.1, 1.2, 1.1, 0.9, 1.1)),
    ("madeuce", "m2hb", "Ma Deuce", "Fifty-cal heavy MG. Shreds armored zombies.", "lmg", "olive", "heavy50", 6200, 15, (1.15, 1.2, 1.05, 0.9, 1.25)),
    ("gatling", "minigun", "Gatling Storm", "Six spinning barrels. Ammo vanishes, so do the zombies.", "minigun", "steel", "minigun", 7500, 15, (1.1, 1.2, 1.05, 0.9, 1.1)),
    ("rattler", "m1922", "Rattler Drum MG", "Old water-cooled pattern MG with a drum feed.", "lmg", "copper", "lmg", 3600, 10, (1.15, 1.2, 1.05, 0.9, 1.15)),
    ("rattlerbelt", "m1922u", "Rattler Belt MG", "Rattler converted to a long belt. Teal cooling jacket.", "lmg", "teal", "lmg", 4100, 12, (1.15, 1.2, 1.05, 0.9, 1.15)),
    ("ironwallarctic", "m240l", "Ironwall Arctic", "White-painted Ironwall with blue trim and a faster cycle.", "lmg", "arctic", "lmg", 5600, 15, (1.2, 1.25, 1.15, 0.85, 1.2)),
    # marksman
    ("longshot", "srsa2u", "Longshot SR", "Bullpup sniper with an extended mag and a gold scope ring.", "sniper", "gold", "sniper", 4400, 13, (1.25, 1.2, 1.1, 0.85, 1.3)),
    ("deltadmr", "m16a1", "Delta DMR", "Delta-16 with a heavy barrel and scope. Semi-auto precision.", "sniper", "forest", "carbine", 2800, 8, (1.45, 1.0, 0.9, 0.9, 1.4)),
    ("uralmarksman", "akm", "Ural Marksman", "Scoped Ural with a skeleton stock and a sand finish.", "sniper", "tan", "battlerifle", 3000, 9, (1.45, 1.0, 0.9, 0.9, 1.4)),
    # launchers / flame
    ("thumper40", "m79", "Thumper 40", "Break-action grenade launcher. One shell, one crater.", "launcher", "orange", "launcher", 3800, 10, (1.2, 1.0, 1.0, 0.85, 1.0)),
    ("hailstorm", "m32", "Hailstorm Six", "Six-shot revolving grenade launcher in olive drab.", "launcher", "olive", "launcher", 6800, 15, (1.2, 1.0, 1.05, 0.85, 1.0)),
    ("sledge", "rpg7", "Sledge RPG", "Shoulder-fired rocket tube with a copper warhead.", "rocket", "copper", "rocket", 6000, 14, (1.2, 1.0, 1.0, 0.85, 1.0)),
    ("infernof1", "flamethrower1", "Inferno F1", "Backpack flamer with a yellow fuel tank. Short range, big fire.", "flamer", "orange", "flamer", 4000, 11, (1.2, 1.2, 1.0, 0.9, 1.0)),
    ("dragonbreath", "flamethrower2", "Dragon's Breath", "Crimson high-pressure flamer that throws fire further.", "flamer", "crimson", "flamer", 5200, 14, (1.25, 1.25, 1.0, 0.85, 1.0)),
    # bows
    ("hunterrecurve", "bow", "Hunter Recurve", "Quiet recurve bow with walnut limbs. Arrows go right through.", "bow", "walnut", None, 600, 0, (1.25, 1.0, 1.1, 0.85, 1.2)),
    ("ravencomposite", "bow2", "Raven Composite", "Black composite bow with a green string silencer.", "bow", "black", None, 1500, 5, (1.25, 1.0, 1.1, 0.85, 1.25)),
    ("wardenlongbow", "bow3", "Warden Longbow", "Heavy war bow in rust and bone. Slow draw, huge hits.", "bow", "rust", None, 3200, 10, (1.3, 1.0, 1.1, 0.85, 1.3)),
]
assert len(W) == 55, len(W)

# melee: (suffix, base, title, desc, shape, palette, cost, day, (dmg, range, knock))
M = [
    ("splitter", "axe", "Lumberjack Splitter", "Long-handled splitting axe with an orange head.", "axe", "orange", 300, 0, (1.25, 1.05, 1.1)),
    ("slugger", "baseballbat", "Spiked Slugger", "Ash bat with a ring of nails driven through the barrel.", "bat", "walnut", 250, 0, (1.3, 1.0, 1.15)),
    ("ripper", "chainsaw", "Ripper Saw", "Two-stroke chainsaw with a yellow housing and long bar.", "chainsaw", "olive", 2400, 8, (1.25, 1.05, 1.0)),
    ("framer", "clawhammer", "Framer's Claw", "Steel framing hammer with a waffle face.", "hammer", "steel", 150, 0, (1.3, 1.0, 1.1)),
    ("bowie", "combatknife", "Ranger Bowie", "Wide clip-point knife with a leather grip.", "knife", "walnut", 200, 0, (1.3, 1.0, 1.0)),
    ("pryking", "crowbar", "Pry King", "Red steel pry bar. Opens doors and skulls.", "crowbar", "crimson", 200, 0, (1.3, 1.0, 1.1)),
    ("obsidian", "darksaber", "Obsidian Katana", "Black-steel katana with a gold collar. Forged, not glowing.", "sword", "gold", 5200, 14, (1.2, 1.05, 1.0)),
    ("bleacher", "foldingchair", "Bleacher Stool", "Welded steel stool. Somehow very effective.", "chair", "teal", 120, 0, (1.35, 1.0, 1.2)),
    ("boxcutter", "fruitknife", "Box Cutter", "Retractable utility blade. Fast and nasty.", "knife", "orange", 80, 0, (1.35, 1.0, 1.0)),
    ("colossus", "gratesword", "Colossus Greatsword", "Two-handed slab of steel with a bone grip.", "sword", "bone", 4200, 12, (1.2, 1.05, 1.15)),
    ("forgemaul", "hammer", "Forge Maul", "Blacksmith's maul with a copper-banded head.", "hammer", "copper", 1300, 5, (1.25, 1.0, 1.2)),
    ("ronin", "japanesesword", "Ronin Blade", "Plain katana with a navy wrap. Cuts clean.", "sword", "navy", 2200, 7, (1.2, 1.05, 1.0)),
    ("gilded", "lightsaber", "Gilded Broadsword", "Wide broadsword with a gold guard and a ruby pommel.", "sword", "gold", 5600, 15, (1.2, 1.05, 1.05)),
    ("barbedbat", "lucille", "Barbed Wire Bat", "Bat wrapped in rusty wire. Bleeds them out.", "bat", "rust", 1100, 4, (1.25, 1.0, 1.1)),
    ("odachi", "muramasa", "Crimson Odachi", "Very long blade with a red lacquered scabbard grip.", "sword", "crimson", 6200, 15, (1.2, 1.05, 1.0)),
    ("minerspick", "pickaxe", "Miner's Pick", "Heavy pick with a tan haft. Punches through helmets.", "pick", "tan", 900, 3, (1.25, 1.0, 1.1)),
    ("hedgesnap", "pruningshear", "Hedge Snapper", "Garden shears with green grips. Snip snip.", "shears", "forest", 600, 2, (1.3, 1.0, 1.0)),
    ("twinreapers", "pruningshearx", "Twin Reapers", "Long-bladed shears for big hedges and bigger zombies.", "shears", "plum", 2600, 9, (1.25, 1.05, 1.0)),
    ("pike", "spear", "Pike", "Long steel-tipped pike. Keeps them at arm's length and then some.", "spear", "walnut", 700, 2, (1.25, 1.05, 1.1)),
    ("halberd", "spear2", "Halberd", "Pole axe with a hook and a spike.", "halberd", "steel", 2000, 6, (1.25, 1.05, 1.15)),
    ("trenchshovel", "spoon", "Trench Shovel", "Folding shovel with a sharpened edge.", "shovel", "olive", 500, 1, (1.3, 1.0, 1.1)),
    ("bearded", "vikingaxe", "Bearded Axe", "Hooked-blade hand axe with a leather-wrapped haft.", "axe", "walnut", 1700, 6, (1.25, 1.0, 1.1)),
    ("executioner", "waraxe", "Executioner", "Huge double-bit war axe with a bone handle.", "axe", "bone", 3800, 11, (1.25, 1.05, 1.2)),
]
assert len(M) == 23

# suits: (suffix, base, title, desc, tint rgb, cost, day, (armor, strength, speed, kick))
S = [
    ("nightwatch", "azsuit", "Nightwatch Armor", "Charcoal plate carrier with blue night markings.", (0.55, 0.62, 0.85), 8800, 14, (1.15, 1.05, 1.0, 1.0)),
    ("steelworker", "buildersuit", "Steelworker Rig", "Orange hi-vis gear with steel toe caps.", (1.0, 0.72, 0.45), 1500, 4, (1.15, 1.05, 1.0, 1.05)),
    ("foreman", "buildersuit2", "Foreman Harness", "Yellow climbing harness and a battered hard hat.", (1.0, 0.92, 0.5), 2300, 6, (1.2, 1.05, 1.0, 1.05)),
    ("biohazard", "chemicalsuit", "Biohazard Mk2", "Lime-green sealed suit. Spit doesn't stick.", (0.7, 1.0, 0.55), 900, 2, (1.15, 1.0, 1.0, 1.0)),
    ("courier", "hitmansuit", "Courier Suit", "Burgundy suit and gloves. Fast on its feet.", (0.85, 0.45, 0.5), 1400, 3, (1.1, 1.0, 1.1, 1.0)),
    ("bastion", "juggernautsuit", "Bastion EOD", "Bomb-disposal armor in desert tan. Barely moves, barely dies.", (0.95, 0.85, 0.65), 16500, 15, (1.15, 1.1, 1.0, 1.1)),
    ("templar", "knightsuit", "Templar Plate", "White and red knight plate. Heavy but honest.", (1.0, 0.85, 0.85), 11800, 13, (1.15, 1.05, 1.0, 1.05)),
    ("contractor", "mercenarysuit", "Desert Contractor", "Sand-colored plate carrier with chest rig.", (0.95, 0.85, 0.65), 1000, 1, (1.15, 1.0, 1.05, 1.0)),
    ("cbrnranger", "militarychemicalsuit", "CBRN Ranger", "Woodland CBRN suit with a filtered mask.", (0.6, 0.8, 0.55), 2700, 7, (1.15, 1.05, 1.0, 1.0)),
    ("titanexo", "poweredsuit", "Titan Exo Frame", "Gunmetal powered frame with orange actuators.", (0.75, 0.72, 0.7), 9900, 14, (1.2, 1.1, 1.0, 1.1)),
    ("precinct", "riotsuit", "Precinct Riot Gear", "Navy riot gear with shin guards and a visor.", (0.55, 0.62, 0.95), 1700, 5, (1.15, 1.0, 1.0, 1.05)),
    ("shogun", "samuraisuit", "Shogun Lacquer", "Black lacquered armor with gold lacing.", (0.6, 0.55, 0.5), 11500, 13, (1.15, 1.05, 1.05, 1.0)),
    ("lineman", "shocksuit", "Lineman Armor", "Insulated teal armor that bites back.", (0.5, 0.95, 0.95), 4200, 9, (1.15, 1.05, 1.0, 1.0)),
    ("scavenger", "survivorsuit", "Scavenger Coat", "Patched brown coat with lots of pockets.", (0.85, 0.7, 0.55), 250, 0, (1.2, 1.05, 1.05, 1.0)),
]
assert len(S) == 14

# tools: (suffix, base, title, desc, palette, cost, day, power mult)
T = [
    ("smokeflare", "airsupport", "Smoke Flare Strike", "Pop a red flare and an artillery battery handles the rest.", "crimson", 3400, 10, 1.25),
    ("jawtrap", "animaltrap", "Jaw Trap", "Spring steel trap. Holds anything that steps in.", "steel", 350, 0, 1.3),
    ("caltrops", "banana", "Caltrop Pouch", "A pouch of slippery oiled caltrops. They fall over a lot.", "tan", 250, 0, 1.2),
    ("radiobeacon", "cellphone", "Radio Beacon", "Calls in a noisy distraction on a timer.", "olive", 900, 3, 1.25),
    ("rallyflag", "checkpoint", "Rally Flag", "Plant it, hold the line, regroup here.", "navy", 500, 1, 1.2),
    ("fragmine", "claymoremine", "Fragment Mine", "Directional mine stuffed with steel balls.", "forest", 700, 2, 1.25),
    ("decoy", "duckgrenade", "Decoy Grenade", "Squeaks, flashes and pulls them in before it pops.", "orange", 600, 2, 1.25),
    ("stuncan", "flashbang", "Stun Canister", "Blinding canister with a longer stun.", "arctic", 450, 1, 1.3),
    ("pineapple", "grenade", "Pineapple Frag", "Classic ribbed frag grenade with a bigger blast.", "olive", 300, 0, 1.25),
    ("buzzsaw", "groundsaw", "Buzzsaw Trap", "Floor-mounted spinning blade. Keep your feet off.", "steel", 2400, 7, 1.25),
    ("contact", "impactgrenade", "Contact Grenade", "Explodes the moment it touches anything.", "crimson", 500, 1, 1.25),
    ("ration", "milk", "Field Ration", "Calories and caffeine in a tin. Patches you up.", "tan", 300, 0, 1.3),
    ("firebottle", "molotov", "Firebottle", "Bottle, rag, fuel. Burns longer than usual.", "walnut", 350, 0, 1.25),
    ("napalmjar", "molotov2", "Napalm Jar", "Sticky jelly fire in a mason jar.", "orange", 800, 3, 1.3),
    ("tripwire", "proximitymine", "Tripwire Mine", "Low-profile mine with a hair trigger.", "black", 900, 4, 1.25),
    ("wristpad", "smartwatch", "Tactical Wristpad", "Rugged wrist computer with extra intel.", "teal", 1200, 5, 1.0),
    ("spikestrip", "spikebarrier", "Spike Strip", "Folding road spikes that slow them to a crawl.", "steel", 700, 2, 1.25),
    ("clusterfrag", "grenade", "Cluster Frag", "Heavier frag with a wider kill radius.", "plum", 900, 6, 1.6),
    ("thermite", "molotov", "Thermite Canister", "Burns white hot for a long time.", "copper", 1400, 8, 1.6),
    ("breachermine", "claymoremine", "Breacher Mine", "Shaped charge mine. Huge damage in a narrow cone.", "rust", 1600, 9, 1.7),
]
assert len(T) == 20

# pets: (suffix, base item, title, desc, tint, cost, day, power mult)
P = [
    ("hawkeye", "drone1", "Hawkeye Drone", "Quad drone with a faster gun and a bigger mag.", (0.75, 0.85, 1.0), 20000, 15, 1.3),
    ("longbowmortar", "mortar", "Longbow Mortar", "Auto mortar with a shorter firing delay.", (0.8, 0.9, 0.7), 30000, 15, 1.3),
    ("rosie", "penny", "Rosie Mk2", "Rebuilt sentry robot with quicker cooldowns.", (1.0, 0.75, 0.8), 28000, 15, 1.3),
    ("rex", "pet1", "Rex", "German shepherd with sharp instincts. Acts more often.", (0.85, 0.7, 0.55), 1800, 2, 1.3),
    ("sabre", "pet2", "Sabre", "White tiger. Fast and mean.", (1.0, 1.0, 1.0), 15000, 13, 1.3),
    ("nugget", "pet3", "Nugget", "Golden hen that lays eggs faster.", (1.0, 0.85, 0.5), 2500, 3, 1.3),
    ("grizzly", "pet4", "Grizzly", "Brown bear with a bad temper.", (0.75, 0.55, 0.4), 30000, 15, 1.3),
    ("shadow", "pet5", "Shadow", "Black cat. Brings luck, supposedly.", (0.35, 0.35, 0.4), 22000, 14, 1.0),
]
assert len(P) == 8

# zombies: (suffix, base, title, tint, day_shift, (hp, dmg, money, speed), weight, scale)
Z = [
    ("rabidhound", "zombiedog", "Rabid Hound", (0.8, 0.55, 0.5), 2, (1.3, 1.2, 1.4, 1.1), None, 1.0),
    ("charredfireman", "zombiefirefighter", "Charred Fireman", (0.55, 0.45, 0.4), 2, (1.3, 1.2, 1.4, 1.0), None, 1.0),
    ("sprintersoldier", "zombiegearrunning", "Sprinter Soldier", (0.7, 0.8, 0.6), 3, (1.2, 1.2, 1.4, 1.15), None, 1.0),
    ("toxictrooper", "zombiegearvomiter", "Toxic Trooper", (0.6, 1.0, 0.5), 2, (1.3, 1.2, 1.4, 1.0), None, 1.0),
    ("patrolwalker", "zombiegearwalking", "Patrol Walker", (0.8, 0.8, 0.95), 2, (1.3, 1.2, 1.4, 1.0), None, 1.0),
    ("armoredbrute", "zombieheavygearwalking", "Armored Brute", (0.7, 0.7, 0.75), 3, (1.5, 1.3, 1.5, 0.95), None, 1.0),
    ("bikerrusher", "zombieriderruning", "Biker Rusher", (0.9, 0.6, 0.6), 2, (1.3, 1.2, 1.4, 1.1), None, 1.0),
    ("roadghoul", "zombieriderwalking", "Road Ghoul", (0.7, 0.75, 0.9), 3, (1.3, 1.2, 1.4, 1.0), None, 1.0),
    ("feralrunner", "zombierunning", "Feral Runner", (1.0, 0.7, 0.6), 3, (1.2, 1.2, 1.4, 1.15), None, 1.0),
    ("shieldhusk", "zombieshieldwalking", "Riot Shield Husk", (0.6, 0.7, 0.95), 2, (1.4, 1.2, 1.4, 1.0), None, 1.0),
    ("bilespitter", "zombievomiterwalking", "Bile Spitter", (0.8, 1.0, 0.6), 2, (1.3, 1.2, 1.4, 1.0), None, 1.0),
    ("bloatedtank", "zombiewalkingbeefy", "Bloated Tank", (0.85, 0.75, 0.95), 3, (1.4, 1.2, 1.5, 1.0), None, 1.0),
    ("overlord", "zombieheavygearwalking", "Overlord Dreadnought", (0.55, 0.3, 0.35), 10, (6.0, 2.0, 8.0, 0.85), 1, 1.35),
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
    out += struct.pack("<iiiB3x", int(cost), int(day), 0, 1)
    out += struct.pack("<fiB3x", float(weight if weight is not None else d["weight"]),
                       over.get("type", d["type"]), over.get("tur", d["tur"]))
    out += struct.pack("<iqiq", d["pf_fid"], d["pf_pid"], 0, 0)
    out += pack_str(desc)
    out += struct.pack("<iii", over.get("lim", d["lim"]), over.get("qty", d["qty"]), over.get("prio", d["prio"]))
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

    def read(self, path):
        return self.z.read(f"assets/bin/Data/{path}")

    def load(self, path):
        env = UnityPy.load(self.read(path))
        return env, list(env.files.values())[0]

    def ggm_path(self, key):
        ent = self.cmap[key]
        return self.ggm_sf.externals[ent["m_FileID"] - 1].path, ent["m_PathID"]

    def atlas_info(self, atlas_hex):
        if atlas_hex not in self._atlas:
            env, _ = self.load(atlas_hex)
            rects, names, imgs = {}, {}, {}
            for o in env.objects:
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

    def discover(self, base_item):
        """Return (atlas_hex, painted{pid:(role,name,w2,h2)}, referenced set)."""
        ipath, _, ppath = self.item_files(base_item)
        ienv, isf = self.load(ipath)
        penv, psf = self.load(ppath)
        iexts = [e.path for e in isf.externals]
        pexts = [e.path for e in psf.externals]
        atlas = WEAPON_ATLAS_ORIG if WEAPON_ATLAS_ORIG in iexts else (
            TOOLS_ATLAS_ORIG if TOOLS_ATLAS_ORIG in iexts else None)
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

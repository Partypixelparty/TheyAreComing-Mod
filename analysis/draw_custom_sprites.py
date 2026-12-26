# -*- coding: utf-8 -*-
"""Draw upgraded 2x HD BORDERLESS mil-spec pixel-art sprites for the 4 custom weapons.

Matches the exact visual language of They Are Coming (zero black cartoon outlines,
clean connected silhouettes, crisp 3-tone metallic shading, hollow grips/stocks,
tactical accents) at 2x native pixel density (PPU=32, same exact world size!).
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "mod_build", "custom_sprites")
ORIG_DIR = os.path.join(ROOT, "analysis", "orig_sprites")
PREVIEW_PATH = os.path.join(ROOT, "docs", "images", "tactical_4_preview.png")

def make(rows, pal):
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        assert len(row) == w, f"row {y} len {len(row)} != {w}"
        for x, ch in enumerate(row):
            if ch in (".", " "):
                continue
            assert ch in pal, f"unknown char {ch!r}"
            px[x, y] = pal[ch]
    return img

def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    for fn in os.listdir(OUT_DIR):
        if os.path.isfile(os.path.join(OUT_DIR, fn)):
            os.remove(os.path.join(OUT_DIR, fn))

    sprites = {}

    # ------------------------------------------------------------------
    # 1. MK-9 Viper Carbine (56x14 = 2x SCARH 28x7)
    #    Sleek OD-green / matte charcoal tactical DMR, low-profile green
    #    holo sight, fluted barrel + heavy ported titanium suppressor.
    # ------------------------------------------------------------------
    p_viper = {
        "a": (122, 146, 94, 255),   # OD highlight
        "b": (92, 114, 68, 255),    # OD mid
        "c": (64, 80, 48, 255),     # OD shadow
        "d": (62, 66, 70, 255),     # gunmetal highlight
        "e": (42, 46, 50, 255),     # gunmetal mid
        "f": (28, 30, 34, 255),     # gunmetal dark
        "s": (108, 116, 122, 255),  # steel port / bolt
        "g": (96, 255, 162, 255),   # crisp green holo dot / AP stripe
        "h": (36, 168, 96, 255),    # holo glass tint
    }
    sprites["tacvortex_body"] = make([
        ".........................eeeeeeeeee.....................",
        "........................edddddddddde....................",
        "........................ef..hhg...fe....................",
        ".aaaaaaaaaaaaaaa..aaaaaaaaaaaaaaaaaaaaaaaaaa..ssssssss..",
        ".fbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb..dddddddd..",
        ".fbbbbbbbbbbbbbbbbbbssbbbbbfbbfbbfbbfbbbbeeeffddddddddef",
        ".fbbccbbbbbbbbbbbbbbssebbbbeeeebbebbbbbbbffffffffeeeeeff",
        ".fb...ccbbbbbccccccbbbbbcccccccccbbbcccccccc..ffffffff..",
        ".fb....ccbbbbbbeeeebb....eeeeebbb...eee.................",
        ".fb.....cc...eebb..ee....eeee...........................",
        ".fb...........eebb.......eeee...........................",
        ".ff...........eebb......................................",
        "..............cccc......................................",
        "........................................................",
    ], p_viper)
    # Curved AP mag (6x10 = 2x MagazineSCARH 3x5)
    sprites["tacvortex_mag"] = make([
        "eeeeee",
        "dgggdd",
        "abbbbc",
        "abbbbc",
        "abbbbc",
        "cbbbcc",
        ".abbbc",
        ".abbbc",
        ".ccccc",
        ".eeeee",
    ], p_viper)

    # ------------------------------------------------------------------
    # 2. Riot-X12 Flak Cannon (40x8 = 2x KS23 20x4)
    #    Brutal borderless gunmetal auto-breacher, crimson anodized heat
    #    shroud w/ cooling vents, silver bolt, aggressive breacher choke.
    # ------------------------------------------------------------------
    p_riot = {
        "a": (176, 56, 52, 255),    # crimson highlight
        "b": (142, 40, 38, 255),    # crimson mid
        "c": (96, 26, 26, 255),     # crimson shadow
        "d": (86, 92, 102, 255),    # steel highlight
        "e": (54, 58, 66, 255),     # gunmetal mid
        "f": (34, 36, 42, 255),     # gunmetal dark
        "s": (192, 200, 212, 255),  # bright steel bolt
        "w": (242, 162, 72, 255),   # subtle brass sight bead
    }
    sprites["tacbreach_body"] = make([
        "................dddd..aaabaabaabaabw..ss",
        "eeeeeeeeeeeeedddssssdebbbbbbbbbbbbbddddd",
        "eeeeeeffffffeeeedsssefffffffffffffffeeee",
        "eeeeeee..eeeee..eeeeefffffffffffffffef..",
        "eee......eee....eeeee...................",
        "eee.....fff.....fff.....................",
        "fff.............fff.....................",
        "........................................",
    ], p_riot)
    # Ribbed crimson-polymer pump (16x4 = 2x WeaponKS23Pump 8x2)
    sprites["tacbreach_pump"] = make([
        "aafaaafaaafaaafa",
        "bbebbebbebbebbeb",
        "ccfccfccfccfccfc",
        "eeeeeeeeeeeeeeee",
    ], p_riot)
    # 4-Gauge Crimson-Brass Flak Shell (10x4 = 2x Bullet6 5x2)
    sprites["tacshell_flak"] = make([
        "wwbbbbbbbb",
        "wwaaaaaaaa",
        "wwbbbbbbbb",
        "eecccccccc",
    ], p_riot)

    # ------------------------------------------------------------------
    # 3. Vulcan-7 SAW (50x16 = 2x M249 25x8)
    #    Slate-blue/titanium heavy LMG with gleaming brass ammo belt,
    #    slotted barrel shroud, crisp reflex rail, folded bipod legs.
    # ------------------------------------------------------------------
    p_saw = {
        "a": (124, 152, 182, 255),  # titanium blue highlight
        "b": (88, 114, 142, 255),   # slate blue mid
        "c": (58, 76, 98, 255),     # slate blue shadow
        "d": (86, 94, 104, 255),    # steel highlight
        "e": (52, 58, 66, 255),     # gunmetal mid
        "f": (32, 36, 42, 255),     # gunmetal dark
        "g": (232, 188, 78, 255),   # brass belt round
        "h": (168, 128, 42, 255),   # brass shadow
        "s": (152, 166, 180, 255),  # bright muzzle / steel
    }
    sprites["tacaegis_body"] = make([
        "..................................................",
        "..................dddddddddddd....................",
        "..................eeaaaaaaaae.....................",
        "aaaaaaaaa.........aaaaaaaaaaaaaaaaaa...d..........",
        "fbbbbbbbbaaaa..aaabbbbbbbbbbbbbbbbbbssddssssssss..",
        "fbbbbbbbbbbbbbbbbbbbbbbggbbbfbbfbbfbddddddddddddss",
        "fbcccbbbbbbbebbbbbbbbbbhgbbbeeeeeeeeddddddddddddss",
        "fb..cccbbbbbebbbbbbcccccccccbbbbcccc..eeeeefff....",
        "fb....ccc...ee...eebb...bb...ee...ee..ee...ee.....",
        "ff..........ee...eebb...bb........ee..ee...ee.....",
        "............ee...eebb.............ee.......ee.....",
        "............ff...eebb.............ff..............",
        ".................ccbb.............................",
        ".................cccc.............................",
        "..................................................",
        "..................................................",
    ], p_saw)
    # Armored top feed cover (18x6 = 2x CockM249 9x3)
    sprites["tacaegis_cock"] = make([
        "....dddddddddd....",
        "aaaaaaaaaaaaaaaaaa",
        "bbbbbbbbbbbbbbbbbb",
        "bbbbbbgghggbbbbbbb",
        "ccccccddddcccccccc",
        "eeeeeeeeeeeeeeeeee",
    ], p_saw)
    # Heavy box mag w/ brass tracer stripe (6x10 = 2x MagazineM249 3x5)
    sprites["tacaegis_mag"] = make([
        "gghggh",
        "aaaaaa",
        "bbbbbb",
        "bbbbbb",
        "bccccb",
        "bbbbbb",
        "bbbbbb",
        "cccccc",
        "eeeeee",
        "ffffff",
    ], p_saw)

    # ------------------------------------------------------------------
    # 4. Helios-50 Railgun (42x14 = 2x SRSA2 21x7)
    #    Clean titanium & charcoal anti-materiel chassis, copper coil
    #    bands, crisp electric-cyan electromagnetic rail accelerator!
    # ------------------------------------------------------------------
    p_rail = {
        "a": (176, 188, 202, 255),  # titanium highlight
        "b": (126, 138, 152, 255),  # titanium mid
        "c": (78, 88, 102, 255),    # titanium shadow
        "d": (62, 68, 78, 255),     # dark frame mid
        "e": (36, 40, 48, 255),     # dark frame shadow
        "g": (208, 148, 62, 255),   # copper coil bright
        "h": (146, 98, 36, 255),    # copper coil shadow
        "q": (92, 246, 255, 255),   # electric cyan rail core
        "r": (38, 178, 214, 255),   # cyan rail glow
    }
    sprites["tacrail_body"] = make([
        "..............aaaaaaaaaa..................",
        "..............edddqrrdde..................",
        "..............ddddddddde..................",
        "aaaaaaaaaaaaaaaaaaaaaaaaaagghhgghhgghhdddd",
        "ebbbbbbbbbbbbbbbbbbbbbbbbbddddddddddddeeee",
        "ebbbbbbbbbbbbbccbbbbbbbbbbqqqqqqqqqqqqqqqq",
        "ebccbbbbbbbbbccccbbbbbcccbqqrrrrrrrrrrrrrq",
        "eb..ccccbbbbeeddebb...ccbbddddddddddddeeee",
        "eb.....cc...eebb..ee..ccbbgghhgghhgghhdddd",
        "ee..........eebb..ee..eeee................",
        "............eebb......eeee................",
        "............cccc..........................",
        "..........................................",
        "..........................................",
    ], p_rail)
    # Electromagnetic power cell mag (6x8 = 2x MagazineSRSA2 3x4)
    sprites["tacrail_mag"] = make([
        "ggqqgg",
        "aarrbb",
        "bbqqbb",
        "bbqqbb",
        "ccrrcc",
        "hhaahh",
        "dddddd",
        "eeeeee",
    ], p_rail)

    # Crisp brass-and-steel rifle casing (6x2 = 2x Bullet2 3x1)
    p_shell = {
        "g": (244, 224, 152, 255),
        "b": (204, 168, 84, 255),
        "s": (235, 242, 248, 255),
    }
    sprites["tacshell_rifle"] = make([
        "sggggb",
        "bbbbb.",
    ], p_shell)

    # Save PNGs
    for nm, img in sprites.items():
        img.save(os.path.join(OUT_DIR, f"{nm}.png"))
        print(f"  drew {nm:18s} {img.size[0]:2d}x{img.size[1]:2d}")

    # Side-by-side preview sheet: ORIGINAL (scaled 2x to match) vs NEW 2x HD (4x zoom total!)
    pairs = [
        ("MK-9 Viper Carbine (vs SCAR-H)", "items_scarh_pid66_WeaponSCARH.png", "tacvortex_body"),
        ("Viper AP Mag", "items_scarh_pid112_MagazineSCARH.png", "tacvortex_mag"),
        ("Riot-X12 Flak Cannon (vs KS-23)", "items_ks23_pid106_WeaponKS23.png", "tacbreach_body"),
        ("Riot-X12 Pump", "items_ks23_pid58_WeaponKS23Pump.png", "tacbreach_pump"),
        ("Vulcan-7 SAW (vs M249)", "items_m249_pid45_WeaponM249.png", "tacaegis_body"),
        ("Vulcan-7 Top Cover", "items_m249_pid15_CockM249.png", "tacaegis_cock"),
        ("Vulcan-7 Ammo Box", "items_m249_pid126_MagazineM249.png", "tacaegis_mag"),
        ("Helios-50 Railgun (vs SRS-A2)", "items_srsa2_pid149_WeaponSRSA2.png", "tacrail_body"),
        ("Helios-50 Power Cell", "items_srsa2_pid12_MagazineSRSA2.png", "tacrail_mag"),
    ]
    z_new = 4
    sheet_w = 560
    total_h = 34
    for _, _, cn in pairs:
        total_h += max(sprites[cn].height * z_new, 28) + 26
    sheet = Image.new("RGBA", (sheet_w, total_h), (34, 40, 50, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((16, 10), "ORIGINAL (left)   vs.   NEW 2x HD BORDERLESS MIL-SPEC (right)", fill=(124, 240, 190, 255))
    y = 34
    for label, ofn, cn in pairs:
        dr.text((16, y), label, fill=(230, 236, 244, 255))
        y += 15
        oi = Image.open(os.path.join(ORIG_DIR, ofn)).convert("RGBA")
        ci = sprites[cn]
        oz = oi.resize((oi.width * z_new * 2, oi.height * z_new * 2), Image.NEAREST)
        cz = ci.resize((ci.width * z_new, ci.height * z_new), Image.NEAREST)
        sheet.alpha_composite(oz, (16, y))
        sheet.alpha_composite(cz, (290, y))
        y += max(oz.height, cz.height, 28) + 11
    os.makedirs(os.path.dirname(PREVIEW_PATH), exist_ok=True)
    sheet.save(PREVIEW_PATH)
    print(f"Saved preview: {PREVIEW_PATH}")

if __name__ == "__main__":
    build_all()

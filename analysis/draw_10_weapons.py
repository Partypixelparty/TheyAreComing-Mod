# -*- coding: utf-8 -*-
"""Generate ALL 10 brand-new 2x HD borderless mil-spec weapon sprites + mags + ammo casings.

Reuses the 4 polished v2 HD sprites already drawn and adds 6 MORE completely new,
unique weapon designs + magazines + custom cock handle for Nova-12!
Renders a single contact sheet of all 10 weapons + mags for visual review.
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "mod_build", "custom_sprites")
PREVIEW_PATH = os.path.join(ROOT, "docs", "images", "tactical_10_preview.png")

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

def build_new_6():
    os.makedirs(OUT_DIR, exist_ok=True)
    sprites = {}

    # 5. Spectre-9K PDW (30x12 = 2x P90 15x6) + top clear mag (18x4 = 2x 9x2)
    #    Matte stealth graphite + arctic teal accents + compact integrated suppressor
    p_spec = {
        "a": (96, 108, 120, 255),   # graphite highlight
        "b": (58, 66, 76, 255),     # graphite mid
        "c": (36, 40, 48, 255),     # graphite shadow
        "t": (72, 214, 224, 255),   # arctic teal rail/mag stripe
        "u": (38, 138, 152, 255),   # deep teal
        "s": (152, 168, 182, 255),  # steel muzzle
        "d": (28, 32, 38, 255),     # dark hole/pad
    }
    sprites["tacspectre_body"] = make([
        "..............aatttaa.........",
        ".............abbbbbbba........",
        "daaaaaaaaaaaaaabbbbbbaa.......",
        "dbbbbbbbbbbbtbbbbbbbbbbsssssss",
        "dbbbbbbbbbbbubbbbbbbbbbcbbcbbs",
        "dbbcccbbbbbccbbccbbbbbbccccccd",
        "db..ccbbbb..cc..ccbbbcc.......",
        "db...ccbbb..cc..bb...cc.......",
        "db....ccccccccccbb...cc.......",
        "dc.....cccccccccbb...cc.......",
        "dd..............cc...dd.......",
        "..............................",
    ], p_spec)
    sprites["tacspectre_mag"] = make([
        "atttttttttttttttta",
        "buuuuuuuuuuuuuuuub",
        "bbttttttttttttttbb",
        "cccccccccccccccccc",
    ], p_spec)

    # 6. Wraith-44 Vector (32x10 = 2x MAC11 16x5) + extended mag (4x14 = 2x 2x7)
    #    Desert FDE sand body + carbon frame + amber micro-dot optic
    p_wraith = {
        "a": (212, 182, 132, 255),  # FDE highlight
        "b": (172, 142, 96, 255),   # FDE mid
        "c": (122, 98, 62, 255),    # FDE shadow
        "d": (58, 60, 64, 255),     # carbon highlight
        "e": (36, 38, 42, 255),     # carbon dark
        "g": (255, 192, 68, 255),   # amber dot
        "s": (146, 152, 160, 255),  # barrel tip
    }
    sprites["tacwraith_body"] = make([
        "............ddggdd..............",
        "daaaaaaaaaaaeeeeeeaaaaaaaa......",
        "dbbbbbbbbbbbdeeddebbbbbbbbssssss",
        "dbbbbbbbccccdeeddebbbbbbbbeeeeee",
        "db..cc..ccc.eeee..cc..cc..eeee..",
        "de......eee.eeee..cc..cc........",
        "de..........eee...ee..ee........",
        "de..........eee...ee............",
        "............eee.................",
        "................................",
    ], p_wraith)
    sprites["tacwraith_mag"] = make([
        "gggg",
        "aaaa",
        "bbbb",
        "bbbb",
        "eeee",
        "bbbb",
        "bbbb",
        "cccc",
        "eeee",
        "cccc",
        "eeee",
        "eeee",
        "dddd",
        "eeee",
    ], p_wraith)

    # 7. Titan-108 AMR (78x20 = 2x BarrettM107 39x10) + heavy mag (10x10 = 2x 5x5)
    #    Heavy gunmetal anti-tank cannon + burnt-orange muzzle brake & high-power scope
    p_titan = {
        "a": (118, 126, 136, 255),  # gunmetal highlight
        "b": (76, 82, 90, 255),     # gunmetal mid
        "c": (48, 52, 58, 255),     # gunmetal dark
        "d": (32, 34, 38, 255),     # deep charcoal
        "o": (236, 118, 46, 255),   # burnt-orange accent/brake
        "p": (168, 72, 24, 255),    # dark orange
        "s": (182, 194, 208, 255),  # optic glass / chrome
        "q": (255, 196, 82, 255),   # lens glare
    }
    sprites["tactitan_body"] = make([
        "..........................aaaaaaa.............................................",
        ".....................aaaaaaaaaaaaaaaaa........................................",
        "....................adbbqssbbbbbbbssbda.......................................",
        "....................adbbbbbbbbbbbbbbbda.......................................",
        ".....................ccccc..cc..ccccc.........................................",
        ".daaaaaaaaaaaaaaaaaaaaaaa..aaaaaaaaaaaaaaaaaaaaaaaaa..........................",
        ".dbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbba.........................",
        ".dbbbbbbbbbbbbbbbbbbbssbbbbbbbbbddbbbddbbbddbbbddbbbddddddddddddddddddoooopooo",
        ".dbbccccbbbbbbbbbbbbbbbccbbbbbbbddbbbddbbbddbbbddbbbccccccccccccccccccdddddddd",
        ".db...cccbbbbbbbbbbccccccbbbbbbbccbbbccbbbccbbbccbbbddddddddddddddddddoooopooo",
        ".db....ccbbbbbccbbbbbbbbbccbbbbbbbbbbbbbcccccccccccc..........................",
        ".db.....cccccccccc...cc..ccbbbbbbbccbbbb..dd...dd.............................",
        ".db..................cc..ccbbbb...cc......dd...dd.............................",
        ".dc..................cc..ccbbb............dd...dd.............................",
        ".dd..................cc..ccbbb............dd..................................",
        ".....................dd..ddcc.................................................",
        ".........................ddcc.................................................",
        ".........................dddd.................................................",
        "..............................................................................",
        "..............................................................................",
    ], p_titan)
    sprites["tactitan_mag"] = make([
        "oooqqqoooo",
        "aaaaaaaaaa",
        "bbbbbbbbbb",
        "bbbbpbbbbb",
        "bbboobobbb",
        "bbbbpbbbbb",
        "cccccccccc",
        "dddddddddd",
        "ccccccccdd",
        "dddddddddd",
    ], p_titan)

    # 8. Phantom-VSS Blackout (50x14 = 2x VSS 25x7) + curved mag (6x10 = 2x 3x5)
    #    Matte obsidian + dark crimson-walnut skeleton stock + glowing emerald scope
    p_phan = {
        "a": (92, 98, 108, 255),    # obsidian highlight
        "b": (54, 58, 66, 255),     # obsidian mid
        "c": (34, 36, 42, 255),     # obsidian shadow
        "w": (136, 54, 48, 255),    # dark crimson-walnut stock
        "v": (92, 34, 30, 255),     # walnut shadow
        "g": (86, 238, 132, 255),   # night-vision green lens
        "s": (138, 148, 160, 255),  # suppressor rings
    }
    sprites["tacphantom_body"] = make([
        "....................aaaaaaa.......................",
        "...................abbgbbba.......................",
        "...................acccccca.......................",
        ".wwwwwwwwwwwwww..aaaaaaaaaaaaaaaaaaa..ssssss......",
        ".wwwwwwwwwwwwwwaabbbbbbbbbbbbbbbbbbb..bbbbbb..ss..",
        ".wwvv....vvwwwwbbbbbbssbbbbbbbbbbbbbssbbbbbbssbb..",
        ".ww..vv..vvwwwwbbbbbcccbbccccccbbbbbcccccccccccc..",
        ".ww..vv..vvwwwwwwcc..bb..bbbbbb..ccc..............",
        ".ww..vvvvvvww....vv..bb..bbbb.....................",
        ".vv..vvvvvvvv....vv..cc..cccc.....................",
        ".vv..............vv..cc...........................",
        ".vv..............cc...............................",
        "..................................................",
        "..................................................",
    ], p_phan)
    sprites["tacphantom_mag"] = make([
        "gggggg",
        "aaaaaa",
        "bbbbbb",
        "bwwwbb",
        "bvvvbb",
        ".bbbbb",
        ".ccccc",
        ".bbbbb",
        ".ccccc",
        ".ddddd" if False else ".ccccc",
    ], p_phan)

    # 9. Nova-12 Drum Auto (46x18 = 2x AA12 23x9) + cock (12x4 = 2x 6x2) + drum mag (6x12 = 2x 3x6)
    #    Arctic steel-white chassis + bright hazard yellow industrial accents
    p_nova = {
        "a": (218, 224, 232, 255),  # arctic highlight
        "b": (168, 178, 190, 255),  # arctic mid
        "c": (112, 122, 136, 255),  # arctic shadow
        "d": (48, 54, 62, 255),     # dark frame
        "y": (244, 198, 42, 255),   # hazard yellow
        "z": (182, 138, 24, 255),   # yellow shadow
        "s": (86, 94, 106, 255),    # steel barrel
    }
    sprites["tacnova_body"] = make([
        "...........dd........................dd.......",
        "...........dy........................dy.......",
        "...........dd.........dddd...........dd.......",
        "...........dd.........daaa...........dd.......",
        ".daaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaadd.......",
        ".dbbbbbbbbbbbbbbbbdddddbbbbbbbbbbbbbbsssssssss",
        ".dbbbbbbbbbbbyybbbdddddbbbbbbbbbbbbsdsdsdsdsss",
        ".dbbbbbbccccbzzccbbbbbbbbbccccccccccsssssssssd",
        ".dbbcccc....bbbccbbbbbbbccdddddddddddd........",
        ".db.........bbbccbbbbbbb..cc..................",
        ".db.........bb.ccbbbbbb...cc..................",
        ".dc............ccbbbbb....dd..................",
        ".dd............ddccbb.........................",
        "...............ddccbb.........................",
        "...............dddddd.........................",
        "..............................................",
        "..............................................",
        "..............................................",
    ], p_nova)
    sprites["tacnova_cock"] = make([
        "ddaaaaaaaaad",
        "aabbbbbbbbba",
        "bbcccccccccb",
        "dddddddddddd",
    ], p_nova)
    sprites["tacnova_mag"] = make([
        "yyyyyy",
        "zzzzzz",
        "aaaaaa",
        "bbbbbb",
        "bbbbbb",
        "byyyyb",
        "bzzzzb",
        "bbbbbb",
        "cccccc",
        "cccccc",
        "dddddd",
        "dddddd",
    ], p_nova)

    # 10. Hyperion-X Pulse (42x14 = 2x AUG 21x7) + plasma cell mag (4x10 = 2x 2x5)
    #     Brushed silver bullpup + royal violet plasma core & reflex optic
    p_hyp = {
        "a": (208, 214, 226, 255),  # brushed silver highlight
        "b": (146, 154, 170, 255),  # silver mid
        "c": (92, 98, 114, 255),    # silver shadow
        "d": (44, 46, 56, 255),     # dark frame
        "v": (196, 98, 255, 255),   # royal violet plasma bright
        "w": (124, 48, 188, 255),   # deep violet core
        "s": (238, 198, 255, 255),  # plasma core white-violet
    }
    sprites["tachyperion_body"] = make([
        "..........dddddddddddd....................",
        ".........daavvvssvvvaad...................",
        "..........ddccccccccdd....................",
        ".daaaaaaaaaaaaaaaaaaaaaaaaaaaa............",
        ".dbbbbbbbbbbbbbbbbbbbbbbbbvvssaaaaaaaa....",
        ".dbbbbbbbbbbbwwwbbbbbbbbbbssssvvvvvvvvssss",
        ".dbbccccbbbbbvvvbbbccbbbbbvvsswwwwwwwwcccc",
        ".db...cccbbbbbbccbbccbbbbbcccccccccccc....",
        ".db....ccbb...bbcc..cc...bb...............",
        ".dc.....ccbb..bbcc..cc...cc...............",
        ".dd......cc...cccc..dd...dd...............",
        "..............dddd........................",
        "..........................................",
        "..........................................",
    ], p_hyp)
    sprites["tachyperion_mag"] = make([
        "svvs",
        "aava",
        "bbwb",
        "bbvb",
        "bbwb",
        "bbvb",
        "ccwc",
        "cccc",
        "dddd",
        "dddd",
    ], p_hyp)

    # Custom 2x HD ejected casings so ALL 10 weapons use 100% custom shell art
    p_shells = {
        "g": (250, 214, 104, 255),  # bright brass
        "b": (196, 152, 54, 255),   # mid brass
        "d": (118, 86, 28, 255),    # rim shadow
        "s": (214, 224, 236, 255),  # nickel/steel neck
        "y": (244, 198, 42, 255),   # 12g industrial yellow hull
        "z": (176, 132, 22, 255),   # 12g hull shadow
        "o": (242, 124, 48, 255),   # .50 AMR burnt-orange neck band
    }
    sprites["tacshell_pdw"] = make([
        "dbgs",
        "ddbb",
    ], p_shells)
    sprites["tacshell_12g"] = make([
        "sgyyyy",
        "dbzzzz",
    ], p_shells)
    sprites["tacshell_amr"] = make([
        "dbggggos",
        "ddbbbbdd",
    ], p_shells)

    for nm, im in sprites.items():
        im.save(os.path.join(OUT_DIR, f"{nm}.png"))
        print(f"  drew {nm:20s} {im.size[0]:2d}x{im.size[1]:2d}")

    # Build full 10-weapon showcase contact sheet!
    all_items = [
        ("1. MK-9 Viper Carbine", "tacvortex_body", "tacvortex_mag"),
        ("2. Riot-X12 Flak Cannon", "tacbreach_body", "tacbreach_pump"),
        ("3. Vulcan-7 SAW", "tacaegis_body", "tacaegis_mag"),
        ("4. Helios-50 Railgun", "tacrail_body", "tacrail_mag"),
        ("5. Spectre-9K PDW", "tacspectre_body", "tacspectre_mag"),
        ("6. Wraith-44 Vector", "tacwraith_body", "tacwraith_mag"),
        ("7. Titan-108 AMR", "tactitan_body", "tactitan_mag"),
        ("8. Phantom-VSS Blackout", "tacphantom_body", "tacphantom_mag"),
        ("9. Nova-12 Drum Auto", "tacnova_body", "tacnova_mag"),
        ("10. Hyperion-X Pulse", "tachyperion_body", "tachyperion_mag"),
    ]
    z = 3
    w_sheet = 520
    h_sheet = 34
    imgs = []
    for label, bnm, mnm in all_items:
        bi = Image.open(os.path.join(OUT_DIR, f"{bnm}.png")).convert("RGBA")
        mi = Image.open(os.path.join(OUT_DIR, f"{mnm}.png")).convert("RGBA")
        imgs.append((label, bi, mi))
        h_sheet += max(bi.height * z, mi.height * z, 28) + 24
    sheet = Image.new("RGBA", (w_sheet, h_sheet), (30, 36, 46, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((14, 10), "ALL 10 CUSTOM 2x HD WEAPONS + MAGAZINES (borderless mil-spec)", fill=(124, 240, 190, 255))
    y = 32
    for label, bi, mi in imgs:
        dr.text((14, y), label, fill=(230, 236, 244, 255))
        y += 14
        bz = bi.resize((bi.width * z, bi.height * z), Image.NEAREST)
        mz = mi.resize((mi.width * z, mi.height * z), Image.NEAREST)
        sheet.alpha_composite(bz, (14, y))
        sheet.alpha_composite(mz, (340, y))
        y += max(bz.height, mz.height, 28) + 10
    os.makedirs(os.path.dirname(PREVIEW_PATH), exist_ok=True)
    sheet.save(PREVIEW_PATH)
    print(f"Saved 10-weapon preview: {PREVIEW_PATH}")

if __name__ == "__main__":
    build_new_6()

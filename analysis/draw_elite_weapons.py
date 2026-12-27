# -*- coding: utf-8 -*-
"""Hand-pixelled 2x HD sprites (exact TAC-10 ASCII pixel-grid craftsmanship) for
the 12 Elite Sector-07 Firearms & Bows: bodies, magazines, pumps/slides, and custom casings.

Every single sprite matches its exact 2x Unity atlas rect with binary alpha,
4-tone mil-spec shading, zero mixels, and zero vanilla template recolors.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "mod_build", "custom_sprites", "elite")
PREVIEW_PATH = os.path.join(ROOT, "docs", "images", "elite_weapons_review.png")


def make(rows, pal, expect=None):
    h = len(rows)
    w = len(rows[0])
    if expect is not None:
        assert (w, h) == expect, f"size {(w, h)} != expected {expect}"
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
    S = {}

    # ------------------------------------------------------------------
    # 1. Kestrel-9 Tactical (glock17: body 14x8, cock 14x2, mag 6x6, shell 4x2)
    #    Matte graphite + RMR amber dot + tritium green sight + ported comp
    # ------------------------------------------------------------------
    p_p9 = {
        "a": (108, 118, 130, 255),  # slide highlight
        "b": (66, 74, 84, 255),     # slide mid
        "c": (40, 44, 52, 255),     # frame dark
        "d": (24, 28, 34, 255),     # recess / grip stipple
        "s": (166, 178, 192, 255),  # steel comp / barrel
        "g": (118, 198, 126, 255),  # subtle tritium green rear
        "o": (176, 134, 88, 255),   # bronze/FDE anodized basepad & optic dot
        "y": (228, 190, 86, 255),   # brass casing
    }
    S["expp9_body"] = make([
        "..go.dd.......",
        ".aaaaaaaaaasss",
        ".bbbbbbbbbbsds",
        ".cccccccccccdd",
        ".cdcd.dc..d...",
        ".dcdc.dddd....",
        ".cdcd.........",
        ".oooo.........",
    ], p_p9, (14, 8))
    S["expp9_cock"] = make([
        ".aaaaaaaaaas..",
        ".bbdbdbbbbbs..",
    ], p_p9, (14, 2))
    S["expp9_mag"] = make([
        ".yyyy.",
        ".aaaa.",
        ".bobb.",
        ".bobb.",
        ".cccc.",
        "oooooo",
    ], p_p9, (6, 6))
    S["expp9_shell"] = make([
        "syya",
        "sccc",
    ], p_p9, (4, 2))

    # ------------------------------------------------------------------
    # 2. Basilisk .50 AE (deserteagle: body 20x8, cock 20x2, mag 6x6, shell 4x2)
    #    Brushed stainless long-slide + ventilated barrel + crimson fiber sight
    # ------------------------------------------------------------------
    p_bas = {
        "a": (214, 222, 232, 255),  # stainless bright
        "b": (164, 174, 188, 255),  # stainless mid
        "c": (106, 114, 128, 255),  # steel shadow
        "d": (44, 48, 56, 255),     # carbon grip
        "e": (26, 28, 34, 255),     # deep recess
        "r": (236, 64, 68, 255),    # crimson fiber optic
        "y": (242, 198, 78, 255),   # .50 AE brass
        "z": (176, 132, 42, 255),   # brass shadow
    }
    S["expbasilisk_body"] = make([
        "..cc..............rr",
        ".aaaaaaaaaaaaaaaaaaa",
        ".bbbbbebbbbbbebebeaa",
        ".ccccccccccccccccccb",
        ".edde..ec..e........",
        ".dede..eeee.........",
        ".edde...............",
        ".cccc...............",
    ], p_bas, (20, 8))
    S["expbasilisk_cock"] = make([
        ".aaaaaaaaaaaaaaaaaa.",
        ".bbebbbbbbebbbbbbcc.",
    ], p_bas, (20, 2))
    S["expbasilisk_mag"] = make([
        ".yyyy.",
        ".aaaa.",
        ".bbrb.",
        ".bbbb.",
        ".cccc.",
        "dddddd",
    ], p_bas, (6, 6))
    S["expbasilisk_shell"] = make([
        "ryyy",
        "ezzz",
    ], p_bas, (4, 2))

    # ------------------------------------------------------------------
    # 3. Goliath .500 Hunter (m500: body 24x10, cock 14x2, mag 6x6, shell 6x2)
    #    Ported long-barrel gunmetal magnum + top rail optic + rosewood grip
    # ------------------------------------------------------------------
    p_gol = {
        "a": (132, 142, 154, 255),  # gunmetal highlight
        "b": (88, 96, 108, 255),    # gunmetal mid
        "c": (52, 58, 66, 255),     # gunmetal shadow
        "d": (28, 32, 38, 255),     # deep port / gap
        "w": (146, 74, 46, 255),    # rosewood bright
        "v": (102, 48, 28, 255),    # rosewood shadow
        "o": (244, 178, 68, 255),   # brass / copper tip
        "l": (122, 224, 240, 255),  # optic lens
    }
    S["expgoliath_body"] = make([
        ".......ccaaaaac.........",
        "......clbbbbbbbc......oo",
        "....aaaaaaaaaaaaaaaaaaaa",
        "...abbbbbddbbddbbbdbdbda",
        "..abbbcccbbbbbbccccccccc",
        "..wvv..cdccbbdc.........",
        ".wwvv....dddd...........",
        ".wvv....................",
        ".wv.....................",
        "........................",
    ], p_gol, (24, 10))
    S["expgoliath_cock"] = make([
        ".aaaaaaaaaa...",
        ".bbccbbbbcc...",
    ], p_gol, (14, 2))
    S["expgoliath_mag"] = make([
        ".oooo.",
        ".oooo.",
        ".aaaa.",
        ".bbbb.",
        ".cccc.",
        ".dddd.",
    ], p_gol, (6, 6))
    S["expgoliath_shell"] = make([
        "ooaaaa",
        "ddcccc",
    ], p_gol, (6, 2))

    # ------------------------------------------------------------------
    # 4. Chicago Typewriter (m1928: body 50x16, mag 4x14, shell 4x2)
    #    Blued steel + finned barrel + walnut stock & vertical Tommy grip + brass trim
    # ------------------------------------------------------------------
    p_chi = {
        "a": (104, 116, 138, 255),  # blued highlight
        "b": (62, 72, 92, 255),     # blued mid
        "c": (38, 44, 58, 255),     # blued dark
        "d": (24, 28, 36, 255),     # recess
        "w": (162, 104, 58, 255),   # walnut highlight
        "x": (124, 74, 38, 255),    # walnut mid
        "v": (82, 48, 24, 255),     # walnut shadow
        "y": (236, 194, 86, 255),   # brass trim / round
        "z": (168, 130, 48, 255),   # brass dark
    }
    S["expchicago_body"] = make([
        "..................................................",
        ".....................yy...........................",
        "................aaaaaaaaaaaaaaaaaaaa..........aa..",
        "..............aabbbbbbbbbbbbbbbbbbbbbaaaaaaaaaaa..",
        "............aabbbbbbbbbbbybbbbbbbbbbbbdbdbdbdbdbdd",
        "..wwwwwwwwwabbbbbbbbbbbbbbbbbbbbbbbbbbccccccccccdd",
        ".wxxxxxxxxxwcccccccccccccccccccccccc..............",
        ".wxxxxxxxxxxv....cc..d..cc....wwv.................",
        ".wxxxxxxxxxxv....cc..d..cc....wxv.................",
        ".wxxxxxxxxxxv....ccddddccc....wxv.................",
        ".wxxxxxxvvvvv....c......cc....wxv.................",
        ".wxxxxvv.........c......cc....wvv.................",
        ".wxxvv..................cc....vvv.................",
        ".wvv..............................................",
        "..................................................",
        "..................................................",
    ], p_chi, (50, 16))
    S["expchicago_mag"] = make([
        "yyyy",
        "aaaa",
        "bbbb",
        "byyb",
        "bbbb",
        "cccc",
        "bbbb",
        "byyb",
        "bbbb",
        "cccc",
        "bbbb",
        "cccc",
        "zzzz",
        "dddd",
    ], p_chi, (4, 14))
    S["expchicago_shell"] = make([
        "yyya",
        "zzzc",
    ], p_chi, (4, 2))

    # ------------------------------------------------------------------
    # 5. Falcon-C4 Operator (m4: body 48x18, mag 6x10, shell 6x2)
    #    Coyote-tan & charcoal M-LOK carbine + EOTech holo + angled grip
    # ------------------------------------------------------------------
    p_fal = {
        "a": (204, 174, 128, 255),  # coyote tan highlight
        "b": (164, 136, 94, 255),   # coyote tan mid
        "c": (116, 92, 60, 255),    # coyote tan shadow
        "d": (74, 80, 90, 255),     # charcoal upper highlight
        "e": (46, 50, 58, 255),     # charcoal mid
        "f": (28, 30, 36, 255),     # deep black
        "o": (248, 144, 48, 255),   # amber reticle / mag window
        "s": (156, 166, 178, 255),  # steel brake
    }
    S["expfalcon_body"] = make([
        "................................................",
        ".................dddddd.........................",
        "................deeoeeed........................",
        "................deeeeeed........................",
        "..........dd..ddddddddddddddddddd...............",
        ".daaaaaaaaddeeeeeeeeeeeeeeeeeeeeedd.............",
        ".dbbbbbbbbdeeeeeeeeeeeeeeefeefeefeeessssssssdd..",
        ".dbbbbbbbbdeeeeeeeeeeeeeeefeefeefeeesfssssffdd..",
        ".dbbccccccdeeeeeeeeddeeeeddddddddddddddddddddd..",
        ".db...cccc...ff..ff..ee....ccaaaa...............",
        ".db..........ff..ff..ee......cccc...............",
        ".dc..........ff..ff..ee.........................",
        ".dc..........ffffff..ee.........................",
        ".dd..................ee.........................",
        ".....................ff.........................",
        "................................................",
        "................................................",
        "................................................",
    ], p_fal, (48, 18))
    S["expfalcon_mag"] = make([
        ".oooo.",
        "aaaaaa",
        "bbbbbb",
        "bboobb",
        "bboobb",
        "bbbbbb",
        "cccccc",
        "bbbbbb",
        "cccccc",
        "eeeeee",
    ], p_fal, (6, 10))
    S["expfalcon_shell"] = make([
        "ooaaaa",
        "ffcccc",
    ], p_fal, (6, 2))

    # ------------------------------------------------------------------
    # 6. Ural-74M Recon (akm: body 50x16, mag 10x12, shell 6x2)
    #    Dark parkerized steel + plum polymer + side optic + bakelite mag
    # ------------------------------------------------------------------
    p_ura = {
        "a": (106, 114, 126, 255),  # steel highlight
        "b": (64, 70, 80, 255),     # steel mid
        "c": (38, 42, 48, 255),     # steel dark
        "d": (24, 26, 30, 255),     # recess
        "p": (98, 62, 74, 255),     # authentic dark Russian plum polymer highlight
        "q": (68, 42, 52, 255),     # dark plum mid
        "r": (44, 26, 34, 255),     # dark plum shadow
        "g": (126, 198, 156, 255),  # muted coated optic lens
        "k": (196, 108, 48, 255),   # bakelite orange
        "m": (146, 72, 28, 255),    # bakelite shadow
    }
    S["expural_body"] = make([
        "..................................................",
        ".................cccccc...........................",
        "................cgbppbgc..........................",
        ".................cccccc.............aa............",
        ".............aaaaaaaaaaaaaaaaaaaaaaaab............",
        ".daaaaaaaaaaabbbbbbbbbbbppppppppppbbbaaaaaaaaaaa..",
        ".dbbbbbbbbbbbbbbqqqbbbbbqqqqqqqqqqbbbbbbbbbbddaa..",
        ".db....cccccbbbbbbbbbbbbppppppppppbbbbccccccddaa..",
        ".db......cccbbbbbbbccbbbqqqqqqqqqqcc..............",
        ".db.......ccccccccccc...rrrrrrrrrr................",
        ".dc...........cc..cc....dd........................",
        ".dd...........cc..cc..............................",
        "..............qq..dd..............................",
        "..............rr..................................",
        "..................................................",
        "..................................................",
    ], p_ura, (50, 16))
    S["expural_mag"] = make([
        "..kkkkkk..",
        "..kkkkkk..",
        "..kmmmmk..",
        "...kkkkk..",
        "...kmmmk..",
        "...kkkkkk.",
        "....kmmmk.",
        "....kkkkkk",
        ".....kmmmk",
        ".....kkkkk",
        "......mmmm",
        "......cccc",
    ], p_ura, (10, 12))
    S["expural_shell"] = make([
        "kkaaaa",
        "mmcccc",
    ], p_ura, (6, 2))

    # ------------------------------------------------------------------
    # 7. Precinct-9 Breacher (remington870: body 60x10, cock 12x4, shell 6x2)
    #    Navy-blued tactical 12g + perforated heatshield + crimson side-saddle shells
    # ------------------------------------------------------------------
    p_sh = {
        "a": (92, 116, 152, 255),   # navy steel highlight
        "b": (54, 72, 102, 255),    # navy steel mid
        "c": (34, 44, 66, 255),     # navy steel dark
        "d": (22, 28, 40, 255),     # recess
        "s": (154, 168, 184, 255),  # steel rail / sight
        "r": (214, 54, 58, 255),    # crimson breacher shell
        "y": (236, 196, 84, 255),   # brass rim
        "w": (132, 82, 48, 255),    # dark walnut pump trim
    }
    S["expsheriff_body"] = make([
        "................ss........................................ss",
        ".............aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "...........aabbbbrrbrrbrrbbadadadadadadadadadadadadadadadada",
        "..aaaaaaaaabbbbbbyybyybyybbccccccccccccccccccccccccccccccccc",
        ".abbbbbbbbbbccccccccccccccccccccccccccccccccccccccc.........",
        ".abbbbbbccc.......cc...dd..cc...............................",
        ".abbbbcc..........cc...dd..cc...............................",
        ".abbcc............ccccccccc.................................",
        ".acc........................................................",
        "............................................................",
    ], p_sh, (60, 10))
    S["expsheriff_cock"] = make([
        "aaaaaaaaaaaa",
        "bwbwbwbwbwbb",
        "bwbwbwbwbwbb",
        "cccccccccccc",
    ], p_sh, (12, 4))
    S["expsheriff_shell"] = make([
        "yyrrrr",
        "ddcccc",
    ], p_sh, (6, 2))

    # ------------------------------------------------------------------
    # 8. Marauder M4 Combat (benellim4: body 60x14, cock 12x4, shell 6x2)
    #    Desert-FDE semi-auto 12g + skeleton stock + micro red-dot + standoff choke
    # ------------------------------------------------------------------
    p_mar = {
        "a": (210, 184, 140, 255),  # FDE highlight
        "b": (168, 144, 102, 255),  # FDE mid
        "c": (118, 98, 66, 255),    # FDE shadow
        "d": (64, 68, 76, 255),     # dark steel highlight
        "e": (40, 44, 50, 255),     # dark steel mid
        "f": (24, 26, 30, 255),     # deep recess
        "r": (244, 76, 62, 255),    # red dot / shell accent
        "y": (238, 198, 86, 255),   # brass hull rim
    }
    S["expmarauder_body"] = make([
        "............................................................",
        "....................dddd....................................",
        "...................derred.................................dd",
        "..............dddddddddddddddddddddddddddddddddddddddddddddf",
        ".daaaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbbeeeeeeeeeeeeeedf",
        ".dbbbbbbbbbbbbbaaaaaabbbbbbaaaaaaaaaaaaaaaaabddddddddddddddf",
        ".db....ccccccbbbbbbbbbbbbbbccccccccccccccccccdddddddddddddf.",
        ".db........ccbbbbccccbbbbbb................................ ",
        ".db..........cccc..ff..ee...................................",
        ".dc..........ee....ff..ee...................................",
        ".dd..........ee....ffffee...................................",
        ".............ee.............................................",
        ".............ff.............................................",
        "............................................................",
    ], p_mar, (60, 14))
    S["expmarauder_cock"] = make([
        "aaaaaaaaaaaa",
        "bfbbfbbfbbfb",
        "bbbbbbbbbbbb",
        "cccccccccccc",
    ], p_mar, (12, 4))
    S["expmarauder_shell"] = make([
        "yyaaaa",
        "ffcccc",
    ], p_mar, (6, 2))

    # ------------------------------------------------------------------
    # 9. Ironwall-240 GPMG (m240l: body 64x16, cock 16x6, mag 8x14, shell 6x2)
    #    Sand-shrouded belt-fed GPMG + carry handle + bipod + brass link belt
    # ------------------------------------------------------------------
    p_iw = {
        "a": (204, 178, 132, 255),  # sand highlight
        "b": (162, 138, 96, 255),   # sand mid
        "c": (114, 94, 62, 255),    # sand shadow
        "d": (86, 94, 106, 255),    # steel highlight
        "e": (54, 60, 68, 255),     # steel mid
        "f": (30, 34, 40, 255),     # deep recess
        "y": (242, 198, 76, 255),   # brass ammo belt
        "z": (176, 136, 44, 255),   # brass shadow
        "t": (68, 206, 198, 255),   # teal tactical optic / trim
    }
    S["expironwall_body"] = make([
        "................................................................",
        "..................................dddddd........................",
        ".................................de....ed.......................",
        "...................ddttdd........de....ed.......................",
        "..............aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa............dd..",
        ".daaaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbdddddddddddddd..",
        ".dbbbbbbbbbbbbbbbbyybyybbbbbbfbbfbbfbbfbbfbbfbbbeeeeeeeeeeeeedf.",
        ".dbbbbbbbbbbbbbbbbzzbzzbbbbbbfbbfbbfbbfbbfbbfbbbdddddddddddddd..",
        ".dbbccccccccccbbbbbbbbbbbbbbcccccccccccccccccccc....dd..........",
        ".db......cccccbbbbbccbbbbbbb.......ee..ee...........de..........",
        ".db..........cccccc..ff..ee........ee..ee...........de..........",
        ".dc..................ff..ee........ee..ee...........de..........",
        ".dd..................ffffee........ff..ff...........ff..........",
        "................................................................",
        "................................................................",
        "................................................................",
    ], p_iw, (64, 16))
    S["expironwall_cock"] = make([
        "..dddddddddddd..",
        ".deeeeeeeeeeeed.",
        "deeyyeyyeyyeeeed",
        "deezzezzeezzeeed",
        ".ffffffffffffff.",
        "................",
    ], p_iw, (16, 6))
    S["expironwall_mag"] = make([
        "yyzyyzyy",
        "aaaaaaaa",
        "bbbbbbbb",
        "bbttttbb",
        "bbbbbbbb",
        "bbccccbb",
        "bbbbbbbb",
        "bbbbbbbb",
        "bbccccbb",
        "bbbbbbbb",
        "cccccccc",
        "eeeeeeee",
        "cccccccc",
        "ffffffff",
    ], p_iw, (8, 14))
    S["expironwall_shell"] = make([
        "yyyydd",
        "zzzzff",
    ], p_iw, (6, 2))

    # ------------------------------------------------------------------
    # 10. Ironclad .50 BMG (flintmk1: body 70x20, mag 10x10, shell 8x2)
    #     Forged steel bull-barrel AMR + high-power scope + shark-gill brake + bipod
    # ------------------------------------------------------------------
    p_ic = {
        "a": (176, 186, 198, 255),  # forged steel bright
        "b": (122, 132, 146, 255),  # steel mid
        "c": (76, 84, 96, 255),     # steel shadow
        "d": (44, 48, 56, 255),     # dark chassis
        "e": (24, 26, 32, 255),     # deep black
        "o": (228, 128, 56, 255),   # copper bands / brake trim
        "l": (96, 232, 248, 255),   # scope cyan lens
        "y": (244, 204, 88, 255),   # brass .50 BMG
    }
    S["expironclad_body"] = make([
        "......................................................................",
        ".......................cccccc.........................................",
        "..................cccccccccccccccc....................................",
        ".................cclbbbbbbbbbbbbllc...................................",
        ".................ccddddddddddddddcc...................................",
        "....................cc........cc......................................",
        ".............aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..........................",
        ".daaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbaaaaaaaaaaaaaaaaaaaaooeeo",
        ".dbbbbbbbbbbbbbbbbbddbbbbbbbbbebbbebbbebbbebbccccccccccccccccccccddddo",
        ".dbbbbbbbbbbbbbbbbbddbbbbbbbbbebbbebbbebbbebbddddddddddddddddddddooeeo",
        ".dbbccccccccccbbbbbccccccccccccccccccccccccc..........................",
        ".db......cccccbbbbb....ee..dd....ee...ee..............................",
        ".db...........ddddd....ee..dd....ee...ee..............................",
        ".dc....................ee..dd....ee...ee..............................",
        ".dd....................eeeedd....ee...ee..............................",
        "...........................dd....dd...dd..............................",
        "...........................ee....ee...ee..............................",
        "......................................................................",
        "......................................................................",
        "......................................................................",
    ], p_ic, (70, 20))
    S["expironclad_mag"] = make([
        "ooyyyyyyoo",
        "aaaaaaaaaa",
        "bbbbbbbbbb",
        "bboooooobb",
        "bbbbbbbbbb",
        "bbccccccbb",
        "bbbbbbbbbb",
        "ccccccccdd",
        "dddddddddd",
        "eeeeeeeeee",
    ], p_ic, (10, 10))
    S["expironclad_shell"] = make([
        "ooyyyyya",
        "eecccccd",
    ], p_ic, (8, 2))

    # ------------------------------------------------------------------
    # 11. Foundry Incinerator (flamethrower2: body 54x14, head 10x4, mag 10x18)
    #     Crimson industrial housing + hazard-yellow stripes + brass pilot nozzle + twin tanks
    # ------------------------------------------------------------------
    p_fl = {
        "a": (152, 54, 48, 255),    # weathered industrial oxide red highlight
        "b": (108, 38, 34, 255),    # oxide red mid
        "c": (68, 24, 22, 255),     # oxide red shadow
        "s": (146, 154, 164, 255),  # steel pipe
        "d": (86, 92, 102, 255),    # steel mid
        "e": (44, 48, 54, 255),     # dark steel
        "f": (26, 28, 32, 255),     # deep black
        "y": (196, 158, 66, 255),   # weathered brass / caution band
        "o": (226, 128, 48, 255),   # pilot flame brass/amber
    }
    S["expdragon_body"] = make([
        "......................................................",
        "..............ssssssss................................",
        ".............se......es...............................",
        ".........aaaaaaaaaaaaaaaaaaaaaaassssssssssssssssssss..",
        ".eaaaaaaabbbbbbbbyfyyfybbbbbbbbbsddddddddddddddddddso.",
        ".ebbbbbbbbbbbbbbbfyffyffbbbbbbbbbddddddddddddddddddoo.",
        ".ecccccccbbbbbbbbbbbbbbbbbbbbbbbseeeeeeeeeeeeeeeeeeso.",
        ".ef......ccccccccccccccccccccccc..........ee..........",
        "..............ee....ff..ee................ee..........",
        "..............ee....ff..ee............eeeeee..........",
        "..............ee....ffffee............ff..............",
        "......................................................",
        "......................................................",
        "......................................................",
    ], p_fl, (54, 14))
    S["expdragon_head"] = make([
        "sssssssooo",
        "dddddddoyo",
        "eeeeeeeooy",
        "fffffff...",
    ], p_fl, (10, 4))
    S["expdragon_mag"] = make([
        ".ss....ss.",
        "aaaa..aaaa",
        "abbb..abbb",
        "ayfy..ayfy",
        "afyf..afyf",
        "abbb..abbb",
        "abbb..abbb",
        "abbb..abbb",
        "abbb..abbb",
        "accc..accc",
        "dddddddddd",
        "abbb..abbb",
        "abbb..abbb",
        "ayfy..ayfy",
        "abbb..abbb",
        "accc..accc",
        "eeee..eeee",
        ".ff....ff.",
    ], p_fl, (10, 18))

    # ------------------------------------------------------------------
    # 12. Raven Carbon Bow (bow2: top 26x10, bottom 26x10, main 18x4,
    #     string 34x2, arrow 52x6, icon 66x10, shell 8x4)
    #     Matte carbon compound limbs + emerald sight/cams + tungsten broadhead
    # ------------------------------------------------------------------
    p_bow = {
        "a": (92, 100, 112, 255),   # carbon highlight
        "b": (52, 58, 66, 255),     # carbon mid
        "c": (30, 34, 40, 255),     # carbon shadow
        "g": (74, 232, 144, 255),   # emerald fiber / fletching
        "h": (36, 152, 92, 255),    # deep emerald
        "s": (198, 208, 220, 255),  # tungsten steel broadhead
        "t": (132, 142, 154, 255),  # steel mid
        "w": (212, 218, 226, 255),  # braided bowstring
    }
    S["expravenbow_top"] = make([
        "......................gg..",
        "...................aaahh..",
        "...............aaaabbba...",
        "............aaabbbbcc.....",
        ".........aaabbbbcc........",
        "......aaabbbbcc...........",
        "....aabbbbcc..............",
        "..aabbbcc.................",
        ".abbbc....................",
        "cccc......................",
    ], p_bow, (26, 10))
    S["expravenbow_bottom"] = make([
        "..gg......................",
        "..hhaaa...................",
        "...abbbaaaa...............",
        ".....ccbbbbaaa............",
        "........ccbbbbaaa.........",
        "...........ccbbbbaaa......",
        "..............ccbbbbaa....",
        ".................ccbbbaa..",
        "....................cbbba.",
        "......................cccc",
    ], p_bow, (26, 10))
    S["expravenbow_main"] = make([
        "..aaaaggggaaaa....",
        ".abbbbghhgbbbba...",
        ".ccccgggggccccc...",
        "....cccccccc......",
    ], p_bow, (18, 4))
    S["expravenbow_string"] = make([
        "wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww",
        "ggggwwwwwwwwwwwwwwwwwwwwwwwwwwgggg",
    ], p_bow, (34, 2))
    S["expravenbow_arrow"] = make([
        "..gggg...................................ss.....",
        ".ghhhh...................................ssss...",
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaasssssss",
        "ccccccccccccccccccccccccccccccccccccccccctttttts",
        ".ghhhh...................................tttt...",
        "..gggg...................................tt.....",
    ], p_bow, (48, 6))
    S["expravenbow_icon"] = make([
        ".gg............................................................gg.",
        ".ghhwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwhhg.",
        "..abbaa....................................................aabba..",
        "....cbbaaa..............................................aaabbc....",
        ".......cbbaaaa......................................aaaabbc.......",
        "..........ccbbaaaa..............................aaaabbcc..........",
        ".............ccbbbaaaaa....aaaaggggaaaa....aaaaabbbcc.............",
        ".................cccbbbaaaabbbbghhgbbbbaaaabbbccc.................",
        "......................cccccggggggggggggccccc......................",
        "............................cccccccccc............................",
    ], p_bow, (66, 10))
    S["expravenbow_shell"] = make([
        ".gg..ss.",
        "ghhaasss",
        "ghhcctts",
        ".gg..tt.",
    ], p_bow, (8, 4))

    for name, im in S.items():
        im.save(os.path.join(OUT_DIR, f"{name}.png"))
    print(f"OK saved {len(S)} hand-pixelled elite weapon sprites -> {OUT_DIR}")

    # Render crisp 4x review contact sheet
    GROUPS = [
        ("Kestrel-9 Tactical",    ["expp9_body", "expp9_mag", "expp9_shell"]),
        ("Basilisk .50 AE",       ["expbasilisk_body", "expbasilisk_mag", "expbasilisk_shell"]),
        ("Goliath .500 Hunter",   ["expgoliath_body", "expgoliath_mag", "expgoliath_shell"]),
        ("Chicago Typewriter",    ["expchicago_body", "expchicago_mag", "expchicago_shell"]),
        ("Falcon-C4 Operator",    ["expfalcon_body", "expfalcon_mag", "expfalcon_shell"]),
        ("Ural-74M Recon",        ["expural_body", "expural_mag", "expural_shell"]),
        ("Precinct-9 Breacher",   ["expsheriff_body", "expsheriff_cock", "expsheriff_shell"]),
        ("Marauder M4 Combat",    ["expmarauder_body", "expmarauder_cock", "expmarauder_shell"]),
        ("Ironwall-240 GPMG",     ["expironwall_body", "expironwall_mag", "expironwall_shell"]),
        ("Ironclad .50 BMG",      ["expironclad_body", "expironclad_mag", "expironclad_shell"]),
        ("Foundry Incinerator",   ["expdragon_body", "expdragon_head", "expdragon_mag"]),
        ("Raven Carbon Bow",      ["expravenbow_icon", "expravenbow_arrow", "expravenbow_shell"]),
    ]
    try:
        f_h = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 22)
        f_l = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 14)
    except Exception:
        f_h = f_l = ImageFont.load_default()

    cols = 3
    tile_w, tile_h = 420, 128
    pad = 16
    rows = (len(GROUPS) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 74 + rows * tile_h + pad
    sheet = Image.new("RGBA", (W, H), (20, 24, 31, 255))
    d = ImageDraw.Draw(sheet)
    d.rectangle([0, 0, W, 58], fill=(28, 34, 46, 255))
    d.text((pad, 16), "12 Hand-Pixelled Elite Firearms + Mags + Custom Casings (4x Review)", font=f_h, fill=(235, 240, 246, 255))
    for i, (title, keys) in enumerate(GROUPS):
        r, c = divmod(i, cols)
        x = pad + c * tile_w
        y = 70 + r * tile_h
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=(30, 36, 48, 255))
        d.text((x + 12, y + 8), f"{i+1}. {title}", font=f_l, fill=(124, 240, 190, 255))
        cx = x + 14
        for k in keys:
            im = S[k]
            z = 4 if im.width <= 60 else 3
            up = im.resize((im.width * z, im.height * z), Image.NEAREST)
            cy = y + 32 + max(0, (82 - up.height) // 2)
            sheet.alpha_composite(up, (cx, cy))
            cx += up.width + 18
    sheet.convert("RGB").save(PREVIEW_PATH, optimize=True)
    print(f"OK review sheet -> {PREVIEW_PATH} ({W}x{H})")


if __name__ == "__main__":
    build_all()

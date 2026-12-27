# -*- coding: utf-8 -*-
"""Hand-pixelled 2x HD sprites (100% from scratch, borderless native TAC realism)
for 24 iconic real-world firearms + magazines/bolts/pumps + custom casings.

Zero vanilla template copies. Zero procedural flat recolors.
Renders two 4x visual QA contact sheets (12 guns each) for per-pixel inspection.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "mod_build", "custom_sprites", "elite")
QA1 = os.path.join(ROOT, "workflow", "cache", "qa_rw_weapons_1.png")
QA2 = os.path.join(ROOT, "workflow", "cache", "qa_rw_weapons_2.png")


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
    os.makedirs(os.path.dirname(QA1), exist_ok=True)
    S = {}

    # 1. Colt Python .357 (m686: body 18x10, cock 14x2, mag 6x6, shell 4x2)
    #    Royal blued steel + ventilated top rib + full underlug + checkered walnut grip
    p_py = {
        "a": (96, 112, 138, 255), "b": (56, 68, 90, 255), "c": (34, 42, 58, 255), "d": (20, 24, 34, 255),
        "w": (152, 92, 50, 255), "v": (104, 58, 30, 255), "y": (238, 196, 84, 255), "r": (212, 62, 54, 255),
    }
    S["rwpython_body"] = make([
        "......aa.aa.aa..rr",
        "....aaaaaaaaaaaaaa",
        "...abbbdbbbabbbbbb",
        "..abbbdbbbaccccccc",
        "..wvv..cdcc.......",
        ".wwvv...ddd.......",
        ".wvv..............",
        ".wv...............",
        "..................",
        "..................",
    ], p_py, (18, 10))
    S["rwpython_cock"] = make([".aaaaaaaaaa...", ".bbccbbbbcc..."], p_py, (14, 2))
    S["rwpython_mag"] = make([".yyyy.", ".yyyy.", ".aaaa.", ".bbbb.", ".cccc.", ".dddd."], p_py, (6, 6))
    S["rwpython_shell"] = make(["yyya", "ddcc"], p_py, (4, 2))

    # 2. Beretta M9A3 (glock17: body 14x8, cock 14x2, mag 6x6, shell 4x2)
    #    FDE Italian open-top slide exposing black barrel + threaded muzzle
    p_m9 = {
        "a": (204, 174, 128, 255), "b": (162, 134, 92, 255), "c": (112, 88, 56, 255),
        "d": (44, 48, 54, 255), "e": (24, 26, 30, 255), "y": (236, 194, 82, 255),
    }
    S["rwm9a3_body"] = make([
        "..a..ddddddd..",
        ".aaabbbbbbbdde",
        ".bbbbbbbbbbbbc",
        ".ccccccccccc..",
        ".cbcb.ec..c...",
        ".bcbc.eeee....",
        ".cbcb.........",
        ".dddd.........",
    ], p_m9, (14, 8))
    S["rwm9a3_cock"] = make([".aa..ddddaa...", ".bbbbbbbbbb..."], p_m9, (14, 2))
    S["rwm9a3_mag"] = make([".yyyy.", ".aaaa.", ".bbbb.", ".bcbc.", ".cccc.", "dddddd"], p_m9, (6, 6))
    S["rwm9a3_shell"] = make(["yyyd", "eecc"], p_m9, (4, 2))

    # 3. USP .45 Tactical (m1911: body 16x8, cock 14x2, mag 6x6, shell 4x2)
    #    Squared H&K dark-parkerized slide, tall sights, threaded barrel tip
    p_usp = {
        "a": (92, 98, 108, 255), "b": (54, 58, 66, 255), "c": (34, 36, 42, 255),
        "d": (20, 22, 26, 255), "s": (164, 174, 186, 255), "y": (238, 196, 84, 255),
    }
    S["rwusp45_body"] = make([
        "..s.........s...",
        ".aaaaaaaaaaaaadd",
        ".bbbbbbbbbbbbbsd",
        ".cccccccccccccc.",
        ".cbcb..dc..c....",
        ".bcbc..dddd.....",
        ".cbcb...........",
        ".dddd...........",
    ], p_usp, (16, 8))
    S["rwusp45_cock"] = make([".aaaaaaaaaaas.", ".bbdbdbbbbbbs."], p_usp, (14, 2))
    S["rwusp45_mag"] = make([".yyyy.", ".aaaa.", ".bbbb.", ".bbbb.", ".cccc.", "dddddd"], p_usp, (6, 6))
    S["rwusp45_shell"] = make(["yyys", "ddcc"], p_usp, (4, 2))

    # 4. Skorpion vz. 61 (mac11: body 32x10, mag 4x14, shell 4x2)
    #    Czech cold-war steel machine pistol + folded top wire stock + wooden grip
    p_vz = {
        "a": (108, 114, 124, 255), "b": (66, 72, 80, 255), "c": (40, 44, 50, 255),
        "d": (24, 26, 30, 255), "w": (146, 92, 54, 255), "v": (98, 58, 32, 255), "y": (236, 194, 82, 255),
    }
    S["rwskorpion_body"] = make([
        "......aaaaaaaaaaaaaaaaaa........",
        "......a................a........",
        "....aaaaaaaaaaaaaaaaaaaaa.......",
        "...abbbbbbbbbbbbbbbbbbbbbaaaaaaa",
        "...acccccccccccccccccccccddddddd",
        "...wv....dd..cc..cc.............",
        "..wwv....ddddcc..cc.............",
        "..wvv........cc..cc.............",
        "..vv.........dd.................",
        "................................",
    ], p_vz, (32, 10))
    S["rwskorpion_mag"] = make([
        "yyyy","aaaa","bbbb","bbbb","cccc","bbbb","bbbb",
        "cccc","bbbb","cccc","bbbb","cccc","dddd","dddd",
    ], p_vz, (4, 14))
    S["rwskorpion_shell"] = make(["yyya", "ddcc"], p_vz, (4, 2))

    # 5. MP7A1 (p90: body 30x12, mag 18x4, shell 4x2)
    #    H&K matte-slate compact PDW with full top rail, iron sights & folding foregrip
    p_mp7 = {
        "a": (98, 104, 114, 255), "b": (58, 62, 70, 255), "c": (36, 38, 44, 255),
        "d": (22, 24, 28, 255), "s": (152, 160, 172, 255), "y": (236, 194, 82, 255),
    }
    S["rwmp7_body"] = make([
        ".....aa.............aa........",
        "....aaaaaaaaaaaaaaaaaaa.......",
        "d..abbbbbbbbbbbbbbbbbbba......",
        "daaabbbbbbbbbbbbbbbbbbbbssssss",
        "dbbbbbbdbdbdbdbbbbbbbbbbdddddd",
        "dcccccccccccccccccccccc.......",
        "d....cc..dd..cc....cc.........",
        ".....cc..dd..cc....cc.........",
        ".....cc..ddddcc....cc.........",
        ".....cc......cc....dd.........",
        ".....dd......dd...............",
        "..............................",
    ], p_mp7, (30, 12))
    S["rwmp7_mag"] = make([
        "cbybbybbybbybbybbc",
        "aaaaaaaaaaaaaaaaaa",
        "bbbbbbbbbbbbbbbbbb",
        "cccccccccccccccccc",
    ], p_mp7, (18, 4))
    S["rwmp7_shell"] = make(["yyys", "ddcc"], p_mp7, (4, 2))

    # 6. UMP-45 (mp40: body 50x14, mag 4x16, shell 4x2)
    #    Boxy H&K polymer .45 SMG + side-folding skeleton stock + top rail
    p_ump = {
        "a": (92, 96, 104, 255), "b": (54, 58, 64, 255), "c": (34, 36, 42, 255),
        "d": (20, 22, 26, 255), "s": (146, 154, 166, 255), "y": (238, 196, 84, 255),
    }
    S["rwump45_body"] = make([
        "..................................................",
        ".................aa.............aa................",
        "................aaaaaaaaaaaaaaaaaaa...............",
        ".daaaaaaaaaaaaaabbbbbbbbbbbbbbbbbbba..............",
        ".dbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbsssssss.......",
        ".db...cccccccccbbbbbbddbbbddbbbddbbbddddddd.......",
        ".db........ccccbbbbbbcccccccccccccccc.............",
        ".dc..........ccbb....dd..cc..cc...................",
        ".dd..........ccbb....dd..cc..cc...................",
        ".............ccbb....ddddcc..cc...................",
        ".............cc..........cc..dd...................",
        ".............dd..........dd.......................",
        "..................................................",
        "..................................................",
    ], p_ump, (50, 14))
    S["rwump45_mag"] = make([
        "yyyy","aaaa","bbbb","bbbb","cccc","bbbb","bbbb","cccc",
        "bbbb","bbbb","cccc","bbbb","cccc","bbbb","dddd","dddd",
    ], p_ump, (4, 16))
    S["rwump45_shell"] = make(["yyya", "ddcc"], p_ump, (4, 2))

    # 7. PPSh-41 (m1928u: body 50x16, mag 4x12, shell 4x2)
    #    Iconic Soviet WWII perforated barrel shroud + slant brake + warm birch wood stock
    p_pp = {
        "a": (108, 114, 124, 255), "b": (66, 72, 82, 255), "c": (38, 42, 48, 255), "d": (20, 22, 26, 255),
        "w": (182, 126, 74, 255), "x": (142, 92, 48, 255), "v": (96, 58, 28, 255), "y": (236, 194, 82, 255),
    }
    S["rwppsh41_body"] = make([
        "..................................................",
        "..............................................aa..",
        "................aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..",
        "..............aabbbbbbbbbbbbbbbbbbdabdbdbdbdbdbba.",
        "..wwwwwwwwwwwabbbbbbbbbbbbbbbbbbbbdabdbdbdbdbdbba.",
        ".wxxxxxxxxxxxwcccccccccccccccccccccccccccccccccaa.",
        ".wxxxxxxxxxxxxvwwwwwwwwwwwwwcccc..................",
        ".wxxxxxxxxxxxxvxxxxxxxxxxxxv.dd...................",
        ".wxxxxxxxxxxxxvvvvvvvvvvvvvv......................",
        ".wxxxxxxxxvvv....dd..cc...........................",
        ".wxxxxxxvv.......dd..cc...........................",
        ".wxxxxvv.........dddddd...........................",
        ".wxxvv............................................",
        ".wvv..............................................",
        "..................................................",
        "..................................................",
    ], p_pp, (50, 16))
    S["rwppsh41_mag"] = make([
        "yyyy","aaaa","bbbb","cccc","bbbb","bbbb",
        "cccc","bbbb","bbbb","cccc","dddd","dddd",
    ], p_pp, (4, 12))
    S["rwppsh41_shell"] = make(["yyya", "ddcc"], p_pp, (4, 2))

    # 8. SKS Carbine (m1: body 56x14, cock 12x4, mag 6x6, shell 6x2)
    #    Classic Soviet laminated chestnut stock + gas tube + folded underbarrel steel bayonet
    p_sks = {
        "a": (118, 126, 138, 255), "b": (72, 78, 88, 255), "c": (42, 46, 54, 255), "d": (24, 26, 32, 255),
        "w": (166, 98, 52, 255), "x": (126, 68, 34, 255), "v": (82, 42, 20, 255),
        "s": (188, 198, 210, 255), "y": (236, 194, 82, 255),
    }
    S["rwsks_body"] = make([
        "........................................................",
        "...................................................aa...",
        ".......................aaaaaaaaaaaaaaaaa...........ab...",
        "................aaaaaaabbbbbbbbbbbbbbbbbaaaaaaaaaaaaa...",
        "..wwwwwwwwwwwwaabbbbbbbwwwwwwwwwwwwwwwwbbbbbbbbbbbbbb...",
        ".wxxxxxxxxxxxxwccccccccxxxxxxxxxxxxxxxxccccsssssssc.....",
        ".wxxxxxxxxxxxxvwwwwwwwwxxxxxxxxxxxxxxxxvvvsssssssss.....",
        ".wxxxxxxxxxxxxvxxxxxxxxxvvvvvvvvvvvvvvvvvv..............",
        ".wxxxxxxxxxvvvv..dd..cc.................................",
        ".wxxxxxxxvv......dd..cc.................................",
        ".wxxxxxvv........dddddd.................................",
        ".wxxxvv.................................................",
        ".wvv....................................................",
        "........................................................",
    ], p_sks, (56, 14))
    S["rwsks_cock"] = make(["aaaaaaaaaaaa","bbbbbbbbbbbb","cccccccccccc","dddddddddddd"], p_sks, (12, 4))
    S["rwsks_mag"] = make([".yyyy.","aaaaaa","bbbbbb","bbbbbb","cccccc","dddddd"], p_sks, (6, 6))
    S["rwsks_shell"] = make(["yyyyss", "ddddcc"], p_sks, (6, 2))

    # 9. Lee-Enfield No.4 (rifle2: body 52x10, top 42x2, cock 20x4, mag 6x4, shell 6x2)
    #    British .303 full-wood military rifle + brass buttplate + steel barrel nose
    p_enf = {
        "a": (106, 114, 126, 255), "b": (64, 70, 80, 255), "c": (38, 42, 48, 255), "d": (22, 24, 28, 255),
        "w": (152, 98, 56, 255), "x": (112, 68, 36, 255), "v": (74, 44, 22, 255), "y": (226, 184, 74, 255),
    }
    S["rwenfield_body"] = make([
        ".................................................a..",
        "..............aaaaaaaaawwwwwwwwwwwwwwwwwwwwwwwaaaa..",
        ".ywwwwwwwwwwwabbbbbbbbbxxxxxxxxxxxxxxxxxxxxxxxbbbb..",
        ".yxxxxxxxxxxxwcccccccccvvvvvvvvvvvvvvvvvvvvvvvcccc..",
        ".yxxxxxxxxxxxvwwwwwwwwwxxxxcc.......................",
        ".yxxxxxxxxvvvv..dd..cc.xxxxcc.......................",
        ".yxxxxxxvv......dddddd.vvvvcc.......................",
        ".yxxxxvv............................................",
        ".yxxvv..............................................",
        "....................................................",
    ], p_enf, (52, 10))
    S["rwenfield_top"] = make([
        "wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwaa",
        "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxbb",
    ], p_enf, (42, 2))
    S["rwenfield_cock"] = make([
        "....aaaaaaaaaaaa....",
        "...abbbbbbbbbbbba...",
        "...acccccccccccca...",
        ".......dddddd.......",
    ], p_enf, (20, 4))
    S["rwenfield_mag"] = make([".yyyy.","aaaaaa","bbbbbb","cccccc"], p_enf, (6, 4))
    S["rwenfield_shell"] = make(["yyyyya", "ddddcc"], p_enf, (6, 2))

    # 10. Winchester 1894 (rifle1: body 42x8, top 46x2, cock 20x6, mag 6x8, shell 6x2)
    #     Classic blued-steel saddle-ring lever action with slim walnut stock
    p_win = {
        "a": (98, 110, 132, 255), "b": (58, 66, 84, 255), "c": (36, 40, 52, 255), "d": (22, 24, 30, 255),
        "w": (162, 102, 56, 255), "x": (122, 72, 36, 255), "v": (80, 46, 22, 255), "y": (238, 196, 84, 255),
    }
    S["rwwin94_body"] = make([
        ".............aaaaaaaaaawwwwwwwwwwwaaaaaaaa",
        ".wwwwwwwwwwwabbbbbbbbbbxxxxxxxxxxxbbbbbbbb",
        ".xxxxxxxxxxxwccccccccccvvvvvvvvvvvcccccccc",
        ".xxxxxxxxxxxv....cc..dd...................",
        ".xxxxxxxxvvv....cc...dd...................",
        ".xxxxxxvv.......ccccccc...................",
        ".xxxxvv...................................",
        "..........................................",
    ], p_win, (42, 8))
    S["rwwin94_top"] = make([
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..",
        "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb..",
    ], p_win, (46, 2))
    S["rwwin94_cock"] = make([
        "...aaaaaaaaaaaaaa...",
        "..abbbbbbbbbbbbbba..",
        "..accccccccccccca...",
        ".....cc......cc.....",
        ".....cc......cc.....",
        "......cccccccc......",
    ], p_win, (20, 6))
    S["rwwin94_mag"] = make([".yyyy.",".yyyy.","aaaaaa","bbbbbb","bbbbbb","cccccc","cccccc","dddddd"], p_win, (6, 8))
    S["rwwin94_shell"] = make(["yyyyya", "ddddcc"], p_win, (6, 2))

    # 11. G36C (m4: body 48x18, mag 6x10, shell 6x2)
    #     Iconic tall hollow German carry-handle rail + vented polymer forend + skeleton stock
    p_g36 = {
        "a": (94, 100, 110, 255), "b": (56, 60, 68, 255), "c": (34, 36, 42, 255),
        "d": (20, 22, 26, 255), "s": (152, 160, 172, 255), "y": (236, 194, 82, 255),
    }
    S["rwg36c_body"] = make([
        "................................................",
        "................................................",
        ".............aaaaaaaaaaaaaaaaaaaaaaaaa..........",
        ".............abbbbbbbbbbbbbbbbbbbbbbba..........",
        ".............ac..cc...............cc.a..........",
        ".daaaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbba.........",
        ".dbbbbbbbbbbbbbbbbbbbbbbbbbbbbdabdbdbbbsssss....",
        ".db...cccccccbbbbbbbbbbbbbbbbbdabdbdbbbddddd....",
        ".db.......cccbbbbbbbbbbbbbbbbbcccccccccc........",
        ".dc.........ccbbbb..dd..cc..cc..................",
        ".dd.........ccbbbb..dd..cc..cc..................",
        "............cc......ddddcc..cc..................",
        "............cc..........cc..dd..................",
        "............dd..........dd......................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
    ], p_g36, (48, 18))
    S["rwg36c_mag"] = make([
        ".yyyy.","aaaaaa","byyyyb","bbbbbb","byyyyb","cccccc","bbbbbb","cccccc","dddddd","dddddd",
    ], p_g36, (6, 10))
    S["rwg36c_shell"] = make(["yyyyys", "ddddcc"], p_g36, (6, 2))

    # 12. FN FAL (scarh: body 56x14, mag 6x10, shell 6x2)
    #     Classic 7.62 NATO battle rifle with carry handle, long ribbed handguard & flash hider
    p_fal = {
        "a": (98, 104, 114, 255), "b": (60, 64, 72, 255), "c": (36, 38, 44, 255),
        "d": (20, 22, 26, 255), "o": (84, 98, 70, 255), "p": (54, 64, 44, 255), "y": (238, 196, 84, 255),
    }
    S["rwfnfal_body"] = make([
        "........................................................",
        ".......................aaaaaa...........................",
        "......................ab....ba..........................".replace("b","c") if False else "......................ac....ca..........................",
        "..............aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa......aa....",
        "..aaaaaaaaaaaabbbbbbbbbbbbbbbboooooooooooooobaaaaaaaaa..",
        ".abbbbbbbbbbbbbbbbbbbbbbbbbbbbpopopopopopopobbbbbdddaa..",
        ".abbbbbbbbbbccccccccccccccccccppppppppppppppcccccdddcc..",
        ".abbbbbbccc......cc..dd..cc.............................",
        ".abbbbcc.........cc..dd..cc.............................",
        ".abbcc...........cc..ddddcc.............................",
        ".acc.............dd.....................................",
        "........................................................",
        "........................................................",
        "........................................................",
    ], p_fal, (56, 14))
    S["rwfnfal_mag"] = make([
        ".yyyy.","aaaaaa","bbbbbb","bbbbbb","cccccc","bbbbbb","bbbbbb","cccccc","dddddd","dddddd",
    ], p_fal, (6, 10))
    S["rwfnfal_shell"] = make(["yyyyya", "ddddcc"], p_fal, (6, 2))

    # 13. FAMAS F1 (aug: body 42x14, mag 4x10, shell 4x2)
    #     Unmistakable French bullpup with tall square "bugle" carry handle & rear magazine
    p_fam = {
        "a": (96, 102, 112, 255), "b": (56, 60, 68, 255), "c": (34, 36, 42, 255),
        "d": (20, 22, 26, 255), "s": (154, 162, 174, 255), "y": (236, 194, 82, 255),
    }
    S["rwfamas_body"] = make([
        "..........................................",
        ".....aaaaaaaaaaaaaaaaaaaaaaaaaaa..........",
        ".....abbbbbbbbbbbbbbbbbbbbbbbbba..........",
        ".....ac..cc...............cc..ca..........",
        ".....ac..cc...............cc..ca..........",
        ".daaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa........",
        ".dbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbssssssss",
        ".dbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbdddddddd",
        ".dcccccccccccccccccccccccccccccccc........",
        ".db.....cc..........dd..cc................",
        ".dc.....cc..........dd..cc................",
        ".dd.....cc..........ddddcc................",
        "........dd..............dd................",
        "..........................................",
    ], p_fam, (42, 14))
    S["rwfamas_mag"] = make(["yyyy","aaaa","bbbb","bbbb","cccc","bbbb","bbbb","cccc","dddd","dddd"], p_fam, (4, 10))
    S["rwfamas_shell"] = make(["yyys", "ddcc"], p_fam, (4, 2))

    # 14. AS VAL (vss: body 50x14, mag 6x10, shell 4x2)
    #     Matte-charcoal Russian special forces rifle + fat integral suppressor + steel triangle stock
    p_val = {
        "a": (92, 98, 108, 255), "b": (54, 58, 66, 255), "c": (34, 36, 42, 255),
        "d": (20, 22, 26, 255), "p": (98, 66, 76, 255), "q": (64, 42, 50, 255), "y": (232, 184, 78, 255),
    }
    S["rwasval_body"] = make([
        "..................................................",
        "..................................................",
        ".............aaaaaaaaaaaaa........................",
        "............abbbbbbbbbbbbbaaaaaaaaaaaaaaaaaaaaaaaa",
        ".daaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbba",
        ".db....ccccbbbbbbbbbbbbbbbppppppppbbbbbbbbbbbbbbbc",
        ".db......ccbbbbbbbbbbbbbbbqqqqqqqqcccccccccccccccc",
        ".dc.......cccccccccc..dd..cc......................",
        ".dd.............cc....dd..cc......................",
        "................cc....ddddcc......................",
        "................cc........dd......................",
        "................dd................................",
        "..................................................",
        "..................................................",
    ], p_val, (50, 14))
    S["rwasval_mag"] = make([".yyyy.","aaaaaa","bbbbbb","bbbbbb","cccccc","bbbbbb","cccccc","bbbbbb","dddddd","dddddd"], p_val, (6, 10))
    S["rwasval_shell"] = make(["yyya", "ddcc"], p_val, (4, 2))

    # 15. M14 EBR (m16a1: body 56x14, mag 6x10, shell 6x2)
    #     Brushed-aluminum Mk14 chassis + precision scope + ventilated quad rail + collapsible stock
    p_ebr = {
        "a": (172, 180, 190, 255), "b": (118, 126, 138, 255), "c": (72, 78, 88, 255),
        "d": (38, 42, 48, 255), "e": (22, 24, 28, 255), "l": (122, 214, 232, 255), "y": (238, 196, 84, 255),
    }
    S["rwm14ebr_body"] = make([
        "........................................................",
        "..................dddddddddddddd........................",
        ".................dlbbbbbbbbbbbbld.......................",
        "..................ddd........ddd........................",
        ".............aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa............",
        ".daaaaaaaaaaabbbbbbbbbbbbbbbbbbdbdbdbdbdbdbbaaaaaaaaaaa.",
        ".dbbbbbbbbbbbbbbbbbbbbbbbbbbbbbdbdbdbdbdbdbbcccccddddda.",
        ".de....cccccbbbbbbbbbbbbbbbbbbbccccccccccccc............",
        ".de........ccbb....ee..dd..cc...........................",
        ".de..........cc....ee..dd..cc...........................",
        ".de..........cc....eeeedd..cc...........................",
        ".............dd.........................................",
        "........................................................",
        "........................................................",
    ], p_ebr, (56, 14))
    S["rwm14ebr_mag"] = make([".yyyy.","aaaaaa","bbbbbb","bbbbbb","cccccc","bbbbbb","bbbbbb","cccccc","dddddd","eeeeee"], p_ebr, (6, 10))
    S["rwm14ebr_shell"] = make(["yyyyya", "eecccc"], p_ebr, (6, 2))

    # 16. SPAS-12 (ks23: body 40x8, pump 16x4, shell 10x4)
    #     Iconic Italian combat shotgun with perforated heatshield & top-folding hook stock!
    p_sp = {
        "a": (106, 114, 126, 255), "b": (62, 68, 78, 255), "c": (38, 42, 48, 255),
        "d": (20, 22, 26, 255), "r": (204, 48, 48, 255), "y": (236, 194, 82, 255),
    }
    S["rwspas12_body"] = make([
        ".aaaaaaaaaaaaaaa........................",
        ".a............aa........................",
        ".....aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "....abbbbbbbbbbbdbdbdbdbdbdbdbdbdbdbdbba",
        "....acccccccccccbbbbbbbbbbbbbbbbbbbbbbbc",
        "....cc...dd..cc.cccccccccccccccccccccccc",
        "....cc...ddddcc.........................",
        "....dd..................................",
    ], p_sp, (40, 8))
    S["rwspas12_cock"] = make([
        "aaaaaaaaaaaaaaaa",
        "bdbdbdbdbdbdbdbb",
        "bbbbbbbbbbbbbbbb",
        "cccccccccccccccc",
    ], p_sp, (16, 4))
    S["rwspas12_shell"] = make([
        "yyrrrrrrrr",
        "yyrrrrrrrr",
        "ddcccccccc",
        "ddcccccccc",
    ], p_sp, (10, 4))

    # 17. Ithaca 37 Trench (remington870: body 60x10, pump 12x4, shell 6x2)
    #     Parkerized trench shotgun + ventilated shroud + bayonet lug + warm walnut stock/pump
    p_ith = {
        "a": (112, 118, 126, 255), "b": (68, 74, 82, 255), "c": (40, 44, 50, 255), "d": (22, 24, 28, 255),
        "w": (162, 102, 56, 255), "x": (120, 70, 36, 255), "v": (78, 44, 22, 255),
        "g": (64, 124, 68, 255), "y": (236, 194, 82, 255),
    }
    S["rwithaca_body"] = make([
        "..........................................................a.",
        ".............aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "...........aabbbbbbbbbbbbbbbdbdbdbdbdbdbdbdbdbdbdbdbdbdbdbba",
        "..wwwwwwwwwabbbbbbbbbbbbbbbbcccccccccccccccccccccccccccccccc",
        ".wxxxxxxxxxwccccccccccccccccccccccccccccccccccccccc..cc.....",
        ".wxxxxxxxxxv......cc...dd..cc...............................",
        ".wxxxxxxvvv.......cc...dd..cc...............................",
        ".wxxxxvv..........ccccccccc.................................",
        ".wxxvv......................................................",
        "............................................................",
    ], p_ith, (60, 10))
    S["rwithaca_cock"] = make(["wwwwwwwwwwww","wxwxwxwxwxwx","xxxxxxxxxxxx","vvvvvvvvvvvv"], p_ith, (12, 4))
    S["rwithaca_shell"] = make(["yygggg", "ddcccc"], p_ith, (6, 2))

    # 18. Winchester 1887 (browningcitori: body 32x12, cock 34x12, shell 6x2)
    #     Iconic sawed-off blued-steel & walnut lever-action 12-gauge shotgun
    p_87 = {
        "a": (108, 116, 132, 255), "b": (64, 70, 84, 255), "c": (38, 42, 52, 255), "d": (22, 24, 30, 255),
        "w": (162, 100, 54, 255), "x": (120, 68, 34, 255), "v": (78, 44, 20, 255),
        "r": (204, 52, 52, 255), "y": (236, 194, 82, 255),
    }
    S["rwwin1887_body"] = make([
        "................................",
        "................................",
        "..........aaaaaaaaaaaaaaaaaaaaaa",
        "........aabbbbbbbbwwwwwwwwbbbbbb",
        "..wwwwwwabbbbbbbbbxxxxxxxxcccccc",
        ".wxxxxxxwcccccccccvvvvvvvv......",
        ".wxxxxxxv...cc...cc.............",
        ".wxxxxvv....cc...cc.............",
        ".wxxvv.......ccccc..............",
        ".wvv............................",
        "................................",
        "................................",
    ], p_87, (32, 12))
    S["rwwin1887_cock"] = make([
        "..................................",
        "..................................",
        "............aaaaaaaaaaaaaaaaaaaaaa",
        "..........aabbbbbbbbwwwwwwwwbbbbbb",
        "....wwwwwwabbbbbbbbbxxxxxxxxcccccc",
        "...wxxxxxxwcccccccccvvvvvvvv......",
        "...wxxxxxxv...cc....cc............",
        "...wxxxxvv.....cc...cc............",
        "...wxxvv........ccccc.............",
        "...wvv............................",
        "..................................",
        "..................................",
    ], p_87, (34, 12))
    S["rwwin1887_shell"] = make(["yyrrrr", "ddcccc"], p_87, (6, 2))

    # 19. Saiga-12K Tactical (saiga12: body 54x16, cock 12x4, mag 6x14, shell 6x2)
    #     Tactical matte-black railed AK-12g with heavy shark-tooth breacher brake & extended box mag
    p_s12 = {
        "a": (98, 104, 114, 255), "b": (56, 60, 68, 255), "c": (34, 36, 42, 255), "d": (20, 22, 26, 255),
        "s": (164, 174, 186, 255), "r": (218, 56, 56, 255), "y": (236, 194, 82, 255),
    }
    S["rwsaiga12k_body"] = make([
        "......................................................",
        "..................dddd................................",
        ".................dbrrbd...............................",
        ".............aaaaaaaaaaaaaaaaaaaaaaaaaaaaa............",
        ".daaaaaaaaaaabbbbbbbbbbbbbbbbbdbdbdbdbdbbbaaaaaassss..",
        ".dbbbbbbbbbbbbbbbbbbbbbbbbbbbbdbdbdbdbdbbbccccccsdds..",
        ".db...ccccccbbbbbbbbbbbbbbbbbbcccccccccccc......ssss..",
        ".db.......ccbbbb....dd..cc..cc........................",
        ".dc.........cccc....dd..cc..cc........................",
        ".dd.................ddddcc..cc........................",
        "........................cc..dd........................",
        "........................dd............................",
        "......................................................",
        "......................................................",
        "......................................................",
        "......................................................",
    ], p_s12, (54, 16))
    S["rwsaiga12k_cock"] = make(["aaaaaaaaaaaa","bbbbbbbbbbbb","cccccccccccc","dddddddddddd"], p_s12, (12, 4))
    S["rwsaiga12k_mag"] = make([
        ".rrrr.","aaaaaa","bbbbbb","bbbbbb","cccccc","bbbbbb","bbbbbb",
        "cccccc","bbbbbb","bbbbbb","cccccc","bbbbbb","dddddd","dddddd",
    ], p_s12, (6, 14))
    S["rwsaiga12k_shell"] = make(["yyrrrr", "ddcccc"], p_s12, (6, 2))

    # 20. RPD Machine Gun (m1922: body 70x14, mag 10x14, shell 6x2)
    #     Classic Soviet 7.62x39 belt-fed LMG with wood stock/handguard, drum canister & bipod
    p_rpd = {
        "a": (106, 112, 122, 255), "b": (62, 68, 76, 255), "c": (38, 42, 48, 255), "d": (20, 22, 26, 255),
        "w": (162, 102, 54, 255), "x": (122, 70, 34, 255), "v": (80, 44, 20, 255),
        "g": (74, 96, 62, 255), "h": (46, 62, 38, 255), "y": (236, 194, 82, 255),
    }
    S["rwrpd_body"] = make([
        "......................................................................",
        "................................................................aa....",
        "................aaaaaaaaaaaaaaaaaaaa............................ab....",
        "..wwwwwwwwwwwwaabbbbbbbbbbbbbbbbbbbbaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..",
        ".wxxxxxxxxxxxxwbbbbbbbbbbbbbbbwwwwwwwwwwbbbbbbbbbbbbbbbbbbbbbbbbbbbb..",
        ".wxxxxxxxxxxxxvcccccccccccccccxxxxxxxxxxccccccccccccccccccccccdd......",
        ".wxxxxxxxxxvvvv.....cc..dd..ccvvvvvvvvvv....cc.......cc.......cc......",
        ".wxxxxxxxvv.........cc..dd..cc..............cc.......cc.......cc......",
        ".wxxxxxvv...........cc..ddddcc..............dd.......dd.......dd......",
        ".wxxxvv.............dd................................................",
        ".wvv..................................................................",
        "......................................................................",
        "......................................................................",
        "......................................................................",
    ], p_rpd, (70, 14))
    S["rwrpd_mag"] = make([
        "..yyyyyy..",
        ".gggggggg.",
        "gggggggggg",
        "ggghhhhggg",
        "gghggggghg",
        "gghgyyghgg",
        "gghggggghg",
        "ggghhhhggg",
        "gggggggggg",
        "hhhhhhhhhh",
        ".hhhhhhhh.",
        "..hhhhhh..",
        "...dddd...",
        "..........",
    ], p_rpd, (10, 14))
    S["rwrpd_shell"] = make(["yyyyya", "ddddcc"], p_rpd, (6, 2))

    # 21. MG3 (mg42: body 66x16, mag 10x12, cock 14x2, barrel 28x2, shell 6x2)
    #     Bundeswehr dark-parkerized 7.62 NATO GPMG with olive polymer stock & ventilated square shroud
    p_mg3 = {
        "a": (96, 102, 112, 255), "b": (56, 60, 68, 255), "c": (34, 36, 42, 255), "d": (20, 22, 26, 255),
        "g": (86, 102, 68, 255), "h": (56, 68, 44, 255), "y": (238, 196, 84, 255), "z": (172, 134, 46, 255),
    }
    S["rwmg3_body"] = make([
        "..................................................................",
        ".............................................................aa...",
        "................aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.....",
        ".dggggggggggggaabbbbbbbbbbbbbbbbbbbdbdbdbdbdbdbdbdbdbdbdbdbbbaaa..",
        ".dggggggggggggwbbbbbbbbbbbbbbbbbbbbdbdbdbdbdbdbdbdbdbdbdbdbbbdda..".replace("w","g"),
        ".dhhhhhhhhhhhhhccccccccccccccccccccccccccccccccccccccccccccccccc..",
        ".dhhhhhhccc.........cc..dd..cc......................cc............",
        ".dhhhhcc............cc..dd..cc......................cc............",
        ".dhhcc..............cc..ddddcc......................cc............",
        ".dcc................dd..............................dd............",
        "..................................................................",
        "..................................................................",
        "..................................................................",
        "..................................................................",
        "..................................................................",
        "..................................................................",
    ], p_mg3, (66, 16))
    S["rwmg3_mag"] = make([
        "yyzyyzyyzy",
        "gggggggggg",
        "gggggggggg",
        "gghhhhhhgg",
        "gggggggggg",
        "gggggggggg",
        "gghhhhhhgg",
        "gggggggggg",
        "hhhhhhhhhh",
        "hhhhhhhhhh",
        "cccccccccc",
        "dddddddddd",
    ], p_mg3, (10, 12))
    S["rwmg3_cock"] = make(["aaaaaaaaaaaaaa", "bbbbbbbbbbbbbb"], p_mg3, (14, 2))
    S["rwmg3_barrel"] = make(["aaaaaaaaaaaaaaaaaaaaaaaaaaaa", "cccccccccccccccccccccccccccc"], p_mg3, (28, 2))
    S["rwmg3_shell"] = make(["yyyyya", "zzzzcc"], p_mg3, (6, 2))

    # 22. SVD Dragunov (srsa2: body 42x14, cock 12x4, mag 6x8, shell 6x2)
    #     Classic Russian semi-auto sniper with wooden thumbhole stock, slotted handguard & grey PSO-1 scope
    p_svd = {
        "a": (122, 130, 142, 255), "b": (74, 80, 90, 255), "c": (44, 48, 56, 255), "d": (24, 26, 32, 255),
        "w": (166, 102, 54, 255), "x": (126, 72, 36, 255), "v": (82, 44, 20, 255),
        "l": (118, 224, 152, 255), "y": (238, 196, 84, 255),
    }
    S["rwsvd_body"] = make([
        "..........................................",
        "...........aaaaaaaaaaa....................",
        "..........albbbbbbbbbla...................",
        "...........cc.......cc....................",
        "........aaaaaaaaaaaaaaaaaaaa..............",
        ".wwwwwwabbbbbbbbbbbwwwwwwwwbaaaaaaaaaaaaaa",
        ".wxxxxwbbbbbbbbbbbbxdxdxdxdbcccccccccdddda",
        ".w..xxwccccccccccccvvvvvvvv...............",
        ".w...xx.....dd..cc........................",
        ".wvvvvv.....dd..cc........................",
        ".vvv........ddddcc........................",
        "..........................................",
        "..........................................",
        "..........................................",
    ], p_svd, (42, 14))
    S["rwsvd_cock"] = make(["aaaaaaaaaaaa","bbbbbbbbbbbb","cccccccccccc","dddddddddddd"], p_svd, (12, 4))
    S["rwsvd_mag"] = make([".yyyy.","aaaaaa","bbbbbb","bbbbbb","cccccc","bbbbbb","cccccc","dddddd"], p_svd, (6, 8))
    S["rwsvd_shell"] = make(["yyyyya", "ddddcc"], p_svd, (6, 2))

    # 23. CheyTac M200 (barrettm107: body 78x20, mag 10x10, shell 8x2)
    #     Iconic .408 Intervention in desert tan & charcoal with fluted barrel, carry handle & retractable stock
    p_m200 = {
        "a": (204, 178, 132, 255), "b": (160, 136, 94, 255), "c": (112, 92, 62, 255),
        "d": (84, 90, 100, 255), "e": (48, 52, 58, 255), "f": (24, 26, 30, 255),
        "l": (122, 218, 238, 255), "y": (242, 202, 86, 255),
    }
    S["rwm200_body"] = make([
        "..............................................................................",
        ".....................ddddddddddddddddd........................................",
        "....................dlbbbbbbbbbbbbbbbld.......................................",
        ".....................eee..........eee.........................................",
        ".....................................ddddddd..................................",
        "....................................de.....ed.................................",
        "..............aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..............................",
        ".daaaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbdddddddddddddddddddddddddddffd",
        ".dbbbbbbbbbbbbbbbbbbbddbbbbbbbbbfbbfbbfbbfbbfbbbeeeeeeeeeeeeeeeeeeeeeeeeeeeeed",
        ".de.....cccccbbbbbbbbddbbbbbbbbbfbbfbbfbbfbbfbbbdddddddddddddddddddddddddddffd",
        ".de.........ccbbbbbbbccccccccccccccccccccccccccc..............................",
        ".de...........ddddd....ff..ee........ee...ee..................................",
        ".de....................ff..ee........ee...ee..................................",
        ".de....................ff..ee........ee...ee..................................",
        ".......................ffffee........ee...ee..................................",
        ".....................................ff...ff..................................",
        "..............................................................................",
        "..............................................................................",
        "..............................................................................",
        "..............................................................................",
    ], p_m200, (78, 20))
    S["rwm200_mag"] = make([
        "yyyyyyyyyy","aaaaaaaaaa","bbbbbbbbbb","bbbbbbbbbb","bbccccccbb",
        "bbbbbbbbbb","bbbbbbbbbb","ccccccccdd","eeeeeeeeee","ffffffffff",
    ], p_m200, (10, 10))
    S["rwm200_shell"] = make(["yyyyyyyd", "ffccccce"], p_m200, (8, 2))

    # 24. M202 FLASH (m32: body 48x18, rocket 8x4)
    #     Iconic olive-drab 4-tube rectangular incendiary rocket launcher box + yellow hazard stripe
    p_202 = {
        "a": (118, 138, 84, 255), "b": (82, 98, 56, 255), "c": (50, 62, 34, 255), "d": (26, 30, 22, 255),
        "y": (244, 198, 58, 255), "r": (204, 52, 48, 255), "s": (156, 166, 178, 255),
    }
    S["rwm202_body"] = make([
        "................................................",
        "..................ssssssssss....................",
        ".................sd........ds...................",
        "...dddddddddddddddddddddddddddddddddddddddddd...",
        "..daaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaad..",
        "..dabbbbbbbbbbyybbbbbbbbbbbbbbbbbbbbbyybbbbbad..",
        "..dabbbbbbbbbbyybbbbbbbbbbbbbbbbbbbbbyybbbbbad..",
        "..daddddddddddddddddddddddddddddddddddddddddad..",
        "..dabbbbbbbbbbyybbbbbbbbbbbbbbbbbbbbbyybbbbbad..",
        "..dabbbbbbbbbbyybbbbbbbbbbbbbbbbbbbbbyybbbbbad..",
        "..dacccccccccccccccccccccccccccccccccccccccccd..",
        "...dddddddddddddddddddddddddddddddddddddddddd...",
        "............cc......dd..cc........cc............",
        "............cc......dd..cc........cc............",
        "............cc......ddddcc........dd............",
        "............dd..................................",
        "................................................",
        "................................................",
    ], p_202, (48, 18))
    S["rwm202_shell"] = make([
        "ss..rrrr",
        "ddbbbbbr",
        "ddcccccr",
        "ss..rrrr",
    ], p_202, (8, 4))

    for name, im in S.items():
        im.save(os.path.join(OUT_DIR, f"{name}.png"))
    print(f"OK saved {len(S)} hand-pixelled real-world weapon sprites -> {OUT_DIR}")

    # Render two 4x QA review sheets (12 guns each)
    GROUPS = [
        ("Colt Python .357",  ["rwpython_body", "rwpython_mag", "rwpython_shell"]),
        ("Beretta M9A3",      ["rwm9a3_body", "rwm9a3_mag", "rwm9a3_shell"]),
        ("USP .45 Tactical",  ["rwusp45_body", "rwusp45_mag", "rwusp45_shell"]),
        ("Skorpion vz. 61",   ["rwskorpion_body", "rwskorpion_mag", "rwskorpion_shell"]),
        ("MP7A1",             ["rwmp7_body", "rwmp7_mag", "rwmp7_shell"]),
        ("UMP-45",            ["rwump45_body", "rwump45_mag", "rwump45_shell"]),
        ("PPSh-41",           ["rwppsh41_body", "rwppsh41_mag", "rwppsh41_shell"]),
        ("SKS Carbine",       ["rwsks_body", "rwsks_mag", "rwsks_shell"]),
        ("Lee-Enfield No.4",  ["rwenfield_body", "rwenfield_mag", "rwenfield_shell"]),
        ("Winchester 1894",   ["rwwin94_body", "rwwin94_mag", "rwwin94_shell"]),
        ("G36C",              ["rwg36c_body", "rwg36c_mag", "rwg36c_shell"]),
        ("FN FAL",            ["rwfnfal_body", "rwfnfal_mag", "rwfnfal_shell"]),
        ("FAMAS F1",          ["rwfamas_body", "rwfamas_mag", "rwfamas_shell"]),
        ("AS VAL",            ["rwasval_body", "rwasval_mag", "rwasval_shell"]),
        ("M14 EBR",           ["rwm14ebr_body", "rwm14ebr_mag", "rwm14ebr_shell"]),
        ("SPAS-12",           ["rwspas12_body", "rwspas12_cock", "rwspas12_shell"]),
        ("Ithaca 37 Trench",  ["rwithaca_body", "rwithaca_cock", "rwithaca_shell"]),
        ("Winchester 1887",   ["rwwin1887_body", "rwwin1887_shell"]),
        ("Saiga-12K Tactical",["rwsaiga12k_body", "rwsaiga12k_mag", "rwsaiga12k_shell"]),
        ("RPD Machine Gun",   ["rwrpd_body", "rwrpd_mag", "rwrpd_shell"]),
        ("MG3",               ["rwmg3_body", "rwmg3_mag", "rwmg3_shell"]),
        ("SVD Dragunov",      ["rwsvd_body", "rwsvd_mag", "rwsvd_shell"]),
        ("CheyTac M200",      ["rwm200_body", "rwm200_mag", "rwm200_shell"]),
        ("M202 FLASH",        ["rwm202_body", "rwm202_shell"]),
    ]
    try:
        f_h = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 20)
        f_l = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 14)
    except Exception:
        f_h = f_l = ImageFont.load_default()

    for page, (part, outp) in enumerate(((GROUPS[:12], QA1), (GROUPS[12:], QA2)), 1):
        cols, tw, th, pad = 3, 410, 126, 16
        W, H = pad * 2 + cols * tw, 72 + 4 * th + pad
        sh = Image.new("RGBA", (W, H), (20, 24, 31, 255))
        d = ImageDraw.Draw(sh)
        d.rectangle([0, 0, W, 56], fill=(28, 34, 46, 255))
        d.text((pad, 16), f"24 New Hand-Pixelled Real-World Firearms — QA Sheet {page}/2", font=f_h, fill=(235, 240, 246, 255))
        for i, (title, keys) in enumerate(part):
            r, c = divmod(i, cols)
            x, y = pad + c * tw, 68 + r * th
            d.rounded_rectangle([x + 2, y, x + tw - 8, y + th - 8], radius=8, fill=(30, 36, 48, 255))
            d.text((x + 12, y + 8), f"{(page-1)*12 + i + 1}. {title}", font=f_l, fill=(124, 240, 190, 255))
            cx = x + 14
            for k in keys:
                im = S[k]
                z = 4 if im.width <= 58 else 3
                up = im.resize((im.width * z, im.height * z), Image.NEAREST)
                cy = y + 32 + max(0, (80 - up.height) // 2)
                sh.alpha_composite(up, (cx, cy))
                cx += up.width + 16
        sh.convert("RGB").save(outp, optimize=True)
        print(f"OK QA sheet -> {outp}")


if __name__ == "__main__":
    build_all()

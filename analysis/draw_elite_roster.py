# -*- coding: utf-8 -*-
"""Hand-crafted 2x HD sprites (TAC-10 craftsmanship standard) for the curated elite
Re-TACCED non-firearm roster:
  - 8 Elite Melee Weapons
  - 6 Elite Combat Suits (detailed 2x HD armor/helmets/plates mapped to exact ragdoll masks)
  - 6 Elite Tactical Tools (hand-pixelled 2x HD)
  - 3 Elite Pets & Support Units (Rex German Shepherd K9, Hawkeye Recon Drone, Site-09 Auto-Mortar)
  - 3 Iconic Sector-07 Infected & Apex Boss (Shield Husk, Sump Trooper, Overlord Dreadnought)

Outputs:
  mod_build/custom_sprites/elite/*.png
  mod_build/custom_sprites/elite/elite_sprite_map.json
  docs/images/elite_melee_tools_review.png
  docs/images/elite_suits_pets_zombies_review.png
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402
from draw_elite_weapons import make  # noqa: E402

OUT_DIR = os.path.join(ROOT, "mod_build", "custom_sprites", "elite")


def font(sz):
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def save_sp(name, im):
    fn = f"{name}.png"
    im.save(os.path.join(OUT_DIR, fn))
    return fn


# ---------------------------------------------------------------------------
# 1. Hand-Pixelled 8 Elite Melee Weapons (exact 2x Unity atlas rects)
# ---------------------------------------------------------------------------
def build_melee():
    M = {}

    # 1) Foundry Prybar (crowbar: 14x58) — crimson forged steel + beveled claw + dark grip wrap
    p_pry = {
        "a": (212, 66, 68, 255), "b": (162, 38, 42, 255), "c": (106, 24, 28, 255),
        "s": (214, 224, 236, 255), "t": (146, 156, 170, 255), "d": (44, 48, 56, 255), "e": (26, 28, 34, 255),
    }
    rows = [
        "....sssss.....",
        "...sstttss....",
        "..ss..tttts...",
        ".ss.....aaa...",
        ".s......aabb..",
        "........aabb..",
        ".......aabbc..",
    ]
    for _ in range(18):
        rows.append(".......aabbc..")
    for i in range(18):
        rows.append(".......edddd.." if i % 2 == 0 else ".......ddedd..")
    for _ in range(10):
        rows.append(".......aabbc..")
    rows += [
        "......aaabbc..",
        ".....ssstttc..",
        "....sssttt....",
        "...ssstt......",
        "...sst........",
    ]
    M["items/exppryking"] = {129: save_sp("exppryking_129", make(rows, p_pry, (14, 58)))}

    # 2) Sector-7 Bowie (combatknife: 4x26) — clip-point sawback steel + brass guard + leather grip
    p_bow = {
        "s": (222, 232, 242, 255), "t": (154, 166, 180, 255), "u": (92, 102, 114, 255),
        "y": (236, 194, 82, 255), "w": (148, 92, 52, 255), "v": (96, 56, 30, 255), "d": (36, 40, 46, 255),
    }
    rows = [
        "..s.", ".ss.", ".sts", ".stu", ".st.", ".stu", ".st.", ".stu",
        ".stu", ".stu", ".stu", ".stu", ".stu", ".stu", ".stu", "yyyy",
        ".wv.", ".vw.", ".wv.", ".vw.", ".wv.", ".vw.", ".wv.", ".vw.",
        ".dd.", ".yy.",
    ]
    M["items/expbowie"] = {148: save_sp("expbowie_148", make(rows, p_bow, (4, 26)))}

    # 3) Anvil Sledge (hammer: 16x54) — forged steel head + copper collar + ash haft
    p_ham = {
        "s": (192, 202, 214, 255), "t": (128, 138, 152, 255), "u": (72, 80, 92, 255),
        "o": (226, 132, 62, 255), "p": (158, 82, 34, 255),
        "w": (166, 118, 72, 255), "v": (118, 78, 44, 255), "d": (42, 46, 54, 255),
    }
    rows = [
        "................",
        ".ssssssssssssss.",
        "ssttttttttttttss",
        "sttttttuutttttts",
        "sttttttuutttttts",
        "sttttttuutttttts",
        "suuuuuuuuuuuuuus",
        ".uuuuuuuuuuuuuu.",
        ".....oooooo.....",
        ".....oppppo.....",
    ]
    for _ in range(28):
        rows.append("......wwvv......")
    for i in range(13):
        rows.append("......dddd......" if i % 2 == 0 else "......dwwd......")
    rows += [".....oooooo.....", ".....pppppp.....", "................"]
    M["items/expforgemaul"] = {140: save_sp("expforgemaul_140", make(rows, p_ham, (16, 54)))}

    # 4) Ironwood Bearded Axe (vikingaxe: 18x44) — hooked carbon-steel beard + leather-wrapped ash haft
    p_axe = {
        "s": (224, 234, 244, 255), "t": (146, 158, 172, 255), "u": (82, 90, 104, 255),
        "w": (158, 108, 64, 255), "v": (108, 68, 38, 255), "l": (122, 62, 42, 255), "d": (36, 40, 48, 255),
    }
    rows = [
        "........wwv.......",
        "....ssstttuu......",
        "..sstttttttuuu....",
        ".sttttttttuuuuu...",
        ".sttttttuuwwvuu...",
        "sstttttuu.wwvuu...",
        "ssttttuu..wwvu....",
        "sstttuu...wwv.....",
        "ssttuu....wwv.....",
        ".sttu.....wwv.....",
        "..ssu.....wwv.....",
        "..........wwv.....",
    ]
    for i in range(20):
        rows.append("..........llv....." if i % 3 == 0 else "..........wwv.....")
    for i in range(10):
        rows.append("..........ddd....." if i % 2 == 0 else "..........llv.....")
    rows += ["..........uuu.....", "..........ddd....."]
    M["items/expbearded"] = {141: save_sp("expbearded_141", make(rows, p_axe, (18, 44)))}

    # 5) Hazard Ripper Saw (chainsaw: 18x64) — toothed steel bar + olive/hazard-orange engine block
    p_saw = {
        "s": (212, 222, 232, 255), "t": (132, 142, 154, 255), "u": (68, 76, 86, 255),
        "g": (118, 142, 82, 255), "h": (78, 96, 54, 255), "o": (244, 138, 44, 255),
        "y": (244, 206, 62, 255), "d": (34, 38, 44, 255),
    }
    rows = [
        ".......ssss.......",
        "......stttts......",
        ".....sttuutts.....",
    ]
    for i in range(35):
        if i % 3 == 0:
            rows.append("....ssttuuttss....")
        else:
            rows.append(".....sttuutts.....")
    rows += [
        "....dddddddddd....",
        "...dggggggggggd...",
        "..dggyyyyyyyyggd..",
        "..dggoooddoooggd..",
        "..dggoooddoooggd..",
        "..dgghhhhhhhhggd..",
        "..dgghddhddhhggd..",
        "..dgghddhddhhggd..",
        "..dgghhhhhhhhggd..",
        "..dggooooooooood..",
        "..dghhhhhhhhhhgd..",
        "..dghhddddddhhgd..",
        "..dghhhhhhhhhhgd..",
        "...dddddddddddd...",
        "..dd..........dd..",
        "..dd..........dd..",
        "..dd..dddddd..dd..",
        "..dd..doooood.dd..",
        "..dd..dddddd..dd..",
        "..dd..........dd..",
        "..dd..........dd..",
        "..dddddddddddddd..",
        "...dddddddddddd...",
        "..................",
        "..................",
        "..................",
    ]
    M["items/expripper"] = {48: save_sp("expripper_48", make(rows, p_saw, (18, 64)))}

    # 6) Crimson Odachi (muramasa: 8x62) — sleek razor katana with hamon wave + crimson tsuka-ito + gold tsuba
    p_oda = {
        "s": (236, 242, 248, 255), "t": (176, 186, 198, 255), "u": (98, 108, 122, 255),
        "r": (204, 44, 52, 255), "k": (132, 24, 30, 255), "y": (242, 196, 76, 255), "d": (28, 30, 36, 255),
    }
    rows = ["....s...", "...ss...", "...sts..", "...stu.."]
    for i in range(40):
        rows.append("...stu.." if i % 4 else "...ssu..")
    rows += ["..yyyy..", ".yyyyyy.", "..yyyy.."]
    for i in range(13):
        rows.append("...rdk.." if i % 2 == 0 else "...kdr..")
    rows += ["...yy...", "...dd..."]
    M["items/expodachi"] = {165: save_sp("expodachi_165", make(rows, p_oda, (8, 62)))}

    # 7) Obsidian Resonance Blade (darksaber: 12x58) — dark volcanic-carbon blade with steel bevel & faint violet fuller glint
    p_obs = {
        "v": (156, 132, 182, 255), "p": (98, 82, 122, 255), "c": (162, 174, 192, 255),
        "a": (96, 102, 114, 255), "b": (52, 56, 66, 255), "d": (24, 26, 32, 255), "y": (184, 152, 82, 255),
    }
    rows = [
        "......v.....",
        ".....vvp....",
        "....vpbd....",
        "....vpbdp...",
    ]
    for i in range(36):
        if i % 7 == 0:
            rows.append("....vcbd....")
        elif i % 3 == 0:
            rows.append("....vpbd....")
        else:
            rows.append("....pabd....")
    rows += [
        "...yyyyyy...",
        "..yyaaaayy..",
        "...yyyyyy...",
    ]
    for i in range(12):
        rows.append("....bppb...." if i % 3 == 0 else "....bddb....")
    rows += ["....yyyy....", "....dddd....", "............"]
    M["items/expobsidian"] = {128: save_sp("expobsidian_128", make(rows, p_obs, (12, 58)))}

    # 8) Site-09 Halberd (spear2: 108x12) — horizontal poleaxe with armor-piercing spike, curved axe bit & hook
    p_hal = {
        "s": (226, 234, 244, 255), "t": (152, 162, 176, 255), "u": (88, 96, 110, 255),
        "w": (152, 102, 58, 255), "v": (102, 64, 34, 255), "y": (236, 192, 76, 255), "r": (196, 52, 56, 255),
    }
    rows = [
        "..............................................................................sstttuu.......................",
        "............................................................................ssttttttuuu.....................",
        "...........................................................................ssttttttuuuu.....................",
        "..........................................................................sstttttuu..uu.....ssssss..........",
        "..yy....................................................................rrryytttuu...uuuuussssssssssss......",
        "yywwwwwvvwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwrrryyuuuuuuuuuuuuutttttttttttsssssss",
        "yyvvvvvwwvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvrrryyuuuuuuuuuuuuuuuuuuuuuuuutttttss",
        "..yy....................................................................rrryyuu..uu.........uuuuuu..........",
        ".............................................................................uuu..uu........................",
        "..............................................................................tuu..su.......................",
        "...............................................................................ss..s........................",
        "............................................................................................................",
    ]
    M["items/exphalberd"] = {88: save_sp("exphalberd_88", make(rows, p_hal, (108, 12)))}

    return M


# ---------------------------------------------------------------------------
# 2. Hand-Pixelled 6 Elite Tactical Tools (exact 2x Unity atlas rects)
# ---------------------------------------------------------------------------
def build_tools():
    T = {}

    # 1) Steel Caltrop Pouch (banana: 8=18x24, 9=22x22, 19=36x18)
    p_cal = {
        "a": (196, 168, 122, 255), "b": (154, 128, 88, 255), "c": (106, 84, 54, 255),
        "r": (182, 58, 52, 255), "s": (224, 232, 242, 255), "t": (134, 144, 158, 255), "u": (62, 68, 78, 255),
    }
    # 8: canvas pouch (18x24)
    rows8 = [
        "..................","......cccccc......",".....caaaaaac.....",".....cbbbbbbc.....",
        "......rrrrrr......",".....caaaaaac.....","....cabbbbbbac....","...cabbbbbbbbac...",
        "...cabbbssbbbac...","...cabbsstbbbac...","...cabbsttbbbac...","...cabbtttbbbac...",
        "...cabbbbbbbbac...","...cabbbbbbbbac...","...cabbbbbbbbac...","...cabbbbbbbbac...",
        "...cabbbbbbbbac...","...caccccccccac...","....ccccccccccc..."[:18],".....cccccccc.....",
        "..................","..................","..................","..................",
    ]
    # 9: pouch icon (22x22)
    rows9 = [
        "......................",".......cccccccc.......","......caaaaaaaac......","......cbbbbbbbbc......",
        ".......rrrrrrrr.......",".....caaaaaaaaaac.....","....cabbbbbbbbbbac....","....cabbbssssbbbac....",
        "....cabbsstttbbbac....","....cabbsttuubbbac....","....cabbbbbbbbbbac....","....cabbbbbbbbbbac....",
        "....cabbbbbbbbbbac....","....cabbbbbbbbbbac....","....caccccccccccac....",".....cccccccccccc.....",
        "......................","...s......s......s....","..sts....sts....sts...",".stuts..stuts..stuts..",
        "..u.u....u.u....u.u...","......................",
    ]
    # 19: deployed road caltrops (36x18)
    rows19 = ["." * 36 for _ in range(18)]
    im19 = make(rows19, p_cal, (36, 18))
    cal_small = make([
        "...s...", "...s...", "..sts..", ".stuts.", "stuuuts", "u..u..u",
    ], p_cal)
    for cx, cy in ((2, 6), (11, 3), (19, 8), (27, 5)):
        im19.alpha_composite(cal_small, (cx, cy))
    T["items/expcaltrops"] = {
        8: save_sp("expcaltrops_8", make(rows8, p_cal, (18, 24))),
        9: save_sp("expcaltrops_9", make(rows9, p_cal, (22, 22))),
        19: save_sp("expcaltrops_19", im19),
    }

    # 2) Site-09 Telemetry Pad (smartwatch: 10=30x30) — rugged dark-slate wrist terminal + glowing cyan radar screen
    p_wp = {
        "a": (92, 104, 118, 255), "b": (54, 62, 72, 255), "c": (32, 36, 44, 255), "d": (18, 22, 28, 255),
        "g": (54, 214, 152, 255), "k": (96, 236, 252, 255), "r": (244, 86, 86, 255), "o": (244, 178, 64, 255),
    }
    rows_wp = [
        ".........cccccccccccc.........",
        "........caaaaaaaaaaaac........",
        "........cbbbbbbbbbbbbc........",
        "........cbbbbbbbbbbbbc........",
        "........cccccccccccccc........",
        ".....dddddddddddddddddddd.....",
        "....daaaaaaaaaaaaaaaaaaaad....",
        "...dabbbbbbbbbbbbbbbbbbbbad...",
        "...dabddddddddddddddddddbad...",
        "...dabdccccccccccccccccdbad...",
        "...dabdcddddggdddddgddcdbad...",
        "...dabdcdddgkkggggggddcdbad...",
        "...dabdcddggddddrdddgdcdbad...",
        "...dabdcddgdddrdddggddcdbad..",
        "...dabdcddgddgkkggddddcdbad...",
        "...dabdcdddggddddrddddcdbad...",
        "...dabdcddddggggggddddcdbad...",
        "...dabdccccccccccccccccdbad...",
        "...dabddddddddddddddddddbad...",
        "...dabbbboobbbbggbbbrrbbbad...",
        "...dabbbbbbbbbbbbbbbbbbbbad...",
        "....dccccccccccccccccccccd....",
        ".....dddddddddddddddddddd.....",
        "........cccccccccccccc........",
        "........cbbbbbbbbbbbbc........",
        "........cbbbbbbbbbbbbc........",
        "........cbbbbbbbbbbbbc........",
        "........caaaaaaaaaaaac........",
        ".........cccccccccccc.........",
        "..............................",
    ]
    rows_wp[13] = "...dabdcddgdddrdddggddcdbad..."
    T["items/expwristpad"] = {10: save_sp("expwristpad_10", make(rows_wp, p_wp, (30, 30)))}

    # 3) Serrated Bear Trap (animaltrap: 18=22x22 open, 22=22x22 closed)
    p_jaw = {
        "s": (212, 222, 234, 255), "t": (134, 144, 158, 255), "u": (72, 80, 92, 255),
        "d": (34, 38, 46, 255), "r": (184, 52, 52, 255), "o": (236, 146, 48, 255),
    }
    rows_open = [
        "......................","......................","......ssssssssss......",".....stttttttttts.....",
        "....sttuuuuuuuutts....","...stuudddddddduuts...","...studd..rr..dduts...","..studd..rrrr..dduts..",
        "..stud..rroorr..duts..","..stud..rroorr..duts..","..studd..rrrr..dduts..","...studd..rr..dduts...",
        "...stuudddddddduuts...","....sttuuuuuuuutts....",".....stttttttttts.....","......ssssssssss......",
        "........uuuuuu........",".......uu....uu.......","......uu......uu......","......................",
        "......................","......................",
    ]
    rows_shut = [
        "......................","......................","......................","......................",
        "....s..s..s..s..s.....","...stsstsstsstssts....","...sttttttttttttts....","..sttuuuuuuuuuuutts...",
        "..stuurrrrrrrrrruuts..","..stttttttttttttttts..","..suuuuuuuuuuuuuuuus..","...dddddddddddddddd...",
        "....tttttttttttttt....","......uuuuuuuuuu......","........uuuuuu........",".......uu....uu.......",
        "......................","......................","......................","......................",
        "......................","......................",
    ]
    T["items/expjawtrap"] = {
        18: save_sp("expjawtrap_18", make(rows_open, p_jaw, (22, 22))),
        22: save_sp("expjawtrap_22", make(rows_shut, p_jaw, (22, 22))),
    }

    # 4) Foundry Floor Saw (groundsaw: 28=40x40 icon, 34=52x6 rail, 35=36x36 spinning disc)
    p_bz = {
        "s": (224, 232, 242, 255), "t": (146, 156, 170, 255), "u": (76, 84, 96, 255),
        "d": (32, 36, 44, 255), "o": (244, 128, 42, 255), "r": (208, 48, 48, 255), "y": (244, 202, 62, 255),
    }
    def draw_disc(sz):
        im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        px = im.load()
        cx = cy = (sz - 1) / 2.0
        rad = sz * 0.46
        import math
        for y in range(sz):
            for x in range(sz):
                dx, dy = x - cx, y - cy
                dist = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                tooth = 1.6 * (1.0 if int((ang + math.pi) / (math.pi / 7)) % 2 == 0 else -0.6)
                if dist <= rad + tooth:
                    if dist < rad * 0.16:
                        px[x, y] = p_bz["d"]
                    elif dist < rad * 0.30:
                        px[x, y] = p_bz["o"]
                    elif dist < rad * 0.36:
                        px[x, y] = p_bz["u"]
                    elif dist > rad - 1.5:
                        px[x, y] = p_bz["r"] if (x + y) % 5 == 0 else p_bz["s"]
                    elif abs(dist - rad * 0.62) < 1.3 and int((ang + math.pi) / (math.pi / 4)) % 2 == 0:
                        px[x, y] = p_bz["d"]
                    else:
                        px[x, y] = p_bz["s"] if dy < -2 else (p_bz["t"] if dy < 5 else p_bz["u"])
        return im
    disc36 = draw_disc(36)
    rail52 = make([
        "dddddddddddddddddddddddddddddddddddddddddddddddddddd",
        "doooooddddddddddoooooddddddddddoooooddddddddddoooood",
        "dyyyoodttttttttdyyyoodttttttttdyyyoodttttttttdyyyood",
        "doooooduuuuuuuudoooooduuuuuuuudoooooduuuuuuuudoooood",
        "dccccccccccccccccccccccccccccccccccccccccccccccccccd".replace("c", "u"),
        "dddddddddddddddddddddddddddddddddddddddddddddddddddd",
    ], p_bz, (52, 6))
    icon40 = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
    icon40.alpha_composite(draw_disc(30), (5, 2))
    icon40.alpha_composite(rail52.crop((6, 0, 46, 6)), (0, 30))
    T["items/expbuzzsaw"] = {
        28: save_sp("expbuzzsaw_28", icon40),
        34: save_sp("expbuzzsaw_34", rail52),
        35: save_sp("expbuzzsaw_35", disc36),
    }

    # 5) Thermite Breach Charge (molotov: 20=20x20) — weathered olive/copper AN-M14 thermite canister with glowing fuse
    p_th = {
        "a": (176, 118, 72, 255), "b": (132, 82, 46, 255), "c": (84, 52, 28, 255),
        "s": (168, 176, 188, 255), "d": (42, 46, 54, 255), "w": (252, 244, 212, 255),
        "o": (236, 146, 52, 255), "k": (188, 62, 54, 255),
    }
    rows_th = [
        "........ww..........",
        ".......woow.........",
        "........os..........",
        ".......ssss.........",
        "......sdddds........",
        ".....daaaaaad.......",
        ".....dabbbbad.......",
        ".....dabkkbad.......",
        ".....dabbbbad.......",
        ".....daaaaaad.......",
        ".....dccccccd.......",
        ".....dabbbbad.......",
        ".....dabkkbad.......",
        ".....dabbbbad.......",
        ".....daaaaaad.......",
        ".....dccccccd.......",
        ".....sdddddds.......",
        "......ssssss........",
        "....................",
        "....................",
    ]
    T["items/expthermite"] = {20: save_sp("expthermite_20", make(rows_th, p_th, (20, 20)))}

    # 6) Artillery Signal Flare (airsupport: 2=4x8 flare stick, 30=24x24 crimson flare canister + smoke plume)
    p_fl = {
        "r": (224, 58, 62, 255), "k": (152, 32, 36, 255), "d": (36, 40, 48, 255),
        "s": (196, 206, 218, 255), "y": (248, 206, 68, 255), "w": (244, 246, 250, 255), "g": (176, 184, 196, 255),
    }
    rows_f2 = ["wyyw", "rrrr", "rkyr", "rkyr", "rrrr", "kkkk", "dddd", "ssss"]
    rows_f30 = [
        ".........wwwgg..........",
        ".......wwwwwggg.........",
        "......wwwrrwwwgg........",
        ".......wwyywwgg.........",
        ".........yyw............",
        "........ssss............",
        ".......sdddds...........",
        ".......drrrrd...........",
        ".......drkkrd...........",
        ".......dyyyyd...........",
        ".......drrrrd...........",
        ".......drkkrd...........",
        ".......drrrrd...........",
        ".......drkkrd...........",
        ".......dyyyyd...........",
        ".......drrrrd...........",
        ".......dkkkkd...........",
        ".......sdddds...........",
        "........ssss............",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
    ]
    T["items/expsmokeflare"] = {
        2: save_sp("expsmokeflare_2", make(rows_f2, p_fl, (4, 8))),
        30: save_sp("expsmokeflare_30", make(rows_f30, p_fl, (24, 24))),
    }
    return T


# ---------------------------------------------------------------------------
# 3. Hand-Crafted 3 Elite Pets & Support Units
#    (Hawkeye Recon Drone, Site-09 Auto-Mortar, Rex German Shepherd K9)
# ---------------------------------------------------------------------------
def build_pets(b: C.Base):
    P = {}

    # 1) Hawkeye Recon Drone (PLAYERBODY_ATLAS_ORIG: 45=18x4 wing, 117=46x12 gun, 132=54x54 icon, 160=54x20 body)
    p_dr = {
        "a": (118, 148, 188, 255), "b": (68, 92, 128, 255), "c": (40, 54, 78, 255),
        "d": (24, 30, 42, 255), "s": (196, 210, 224, 255), "k": (76, 236, 252, 255), "o": (244, 164, 52, 255),
    }
    wing = make([
        "sssssssaabbbssssss",
        "ddddddddbbbbdddddd",
        "..ccccbbbbbbcccc..",
        "......dddddd......",
    ], p_dr, (18, 4))
    gun = make([
        "..............................................",
        "............aaaaaaaaaaaaaaaaaa................",
        "..........aabbbbbbbbbbbbbbbbbbaaaaaaaaaassss..",
        "........aabbbbbbbkkbbbbbbbbbbbccccccccccdssd..",
        "........accccccccddcccccccccccddddddddddssss..",
        "............cc..dd..cc........................",
        "............dd..dd..dd........................",
        "................dd............................",
        "..............................................",
        "..............................................",
        "..............................................",
        "..............................................",
    ], p_dr, (46, 12))
    body = make([
        "....ssssssssss..........................ssssssssss....",
        ".......dddd................................dddd.......",
        ".......dood................................dood.......",
        "....aaabbbbaaa..........................aaabbbbaaa....",
        "....bbbbbbbbbb..aaaaaaaaaaaaaaaaaaaaaa..bbbbbbbbbb....",
        "....ccccccccccaaabbbbbbbbbbbbbbbbbbbbaaacccccccccc....",
        ".......dddd...abbbbbbbbbbkkkkbbbbbbbbbba...dddd.......",
        "........dd....abbbbbbbbbksssskbbbbbbbbba....dd........",
        "..............accccccccccddddccccccccccb..............",
        "...............dddddddddddddddddddddddd...............",
        "..................cc..............cc..................",
        "..................cc..dddddddddd..cc..................",
        "..................dd..dbbbkkbbbd..dd..................",
        "..................dd..dccccccccd..dd..................",
        "..................dd....dddddd....dd..................",
        ".................dddd............dddd.................",
        "......................................................",
        "......................................................",
        "......................................................",
        "......................................................",
    ], p_dr, (54, 20))
    icon = Image.new("RGBA", (54, 54), (0, 0, 0, 0))
    icon.alpha_composite(body, (0, 11))
    icon.alpha_composite(gun, (4, 28))
    P["items/exphawkeye"] = {
        "atlas_orig": C.PLAYERBODY_ATLAS_ORIG,
        "sprites": {
            45: save_sp("exphawkeye_45", wing),
            117: save_sp("exphawkeye_117", gun),
            132: save_sp("exphawkeye_132", icon),
            160: save_sp("exphawkeye_160", body),
        },
    }

    # 2) Site-09 Auto-Mortar (TOOLS_ATLAS_ORIG: 12=32x32) — olive bunker mortar + tripod + brass HE shell
    p_mo = {
        "a": (124, 148, 88, 255), "b": (86, 106, 60, 255), "c": (52, 66, 38, 255),
        "s": (182, 192, 204, 255), "t": (106, 116, 128, 255), "d": (32, 36, 44, 255),
        "y": (244, 198, 62, 255), "o": (236, 128, 42, 255),
    }
    rows_mo = [
        "....yy..........................",
        "...yoo..........................".replace("o", "y") if False else "...yoo..........................",
        "...yss..........................",
        "..ysyys.........................",
        "..ybbby.........................",
        "..ybbby.........................",
        "...tbt...............ssss.......",
        "...ddd..............saabbs......",
        "...................saabbbbs.....",
        "..................saabbbcbbs....",
        ".................saabbyycbbs....",
        "................saabbyycbbs.....",
        "...............saabbbccbss......",
        "..............saabbbccbss.......",
        ".............saabbbccbss........",
        "............saabbbccbss.........",
        "...........saabbbccbss..........",
        "..........saabbbccbss...........",
        ".........saabbbccbss............",
        "........saabbbccbss.............",
        ".......saabbbccbss...tt.........",
        "......ssabbcccbss...tttt........",
        ".....ssdddcccbss....tt.tt.......",
        "....ssddddddbss....tt...tt......",
        "...ssddddddsss.....tt....tt.....",
        "..ddddddddddd.....tt......tt....",
        ".ddddttttttddd...tt........tt...",
        ".dddddddddddddddddddddddddddd...",
        "..dddddddddddddddddddddddddd....",
        "................................",
        "................................",
        "................................",
    ]
    P["items/explongbow"] = {
        "atlas_orig": C.TOOLS_ATLAS_ORIG,
        "sprites": {12: save_sp("explongbow_12", make(rows_mo, p_mo, (32, 32)))},
    }

    # 3) Rex — German Shepherd K9 (PLAYERBODY_ATLAS_ORIG: pet1 articulated dog parts)
    #    Structure-preserving fur shading on exact vanilla dog silhouette masks (so ragdoll joints align 100% seamlessly!),
    #    hand-painted with authentic multi-tone German Shepherd sable-tan fur, charcoal saddle, dark muzzle, ears,
    #    subtle amber-brown eye, and muted tactical leather/navy K9 collar!
    _, _, pb_imgs = b.atlas_info(C.PLAYERBODY_ATLAS_ORIG)
    _, pet_painted, _ = b.discover("pet1", (C.PLAYERBODY_ATLAS_ORIG,))
    rex_sprites = {}
    for pid, (role, nm, w2, h2) in sorted(pet_painted.items()):
        orig = pb_imgs[pid].resize((w2, h2), Image.NEAREST)
        out = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
        opx, npx = orig.load(), out.load()
        for y in range(h2):
            for x in range(w2):
                r0, g0, b0, a0 = opx[x, y]
                if a0 < 128:
                    continue
                if role == "Mouth":
                    npx[x, y] = (142, 64, 68, 255) if y == 0 else (92, 38, 42, 255)
                    continue
                # Extract vanilla organic shading luminance (0..1) so fur volume & muscle contour look 100% native!
                lum = (0.299 * r0 + 0.587 * g0 + 0.114 * b0) / 255.0
                shade = 0.72 + 0.52 * max(0.0, min(1.0, (lum - 0.18) / 0.65))
                grain = 0.94 if ((x * 5 + y * 3) % 7 == 0) else (1.05 if ((x * 3 + y * 7) % 11 == 0) else 1.0)
                ny = y / max(1, h2 - 1)
                nx = x / max(1, w2 - 1)

                # Base German Shepherd sable-tan coat
                br, bg, bb = 178, 128, 76
                if role == "Chest":
                    # Dark Shepherd saddle on upper back + subtle olive tactical K9 harness strap
                    if 0.34 <= nx <= 0.44 and ny > 0.12:
                        br, bg, bb = 58, 66, 54  # tactical harness girth strap
                    elif ny < 0.48 and 0.14 < nx < 0.86:
                        br, bg, bb = 56, 48, 42  # charcoal-black Shepherd saddle
                    elif ny < 0.58 and ((x + y) % 2 == 0):
                        br, bg, bb = 108, 74, 44  # feathered transition fur
                elif role == "Head":
                    # Preserve vanilla dark ear/eye/nose zones while styling as German Shepherd
                    if lum < 0.28:
                        br, bg, bb = 38, 34, 32  # dark nose/ears/mask
                    elif ny < 0.32:
                        br, bg, bb = 56, 48, 42  # dark pointed ear tips
                    elif nx > 0.68 and ny > 0.40:
                        br, bg, bb = 48, 42, 38  # dark Shepherd muzzle
                elif role == "Neck":
                    # Muted leather/navy K9 collar with brass tag
                    if 0.42 <= ny <= 0.60:
                        if 0.44 <= nx <= 0.58 and 0.46 <= ny <= 0.56:
                            br, bg, bb = 204, 168, 78  # brass ID tag
                        else:
                            br, bg, bb = 52, 68, 96  # muted navy K9 collar
                    elif ny < 0.40 and nx < 0.55:
                        br, bg, bb = 68, 56, 46
                elif role == "Tail":
                    br, bg, bb = (62, 52, 44) if ny < 0.52 else (138, 96, 58)
                elif role == "Hip":
                    if ny < 0.44:
                        br, bg, bb = 64, 54, 46
                else:
                    if ny > 0.78:
                        br, bg, bb = 112, 82, 52  # darker paws
                cr = max(14, min(245, int(br * shade * grain)))
                cg = max(14, min(245, int(bg * shade * grain)))
                cb = max(14, min(245, int(bb * shade * grain)))
                npx[x, y] = (cr, cg, cb, 255)
        rex_sprites[pid] = save_sp(f"exprex_{pid}", out)
    P["items/exprex"] = {"atlas_orig": C.PLAYERBODY_ATLAS_ORIG, "sprites": rex_sprites}
    return P


# ---------------------------------------------------------------------------
# 4. Hand-Crafted 6 Elite Combat Suits (detailed 2x HD armor/visors/pouches on exact ragdoll masks)
# ---------------------------------------------------------------------------
def build_suits(b: C.Base):
    _, _, pb_imgs = b.atlas_info(C.PLAYERBODY_ATLAS_ORIG)
    SUIT_SPECS = [
        ("expscavenger", "survivorsuit", dict(
            main=(134, 86, 52), hi=(174, 118, 76), sh=(84, 52, 32),
            plate=(82, 88, 96), acc=(218, 174, 84), visor=(56, 62, 70), stripe="leather",
        )),
        ("expprecinct", "riotsuit", dict(
            main=(48, 68, 108), hi=(78, 106, 154), sh=(28, 40, 66),
            plate=(38, 46, 60), acc=(196, 214, 238), visor=(96, 212, 242), stripe="riot",
        )),
        ("expcbrn", "militarychemicalsuit", dict(
            main=(68, 96, 64), hi=(104, 138, 94), sh=(42, 60, 40),
            plate=(46, 52, 46), acc=(236, 198, 64), visor=(112, 238, 148), stripe="cbrn",
        )),
        ("exptitanexo", "poweredsuit", dict(
            main=(66, 74, 86), hi=(108, 118, 134), sh=(38, 42, 50),
            plate=(44, 48, 56), acc=(244, 128, 46), visor=(174, 112, 252), stripe="exo",
        )),
        ("expnightwatch", "azsuit", dict(
            main=(44, 54, 78), hi=(76, 92, 124), sh=(26, 32, 48),
            plate=(116, 128, 146), acc=(72, 236, 156), visor=(72, 236, 156), stripe="night",
        )),
        ("expbastion", "juggernautsuit", dict(
            main=(174, 148, 104), hi=(212, 186, 138), sh=(116, 96, 64),
            plate=(76, 82, 92), acc=(62, 208, 204), visor=(92, 236, 244), stripe="eod",
        )),
    ]
    OUT = {}
    for suf, base, st in SUIT_SPECS:
        _, painted, _ = b.discover(base, (C.PLAYERBODY_ATLAS_ORIG,))
        sp_map = {}
        main, hi, sh = st["main"] + (255,), st["hi"] + (255,), st["sh"] + (255,)
        plate, acc, visor = st["plate"] + (255,), st["acc"] + (255,), st["visor"] + (255,)
        dark = (26, 30, 36, 255)
        for pid, (role, nm, w2, h2) in sorted(painted.items()):
            orig = pb_imgs[pid].resize((w2, h2), Image.NEAREST)
            out = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
            opx, npx = orig.load(), out.load()
            for y in range(h2):
                for x in range(w2):
                    if opx[x, y][3] < 128:
                        continue
                    top = (y == 0 or opx[x, y - 1][3] < 128)
                    bot = (y == h2 - 1 or opx[x, y + 1][3] < 128)
                    left = (x == 0 or opx[x - 1, y][3] < 128)
                    ny, nx = y / max(1, h2 - 1), x / max(1, w2 - 1)

                    # Crisp 4-tone mil-spec shading
                    c = hi if (top or left and ny < 0.35) else (sh if bot else main)

                    if "Head" in role:
                        # Helmet shell + glowing tactical visor slit + chin guard
                        if 0.30 <= ny <= 0.56 and nx >= 0.30:
                            c = visor if (0.36 <= ny <= 0.50 and nx >= 0.40) else dark
                        elif ny > 0.68:
                            c = plate if ny < 0.85 else dark
                        elif 0.14 <= ny <= 0.24 and 0.25 <= nx <= 0.72:
                            c = acc  # helmet band / crest
                    elif "Chest" in role or role in ("Icon", "Square"):
                        # Segmented chest plate + tactical pouches + glowing core/badge
                        if 0.14 <= ny <= 0.44 and 0.16 <= nx <= 0.84:
                            c = hi if ny < 0.20 else plate
                            if st["stripe"] == "exo" and 0.40 <= nx <= 0.60 and 0.24 <= ny <= 0.38:
                                c = visor  # Anomaly-00 micro-cell core!
                            elif 0.62 <= nx <= 0.78 and 0.24 <= ny <= 0.34:
                                c = acc
                        elif 0.56 <= ny <= 0.78 and (x % 6) < 4:
                            c = sh if ny > 0.70 else plate  # ammo pouches
                        elif 0.78 < ny <= 0.88:
                            c = dark if (x % 4) else acc  # belt & buckle
                    elif "Arm" in role or "Thigh" in role or "Calf" in role:
                        # Knee/elbow pads & straps
                        if 0.38 <= ny <= 0.58:
                            c = plate if ny < 0.52 else dark
                        elif 0.26 <= ny <= 0.32:
                            c = acc
                    elif "Foot" in role or "Hand" in role:
                        c = plate if not bot else dark
                    npx[x, y] = c
            sp_map[pid] = save_sp(f"{suf}_{pid}", out)
        OUT["items/" + suf] = {"atlas_orig": C.PLAYERBODY_ATLAS_ORIG, "sprites": sp_map}
    return OUT


# ---------------------------------------------------------------------------
# 5. Hand-Crafted 3 Iconic Sector-07 Zombies & Apex Boss (DogClaf 2x HD)
#    (Precinct-9 Shield Husk, Orphanage Sump Trooper, Overlord Dreadnought)
# ---------------------------------------------------------------------------
def build_zombies(b: C.Base):
    _, _, dc_imgs = b.atlas_info(C.DOGCLAF_ATLAS_ORIG)
    Z_OUT = {}
    Z_SPECS = [
        ("expshieldhusk", "zombieshieldwalking", dict(
            main=(42, 108, 122), hi=(78, 154, 168), sh=(24, 64, 76),
            plate=(38, 46, 56), acc=(244, 162, 54), glow=(122, 236, 248), mode="shield",
        )),
        ("exptoxictrooper", "zombiegearvomiter", dict(
            main=(74, 104, 56), hi=(112, 146, 82), sh=(42, 62, 34),
            plate=(44, 48, 44), acc=(154, 242, 68), glow=(192, 118, 252), mode="toxic",
        )),
        ("expoverlord", "zombieheavygearwalking", dict(
            main=(136, 34, 40), hi=(186, 56, 62), sh=(78, 18, 24),
            plate=(42, 44, 52), acc=(244, 194, 72), glow=(196, 114, 255), mode="overlord",
        )),
    ]
    for suf, base, st in Z_SPECS:
        _, painted, _ = b.discover_zombie_dogclaf(base)
        sp_map = {}
        main, hi, sh = st["main"] + (255,), st["hi"] + (255,), st["sh"] + (255,)
        plate, acc, glow = st["plate"] + (255,), st["acc"] + (255,), st["glow"] + (255,)
        cyan = (104, 242, 255, 255)
        dark = (22, 24, 30, 255)
        for pid, (role, nm, w2, h2) in sorted(painted.items()):
            orig = dc_imgs[pid].resize((w2, h2), Image.NEAREST)
            out = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
            opx, npx = orig.load(), out.load()
            for y in range(h2):
                for x in range(w2):
                    if opx[x, y][3] < 128:
                        continue
                    top = (y == 0 or opx[x, y - 1][3] < 128)
                    bot = (y == h2 - 1 or opx[x, y + 1][3] < 128)
                    left = (x == 0 or opx[x - 1, y][3] < 128)
                    ny, nx = y / max(1, h2 - 1), x / max(1, w2 - 1)
                    c = hi if (top or left and ny < 0.35) else (sh if bot else main)

                    if role == "Shield":
                        # Tall ballistic riot shield: reinforced steel frame, armored glass viewport, hazard stripe & scratches
                        if nx < 0.14 or nx > 0.86 or ny < 0.04 or ny > 0.96:
                            c = plate
                        elif 0.14 <= ny <= 0.24 and 0.20 <= nx <= 0.80:
                            c = glow if (0.16 <= ny <= 0.22) else dark  # armored viewport
                        elif 0.42 <= ny <= 0.50:
                            c = acc  # high-vis Precinct-9 tactical bar
                        elif (x * 3 + y) % 19 == 0 and 0.28 < ny < 0.82:
                            c = dark  # battle dents & claw gouges
                    elif "Helmet" in nm:
                        if 0.30 <= ny <= 0.56 and nx <= 0.72:
                            if st["mode"] == "overlord":
                                # Overlord Dreadnought glowing violet-cyan Anomaly-00 cracked visor!
                                c = cyan if (abs(ny - 0.42) < 0.05) else glow
                            else:
                                c = glow if (0.36 <= ny <= 0.48) else dark
                        elif st["mode"] == "overlord" and (x + y) % 7 == 0 and ny < 0.7:
                            c = glow  # Anomaly-00 crystalline fissures across helmet!
                        elif 0.16 <= ny <= 0.24:
                            c = acc
                    elif "Chest" in nm:
                        if 0.16 <= ny <= 0.52 and 0.16 <= nx <= 0.84:
                            c = plate if (y % 5 == 0) else main
                            if st["mode"] == "overlord":
                                # Glowing Anomaly-00 shard embedded/cracked through chestplate!
                                if 0.34 <= nx <= 0.66 and 0.26 <= ny <= 0.44:
                                    c = cyan if (abs(nx - 0.50) < 0.08) else glow
                            elif st["mode"] == "toxic":
                                # Ruptured toxic-green + violet spore canisters
                                if 0.28 <= nx <= 0.72 and 0.24 <= ny <= 0.46:
                                    c = acc if (x % 3) else glow
                        elif 0.62 <= ny <= 0.74:
                            c = acc if (x % 4 < 2) else dark
                    else:
                        if 0.36 <= ny <= 0.56:
                            c = plate
                        elif st["mode"] == "overlord" and 0.24 <= ny <= 0.32:
                            c = acc
                    npx[x, y] = c
            sp_map[pid] = save_sp(f"{suf}_{pid}", out)
        Z_OUT["zombies/" + suf] = {"atlas_orig": C.DOGCLAF_ATLAS_ORIG, "sprites": sp_map}
    return Z_OUT


def render_review_sheet(title, entries, out_path, cols=4, tile_w=290, tile_h=150):
    f_h, f_l = font(20), font(13)
    pad = 16
    rows = (len(entries) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 72 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), (20, 24, 31, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 56], fill=(28, 34, 46, 255))
    d.text((pad, 16), title, font=f_h, fill=(235, 240, 246, 255))
    for i, (label, sp_files) in enumerate(entries):
        r, c = divmod(i, cols)
        x = pad + c * tile_w
        y = 68 + r * tile_h
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=(30, 36, 48, 255))
        d.text((x + 10, y + 6), label, font=f_l, fill=(124, 240, 190, 255))
        cx = x + 12
        for fn in sp_files[:5]:
            sp = Image.open(os.path.join(OUT_DIR, fn)).convert("RGBA")
            z = 2 if max(sp.width, sp.height) <= 56 else 1
            if sp.height * z > tile_h - 38:
                sc = (tile_h - 38) / sp.height
                up = sp.resize((max(1, int(sp.width * sc)), tile_h - 38), Image.NEAREST)
            else:
                up = sp.resize((sp.width * z, sp.height * z), Image.NEAREST)
            if cx + up.width > x + tile_w - 14:
                break
            cy = y + 28 + max(0, (tile_h - 42 - up.height) // 2)
            img.alpha_composite(up, (cx, cy))
            cx += up.width + 8
    img.convert("RGB").save(out_path, optimize=True)
    print(f"OK review -> {out_path} ({W}x{H})")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    b = C.Base()
    melee = build_melee()
    tools = build_tools()
    pets = build_pets(b)
    suits = build_suits(b)
    zombies = build_zombies(b)

    # Save unified sprite_map for all 38 non-TAC elite items!
    smap = {}
    # 12 Elite Firearms (from draw_elite_weapons.py)
    W_FILES = {
        "items/expp9":       (C.WEAPON_ATLAS_ORIG, {164: "expp9_body.png", 31: "expp9_cock.png", 22: "expp9_mag.png", 34: "expp9_shell.png"}),
        "items/expbasilisk": (C.WEAPON_ATLAS_ORIG, {134: "expbasilisk_body.png", 19: "expbasilisk_cock.png", 16: "expbasilisk_mag.png", 34: "expbasilisk_shell.png"}),
        "items/expgoliath":  (C.WEAPON_ATLAS_ORIG, {42: "expgoliath_body.png", 31: "expgoliath_cock.png", 22: "expgoliath_mag.png", 138: "expgoliath_shell.png"}),
        "items/expchicago":  (C.WEAPON_ATLAS_ORIG, {18: "expchicago_body.png", 20: "expchicago_mag.png", 34: "expchicago_shell.png"}),
        "items/expfalcon":   (C.WEAPON_ATLAS_ORIG, {53: "expfalcon_body.png", 21: "expfalcon_mag.png", 138: "expfalcon_shell.png"}),
        "items/expural":     (C.WEAPON_ATLAS_ORIG, {155: "expural_body.png", 46: "expural_mag.png", 138: "expural_shell.png"}),
        "items/expsheriff":  (C.WEAPON_ATLAS_ORIG, {54: "expsheriff_body.png", 158: "expsheriff_cock.png", 26: "expsheriff_shell.png"}),
        "items/expmarauder": (C.WEAPON_ATLAS_ORIG, {110: "expmarauder_body.png", 173: "expmarauder_cock.png", 67: "expmarauder_shell.png"}),
        "items/expironwall": (C.WEAPON_ATLAS_ORIG, {174: "expironwall_body.png", 139: "expironwall_cock.png", 11: "expironwall_mag.png", 138: "expironwall_shell.png"}),
        "items/expironclad": (C.WEAPON_ATLAS_ORIG, {97: "expironclad_body.png", 8: "expironclad_mag.png", 78: "expironclad_shell.png"}),
        "items/expdragon":   (C.WEAPON_ATLAS_ORIG, {63: "expdragon_body.png", 116: "expdragon_head.png", 121: "expdragon_mag.png"}),
        "items/expravenbow": (C.WEAPON_ATLAS_ORIG, {60: "expravenbow_top.png", 81: "expravenbow_bottom.png", 61: "expravenbow_main.png", 87: "expravenbow_string.png", 79: "expravenbow_arrow.png", 74: "expravenbow_icon.png"}),
    }
    for rk, (atl, sps) in W_FILES.items():
        smap[rk] = {"atlas_orig": atl, "sprites": {str(k): v for k, v in sps.items()}}
    for rk, sps in melee.items():
        smap[rk] = {"atlas_orig": C.WEAPON_ATLAS_ORIG, "sprites": {str(k): v for k, v in sps.items()}}
    for rk, sps in tools.items():
        smap[rk] = {"atlas_orig": C.TOOLS_ATLAS_ORIG, "sprites": {str(k): v for k, v in sps.items()}}
    for grp in (suits, pets, zombies):
        for rk, ent in grp.items():
            smap[rk] = {"atlas_orig": ent["atlas_orig"], "sprites": {str(k): v for k, v in ent["sprites"].items()}}

    map_path = os.path.join(OUT_DIR, "elite_sprite_map.json")
    with open(map_path, "w", encoding="utf-8") as f:
        json.dump(smap, f, indent=1)
    print(f"OK wrote {map_path} ({len(smap)} elite items mapped)")

    # Render visual review sheets
    mt_entries = [(rk.split("/")[1], list(sps.values())) for rk, sps in list(melee.items()) + list(tools.items())]
    render_review_sheet("8 Elite Melee + 6 Elite Tools (Visual QA)", mt_entries,
                        os.path.join(C.DOCS_IMG, "elite_melee_tools_review.png"), cols=4, tile_w=280, tile_h=136)

    spz_entries = []
    for rk, ent in list(suits.items()) + list(pets.items()) + list(zombies.items()):
        # Sort parts so Head/Chest/Icon/Shield show first!
        fns = sorted(ent["sprites"].values(), key=lambda f: (not any(k in f for k in ("_200","_210","_31","_243","_191","_99","_222","_7","_24","_201","_65","_74","_132","_12","_39","_4","_3","_56","_44")), f))
        spz_entries.append((rk.split("/")[1], fns))
    render_review_sheet("6 Elite Suits + 3 Pets/Support + 3 Iconic Zombies (Visual QA)", spz_entries,
                        os.path.join(C.DOCS_IMG, "elite_suits_pets_zombies_review.png"), cols=4, tile_w=310, tile_h=142)


if __name__ == "__main__":
    main()

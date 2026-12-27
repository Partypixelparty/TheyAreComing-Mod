# -*- coding: utf-8 -*-
"""Hand-crafted 2x HD pixel art for:
  - 12 New Real-World Melee Weapons (hand-pixelled from scratch, exact 2x Unity rects)
  - 8  New Real-World Tactical Tools (hand-pixelled from scratch, exact 2x Unity rects)
  - 12 Combat Suits (6 polished existing + 6 brand-new real-world suits, native TAC style)
  - 11 Gritty, Realistic, Lore-Integrated Zombies (replacing the 3 old neon ones!)
  - Writes unified mod_build/custom_sprites/elite/elite_sprite_map.json for all 96 non-TAC entities!
  - Renders QA sheets into workflow/cache/ for visual inspection.
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402
from draw_elite_weapons import make  # noqa: E402
import draw_elite_roster as DER  # noqa: E402

OUT_DIR = os.path.join(ROOT, "mod_build", "custom_sprites", "elite")
QA_DIR = os.path.join(ROOT, "workflow", "cache")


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
# 1. 12 Brand-New Hand-Pixelled Real-World Melee Weapons (exact 2x rects)
# ---------------------------------------------------------------------------
def build_rw_melee():
    M = {}

    # 1) Ka-Bar USMC (combatknife: 148 = 4x26) — parkerized dark steel blade + stacked leather washer grip
    p_kb = {
        "a": (122, 130, 140, 255), "b": (76, 82, 92, 255), "c": (44, 48, 56, 255),
        "d": (26, 28, 34, 255), "w": (124, 74, 44, 255), "v": (86, 48, 28, 255),
    }
    rows = [
        "..a.", ".aa.", ".ab.", ".abc", ".abc", ".abc", ".abc", ".abc",
        ".abc", ".abc", ".abc", ".abc", ".abc", ".abc", ".abc", "dddd",
        ".ww.", ".vv.", ".ww.", ".vv.", ".ww.", ".vv.", ".ww.", ".vv.",
        ".cc.", ".dd.",
    ]
    M["items/exprwkabar"] = {148: save_sp("exprwkabar_148", make(rows, p_kb, (4, 26)))}

    # 2) Kukri Machete (axe: 167 = 18x54) — iconic forward-curved Gurkha blade + brass bolster + rosewood handle
    p_ku = {
        "s": (212, 220, 228, 255), "t": (144, 152, 164, 255), "u": (78, 84, 94, 255),
        "y": (216, 178, 78, 255), "w": (118, 66, 42, 255), "v": (78, 42, 26, 255), "d": (36, 38, 44, 255),
    }
    rows = [
        "..................",".......ss.........","......sstt........",".....sstttu.......",
        "....ssttttuu......","...sstttttuu......","...sttttttuu......","..ssttttttuu......",
        "..stttttttuu......","..stttttttuu......","..stttttttuu......","..sstttttuu.......",
        "...stttttuu.......","...ssttttuu.......","....sttttuu.......","....sstttuu.......",
        ".....stttuu.......",".....ssttuu.......","......sttuu.......","......sstuu.......",
        ".......stuu.......",".......stuu.......",".......sttu.......",".......sttu.......",
        "........stu.......","........stuu......","........stuu......","........sttu......",
        "........sttu......","........ssuu......",".........suu......",".........su.......",
        "........yyyy......","........yyyy......",
    ]
    for i in range(16):
        rows.append("........wwvv......" if i % 2 == 0 else "........wvvw......")
    rows += [".......yyyyyy.....", "........dddd......", "..................", ".................."]
    M["items/exprwkukri"] = {167: save_sp("exprwkukri_167", make(rows, p_ku, (18, 54)))}

    # 3) Fireman's Halligan (crowbar: 129 = 14x58) — steel adze/pike forcible-entry tool + weathered oxide shaft
    p_hl = {
        "s": (198, 206, 216, 255), "t": (132, 140, 152, 255), "u": (76, 82, 92, 255),
        "r": (146, 52, 48, 255), "k": (96, 34, 32, 255), "d": (36, 40, 46, 255),
    }
    rows = [
        "..ss..........",
        ".stttt........",
        ".stttttsssss..",
        "..uuuttttttts.",
        "......tttuuu..",
        "......sttu....",
        "......sttu....",
    ]
    for _ in range(16):
        rows.append("......rrrk....")
    for i in range(18):
        rows.append("......dddd...." if i % 2 == 0 else "......dttd....")
    for _ in range(11):
        rows.append("......rrrk....")
    rows += [
        ".....ssttu....",
        "....ssttttu...",
        "...sstt..tu...",
        "...sst...tu...",
        "...ss....uu...",
        "..............",
    ]
    M["items/exprwhalligan"] = {129: save_sp("exprwhalligan_129", make(rows, p_hl, (14, 58)))}

    # 4) Aluminum Bat (baseballbat: 6 = 8x50) — brushed alloy barrel + dark navy band + taped black grip
    p_bt = {
        "s": (218, 224, 232, 255), "t": (166, 174, 186, 255), "u": (108, 116, 128, 255),
        "n": (48, 68, 102, 255), "d": (36, 40, 46, 255), "e": (22, 24, 28, 255),
    }
    rows = ["..ssss..", ".sstttu.", ".sstttu."]
    for i in range(16):
        rows.append(".sstttu." if i not in (7, 8, 9) else ".snnnnu.")
    for _ in range(10):
        rows.append("..sttu..")
    for _ in range(7):
        rows.append("..sttu..")
    for i in range(11):
        rows.append("...de..." if i % 2 == 0 else "...ed...")
    rows += ["..tttt..", "..uuuu..", "........"]
    M["items/exprwbat"] = {6: save_sp("exprwbat_6", make(rows, p_bt, (8, 50)))}

    # 5) Fire Axe (vikingaxe: 141 = 18x44) — red-painted pick-head fire axe + polished cutting edge + hickory handle
    p_fa = {
        "s": (222, 230, 238, 255), "t": (152, 160, 172, 255),
        "r": (176, 46, 44, 255), "k": (118, 30, 30, 255),
        "w": (182, 134, 84, 255), "v": (132, 92, 54, 255), "d": (38, 40, 46, 255),
    }
    rows = [
        "........wwv.......",
        "...ssrrrrkk.......",
        "..sstrrrrkkk......",
        ".ssttrrrrkkkksss..",
        "sstttrrrrkkkkkttss",
        "sstttrrrrkkkkkktt.",
        "sstttrrrrkkkk.....",
        ".ssttrrrrkk.......",
        "..ssrrrrk.........",
        "........wwv.......",
    ]
    for _ in range(22):
        rows.append("........wwv.......")
    for i in range(10):
        rows.append("........ddd......." if i % 2 == 0 else "........dwv.......")
    rows += ["........vvv.......", ".................."]
    M["items/exprwfireaxe"] = {141: save_sp("exprwfireaxe_141", make(rows, p_fa, (18, 44)))}

    # 6) Ice Axe (pickaxe: 40 = 24x54) — serrated mountaineering pick + adze + slate alloy shaft + rubber grip
    p_ia = {
        "s": (212, 222, 232, 255), "t": (142, 152, 166, 255), "u": (78, 86, 98, 255),
        "b": (76, 102, 132, 255), "c": (48, 66, 88, 255), "d": (32, 36, 42, 255),
    }
    rows = [
        "........................",
        "......ssssssssss........",
        "....ssttttttttttts......",
        "..sstttuuttttuutttss....",
        ".sstt....ttuu....ttts...",
        "sst......bbcc......tt...",
        "ss.......bbcc...........",
    ]
    for _ in range(29):
        rows.append(".........bbcc...........")
    for i in range(14):
        rows.append(".........dddd..........." if i % 2 == 0 else ".........dttd...........")
    rows += [
        ".........sttu...........",
        "..........tu............",
        "..........s.............",
        "........................",
    ]
    M["items/exprwiceaxe"] = {40: save_sp("exprwiceaxe_40", make(rows, p_ia, (24, 54)))}

    # 7) Trench Mace (hammer: 140 = 16x54) — WWI flanged/studded forged iron head on dark ash shaft
    p_tm = {
        "s": (162, 170, 180, 255), "t": (106, 114, 124, 255), "u": (60, 66, 74, 255),
        "d": (32, 34, 40, 255), "w": (132, 92, 56, 255), "v": (88, 58, 34, 255),
    }
    rows = [
        "......ssss......",
        "....ssttttss....",
        "..ssstttttttss..",
        ".sttttuuuutttts.",
        "..ssstttttttss..",
        ".sttttuuuutttts.",
        "..ssstttttttss..",
        "....ssttttss....",
        ".....tuuuut.....",
        "......tuut......",
    ]
    for _ in range(28):
        rows.append("......wwvv......")
    for i in range(13):
        rows.append("......dddd......" if i % 2 == 0 else "......dwwd......")
    rows += [".....sttttu.....", ".....uuuuuu.....", "................"]
    M["items/exprwmace"] = {140: save_sp("exprwmace_140", make(rows, p_tm, (16, 54)))}

    # 8) Shirasaya Katana (japanesesword: 125 = 8x62) — razor mirror-steel blade + pale magnolia wood hilt
    p_sh = {
        "s": (234, 240, 246, 255), "t": (176, 184, 196, 255), "u": (104, 112, 124, 255),
        "w": (214, 182, 134, 255), "v": (172, 138, 94, 255), "x": (124, 96, 62, 255), "d": (44, 46, 52, 255),
    }
    rows = ["....s...", "...ss...", "...sts..", "...stu.."]
    for i in range(40):
        rows.append("...stu.." if i % 5 else "...ssu..")
    rows += ["..tttt..", "..uuuu.."]
    for i in range(14):
        rows.append("...wvx.." if i != 4 else "...wdx..")
    rows += ["...vv...", "...xx..."]
    M["items/exprwkatana"] = {125: save_sp("exprwkatana_125", make(rows, p_sh, (8, 62)))}

    # 9) Sledgehammer (waraxe: 28 = 28x78) — heavy cast-iron 12-lb octagonal demolition head + long hickory haft
    p_sl = {
        "s": (166, 174, 186, 255), "t": (108, 116, 128, 255), "u": (62, 68, 76, 255),
        "d": (34, 38, 44, 255), "w": (176, 128, 78, 255), "v": (128, 88, 50, 255),
    }
    rows = [
        "............................",
        "....ssssssssssssssssssss....",
        "..ssttttttttttttttttttttss..",
        ".stttttttttttttttttttttttts.",
        ".sttttttttttddddtttttttttts.",
        ".sttttttttttddddtttttttttts.",
        ".sttttttttttddddtttttttttts.",
        ".sttttttttttddddtttttttttts.",
        ".suuuuuuuuuuuuuuuuuuuuuuuus.",
        "..suuuuuuuuuuuuuuuuuuuuuus..",
        "....uuuuuuuuuuuuuuuuuuuu....",
        "...........dddddd...........",
        "...........dddddd...........",
    ]
    for _ in range(44):
        rows.append("............wwvv............")
    for i in range(18):
        rows.append("............dddd............" if i % 2 == 0 else "............dwvd............")
    rows += ["...........uuuuuu...........", "...........dddddd...........", "............................"]
    M["items/exprwsledge"] = {28: save_sp("exprwsledge_28", make(rows, p_sl, (28, 78)))}

    # 10) Bolt Cutters (pruningshear: 38 = 10x30 left blade/arm, 131 = 8x30 right blade/arm)
    p_bc = {
        "s": (192, 200, 212, 255), "t": (118, 126, 138, 255), "u": (64, 70, 78, 255),
        "r": (166, 52, 48, 255), "k": (112, 34, 32, 255), "d": (32, 36, 42, 255),
    }
    rows38 = [
        "....ss....", "...sstt...", "..ssttu...", "..sttuu...", "..sttuu...", "..ttuuu...",
        "...tuuu...", "...uuuu...", "....rrk...", "....rrk...", "....rrk...", "....rrk...",
        "....rrk...", "....rrk...", "....rrk...", "....rrk...", "....rrk...", "....rrk...",
        "....ddd...", "....ddd...", "....ddd...", "....ddd...", "....ddd...", "....ddd...",
        "....ddd...", "....ddd...", "....ddd...", "....ddd...", "....ddd...", "..........",
    ]
    rows131 = [
        "..ss....", "..ttss..", "..uutss.", "..uutts.", "..uutts.", "..uuutt.",
        "..uuut..", "..uuuu..", "..rrk...", "..rrk...", "..rrk...", "..rrk...",
        "..rrk...", "..rrk...", "..rrk...", "..rrk...", "..rrk...", "..rrk...",
        "..ddd...", "..ddd...", "..ddd...", "..ddd...", "..ddd...", "..ddd...",
        "..ddd...", "..ddd...", "..ddd...", "..ddd...", "..ddd...", "........",
    ]
    M["items/exprwboltcut"] = {
        38: save_sp("exprwboltcut_38", make(rows38, p_bc, (10, 30))),
        131: save_sp("exprwboltcut_131", make(rows131, p_bc, (8, 30))),
    }

    # 11) Naginata (spear: 137 = 100x4) — dark walnut lacquered shaft + brass collars + long curved razor steel blade
    p_ng = {
        "s": (232, 238, 246, 255), "t": (166, 174, 186, 255), "u": (94, 102, 114, 255),
        "w": (106, 62, 38, 255), "v": (68, 38, 22, 255), "y": (212, 174, 76, 255),
    }
    rows = [
        ".............................................................................sssssssstttttttssssssss",
        "yywwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwyyuuuuuuuuuuuuuuuutttttts",
        "yyvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvyyuuuuuuuuuu.............",
        "....................................................................................................",
    ]
    M["items/exprwnaginata"] = {137: save_sp("exprwnaginata_137", make(rows, p_ng, (100, 4)))}

    # 12) Combat E-Tool (spoon: 91 = 20x80) — OD military folding entrenching shovel with serrated steel spade
    p_et = {
        "g": (96, 112, 76, 255), "h": (66, 78, 52, 255), "k": (42, 50, 34, 255),
        "s": (182, 190, 200, 255), "t": (108, 116, 126, 255), "d": (34, 38, 44, 255),
        "w": (146, 104, 64, 255), "v": (98, 68, 40, 255),
    }
    rows = [
        "........ssss........",
        "......ssggggss......",
        ".....sggggggggs.....",
        "....sgghhhhhhggs....",
        "...sgghhhhhhhhggs...",
        "..ssgghhkkkkhhggss..",
        "..sggghhkkkkhhgggs..",
        "..ssgghhhhhhhhggss..",
        "..sggghhhhhhhhgggs..",
        "..ssgghhkkkkhhggss..",
        "..sggghhkkkkhhgggs..",
        "..ssgghhhhhhhhggss..",
        "...sgghhhhhhhhggs...",
        "...sggghhhhhhgggs...",
        "....skkkkkkkkkks....",
        ".....skkkkkkkks.....",
        ".......tttttt.......",
        ".......dddddd.......",
        ".......tttttt.......",
    ]
    for _ in range(44):
        rows.append("........wwvv........")
    rows += [
        ".......dddddd.......",
        "......ddttttdd......",
        ".....dd......dd.....",
        ".....dd......dd.....",
        ".....dd......dd.....",
        ".....dd......dd.....",
        ".....dd......dd.....",
        ".....dddddddddd.....",
        "......dddddddd......",
    ]
    while len(rows) < 80:
        rows.append("." * 20)
    M["items/exprwetool"] = {91: save_sp("exprwetool_91", make(rows, p_et, (20, 80)))}

    return M


# ---------------------------------------------------------------------------
# 2. 8 Brand-New Hand-Pixelled Real-World Tactical Tools (exact 2x rects)
# ---------------------------------------------------------------------------
def build_rw_tools():
    T = {}

    # 1) M67 Frag Grenade (grenade: 6 = 12x12) — US OD spherical baseball frag + steel spoon & pin ring
    p_m67 = {
        "g": (106, 124, 78, 255), "h": (74, 88, 54, 255), "k": (46, 56, 34, 255),
        "s": (182, 190, 200, 255), "t": (112, 120, 130, 255), "y": (212, 178, 76, 255),
    }
    T["items/exprwm67"] = {6: save_sp("exprwm67_6", make([
        "....ssts....",
        "...stttts...",
        "....ttttss..",
        "...ggggggs..",
        "..gghhhhhgs.",
        "..ghhyyhhgs.",
        "..ghhhhhhkt.",
        "..ghhhhhhkt.",
        "..khhhhhkk..",
        "...kkkkkk...",
        "....kkkk....",
        "............",
    ], p_m67, (12, 12)))}

    # 2) M84 Stun Grenade (flashbang: 16 = 10x10) — dark steel hexagonal flashbang + vent ports + brass spoon
    p_m84 = {
        "a": (122, 130, 142, 255), "b": (76, 82, 92, 255), "c": (44, 48, 56, 255),
        "d": (22, 24, 28, 255), "y": (216, 178, 78, 255), "s": (186, 194, 204, 255),
    }
    T["items/exprwm84"] = {16: save_sp("exprwm84_16", make([
        "...ssss...",
        "..syyyyy..",
        "..aaaaaa..",
        "..abdbby..",
        "..abbbby..",
        "..abdbby..",
        "..abbbbc..",
        "..accccc..",
        "...dddd...",
        "..........",
    ], p_m84, (10, 10)))}

    # 3) M18A1 Claymore (claymoremine: 31 = 20x20) — curved OD directional mine + scissor legs + white stencil
    p_cl = {
        "g": (104, 122, 76, 255), "h": (72, 86, 52, 255), "k": (44, 54, 34, 255),
        "w": (204, 208, 212, 255), "t": (122, 130, 140, 255), "d": (36, 40, 46, 255),
    }
    T["items/exprwclaymore"] = {31: save_sp("exprwclaymore_31", make([
        "....................",
        ".....dd......dd.....",
        "....dggd....dggd....",
        "..gggggggggggggggg..",
        ".gghhhhhhhhhhhhhhgg.",
        ".ghhwwhhwwwwhhwwhhg.",
        ".ghhhhhhhhhhhhhhhhg.",
        ".ghhhwwwwwwwwwwhhhg.",
        ".ghhhhhhhhhhhhhhhhg.",
        ".khhhhhhhhhhhhhhhhk.",
        "..kkkkkkkkkkkkkkkk..",
        "....tt........tt....",
        "...tt..........tt...",
        "..tt............tt..",
        ".tt..............tt.",
        ".dd..............dd.",
        "....................",
        "....................",
        "....................",
        "....................",
    ], p_cl, (20, 20)))}

    # 4) C4 Satchel Charge (impactgrenade: 23 = 10x10) — M112 olive C4 block + tape bands + blasting cap
    p_c4 = {
        "g": (118, 128, 92, 255), "h": (84, 92, 64, 255), "k": (52, 58, 40, 255),
        "d": (36, 40, 44, 255), "r": (184, 54, 48, 255), "y": (222, 182, 76, 255),
    }
    T["items/exprwc4"] = {23: save_sp("exprwc4_23", make([
        "....ry....",
        "....dd....",
        ".gggggggg.",
        ".gddhhddg.",
        ".ghhhhhhg.",
        ".gddhhddg.",
        ".ghhhhhhg.",
        ".kkkkkkkk.",
        "..........",
        "..........",
    ], p_c4, (10, 10)))}

    # 5) Road Flare (molotov: 20 = 20x20) — red emergency highway flare + black striker cap + burning magnesium tip
    p_rf = {
        "r": (196, 52, 48, 255), "k": (136, 34, 32, 255), "m": (84, 20, 20, 255),
        "d": (36, 40, 46, 255), "w": (254, 246, 224, 255), "y": (246, 198, 76, 255), "o": (236, 118, 44, 255),
    }
    T["items/exprwflare"] = {20: save_sp("exprwflare_20", make([
        ".........oo.........",
        "........oyyo........",
        ".......oywwyo.......",
        "........ywwy........",
        "........dddd........",
        "........rrrr........",
        "........rrkk........",
        "........yyyy........",
        "........rrrr........",
        "........rrkk........",
        "........rrkk........",
        "........yyyy........",
        "........rrrr........",
        "........rrkk........",
        "........rrmm........",
        "........dddd........",
        "........dddd........",
        "....................",
        "....................",
        "....................",
    ], p_rf, (20, 20)))}

    # 6) MRE Ration Pack (milk: 17 = 24x24) — authentic US military tan MRE pouch with dark stenciled header
    p_mre = {
        "a": (186, 152, 108, 255), "b": (152, 122, 82, 255), "c": (108, 84, 54, 255),
        "d": (44, 38, 32, 255), "k": (72, 58, 42, 255),
    }
    T["items/exprwmre"] = {17: save_sp("exprwmre_17", make([
        "........................",
        "........................",
        "....aaaaaaaaaaaaaaaa....",
        "....abbbbbbbbbbbbbba....",
        "....acccccccccccccca....",
        "....abbbbbbbbbbbbbba....",
        "....abbddbbddbbddbba....",
        "....abbbbbbbbbbbbbba....",
        "....abbddddddddddbbA....".replace("A", "a"),
        "....abbbbbbbbbbbbbba....",
        "....abbkkbkkkkbkkbba....",
        "....abbbbbbbbbbbbbba....",
        "....abbkkkkkkkkkkbba....",
        "....abbbbbbbbbbbbbba....",
        "....abbkkbkkkkbkkbba....",
        "....abbbbbbbbbbbbbba....",
        "....abbbbbbbbbbbbbba....",
        "....acccccccccccccca....",
        "....abbbbbbbbbbbbbba....",
        "....cccccccccccccccc....",
        "........................",
        "........................",
        "........................",
        "........................",
    ], p_mre, (24, 24)))}

    # 7) Barbed Wire Roll (banana: 8 = 18x24 held spool, 9 = 22x22 icon, 19 = 36x18 deployed wire strip)
    p_bw = {
        "s": (188, 196, 206, 255), "t": (124, 132, 144, 255), "u": (72, 78, 88, 255),
        "d": (36, 40, 46, 255), "w": (146, 104, 62, 255), "v": (96, 66, 38, 255),
    }
    bw8 = make([
        "..................",".....wwwwwwww.....","....wvvvvvvvvw....","....wddddddddw....",
        ".....sttuutts.....","....sttuuuutts....","....suuttttuus....","....sttuuuutts....",
        "....suuttttuus....","....sttuuuutts....","....suuttttuus....","....sttuuuutts....",
        "....suuttttuus....","....sttuuuutts....","....suuttttuus....","....sttuuuutts....",
        ".....sttuutts.....","....wddddddddw....","....wvvvvvvvvw....",".....wwwwwwww.....",
        "..................","..................","..................","..................",
    ], p_bw, (18, 24))
    bw9 = make([
        "......................","......ssssssssss......","....ssttuuuuuuttss....","...sttuu......uusts...",
        "..stuu...ssss...uuts..",".stuu..ssttttss..uuts.",".stu..stu....uts..uts.",".stu..su..ss..us..uts.",
        ".stu..su.stts.us..uts.",".stu..su..ss..us..uts.",".stu..stu....uts..uts.",".stuu..ssttttss..uuts.",
        "..stuu...ssss...uuts..","...sttuu......uusts...","....ssttuuuuuuttss....","......ssssssssss......",
        "....s...s....s...s....","...sts.sts..sts.sts...","....u...u....u...u....","......................",
        "......................","......................",
    ], p_bw, (22, 22))
    bw19 = Image.new("RGBA", (36, 18), (0, 0, 0, 0))
    px = bw19.load()
    import math
    for i in range(4):
        cx = 5 + i * 8
        cy = 9
        for a in range(0, 360, 12):
            rad = math.radians(a)
            x = int(round(cx + 5.0 * math.cos(rad)))
            y = int(round(cy + 4.5 * math.sin(rad)))
            if 0 <= x < 36 and 0 <= y < 18:
                px[x, y] = p_bw["s"] if y < 8 else (p_bw["t"] if y < 11 else p_bw["u"])
        # Wire barbs
        for bx, by in ((cx - 4, cy - 4), (cx + 4, cy - 3), (cx, cy + 5), (cx + 3, cy + 4)):
            if 0 <= bx < 36 and 0 <= by < 18:
                px[bx, by] = p_bw["s"]
    T["items/exprwbarbed"] = {
        8: save_sp("exprwbarbed_8", bw8),
        9: save_sp("exprwbarbed_9", bw9),
        19: save_sp("exprwbarbed_19", bw19),
    }

    # 8) Tactical Walkie-Talkie (cellphone: 15 = 16x16) — matte-black PRC handheld radio + whip antenna + speaker grille
    p_wt = {
        "a": (92, 98, 108, 255), "b": (56, 60, 68, 255), "c": (34, 38, 44, 255),
        "d": (20, 22, 26, 255), "g": (106, 176, 126, 255), "o": (212, 146, 56, 255),
    }
    T["items/exprwradio"] = {15: save_sp("exprwradio_15", make([
        "....dd..........",
        "....dd..........",
        "....dd..........",
        "....dd..........",
        "....dd..cc......",
        "...aaaaaaaa.....",
        "...abbbbbba.....",
        "...abddddba.....",
        "...abdggdba.....",
        "...abddddba.....",
        "...abcbcboA.....".replace("A", "a"),
        "...abdbdbba.....",
        "...abcbcbaA.....".replace("A", "a"),
        "...abbbbbba.....",
        "...cccccccc.....",
        "................",
    ], p_wt, (16, 16)))}

    return T


# ---------------------------------------------------------------------------
# 3. Structure-Aware Pixel Painter for Suits & Zombies (100% Native TAC Aesthetic!)
#    Preserves authentic vanilla anatomy/volume/folds while hand-detailing realistic
#    mil-spec materials (matte kevlar, leather, camo, turnout cloth, weathered steel,
#    smoked visors, subtle blood flecks — ZERO flat neon blocks!).
# ---------------------------------------------------------------------------
def clamp(v):
    return max(12, min(246, int(round(v))))


def paint_suit_sprite(orig_2x, role, st):
    """Hand-craft a 2x HD suit part respecting native TAC lighting & anatomy."""
    w2, h2 = orig_2x.size
    out = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    opx, npx = orig_2x.load(), out.load()

    main = st["main"]
    vest = st["vest"]
    helm = st["helm"]
    visor = st["visor"]
    acc = st["acc"]
    boot = st.get("boot", (38, 40, 44))
    skin = st.get("skin", (196, 152, 118))
    camo = st.get("camo", None)
    mode = st.get("mode", "tac")

    for y in range(h2):
        for x in range(w2):
            r0, g0, b0, a0 = opx[x, y]
            if a0 < 128:
                continue
            ny = y / max(1, h2 - 1)
            nx = x / max(1, w2 - 1)
            lum = (0.299 * r0 + 0.587 * g0 + 0.114 * b0) / 255.0
            top = (y == 0 or opx[x, y - 1][3] < 128)
            bot = (y == h2 - 1 or opx[x, y + 1][3] < 128)

            # Natural volume shading derived from vanilla sprite luminance + subtle edge bevel
            shade = 0.72 + 0.52 * max(0.0, min(1.0, (lum - 0.12) / 0.72))
            if top:
                shade *= 1.12
            elif bot:
                shade *= 0.84

            # Subtle organic fabric / kevlar weave micro-texture
            weave = 0.94 if ((x + y) % 4 == 0) else (1.04 if ((x * 3 + y * 5) % 9 == 0) else 1.0)
            rgb = main

            if "Head" in role:
                # Realistic helmets & faces (never giant flat neon bars!)
                if mode in ("scav", "ghillie"):
                    if ny < 0.34:
                        rgb = helm  # cap / ghillie hood
                    elif ny < 0.68 and nx > 0.38:
                        rgb = skin if mode == "scav" else helm  # weathered face or draped hood
                    else:
                        rgb = vest  # scarf / hood wrap
                    if mode == "scav" and 0.44 <= ny <= 0.54 and 0.56 <= nx <= 0.68:
                        rgb = (40, 38, 36)  # eye / dark sunglasses
                elif mode == "fire":
                    # Iconic fireman helmet with front brass shield + smoked visor + dark Nomex hood
                    if ny < 0.42:
                        rgb = helm
                        if 0.18 <= ny <= 0.36 and nx > 0.66:
                            rgb = acc  # brass front helmet shield
                    elif 0.42 <= ny <= 0.62 and nx > 0.36:
                        rgb = visor  # smoked face shield
                    else:
                        rgb = (46, 48, 52)  # charcoal Nomex balaclava
                elif mode == "altyn":
                    # Iconic Russian Altyn olive-titanium helmet + lowered armored steel shield + narrow eye slit
                    rgb = helm
                    if 0.40 <= ny <= 0.76 and nx >= 0.34:
                        rgb = vest  # lowered titanium faceplate
                        if 0.46 <= ny <= 0.54 and 0.44 <= nx <= 0.84:
                            rgb = visor  # narrow smoked ballistic glass slit!
                elif mode == "paramedic":
                    if ny < 0.30:
                        rgb = helm  # navy cap/helmet
                    elif 0.30 <= ny <= 0.54 and nx > 0.40:
                        rgb = skin  # face + goggles
                        if 0.38 <= ny <= 0.48 and nx > 0.54:
                            rgb = visor
                    elif ny > 0.54 and nx > 0.40:
                        rgb = (206, 212, 218)  # medical respirator mask
                    else:
                        rgb = helm
                else:
                    # Tactical / Riot / GIGN / CBRN / Exo / Nightwatch / EOD helmets
                    rgb = helm
                    if 0.32 <= ny <= 0.54 and nx >= 0.40:
                        # Realistic dark-smoked glass visor with tiny 1-2px upper glint
                        if 0.35 <= ny <= 0.41 and 0.52 <= nx <= 0.66:
                            rgb = tuple(min(230, c + 46) for c in visor)
                        else:
                            rgb = visor
                    elif ny > 0.66:
                        rgb = vest  # respirator / blast chin guard
                    elif mode == "cbrn" and 0.62 <= ny <= 0.82 and nx >= 0.58:
                        rgb = (42, 44, 46)  # gas mask filter canister
                    elif mode == "night" and 0.28 <= ny <= 0.36 and 0.58 <= nx <= 0.74:
                        rgb = acc  # tiny 2px NVG emerald glint
            elif "Chest" in role or role in ("Icon", "Square"):
                rgb = vest if (0.14 <= ny <= 0.76) else main
                if mode == "fire":
                    # Bunker coat with realistic muted yellow-silver reflective turnout bands!
                    rgb = main
                    if (0.34 <= ny <= 0.42) or (0.72 <= ny <= 0.80):
                        rgb = acc if (y % 2 == 0) else (186, 192, 198)
                    elif 0.16 <= ny <= 0.32 and 0.42 <= nx <= 0.58:
                        rgb = vest  # radio pocket
                elif mode == "paramedic":
                    # Navy trauma rig + red/white EMT medical pouch
                    rgb = main
                    if 0.24 <= ny <= 0.56 and 0.24 <= nx <= 0.76:
                        rgb = vest
                        if (0.36 <= ny <= 0.44 and 0.34 <= nx <= 0.66) or (0.28 <= ny <= 0.52 and 0.45 <= nx <= 0.55):
                            rgb = acc  # crisp red medical cross
                elif mode == "ghillie":
                    # Shredded draped foliage/burlap camo texture
                    hval = (x * 13 + y * 29 + (x // 2) * 7) % 11
                    rgb = camo[0] if hval < 4 else (camo[1] if hval < 8 else acc)
                else:
                    # Tactical plate carrier pouches, sternum straps, belt buckle
                    if 0.18 <= ny <= 0.46 and 0.18 <= nx <= 0.82:
                        rgb = vest
                        if 0.24 <= ny <= 0.34 and 0.62 <= nx <= 0.76:
                            rgb = acc  # small muted patch / buckle
                    elif 0.52 <= ny <= 0.72 and (x % 5) < 3:
                        rgb = tuple(max(20, c - 14) for c in vest)  # mag pouches
                    elif 0.76 <= ny <= 0.86:
                        rgb = boot if (x % 5 != 0) else acc  # utility belt
            elif "Foot" in role:
                rgb = boot
            elif "Hand" in role:
                rgb = skin if mode in ("scav",) else boot  # tactical gloves
            else:
                # Arms, thighs, calves, hips
                if camo and ((x // 2 + y // 3 + (x * y) % 3) % 5 in (0, 2)):
                    rgb = camo[0] if ((x + y) % 2 == 0) else camo[1]
                else:
                    rgb = main
                if mode == "fire" and 0.62 <= ny <= 0.72:
                    rgb = acc  # sleeve/cuff reflective stripe
                elif ("Thigh" in role or "Calf" in role or "Arm" in role) and 0.42 <= ny <= 0.58:
                    rgb = vest  # knee/elbow pads
                elif "Hip" in role and ny < 0.34:
                    rgb = boot  # duty belt

            npx[x, y] = (clamp(rgb[0] * shade * weave), clamp(rgb[1] * shade * weave), clamp(rgb[2] * shade * weave), 255)
    return out


def build_all_12_suits(b: C.Base):
    _, _, pb_imgs = b.atlas_info(C.PLAYERBODY_ATLAS_ORIG)
    SUITS = [
        # --- 6 Polished Existing Suits (grounded, realistic, zero neon!) ---
        ("expscavenger", "survivorsuit", dict(
            main=(114, 78, 52), vest=(78, 58, 44), helm=(76, 68, 58),
            visor=(44, 46, 50), acc=(158, 128, 76), boot=(52, 42, 36), mode="scav",
        )),
        ("expprecinct", "riotsuit", dict(
            main=(48, 60, 82), vest=(38, 44, 54), helm=(40, 48, 62),
            visor=(66, 84, 104), acc=(156, 166, 178), boot=(32, 34, 38), mode="tac",
        )),
        ("expcbrn", "militarychemicalsuit", dict(
            main=(76, 92, 66), vest=(56, 66, 50), helm=(62, 74, 54),
            visor=(62, 82, 72), acc=(178, 152, 68), boot=(40, 44, 38),
            camo=((62, 76, 52), (92, 104, 74)), mode="cbrn",
        )),
        ("exptitanexo", "poweredsuit", dict(
            main=(76, 82, 90), vest=(56, 62, 70), helm=(68, 74, 82),
            visor=(78, 96, 114), acc=(184, 114, 52), boot=(42, 46, 52), mode="tac",
        )),
        ("expnightwatch", "azsuit", dict(
            main=(46, 52, 62), vest=(36, 40, 48), helm=(40, 44, 52),
            visor=(52, 68, 64), acc=(96, 168, 122), boot=(28, 30, 36), mode="night",
        )),
        ("expbastion", "juggernautsuit", dict(
            main=(146, 128, 96), vest=(104, 92, 68), helm=(124, 110, 84),
            visor=(68, 80, 92), acc=(176, 148, 94), boot=(56, 50, 42), mode="tac",
        )),
        # --- 6 Brand-New Real-World Suits ---
        ("exprwfire", "buildersuit", dict(
            main=(56, 58, 62), vest=(44, 46, 50), helm=(156, 44, 42),
            visor=(74, 88, 102), acc=(204, 178, 68), boot=(36, 38, 42), mode="fire",
        )),
        ("exprwghillie", "survivorsuit", dict(
            main=(78, 92, 58), vest=(64, 76, 48), helm=(72, 86, 54),
            visor=(46, 54, 38), acc=(124, 110, 74), boot=(54, 48, 38),
            camo=((58, 72, 44), (104, 114, 72)), mode="ghillie",
        )),
        ("exprwmedic", "chemicalsuit", dict(
            main=(48, 64, 92), vest=(186, 192, 198), helm=(42, 56, 82),
            visor=(78, 96, 114), acc=(186, 48, 48), boot=(34, 38, 44), mode="paramedic",
        )),
        ("exprwgign", "riotsuit", dict(
            main=(38, 48, 72), vest=(32, 38, 52), helm=(34, 44, 68),
            visor=(68, 86, 108), acc=(148, 158, 174), boot=(28, 30, 36), mode="tac",
        )),
        ("exprwaltyn", "azsuit", dict(
            main=(72, 84, 62), vest=(56, 66, 48), helm=(84, 96, 72),
            visor=(54, 64, 72), acc=(134, 122, 82), boot=(42, 44, 38),
            camo=((56, 68, 46), (92, 102, 72)), mode="altyn",
        )),
        ("exprweod9", "juggernautsuit", dict(
            main=(58, 64, 72), vest=(46, 50, 58), helm=(52, 58, 66),
            visor=(74, 86, 98), acc=(154, 146, 112), boot=(34, 36, 42), mode="tac",
        )),
    ]
    OUT = {}
    for suf, base, st in SUITS:
        _, painted, _ = b.discover(base, (C.PLAYERBODY_ATLAS_ORIG,))
        sp_map = {}
        for pid, (role, nm, w2, h2) in sorted(painted.items()):
            orig = pb_imgs[pid].resize((w2, h2), Image.NEAREST)
            im = paint_suit_sprite(orig, role, st)
            sp_map[pid] = save_sp(f"{suf}_{pid}", im)
        OUT["items/" + suf] = {"atlas_orig": C.PLAYERBODY_ATLAS_ORIG, "sprites": sp_map}
    return OUT


# ---------------------------------------------------------------------------
# 4. 11 Realistic, Gritty, Lore-Integrated Zombies (DogClaf 2x HD)
#    All textured in authentic weathered *They Are Coming* style — muted steel,
#    scuffed paint, soot, rust, dried blood flecks, realistic dog fur — ZERO neon!
# ---------------------------------------------------------------------------
def paint_zombie_dogclaf(orig_2x, role, nm, st):
    w2, h2 = orig_2x.size
    out = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    opx, npx = orig_2x.load(), out.load()
    mode = st["mode"]
    main = st["main"]
    plate = st["plate"]
    acc = st["acc"]
    visor = st["visor"]
    blood = (104, 28, 28)

    for y in range(h2):
        for x in range(w2):
            r0, g0, b0, a0 = opx[x, y]
            if a0 < 128:
                continue
            ny = y / max(1, h2 - 1)
            nx = x / max(1, w2 - 1)
            lum = (0.299 * r0 + 0.587 * g0 + 0.114 * b0) / 255.0
            top = (y == 0 or opx[x, y - 1][3] < 128)
            bot = (y == h2 - 1 or opx[x, y + 1][3] < 128)

            # ---- Feral K9 Hound (10 DogClaf articulated dog parts) ----
            if mode == "dog":
                if role == "Eyes":
                    npx[x, y] = (206, 86, 48, 255)  # eerie dull-red/amber infected eye
                    continue
                if role == "Mouth":
                    npx[x, y] = (128, 34, 34, 255)  # blood-stained jaw
                    continue
                shade = 0.68 + 0.56 * max(0.0, min(1.0, (lum - 0.15) / 0.72))
                grain = 0.90 if ((x * 7 + y * 3) % 5 == 0) else (1.08 if ((x * 3 + y * 5) % 9 == 0) else 1.0)
                rgb = main  # dark charcoal-brown Rottweiler/Doberman coat
                if role == "ChestRb" and 0.36 <= nx <= 0.48:
                    rgb = plate  # torn dark tactical K9 harness strap
                elif role == "HeadRb" and nx < 0.35 and ny > 0.45:
                    rgb = blood if ((x + y) % 2 == 0) else (78, 52, 42)  # blood-flecked snout
                elif role in ("NeckRb", "HipRb") and ((x * 5 + y * 3) % 11 == 0):
                    rgb = (108, 102, 92)  # weathered pale-grey mange patch
                elif ny > 0.65:
                    rgb = acc  # warm russet-tan Doberman legs/belly
                npx[x, y] = (clamp(rgb[0] * shade * grain), clamp(rgb[1] * shade * grain), clamp(rgb[2] * shade * grain), 255)
                continue

            # ---- Armored / Helmeted / Shielded / Boss Humanoid Zombies ----
            shade = 0.70 + 0.52 * max(0.0, min(1.0, (lum - 0.10) / 0.75))
            if top:
                shade *= 1.12
            elif bot:
                shade *= 0.82
            grit = 0.92 if ((x * 5 + y * 7) % 9 == 0) else 1.0
            rgb = main

            if role == "Shield":
                # Heavy weathered dark-steel ballistic riot shield (16x82)
                if nx < 0.14 or nx > 0.86 or ny < 0.03 or ny > 0.97:
                    rgb = plate  # reinforced dark steel rim & bolts
                elif 0.15 <= ny <= 0.23 and 0.22 <= nx <= 0.78:
                    # Smoky armored glass viewport with subtle top reflection
                    rgb = (92, 108, 118) if ny < 0.18 else visor
                elif 0.30 <= ny <= 0.34 and 0.24 <= nx <= 0.76 and (x % 3 != 0):
                    rgb = acc  # faded weathered police stencil lettering
                elif ((x * 7 + y * 13) % 29 == 0) and 0.25 < ny < 0.86:
                    rgb = blood  # subtle dried blood flecks
                elif ((x * 3 + y * 11) % 23 == 0) and 0.36 < ny < 0.80:
                    rgb = (122, 128, 136)  # bare metal scratches
            elif "Helmet" in nm or role == "RiderHelmet":
                # Notice vanilla zombie helmets face LEFT!
                rgb = main
                if mode == "fire":
                    # Soot-darkened fireman helmet + weathered brass/yellow brim band
                    if 0.66 <= ny <= 0.80:
                        rgb = acc  # scuffed yellow reflective strip
                    elif 0.26 <= ny <= 0.44 and nx < 0.34:
                        rgb = (164, 134, 64)  # front tarnished brass shield
                    elif (x + y) % 7 == 0:
                        rgb = (36, 36, 38)  # fire soot streaks
                elif mode in ("rider", "biker"):
                    # Open/full-face highway motorcycle helmet facing LEFT
                    if 0.32 <= ny <= 0.58 and nx < 0.54:
                        rgb = visor  # scratched dark smoked visor
                    elif 0.16 <= ny <= 0.26 and nx > 0.24:
                        rgb = acc  # weathered racing stripe
                elif mode == "overlord":
                    # Grounded, terrifying scarred gunmetal/dark-crimson EOD juggernaut helmet (22x24)
                    # ZERO neon blocks! Just thick scorched steel + dark visor + tiny 2px cracked amber eye glint
                    rgb = plate if (ny > 0.64 or nx > 0.68) else main
                    if 0.30 <= ny <= 0.52 and nx < 0.56:
                        rgb = visor  # thick dark smoked blast visor
                        if 0.38 <= ny <= 0.45 and 0.22 <= nx <= 0.36:
                            rgb = acc  # subtle 2px eerie amber-red glint behind cracked glass
                    elif (x * 5 + y * 3) % 17 == 0:
                        rgb = (118, 122, 128)  # steel shrapnel scars
                else:
                    # Tactical / SWAT / Trooper / CBRN helmet facing LEFT
                    if 0.34 <= ny <= 0.56 and nx < 0.52:
                        rgb = visor  # dark ballistic goggles / gas-mask lens
                    elif 0.18 <= ny <= 0.26:
                        rgb = plate  # goggle retention strap
                    elif mode == "cbrn" and ny > 0.62 and nx < 0.46:
                        rgb = (44, 48, 42)  # gas mask respirator snout
            elif "Chest" in nm:
                # Weathered plate carriers / EOD chest rigs
                rgb = plate if (0.14 <= ny <= 0.52 and 0.16 <= nx <= 0.84) else main
                if 0.54 <= ny <= 0.74 and (x % 5) < 3:
                    rgb = tuple(max(20, c - 10) for c in plate)  # utility pouches
                elif 0.76 <= ny <= 0.84:
                    rgb = (34, 36, 40)  # tactical belt
                if mode == "cbrn" and ((x * 5 + y * 3) % 13 == 0) and 0.20 < ny < 0.75:
                    rgb = acc  # subtle corroded bio-bile stain (muted olive-ochre, NOT neon!)
                elif mode == "overlord":
                    # Welded oxidized dark-crimson EOD chest plates + scorch scars + steel rivets
                    if 0.18 <= ny <= 0.48 and 0.20 <= nx <= 0.80:
                        rgb = main if ((x + y) % 6 != 0) else plate
                        if (x in (4, 13) and y in (8, 16)):
                            rgb = (138, 142, 148)  # steel plate rivets
                elif ((x * 11 + y * 7) % 23 == 0) and 0.20 < ny < 0.70:
                    rgb = blood  # subtle dried blood flecks
            else:
                # Thigh / Calf / Arm / Forearm armor pads
                rgb = main
                if 0.36 <= ny <= 0.58:
                    rgb = plate  # armored pad
                elif ((x * 7 + y * 5) % 29 == 0):
                    rgb = blood

            npx[x, y] = (clamp(rgb[0] * shade * grit), clamp(rgb[1] * shade * grit), clamp(rgb[2] * shade * grit), 255)
    return out


def build_all_11_zombies(b: C.Base):
    _, _, dc_imgs = b.atlas_info(C.DOGCLAF_ATLAS_ORIG)
    Z_SPECS = [
        # 1. Highway Walker (zombieriderwalking, dc=1)
        ("expzwalker", "zombieriderwalking", dict(
            main=(64, 68, 74), plate=(44, 48, 54), acc=(174, 170, 158), visor=(34, 38, 44), mode="rider",
        )),
        # 2. Quarantine Sprinter (zombierunning, dc=0 — no DogClaf, uses subtle body tint)
        ("expzsprinter", "zombierunning", None),
        # 3. Infected Paramedic (zombievomiterwalking, dc=0 — uses subtle EMT body tint)
        ("expzmedic", "zombievomiterwalking", None),
        # 4. Outbreak Biker (zombieriderruning, dc=1)
        ("expzbiker", "zombieriderruning", dict(
            main=(88, 42, 44), plate=(42, 40, 42), acc=(154, 146, 136), visor=(28, 30, 34), mode="biker",
        )),
        # 5. Foundry Fireman (zombiefirefighter, dc=1)
        ("expzfireman", "zombiefirefighter", dict(
            main=(54, 52, 50), plate=(36, 36, 38), acc=(176, 154, 72), visor=(42, 46, 52), mode="fire",
        )),
        # 6. Feral K9 Hound (zombiedog, dc=10)
        ("expzhound", "zombiedog", dict(
            main=(52, 46, 42), plate=(58, 66, 54), acc=(118, 78, 48), visor=(34, 30, 28), mode="dog",
        )),
        # 7. SWAT Breacher (zombiegearwalking, dc=4)
        ("expzswat", "zombiegearwalking", dict(
            main=(44, 54, 72), plate=(34, 38, 46), acc=(118, 126, 138), visor=(52, 64, 78), mode="tac",
        )),
        # 8. Perimeter Trooper (zombiegearrunning, dc=4)
        ("expztrooper", "zombiegearrunning", dict(
            main=(74, 84, 62), plate=(54, 62, 46), acc=(124, 114, 82), visor=(46, 54, 48), mode="tac",
        )),
        # 9. Riot Shield Officer (zombieshieldwalking, dc=5)
        ("expzshield", "zombieshieldwalking", dict(
            main=(48, 54, 64), plate=(32, 36, 44), acc=(148, 154, 164), visor=(58, 72, 84), mode="tac",
        )),
        # 10. CBRN Spitter (zombiegearvomiter, dc=4)
        ("expzcbrn", "zombiegearvomiter", dict(
            main=(78, 86, 60), plate=(52, 58, 44), acc=(126, 134, 68), visor=(54, 68, 56), mode="cbrn",
        )),
        # 11. Overlord Dreadnought (zombieheavygearwalking, dc=6 — Grounded Apex EOD Boss!)
        ("expoverlord", "zombieheavygearwalking", dict(
            main=(96, 40, 42), plate=(52, 54, 60), acc=(212, 118, 52), visor=(32, 34, 40), mode="overlord",
        )),
    ]
    Z_OUT = {}
    for suf, base, st in Z_SPECS:
        if st is None:
            continue
        _, painted, _ = b.discover_zombie_dogclaf(base)
        sp_map = {}
        for pid, (role, nm, w2, h2) in sorted(painted.items()):
            orig = dc_imgs[pid].resize((w2, h2), Image.NEAREST)
            im = paint_zombie_dogclaf(orig, role, nm, st)
            sp_map[pid] = save_sp(f"{suf}_{pid}", im)
        Z_OUT["zombies/" + suf] = {"atlas_orig": C.DOGCLAF_ATLAS_ORIG, "sprites": sp_map}
    return Z_OUT


# ---------------------------------------------------------------------------
# QA Sheet Renderer
# ---------------------------------------------------------------------------
def render_qa(title, entries, out_path, cols=4, tile_w=310, tile_h=136):
    f_h, f_l = font(18), font(12)
    pad = 14
    rows = (len(entries) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 64 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), (20, 24, 31, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 50], fill=(28, 34, 46, 255))
    d.text((pad, 14), title, font=f_h, fill=(235, 240, 246, 255))
    for i, (label, sp_files) in enumerate(entries):
        r, c = divmod(i, cols)
        x = pad + c * tile_w
        y = 60 + r * tile_h
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=7, fill=(30, 36, 48, 255))
        d.text((x + 10, y + 6), label, font=f_l, fill=(124, 240, 190, 255))
        cx = x + 12
        for fn in sp_files[:6]:
            sp = Image.open(os.path.join(OUT_DIR, fn)).convert("RGBA")
            z = 3 if max(sp.width, sp.height) <= 28 else (2 if max(sp.width, sp.height) <= 52 else 1)
            if sp.height * z > tile_h - 36:
                sc = (tile_h - 36) / sp.height
                up = sp.resize((max(1, int(sp.width * sc)), tile_h - 36), Image.NEAREST)
            else:
                up = sp.resize((sp.width * z, sp.height * z), Image.NEAREST)
            if cx + up.width > x + tile_w - 12:
                break
            cy = y + 26 + max(0, (tile_h - 38 - up.height) // 2)
            img.alpha_composite(up, (cx, cy))
            cx += up.width + 8
    img.convert("RGB").save(out_path, optimize=True)
    print(f"OK QA -> {out_path} ({W}x{H})")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(QA_DIR, exist_ok=True)
    b = C.Base()

    # Build polished existing melee/tools/pets from draw_elite_roster
    old_melee = DER.build_melee()
    old_tools = DER.build_tools()
    pets = DER.build_pets(b)

    # Build new real-world melee/tools + all 12 suits + all 11 realistic zombies
    rw_melee = build_rw_melee()
    rw_tools = build_rw_tools()
    suits = build_all_12_suits(b)
    zombies = build_all_11_zombies(b)

    # Build unified elite_sprite_map.json for ALL non-TAC entities (36 guns + 20 melee + 14 tools + 12 suits + 3 pets + 9 DogClaf zombies = 94 atlas-mapped)
    smap = {}

    # 12 Existing Elite Firearms
    W_ELITE = {
        "items/expp9":       {164: "expp9_body.png", 31: "expp9_cock.png", 22: "expp9_mag.png", 34: "expp9_shell.png"},
        "items/expbasilisk": {134: "expbasilisk_body.png", 19: "expbasilisk_cock.png", 16: "expbasilisk_mag.png", 34: "expbasilisk_shell.png"},
        "items/expgoliath":  {42: "expgoliath_body.png", 31: "expgoliath_cock.png", 22: "expgoliath_mag.png", 138: "expgoliath_shell.png"},
        "items/expchicago":  {18: "expchicago_body.png", 20: "expchicago_mag.png", 34: "expchicago_shell.png"},
        "items/expfalcon":   {53: "expfalcon_body.png", 21: "expfalcon_mag.png", 138: "expfalcon_shell.png"},
        "items/expural":     {155: "expural_body.png", 46: "expural_mag.png", 138: "expural_shell.png"},
        "items/expsheriff":  {54: "expsheriff_body.png", 158: "expsheriff_cock.png", 26: "expsheriff_shell.png"},
        "items/expmarauder": {110: "expmarauder_body.png", 173: "expmarauder_cock.png", 67: "expmarauder_shell.png"},
        "items/expironwall": {174: "expironwall_body.png", 139: "expironwall_cock.png", 11: "expironwall_mag.png", 138: "expironwall_shell.png"},
        "items/expironclad": {97: "expironclad_body.png", 8: "expironclad_mag.png", 78: "expironclad_shell.png"},
        "items/expdragon":   {63: "expdragon_body.png", 116: "expdragon_head.png", 121: "expdragon_mag.png"},
        "items/expravenbow": {60: "expravenbow_top.png", 81: "expravenbow_bottom.png", 61: "expravenbow_main.png", 87: "expravenbow_string.png", 79: "expravenbow_arrow.png", 74: "expravenbow_icon.png"},
    }
    # 24 New Real-World Firearms (exact PIDs verified via inspect_50_bases.py)
    W_RW = {
        "items/exprwpython":   {32: "rwpython_body.png", 31: "rwpython_cock.png", 22: "rwpython_mag.png", 34: "rwpython_shell.png"},
        "items/exprwm9a3":     {164: "rwm9a3_body.png", 31: "rwm9a3_cock.png", 22: "rwm9a3_mag.png", 34: "rwm9a3_shell.png"},
        "items/exprwusp45":    {108: "rwusp45_body.png", 101: "rwusp45_cock.png", 22: "rwusp45_mag.png", 34: "rwusp45_shell.png"},
        "items/exprwskorpion": {29: "rwskorpion_body.png", 172: "rwskorpion_mag.png", 34: "rwskorpion_shell.png"},
        "items/exprwmp7":      {30: "rwmp7_body.png", 4: "rwmp7_mag.png", 34: "rwmp7_shell.png"},
        "items/exprwump45":    {132: "rwump45_body.png", 9: "rwump45_mag.png", 34: "rwump45_shell.png"},
        "items/exprwppsh41":   {18: "rwppsh41_body.png", 113: "rwppsh41_mag.png", 34: "rwppsh41_shell.png"},
        "items/exprwsks":      {37: "rwsks_body.png", 173: "rwsks_cock.png", 142: "rwsks_mag.png", 138: "rwsks_shell.png"},
        "items/exprwenfield":  {159: "rwenfield_body.png", 17: "rwenfield_top.png", 41: "rwenfield_cock.png", 43: "rwenfield_mag.png", 138: "rwenfield_shell.png"},
        "items/exprwwin94":    {133: "rwwin94_body.png", 160: "rwwin94_top.png", 33: "rwwin94_cock.png", 143: "rwwin94_mag.png", 138: "rwwin94_shell.png"},
        "items/exprwg36c":     {53: "rwg36c_body.png", 21: "rwg36c_mag.png", 138: "rwg36c_shell.png"},
        "items/exprwfnfal":    {66: "rwfnfal_body.png", 112: "rwfnfal_mag.png", 138: "rwfnfal_shell.png"},
        "items/exprwfamas":    {150: "rwfamas_body.png", 7: "rwfamas_mag.png", 34: "rwfamas_shell.png"},
        "items/exprwasval":    {145: "rwasval_body.png", 47: "rwasval_mag.png", 34: "rwasval_shell.png"},
        "items/exprwm14ebr":   {109: "rwm14ebr_body.png", 120: "rwm14ebr_mag.png", 138: "rwm14ebr_shell.png"},
        "items/exprwspas12":   {106: "rwspas12_body.png", 58: "rwspas12_cock.png", 90: "rwspas12_shell.png"},
        "items/exprwithaca":   {54: "rwithaca_body.png", 158: "rwithaca_cock.png", 26: "rwithaca_shell.png"},
        "items/exprwwin1887":  {175: "rwwin1887_body.png", 14: "rwwin1887_cock.png", 136: "rwwin1887_shell.png"},
        "items/exprwsaiga12k": {25: "rwsaiga12k_body.png", 173: "rwsaiga12k_cock.png", 2: "rwsaiga12k_mag.png", 26: "rwsaiga12k_shell.png"},
        "items/exprwrpd":      {86: "rwrpd_body.png", 56: "rwrpd_mag.png", 138: "rwrpd_shell.png"},
        "items/exprwmg3":      {84: "rwmg3_body.png", 93: "rwmg3_mag.png", 96: "rwmg3_cock.png", 115: "rwmg3_barrel.png", 138: "rwmg3_shell.png"},
        "items/exprwsvd":      {149: "rwsvd_body.png", 173: "rwsvd_cock.png", 12: "rwsvd_mag.png", 138: "rwsvd_shell.png"},
        "items/exprwm200":     {5: "rwm200_body.png", 8: "rwm200_mag.png", 151: "rwm200_shell.png"},
        "items/exprwm202":     {24: "rwm202_body.png", 163: "rwm202_shell.png"},
    }
    # 4 New Endgame Firearms + 1 Endgame Melee (native TAC PPU=16 pixel density, zero mixels)
    W_EG = {
        "items/expegaetherion": {
            85: "eg_aetherion_body.png", 114: "eg_aetherion_part2.png", 62: "eg_aetherion_part3.png",
            72: "eg_aetherion_part4.png", 73: "eg_aetherion_last.png", 80: "eg_aetherion_chg3.png",
            105: "eg_aetherion_chg4.png", 161: "eg_aetherion_mag.png",
        },
        "items/expegvalkyrie": {
            82: "eg_valkyrie_top.png", 77: "eg_valkyrie_bottom.png", 89: "eg_valkyrie_main.png",
            103: "eg_valkyrie_string.png", 107: "eg_valkyrie_arrow.png", 94: "eg_valkyrie_icon.png",
            163: "eg_valkyrie_shell.png",
        },
        "items/expeghydra": {
            153: "eg_hydra_body.png", 10: "eg_hydra_cock.png", 23: "eg_hydra_mag.png", 138: "eg_hydra_shell.png",
        },
        "items/expegragnarok": {
            130: "eg_ragnarok_body.png", 55: "eg_ragnarok_proj.png", 34: "eg_ragnarok_shell.png",
        },
        "items/expegeclipse": {
            152: "eg_eclipse_152.png",
        },
    }
    for dmap in (W_ELITE, W_RW, W_EG):
        for rk, sps in dmap.items():
            for fn in sps.values():
                assert os.path.exists(os.path.join(OUT_DIR, fn)), f"missing sprite {fn}"
            smap[rk] = {"atlas_orig": C.WEAPON_ATLAS_ORIG, "sprites": {str(k): v for k, v in sps.items()}}
    for rk, sps in list(old_melee.items()) + list(rw_melee.items()):
        smap[rk] = {"atlas_orig": C.WEAPON_ATLAS_ORIG, "sprites": {str(k): v for k, v in sps.items()}}
    for rk, sps in list(old_tools.items()) + list(rw_tools.items()):
        smap[rk] = {"atlas_orig": C.TOOLS_ATLAS_ORIG, "sprites": {str(k): v for k, v in sps.items()}}
    for grp in (suits, pets, zombies):
        for rk, ent in grp.items():
            smap[rk] = {"atlas_orig": ent["atlas_orig"], "sprites": {str(k): v for k, v in ent["sprites"].items()}}

    map_path = os.path.join(OUT_DIR, "elite_sprite_map.json")
    with open(map_path, "w", encoding="utf-8") as f:
        json.dump(smap, f, indent=1)
    print(f"OK wrote unified {map_path} ({len(smap)} non-TAC entities mapped)")

    # Render QA sheets for visual audit!
    mt_entries = [(rk.split("/")[1], list(sps.values())) for rk, sps in list(rw_melee.items()) + list(rw_tools.items())]
    render_qa("12 New Real-World Melee + 8 New Tools (QA)", mt_entries,
              os.path.join(QA_DIR, "qa_rw_melee_tools.png"), cols=4, tile_w=300, tile_h=136)

    def suit_sort(fns):
        key_pids = ("_52", "_57", "_210", "_200", "_31", "_243", "_139", "_165", "_191", "_99", "_222", "_7", "_24", "_201", "_65", "_74", "_39", "_4", "_245", "_132", "_12")
        return sorted(fns, key=lambda f: (not any(k in f for k in key_pids), f))

    sp_entries = [(rk.split("/")[1], suit_sort(list(ent["sprites"].values()))) for rk, ent in list(suits.items()) + list(pets.items())]
    render_qa("12 Polished & New Combat Suits + 3 Pets (QA)", sp_entries,
              os.path.join(QA_DIR, "qa_suits_pets.png"), cols=3, tile_w=420, tile_h=132)

    z_entries = [(rk.split("/")[1], list(ent["sprites"].values())) for rk, ent in zombies.items()]
    render_qa("9 DogClaf Realistic Zombies (+ 2 Tinted Runners = 11 Total) (QA)", z_entries,
              os.path.join(QA_DIR, "qa_zombies_11.png"), cols=3, tile_w=420, tile_h=142)


if __name__ == "__main__":
    main()

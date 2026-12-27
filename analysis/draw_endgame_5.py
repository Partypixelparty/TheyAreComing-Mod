# -*- coding: utf-8 -*-
"""Hand-pixelled TRUE NATIVE-DENSITY (1x TAC PPU=16 -> crisp 2x2 texels, ZERO mixels!)
sprites for 5 completely original, custom-animated Endgame Items:

  1. Aetherion Singularity Cannon (pir4: 8 modular animated parts)
  2. Valkyrie Arc-Bow             (bow3: 6 articulated animated parts + energy bolt shell)
  3. Hydra-800 Rotary Cannon      (minigun: 6-barrel rotary body + reciprocating drive + drum + brass shell)
  4. Ragnarok Siege Launcher      (rpg7: dual-rail siege tube + oversized tandem warhead + shell)
  5. Eclipse Void-Blade           (lightsaber: asymmetrical dark-forged meteorite energy warblade)

Every sprite uses authentic dark matte They Are Coming steel/charcoal palettes (avgL ~ 45-68)
with zero mixels and zero recycled vanilla art.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "mod_build", "custom_sprites", "elite")
QA_PATH = os.path.join(ROOT, "workflow", "cache", "qa_endgame_5.png")


def make_native(rows_1x, pal, expect_2x):
    """Draw at TRUE 1x native TAC PPU=16 pixel grid, then cleanly upscale 2x2 (Image.NEAREST)
    so every texel matches the player/world/vanilla pixel size with ZERO mixels!"""
    h1 = len(rows_1x)
    w1 = len(rows_1x[0])
    assert (w1 * 2, h1 * 2) == expect_2x, f"1x {(w1, h1)}*2 != {expect_2x}"
    im1 = Image.new("RGBA", (w1, h1), (0, 0, 0, 0))
    px = im1.load()
    for y, row in enumerate(rows_1x):
        assert len(row) == w1, f"row {y} len {len(row)} != {w1}"
        for x, ch in enumerate(row):
            if ch in (".", " "):
                continue
            assert ch in pal, f"unknown char {ch!r}"
            px[x, y] = pal[ch]
    return im1.resize((w1 * 2, h1 * 2), Image.NEAREST)


def build_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(QA_PATH), exist_ok=True)
    S = {}

    # =========================================================================
    # 1. AETHERION SINGULARITY CANNON (pir4)
    #    Matte gunmetal/obsidian Anomaly-00 particle beam cannon with magnetic
    #    containment rings & glowing violet-cyan singularity core.
    #    Native 1x sizes:
    #      Sprite(85): 12x8   Part2(114): 3x8   Part3(62): 3x8   Part4(72): 15x10
    #      Last(73): 5x4      Charged3(80): 3x8 Charged4(105): 6x4  Mag(161): 7x6
    # =========================================================================
    p_ae = {
        "a": (78, 82, 92, 255),     # matte slate highlight
        "b": (48, 52, 60, 255),     # matte charcoal mid
        "c": (30, 32, 38, 255),     # deep gunmetal
        "d": (18, 20, 24, 255),     # core shadow
        "v": (154, 96, 212, 255),   # Anomaly-00 violet
        "k": (96, 206, 224, 255),   # ionized cyan core
        "w": (196, 232, 242, 255),  # focal pinpoint
    }
    S["eg_aetherion_body"] = make_native([
        "...aaaaaaa..",
        ".aabbbbbbbba",
        "abbbvkvbbbbc",
        "abbbkvkbbbbc",
        "cccccccccccc",
        ".bb..cd..c..",
        ".cc..dd.....",
        ".dd.........",
    ], p_ae, (24, 16))
    S["eg_aetherion_part2"] = make_native([
        ".a.",
        "aba",
        "bvb",
        "bkb",
        "bvb",
        "cbc",
        ".c.",
        "...",
    ], p_ae, (6, 16))
    S["eg_aetherion_part3"] = make_native([
        ".a.",
        "aba",
        "bkb",
        "bwb",
        "bkb",
        "cbc",
        ".c.",
        "...",
    ], p_ae, (6, 16))
    S["eg_aetherion_part4"] = make_native([
        "....aaaaaaaaa..",
        "..aabbbbbbbbba.",
        ".abbbccvccbbbba",
        "abbcc.....ccbbb",
        "ab.c..vkv..c.ba",
        "ab.c..kck..c.ba",
        "abbcc.....ccbbb",
        ".acccbbvbbcccc.",
        "...ccccccccc...",
        "...............",
    ], p_ae, (30, 20))
    S["eg_aetherion_last"] = make_native([
        "aaa..",
        "bbvkw",
        "ccvk.",
        "ddd..",
    ], p_ae, (10, 8))
    S["eg_aetherion_chg3"] = make_native([
        ".v.",
        "vkv",
        "kwk",
        "www",
        "kwk",
        "vkv",
        ".v.",
        "...",
    ], p_ae, (6, 16))
    S["eg_aetherion_chg4"] = make_native([
        ".vkkv.",
        "vkwwkv",
        "vkwwkv",
        ".vkkv.",
    ], p_ae, (12, 8))
    S["eg_aetherion_mag"] = make_native([
        ".aaaaa.",
        "abvvvba",
        "abkwkba",
        "abvvvba",
        "accccca",
        ".ddddd.",
    ], p_ae, (14, 12))

    # =========================================================================
    # 2. VALKYRIE ARC-BOW (bow3)
    #    Matte obsidian & oxidized bronze twin-limb electromagnetic warbow
    #    firing superheated tungsten-arc piercing lances (non-explosive!).
    #    Native 1x sizes:
    #      Top(82): 15x7   Bottom(77): 15x7   Main(89): 14x6
    #      Icon(94): 42x8  String(103): 18x1  Arrow(107): 25x3  Shell(163): 4x2
    # =========================================================================
    p_vk = {
        "a": (82, 86, 94, 255),     # matte obsidian edge
        "b": (48, 52, 58, 255),     # obsidian body
        "c": (28, 30, 36, 255),     # deep slate
        "z": (132, 98, 56, 255),    # oxidized bronze rail
        "y": (92, 66, 38, 255),     # dark bronze
        "k": (106, 212, 224, 255),  # arc-coil cyan
        "w": (204, 236, 244, 255),  # plasma tip / string
    }
    S["eg_valkyrie_top"] = make_native([
        "...........zzk.",
        "........aaabzy.",
        "......aabbbcc..",
        "....aabbbcc....",
        "..aabbbcc......",
        ".abbcc.........",
        "ccc............",
    ], p_vk, (30, 14))
    S["eg_valkyrie_bottom"] = make_native([
        ".kzz...........",
        ".yzbaaa........",
        "..ccbbaa.......",
        "....ccbbaa.....",
        "......ccbbaa...",
        ".........ccbba.",
        "............ccc",
    ], p_vk, (30, 14))
    S["eg_valkyrie_main"] = make_native([
        "...aaazzzza...",
        "..abbbkwwkba..",
        ".abbbcyyycbba.",
        "..cccckwwkcc..",
        "....cccccc....",
        "..............",
    ], p_vk, (28, 12))
    S["eg_valkyrie_string"] = make_native([
        "kwwwwwwwwwwwwwwwwk",
    ], p_vk, (36, 2))
    S["eg_valkyrie_arrow"] = make_native([
        ".kk...................kw.",
        "zbbbbbbbbbbbbbbbbbbbbbkww",
        ".kk...................kw.",
    ], p_vk, (50, 6))
    S["eg_valkyrie_icon"] = make_native([
        ".kzzwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwzzk.",
        "..yzbaa............................aabzy..",
        "...ccbaaa........................aaabcc...",
        ".....ccbaaaa..................aaaabcc.....",
        ".......ccbbaaaa..aaazzzza..aaaabbcc.......",
        ".........ccbbbaabbbkwwkbbbaabbbcc.........",
        "............cccccyyyyyyyyccccc............",
        ".................cccccccc.................",
    ], p_vk, (84, 16))
    S["eg_valkyrie_shell"] = make_native([
        "kzzw",
        "cyyk",
    ], p_vk, (8, 4))

    # =========================================================================
    # 3. HYDRA-800 ROTARY CANNON (minigun)
    #    Heavy 6-barrel underslung industrial rotary gatling cannon with
    #    matte charcoal housing, heat-blued barrel cluster & glowing heat vents.
    #    Native 1x sizes:
    #      Sprite(153): 28x11   Cock(10): 7x1   Mag(23): 9x5   Shell(138): 3x1
    # =========================================================================
    p_hy = {
        "a": (78, 84, 92, 255),     # matte steel highlight
        "b": (50, 54, 62, 255),     # matte gunmetal mid
        "c": (32, 34, 40, 255),     # dark steel
        "d": (18, 20, 24, 255),     # barrel gaps
        "h": (74, 88, 112, 255),    # heat-blued barrel steel
        "o": (198, 108, 44, 255),   # hot barrel vent glow
        "y": (188, 152, 66, 255),   # brass ammo belt
        "z": (122, 96, 42, 255),    # dark brass
    }
    S["eg_hydra_body"] = make_native([
        "....aaaaaaaa................",
        "...ab......ba...............",
        "..aaabbbbbbaaa..............",
        ".abbbbbbbbbbbbaaaaaaaaaaaa..",
        ".abbbboobbbbbbbhhhchhhchhha.",
        ".abbbboobbbbbbbdddcdddcddda.",
        ".abbbbyybbbbbbbhhhchhhchhha.",
        ".acccczzccccccccdddddddddd..",
        "...cc.cc..cc....hhhchhhchh..",
        "...dd.....dd................",
        "............................",
    ], p_hy, (56, 22))
    S["eg_hydra_cock"] = make_native([
        "aboboba",
    ], p_hy, (14, 2))
    S["eg_hydra_mag"] = make_native([
        "yzyzyzyzy",
        "aaaaaaaaa",
        "abbbbbbba",
        "abccbccba",
        "ddddddddd",
    ], p_hy, (18, 10))
    S["eg_hydra_shell"] = make_native([
        "yyz",
    ], p_hy, (6, 2))

    # =========================================================================
    # 4. RAGNAROK SIEGE LAUNCHER (rpg7)
    #    Brutal shoulder-fired matte-olive/charcoal tandem thermobaric siege
    #    launcher with blast shield & huge finned anti-juggernaut warhead.
    #    Native 1x sizes:
    #      Sprite(130): 25x8   ProjectileObject(55): 20x4   Shell(34): 2x1
    # =========================================================================
    p_rg = {
        "g": (74, 86, 58, 255),     # matte military olive
        "h": (52, 62, 42, 255),     # dark olive
        "a": (76, 82, 90, 255),     # steel rail
        "b": (46, 50, 56, 255),     # matte charcoal
        "c": (28, 30, 34, 255),     # deep metal
        "r": (146, 48, 44, 255),    # oxidized crimson warhead band
        "o": (196, 134, 54, 255),   # brass fuse / sight
    }
    S["eg_ragnarok_body"] = make_native([
        "............aa...........",
        ".........aaaoa...........",
        "cc.ggggggggggggggggg.aa..",
        "ccaghhhhhhhhhhhhhhhgabbb.",
        "ccagggggggbbbgggggggabbb.",
        "cc.cccccccbbbccccccc.cc..",
        "........cc...cc..........",
        "........cc...cc..........",
    ], p_rg, (50, 16))
    S["eg_ragnarok_proj"] = make_native([
        ".cc.........aarrro..",
        "ccccccccaaaaabrrrooa",
        "ccccccccaaaaabrrrooa",
        ".cc.........aarrro..",
    ], p_rg, (40, 8))
    S["eg_ragnarok_shell"] = make_native([
        "ro",
    ], p_rg, (4, 2))

    # =========================================================================
    # 5. ECLIPSE VOID-BLADE (lightsaber)
    #    Asymmetrical dark-forged meteorite-alloy energy cleaver with vented
    #    spine, crimson-violet containment edge & weighted dark-steel pommel.
    #    Native 1x size: Body(152): 6x29
    # =========================================================================
    p_ec = {
        "a": (86, 90, 100, 255),    # dark forged steel bevel
        "b": (48, 50, 58, 255),     # matte obsidian core
        "c": (26, 28, 34, 255),     # deep iron
        "r": (184, 56, 72, 255),    # containment crimson edge
        "v": (144, 78, 186, 255),   # Anomaly-00 violet vent
        "w": (228, 178, 196, 255),  # plasma tip glint
        "y": (152, 118, 64, 255),   # tarnished brass crossguard
    }
    rows_ec = [
        "...w..",
        "..wr..",
        "..rab.",
        ".rrab.",
        ".rabc.",
        ".ravc.",
        ".rabc.",
        ".rabc.",
        ".ravc.",
        ".rabc.",
        ".rabc.",
        ".ravc.",
        ".rabc.",
        ".rabc.",
        ".ravc.",
        ".rabc.",
        ".rabc.",
        ".ravc.",
        ".rabc.",
        ".rabc.",
        ".ybby.",
        "yyyyyy",
        ".cbvc.",
        "..bc..",
        "..cb..",
        "..bc..",
        "..cb..",
        "..yy..",
        "..cc..",
    ]
    S["eg_eclipse_152"] = make_native(rows_ec, p_ec, (12, 58))

    for name, im in S.items():
        im.save(os.path.join(OUT_DIR, f"{name}.png"))
    print(f"OK saved {len(S)} native-density (zero-mixel) endgame sprites -> {OUT_DIR}")

    # Render high-res QA review sheet comparing our 5 new native-density endgame items!
    GROUPS = [
        ("1. Aetherion Singularity Cannon (PIR4 + Custom Idle Anim)",
         ["eg_aetherion_body", "eg_aetherion_part4", "eg_aetherion_part2", "eg_aetherion_part3", "eg_aetherion_last", "eg_aetherion_mag"]),
        ("2. Valkyrie Arc-Bow (Bow3 + Custom Limb Flex Anim)",
         ["eg_valkyrie_icon", "eg_valkyrie_arrow", "eg_valkyrie_main", "eg_valkyrie_shell"]),
        ("3. Hydra-800 Rotary Cannon (Minigun + Custom Drive Anim)",
         ["eg_hydra_body", "eg_hydra_cock", "eg_hydra_mag", "eg_hydra_shell"]),
        ("4. Ragnarok Siege Launcher (RPG7 + Custom Heft Anim)",
         ["eg_ragnarok_body", "eg_ragnarok_proj", "eg_ragnarok_shell"]),
        ("5. Eclipse Void-Blade (Lightsaber + 3 Custom Melee Clips)",
         ["eg_eclipse_152"]),
    ]
    try:
        fh = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 19)
        fl = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 13)
    except Exception:
        fh = fl = ImageFont.load_default()

    W, H = 1120, 62 + len(GROUPS) * 126 + 16
    sh = Image.new("RGBA", (W, H), (18, 22, 29, 255))
    d = ImageDraw.Draw(sh)
    d.rectangle([0, 0, W, 50], fill=(28, 34, 46, 255))
    d.text((16, 14), "5 Original Custom-Animated Endgame Items — Native TAC Density QA (Zero Mixels)", font=fh, fill=(238, 242, 248, 255))
    for i, (label, keys) in enumerate(GROUPS):
        y = 60 + i * 126
        d.rounded_rectangle([14, y, W - 14, y + 116], radius=8, fill=(28, 34, 44, 255))
        d.text((24, y + 8), label, font=fl, fill=(130, 238, 188, 255))
        cx = 26
        for k in keys:
            im = S[k]
            z = 3 if max(im.width, im.height) <= 56 else 2
            if im.height * z > 78:
                sc = 78 / im.height
                up = im.resize((max(1, int(im.width * sc)), 78), Image.NEAREST)
            else:
                up = im.resize((im.width * z, im.height * z), Image.NEAREST)
            cy = y + 30 + max(0, (78 - up.height) // 2)
            sh.alpha_composite(up, (cx, cy))
            cx += up.width + 18
    sh.convert("RGB").save(QA_PATH, optimize=True)
    print(f"OK QA sheet -> {QA_PATH} ({W}x{H})")


if __name__ == "__main__":
    build_all()

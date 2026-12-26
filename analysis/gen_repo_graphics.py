# -*- coding: utf-8 -*-
"""Render the README banner and the mod menu overview graphic from the mod's own sprites."""
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import expansion_common as C  # noqa: E402
from draw_expansion_sprites import font  # noqa: E402

BG = (20, 24, 31)
PANEL = (30, 36, 47)
LINE = (52, 60, 76)
TXT = (232, 236, 242)
DIM = (140, 150, 166)
GREEN = (118, 222, 160)
AMBER = (240, 176, 80)


def load(fn, z):
    im = Image.open(fn).convert("RGBA")
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def exp_sprite(smap, res, role_pick=("Sprite",)):
    ent = smap[res]
    best = None
    for pid, fn in ent["sprites"].items():
        im = Image.open(os.path.join(C.EXP_SPRITE_DIR, fn)).convert("RGBA")
        if best is None or im.width * im.height > best.width * best.height:
            best = im
    return best


def banner(smap):
    W, H = 1280, 420
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 32):
        d.line([(x, 0), (x, H)], fill=(24, 29, 37))
    for y in range(0, H, 32):
        d.line([(0, y), (W, y)], fill=(24, 29, 37))
    # weapon rack on the right
    picks = ["items/exp_ironwall", "items/exp_ironclad2", "items/exp_chicagodrum", "items/exp_falconc4"]
    tac = ["tactitan_body", "tacvortex_body", "tacnova_body"]
    y = 34
    x0 = 760
    for i, n in enumerate(tac):
        im = load(os.path.join(C.SPRITE_DIR, n + ".png"), 3)
        img.alpha_composite(im, (x0 + (i % 2) * 32, y)); y += im.height + 14
    for res in picks[:3]:
        im = exp_sprite(smap, res)
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        if x0 + im.width > W - 180:
            im = im.resize((im.width * 2 // 3, im.height * 2 // 3), Image.NEAREST)
        img.alpha_composite(im, (x0 + 10, y)); y += im.height + 14
        if y > H - 40:
            break
    # melee column
    mx = 1120
    for res in ("items/exp_executioner", "items/exp_colossus"):
        im = exp_sprite(smap, res)
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        if im.height > H - 40:
            im = im.resize((im.width * (H - 40) // im.height, H - 40), Image.NEAREST)
        img.alpha_composite(im, (mx, 36)); mx += im.width + 24
    # text block
    d.rectangle([0, 0, 720, H], fill=(20, 24, 31, 240))
    d.text((56, 70), "THEY ARE COMING", font=font(54), fill=TXT)
    d.text((58, 136), "Mod menu + content expansion", font=font(30), fill=GREEN)
    d.text((58, 186), "68 runtime patches  |  37 toggles  |  143 new entities", font=font(17), fill=DIM)
    d.text((58, 214), "65 guns, 23 melee, 14 suits, 20 tools, 8 pets, 13 zombies", font=font(17), fill=DIM)
    d.rounded_rectangle([58, 270, 302, 312], radius=8, fill=(44, 96, 70))
    d.text((76, 280), "v1.30.1-v10  |  arm64", font=font(18), fill=TXT)
    d.text((58, 350), "by Partypixelparty", font=font(18), fill=AMBER)
    out = os.path.join(C.DOCS_IMG, "banner.png")
    img.convert("RGB").save(out, optimize=True)
    print("OK", out)


def menu_preview():
    W, H = 1200, 640
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    f_h, f_t, f_s = font(24), font(16), font(14)
    # phone-style overlay panel
    px0, py0, px1, py1 = 40, 40, 460, 600
    d.rounded_rectangle([px0, py0, px1, py1], radius=16, fill=PANEL, outline=LINE, width=2)
    d.rounded_rectangle([px0, py0, px1, py0 + 56], radius=16, fill=(38, 46, 60))
    d.text((px0 + 20, py0 + 16), "TAC Mod Menu", font=f_h, fill=TXT)
    d.text((px1 - 110, py0 + 22), "68 patches", font=f_s, fill=GREEN)
    groups = [
        ("Shop", ["Gold Multiplier", "Free Shop", "Ad-Free", "All Items from Day 1"]),
        ("Combat", ["God Mode", "Infinite Ammo", "Rapid Fire (3x)", "Instant Reload"]),
        ("Player", ["Player Speed", "Max Health & Strength", "Max Armor / No Backlash"]),
        ("World", ["Zombie Speed", "Zombie Freeze (0x)", "Custom Wave Size", "100% Recycle Refund"]),
    ]
    y = py0 + 70
    on = {"Ad-Free", "Infinite Ammo", "Instant Reload", "All Items from Day 1"}
    for g, items in groups:
        d.text((px0 + 20, y), g.upper(), font=f_s, fill=AMBER); y += 20
        for it in items:
            d.text((px0 + 30, y), it, font=f_t, fill=TXT)
            tx = px1 - 66
            st = it in on
            d.rounded_rectangle([tx, y + 1, tx + 38, y + 19], radius=9, fill=(60, 150, 100) if st else (64, 70, 84))
            d.ellipse([tx + (21 if st else 2), y + 3, tx + (36 if st else 17), y + 17], fill=TXT)
            y += 24
        y += 6
    # right side: content breakdown
    d.text((520, 48), "What the mod adds", font=font(28), fill=TXT)
    d.text((520, 88), "All of it ships in one signed APK. libil2cpp.so stays untouched;", font=f_t, fill=DIM)
    d.text((520, 110), "the patches are applied in memory by libmodtac.so at startup.", font=f_t, fill=DIM)
    rows = [("Guns", 65, (236, 132, 52)), ("Melee", 23, (200, 200, 210)), ("Tools", 20, (118, 222, 160)),
            ("Suits", 14, (110, 160, 240)), ("Zombie types", 13, (210, 90, 90)), ("Pets / support", 8, (240, 210, 90)),
            ("Custom sounds", 25, (180, 130, 240))]
    y = 160
    for name, n, col in rows:
        d.text((520, y), name, font=font(18), fill=TXT)
        bw = int(n / 65 * 440)
        d.rounded_rectangle([700, y + 2, 700 + bw, y + 24], radius=6, fill=col)
        d.text((710 + bw, y + 2), str(n), font=font(18), fill=TXT)
        y += 44
    d.line([(520, y + 6), (1160, y + 6)], fill=LINE, width=2)
    d.text((520, y + 22), "Engine work", font=font(20), fill=AMBER)
    notes = ["9 extra 2x weapon atlases + 2 tool atlases, no shared-sprite clashes",
             "one AnimatorController per gun, so reloads and full-mag fire work",
             "FSB5 audio clips written from scratch, stored uncompressed"]
    for i, n in enumerate(notes):
        d.text((534, y + 54 + i * 26), "- " + n, font=f_t, fill=DIM)
    out = os.path.join(C.DOCS_IMG, "mod_menu_preview.png")
    img.convert("RGB").save(out, optimize=True)
    print("OK", out)


if __name__ == "__main__":
    smap = json.load(open(os.path.join(C.EXP_SPRITE_DIR, "sprite_map.json"), encoding="utf-8"))
    banner(smap)
    menu_preview()

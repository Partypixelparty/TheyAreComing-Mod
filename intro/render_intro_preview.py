# -*- coding: utf-8 -*-
"""Render a 6-frame 320x180 pixel-accurate storyboard of the new TAC-native 'Re-TAC' intro
using the game's actual extracted pixel fonts (Graph-35-pix & DisposableDroidBB).

Output: docs/images/intro_preview.png
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTRO_DIR = os.path.join(ROOT, "intro", "assets")
OUT_PATH = os.path.join(ROOT, "docs", "images", "intro_preview.png")

PW, PH, ROAD_Y = 320, 180, 148


def load_font(fn, sz):
    p = os.path.join(INTRO_DIR, fn)
    if os.path.exists(p):
        return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def ui_header_font(sz):
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def draw_outlined(d, x, y, text, fnt, fill, outline=(10, 10, 13, 255), thick=1, anchor="mm"):
    for ox in range(-thick, thick + 1):
        for oy in range(-thick, thick + 2):
            if ox == 0 and oy == 0:
                continue
            d.text((x + ox, y + oy), text, font=fnt, fill=outline, anchor=anchor)
    d.text((x, y), text, font=fnt, fill=fill, anchor=anchor)


def draw_tac_world(im, d, t):
    sky = [
        (16, 17, 24, 255), (21, 22, 32, 255), (28, 27, 38, 255),
        (37, 31, 42, 255), (50, 35, 43, 255), (62, 39, 43, 255),
    ]
    for i, col in enumerate(sky):
        d.rectangle([0, i * 22, PW, (i + 1) * 22], fill=col)

    if t >= 6.88:
        ov = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rectangle([196, 100, 284, 134], fill=(148, 86, 232, 34))
        od.rectangle([212, 106, 268, 134], fill=(148, 86, 232, 46))
        od.rectangle([226, 114, 254, 134], fill=(86, 224, 242, 42))
        im.alpha_composite(ov)

    # Pixel clouds
    drift = int(t * 2.2)
    for cx, cy, cw, ch in ((34, 24, 46, 8), (158, 16, 58, 9), (268, 32, 42, 7)):
        x = (cx - drift + 360) % 360 - 20
        d.rectangle([x + 4, cy, x + cw - 4, cy + ch], fill=(33, 32, 43, 255))
        d.rectangle([x, cy + 2, x + cw, cy + ch - 2], fill=(33, 32, 43, 255))

    # Skyline + St. Jude Orphanage silhouette
    sil = (20, 19, 26, 255)
    d.rectangle([0, 122, PW, 138], fill=sil)
    d.rectangle([10, 96, 38, 134], fill=sil)
    d.rectangle([44, 106, 68, 134], fill=sil)
    d.rectangle([78, 102, 114, 134], fill=sil)
    # Orphanage
    d.rectangle([216, 104, 264, 134], fill=sil)
    d.rectangle([222, 98, 258, 104], fill=sil)
    d.rectangle([230, 92, 250, 98], fill=sil)
    d.rectangle([236, 82, 244, 92], fill=sil)
    d.rectangle([239, 75, 241, 82], fill=sil)
    # Foundry
    d.rectangle([276, 100, 316, 134], fill=sil)
    d.rectangle([284, 86, 292, 100], fill=sil)

    # Orphanage cellar window
    d.rectangle([238, 126, 242, 130], fill=(139, 232, 255, 255) if t >= 6.92 else (66, 54, 44, 255))

    # Wooden barricade / fence
    d.rectangle([0, 134, PW, 148], fill=(35, 29, 30, 255))
    for x in range(6, PW, 28):
        d.rectangle([x, 128, x + 3, 145], fill=(45, 37, 36, 255))
    d.rectangle([0, 132, PW, 134], fill=(26, 22, 24, 255))
    d.rectangle([0, 138, PW, 140], fill=(26, 22, 24, 255))

    # Asphalt road
    d.rectangle([0, ROAD_Y - 2, PW, ROAD_Y], fill=(74, 68, 72, 255))
    d.rectangle([0, ROAD_Y, PW, PH], fill=(41, 39, 45, 255))
    d.rectangle([0, ROAD_Y + 14, PW, PH], fill=(34, 32, 38, 255))
    for x in range(8, PW, 34):
        d.rectangle([x, ROAD_Y + 12, x + 16, ROAD_Y + 14], fill=(138, 114, 58, 255))


def render_frame(t: float):
    im = Image.new("RGBA", (PW, PH), (16, 17, 24, 255))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"  # strict binary pixel crispness (no anti-aliasing!)
    draw_tac_world(im, d, t)

    f_title_sm = load_font("tac_title.ttf", 15)
    f_title_lg = load_font("tac_title.ttf", 34)
    f_ui = load_font("tac_ui.ttf", 11)

    if t < 5.2:
        # Frame 1: Gunshot flash + bullet dragging "Partypixelparty" in
        if 1.05 <= t < 1.55:
            # Muzzle flash
            d.rectangle([0, 76, 36, 96], fill=(232, 106, 36, 255))
            d.rectangle([0, 80, 26, 92], fill=(246, 198, 68, 255))
            d.rectangle([0, 83, 16, 89], fill=(255, 248, 220, 255))
            # Bullet + tracer
            bx = 224
            d.rectangle([156, 84, bx, 89], fill=(240, 160, 56, 160))
            d.rectangle([176, 85, bx, 88], fill=(255, 230, 128, 255))
            d.rectangle([bx - 1, 84, bx + 9, 89], fill=(10, 10, 13, 255))
            d.rectangle([bx, 85, bx + 6, 88], fill=(230, 168, 68, 255))
            d.rectangle([bx + 5, 85, bx + 8, 88], fill=(255, 244, 200, 255))
            # Flying shell casing
            d.rectangle([31, 61, 37, 65], fill=(10, 10, 13, 255))
            d.rectangle([32, 62, 36, 64], fill=(232, 190, 76, 255))
            # Speed lines + Partypixelparty mid-flight
            for k in range(4):
                d.rectangle([14, 76 + k * 6, 52, 77 + k * 6], fill=(232, 216, 176, 160))
            draw_outlined(d, 118, 86, "Partypixelparty", f_title_sm, (242, 236, 224, 255), thick=1)
        else:
            # Slow hold on "Made By" / "Partypixelparty" + spent shell on road
            d.rectangle([47, ROAD_Y + 3, 53, ROAD_Y + 7], fill=(10, 10, 13, 255))
            d.rectangle([48, ROAD_Y + 4, 52, ROAD_Y + 6], fill=(232, 190, 76, 255))
            draw_outlined(d, 160, 58, "Made By", f_ui, (232, 206, 148, 255), thick=1)
            draw_outlined(d, 160, 86, "Partypixelparty", f_title_sm, (242, 236, 224, 255), thick=1)
    elif t < 6.2:
        # Shatter frame: pixel chunks exploding & bouncing on road
        rng = random.Random(42)
        for i in range(135):
            cx = 64 + rng.random() * 192
            cy = 72 + rng.random() * 82
            sz = 3 if (i % 3 == 0) else 2
            col = (232, 206, 148, 255) if (i % 7 == 0) else ((10, 10, 13, 255) if (i % 5 == 0) else (242, 236, 224, 255))
            d.rectangle([int(cx), int(cy), int(cx) + sz, int(cy) + sz], fill=col)
        for sx, sy, sr in ((110, 82, 8), (158, 76, 10), (204, 86, 7), (140, 96, 6)):
            ov = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            ImageDraw.Draw(ov).rectangle([sx - sr, sy - sr, sx + sr, sy + sr], fill=(96, 90, 100, 120))
            im.alpha_composite(ov)
    else:
        # Settled debris on asphalt road
        rng = random.Random(42)
        for i in range(70):
            cx = 54 + rng.random() * 212
            cy = ROAD_Y + 2 + (i % 9)
            col = (180, 174, 166, 255) if (i % 3) else (16, 16, 20, 255)
            d.rectangle([int(cx), int(cy), int(cx) + 2, int(cy) + 2], fill=col)

        if t < 7.1:
            # Anomaly-00 Meteorite streaking toward St. Jude Orphanage
            mx, my = 252, 86
            for k in range(1, 15):
                tx, ty = int(mx + k * 2.2), int(my - k * 3.5)
                col = (168, 98, 250, 220 - k * 14) if k % 2 == 0 else (96, 228, 250, 220 - k * 14)
                d.rectangle([tx, ty, tx + 2, ty + 2], fill=col)
            d.rectangle([mx - 2, my - 2, mx + 3, my + 3], fill=(26, 22, 36, 255))
            d.rectangle([mx - 1, my - 1, mx + 1, my + 1], fill=(200, 246, 255, 255))
        else:
            # Shambling pixel zombies on right road edge
            for i, zx in enumerate((306, 290, 276, 314)):
                zy = ROAD_Y - 12 + (i % 3)
                d.rectangle([zx, zy, zx + 4, zy + 10], fill=(18, 17, 22, 255))
                d.rectangle([zx - 3, zy + 5, zx, zy + 7], fill=(18, 17, 22, 255))
                d.rectangle([zx, zy + 10, zx + 2, zy + 14], fill=(18, 17, 22, 255))
                d.rectangle([zx + 2, zy + 10, zx + 4, zy + 14], fill=(18, 17, 22, 255))
                d.rectangle([zx, zy + 1, zx + 1, zy + 2], fill=(232, 34, 38, 255))

            # Flanking weapon silhouettes
            for fn, wx, ww in (("titan.png", 44, 78), ("rail.png", 212, 64)):
                sp = Image.open(os.path.join(INTRO_DIR, fn)).convert("RGBA").resize((ww, 20), Image.NEAREST)
                sp.putalpha(sp.getchannel("A").point(lambda v: int(v * 0.42)))
                im.alpha_composite(sp, (wx, 76))

            # Giant blood-red black-outlined TAC-font "Re-TAC"
            letters = ["R", "e", "-", "T", "A", "C"]
            lx = [82, 114, 144, 174, 206, 238]
            shown = 5 if t < 8.0 else 6
            for i in range(shown):
                y = 90 + (-8 if (t < 8.0 and i == 4) else 0)
                col = (146, 212, 252, 255) if i == 2 else (224, 20, 24, 255)
                draw_outlined(d, lx[i], y, letters[i], f_title_lg, col, outline=(8, 8, 11, 255), thick=2)
            if t >= 8.5:
                # Blood drips + subtitle
                for dx, dl in ((91, 10), (108, 7), (179, 8), (224, 12), (232, 6)):
                    d.rectangle([dx - 1, 104, dx + 3, 105 + dl], fill=(10, 8, 10, 255))
                    d.rectangle([dx, 104, dx + 2, 104 + dl], fill=(196, 16, 22, 255))
                    d.rectangle([dx, 102 + dl, dx + 1, 104 + dl], fill=(255, 54, 60, 255))
                draw_outlined(d, 160, 127, "THEY ARE COMING // VAULT SITE-09", f_ui, (232, 224, 212, 255), thick=1)

    return im.resize((PW * 2, PH * 2), Image.NEAREST)


def main():
    frames = [
        ("1. GUNSHOT & BULLET LAUNCH (1.25s)", 1.25),
        ("2. SLOW HOLD: MADE BY PARTYPIXELPARTY (3.40s)", 3.40),
        ("3. PIXEL PHYSICS SHATTER (5.45s)", 5.45),
        ("4. ANOMALY-00 METEORITE OVER ORPHANAGE (6.75s)", 6.75),
        ("5. WEAPON LOCK & LETTER SLAM (7.80s)", 7.80),
        ("6. FINAL 'Re-TAC' HOLD & ZOMBIES (9.60s)", 9.60),
    ]
    FW, FH = PW * 2, PH * 2
    # Scale tiles to 420x236 for clean 3x2 grid
    TW, TH = 420, 236
    PAD = 16
    HDR = 68
    W = PAD * 4 + TW * 3
    H = HDR + PAD * 3 + (TH + 24) * 2
    out = Image.new("RGBA", (W, H), (14, 15, 20, 255))
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, W, HDR], fill=(22, 22, 28, 255))
    d.text((PAD, 12), "Re-TAC Cinematic Intro — Authentic TAC Pixel-Art Engine (11.2s + Stereo Audio)", font=ui_header_font(22), fill=(240, 234, 224, 255))
    d.text((PAD, 42), "320x180 pixel framebuffer • Real TAC fonts (Graph-35-pix & DisposableDroidBB) • 2D pixel physics shatter • Tap to skip", font=ui_header_font(13), fill=(228, 72, 72, 255))

    for idx, (label, ts) in enumerate(frames):
        r, c = divmod(idx, 3)
        x = PAD + c * (TW + PAD)
        y = HDR + PAD + r * (TH + 24 + PAD)
        fr = render_frame(ts).resize((TW, TH), Image.NEAREST)
        d.text((x, y), label, font=ui_header_font(12), fill=(232, 206, 148, 255))
        d.rectangle([x - 1, y + 17, x + TW + 1, y + 19 + TH], outline=(58, 54, 62, 255), width=2)
        out.alpha_composite(fr, (x, y + 18))

    out.convert("RGB").save(OUT_PATH, optimize=True)
    print(f"OK TAC intro storyboard -> {OUT_PATH} ({W}x{H})")


if __name__ == "__main__":
    main()

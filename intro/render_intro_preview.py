# -*- coding: utf-8 -*-
"""Render a crisp 3-frame storyboard of the short 5.6s pure-cinematic 'Re-TAC' intro."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTRO_DIR = os.path.join(ROOT, "intro", "assets")
OUT_PATH = os.path.join(ROOT, "docs", "images", "intro_preview.png")

PW, PH, ROAD_Y, BAR_H = 320, 180, 144, 16


def load_font(fn, sz):
    p = os.path.join(INTRO_DIR, fn)
    return ImageFont.truetype(p, sz) if os.path.exists(p) else ImageFont.load_default()


def hdr_font(sz):
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def draw_outlined(d, x, y, text, fnt, fill, outline=(8, 8, 11, 255), thick=2):
    for ox in range(-thick, thick + 1):
        for oy in range(-thick, thick + 2):
            if ox != 0 or oy != 0:
                d.text((x + ox, y + oy), text, font=fnt, fill=outline, anchor="mm")
    d.text((x, y), text, font=fnt, fill=fill, anchor="mm")


def render_frame(stage):
    im = Image.new("RGBA", (PW, PH), (14, 15, 21, 255))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"

    sky = [(14,15,21,255),(20,21,30,255),(28,26,36,255),(39,30,38,255),(53,34,40,255),(66,38,40,255)]
    for i, c in enumerate(sky):
        d.rectangle([0, BAR_H + i * 19, PW, BAR_H + (i + 1) * 19], fill=c)

    if stage >= 2:
        ov = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rectangle([198, 96, 282, 130], fill=(148, 86, 224, 34))
        od.rectangle([224, 110, 256, 130], fill=(86, 214, 236, 40))
        im.alpha_composite(ov)

    for cx, cy, cw, ch in ((32, 26, 48, 7), (166, 22, 56, 8), (270, 34, 42, 6)):
        d.rectangle([cx + 4, cy, cx + cw - 4, cy + ch], fill=(32, 31, 42, 255))
        d.rectangle([cx, cy + 2, cx + cw, cy + ch - 2], fill=(32, 31, 42, 255))

    if stage == 1:
        mx, my = 258, 84
        for k in range(1, 13):
            tx, ty = int(mx + k * 2.0), int(my - k * 3.0)
            col = (168, 98, 245, 200 - k * 15) if k % 2 == 0 else (96, 224, 245, 200 - k * 15)
            d.rectangle([tx, ty, tx + 2, ty + 2], fill=col)
        d.rectangle([mx - 1, my - 1, mx + 2, my + 2], fill=(200, 246, 255, 255))

    sil = (19, 18, 24, 255)
    d.rectangle([0, 118, PW, 134], fill=sil)
    d.rectangle([12, 94, 40, 130], fill=sil)
    d.rectangle([48, 104, 72, 130], fill=sil)
    d.rectangle([82, 98, 118, 130], fill=sil)
    d.rectangle([216, 102, 264, 130], fill=sil)
    d.rectangle([222, 96, 258, 102], fill=sil)
    d.rectangle([230, 90, 250, 96], fill=sil)
    d.rectangle([236, 80, 244, 90], fill=sil)
    d.rectangle([239, 73, 241, 80], fill=sil)
    d.rectangle([276, 98, 314, 130], fill=sil)
    d.rectangle([238, 122, 242, 126], fill=(139, 232, 255, 255) if stage >= 2 else (62, 52, 42, 255))

    d.rectangle([0, 130, PW, ROAD_Y], fill=(33, 28, 29, 255))
    for x in range(8, PW, 28):
        d.rectangle([x, 124, x + 3, 142], fill=(43, 35, 34, 255))
    d.rectangle([0, ROAD_Y - 2, PW, ROAD_Y], fill=(72, 66, 70, 255))
    d.rectangle([0, ROAD_Y, PW, PH - BAR_H], fill=(39, 37, 43, 255))
    for x in range(10, PW, 34):
        d.rectangle([x, ROAD_Y + 9, x + 16, ROAD_Y + 11], fill=(134, 110, 56, 255))

    if stage == 2:
        # Muzzle flash + bullet tracer + smoke
        d.rectangle([0, 76, 44, 100], fill=(232, 106, 36, 255))
        d.rectangle([0, 80, 32, 96], fill=(246, 198, 68, 255))
        d.rectangle([0, 84, 18, 92], fill=(255, 248, 220, 255))
        d.rectangle([140, 87, 240, 89], fill=(255, 230, 128, 180))
        d.rectangle([31, 65, 37, 69], fill=(10, 10, 13, 255))
        d.rectangle([32, 66, 36, 68], fill=(232, 190, 76, 255))

    if stage >= 2:
        for i, zx in enumerate((308, 292, 276)):
            zy = ROAD_Y - 12 + (i % 3)
            d.rectangle([zx, zy, zx + 4, zy + 10], fill=(16, 15, 20, 255))
            d.rectangle([zx - 3, zy + 5, zx, zy + 7], fill=(16, 15, 20, 255))
            d.rectangle([zx, zy + 10, zx + 2, zy + 14], fill=(16, 15, 20, 255))
            d.rectangle([zx + 2, zy + 10, zx + 4, zy + 14], fill=(16, 15, 20, 255))
            d.rectangle([zx, zy + 1, zx + 1, zy + 2], fill=(232, 34, 38, 255))

    if stage == 3:
        d.rectangle([51, ROAD_Y + 3, 57, ROAD_Y + 7], fill=(10, 10, 13, 255))
        d.rectangle([52, ROAD_Y + 4, 56, ROAD_Y + 6], fill=(232, 190, 76, 255))
        f_lg = load_font("tac_title.ttf", 38)
        letters = ["R", "e", "-", "T", "A", "C"]
        lx = [78, 112, 144, 176, 210, 244]
        for i, ch in enumerate(letters):
            col = (156, 200, 252, 255) if i == 2 else (224, 20, 24, 255)
            draw_outlined(d, lx[i], 90, ch, f_lg, col, thick=2)
        for dx, dl in ((92, 9), (108, 6), (179, 8), (224, 11), (232, 5)):
            d.rectangle([dx - 1, 106, dx + 3, 107 + dl], fill=(10, 8, 10, 255))
            d.rectangle([dx, 106, dx + 2, 106 + dl], fill=(196, 16, 22, 255))
            d.rectangle([dx, 104 + dl, dx + 1, 106 + dl], fill=(255, 54, 60, 255))

    # Cinema letterbox bars
    d.rectangle([0, 0, PW, BAR_H], fill=(6, 6, 8, 255))
    d.rectangle([0, PH - BAR_H, PW, PH], fill=(6, 6, 8, 255))
    return im.resize((416, 234), Image.NEAREST)


def main():
    PAD, HDR, TW, TH = 16, 64, 416, 234
    W = PAD * 4 + TW * 3
    H = HDR + PAD * 2 + TH + 24
    out = Image.new("RGBA", (W, H), (14, 15, 20, 255))
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, W, HDR], fill=(22, 22, 28, 255))
    d.text((PAD, 12), "Re-TAC Cinematic Intro — Short 5.6s Pure TAC Cutscene", font=hdr_font(22), fill=(240, 234, 224, 255))
    d.text((PAD, 40), "320x180 pixel cinema • Widescreen letterbox • Genuine Graph-35-pix font • Custom stereo audio • Tap to skip", font=hdr_font(12), fill=(228, 72, 72, 255))

    for i, (lbl, st) in enumerate((("1. ANOMALY-00 METEORITE (0.9s)", 1),
                                   ("2. MUZZLE FLASH & SHELL EJECT (1.4s)", 2),
                                   ("3. CINEMATIC 'Re-TAC' HOLD (3.4s)", 3))):
        x = PAD + i * (TW + PAD)
        y = HDR + PAD
        d.text((x, y), lbl, font=hdr_font(12), fill=(232, 206, 148, 255))
        d.rectangle([x - 1, y + 17, x + TW + 1, y + 19 + TH], outline=(58, 54, 62, 255), width=2)
        out.alpha_composite(render_frame(st), (x, y + 18))

    out.convert("RGB").save(OUT_PATH, optimize=True)
    print(f"OK short cinematic intro preview -> {OUT_PATH} ({W}x{H})")


if __name__ == "__main__":
    main()

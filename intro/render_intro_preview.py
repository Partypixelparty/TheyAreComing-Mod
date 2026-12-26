# -*- coding: utf-8 -*-
"""Render a 2x2 cinematic storyboard preview of the Re-TACCED intro for docs/images/intro_preview.png."""
import math
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402
from draw_expansion_sprites import font  # noqa: E402

INTRO_DIR = os.path.join(ROOT, "intro", "assets")

BG = (9, 12, 17, 255)
EMERALD = (54, 201, 139, 255)
MINT = (124, 240, 190, 255)
AMBER = (240, 176, 80, 255)
CYAN = (96, 229, 255, 255)
RED = (248, 113, 113, 255)
TXT = (232, 238, 246, 255)
DIM = (148, 163, 179, 255)


def base_frame(W, H, label, prog):
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    # tactical grid
    for x in range(0, W, 32):
        d.line([(x, 0), (x, H)], fill=(15, 25, 25, 255))
    for y in range(0, H, 32):
        d.line([(0, y), (W, y)], fill=(15, 25, 25, 255))
    # corner brackets
    m, arm = 14, 18
    for (x0, y0, dx, dy) in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        d.line([(x0, y0), (x0 + dx * arm, y0)], fill=(54, 201, 139, 140), width=2)
        d.line([(x0, y0), (x0, y0 + dy * arm)], fill=(54, 201, 139, 140), width=2)
    # REC dot + label
    d.ellipse([m + 6, m + 6, m + 14, m + 14], fill=RED)
    d.text((m + 20, m + 3), f"VAULT SITE-09 // {label}", font=font(12), fill=DIM)
    # progress bar
    d.rectangle([m, H - m + 4, W - m, H - m + 7], fill=(24, 48, 42, 255))
    d.rectangle([m, H - m + 4, m + int((W - 2 * m) * prog), H - m + 7], fill=EMERALD)
    d.text((W - m - 148, H - m - 16), "TAP ANYWHERE TO SKIP >>", font=font(11), fill=(180, 195, 210, 210))
    return im, d


def add_scanlines(im):
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    W, H = im.size
    for y in range(0, H, 4):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, 22))
    im.alpha_composite(overlay)


def render_act1(W, H):
    im, d = base_frame(W, H, "ACT 1 • RADAR UPLINK (0.8s)", 0.12)
    rcx, rcy, rad = int(W * 0.72), int(H * 0.52), int(H * 0.31)
    for k in (1.0, 0.66, 0.33):
        r = int(rad * k)
        d.ellipse([rcx - r, rcy - r, rcx + r, rcy + r], outline=(54, 201, 139, 120), width=2)
    d.line([(rcx - rad - 10, rcy), (rcx + rad + 10, rcy)], fill=(54, 201, 139, 90))
    d.line([(rcx, rcy - rad - 10), (rcx, rcy + rad + 10)], fill=(54, 201, 139, 90))
    d.pieslice([rcx - rad, rcy - rad, rcx + rad, rcy + rad], start=-55, end=-12, fill=(54, 201, 139, 65))
    ang = math.radians(-12)
    d.line([(rcx, rcy), (rcx + int(math.cos(ang) * rad), rcy + int(math.sin(ang) * rad))], fill=MINT, width=2)
    for (ba, bd) in ((0.2, 0.75), (-0.3, 0.62), (0.5, 0.55), (-0.5, 0.80), (0.05, 0.40)):
        bx = rcx + int(math.cos(ba) * bd * rad)
        by = rcy + int(math.sin(ba) * bd * rad)
        d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=(248, 90, 90, 90))
        d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=RED)
    tx, ty = 34, 88
    d.text((tx, ty), "SITE-09 // ANOMALY-00 ARCHIVE", font=font(17), fill=AMBER)
    # Subtle off-world violet-cyan core glint at radar center
    d.ellipse([rcx - 10, rcy - 10, rcx + 10, rcy + 10], fill=(168, 96, 255, 85))
    d.ellipse([rcx - 4, rcy - 4, rcx + 4, rcy + 4], fill=CYAN)
    lines = [
        ("> ORPHANAGE SUB-LEVEL // SITE-09 UPLINK...", MINT),
        ("> ANOMALY-00: NON-TERRESTRIAL SIGNAL ACTIVE", (186, 138, 255, 255)),
        ("> CONVOY RE-TACCED // 48 ELITE ASSETS [OK]", MINT),
        ("> BREACH ALERT: SUBJECT-00 'OVERLORD'", RED),
    ]
    for i, (s, col) in enumerate(lines):
        d.text((tx, ty + 32 + i * 26), s, font=font(13), fill=col)
    add_scanlines(im)
    return im


def render_act2(W, H):
    im, d = base_frame(W, H, "ACT 2 • VAULT ARSENAL MONTAGE (2.4s)", 0.36)
    d.text((W // 2 - 148, 42), "DEPLOYING VAULT SITE-09 PROTOTYPES", font=font(14), fill=MINT)
    items = [
        ("titan.png", "POD #07 // TITAN-108 AMR", 0.30, 1),
        ("rail.png", "POD #04 // HELIOS-50 RAILGUN", 0.47, -1),
        ("viper.png", "POD #06 // MK-9 VIPER", 0.64, 1),
        ("hyperion.png", "POD #10 // HYPERION-X PULSE", 0.80, -1),
    ]
    for fn, tag, yf, side in items:
        sp = Image.open(os.path.join(INTRO_DIR, fn)).convert("RGBA")
        sc = max(2, int(34 / max(sp.height, 12)))
        sp = sp.resize((sp.width * sc, sp.height * sc), Image.NEAREST)
        y = int(H * yf) - sp.height // 2
        d.rectangle([0, y - 6, W, y + sp.height + 6], fill=(18, 25, 36, 175))
        x = (W // 2 - sp.width // 2) + (side * -24)
        im.alpha_composite(sp, (x, y))
        lx = W - 210 if side > 0 else 30
        d.text((lx, y + sp.height // 2 - 7), tag, font=font(12), fill=(210, 224, 238, 215))
    # Tracers + cyan railgun charge beam
    for ty, tx in ((92, 60), (144, 210), (242, 120)):
        d.line([(tx, ty), (tx + 120, ty)], fill=(255, 200, 90, 210), width=2)
    cy = H // 2
    d.rectangle([0, cy - 10, W, cy + 10], fill=(70, 235, 255, 72))
    d.rectangle([0, cy - 3, W, cy + 3], fill=(195, 252, 255, 235))
    add_scanlines(im)
    return im


def render_act3(W, H):
    im, d = base_frame(W, H, "ACT 3 • TITLE SLAM + GLITCH IMPACT (3.0s)", 0.45)
    # Subtle Titan silhouette behind
    sp = Image.open(os.path.join(INTRO_DIR, "titan.png")).convert("RGBA")
    sp = sp.resize((sp.width * 3, sp.height * 3), Image.NEAREST)
    sp.putalpha(sp.getchannel("A").point(lambda v: int(v * 0.22)))
    im.alpha_composite(sp, (W // 2 - sp.width // 2, 58))
    cx, cy = W // 2, H // 2 - 8
    ey = "THEY ARE COMING  //  SECTOR-07 EXPANSION"
    d.text((cx - d.textlength(ey, font=font(14)) / 2, cy - 58), ey, font=font(14), fill=MINT)
    # RGB glitch + bold hero title
    f_hero = font(58)
    title = "Re-TACCED"
    tw = d.textlength(title, font=f_hero)
    d.text((cx - tw / 2 - 4, cy - 30), title, font=f_hero, fill=(255, 68, 92, 145))
    d.text((cx - tw / 2 + 4, cy - 30), title, font=f_hero, fill=(64, 238, 255, 145))
    d.text((cx - tw / 2, cy - 30), title, font=f_hero, fill=TXT)
    # Tactical brackets
    bw, bh, hk = int(tw * 0.57) + 22, 42, 16
    for sx in (-1, 1):
        bx = cx + sx * bw
        d.line([(bx, cy - bh), (bx, cy + bh)], fill=EMERALD, width=3)
        d.line([(bx, cy - bh), (bx - sx * hk, cy - bh)], fill=EMERALD, width=3)
        d.line([(bx, cy + bh), (bx - sx * hk, cy + bh)], fill=EMERALD, width=3)
    sub = "48 ELITE ENTITIES  •  68 PATCHES  •  ORIGIN: UNKNOWN"
    d.text((cx - d.textlength(sub, font=font(13)) / 2, cy + 54), sub, font=font(13), fill=(214, 224, 236, 235))
    add_scanlines(im)
    return im


def render_act4(W, H):
    im, d = base_frame(W, H, "ACT 4 • LOADOUT BADGES & CREDIT (4.8s)", 0.72)
    cx, cy = W // 2, H // 2 - 22
    ey = "THEY ARE COMING  //  SECTOR-07 EXPANSION"
    d.text((cx - d.textlength(ey, font=font(13)) / 2, cy - 56), ey, font=font(13), fill=MINT)
    f_hero = font(54)
    title = "Re-TACCED"
    tw = d.textlength(title, font=f_hero)
    d.text((cx - tw / 2, cy - 30), title, font=f_hero, fill=TXT)
    bw, bh, hk = int(tw * 0.57) + 20, 38, 15
    for sx in (-1, 1):
        bx = cx + sx * bw
        d.line([(bx, cy - bh), (bx, cy + bh)], fill=EMERALD, width=3)
        d.line([(bx, cy - bh), (bx - sx * hk, cy - bh)], fill=EMERALD, width=3)
        d.line([(bx, cy + bh), (bx - sx * hk, cy + bh)], fill=EMERALD, width=3)
    pills = [
        ("22 GUNS", (236, 132, 52)),
        ("8 MELEE", (200, 206, 216)),
        ("6 SUITS", (110, 160, 240)),
        ("6 TOOLS", (54, 201, 139)),
        ("3 PETS", (240, 210, 90)),
        ("3 ELITES", (224, 90, 90)),
    ]
    f_p = font(12)
    gap = 8
    widths = [int(d.textlength(lbl, font=f_p)) + 20 for lbl, _ in pills]
    px = cx - (sum(widths) + gap * (len(pills) - 1)) // 2
    py = cy + 62
    for (lbl, col), pw in zip(pills, widths):
        d.rounded_rectangle([px, py, px + pw, py + 26], radius=6, fill=(22, 29, 40, 220), outline=col + (220,), width=2)
        d.text((px + 10, py + 6), lbl, font=f_p, fill=col + (255,))
        px += pw + gap
    cred = "MOD BY PARTYPIXELPARTY  •  v1.30.1-v12"
    d.text((cx - d.textlength(cred, font=font(14)) / 2, H - 56), cred, font=font(14), fill=AMBER)
    add_scanlines(im)
    return im


def main():
    FW, FH = 620, 340
    PAD = 18
    HEADER = 66
    W = PAD * 3 + FW * 2
    H = HEADER + PAD * 3 + FH * 2
    canvas = Image.new("RGBA", (W, H), (16, 20, 27, 255))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, HEADER], fill=(24, 30, 40, 255))
    d.text((PAD, 12), "Re-TACCED Cinematic Startup Intro (60 FPS + Custom Stereo Audio)", font=font(22), fill=TXT)
    d.text((PAD, 40), "Hardware-accelerated native Android Canvas before Unity launches  •  Instant tap-to-skip  •  Replayable from Field Codex", font=font(13), fill=MINT)

    frames = [render_act1(FW, FH), render_act2(FW, FH), render_act3(FW, FH), render_act4(FW, FH)]
    coords = [
        (PAD, HEADER + PAD),
        (PAD * 2 + FW, HEADER + PAD),
        (PAD, HEADER + PAD * 2 + FH),
        (PAD * 2 + FW, HEADER + PAD * 2 + FH),
    ]
    for fr, (x, y) in zip(frames, coords):
        d.rounded_rectangle([x - 2, y - 2, x + FW + 2, y + FH + 2], radius=6, outline=(52, 62, 78, 255), width=2)
        canvas.alpha_composite(fr, (x, y))

    out = os.path.join(C.DOCS_IMG, "intro_preview.png")
    canvas.convert("RGB").save(out, optimize=True)
    print(f"OK intro preview: {out} ({W}x{H})")


if __name__ == "__main__":
    main()

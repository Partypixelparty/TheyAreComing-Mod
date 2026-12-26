# -*- coding: utf-8 -*-
"""Draw 2x HD pixel art for the +100% expansion (55 guns, 23 melee, 20 tools).

All art is generated from scratch with small parametric drawing routines; vanilla
sprites are only consulted for their rect size and, for melee, which end is the
heavy end (so the head ends up where the game expects it).

Outputs:
  mod_build/custom_sprites/exp/*.png
  mod_build/custom_sprites/exp/sprite_map.json
  docs/images/weapons_showcase.png
  docs/images/melee_tools_showcase.png
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import expansion_common as C  # noqa: E402


# ---------------------------------------------------------------------------
# colour helpers
# ---------------------------------------------------------------------------
def mul(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c[:3]) + (255,)


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3)) + (255,)


def palette(name):
    body, acc, metal = C.PAL[name]
    return {
        "hi": mul(body, 1.28), "mid": mul(body, 1.0), "sh": mul(body, 0.72), "dk": mul(body, 0.48),
        "mhi": mul(metal, 1.32), "m": mul(metal, 1.0), "msh": mul(metal, 0.7), "mdk": mul(metal, 0.45),
        "acc": mul(acc, 1.0), "ash": mul(acc, 0.7),
        "wood": (126, 84, 50, 255), "woodsh": (88, 56, 32, 255), "woodhi": (160, 112, 70, 255),
        "brass": (226, 186, 90, 255), "brsh": (160, 120, 50, 255),
    }


class Cv:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def r(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        for y in range(max(0, min(y0, y1)), min(self.h, max(y0, y1) + 1)):
            for x in range(max(0, min(x0, x1)), min(self.w, max(x0, x1) + 1)):
                self.px[x, y] = c

    def sr(self, x0, y0, x1, y1, hi, mid, sh):
        """Shaded box: highlight top row, shadow bottom row."""
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        if x1 < x0 or y1 < y0:
            return
        self.r(x0, y0, x1, y1, mid)
        self.r(x0, y0, x1, y0, hi)
        if y1 > y0:
            self.r(x0, y1, x1, y1, sh)

    def line(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            t = i / max(1, n - 1)
            self.p(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)

    def ellipse(self, x0, y0, x1, y1, c):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(0.5, (x1 - x0) / 2), max(0.5, (y1 - y0) / 2)
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                if ((x - cx) / (rx + 0.35)) ** 2 + ((y - cy) / (ry + 0.35)) ** 2 <= 1.0:
                    self.p(x, y, c)

    def shade_ball(self, x0, y0, x1, y1, P, hi="hi", mid="mid", sh="sh"):
        self.ellipse(x0, y0, x1, y1, P[sh])
        self.ellipse(x0, y0, x1 - max(1, (x1 - x0) * 0.18), y1 - max(1, (y1 - y0) * 0.18), P[mid])
        hx, hy = x0 + (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.3
        self.p(hx, hy, P[hi]); self.p(hx + 1, hy, P[hi])


# ---------------------------------------------------------------------------
# guns
# ---------------------------------------------------------------------------
def gun_body(w, h, arch, P):
    c = Cv(w, h)
    t = max(2, round(h * 0.16))  # barrel thickness
    if arch in ("pistol",):
        sy1 = max(2, round(h * 0.42))
        c.sr(0, 0, w - 1, sy1, P["mhi"], P["m"], P["msh"])            # slide
        for x in range(round(w * 0.12), round(w * 0.38), 2):          # serrations
            c.r(x, 1, x, sy1 - 1, P["msh"])
        c.r(w - 2, 1, w - 1, 1, P["acc"])                               # front sight dot
        fy1 = min(h - 1, sy1 + max(1, round(h * 0.18)))
        c.sr(round(w * 0.05), sy1 + 1, round(w * 0.82), fy1, P["hi"], P["mid"], P["sh"])
        gx0, gx1 = round(w * 0.06), round(w * 0.36)
        for i, y in enumerate(range(fy1, h)):
            s = round(i * 0.25)
            c.r(gx0 + s, y, gx1 + s, y, P["mid"])
            c.p(gx0 + s, y, P["hi"]); c.p(gx1 + s, y, P["sh"])
        c.r(gx0 + 2, fy1 + 1, gx0 + 2, h - 2, P["acc"])                 # grip insert
        tg = round(w * 0.46)
        c.r(tg, fy1, tg, min(h - 1, fy1 + max(1, round(h * 0.25))), P["dk"])
        c.r(round(w * 0.38), min(h - 1, fy1 + max(1, round(h * 0.25))), tg, min(h - 1, fy1 + max(1, round(h * 0.25))), P["dk"])
        return c.im
    if arch == "revolver":
        by0, by1 = round(h * 0.12), round(h * 0.12) + max(2, round(h * 0.28))
        c.sr(round(w * 0.42), by0, w - 1, by1, P["mhi"], P["m"], P["msh"])       # barrel
        c.r(round(w * 0.42), by1 + 1, w - 3, min(h - 1, by1 + max(1, round(h * 0.12))), P["msh"])  # underlug
        c.sr(round(w * 0.24), 0, round(w * 0.46), round(h * 0.62), P["mhi"], P["m"], P["mdk"])     # cylinder/frame
        for y in range(2, round(h * 0.6), 3):
            c.r(round(w * 0.27), y, round(w * 0.43), y, P["msh"])
        c.r(w - 2, 0, w - 1, by0, P["acc"])
        gx0 = round(w * 0.04)
        for i, y in enumerate(range(round(h * 0.4), h)):
            s = round(i * 0.35)
            c.r(gx0 + s, y, gx0 + s + max(3, round(w * 0.2)), y, P["wood"] if i % 3 else P["woodsh"])
        c.p(round(w * 0.2), round(h * 0.2), P["dk"]); c.r(round(w * 0.18), 0, round(w * 0.24), round(h * 0.15), P["msh"])
        return c.im
    if arch == "bow":
        return bow_icon(w, h, P)
    # long guns ---------------------------------------------------------
    stock_end = {"smg": 0.18, "rifle": 0.24, "sniper": 0.24, "shotgun": 0.26, "lmg": 0.2,
                 "minigun": 0.0, "launcher": 0.08, "rocket": 0.0, "flamer": 0.1}.get(arch, 0.22)
    rec0, rec1 = round(w * max(0.0, stock_end - 0.02)), round(w * {"smg": 0.66, "lmg": 0.55, "minigun": 0.42,
                                                                     "launcher": 0.5, "rocket": 0.6, "flamer": 0.5,
                                                                     "shotgun": 0.5, "sniper": 0.52}.get(arch, 0.58))
    ry0 = round(h * (0.3 if h >= 10 else 0.2))
    ry1 = round(h * 0.62)
    by0 = ry0 + max(1, round((ry1 - ry0) * 0.25))
    by1 = by0 + t - 1
    if arch == "rocket":
        ty0, ty1 = round(h * 0.25), round(h * 0.62)
        c.sr(0, ty0, w - 1, ty1, P["hi"], P["mid"], P["sh"])
        c.sr(0, ty0 - 1, round(w * 0.12), ty1 + 1, P["mhi"], P["m"], P["msh"])  # rear flare
        c.sr(round(w * 0.86), ty0 - 1, w - 1, ty1 + 1, P["mhi"], P["m"], P["msh"])
        c.r(round(w * 0.3), ty0, round(w * 0.34), ty1, P["acc"])
        c.r(round(w * 0.38), ty1, round(w * 0.44), h - 1, P["wood"]); c.r(round(w * 0.56), ty1, round(w * 0.61), h - 2, P["wood"])
        c.sr(round(w * 0.42), 0, round(w * 0.52), ty0 - 1, P["mhi"], P["m"], P["msh"])  # sight
        return c.im
    if arch == "minigun":
        c.sr(0, round(h * 0.15), rec1, round(h * 0.85), P["hi"], P["mid"], P["sh"])   # motor housing
        c.r(round(w * 0.06), round(h * 0.3), rec1 - 2, round(h * 0.34), P["acc"])
        n = 3
        span = round(h * 0.6)
        for i in range(n):
            y = round(h * 0.2) + round(i * span / (n - 1))
            c.r(rec1, y, w - 1, min(h - 1, y + max(1, t - 1)), P["m"] if i != 1 else P["mhi"])
        for x in (round(w * 0.62), w - 3):
            c.sr(x, round(h * 0.12), x + 1, round(h * 0.88), P["mhi"], P["msh"], P["mdk"])
        c.r(round(w * 0.2), round(h * 0.85), round(w * 0.3), h - 1, P["dk"])
        return c.im
    # stock
    if stock_end > 0:
        sx1 = round(w * stock_end)
        if arch == "smg":
            c.r(0, ry0, sx1, ry0, P["msh"]); c.r(0, ry1 + 1, sx1, ry1 + 1, P["msh"]); c.r(0, ry0, 0, ry1 + 1, P["msh"])
            c.r(1, ry0 + 1, 2, ry1, P["dk"])
        else:
            for x in range(0, sx1 + 1):
                tt = x / max(1, sx1)
                ytop = round(ry0 + (1 - tt) * 0)
                ybot = round(ry1 + (1 - tt) * max(1, h * 0.22))
                c.r(x, ytop, x, min(h - 1, ybot), P["mid"])
                c.p(x, ytop, P["hi"]); c.p(x, min(h - 1, ybot), P["sh"])
            c.r(0, ry0, 1, min(h - 1, round(ry1 + h * 0.22)), P["dk"])   # butt pad
            if arch in ("rifle", "sniper", "shotgun"):
                c.r(round(sx1 * 0.35), ry0 + 1, round(sx1 * 0.8), ry0 + 1, P["acc"])
    # receiver
    c.sr(rec0, ry0, rec1, ry1, P["hi"], P["mid"], P["sh"])
    c.r(rec0 + 2, round((ry0 + ry1) / 2), rec1 - 2, round((ry0 + ry1) / 2), P["sh"])
    c.r(round(rec0 + (rec1 - rec0) * 0.55), ry0 + 1, round(rec0 + (rec1 - rec0) * 0.62), ry0 + 1, P["acc"])
    # grip
    gx = round(w * (stock_end + 0.08)) if arch != "flamer" else round(w * 0.2)
    gw = max(2, round(w * 0.06))
    for i, y in enumerate(range(ry1 + 1, h)):
        s = round(i * 0.3)
        c.r(gx + s, y, gx + s + gw, y, P["dk"] if arch != "shotgun" else P["sh"])
    # trigger guard
    if ry1 + 2 < h:
        c.r(gx + gw + 1, min(h - 1, ry1 + 2), gx + gw + max(3, round(w * 0.05)), min(h - 1, ry1 + 2), P["msh"])
    # barrel / handguard
    bend = w - 1
    if arch in ("rifle", "sniper", "smg", "lmg"):
        hg1 = round(w * {"smg": 0.78, "lmg": 0.84, "sniper": 0.72}.get(arch, 0.82))
        c.sr(rec1, ry0 + 1, hg1, ry1 - 1, P["hi"], P["sh"], P["dk"])
        for x in range(rec1 + 2, hg1 - 1, 3):
            c.p(x, round((ry0 + ry1) / 2), P["dk"])
        c.sr(hg1, by0, bend, by1, P["mhi"], P["m"], P["msh"])
        c.r(bend - max(2, round(w * 0.04)), by0 - 1, bend, by1 + 1 if by1 + 1 < h else by1, P["mdk"])  # muzzle
        if arch == "lmg":
            bx = round(w * 0.8)
            c.line(bx, ry1, bx - 3, h - 1, P["mdk"]); c.line(bx + 1, ry1, bx + 4, h - 1, P["mdk"])
            c.sr(round(w * 0.3), max(0, ry0 - 3), round(w * 0.45), ry0 - 1, P["mhi"], P["m"], P["msh"])  # carry handle
    elif arch == "shotgun":
        c.sr(rec1, by0, bend, by1, P["mhi"], P["m"], P["msh"])
        ty0 = by1 + 1
        ty1 = min(ry1, ty0 + max(1, t - 1))
        c.sr(rec1, ty0, round(w * 0.88), ty1, P["msh"], P["m"], P["mdk"])        # tube magazine
        c.sr(round(w * 0.56), ty0 - 1, round(w * 0.74), min(h - 1, ty1 + 1), P["woodhi"], P["wood"], P["woodsh"])  # pump
        c.r(bend - 1, by0, bend, by0, P["acc"])
    elif arch == "launcher":
        c.sr(rec1, ry0 - 1, bend, ry1 + 1, P["mhi"], P["m"], P["msh"])
        c.r(bend - 2, ry0 - 1, bend, ry1 + 1, P["mdk"])
        c.r(round(w * 0.7), ry0 - 1, round(w * 0.72), ry1 + 1, P["acc"])
    elif arch == "flamer":
        c.sr(rec1, by0, bend, by1, P["mhi"], P["m"], P["msh"])
        c.sr(bend - max(3, round(w * 0.08)), by0 - 1, bend, min(h - 1, by1 + 1), P["msh"], P["mdk"], P["mdk"])
        c.r(bend - 2, min(h - 1, by1 + 2), bend - 1, min(h - 1, by1 + 2), P["acc"])    # pilot light
        c.sr(round(w * 0.6), ry1, round(w * 0.68), h - 1, P["wood"], P["wood"], P["woodsh"])
    # optics
    if arch == "sniper" and ry0 >= 3:
        sx0, sx1 = round(w * 0.3), round(w * 0.58)
        c.sr(sx0, 0, sx1, ry0 - 2, P["mhi"], P["mdk"], P["mdk"])
        c.r(sx0, 0, sx0 + 1, ry0 - 2, P["acc"]); c.r(sx1 - 1, 0, sx1, ry0 - 2, P["m"])
        c.r(round((sx0 + sx1) / 2), ry0 - 1, round((sx0 + sx1) / 2) + 1, ry0 - 1, P["msh"])
    elif arch in ("rifle", "smg") and ry0 >= 3:
        c.sr(round(w * 0.36), max(0, ry0 - 3), round(w * 0.46), ry0 - 1, P["mhi"], P["mdk"], P["mdk"])
        c.p(round(w * 0.41), max(0, ry0 - 2), P["acc"])
    return c.im


def bow_icon(w, h, P):
    c = Cv(w, h)
    cy = h // 2
    for x in range(w):
        tt = (x - w / 2) / (w / 2)
        y = round(cy - (1 - tt * tt) * (h * 0.45))
        c.r(x, y, x, min(h - 1, y + max(1, h // 5)), P["wood"] if abs(tt) > 0.2 else P["dk"])
        c.p(x, y, P["woodhi"])
    c.r(0, h - 1, w - 1, h - 1, (230, 230, 220, 255))
    c.r(round(w * 0.4), cy - 1, round(w * 0.6), cy + 1, P["acc"])
    return c.im


def gun_part(role, nm, w, h, arch, P):
    n = nm.lower()
    c = Cv(w, h)
    if "arrow" in n:
        y = h // 2
        c.r(0, y, w - 1, y, P["woodhi"]); c.r(0, y - 1 if y else y, w - 1, y - 1 if y else y, P["wood"])
        c.r(w - 5, 0, w - 1, h - 1, P["m"]); c.p(w - 1, y, P["mhi"])
        c.r(0, 0, 4, h - 1, P["acc"]); c.r(0, y, 4, y, P["ash"])
        return c.im
    if "string" in n:
        c.r(0, 0, w - 1, h - 1, (228, 228, 214, 255)); c.r(0, h - 1, w - 1, h - 1, (180, 180, 170, 255))
        return c.im
    if n.endswith("-top") or n.endswith("-bottom"):
        top = n.endswith("-top")
        for x in range(w):
            tt = x / max(1, w - 1)
            y = round((tt ** 1.6) * (h - 3)) if top else round(((1 - tt) ** 1.6) * (h - 3))
            c.r(x, y, x, min(h - 1, y + 2), P["wood"]); c.p(x, y, P["woodhi"])
        if top:
            c.r(w - 2, h - 3, w - 1, h - 1, P["acc"])
        else:
            c.r(w - 2, 0, w - 1, 2, P["acc"])
        return c.im
    if n.endswith("-main"):
        c.sr(0, 0, w - 1, h - 1, P["woodhi"], P["wood"], P["woodsh"])
        c.r(round(w * 0.35), 0, round(w * 0.65), h - 1, P["dk"])
        c.r(round(w * 0.45), 0, round(w * 0.5), h - 1, P["acc"])
        return c.im
    if "rpg7" in n:  # rocket
        c.sr(0, 1, round(w * 0.6), h - 2, P["mhi"], P["m"], P["msh"])
        for x in range(round(w * 0.6), w):
            tt = (x - w * 0.6) / (w * 0.4)
            hh = round((1 - tt) * (h / 2 - 1)) + 1
            c.r(x, h // 2 - hh, x, h // 2 + hh - 1, P["acc"] if x < w * 0.85 else P["ash"])
        c.r(0, 0, 3, h - 1, P["msh"])
        return c.im
    if "m32bullet" in n:
        c.sr(0, 0, w - 3, h - 1, P["brass"], P["brass"], P["brsh"])
        c.r(w - 3, 0, w - 1, h - 1, P["acc"])
        return c.im
    if "magazine" in n or "drum" in n:
        vertical = h >= w
        c.sr(0, 0, w - 1, h - 1, P["hi"], P["mid"], P["sh"])
        if vertical:
            c.r(0, 0, w - 1, 0, P["brass"])
            for y in range(3, h - 2, 3):
                c.r(1, y, w - 2, y, P["sh"])
            c.r(0, h - 2, w - 1, h - 1, P["dk"])
            if w >= 4:
                c.r(w - 2, 2, w - 2, h - 3, P["acc"])
        else:
            c.r(0, 0, 0, h - 1, P["brass"])
            for x in range(3, w - 2, 3):
                c.r(x, 1, x, h - 2, P["sh"])
            c.r(w - 2, 0, w - 1, h - 1, P["dk"])
            c.r(2, h - 2, w - 3, h - 2, P["acc"])
        return c.im
    if "top" in n:  # rail
        c.r(0, 0, w - 1, h - 1, P["msh"])
        for x in range(0, w, 3):
            c.p(x, 0, P["mhi"])
        return c.im
    if "barrel" in n or n.endswith("mg42b"):
        c.sr(0, 0, w - 1, h - 1, P["mhi"], P["m"], P["msh"])
        for x in range(2, w - 2, 4):
            c.r(x, 0, x + 1, h - 1, P["mdk"])
        return c.im
    if "head" in n:
        c.sr(0, 0, w - 1, h - 1, P["mhi"], P["msh"], P["mdk"])
        c.r(w - 2, 0, w - 1, h - 1, P["acc"])
        return c.im
    if "citori2" in n or n == "weaponm79":  # break-open barrel assembly
        c.sr(round(w * 0.25), 0, w - 1, round(h * 0.45), P["mhi"], P["m"], P["msh"])
        c.sr(round(w * 0.25), round(h * 0.5), w - 1, h - 2, P["mhi"], P["m"], P["msh"]) if "citori" in n else \
            c.sr(round(w * 0.25), round(h * 0.45), w - 1, h - 1, P["m"], P["msh"], P["mdk"])
        c.sr(0, round(h * 0.2), round(w * 0.3), h - 1, P["woodhi"], P["wood"], P["woodsh"])
        c.r(round(w * 0.27), 0, round(w * 0.29), h - 1, P["acc"])
        return c.im
    if "m79handle" in n:
        for x in range(w):
            tt = x / max(1, w - 1)
            yb = round(h - 1 - tt * h * 0.35)
            c.r(x, round(h * 0.2), x, yb, P["wood"]); c.p(x, round(h * 0.2), P["woodhi"]); c.p(x, yb, P["woodsh"])
        c.r(0, round(h * 0.2), 1, h - 1, P["dk"])
        c.sr(round(w * 0.7), round(h * 0.15), w - 1, round(h * 0.6), P["mhi"], P["m"], P["msh"])
        return c.im
    if "m1911cm" in n:  # catalogue icon: pistol with stock and drum
        g = gun_body(round(w * 0.7), round(h * 0.45), "pistol", P)
        c.im.alpha_composite(g, (w - g.width, 0))
        c.r(0, round(h * 0.15), w - g.width, round(h * 0.25), P["msh"])
        c.r(0, round(h * 0.15), 1, round(h * 0.45), P["msh"])
        c.shade_ball(round(w * 0.4), round(h * 0.45), round(w * 0.75), h - 1, P)
        return c.im
    if "cock" in n or "clock" in n or "pump" in n or "cover" in n:
        c.sr(0, 0, w - 1, h - 1, P["mhi"], P["m"], P["msh"])
        if w > 4:
            for x in range(1, w - 1, 2):
                c.r(x, 0, x, h - 1, P["msh"])
        if h > 2:
            c.r(0, 0, 1, h - 1, P["acc"])
        return c.im
    # anything else is a main body
    return gun_body(w, h, arch, P)


# ---------------------------------------------------------------------------
# melee (drawn head-up, handle-down; tip-right for horizontal pieces)
# ---------------------------------------------------------------------------
def melee(shape, role, w, h, P):
    c = Cv(w, h)
    cx = w // 2
    hw = max(1, w // 6)
    def handle(y0, y1, wood=True):
        a, b, s = (P["woodhi"], P["wood"], P["woodsh"]) if wood else (P["hi"], P["mid"], P["sh"])
        c.r(cx - hw, y0, cx + hw - (1 if w % 2 == 0 else 0), y1, b)
        c.r(cx - hw, y0, cx - hw, y1, a)
        c.r(cx + hw - (1 if w % 2 == 0 else 0), y0, cx + hw - (1 if w % 2 == 0 else 0), y1, s)
        for y in range(y1 - 2, max(y0, y1 - round(h * 0.25)), -3):
            c.r(cx - hw, y, cx + hw, y, P["dk"])
    if shape in ("spear", "halberd"):  # horizontal
        cy = h // 2
        th = max(1, h // 4) if shape == "spear" else max(1, h // 6)
        c.r(0, cy - th, round(w * 0.82), cy + th - 1, P["wood"]); c.r(0, cy - th, round(w * 0.82), cy - th, P["woodhi"])
        for x in range(6, round(w * 0.3), 8):
            c.r(x, cy - th, x + 1, cy + th - 1, P["dk"])
        tip0 = round(w * 0.8)
        for x in range(tip0, w):
            tt = (x - tip0) / max(1, w - tip0)
            hh = max(0, round((1 - tt) * (h / 2)))
            c.r(x, cy - hh, x, cy + hh - 1, P["mhi"] if x % 2 else P["m"])
        c.r(tip0 - 2, 0, tip0 - 1, h - 1, P["acc"])
        if shape == "halberd":
            ax0, ax1 = round(w * 0.66), round(w * 0.78)
            c.sr(ax0, 0, ax1, cy - 1, P["mhi"], P["m"], P["msh"])
            c.line(ax0, 0, ax1, 0, P["mhi"])
            c.r(round(w * 0.7), cy, round(w * 0.72), h - 1, P["msh"])
        return c.im
    if shape == "shears":
        left = role == "BodyLeft"
        hy = round(h * 0.45)
        for y in range(0, hy):
            tt = y / max(1, hy)
            bw = max(1, round(tt * (w - 1)))
            if left:
                c.r(w - 1 - bw, y, w - 1, y, P["mhi"] if y % 3 else P["m"])
            else:
                c.r(0, y, bw, y, P["mhi"] if y % 3 else P["m"])
        c.r(0, hy, w - 1, hy + 1, P["msh"])
        c.sr(0, hy + 2, w - 1, h - 1, P["hi"], P["mid"], P["sh"])
        c.r(max(1, w // 3), round(h * 0.65), w - 1 - max(1, w // 3), h - 3, (0, 0, 0, 0))
        c.r(0, hy + 2, w - 1, hy + 2, P["acc"])
        return c.im
    if shape == "chair":
        c.sr(1, round(h * 0.42), w - 2, round(h * 0.5), P["hi"], P["mid"], P["sh"])  # seat
        c.r(1, 0, 2, round(h * 0.42), P["m"]); c.r(w - 3, 0, w - 2, round(h * 0.42), P["m"])
        c.sr(1, 0, w - 2, round(h * 0.15), P["hi"], P["mid"], P["sh"])              # backrest
        c.line(1, round(h * 0.5), w - 2, h - 1, P["msh"]); c.line(w - 2, round(h * 0.5), 1, h - 1, P["msh"])
        c.r(0, h - 2, w - 1, h - 1, P["mdk"])
        return c.im
    if shape == "chainsaw":
        by = round(h * 0.62)
        bw = max(2, round(w * 0.45))
        c.sr(cx - bw // 2, 0, cx + bw // 2, by, P["mhi"], P["m"], P["msh"])        # bar
        for y in range(0, by, 3):
            c.p(cx - bw // 2 - 1, y, P["mdk"]); c.p(cx + bw // 2 + 1, y + 1, P["mdk"])
        c.sr(0, by, w - 1, h - 1, P["hi"], P["mid"], P["sh"])                      # motor
        c.r(1, by + 2, w - 2, by + 3, P["acc"])
        c.r(cx - 1, round(h * 0.8), cx + 1, h - 3, P["dk"])
        return c.im
    if shape == "bat":
        for y in range(h):
            tt = y / max(1, h - 1)
            bw = max(1, round((1 - tt) * (w / 2) + tt * max(1, w / 5)))
            col = P["woodhi"] if y % 7 else P["wood"]
            c.r(cx - bw, y, cx + bw - 1, y, P["wood"]); c.p(cx - bw, y, P["woodhi"]); c.p(cx + bw - 1, y, P["woodsh"])
        c.r(cx - max(1, w // 4), h - 2, cx + max(1, w // 4), h - 1, P["dk"])
        for y in range(2, round(h * 0.45), 4):
            c.p(0, y, P["mhi"]); c.p(w - 1, y + 2, P["mhi"])
            c.r(1, y + 1, w - 2, y + 1, P["acc"]) if shape == "bat" and y % 8 == 2 else None
        return c.im
    if shape in ("knife", "sword"):
        hl = round(h * (0.35 if shape == "knife" else 0.2))
        gy = h - hl
        handle(gy + 1, h - 1, wood=(shape == "knife"))
        c.r(0, gy - 1, w - 1, gy, P["acc"] if shape == "sword" else P["mdk"])
        bw = max(1, w // 2 - (0 if shape == "sword" else 0))
        for y in range(0, gy - 1):
            tip = min(1.0, y / max(1, round(h * 0.08)))
            ww = max(1, round(bw * tip))
            c.r(cx - ww, y, cx + ww - 1, y, P["m"])
            c.p(cx - ww, y, P["mhi"]); c.p(cx + ww - 1, y, P["msh"])
        c.r(cx - 1, round(h * 0.1), cx - 1, gy - 3, P["mhi"])
        return c.im
    if shape == "crowbar":
        bw = max(1, w // 6)
        c.r(cx - bw, round(h * 0.12), cx + bw, h - 1, P["mid"]); c.r(cx - bw, round(h * 0.12), cx - bw, h - 1, P["hi"])
        hy = round(h * 0.12)
        c.r(cx - bw, hy - 1, w - 1, hy + bw, P["mid"])
        c.r(w - 1 - bw, 0, w - 1, hy, P["mid"]); c.r(w - 1 - bw, 0, w - 1, 0, P["hi"])
        c.r(cx - bw - 1, h - 3, cx - bw, h - 1, P["sh"])
        return c.im
    # axe / hammer / pick / shovel: handle + head at top
    handle(round(h * 0.15), h - 1, wood=True)
    hh = {"axe": 0.32, "hammer": 0.22, "pick": 0.16, "shovel": 0.42}.get(shape, 0.25)
    hy1 = round(h * hh)
    if shape == "axe":
        c.sr(cx - hw - 1, 0, cx + hw + 1, hy1, P["mhi"], P["m"], P["msh"])
        for y in range(0, hy1 + 1):
            tt = abs(y - hy1 / 2) / max(1, hy1 / 2)
            ext = round((1 - tt * 0.6) * (cx - hw))
            c.r(cx - hw - ext, y, cx - hw, y, P["m"]); c.p(cx - hw - ext, y, P["mhi"])
        c.r(cx + hw + 1, round(hy1 * 0.3), w - 1, round(hy1 * 0.6), P["msh"])
        c.r(cx - hw - 1, hy1 + 1, cx + hw + 1, hy1 + 1, P["acc"])
    elif shape == "hammer":
        c.sr(0, 0, w - 1, hy1, P["mhi"], P["m"], P["msh"])
        c.r(0, 0, 1, hy1, P["acc"])
    elif shape == "pick":
        for x in range(w):
            tt = abs(x - cx) / max(1, cx)
            y = round(tt * tt * hy1)
            c.r(x, y, x, y + max(1, hy1 // 2), P["m"]); c.p(x, y, P["mhi"])
        c.r(cx - hw - 1, 0, cx + hw + 1, hy1, P["acc"])
    elif shape == "shovel":
        for y in range(hy1 + 1):
            tt = y / max(1, hy1)
            ww = round((0.5 + 0.5 * min(1, tt * 3)) * (w / 2)) if tt < 0.8 else round(w / 2 * (1 - (tt - 0.8) * 2.5))
            c.r(cx - ww, y, cx + ww - 1, y, P["m"]); c.p(cx - ww, y, P["mhi"])
        c.r(cx - 1, 1, cx, hy1 - 2, P["msh"])
        c.r(cx - w // 3, h - 4, cx + w // 3, h - 1, P["acc"])
    return c.im


def orient_like(img, ref):
    """Flip img so its heavy end matches the vanilla sprite's heavy end."""
    if ref is None:
        return img
    import numpy as np
    a = np.array(img)[..., 3] > 0
    b = np.array(ref.resize(img.size, Image.NEAREST))[..., 3] > 0
    if img.height >= img.width:
        top_a, top_b = a[: a.shape[0] // 2].sum() - a[a.shape[0] // 2:].sum(), b[: b.shape[0] // 2].sum() - b[b.shape[0] // 2:].sum()
        if top_a * top_b < 0:
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
    else:
        l_a, l_b = a[:, : a.shape[1] // 2].sum() - a[:, a.shape[1] // 2:].sum(), b[:, : b.shape[1] // 2].sum() - b[:, b.shape[1] // 2:].sum()
        if l_a * l_b < 0:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img


# ---------------------------------------------------------------------------
# tools
# ---------------------------------------------------------------------------
def tool(base, suffix, role, nm, w, h, P):
    c = Cv(w, h)
    n = nm.lower()
    if base == "grenade" or (base == "impactgrenade"):
        c.shade_ball(0, max(1, h // 6), w - 2, h - 1, P)
        for y in range(h // 3, h - 1, 3):
            c.r(1, y, w - 3, y, P["sh"])
        c.r(w // 2 - 1, 0, w // 2 + 1, max(1, h // 6), P["m"]); c.r(w // 2 + 1, 0, w - 1, 0, P["acc"])
        if suffix == "clusterfrag":
            c.p(w // 3, h // 2, P["acc"]); c.p(2 * w // 3, 2 * h // 3, P["acc"])
        if base == "impactgrenade":
            c.r(0, h // 2, w - 1, h // 2, P["acc"])
        return c.im
    if base == "molotov" or base == "molotov2":
        if suffix == "thermite":
            c.sr(w // 5, h // 5, w - 1 - w // 5, h - 1, P["mhi"], P["m"], P["msh"])
            c.r(w // 5, h // 2, w - 1 - w // 5, h // 2 + 1, P["acc"])
            c.r(w // 2 - 1, 0, w // 2, h // 5, P["mdk"])
            return c.im
        if base == "molotov2":
            c.sr(w // 6, h // 4, w - 1 - w // 6, h - 1, P["hi"], P["acc"], P["ash"])
            c.sr(w // 6, h // 5, w - 1 - w // 6, h // 4 + 1, P["mhi"], P["m"], P["msh"])
            c.r(w // 3, 0, 2 * w // 3, h // 5, (230, 220, 200, 255))
            return c.im
        c.sr(w // 4, h // 2 - 1, w - 1 - w // 4, h - 1, P["hi"], P["mid"], P["sh"])
        c.r(w // 2 - 1, h // 5, w // 2 + 1, h // 2, P["mid"])
        c.r(w // 2 - 1, 0, w // 2 + 1, h // 5, (236, 226, 200, 255)); c.p(w // 2 + 2, 0, P["acc"])
        c.r(w // 4 + 1, h * 2 // 3, w - 2 - w // 4, h * 2 // 3 + 1, P["acc"])
        return c.im
    if base in ("claymoremine", "proximitymine"):
        if base == "proximitymine":
            c.shade_ball(0, h // 4, w - 1, h - 1, P, "mhi", "m", "msh")
            c.r(w // 2 - 1, h // 4 - 1, w // 2, h // 2, P["acc"])
            return c.im
        c.sr(1, h // 4, w - 2, h - 4, P["hi"], P["mid"], P["sh"])
        c.r(2, h // 4 + 2, w - 3, h // 4 + 3, P["acc"])
        c.line(3, h - 4, 1, h - 1, P["mdk"]); c.line(w - 4, h - 4, w - 2, h - 1, P["mdk"])
        c.r(w // 2 - 1, 0, w // 2, h // 4, P["msh"])
        if suffix == "breachermine":
            c.r(2, h // 2, w - 3, h // 2 + 1, P["mdk"])
        return c.im
    if base == "animaltrap":
        if role == "Open":
            c.ellipse(0, h // 3, w - 1, h - 1, P["msh"]); c.ellipse(2, h // 3 + 2, w - 3, h - 3, (0, 0, 0, 0))
            for x in range(1, w - 1, 3):
                c.r(x, h // 3 - 2, x, h // 3, P["mhi"]); c.r(x + 1, h - 1, x + 1, h - 1, P["mhi"])
            c.r(w // 2 - 2, h // 2, w // 2 + 1, h // 2 + 2, P["acc"])
        else:
            c.sr(0, h // 3, w - 1, 2 * h // 3, P["mhi"], P["m"], P["msh"])
            for x in range(1, w - 1, 3):
                c.r(x, h // 3 - 2, x, 2 * h // 3 + 2, P["mhi"])
            c.r(w // 2 - 1, 2 * h // 3, w // 2, h - 1, P["acc"])
        return c.im
    if base == "banana":  # caltrop pouch
        if role == "Object":
            for i, x in enumerate(range(1, w - 2, max(3, w // 5))):
                y = h // 2 + (i % 2) * 2 - 1
                c.line(x, y - 2, x + 2, y + 2, P["mhi"]); c.line(x + 2, y - 2, x, y + 2, P["m"])
            return c.im
        c.sr(w // 6, h // 4, w - 1 - w // 6, h - 1, P["hi"], P["mid"], P["sh"])
        c.r(w // 6, h // 4, w - 1 - w // 6, h // 4 + 1, P["acc"])
        c.r(w // 3, 0, 2 * w // 3, h // 4, P["sh"])
        return c.im
    if base == "cellphone":
        c.sr(w // 5, h // 5, w - 1 - w // 5, h - 1, P["hi"], P["mid"], P["sh"])
        c.r(w // 5 + 1, h // 5 + 2, w - 2 - w // 5, h // 2, (110, 220, 140, 255))
        c.r(w - 2 - w // 5, 0, w - 1 - w // 5, h // 5, P["mdk"]); c.p(w - 1 - w // 5, 0, P["acc"])
        return c.im
    if base == "checkpoint":
        if h > w * 3:  # pole
            c.r(0, 0, w - 1, h - 1, P["m"]); c.r(0, 0, 0, h - 1, P["mhi"]); c.r(w - 1, 0, w - 1, h - 1, P["msh"])
            c.r(0, 0, w - 1, 2, P["acc"])
            return c.im
        c.r(0, 0, w - 1, h - 1, P["mid"]); c.r(0, 0, w - 1, h // 3, P["acc"]); c.r(0, h - 1, w - 1, h - 1, P["sh"])
        c.r(w // 3, h // 3 + 1, 2 * w // 3, 2 * h // 3, (240, 240, 240, 255))
        return c.im
    if base == "duckgrenade":
        c.shade_ball(0, h // 3, w - 1, h - 1, P)
        c.r(w // 2 - 1, 0, w // 2 + 1, h // 3, P["mdk"]); c.r(w // 2 - 2, h // 2, w // 2 + 2, h // 2 + 1, P["acc"])
        c.p(w // 4, h // 2 + 2, (255, 240, 120, 255)); c.p(3 * w // 4, h // 2 + 2, (255, 240, 120, 255))
        return c.im
    if base == "flashbang":
        c.sr(w // 5, h // 5, w - 1 - w // 5, h - 1, P["mhi"], P["m"], P["msh"])
        for y in range(h // 5 + 2, h - 1, 2):
            c.p(w // 5, y, P["mdk"]); c.p(w - 1 - w // 5, y, P["mdk"])
        c.r(w // 5, 0, w - 1 - w // 5, h // 5, P["acc"])
        return c.im
    if base == "groundsaw":
        if role == "SawBase":
            c.sr(0, 0, w - 1, h - 1, P["hi"], P["mid"], P["sh"]); c.r(0, 0, 3, h - 1, P["acc"]); c.r(w - 4, 0, w - 1, h - 1, P["acc"])
            return c.im
        c.ellipse(0, 0, w - 1, h - 1, P["msh"]); c.ellipse(2, 2, w - 3, h - 3, P["m"])
        import math
        for k in range(16):
            a = k * math.pi / 8
            x = round(w / 2 + math.cos(a) * (w / 2 - 0.5)); y = round(h / 2 + math.sin(a) * (h / 2 - 0.5))
            c.p(x, y, P["mhi"])
        c.ellipse(w // 2 - w // 8, h // 2 - h // 8, w // 2 + w // 8, h // 2 + h // 8, P["acc"])
        if role == "Icon":
            c.r(0, h - h // 6, w - 1, h - 1, P["mid"])
        return c.im
    if base == "milk":  # ration tin
        c.sr(1, h // 4, w - 2, h - 1, P["mhi"], P["m"], P["msh"])
        c.r(1, h // 2 - 1, w - 2, h // 2 + 2, P["acc"])
        c.r(w // 3, h // 2, 2 * w // 3, h // 2 + 1, (250, 250, 240, 255))
        c.r(1, h // 4 - 1, w - 2, h // 4, P["mhi"])
        return c.im
    if base == "smartwatch":
        c.r(w // 3, 0, 2 * w // 3, h - 1, P["dk"])
        c.sr(w // 6, h // 4, w - 1 - w // 6, h - 1 - h // 4, P["mhi"], P["m"], P["msh"])
        c.r(w // 6 + 2, h // 4 + 2, w - 3 - w // 6, h - 3 - h // 4, (30, 40, 48, 255))
        c.r(w // 6 + 3, h // 2 - 1, w - 4 - w // 6, h // 2, P["acc"])
        return c.im
    if base == "spikebarrier":
        c.r(0, 2 * h // 3, w - 1, 2 * h // 3 + 2, P["mid"])
        for x in range(1, w - 1, 4):
            for y in range(h // 4, 2 * h // 3):
                ww = round((y - h // 4) / max(1, h // 2.4))
                c.r(x - ww // 2, y, x + ww // 2, y, P["mhi"] if y < h // 2 else P["m"])
        c.r(0, h - 3, w - 1, h - 1, P["acc"])
        return c.im
    if base == "airsupport":
        if role == "Object":
            c.r(0, 0, w - 1, h - 1, P["acc"]); c.r(0, 0, w - 1, 1, (255, 230, 120, 255))
            return c.im
        c.sr(w // 3, h // 4, 2 * w // 3, h - 1, P["hi"], P["mid"], P["sh"])
        c.r(w // 3, h // 4, 2 * w // 3, h // 4 + 1, P["acc"])
        c.ellipse(w // 3, 0, 2 * w // 3, h // 4, (255, 200, 90, 255))
        return c.im
    c.shade_ball(0, 0, w - 1, h - 1, P)
    return c.im


# ---------------------------------------------------------------------------
def main():
    b = C.Base()
    os.makedirs(C.EXP_SPRITE_DIR, exist_ok=True)
    for fn in os.listdir(C.EXP_SPRITE_DIR):
        os.remove(os.path.join(C.EXP_SPRITE_DIR, fn))
    os.makedirs(C.DOCS_IMG, exist_ok=True)
    smap = {}
    cache = {}

    def disc(base):
        if base not in cache:
            cache[base] = b.discover(base)
        return cache[base]

    def save(res, atlas, painted, referenced, draw_fn, meta):
        ent = {"atlas_orig": atlas, "sprites": {}, "referenced": sorted(referenced), **meta}
        for pid, (role, nm, w, h) in painted.items():
            im = draw_fn(pid, role, nm, w, h)
            assert im.size == (w, h), (res, pid, im.size, (w, h))
            fn = f"{res.replace('/', '_')}_{pid}.png"
            im.save(os.path.join(C.EXP_SPRITE_DIR, fn))
            ent["sprites"][str(pid)] = fn
            ent.setdefault("roles", {})[str(pid)] = role
        smap[res] = ent

    for (suf, base, title, desc, arch, pal, aud, cost, day, mul_) in C.W:
        atlas, painted, ref = disc(base)
        P = palette(pal)
        save("items/exp_" + suf, atlas, painted, ref,
             lambda pid, role, nm, w, h: gun_part(role, nm, w, h, arch, P),
             {"title": title, "kind": "weapon"})

    for (suf, base, title, desc, shape, pal, cost, day, mul_) in C.M:
        atlas, painted, ref = disc(base)
        P = palette(pal)
        _, _, imgs = b.atlas_info(atlas)
        save("items/exp_" + suf, atlas, painted, ref,
             lambda pid, role, nm, w, h: orient_like(melee(shape, role, w, h, P), imgs.get(pid)),
             {"title": title, "kind": "melee"})

    for (suf, base, title, desc, pal, cost, day, pw) in C.T:
        atlas, painted, ref = disc(base)
        P = palette(pal)
        save("items/exp_" + suf, atlas, painted, ref,
             lambda pid, role, nm, w, h: tool(base, suf, role, nm, w, h, P),
             {"title": title, "kind": "tool"})

    with open(os.path.join(C.EXP_SPRITE_DIR, "sprite_map.json"), "w", encoding="utf-8") as f:
        json.dump(smap, f, indent=1)
    n_png = sum(len(v["sprites"]) for v in smap.values())
    print(f"OK drew {n_png} sprites for {len(smap)} items -> {C.EXP_SPRITE_DIR}")

    build_showcases(smap)


def font(sz):
    for p in ("C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def compose(res, ent, z=2):
    """Lay out an item's parts: biggest piece first, smaller parts to the right."""
    parts = []
    for pid, fn in ent["sprites"].items():
        im = Image.open(os.path.join(C.EXP_SPRITE_DIR, fn)).convert("RGBA")
        role = ent.get("roles", {}).get(pid, "")
        if role == "Icon" and len(ent["sprites"]) > 1 and ent["kind"] == "weapon":
            continue
        parts.append(im)
    parts.sort(key=lambda im: -im.width * im.height)
    return layout(parts, z)


def layout(parts, z):
    parts = [p.resize((p.width * z, p.height * z), Image.NEAREST) for p in parts]
    wsum = sum(p.width for p in parts) + 8 * (len(parts) - 1)
    hmax = max(p.height for p in parts)
    out = Image.new("RGBA", (wsum, hmax), (0, 0, 0, 0))
    x = 0
    for p in parts:
        out.alpha_composite(p, (x, (hmax - p.height) // 2))
        x += p.width + 8
    return out


TAC_PARTS = [
    ("MK-9 Viper Carbine", ["tacvortex_body", "tacvortex_mag"]),
    ("Riot-X12 Flak Cannon", ["tacbreach_body", "tacbreach_pump"]),
    ("Vulcan-7 SAW", ["tacaegis_body", "tacaegis_mag"]),
    ("Helios-50 Railgun", ["tacrail_body", "tacrail_mag"]),
    ("Spectre-9K PDW", ["tacspectre_body", "tacspectre_mag"]),
    ("Wraith-44 Vector", ["tacwraith_body", "tacwraith_mag"]),
    ("Titan-108 AMR", ["tactitan_body", "tactitan_mag"]),
    ("Phantom-VSS Blackout", ["tacphantom_body", "tacphantom_mag"]),
    ("Nova-12 Drum Auto", ["tacnova_body", "tacnova_mag"]),
    ("Hyperion-X Pulse", ["tachyperion_body", "tachyperion_mag"]),
]


def sheet(title, sub, tiles, cols, path, tile_w, z_note):
    f_t, f_l, f_s = font(26), font(14), font(13)
    pad = 18
    rows = []
    for i in range(0, len(tiles), cols):
        rows.append(tiles[i:i + cols])
    row_h = [max(t[1].height for t in r) + 34 for r in rows]
    W_ = pad * 2 + cols * tile_w
    H_ = 90 + sum(row_h) + pad
    img = Image.new("RGBA", (W_, H_), (24, 28, 36, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W_, 70], fill=(32, 38, 50, 255))
    d.text((pad, 14), title, font=f_t, fill=(236, 240, 246, 255))
    d.text((pad, 46), sub, font=f_s, fill=(140, 200, 170, 255))
    y = 86
    for r, rh in zip(rows, row_h):
        for j, (label, im, tag) in enumerate(r):
            x = pad + j * tile_w
            d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + rh - 6], radius=6, fill=(32, 37, 48, 255))
            d.text((x + 10, y + 4), label, font=f_l, fill=(230, 234, 240, 255))
            if tag:
                d.text((x + tile_w - 14 - d.textlength(tag, font=f_s), y + 5), tag, font=f_s, fill=(120, 140, 160, 255))
            img.alpha_composite(im, (x + 10, y + 24))
        y += rh
    img.convert("RGB").save(path, optimize=True)
    print(f"OK showcase {path} ({W_}x{H_})")


def build_showcases(smap):
    tiles = []
    for label, names in TAC_PARTS:
        parts = [Image.open(os.path.join(C.SPRITE_DIR, n + ".png")).convert("RGBA") for n in names]
        tiles.append((label, layout(parts, 2), "TAC"))
    for e in C.W:
        res = "items/exp_" + e[0]
        tiles.append((e[2], compose(res, smap[res]), e[4]))
    tile_w = max(t[1].width for t in tiles) + 30
    tile_w = max(tile_w, 330)
    sheet("Custom weapons (65)", "10 Tactical Arsenal Pack + 55 expansion guns, in-game 2x pixel density",
          tiles, 4, os.path.join(C.DOCS_IMG, "weapons_showcase.png"), tile_w, 2)

    tiles = []
    for e in C.M:
        res = "items/exp_" + e[0]
        im = compose(res, smap[res])
        if im.height > 180:
            im = im.resize((im.width * 180 // im.height, 180), Image.NEAREST) if im.height > 260 else im
        tiles.append((e[2], im, "melee"))
    for e in C.T:
        res = "items/exp_" + e[0]
        tiles.append((e[2], compose(res, smap[res]), "tool"))
    tile_w = max(max(t[1].width for t in tiles) + 30, 250)
    sheet("Melee (23) and tools (20)", "No walls, no turrets. Every sprite drawn for this mod.",
          tiles, 6, os.path.join(C.DOCS_IMG, "melee_tools_showcase.png"), tile_w, 2)


if __name__ == "__main__":
    main()

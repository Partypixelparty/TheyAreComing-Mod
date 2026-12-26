# -*- coding: utf-8 -*-
"""Draw crisp 2x HD borderless mil-spec pixel art for the entire +100% expansion:
  - 55 expansion weapons (matching the 10 TAC weapons' exact grid, shading & silhouette quality)
  - 23 melee weapons
  - 20 tools
  - 14 combat suits (full 2x HD PlayerBody ragdoll parts + icons)
  - 8 pets (PlayerBody + Tools + DogClaf parts)
  - 11 DogClaf-equipped zombies (custom 2x HD armor/helmets/shields/dog parts)

All sprites are rendered on a strict binary-alpha (0 or 255) 2x pixel grid with
4-tone directional mil-spec shading, deep charcoal recesses, and zero anti-aliasing
or white fringe artifacts.

Outputs:
  mod_build/custom_sprites/exp/*.png
  mod_build/custom_sprites/exp/sprite_map.json
  docs/images/weapons_showcase.png
  docs/images/melee_tools_showcase.png
  docs/images/suits_pets_showcase.png
"""
import hashlib
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import expansion_common as C  # noqa: E402


# ---------------------------------------------------------------------------
# Colour & mil-spec palette helpers
# ---------------------------------------------------------------------------
def clamp8(v):
    return max(0, min(255, int(round(v))))


def mul(c, f, cap=242):
    return (min(cap, clamp8(c[0] * f)), min(cap, clamp8(c[1] * f)), min(cap, clamp8(c[2] * f)), 255)


def mix(a, b, t, cap=244):
    return (
        min(cap, clamp8(a[0] * (1 - t) + b[0] * t)),
        min(cap, clamp8(a[1] * (1 - t) + b[1] * t)),
        min(cap, clamp8(a[2] * (1 - t) + b[2] * t)),
        255,
    )


def palette(name):
    body, acc, metal = C.PAL[name]
    return {
        "sp":     mul(body, 1.42),
        "hi":     mul(body, 1.24),
        "mid":    mul(body, 0.98),
        "sh":     mul(body, 0.68),
        "dk":     mul(body, 0.42),
        "deep":   (28, 32, 38, 255),
        "mhi":    mul(metal, 1.32),
        "m":      mul(metal, 0.98),
        "msh":    mul(metal, 0.66),
        "mdk":    mul(metal, 0.40),
        "acc":    mul(acc, 1.0),
        "ahi":    mix(acc, (255, 250, 225), 0.35),
        "ash":    mul(acc, 0.64),
        "woodhi": (154, 102, 62, 255),
        "wood":   (118, 74, 44, 255),
        "woodsh": (78, 46, 26, 255),
        "brass":  (234, 194, 88, 255),
        "brsh":   (166, 126, 46, 255),
        "skinhi": (218, 174, 138, 255),
        "skin":   (194, 148, 114, 255),
        "skinsh": (146, 104, 76, 255),
        "lens":   (174, 224, 240, 255),
    }


def seed_hash(s: str) -> int:
    return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)


class Cv:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def r(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        for y in range(max(0, min(y0, y1)), min(self.h, max(y0, y1) + 1)):
            for x in range(max(0, min(x0, x1)), min(self.w, max(x0, x1) + 1)):
                self.px[x, y] = c

    def sr(self, x0, y0, x1, y1, hi, mid, sh, dk=None):
        """Mil-spec shaded box: bright top edge, rich midtone, shadow bottom, optional recess."""
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        if x1 < x0 or y1 < y0:
            return
        self.r(x0, y0, x1, y1, mid)
        self.r(x0, y0, x1, y0, hi)
        if y1 > y0:
            self.r(x0, y1, x1, y1, sh)
        if dk is not None and y1 - y0 >= 3:
            self.r(x0, y1 - 1, x1, y1 - 1, sh)
            self.r(x0, y1, x1, y1, dk)

    def line(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            t = i / max(1, n - 1)
            self.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c)

    def ellipse(self, x0, y0, x1, y1, c):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = max(0.5, (x1 - x0) / 2.0), max(0.5, (y1 - y0) / 2.0)
        for y in range(max(0, int(y0)), min(self.h, int(y1) + 1)):
            for x in range(max(0, int(x0)), min(self.w, int(x1) + 1)):
                if ((x - cx) / (rx + 0.35)) ** 2 + ((y - cy) / (ry + 0.35)) ** 2 <= 1.0:
                    self.px[x, y] = c

    def shade_ball(self, x0, y0, x1, y1, P, hi="hi", mid="mid", sh="sh", dk="dk"):
        self.ellipse(x0, y0, x1, y1, P[dk])
        self.ellipse(x0, y0, x1 - max(1, (x1 - x0) * 0.14), y1 - max(1, (y1 - y0) * 0.14), P[sh])
        self.ellipse(x0, y0, x1 - max(1, (x1 - x0) * 0.26), y1 - max(1, (y1 - y0) * 0.26), P[mid])
        hx = x0 + (x1 - x0) * 0.28
        hy = y0 + (y1 - y0) * 0.26
        self.p(hx, hy, P[hi])
        if x1 - x0 >= 6:
            self.p(hx + 1, hy, P[hi])
            self.p(hx, hy + 1, P[hi])


# ---------------------------------------------------------------------------
# Reference-mask helper (gives exact active bbox + silhouette contour at 2x)
# NEVER copies vanilla pixels — only extracts structural geometry so hand grips,
# pivots, barrels and ragdoll limbs align 100% cleanly in Unity!
# ---------------------------------------------------------------------------
def ref_mask(ref_img, w, h):
    if ref_img is None:
        m = np.ones((h, w), dtype=bool)
        return m, (0, 0, w - 1, h - 1), None
    up = ref_img.resize((w, h), Image.NEAREST)
    arr = np.array(up)
    m = arr[..., 3] >= 128
    if not m.any():
        m = np.ones((h, w), dtype=bool)
    ys, xs = np.where(m)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
    return m, bbox, lum


def shade_from_mask(mask, w, h, P, style="armor", detail_seed=0, lum=None, role_hint=""):
    """Build a brand-new 2x HD mil-spec shaded pixel sprite inside a structural mask,
    with directional lighting, recessed seams, bevel highlights, and bespoke markings."""
    out = np.zeros((h, w, 4), dtype=np.uint8)
    if not mask.any():
        return Image.fromarray(out, "RGBA")

    ys, xs = np.where(mask)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    bw, bh = max(1, x1 - x0 + 1), max(1, y1 - y0 + 1)

    # Distance to top / bottom / left / right silhouette edges for crisp 4-tone mil-spec shading
    up_open = np.zeros_like(mask)
    up_open[0, :] = mask[0, :]
    up_open[1:, :] = mask[1:, :] & ~mask[:-1, :]

    dn_open = np.zeros_like(mask)
    dn_open[-1, :] = mask[-1, :]
    dn_open[:-1, :] = mask[:-1, :] & ~mask[1:, :]

    lf_open = np.zeros_like(mask)
    lf_open[:, 0] = mask[:, 0]
    lf_open[:, 1:] = mask[:, 1:] & ~mask[:, :-1]

    rt_open = np.zeros_like(mask)
    rt_open[:, -1] = mask[:, -1]
    rt_open[:, :-1] = mask[:, :-1] & ~mask[:, 1:]

    # Second-row bevels
    dn2 = np.zeros_like(mask)
    dn2[:-1, :] = mask[:-1, :] & dn_open[1:, :]

    # Base directional fill
    for y in range(y0, y1 + 1):
        ny = (y - y0) / max(1, bh - 1)
        for x in range(x0, x1 + 1):
            if not mask[y, x]:
                continue
            nx = (x - x0) / max(1, bw - 1)
            # Determine tone purely from silhouette geometry + subtle depth
            if dn_open[y, x] or rt_open[y, x]:
                col = P["dk"] if ny > 0.45 else P["sh"]
            elif up_open[y, x]:
                col = P["hi"]
            elif lf_open[y, x]:
                col = P["hi"] if ny < 0.65 else P["mid"]
            elif dn2[y, x]:
                col = P["sh"]
            else:
                # Internal vertical gradient + subtle structural modulation
                if ny < 0.25:
                    col = P["hi"] if (y - y0) <= 1 else P["mid"]
                elif ny > 0.78:
                    col = P["sh"]
                else:
                    col = P["mid"]
            out[y, x] = col

    im = Image.fromarray(out, "RGBA").copy()
    px = im.load()
    rn = role_hint.lower()

    if style == "weapon":
        # Re-sculpt weapon surface with authentic mil-spec zones:
        #   - Receiver body, steel barrel/muzzle, dark grip/buttpad, vents, optic, accent trim
        # Identify main horizontal spine (row with most opaque pixels)
        row_counts = mask.sum(axis=1)
        spine_y = int(np.argmax(row_counts))
        # Find barrel region (thinner right section) and grip region (lower section)
        col_heights = mask.sum(axis=0)
        max_ch = max(1, int(col_heights.max()))
        muzzle_x = x1 - max(2, bw // 10)
        barrel_start = x0 + int(bw * 0.62)
        stock_end = x0 + int(bw * 0.22)
        grip_y = spine_y + max(2, bh // 5)

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not mask[y, x]:
                    continue
                nx = (x - x0) / max(1, bw - 1)
                # Butt pad on far left
                if bw >= 24 and x <= x0 + 1 and y >= spine_y - 2:
                    px[x, y] = P["deep"]
                # Barrel & muzzle metal zone on far right
                elif bw >= 22 and x >= barrel_start and col_heights[x] <= max(4, max_ch * 0.55):
                    if x >= muzzle_x:
                        # Muzzle brake / compensator bands
                        px[x, y] = P["mdk"] if (x - muzzle_x) % 2 == 0 else P["m"]
                        if up_open[y, x]:
                            px[x, y] = P["mhi"]
                    else:
                        px[x, y] = P["mhi"] if up_open[y, x] else (P["mdk"] if dn_open[y, x] else P["m"])
                # Lower grip / trigger area -> darker polymer/charcoal
                elif y >= grip_y and 0.16 < nx < 0.72:
                    px[x, y] = P["deep"] if dn_open[y, x] or rt_open[y, x] else P["dk"]
                    if lf_open[y, x]:
                        px[x, y] = P["sh"]
                # Upper optic/sight zone (pixels clearly above main receiver)
                elif bh >= 10 and y <= spine_y - max(3, bh // 4) and 0.18 < nx < 0.78:
                    px[x, y] = P["mhi"] if up_open[y, x] else (P["deep"] if dn_open[y, x] else P["mdk"])

        # Add crisp mil-spec details inside opaque regions:
        # 1. Ejection port / bolt recess
        ep_x0 = x0 + int(bw * 0.44)
        ep_x1 = min(x1 - 2, ep_x0 + max(3, bw // 10))
        if bw >= 20 and bh >= 8:
            for x in range(ep_x0, ep_x1 + 1):
                if 0 <= spine_y < h and mask[spine_y, x]:
                    px[x, spine_y] = P["mhi"] if x == ep_x0 else P["msh"]
                if 0 <= spine_y + 1 < h and mask[spine_y + 1, x]:
                    px[x, spine_y + 1] = P["deep"]

        # 2. Handguard cooling slots (1x2 dark vents spaced every 3-4 px)
        if bw >= 30 and bh >= 8:
            hv0 = x0 + int(bw * 0.58)
            hv1 = x0 + int(bw * 0.80)
            step = 4 if (detail_seed % 2 == 0) else 3
            for x in range(hv0, hv1, step):
                if 0 <= spine_y < h and mask[spine_y, x] and not up_open[spine_y, x] and not dn_open[spine_y, x]:
                    px[x, spine_y] = P["deep"]
                    if spine_y + 1 < h and mask[spine_y + 1, x] and not dn_open[spine_y + 1, x]:
                        px[x, spine_y + 1] = P["dk"]

        # 3. Signature accent stripe / sight dot / tactical marking
        if bw >= 14:
            # Receiver accent emblem
            ax0 = x0 + int(bw * (0.34 if detail_seed % 3 else 0.28))
            ax1 = min(x1 - 2, ax0 + max(2, bw // 14))
            ay = max(y0 + 1, spine_y - 1)
            for x in range(ax0, ax1 + 1):
                if 0 <= ay < h and mask[ay, x]:
                    px[x, ay] = P["acc"]
                if 0 <= ay + 1 < h and mask[ay + 1, x] and bh >= 10:
                    px[x, ay + 1] = P["ash"]
            # Front sight / muzzle accent tick
            fsx = min(x1, x1 - 1)
            for y in range(y0, min(y1 + 1, spine_y + 1)):
                if mask[y, fsx]:
                    px[fsx, y] = P["ahi"]
                    break
            # Optic lens highlight if upper optic pixels exist
            if bh >= 12:
                opt_ys = [y for y in range(y0, max(y0 + 1, spine_y - 2)) if mask[y, x0 + int(bw * 0.42)]]
                if opt_ys:
                    oy = opt_ys[len(opt_ys) // 2]
                    ox = x0 + int(bw * 0.42)
                    if mask[oy, ox]:
                        px[ox, oy] = P["acc"]
                        if ox + 1 < w and mask[oy, ox + 1]:
                            px[ox + 1, oy] = P["ahi"]

        # 4. Panel seam line along lower receiver
        if bw >= 24 and bh >= 10:
            sy = min(y1 - 1, spine_y + 2)
            for x in range(stock_end, min(x1 - 2, barrel_start)):
                if mask[sy, x] and not dn_open[sy, x]:
                    px[x, sy] = P["sh"] if (x % 5 != 0) else P["dk"]

        # 5. Wood furniture variant for walnut/rust/forest classic rifles & shotguns
        if "wood" in role_hint:
            for y in range(y0, y1 + 1):
                for x in range(x0, min(x1 + 1, stock_end + 3)):
                    if mask[y, x] and x > x0 + 1:
                        px[x, y] = P["woodhi"] if up_open[y, x] else (P["woodsh"] if dn_open[y, x] or (y % 3 == 0) else P["wood"])

    elif style == "suit":
        # Bespoke 2x HD armor/clothing parts per ragdoll body part
        if "head" in rn:
            # Helmet / visor / face mask
            face_y0 = y0 + int(bh * 0.36)
            face_y1 = y0 + int(bh * 0.68)
            visor_x0 = x0 + int(bw * 0.44)
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if not mask[y, x]:
                        continue
                    if y < face_y0:
                        # Helmet crown with specular ridge
                        px[x, y] = P["mhi"] if up_open[y, x] else (P["mid"] if y < face_y0 - 1 else P["dk"])
                    elif face_y0 <= y <= face_y1 and x >= visor_x0:
                        # Tactical visor / goggles
                        px[x, y] = P["ahi"] if (y == face_y0 and x < x1 - 1) else (P["acc"] if y < face_y1 else P["ash"])
                    elif y > face_y1:
                        # Chin guard / respirator
                        px[x, y] = P["mdk"] if (x % 2 == 0) else P["msh"]
            # Helmet side badge
            bx = x0 + max(1, int(bw * 0.22))
            by = y0 + max(1, int(bh * 0.22))
            if mask[by, bx]:
                px[bx, by] = P["acc"]
        elif "chest" in rn or "over" in rn or "square" in rn:
            # Tactical plate carrier / vest / armor plates + pouches + stripes
            for y in range(y0 + 2, y1 - 1):
                ny = (y - y0) / max(1, bh - 1)
                for x in range(x0 + 1, x1):
                    if not mask[y, x]:
                        continue
                    # Horizontal plate carrier seams & MOLLE ribs
                    if abs(ny - 0.26) < 0.06 or abs(ny - 0.62) < 0.06:
                        px[x, y] = P["dk"]
                    elif abs(ny - 0.34) < 0.06 and (x - x0) >= bw // 4 and (x - x0) <= 3 * bw // 4:
                        # Chest accent stripe / insignia
                        px[x, y] = P["acc"] if (y % 2 == 0) else P["ash"]
                    elif ny > 0.68 and (x - x0) % 4 != 0:
                        # Magazine pouches along lower torso
                        px[x, y] = P["msh"] if ny > 0.82 else P["m"]
            # Shoulder pauldrons at top corners
            for y in range(y0, min(y1 + 1, y0 + max(3, bh // 5))):
                for x in range(x0, x1 + 1):
                    if mask[y, x] and (x <= x0 + bw // 4 or x >= x1 - bw // 4):
                        px[x, y] = P["mhi"] if up_open[y, x] else P["m"]
        elif "hip" in rn:
            # Tactical belt + metallic buckle + side pouches
            belt_y0 = y0 + max(0, bh // 5)
            belt_y1 = min(y1, belt_y0 + max(2, bh // 3))
            cx = (x0 + x1) // 2
            for y in range(belt_y0, belt_y1 + 1):
                for x in range(x0, x1 + 1):
                    if not mask[y, x]:
                        continue
                    if abs(x - cx) <= max(1, bw // 7):
                        px[x, y] = P["ahi"] if y == belt_y0 else P["acc"]
                    else:
                        px[x, y] = P["deep"] if y == belt_y1 else P["mdk"]
        elif "foot" in rn:
            # Reinforced steel-toe combat boot
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if not mask[y, x]:
                        continue
                    if y >= y1 - max(1, bh // 4):
                        px[x, y] = P["deep"]  # boot sole
                    elif x >= x1 - max(2, bw // 3):
                        px[x, y] = P["mhi"] if up_open[y, x] else P["m"]  # steel toe cap
                    else:
                        px[x, y] = P["dk"] if dn_open[y, x] else P["sh"]
        elif "hand" in rn:
            # Tactical armored glove
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if not mask[y, x]:
                        continue
                    px[x, y] = P["m"] if up_open[y, x] else (P["deep"] if dn_open[y, x] else P["dk"])
            if mask[y0, (x0 + x1) // 2]:
                px[(x0 + x1) // 2, y0] = P["acc"]
        else:
            # Arms, Forearms, Thighs, Calves -> sleeve/pants with knee/elbow armor pad & accent strap
            pad_y0 = y0 + int(bh * 0.36)
            pad_y1 = y0 + int(bh * 0.58)
            for y in range(pad_y0, min(y1 + 1, pad_y1 + 1)):
                for x in range(x0, x1 + 1):
                    if not mask[y, x]:
                        continue
                    if y == pad_y0:
                        px[x, y] = P["mhi"]
                    elif y == pad_y1:
                        px[x, y] = P["mdk"]
                    elif x >= x0 + bw // 3:
                        px[x, y] = P["m"]
            # Trim band near cuff
            by = min(y1 - 1, y0 + int(bh * 0.78))
            for x in range(x0, x1 + 1):
                if mask[by, x]:
                    px[x, by] = P["acc"] if (x - x0) % 2 == 0 else P["ash"]

    elif style == "pet":
        # Natural fur / feathers / mech plating with distinct eyes, collar, stripes
        if "head" in rn:
            # Eye + ear / snout shading
            ex = x0 + int(bw * 0.68)
            ey = y0 + int(bh * 0.34)
            for dy in (0, 1):
                for dx in (0, 1):
                    if 0 <= ey + dy < h and 0 <= ex + dx < w and mask[ey + dy, ex + dx]:
                        px[ex + dx, ey + dy] = P["ahi"] if (dx == 0 and dy == 0) else P["acc"]
            # Nose / beak tip
            nx_p = x1 - 1
            ny_p = y0 + int(bh * 0.56)
            for dy in (0, 1):
                if 0 <= ny_p + dy < h and mask[ny_p + dy, nx_p]:
                    px[nx_p, ny_p + dy] = P["deep"]
        elif "chest" in rn or "body" in rn:
            # Fur stripes / tiger bars / tactical harness collar
            for y in range(y0, y1 + 1):
                ny = (y - y0) / max(1, bh - 1)
                for x in range(x0, x1 + 1):
                    if not mask[y, x]:
                        continue
                    if "tiger" in rn or "sabre" in rn:
                        # Crisp tiger stripes
                        if ((x - x0) + (y - y0) // 2) % 7 in (0, 1) and ny < 0.72:
                            px[x, y] = P["deep"]
                    elif "dog" in rn or "rex" in rn:
                        # Tactical dog vest + collar
                        if 0.25 < (x - x0) / max(1, bw - 1) < 0.65 and ny < 0.7:
                            px[x, y] = P["msh"] if ny > 0.5 else P["m"]
                        if abs((x - x0) / max(1, bw - 1) - 0.72) < 0.08:
                            px[x, y] = P["acc"]
                    elif "bear" in rn or "grizzly" in rn:
                        # Shaggy fur tufts + shoulder ridge
                        if ny < 0.28 and (x + y) % 3 == 0:
                            px[x, y] = P["hi"]
                        elif ny > 0.68:
                            px[x, y] = P["dk"]
                    elif "drone" in rn or "wing" in rn or "penny" in rn:
                        # High-tech mech panels & glowing status strip
                        if (x - x0) % 6 == 0:
                            px[x, y] = P["dk"]
                        elif abs(ny - 0.45) < 0.12:
                            px[x, y] = P["acc"]
                    elif "chicken" in rn or "nugget" in rn:
                        # Golden plumage layers & comb
                        if ny < 0.22:
                            px[x, y] = (214, 52, 46, 255)  # crimson crest/comb
                        elif (y - y0) % 4 == 0:
                            px[x, y] = P["hi"]
        else:
            # Paws / legs / tail / wings -> subtle banding + darker paws
            for y in range(y0, y1 + 1):
                ny = (y - y0) / max(1, bh - 1)
                for x in range(x0, x1 + 1):
                    if not mask[y, x]:
                        continue
                    if ny > 0.80:
                        px[x, y] = P["dk"]
                    elif ("wing" in rn or "drone" in rn) and abs(ny - 0.5) < 0.25 and (x - x0) % 4 == 0:
                        px[x, y] = P["acc"]
                    elif ("tiger" in rn or "sabre" in rn) and (y - y0) % 5 == 0:
                        px[x, y] = P["deep"]

    elif style == "zombie":
        # Battle-scarred undead armor / dog / shield / helmet plates with hazard/blood/glow accents
        for y in range(y0, y1 + 1):
            ny = (y - y0) / max(1, bh - 1)
            for x in range(x0, x1 + 1):
                if not mask[y, x]:
                    continue
                if "shield" in rn:
                    # Heavy riot shield with viewport & hazard diagonal stripe
                    if 0.18 < ny < 0.34 and 0.22 < (x - x0) / max(1, bw - 1) < 0.78:
                        px[x, y] = P["acc"] if y % 2 == 0 else P["ash"]
                    elif abs(ny - 0.62) < 0.06:
                        px[x, y] = P["mhi"]
                elif "head" in rn or "helmet" in rn or "mask" in rn:
                    if 0.35 < ny < 0.60 and x >= x0 + int(bw * 0.55):
                        px[x, y] = P["ahi"] if y % 2 == 0 else P["acc"]  # glowing visor/eyes
                elif "dog" in rn:
                    if (x + y * 2) % 9 == 0:
                        px[x, y] = P["sh"]
                    if "head" in rn and 0.3 < ny < 0.5 and x >= x1 - 3:
                        px[x, y] = P["acc"]
                else:
                    # Armored plates + weathered grime scratches
                    if abs(ny - 0.48) < 0.08 and (x - x0) % 3 != 0:
                        px[x, y] = P["acc"]
                    elif (x * 7 + y * 13 + detail_seed) % 19 == 0:
                        px[x, y] = P["deep"]

    return im


# ---------------------------------------------------------------------------
# Dedicated bespoke 2x HD weapon part drawers (exact bbox + crisp silhouettes)
# ---------------------------------------------------------------------------
def draw_gun_body_bespoke(w, h, arch, suf, P, ref_img):
    """Draw a brand-new 2x HD mil-spec weapon body aligned to the base weapon's exact silhouette."""
    mask, (x0, y0, x1, y1), lum = ref_mask(ref_img, w, h)
    # Sculpt subtle per-weapon silhouette modifications on the 2x mask BEFORE shading
    # (so every expansion weapon has a genuinely unique profile while keeping exact hand/muzzle alignment!)
    m = mask.copy()
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    row_counts = m.sum(axis=1)
    spine_y = int(np.argmax(row_counts))
    shash = seed_hash(suf)

    # Silhouette sculpture tweaks (always inside canvas bounds, never breaking hand grip!)
    if arch in ("rifle", "sniper") and bh >= 12 and bw >= 32:
        # Carve crisp skeleton/thumbhole cutout in stock if solid enough
        sx0 = x0 + 3
        sx1 = x0 + max(5, int(bw * 0.16))
        sy0 = spine_y + 1
        sy1 = min(h - 2, spine_y + max(2, bh // 5))
        if sx1 > sx0 + 1 and sy1 > sy0 and m[sy0:sy1 + 1, sx0:sx1 + 1].all() and (shash % 2 == 0):
            m[sy0:sy1, sx0:sx1] = False
        # Add low-profile reflex / tactical optic rail bump if top margin has room
        if y0 >= 2:
            ox0 = x0 + int(bw * 0.34)
            ox1 = x0 + int(bw * (0.54 if arch == "sniper" else 0.46))
            oy = max(0, y0 - 2)
            m[oy:y0 + 1, ox0:ox1] = True
    elif arch == "smg" and bw >= 24 and bh >= 10:
        # Add compact front rail / muzzle lug
        if y0 >= 1:
            ox0 = x0 + int(bw * 0.35)
            ox1 = x0 + int(bw * 0.48)
            m[y0 - 1:y0 + 1, ox0:ox1] = True
    elif arch == "shotgun" and bw >= 28:
        # Vent rib notches along top barrel edge
        for x in range(x0 + int(bw * 0.52), x1 - 3, 4):
            if y0 > 0 and m[spine_y - 1, x]:
                m[max(0, spine_y - 2), x] = True

    role_hint = "wood" if suf in ("pioneer", "huntsman", "liberator", "gamekeeper", "chicagodrum", "warden45", "harrowbar", "thumper40", "sledge") else ""
    im = shade_from_mask(m, w, h, P, style="weapon", detail_seed=shash, lum=lum, role_hint=role_hint)
    return im


def draw_gun_part(role, nm, w, h, arch, suf, P, ref_img):
    n = nm.lower()
    mask, (x0, y0, x1, y1), lum = ref_mask(ref_img, w, h)
    c = Cv(w, h)

    # --- Bow parts ---
    if "arrow" in n:
        cy = (y0 + y1) // 2
        c.r(x0, cy, x1 - 4, cy, P["woodhi"])
        if cy + 1 <= y1:
            c.r(x0, cy + 1, x1 - 4, cy + 1, P["woodsh"])
        # Broadhead tip
        c.r(x1 - 5, max(0, cy - 1), x1 - 1, min(h - 1, cy + 1), P["m"])
        c.r(x1 - 4, max(0, cy - 1), x1 - 1, max(0, cy - 1), P["mhi"])
        c.p(x1, cy, P["mhi"])
        # Fletching vanes
        c.r(x0, max(0, cy - 2), x0 + 5, max(0, cy - 1), P["acc"])
        c.r(x0, min(h - 1, cy + 1), x0 + 5, min(h - 1, cy + 2), P["ash"])
        c.r(x0 + 1, cy, x0 + 5, cy, P["deep"])
        return c.im

    if "string" in n:
        c.r(x0, y0, x1, y0, P["ahi"])
        if y1 > y0:
            c.r(x0, y1, x1, y1, P["msh"])
        return c.im

    if n.endswith("-top") or n.endswith("-bottom") or n.endswith("-main") or arch == "bow":
        role_hint = "wood" if suf == "hunterrecurve" else ""
        return shade_from_mask(mask, w, h, P, style="weapon", detail_seed=seed_hash(suf + n), role_hint=role_hint)

    # --- RPG-7 Rocket warhead ---
    if "rpg7" in n and "magazine" in n:
        cy = (y0 + y1) // 2
        # Tail stabilizer + shaft
        c.sr(x0, max(0, cy - 2), x0 + 4, min(h - 1, cy + 2), P["mhi"], P["msh"], P["mdk"])
        c.sr(x0 + 4, max(0, cy - 1), x0 + int((x1 - x0) * 0.48), min(h - 1, cy + 1), P["mhi"], P["m"], P["msh"])
        # Sculpted copper/accent shaped-charge warhead cone
        wx0 = x0 + int((x1 - x0) * 0.46)
        wx_mid = x0 + int((x1 - x0) * 0.72)
        for x in range(wx0, x1 + 1):
            if x <= wx_mid:
                t = (x - wx0) / max(1, wx_mid - wx0)
                hh = max(1, int(round(1 + t * (h / 2.0 - 1.5))))
            else:
                t = (x - wx_mid) / max(1, x1 - wx_mid)
                hh = max(0, int(round((1 - t) * (h / 2.0 - 1.0))))
            c.r(x, max(0, cy - hh), x, min(h - 1, cy + hh), P["mid"])
            c.p(x, max(0, cy - hh), P["hi"])
            c.p(x, min(h - 1, cy + hh), P["dk"])
        c.r(wx_mid - 1, max(0, cy - 2), wx_mid, min(h - 1, cy + 2), P["acc"])
        c.p(x1, cy, P["mhi"])
        return c.im

    # --- 40mm Grenade round ---
    if "m32bullet" in n:
        c.sr(x0, y0, max(x0, x1 - 3), y1, P["brass"], P["brass"], P["brsh"])
        c.sr(max(x0, x1 - 2), y0, x1, y1, P["ahi"], P["acc"], P["ash"])
        return c.im

    # --- Magazines & Drums (crisp TAC-style: brass top cartridge, ribs, accent stripe, baseplate) ---
    if "magazine" in n or "drum" in n:
        bw, bh = x1 - x0 + 1, y1 - y0 + 1
        im = shade_from_mask(mask, w, h, P, style="armor", detail_seed=seed_hash(suf))
        px = im.load()
        if bh >= bw:
            # Brass cartridge rim at top
            for x in range(x0, x1 + 1):
                if mask[y0, x]:
                    px[x, y0] = P["brass"] if x < x1 else P["brsh"]
            # Floorplate at bottom
            for y in range(max(y0, y1 - 1), y1 + 1):
                for x in range(x0, x1 + 1):
                    if mask[y, x]:
                        px[x, y] = P["deep"] if y == y1 else P["mdk"]
            # Accent stripe & witness holes
            if bh >= 8 and bw >= 4:
                sy = y0 + bh // 3
                for x in range(x0 + 1, x1):
                    if mask[sy, x]:
                        px[x, sy] = P["acc"]
                    if sy + 1 < y1 and mask[sy + 1, x]:
                        px[x, sy + 1] = P["ash"]
            for y in range(y0 + 3, y1 - 2, 3):
                for x in range(x0 + 1, x1):
                    if mask[y, x]:
                        px[x, y] = P["dk"]
        else:
            for y in range(y0, y1 + 1):
                if mask[y, x0]:
                    px[x0, y] = P["brass"]
            for x in range(x0 + 3, x1 - 2, 3):
                for y in range(y0 + 1, y1):
                    if mask[y, x]:
                        px[x, y] = P["dk"]
            if bw >= 8 and bh >= 4:
                cy = (y0 + y1) // 2
                for x in range(x0 + 2, x1 - 2):
                    if mask[cy, x]:
                        px[x, cy] = P["acc"]
        return im

    # --- Slim barrels, top rails, charging handles, pumps, dust covers ---
    if any(k in n for k in ("top", "barrel", "mg42b", "cock", "clock", "pump", "cover", "head", "citori2")):
        im = shade_from_mask(mask, w, h, P, style="weapon", detail_seed=seed_hash(suf + n))
        px = im.load()
        bw, bh = x1 - x0 + 1, y1 - y0 + 1
        # Add clean machined serrations / grip ribs inside active bbox only
        if ("cock" in n or "clock" in n or "pump" in n) and bw >= 8:
            for x in range(x0 + 2, x1 - 1, 3):
                for y in range(y0, y1 + 1):
                    if mask[y, x]:
                        px[x, y] = P["dk"] if y > y0 else P["mhi"]
            if mask[y0, x0 + 1]:
                px[x0 + 1, y0] = P["acc"]
        return im

    # --- Main weapon bodies (bespoke silhouette-aligned 2x HD) ---
    return draw_gun_body_bespoke(w, h, arch, suf, P, ref_img)


# ---------------------------------------------------------------------------
# Dedicated bespoke 2x HD melee drawers (sharp blades, crisp bevels, exact bbox)
# ---------------------------------------------------------------------------
def draw_melee(shape, role, suf, w, h, P, ref_img):
    mask, (x0, y0, x1, y1), lum = ref_mask(ref_img, w, h)
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    c = Cv(w, h)
    cx = (x0 + x1) // 2

    if shape == "sword":
        # Sleek, sharp tapered sword/katana drawn cleanly inside active bbox!
        # Determine handle end from reference mass (or standard bottom handle)
        hl = max(6, int(bh * 0.22))
        gy = y1 - hl
        # Blade width proportional to sword style (sleek katana vs wide greatsword)
        is_katana = suf in ("obsidian", "ronin", "odachi")
        blade_half = max(1, min(bw // 3, 2 if is_katana else 4))
        # Pommel & wrapped hilt
        hw = max(1, blade_half - 1)
        for y in range(gy + 1, y1 + 1):
            c.r(cx - hw, y, cx + hw, y, P["dk"] if (y % 3 == 0) else P["mid"])
            c.p(cx - hw, y, P["hi"])
            c.p(cx + hw, y, P["deep"])
        # Pommel cap
        c.r(cx - hw - 1, y1 - 1, cx + hw + 1, y1, P["acc"])
        # Ornate tsuba / crossguard
        gw = min(bw // 2, blade_half + 2)
        c.sr(cx - gw, gy - 1, cx + gw, gy + 1, P["ahi"], P["acc"], P["ash"])
        # Sharp tapered steel blade (dark obsidian for Obsidian Katana, bright steel for others)
        if suf == "obsidian":
            b_hi, b_mid, b_sh, b_dk = (162, 174, 192, 255), (54, 58, 68, 255), (34, 38, 46, 255), (22, 24, 30, 255)
        elif suf == "gilded":
            b_hi, b_mid, b_sh, b_dk = (218, 224, 234, 255), (154, 162, 174, 255), (102, 108, 120, 255), (58, 62, 72, 255)
        else:
            b_hi, b_mid, b_sh, b_dk = P["mhi"], P["m"], P["msh"], P["mdk"]
        if suf == "gilded":
            blade_half = max(2, min(bw // 2 - 1, 3))
        elif suf == "obsidian":
            blade_half = max(2, min(bw // 2 - 1, 2))
        tip_len = max(4, int(bh * 0.14))
        for y in range(y0, gy - 1):
            t = (y - y0) / max(1, tip_len)
            cur = max(1, int(round(blade_half * min(1.0, 0.25 + 0.75 * t))))
            if is_katana:
                # Subtle katana curve + bright hamon cutting edge on left
                shift = int(round((1.0 - (y - y0) / max(1, gy - y0)) ** 2 * 1.4))
                c.r(cx - cur + shift, y, cx + max(0, cur - 1) + shift, y, b_mid)
                c.p(cx - cur + shift, y, b_hi)
                c.p(cx + max(0, cur - 1) + shift, y, b_dk)
                if suf == "obsidian" and (y % 5 == 0):
                    c.p(cx - cur + shift, y, P["ahi"])
            else:
                c.r(cx - cur, y, cx + cur, y, b_mid)
                c.p(cx - cur, y, b_hi)
                c.p(cx + cur, y, b_sh)
                if cur >= 2 and y > y0 + tip_len and y < gy - 3:
                    c.p(cx, y, b_dk)  # central fuller groove
        # Note: in TAC, vertical sword/katana prefabs point blade-UP (+Y in Unity = top of PNG)
        # Keep blade-up orientation matching JapaneseSword / Muramasa / Lightsaber / Darksaber!
        return c.im

    if shape == "chainsaw":
        # Real chainsaw silhouette: slim toothed guide bar + vented motor housing + wrap handle
        bar_y1 = y0 + int(bh * 0.62)
        bar_hw = max(2, min(bw // 4, 3))
        # Rounded nose + steel guide bar
        c.sr(cx - bar_hw, y0 + 1, cx + bar_hw, bar_y1, P["mhi"], P["m"], P["msh"])
        c.r(cx - bar_hw + 1, y0, cx + bar_hw - 1, y0, P["mhi"])
        c.r(cx, y0 + 3, cx, bar_y1 - 2, P["mdk"])  # bar groove
        # Chain teeth along both edges
        for y in range(y0 + 1, bar_y1, 3):
            c.p(cx - bar_hw - 1, y, P["deep"])
            c.p(cx - bar_hw - 1, y + 1, P["mhi"])
            c.p(cx + bar_hw + 1, y + 1, P["deep"])
            c.p(cx + bar_hw + 1, y + 2, P["mhi"])
        # Wrap handguard bar
        c.r(x0, bar_y1 - 2, x1, bar_y1 - 1, P["deep"])
        # Engine housing
        c.sr(x0 + 1, bar_y1, x1 - 1, y1 - 3, P["hi"], P["mid"], P["sh"], P["dk"])
        # Cooling louvers & accent stripe
        c.r(x0 + 2, bar_y1 + 2, x1 - 2, bar_y1 + 3, P["acc"])
        for y in range(bar_y1 + 5, y1 - 5, 2):
            c.r(x0 + 2, y, cx - 1, y, P["deep"])
        # Rear trigger handle
        c.r(cx - 2, y1 - 3, cx + 2, y1, P["deep"])
        c.r(cx - 1, y1 - 2, cx + 1, y1 - 1, (0, 0, 0, 0))
        # Note: in TAC, vertical sword/katana prefabs point blade-UP (+Y in Unity = top of PNG)
        # Keep blade-up orientation matching JapaneseSword / Muramasa / Lightsaber / Darksaber!
        return c.im

    if shape == "axe":
        # Crisp contoured axe / bearded axe / double-bit executioner axe
        im = shade_from_mask(mask, w, h, P, style="armor", detail_seed=seed_hash(suf))
        px = im.load()
        head_y1 = y0 + int(bh * 0.36)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not mask[y, x]:
                    continue
                if y <= head_y1:
                    # Forged steel axe head with bright cutting edge on outer bevel
                    is_edge = (x == x0 or x == x1 or (x > x0 and not mask[y, x - 1]) or (x < x1 and not mask[y, x + 1]))
                    if is_edge:
                        px[x, y] = P["mhi"]
                    elif abs(x - cx) <= 2:
                        px[x, y] = P["mid"] if (y > y0 + 1) else P["hi"]
                    else:
                        px[x, y] = P["m"] if y < head_y1 - 1 else P["msh"]
                else:
                    # Hardwood haft with grip wraps near bottom
                    if y > y1 - max(4, bh // 6) and (y % 2 == 0):
                        px[x, y] = P["dk"]
                    elif x == cx - 1:
                        px[x, y] = P["woodhi"]
                    elif x > cx:
                        px[x, y] = P["woodsh"]
                    else:
                        px[x, y] = P["wood"]
        # Accent collar under head
        for x in range(x0, x1 + 1):
            if head_y1 + 1 < h and mask[head_y1 + 1, x]:
                px[x, head_y1 + 1] = P["acc"]
        return im

    if shape in ("knife", "crowbar", "bat", "hammer", "pick", "shears", "chair", "spear", "halberd", "shovel"):
        # Reference-mask-aligned mil-spec rendering with sharp material zones (metal blade vs wood/polymer grip)
        im = shade_from_mask(mask, w, h, P, style="armor", detail_seed=seed_hash(suf + role))
        px = im.load()
        is_horiz = bw > bh
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not mask[y, x]:
                    continue
                if is_horiz:
                    t = (x - x0) / max(1, bw - 1)
                    if t > 0.72:
                        px[x, y] = P["mhi"] if (y == y0 or not mask[max(0, y - 1), x]) else (P["msh"] if y == y1 else P["m"])
                    elif abs(t - 0.70) < 0.04:
                        px[x, y] = P["acc"]
                    else:
                        px[x, y] = P["woodhi"] if (y == y0 or not mask[max(0, y - 1), x]) else (P["woodsh"] if y == y1 else P["wood"])
                else:
                    t = (y - y0) / max(1, bh - 1)
                    if shape == "bat":
                        # Tapered hardwood bat + steel studs / barbed wire
                        px[x, y] = P["woodhi"] if x <= cx - 1 else (P["woodsh"] if x >= cx + 1 else P["wood"])
                        if t > 0.74 and (y % 2 == 0):
                            px[x, y] = P["dk"]
                        elif 0.08 < t < 0.45 and (y % 5 == 0):
                            px[x, y] = P["mhi"] if (x == x0 or x == x1) else P["acc"]
                    elif shape == "crowbar":
                        px[x, y] = P["hi"] if x <= cx - 1 else (P["dk"] if x >= cx + 1 else P["mid"])
                        if t < 0.14 or t > 0.88:
                            px[x, y] = P["mhi"]
                    elif shape == "chair":
                        px[x, y] = P["m"] if t > 0.55 else (P["hi"] if t < 0.16 else P["mid"])
                        if abs(t - 0.46) < 0.06:
                            px[x, y] = P["acc"]
                    elif shape in ("knife", "shears", "shovel", "hammer", "pick"):
                        split = 0.62 if shape == "knife" else (0.50 if shape == "shears" else (0.42 if shape == "shovel" else 0.26))
                        if t < split:
                            is_edge = (x == x0 or not mask[y, max(0, x - 1)])
                            px[x, y] = P["mhi"] if is_edge else (P["msh"] if (x == x1 or not mask[y, min(w - 1, x + 1)]) else P["m"])
                        elif abs(t - split) < 0.05:
                            px[x, y] = P["acc"]
                        else:
                            if shape in ("hammer", "pick", "shovel"):
                                px[x, y] = P["woodhi"] if x <= cx - 1 else (P["woodsh"] if x >= cx + 1 else P["wood"])
                            else:
                                px[x, y] = P["hi"] if x <= cx - 1 else (P["dk"] if x >= cx + 1 else P["mid"])
        return im

    return shade_from_mask(mask, w, h, P, style="armor", detail_seed=seed_hash(suf))


def orient_like(img, ref):
    if ref is None:
        return img
    a = np.array(img)[..., 3] > 0
    b = np.array(ref.resize(img.size, Image.NEAREST))[..., 3] > 0
    if img.height >= img.width:
        ta = int(a[: a.shape[0] // 2].sum()) - int(a[a.shape[0] // 2:].sum())
        tb = int(b[: b.shape[0] // 2].sum()) - int(b[b.shape[0] // 2:].sum())
        if ta * tb < 0:
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
    else:
        la = int(a[:, : a.shape[1] // 2].sum()) - int(a[:, a.shape[1] // 2:].sum())
        lb = int(b[:, : b.shape[1] // 2].sum()) - int(b[:, b.shape[1] // 2:].sum())
        if la * lb < 0:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img


# ---------------------------------------------------------------------------
# Dedicated bespoke 2x HD tool drawers (respecting exact active bbox!)
# ---------------------------------------------------------------------------
def draw_tool(base, suffix, role, nm, w, h, P, ref_img):
    mask, (x0, y0, x1, y1), lum = ref_mask(ref_img, w, h)
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    c = Cv(w, h)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2

    if base in ("grenade", "impactgrenade"):
        # Crisp pineapple / cluster / impact grenade inside active bbox
        c.shade_ball(x0, y0 + max(2, bh // 5), x1 - 1, y1, P)
        # Fragmentation waffle ribs
        for y in range(y0 + bh // 3, y1 - 1, 3):
            c.r(x0 + 2, y, x1 - 3, y, P["dk"])
        for x in range(x0 + 3, x1 - 2, 4):
            c.r(x, y0 + bh // 3, x, y1 - 2, P["sh"])
        # Fuse spoon + pin ring
        c.sr(cx - 2, y0, cx + 1, y0 + max(2, bh // 5), P["mhi"], P["m"], P["mdk"])
        c.r(cx + 1, y0, x1, y0 + 1, P["acc"])
        if base == "impactgrenade" or suffix == "clusterfrag":
            c.r(x0 + 1, cy, x1 - 2, cy + 1, P["acc"])
        return c.im

    if base in ("molotov", "molotov2"):
        if suffix == "thermite":
            bx0, bx1 = x0 + max(1, bw // 6), x1 - max(1, bw // 6)
            c.sr(bx0, y0 + bh // 5, bx1, y1, P["mhi"], P["m"], P["msh"], P["mdk"])
            c.r(bx0, cy - 1, bx1, cy + 1, P["acc"])
            c.r(bx0 + 1, y0 + bh // 3, bx1 - 1, y0 + bh // 3, P["deep"])
            c.sr(cx - 2, y0, cx + 1, y0 + bh // 5, P["mhi"], P["mdk"], P["deep"])
            return c.im
        # Crisp glass bottle / napalm jar inside active bbox (no fat black block!)
        bx0, bx1 = x0 + max(1, bw // 6), x1 - max(1, bw // 6)
        body_y0 = y0 + int(bh * (0.34 if base == "molotov2" else 0.44))
        c.sr(bx0, body_y0, bx1, y1, P["hi"], P["mid"], P["sh"], P["dk"])
        # Glowing liquid fuel inside
        c.r(bx0 + 1, body_y0 + 2, bx1 - 1, y1 - 2, P["acc"])
        c.r(bx0 + 1, body_y0 + 2, bx0 + 2, y1 - 3, P["ahi"])
        # Neck + burning rag wick
        c.sr(cx - 2, y0 + int(bh * 0.18), cx + 1, body_y0, P["mhi"], P["m"], P["msh"])
        c.r(cx - 1, y0, cx + 1, y0 + int(bh * 0.18), (234, 222, 186, 255))
        c.r(cx + 1, y0, min(x1, cx + 3), y0 + 2, (250, 146, 42, 255))
        c.p(min(x1, cx + 2), y0, (255, 226, 98, 255))
        return c.im

    if base in ("claymoremine", "proximitymine"):
        if base == "proximitymine":
            c.shade_ball(x0, y0 + bh // 5, x1, y1, P, "mhi", "m", "msh", "mdk")
            c.sr(cx - 2, cy - 2, cx + 2, cy + 1, P["ahi"], P["acc"], P["ash"])
            c.p(cx, cy - 1, (255, 92, 68, 255))
            return c.im
        # Curved directional claymore with legs & hazard band
        c.sr(x0 + 1, y0 + bh // 4, x1 - 1, y1 - 3, P["hi"], P["mid"], P["sh"], P["dk"])
        c.r(x0 + 2, y0 + bh // 4 + 2, x1 - 2, y0 + bh // 4 + 3, P["acc"])
        c.sr(cx - 2, y0, cx + 2, y0 + bh // 4, P["mhi"], P["msh"], P["mdk"])
        c.line(x0 + 3, y1 - 3, x0 + 1, y1, P["deep"])
        c.line(x1 - 3, y1 - 3, x1 - 1, y1, P["deep"])
        if suffix == "breachermine":
            c.r(x0 + 2, cy + 1, x1 - 2, cy + 2, P["mhi"])
        return c.im

    if base == "flashbang":
        bx0, bx1 = x0 + max(1, bw // 5), x1 - max(1, bw // 5)
        c.sr(bx0, y0 + bh // 5, bx1, y1, P["hi"], P["mid"], P["sh"], P["dk"])
        for y in range(y0 + bh // 3, y1 - 2, 3):
            c.p(bx0 + 1, y, P["deep"])
            c.p(bx1 - 1, y, P["deep"])
        c.r(bx0, cy, bx1, cy + 1, P["acc"])
        c.sr(cx - 2, y0, cx + 2, y0 + bh // 5, P["mhi"], P["m"], P["mdk"])
        return c.im

    if base == "groundsaw":
        if role == "SawBase":
            c.sr(x0, y0, x1, y1, P["hi"], P["mid"], P["sh"], P["dk"])
            for x in range(x0 + 4, x1 - 4, 8):
                c.r(x, y0 + 1, x + 2, y1 - 1, P["deep"])
            c.r(x0, y0, x0 + 4, y1, P["acc"])
            c.r(x1 - 4, y0, x1, y1, P["acc"])
            return c.im
        # Crisp toothed circular saw blade inside active bbox
        r = min(bw, bh) // 2 - 1
        c.ellipse(cx - r, cy - r, cx + r, cy + r, P["mdk"])
        c.ellipse(cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2, P["m"])
        c.ellipse(cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4, P["msh"])
        for k in range(16):
            a = k * math.pi / 8.0
            tx = cx + math.cos(a) * r
            ty = cy + math.sin(a) * r
            c.p(tx, ty, P["mhi"])
            c.p(cx + math.cos(a + 0.14) * (r - 1), cy + math.sin(a + 0.14) * (r - 1), P["deep"])
        c.ellipse(cx - max(2, r // 4), cy - max(2, r // 4), cx + max(2, r // 4), cy + max(2, r // 4), P["acc"])
        c.ellipse(cx - 1, cy - 1, cx + 1, cy + 1, P["deep"])
        if role == "Icon":
            c.sr(x0, y1 - max(3, bh // 6), x1, y1, P["hi"], P["mid"], P["dk"])
        return c.im

    if base == "banana":
        # Crisp tactical caltrop pouch + scattered 4-point steel caltrops (not banana silhouette!)
        if role == "Object":
            # Scattered sharp 4-point steel caltrops along ground strip
            for i, x in enumerate(range(x0 + 2, x1 - 2, max(5, bw // 5))):
                yy = cy + (2 if i % 2 else -1)
                c.line(x - 2, yy - 2, x + 2, yy + 2, P["mhi"])
                c.line(x + 2, yy - 2, x - 2, yy + 2, P["m"])
                c.p(x, yy - 3, P["mhi"])
                c.p(x, yy, P["deep"])
            return c.im
        # Canvas drawstring pouch with steel caltrop emblem
        px0, px1 = x0 + max(1, bw // 6), x1 - max(1, bw // 6)
        py0 = y0 + max(2, bh // 4)
        c.sr(px0, py0, px1, y1, P["hi"], P["mid"], P["sh"], P["dk"])
        c.sr(cx - max(2, bw // 5), y0, cx + max(2, bw // 5), py0, P["hi"], P["sh"], P["dk"])
        c.r(px0, py0 + 1, px1, py0 + 2, P["acc"])
        c.line(cx - 2, cy, cx + 2, cy + 4, P["mhi"])
        c.line(cx + 2, cy, cx - 2, cy + 4, P["m"])
        return c.im

    if base == "milk":
        # Sealed olive/tan MRE Field Ration Tin (distinct from vanilla milk bowl)
        rx0, rx1 = x0 + 1, x1 - 1
        ry0, ry1 = y0 + max(1, bh // 5), y1 - max(1, bh // 8)
        c.sr(rx0, ry0, rx1, ry1, P["hi"], P["mid"], P["sh"], P["dk"])
        c.sr(rx0, ry0 - 1, rx1, ry0 + 1, P["mhi"], P["m"], P["msh"])
        c.r(rx0 + 1, cy - 1, rx1 - 1, cy + 1, P["acc"])
        for d in (-2, -1, 0, 1, 2):
            c.p(cx + d, cy, P["ahi"])
            c.p(cx, cy + d, P["ahi"])
        return c.im

    if base == "mortar":
        # Heavy olive military mortar tube & recoil baseplate
        return shade_from_mask(mask, w, h, P, style="weapon", detail_seed=seed_hash(suffix))

    # For remaining tools (animaltrap, cellphone/radio, checkpoint/flag,
    # duckgrenade, smartwatch/wristpad, spikebarrier, airsupport):
    # Use crisp reference-mask-aligned mil-spec rendering + bespoke details so zero blocky artifacts occur!
    im = shade_from_mask(mask, w, h, P, style="armor", detail_seed=seed_hash(suffix + role))
    px = im.load()
    if base == "cellphone":
        # Glowing tactical radio LCD screen + antenna tip
        for y in range(y0 + bh // 4, y0 + int(bh * 0.56)):
            for x in range(x0 + bw // 4, x1 - bw // 4):
                if mask[y, x]:
                    px[x, y] = (88, 224, 132, 255) if y % 2 == 0 else (56, 168, 96, 255)
        for y in range(y0, y0 + bh // 5):
            for x in range(x0, x1 + 1):
                if mask[y, x]:
                    px[x, y] = P["acc"] if y == y0 else P["deep"]
    elif base == "smartwatch":
        # Dark rugged tactical HUD face with cyan/accent bars
        for y in range(y0 + bh // 3, y1 - bh // 3):
            for x in range(x0 + bw // 4, x1 - bw // 4):
                if mask[y, x]:
                    px[x, y] = (24, 34, 42, 255)
        for x in range(x0 + bw // 3, x1 - bw // 3):
            if mask[cy, x]:
                px[x, cy] = P["ahi"]
    elif base == "milk":
        # Sealed MRE field ration tin with metallic rim & cross emblem
        for x in range(x0 + 1, x1):
            if mask[y0 + 1, x]:
                px[x, y0 + 1] = P["mhi"]
            if mask[cy, x]:
                px[x, cy] = P["acc"]
        for d in (-2, -1, 0, 1, 2):
            if 0 <= cx + d < w and mask[cy, cx + d]:
                px[cx + d, cy] = P["ahi"]
            if 0 <= cy + d < h and mask[cy + d, cx]:
                px[cx, cy + d] = P["ahi"]
    elif base == "airsupport":
        # Glowing flare cap & red canister band
        for y in range(y0, y0 + max(2, bh // 4)):
            for x in range(x0, x1 + 1):
                if mask[y, x]:
                    px[x, y] = (255, 210, 88, 255) if y == y0 else P["acc"]
    elif base == "checkpoint":
        if bw < bh // 2:
            # Brushed steel beacon pole with glowing tip
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if mask[y, x]:
                        px[x, y] = P["acc"] if y < y0 + 4 else (P["mhi"] if x == x0 else (P["mdk"] if x == x1 else P["m"]))
        else:
            # Tactical flag/beacon box
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if mask[y, x]:
                        px[x, y] = P["acc"] if y < cy else P["mid"]
            if mask[cy, cx]:
                px[cx, cy] = P["ahi"]
    elif base == "banana":
        # Steel caltrop spikes / laced tactical pouch
        if role == "Object":
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if mask[y, x]:
                        px[x, y] = P["mhi"] if (x + y) % 3 == 0 else P["msh"]
        else:
            for x in range(x0, x1 + 1):
                if y0 + bh // 3 < h and mask[y0 + bh // 3, x]:
                    px[x, y0 + bh // 3] = P["acc"]
    elif base in ("animaltrap", "spikebarrier"):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if mask[y, x]:
                    if y <= y0 + bh // 3:
                        px[x, y] = P["mhi"] if (x % 2 == 0) else P["m"]
                    elif abs(y - cy) <= 1 and abs(x - cx) <= 2:
                        px[x, y] = P["acc"]
    elif base == "duckgrenade":
        for x in range(cx - 2, cx + 3):
            if 0 <= x < w and mask[cy, x]:
                px[x, cy] = P["acc"]
        if 0 <= cx + 2 < w and 0 <= y0 + bh // 3 < h and mask[y0 + bh // 3, cx + 2]:
            px[cx + 2, y0 + bh // 3] = (255, 224, 88, 255)
    return im


# ---------------------------------------------------------------------------
# Strict automated pixel-art quality validator
# ---------------------------------------------------------------------------
def validate_sprite(im: Image.Image, expected_size, label: str):
    assert im.size == expected_size, f"{label}: size {im.size} != {expected_size}"
    arr = np.array(im)
    alpha = arr[..., 3]
    # 1. Strict binary alpha (no semi-transparent fuzzy fringe / mixels)
    bad_alpha = np.count_nonzero((alpha != 0) & (alpha != 255))
    assert bad_alpha == 0, f"{label}: {bad_alpha} semi-transparent fringe pixels"
    opaque = alpha == 255
    op_cnt = int(opaque.sum())
    assert op_cnt > 0, f"{label}: completely transparent!"
    # 2. No pure-white border artifacts (R>250 & G>250 & B>250)
    white_px = int(np.count_nonzero(opaque & (arr[..., 0] > 250) & (arr[..., 1] > 250) & (arr[..., 2] > 250)))
    assert white_px == 0, f"{label}: {white_px} pure-white artifact pixels"


# ---------------------------------------------------------------------------
# Main pipeline: draw ALL 133 expansion items across all 4 atlases
# ---------------------------------------------------------------------------
def main():
    b = C.Base()
    os.makedirs(C.EXP_SPRITE_DIR, exist_ok=True)
    for fn in os.listdir(C.EXP_SPRITE_DIR):
        os.remove(os.path.join(C.EXP_SPRITE_DIR, fn))
    os.makedirs(C.DOCS_IMG, exist_ok=True)
    smap = {}
    disc_cache = {}

    def disc(base, allowed=None):
        key = (base, allowed)
        if key not in disc_cache:
            disc_cache[key] = b.discover(base, allowed)
        return disc_cache[key]

    def save_entry(res_key, atlas, painted, referenced, draw_fn, meta):
        ent = {"atlas_orig": atlas, "sprites": {}, "referenced": sorted(referenced), "roles": {}, **meta}
        for pid, (role, nm, w, h) in painted.items():
            im = draw_fn(pid, role, nm, w, h)
            validate_sprite(im, (w, h), f"{res_key}:{pid}:{nm}")
            fn = f"{res_key.replace('/', '_')}_{pid}.png"
            im.save(os.path.join(C.EXP_SPRITE_DIR, fn))
            ent["sprites"][str(pid)] = fn
            ent["roles"][str(pid)] = role
        smap[res_key] = ent

    # 1. Weapons (55)
    _, _, w_imgs = b.atlas_info(C.WEAPON_ATLAS_ORIG)
    for (suf, base, title, desc, arch, pal, aud, cost, day, mul_) in C.W:
        atlas, painted, ref = disc(base, (C.WEAPON_ATLAS_ORIG,))
        P = palette(pal)
        res = "items/" + C.exp_res_suffix(suf)
        save_entry(res, atlas, painted, ref,
                   lambda pid, role, nm, w, h, arch=arch, suf=suf, P=P: draw_gun_part(role, nm, w, h, arch, suf, P, w_imgs.get(pid)),
                   {"title": title, "kind": "weapon", "base": base})

    # 2. Melee (23)
    for (suf, base, title, desc, shape, pal, aud, cost, day, mul_) in C.M:
        atlas, painted, ref = disc(base, (C.WEAPON_ATLAS_ORIG,))
        P = palette(pal)
        res = "items/" + C.exp_res_suffix(suf)
        save_entry(res, atlas, painted, ref,
                   lambda pid, role, nm, w, h, shape=shape, suf=suf, P=P: draw_melee(shape, role, suf, w, h, P, w_imgs.get(pid)),
                   {"title": title, "kind": "melee", "base": base})

    # 3. Tools (20)
    _, _, t_imgs = b.atlas_info(C.TOOLS_ATLAS_ORIG)
    for (suf, base, title, desc, pal, aud, cost, day, pw) in C.T:
        atlas, painted, ref = disc(base, (C.TOOLS_ATLAS_ORIG,))
        P = palette(pal)
        res = "items/" + C.exp_res_suffix(suf)
        save_entry(res, atlas, painted, ref,
                   lambda pid, role, nm, w, h, base=base, suf=suf, P=P: draw_tool(base, suf, role, nm, w, h, P, t_imgs.get(pid)),
                   {"title": title, "kind": "tool", "base": base})

    # 4. Suits (14) — full 2x HD PlayerBody ragdoll textures!
    _, _, pb_imgs = b.atlas_info(C.PLAYERBODY_ATLAS_ORIG)
    for (suf, base, title, desc, pal, aud, cost, day, stats) in C.S:
        atlas, painted, ref = disc(base, (C.PLAYERBODY_ATLAS_ORIG,))
        P = palette(pal)
        res = "items/" + C.exp_res_suffix(suf)
        save_entry(res, atlas, painted, ref,
                   lambda pid, role, nm, w, h, suf=suf, P=P: shade_from_mask(
                       ref_mask(pb_imgs.get(pid), w, h)[0], w, h, P, style="suit",
                       detail_seed=seed_hash(suf + nm), role_hint=nm + " " + role),
                   {"title": title, "kind": "suit", "base": base})

    # 5. Pets (8) — PlayerBody (6), Tools (mortar), DogClaf (nugget)
    _, _, dc_imgs = b.atlas_info(C.DOGCLAF_ATLAS_ORIG)
    atlas_img_map = {
        C.WEAPON_ATLAS_ORIG: w_imgs,
        C.TOOLS_ATLAS_ORIG: t_imgs,
        C.PLAYERBODY_ATLAS_ORIG: pb_imgs,
        C.DOGCLAF_ATLAS_ORIG: dc_imgs,
    }
    for (suf, base, title, desc, pal, aud, cost, day, pw) in C.P:
        # Prefer PlayerBody for drone1/penny/pet1/pet2/pet4/pet5, Tools for mortar, DogClaf for pet3
        pref = (C.PLAYERBODY_ATLAS_ORIG, C.TOOLS_ATLAS_ORIG, C.DOGCLAF_ATLAS_ORIG)
        atlas, painted, ref = disc(base, pref)
        if not atlas or not painted:
            continue
        P = palette(pal)
        if suf == "nugget":
            # Rich golden plumage palette for Nugget the golden hen
            P = {**P, "hi": (242, 214, 102, 255), "mid": (218, 174, 58, 255), "sh": (166, 122, 34, 255), "dk": (112, 76, 20, 255)}
        res = "items/" + C.exp_res_suffix(suf)
        aimgs = atlas_img_map[atlas]
        if atlas == C.TOOLS_ATLAS_ORIG:
            save_entry(res, atlas, painted, ref,
                       lambda pid, role, nm, w, h, base=base, suf=suf, P=P, aimgs=aimgs: draw_tool(
                           base, suf, role, nm, w, h, P, aimgs.get(pid)),
                       {"title": title, "kind": "pet", "base": base})
        else:
            save_entry(res, atlas, painted, ref,
                       lambda pid, role, nm, w, h, suf=suf, P=P, aimgs=aimgs: shade_from_mask(
                           ref_mask(aimgs.get(pid), w, h)[0], w, h, P, style="pet",
                           detail_seed=seed_hash(suf + nm), role_hint=f"{suf} {nm} {role}"),
                       {"title": title, "kind": "pet", "base": base})

    # 6. Zombies (11 with DogClaf gear/armor/dog textures)
    for (suf, base, title, pal, aud, dshift, mults, wt, sc) in C.Z:
        atlas, painted, ref = b.discover_zombie_dogclaf(base)
        if not atlas or not painted:
            continue
        P = palette(pal)
        res = "zombies/" + C.exp_res_suffix(suf)
        save_entry(res, atlas, painted, ref,
                   lambda pid, role, nm, w, h, suf=suf, P=P: shade_from_mask(
                       ref_mask(dc_imgs.get(pid), w, h)[0], w, h, P, style="zombie",
                       detail_seed=seed_hash(suf + nm), role_hint=f"{suf} {nm} {role}"),
                   {"title": title, "kind": "zombie", "base": base})

    with open(os.path.join(C.EXP_SPRITE_DIR, "sprite_map.json"), "w", encoding="utf-8") as f:
        json.dump(smap, f, indent=1)
    n_png = sum(len(v["sprites"]) for v in smap.values())
    by_kind = {}
    for v in smap.values():
        by_kind[v["kind"]] = by_kind.get(v["kind"], 0) + 1
    print(f"OK drew & validated {n_png} crisp 2x HD sprites across {len(smap)} entities {by_kind} -> {C.EXP_SPRITE_DIR}")

    build_showcases(smap)


# ---------------------------------------------------------------------------
# Contact sheet generation for visual verification
# ---------------------------------------------------------------------------
def font(sz):
    for p in ("C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def compose(res, ent, z=2, max_parts=6):
    parts = []
    for pid, fn in ent["sprites"].items():
        im = Image.open(os.path.join(C.EXP_SPRITE_DIR, fn)).convert("RGBA")
        role = ent.get("roles", {}).get(pid, "")
        if role == "Icon" and len(ent["sprites"]) > 1 and ent["kind"] == "weapon":
            continue
        parts.append(im)
    parts.sort(key=lambda im: -im.width * im.height)
    parts = parts[:max_parts]
    return layout(parts, z)


def layout(parts, z):
    parts = [p.resize((p.width * z, p.height * z), Image.NEAREST) for p in parts]
    wsum = sum(p.width for p in parts) + 8 * max(0, len(parts) - 1)
    hmax = max((p.height for p in parts), default=16)
    out = Image.new("RGBA", (max(1, wsum), max(1, hmax)), (0, 0, 0, 0))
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


def sheet(title, sub, tiles, cols, path, tile_w):
    f_t, f_l, f_s = font(26), font(14), font(13)
    pad = 18
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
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
        res = "items/" + C.exp_res_suffix(e[0])
        tiles.append((e[2], compose(res, smap[res]), e[4]))
    tile_w = max(max(t[1].width for t in tiles) + 30, 340)
    sheet("Custom weapons (65)", "10 TAC reference + 55 revamped mil-spec 2x HD weapons",
          tiles, 4, os.path.join(C.DOCS_IMG, "weapons_showcase.png"), tile_w)

    tiles = []
    for e in C.M:
        res = "items/" + C.exp_res_suffix(e[0])
        im = compose(res, smap[res])
        if im.height > 180:
            im = im.resize((max(1, im.width * 180 // im.height), 180), Image.NEAREST)
        tiles.append((e[2], im, "melee"))
    for e in C.T:
        res = "items/" + C.exp_res_suffix(e[0])
        tiles.append((e[2], compose(res, smap[res]), "tool"))
    tile_w = max(max(t[1].width for t in tiles) + 30, 250)
    sheet("Melee (23) and tools (20)", "Revamped 2x HD borderless pixel art — zero mixels, zero white fringe",
          tiles, 6, os.path.join(C.DOCS_IMG, "melee_tools_showcase.png"), tile_w)

    tiles = []
    for e in C.S:
        res = "items/" + C.exp_res_suffix(e[0])
        tiles.append((e[2], compose(res, smap[res], z=2, max_parts=5), "suit"))
    for e in C.P:
        res = "items/" + C.exp_res_suffix(e[0])
        if res in smap:
            im = compose(res, smap[res], z=2, max_parts=4)
            if im.width > 260:
                im = im.resize((260, max(1, im.height * 260 // im.width)), Image.NEAREST)
            tiles.append((e[2], im, "pet"))
    for e in C.Z:
        res = "zombies/" + C.exp_res_suffix(e[0])
        if res in smap:
            tiles.append((e[2], compose(res, smap[res], z=2, max_parts=4), "zombie"))
    tile_w = max(max(t[1].width for t in tiles) + 30, 300)
    sheet("Suits (14), Pets (8), Zombie Gear (11)", "100% independent 2x HD custom atlas textures (no vanilla re-tints)",
          tiles, 5, os.path.join(C.DOCS_IMG, "suits_pets_showcase.png"), tile_w)


if __name__ == "__main__":
    main()

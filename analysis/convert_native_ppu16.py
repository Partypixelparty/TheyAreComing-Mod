# -*- coding: utf-8 -*-
"""Convert all custom 2x HD sprites (except the 5 already-native Endgame items) to
TRUE NATIVE They Are Coming PPU=16 pixel density (1x texels cleanly doubled 2x2,
ZERO mixels) with authentic matte TAC color grading — preserving crisp silhouettes,
thin features (sights, bowstrings, blades), and iconic TAC Vault energy accents.

Can run in --test mode (writes side-by-side comparison sheet without modifying files)
or default mode (updates all custom sprites cleanly in place + saves backup first).
"""
import colorsys
import json
import os
import shutil
import sys
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402

BACKUP_DIR = os.path.join(ROOT, "workflow", "cache", "backup_2x_sprites")
TEST_SHEET = os.path.join(ROOT, "workflow", "cache", "test_native_ppu16.png")


def lum(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def sat(rgb):
    return max(rgb) - min(rgb)


def is_energy_accent(rgb):
    """Detect intentional cyan/violet/emerald/red optic, laser, or Anomaly-00 glow accents."""
    r, g, b = rgb
    mx, mn = max(r, g, b), min(r, g, b)
    if mx - mn < 75:
        return False
    # Cyan / electric blue / violet / bright emerald / bright laser red
    if (b > 170 and g > 150 and r < 140) or (b > 175 and r > 130 and g < 135):
        return True
    if (g > 185 and r < 110 and b < 175) or (r > 205 and g < 85 and b < 85):
        return True
    return False


def grade_tac_matte(rgb, *, is_blade=False, is_suit_or_zombie=False, is_tac_vault=False):
    """Calibrate RGB to authentic gritty, matte They Are Coming palette (matches vanilla avgL 38-72)."""
    r, g, b = rgb
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)

    if is_energy_accent(rgb):
        # Keep TAC Vault energy cores / fiber sights vivid & readable, just slightly less neon
        s = min(s, 0.84 if is_tac_vault else 0.72)
        l = min(l, 0.62 if is_tac_vault else 0.56)
    elif is_blade:
        # Steel blades stay crisp & metallic, slightly toned down from pure white
        s = s * 0.82
        l = (l ** 1.12) * 0.90
    elif is_suit_or_zombie:
        # Suits, pets & zombies already use grounded palettes; only subtle deepening
        s = s * 0.92
        l = (l ** 1.06) * 0.94
    else:
        # Firearms & tactical tools: match vanilla TAC's darker matte mil-spec steel & rich wood
        # Compress overly bright neutral steel highlights (remove cartoonish glossy bevels)
        if s < 0.20:
            # Neutral gunmetal / polymer / steel (lands right on vanilla avgL ~ 38-58)
            l = (l ** 1.16) * 0.85
        else:
            # Wood, brass, tan, olive, painted metal
            s = s * 0.84
            l = (l ** 1.12) * 0.88

    l = max(0.06, min(0.88, l))
    nr, ng, nb = colorsys.hls_to_rgb(h, l, max(0.0, min(1.0, s)))
    return (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)), 255)


def to_native_ppu16(im: Image.Image, *, is_blade=False, is_suit_or_zombie=False, is_tac_vault=False) -> Image.Image:
    """Quantize a 2x sprite cleanly to true 1x native PPU=16 texels (2x2 blocks, binary alpha, zero mixels)."""
    im = im.convert("RGBA")
    w2, h2 = im.size
    if w2 < 2 or h2 < 2 or (w2 % 2 != 0) or (h2 % 2 != 0):
        return im
    w1, h1 = w2 // 2, h2 // 2
    px = im.load()

    # Thin-sprite mode: preserve 1px features when sprite itself is very slim (e.g. knives, shells, strings, rails)
    thin_sprite = (min(w1, h1) <= 4)

    out1 = Image.new("RGBA", (w1, h1), (0, 0, 0, 0))
    opx = out1.load()

    for y1 in range(h1):
        for x1 in range(w1):
            cells = [
                px[2 * x1, 2 * y1],
                px[2 * x1 + 1, 2 * y1],
                px[2 * x1, 2 * y1 + 1],
                px[2 * x1 + 1, 2 * y1 + 1],
            ]
            opaque = [(c[0], c[1], c[2]) for c in cells if c[3] >= 128]
            if not opaque:
                continue
            # Coverage rule: require >= 2 opaque subpixels unless thin sprite or bright accent sight/tip
            acc_c = [c for c in opaque if is_energy_accent(c)]
            has_accent = (len(acc_c) >= 2) or (len(acc_c) == 1 and len(opaque) <= 2)
            if len(opaque) == 1 and not (thin_sprite or has_accent):
                continue

            # Pick the most faithful representative pixel (NOT a blurry average!)
            if has_accent:
                pick = max(acc_c, key=sat)
            else:
                cnt = Counter(opaque)
                top_col, top_n = cnt.most_common(1)[0]
                if top_n >= 2:
                    # Majority color wins cleanly; if 2-vs-2 tie, prefer the slightly darker matte tone
                    # (this automatically eliminates glossy 1px top-edge bevel bands!)
                    tied = [c for c, n in cnt.items() if n == top_n]
                    pick = min(tied, key=lum)
                else:
                    # All distinct: pick lower-median luminance (matte, crisp, avoids bright edge highlight)
                    s_op = sorted(opaque, key=lum)
                    pick = s_op[len(s_op) // 2 - (1 if len(s_op) >= 3 else 0)]

            opx[x1, y1] = grade_tac_matte(
                pick,
                is_blade=is_blade,
                is_suit_or_zombie=is_suit_or_zombie,
                is_tac_vault=is_tac_vault,
            )

    # Safety: never allow an entire sprite to vanish if it had opaque pixels (e.g. 2x2 eye sprite)
    if out1.getbbox() is None and im.getbbox() is not None:
        for y1 in range(h1):
            for x1 in range(w1):
                cells = [px[2*x1, 2*y1], px[2*x1+1, 2*y1], px[2*x1, 2*y1+1], px[2*x1+1, 2*y1+1]]
                opaque = [(c[0], c[1], c[2]) for c in cells if c[3] >= 128]
                if opaque:
                    opx[x1, y1] = grade_tac_matte(opaque[0], is_blade=is_blade, is_suit_or_zombie=is_suit_or_zombie, is_tac_vault=is_tac_vault)

    return out1.resize((w2, h2), Image.NEAREST)


def run_test_sheet():
    b = C.Base()
    _, _, w_imgs = b.atlas_info(C.WEAPON_ATLAS_ORIG)
    _, _, t_imgs = b.atlas_info(C.TOOLS_ATLAS_ORIG)

    cases = [
        ("Glock17 vs Kestrel-9",    w_imgs[164], os.path.join(C.ELITE_SPRITE_DIR, "expp9_body.png"),     dict()),
        ("M4 vs G36C",              w_imgs[53],  os.path.join(C.ELITE_SPRITE_DIR, "rwg36c_body.png"),    dict()),
        ("AKM vs Ural-74M",         w_imgs[155], os.path.join(C.ELITE_SPRITE_DIR, "expural_body.png"),   dict()),
        ("Rem870 vs SPAS-12",       w_imgs[54],  os.path.join(C.ELITE_SPRITE_DIR, "rwspas12_body.png"),  dict()),
        ("Barrett vs CheyTac M200", w_imgs[5],   os.path.join(C.ELITE_SPRITE_DIR, "rwm200_body.png"),    dict()),
        ("FlintMk1 vs Helios-50",   w_imgs[97],  os.path.join(C.SPRITE_DIR, "tacrail_body.png"),         dict(is_tac_vault=True)),
        ("FlintMk1 vs Hyperion-X",  w_imgs[97],  os.path.join(C.SPRITE_DIR, "tachyperion_body.png"),     dict(is_tac_vault=True)),
        ("M32 vs M202 FLASH",       w_imgs[24],  os.path.join(C.ELITE_SPRITE_DIR, "rwm202_body.png"),    dict()),
        ("VikingAxe vs Fire Axe",   w_imgs[141], os.path.join(C.ELITE_SPRITE_DIR, "exprwfireaxe_141.png"), dict(is_blade=True)),
        ("Grenade vs M67 Frag",     t_imgs[6],   os.path.join(C.ELITE_SPRITE_DIR, "exprwm67_6.png"),     dict()),
        ("Katana vs Crimson Odachi",w_imgs[125], os.path.join(C.ELITE_SPRITE_DIR, "expodachi_165.png"),  dict(is_blade=True)),
    ]

    try:
        fh = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 17)
        fl = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 12)
    except Exception:
        fh = fl = ImageFont.load_default()

    W, H = 1320, 58 + len(cases) * 86 + 16
    sh = Image.new("RGBA", (W, H), (20, 24, 32, 255))
    d = ImageDraw.Draw(sh)
    d.rectangle([0, 0, W, 44], fill=(30, 36, 48, 255))
    d.text((16, 12), "EQUAL WORLD SCALE TEST:   [LEFT] ORIGINAL VANILLA   |   [MID] OLD 2x HD   |   [RIGHT] NEW NATIVE PPU=16 MATTE", font=fh, fill=(238, 244, 250, 255))

    for i, (label, orig_im, path, kw) in enumerate(cases):
        y = 54 + i * 86
        old_im = Image.open(path).convert("RGBA")
        new_im = to_native_ppu16(old_im, **kw)
        d.rounded_rectangle([12, y, W - 12, y + 78], radius=6, fill=(28, 34, 44, 255))
        d.text((20, y + 5), label, font=fl, fill=(130, 238, 188, 255))

        z_o = 6 if max(orig_im.width, orig_im.height) <= 36 else 4
        z_2 = z_o // 2
        if orig_im.height * z_o > 52:
            sc = 52 / orig_im.height
            uo = orig_im.resize((max(1, int(orig_im.width * sc)), 52), Image.NEAREST)
            uold = old_im.resize((max(1, int(old_im.width * sc * 0.5)), 52), Image.NEAREST)
            unew = new_im.resize((max(1, int(new_im.width * sc * 0.5)), 52), Image.NEAREST)
        else:
            uo = orig_im.resize((orig_im.width * z_o, orig_im.height * z_o), Image.NEAREST)
            uold = old_im.resize((old_im.width * z_2, old_im.height * z_2), Image.NEAREST)
            unew = new_im.resize((new_im.width * z_2, new_im.height * z_2), Image.NEAREST)

        cy = y + 22 + max(0, (52 - uo.height) // 2)
        sh.alpha_composite(uo, (24, cy))
        sh.alpha_composite(uold, (450, cy))
        sh.alpha_composite(unew, (880, cy))

        px_n = [p for p in new_im.getdata() if p[3] >= 128]
        avg_n = sum(lum(p[:3]) for p in px_n) / max(1, len(px_n))
        d.text((1150, y + 32), f"avgL={avg_n:.0f}", font=fl, fill=(150, 210, 255, 255))

    os.makedirs(os.path.dirname(TEST_SHEET), exist_ok=True)
    sh.convert("RGB").save(TEST_SHEET, optimize=True)
    print(f"OK test sheet -> {TEST_SHEET} ({W}x{H})")


def apply_all():
    # Backup originals once (inside gitignored workflow/cache/) so conversion is always idempotent/reversible
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        os.makedirs(os.path.join(BACKUP_DIR, "elite"), exist_ok=True)
        for fn in os.listdir(C.SPRITE_DIR):
            if fn.endswith(".png"):
                shutil.copyfile(os.path.join(C.SPRITE_DIR, fn), os.path.join(BACKUP_DIR, fn))
        for fn in os.listdir(C.ELITE_SPRITE_DIR):
            if fn.endswith(".png"):
                shutil.copyfile(os.path.join(C.ELITE_SPRITE_DIR, fn), os.path.join(BACKUP_DIR, "elite", fn))
        print(f"OK backed up pre-conversion 2x sprites -> {BACKUP_DIR}")

    smap = json.load(open(os.path.join(C.ELITE_SPRITE_DIR, "elite_sprite_map.json"), encoding="utf-8"))
    # Classify every elite filename by its entity category
    file_kind = {}
    melee_keys = {"items/" + C.exp_res_suffix(e[0]) for e in C.ELITE_MELEE}
    suit_keys = {"items/" + C.exp_res_suffix(e[0]) for e in C.ELITE_SUITS}
    pet_keys = {"items/" + C.exp_res_suffix(e[0]) for e in C.ELITE_PETS}
    zmb_keys = {"zombies/" + C.exp_res_suffix(e[0]) for e in C.ELITE_ZOMBIES}
    for rk, ent in smap.items():
        for fn in ent["sprites"].values():
            if fn.startswith("eg_"):
                file_kind[fn] = "skip_native"
            elif rk in melee_keys:
                file_kind[fn] = "blade"
            elif rk in suit_keys or rk in pet_keys or rk in zmb_keys:
                file_kind[fn] = "suit_zmb"
            else:
                file_kind[fn] = "weapon"

    # 1. Convert all 10 TAC Vault weapon & shell sprites (reading from backup for idempotency!)
    n_tac = 0
    for fn in sorted(os.listdir(BACKUP_DIR)):
        if not fn.endswith(".png"):
            continue
        src = os.path.join(BACKUP_DIR, fn)
        dst = os.path.join(C.SPRITE_DIR, fn)
        im = Image.open(src).convert("RGBA")
        out = to_native_ppu16(im, is_tac_vault=True)
        out.save(dst)
        n_tac += 1

    # 2. Convert all non-eg_* elite/rw/melee/tool/suit/pet/zombie sprites
    n_el = 0
    n_skip = 0
    for fn in sorted(os.listdir(os.path.join(BACKUP_DIR, "elite"))):
        if not fn.endswith(".png"):
            continue
        kind = file_kind.get(fn, "weapon")
        if kind == "skip_native" or fn.startswith("eg_"):
            n_skip += 1
            continue
        src = os.path.join(BACKUP_DIR, "elite", fn)
        dst = os.path.join(C.ELITE_SPRITE_DIR, fn)
        im = Image.open(src).convert("RGBA")
        out = to_native_ppu16(
            im,
            is_blade=(kind == "blade"),
            is_suit_or_zombie=(kind == "suit_zmb"),
            is_tac_vault=False,
        )
        out.save(dst)
        n_el += 1

    print(f"OK converted {n_tac} TAC Vault + {n_el} elite/RW/gear/suit/zombie sprites to native PPU=16 (skipped {n_skip} already-native eg_* sprites)")


if __name__ == "__main__":
    if "--test" in sys.argv:
        run_test_sheet()
    else:
        apply_all()

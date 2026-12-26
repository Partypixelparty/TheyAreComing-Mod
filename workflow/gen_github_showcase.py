# -*- coding: utf-8 -*-
"""Generate ALL Curated Elite 48-Entity Re-TACCED GitHub showcase assets:
  - 48 individual final 2x HD sprites in docs/images/sprites/
  - docs/images/weapons_showcase.png (all 22 hand-pixelled weapons + mags + casings)
  - docs/images/melee_tools_showcase.png (all 8 elite melee + 6 elite tools)
  - docs/images/suits_pets_showcase.png (all 6 elite suits + 3 elite pets/support)
  - docs/images/zombies_showcase.png (all 3 iconic Sector-07 threats & Overlord Dreadnought)
  - docs/images/banner.png & docs/images/mod_menu_preview.png
  - docs/ITEMS_CATALOG.md & README.md
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402

SPRITES_OUT = os.path.join(C.DOCS_IMG, "sprites")
MANIFEST_PATH = os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json")
SMAP_PATH = os.path.join(C.ELITE_SPRITE_DIR, "elite_sprite_map.json")
AUDIO_MAN_PATH = os.path.join(C.AUDIO_DIR, "audio_manifest.json")

BG = (16, 20, 27)
PANEL = (26, 32, 43)
LINE = (48, 58, 74)
TXT = (232, 238, 246)
DIM = (146, 158, 174)
GREEN = (54, 201, 139)
MINT = (124, 240, 190)
AMBER = (240, 176, 80)
CYAN = (96, 229, 255)
VIOLET = (192, 132, 252)
RED = (240, 96, 96)

TAC_SPRITE_PARTS = {
    "items/tacvortex":   ["tacvortex_body", "tacvortex_mag", "tacshell_rifle"],
    "items/tacbreach":   ["tacbreach_body", "tacbreach_pump", "tacshell_flak"],
    "items/tacaegis":    ["tacaegis_body", "tacaegis_mag", "tacshell_rifle"],
    "items/tacrail":     ["tacrail_body", "tacrail_mag", "tacshell_amr"],
    "items/tacspectre":  ["tacspectre_body", "tacspectre_mag", "tacshell_pdw"],
    "items/tacwraith":   ["tacwraith_body", "tacwraith_mag", "tacshell_pdw"],
    "items/tactitan":    ["tactitan_body", "tactitan_mag", "tacshell_amr"],
    "items/tacphantom":  ["tacphantom_body", "tacphantom_mag", "tacshell_rifle"],
    "items/tacnova":     ["tacnova_body", "tacnova_mag", "tacshell_12g"],
    "items/tachyperion": ["tachyperion_body", "tachyperion_mag", "tacshell_pdw"],
}

ELITE_WEAPON_PARTS = {
    "items/expp9":       ["expp9_body", "expp9_mag", "expp9_shell"],
    "items/expsheriff":  ["expsheriff_body", "expsheriff_cock", "expsheriff_shell"],
    "items/expchicago":  ["expchicago_body", "expchicago_mag", "expchicago_shell"],
    "items/expbasilisk": ["expbasilisk_body", "expbasilisk_mag", "expbasilisk_shell"],
    "items/expgoliath":  ["expgoliath_body", "expgoliath_mag", "expgoliath_shell"],
    "items/expfalcon":   ["expfalcon_body", "expfalcon_mag", "expfalcon_shell"],
    "items/expmarauder": ["expmarauder_body", "expmarauder_cock", "expmarauder_shell"],
    "items/expural":     ["expural_body", "expural_mag", "expural_shell"],
    "items/expironwall": ["expironwall_body", "expironwall_mag", "expironwall_shell"],
    "items/expravenbow": ["expravenbow_icon", "expravenbow_arrow", "expravenbow_shell"],
    "items/expironclad": ["expironclad_body", "expironclad_mag", "expironclad_shell"],
    "items/expdragon":   ["expdragon_body", "expdragon_head", "expdragon_mag"],
}


def font(sz):
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def trim_alpha(im: Image.Image) -> Image.Image:
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def fit_box(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    im = trim_alpha(im)
    w, h = im.size
    if w == 0 or h == 0:
        return im
    scale = min(max_w / w, max_h / h)
    if scale >= 1.0:
        k = max(1, int(scale))
        nw, nh = w * k, h * k
    else:
        nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    return im.resize((nw, nh), Image.NEAREST)


def compose_parts(files, base_dir, z=2, gap=8, max_parts=5):
    ims = [trim_alpha(Image.open(os.path.join(base_dir, fn)).convert("RGBA")) for fn in files[:max_parts]]
    ims = [im.resize((im.width * z, im.height * z), Image.NEAREST) for im in ims]
    tw = sum(im.width for im in ims) + gap * max(0, len(ims) - 1)
    th = max(im.height for im in ims)
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    x = 0
    for im in ims:
        out.alpha_composite(im, (x, (th - im.height) // 2))
        x += im.width + gap
    return out


def sorted_part_files(smap, rk):
    fns = list(smap[rk]["sprites"].values())
    # Prioritize hero pieces (Head/Chest/Icon/Shield/Body/Helmet) first
    priority = ("_icon", "_body", "_132", "_12", "_39", "_4", "_3", "_56", "_44", "_200", "_210", "_31", "_243", "_191", "_99", "_222", "_7", "_24", "_201", "_65", "_74")
    return sorted(fns, key=lambda f: (not any(k in f for k in priority), f))


def export_all_sprites(manifest, smap):
    os.makedirs(SPRITES_OUT, exist_ok=True)
    for fn in os.listdir(SPRITES_OUT):
        if fn.endswith(".png"):
            os.remove(os.path.join(SPRITES_OUT, fn))

    saved = {}
    for m in manifest:
        rk = m["res_key"]
        cat = m["category"]
        slug = rk.replace("/", "_")
        out_path = os.path.join(SPRITES_OUT, f"{slug}.png")

        if rk in TAC_SPRITE_PARTS:
            im = fit_box(Image.open(os.path.join(C.SPRITE_DIR, TAC_SPRITE_PARTS[rk][0] + ".png")).convert("RGBA"), 156, 54)
        elif rk in ELITE_WEAPON_PARTS:
            im = fit_box(Image.open(os.path.join(C.ELITE_SPRITE_DIR, ELITE_WEAPON_PARTS[rk][0] + ".png")).convert("RGBA"), 156, 54)
        elif cat == "melee":
            fn = list(smap[rk]["sprites"].values())[0]
            im = fit_box(Image.open(os.path.join(C.ELITE_SPRITE_DIR, fn)).convert("RGBA"), 120, 62)
        elif cat == "tool":
            fns = sorted_part_files(smap, rk)
            im = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, max_parts=3), 120, 60)
        elif rk == "items/exphawkeye":
            im = fit_box(Image.open(os.path.join(C.ELITE_SPRITE_DIR, "exphawkeye_132.png")).convert("RGBA"), 116, 62)
        elif rk == "items/explongbow":
            im = fit_box(Image.open(os.path.join(C.ELITE_SPRITE_DIR, "explongbow_12.png")).convert("RGBA"), 96, 62)
        else:
            fns = sorted_part_files(smap, rk)
            im = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, max_parts=4), 126, 62)

        im.save(out_path, optimize=True)
        saved[rk] = f"docs/images/sprites/{slug}.png"

    assert len(saved) == 48, f"expected 48 exported sprites, got {len(saved)}"
    print(f"OK exported all {len(saved)} elite individual sprites -> {SPRITES_OUT}")
    return saved


def render_weapons_showcase(manifest):
    weapons = [m for m in manifest if m["category"] == "weapon"]
    cols = 4
    pad = 18
    tile_w, tile_h = 330, 120
    rows = (len(weapons) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 90 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 72], fill=(24, 30, 40))
    d.text((pad, 14), "All 22 Hand-Pixelled Weapons (10 TAC Vault + 12 Sector-07 Elite)", font=font(24), fill=TXT)
    d.text((pad, 46), "Row-by-row 2x HD pixel art • Custom magazines & casings • Hand-tuned absolute stats & FX", font=font(13), fill=MINT)

    for idx, m in enumerate(weapons):
        r, c = divmod(idx, cols)
        x = pad + c * tile_w
        y = 86 + r * tile_h
        rk = m["res_key"]
        is_tac = rk in TAC_SPRITE_PARTS
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8,
                            fill=PANEL, outline=(54, 150, 118) if is_tac else LINE, width=2 if is_tac else 1)
        d.text((x + 12, y + 8), m["title"], font=font(14), fill=TXT)
        tag = "TAC VAULT" if is_tac else f"Day {m['day']}"
        d.text((x + tile_w - 16 - d.textlength(tag, font=font(12)), y + 9), tag, font=font(12), fill=CYAN if is_tac else AMBER)

        if is_tac:
            parts = [fn + ".png" for fn in TAC_SPRITE_PARTS[rk]]
            comp = compose_parts(parts, C.SPRITE_DIR, z=3, gap=10, max_parts=3)
        else:
            parts = [fn + ".png" for fn in ELITE_WEAPON_PARTS[rk]]
            comp = compose_parts(parts, C.ELITE_SPRITE_DIR, z=3, gap=10, max_parts=3)
        comp = fit_box(comp, tile_w - 30, 56)
        img.alpha_composite(comp, (x + 12, y + 32 + max(0, (56 - comp.height) // 2)))

        st = m["stats"]
        stat_line = f"DMG {st['damage']} · CAP {st['capacity']} · RPM {int(st['rpm'])} · ${m['cost']:,}"
        d.text((x + 12, y + tile_h - 24), stat_line, font=font(11), fill=DIM)

    out = os.path.join(C.DOCS_IMG, "weapons_showcase.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK weapons showcase -> {out} ({W}x{H})")


def render_melee_tools_showcase(manifest, smap):
    items = [m for m in manifest if m["category"] in ("melee", "tool")]
    cols = 4
    pad = 18
    tile_w, tile_h = 300, 138
    rows = (len(items) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 90 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 72], fill=(24, 30, 40))
    d.text((pad, 14), "8 Elite Melee Weapons & 6 Tactical Tools (Hand-Pixelled 2x HD)", font=font(23), fill=TXT)
    d.text((pad, 46), "Distinct silhouettes, custom audio & absolute stats • Zero walls or turrets clutter", font=font(13), fill=MINT)

    for idx, m in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * tile_w
        y = 86 + r * tile_h
        rk = m["res_key"]
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=PANEL, outline=LINE, width=1)
        d.text((x + 12, y + 8), m["title"], font=font(14), fill=TXT)
        tag = f"{m['category'].upper()} · D{m['day']}"
        d.text((x + tile_w - 16 - d.textlength(tag, font=font(11)), y + 10), tag, font=font(11), fill=MINT if m["category"] == "tool" else AMBER)

        fns = sorted_part_files(smap, rk)
        comp = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, gap=10, max_parts=3), tile_w - 28, 76)
        img.alpha_composite(comp, (x + 12, y + 32 + max(0, (76 - comp.height) // 2)))
        st = m.get("stats") or {}
        if m["category"] == "melee":
            line = f"DMG {st['damage']} · RNG {st['range']} · KB {st['knockback']} · ${m['cost']:,}"
        else:
            line = f"Power {st.get('power_mult',1.0):.2f}x · ${m['cost']:,}"
        d.text((x + 12, y + tile_h - 24), line, font=font(11), fill=DIM)

    out = os.path.join(C.DOCS_IMG, "melee_tools_showcase.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK melee & tools showcase -> {out} ({W}x{H})")


def render_suits_pets_showcase(manifest, smap):
    items = [m for m in manifest if m["category"] in ("suit", "pet")]
    cols = 3
    pad = 18
    tile_w, tile_h = 390, 146
    rows = (len(items) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 90 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 72], fill=(24, 30, 40))
    d.text((pad, 14), "6 Elite Combat Suits & 3 Pets / Support Units (2x HD)", font=font(23), fill=TXT)
    d.text((pad, 46), "Custom armored ragdolls, German Shepherd K9 Rex, Hawkeye Recon Drone & Site-09 Auto-Mortar", font=font(13), fill=MINT)

    for idx, m in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * tile_w
        y = 86 + r * tile_h
        rk = m["res_key"]
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=PANEL, outline=LINE, width=1)
        d.text((x + 12, y + 8), m["title"], font=font(15), fill=TXT)
        tag = f"{m['category'].upper()} · D{m['day']} · ${m['cost']:,}"
        d.text((x + tile_w - 16 - d.textlength(tag, font=font(11)), y + 10), tag, font=font(11), fill=CYAN if m["category"] == "suit" else AMBER)

        if rk == "items/exphawkeye":
            comp = fit_box(compose_parts(["exphawkeye_132.png", "exphawkeye_160.png", "exphawkeye_117.png"], C.ELITE_SPRITE_DIR, z=2, gap=10, max_parts=3), tile_w - 28, 78)
        elif rk == "items/explongbow":
            comp = fit_box(Image.open(os.path.join(C.ELITE_SPRITE_DIR, "explongbow_12.png")).convert("RGBA"), 110, 78)
        else:
            fns = sorted_part_files(smap, rk)
            comp = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, gap=8, max_parts=5), tile_w - 28, 78)
        img.alpha_composite(comp, (x + 12, y + 34 + max(0, (78 - comp.height) // 2)))

        st = m.get("stats") or {}
        if m["category"] == "suit":
            line = f"ARM {st['armor']:.0f} · STR +{st['strength']} · SPD {st['speed']:+.2f} · V-RES {int(round(st['vres']*100))}%"
        else:
            line = f"Support Power {st.get('power_mult',1.0):.2f}x · {m.get('origin','')}"
        d.text((x + 12, y + tile_h - 24), line, font=font(12), fill=DIM)

    out = os.path.join(C.DOCS_IMG, "suits_pets_showcase.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK suits & pets showcase -> {out} ({W}x{H})")


def render_zombies_showcase(manifest, smap):
    zombies = [m for m in manifest if m["category"] == "zombie"]
    pad = 18
    tile_w, tile_h = 390, 178
    W = pad * 2 + 3 * tile_w
    H = 92 + tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 72], fill=(24, 30, 40))
    d.text((pad, 14), "3 Iconic Sector-07 Infected & Apex Boss (Anomaly-00 Mutations)", font=font(23), fill=TXT)
    d.text((pad, 46), "Precinct-9 Shield Husk • Orphanage Sump Trooper • Subject-00 'Overlord Dreadnought' (1050 HP)", font=font(13), fill=RED)

    for idx, z in enumerate(zombies):
        x = pad + idx * tile_w
        y = 88
        is_boss = z["res_key"].endswith("overlord")
        outline = VIOLET if is_boss else LINE
        fill = (38, 22, 34) if is_boss else PANEL
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=fill, outline=outline, width=2)
        d.text((x + 14, y + 10), z["title"], font=font(16), fill=AMBER if is_boss else TXT)
        tag = "APEX BOSS" if is_boss else f"Day {z['day']}+"
        d.text((x + tile_w - 18 - d.textlength(tag, font=font(12)), y + 12), tag, font=font(12), fill=VIOLET if is_boss else MINT)

        fns = sorted_part_files(smap, z["res_key"])
        comp = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, gap=6, max_parts=4), 175, 102)
        img.alpha_composite(comp, (x + 14, y + 40 + max(0, (96 - comp.height) // 2)))

        st = z["stats"]
        sx = x + 204
        d.text((sx, y + 44), f"HP:    {st['health']:.0f}", font=font(14), fill=TXT)
        d.text((sx, y + 66), f"DMG:   {st['damage']:.1f}", font=font(14), fill=DIM)
        d.text((sx, y + 88), f"Gold:  ${st['money']}", font=font(14), fill=AMBER)
        d.text((sx, y + 110), f"Speed: {st.get('speed', 1.0):.2f} ({z.get('scale', 1.0):.2f}x)", font=font(12), fill=DIM)
        d.text((x + 14, y + tile_h - 26), z.get("origin", ""), font=font(12), fill=VIOLET if is_boss else MINT)

    out = os.path.join(C.DOCS_IMG, "zombies_showcase.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK zombies showcase -> {out} ({W}x{H})")


def render_banner():
    W, H = 1280, 440
    img = Image.new("RGBA", (W, H), (11, 15, 22, 255))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 32):
        d.line([(x, 0), (x, H)], fill=(18, 24, 34))
    for y in range(0, H, 32):
        d.line([(0, y), (W, y)], fill=(18, 24, 34))

    picks = [
        (C.SPRITE_DIR, "tactitan_body.png"),
        (C.SPRITE_DIR, "tacrail_body.png"),
        (C.ELITE_SPRITE_DIR, "expironclad_body.png"),
        (C.ELITE_SPRITE_DIR, "expfalcon_body.png"),
        (C.SPRITE_DIR, "tachyperion_body.png"),
    ]
    y = 24
    x0 = 762
    for i, (folder, fn) in enumerate(picks):
        im = Image.open(os.path.join(folder, fn)).convert("RGBA")
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        img.alpha_composite(im, (x0 + (i % 2) * 26, y))
        y += im.height + 16

    mx = 1130
    for fn in ("expobsidian_128.png", "expodachi_165.png"):
        im = Image.open(os.path.join(C.ELITE_SPRITE_DIR, fn)).convert("RGBA")
        im = im.resize((im.width * 5, im.height * 5), Image.NEAREST)
        img.alpha_composite(im, (mx, 56))
        mx += im.width + 24

    d.rectangle([0, 0, 735, H], fill=(11, 15, 22, 238))
    d.line([(735, 24), (735, H - 24)], fill=(54, 201, 139, 140), width=2)

    d.text((54, 40), "THEY ARE COMING  //  VAULT SITE-09 ARCHIVE", font=font(18), fill=MINT)
    d.text((52, 72), "Re-TACCED", font=font(74), fill=TXT)
    d.text((54, 166), "Curated Elite Roster  •  Off-World Lore  •  Cinematic Intro", font=font(17), fill=CYAN)
    d.text((54, 202), "68 runtime ARM64 patches  |  37 toggles  |  In-game Field Codex", font=font(16), fill=DIM)
    d.text((54, 228), "48 handcrafted TAC-10-grade entities: 22 guns, 8 melee, 6 suits, 6 tools, 3 pets, 3 elites", font=font(13), fill=DIM)

    d.rounded_rectangle([54, 282, 304, 326], radius=8, fill=(29, 77, 60), outline=GREEN, width=2)
    d.text((74, 294), "v1.30.1-v12  |  arm64", font=font(17), fill=TXT)

    d.rounded_rectangle([320, 282, 608, 326], radius=8, fill=(38, 28, 60), outline=VIOLET, width=2)
    d.text((340, 294), "100% Hand-Pixelled 2x HD", font=font(17), fill=TXT)

    d.text((54, 368), "Developed & maintained by Partypixelparty", font=font(18), fill=AMBER)

    out = os.path.join(C.DOCS_IMG, "banner.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK banner -> {out}")


def render_menu_preview(audio_count: int):
    W, H = 1220, 650
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    f_h, f_t, f_s = font(21), font(15), font(13)

    px0, py0, px1, py1 = 36, 36, 468, 614
    d.rounded_rectangle([px0, py0, px1, py1], radius=16, fill=PANEL, outline=LINE, width=2)
    d.rounded_rectangle([px0, py0, px1, py0 + 62], radius=16, fill=(32, 40, 54))
    d.text((px0 + 18, py0 + 12), "RE-TACCED MOD", font=f_h, fill=TXT)
    d.text((px0 + 18, py0 + 40), "Made by Partypixelparty  •  Active 68/68", font=font(12), fill=MINT)
    d.rounded_rectangle([px1 - 156, py0 + 12, px1 - 104, py0 + 36], radius=6, fill=(33, 54, 74))
    d.text((px1 - 144, py0 + 17), "Lore", font=font(13), fill=CYAN)
    d.rounded_rectangle([px1 - 96, py0 + 12, px1 - 16, py0 + 36], radius=6, fill=(44, 54, 68))
    d.text((px1 - 84, py0 + 17), "Settings", font=font(13), fill=TXT)

    groups = [
        ("Shop", ["Gold Multiplier", "Free Shop", "Ad-Free (Default ON)", "All Items from Day 1"]),
        ("Combat", ["God Mode", "Infinite Ammo", "Rapid Fire (3x)", "Instant Reload"]),
        ("Player", ["Player Speed", "Max Health & Strength", "Max Armor / No Backlash"]),
        ("World", ["Zombie Speed", "Zombie Freeze (0x)", "Custom Wave Size", "100% Recycle Refund"]),
    ]
    y = py0 + 76
    on = {"Ad-Free (Default ON)", "Infinite Ammo", "Instant Reload", "All Items from Day 1"}
    for g, items in groups:
        d.text((px0 + 18, y), g.upper(), font=f_s, fill=AMBER)
        y += 20
        for it in items:
            d.text((px0 + 28, y), it, font=f_t, fill=TXT)
            tx = px1 - 62
            st = it in on
            d.rounded_rectangle([tx, y + 1, tx + 38, y + 19], radius=9, fill=(54, 165, 115) if st else (64, 70, 84))
            d.ellipse([tx + (21 if st else 2), y + 3, tx + (36 if st else 17), y + 17], fill=TXT)
            y += 24
        y += 6

    rx = 516
    d.text((rx, 42), "Re-TACCED Elite Edition", font=font(28), fill=TXT)
    d.text((rx, 82), "Zero filler, zero lazy recolors. Every single entity is built to", font=f_t, fill=DIM)
    d.text((rx, 104), "the strict TAC-10 standard with from-scratch absolute stats & FX.", font=f_t, fill=DIM)
    rows = [
        ("Hand-Pixelled Guns", 22, (236, 132, 52)),
        ("Elite Melee", 8, (200, 206, 216)),
        ("Combat Suits", 6, (110, 160, 240)),
        ("Tactical Tools", 6, GREEN),
        ("Pets & Support", 3, (240, 210, 90)),
        ("Iconic Boss/Elites", 3, RED),
        ("FSB5 Audio Pool", audio_count, VIOLET),
    ]
    y = 148
    max_n = max(r[1] for r in rows)
    for name, n, col in rows:
        d.text((rx, y), name, font=font(17), fill=TXT)
        bw = max(24, int(n / max_n * 410))
        d.rounded_rectangle([rx + 190, y + 2, rx + 190 + bw, y + 24], radius=6, fill=col)
        d.text((rx + 200 + bw, y + 2), str(n), font=font(17), fill=TXT)
        y += 42

    d.line([(rx, y + 8), (W - 36, y + 8)], fill=LINE, width=2)
    d.text((rx, y + 24), "v12 Craftsmanship & Lore", font=font(20), fill=AMBER)
    notes = [
        "Every firearm has hand-pixelled 2x HD art, custom casing & 3-channel FX",
        "From-scratch absolute stats & AnimatorControllers (0 lazy multipliers)",
        "Off-world Anomaly-00 backstory (Orphanage Basement / Vault Site-09)",
        "60 FPS animated 'Re-TACCED' startup intro + in-game Site-09 Field Codex",
    ]
    for i, n in enumerate(notes):
        d.text((rx + 10, y + 58 + i * 26), "• " + n, font=f_t, fill=DIM)

    out = os.path.join(C.DOCS_IMG, "mod_menu_preview.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK mod menu preview -> {out}")


def fmt_stats(m: dict) -> str:
    cat = m["category"]
    st = m.get("stats") or {}
    if cat == "weapon":
        return f"DMG **{st.get('damage','-')}** · CAP **{st.get('capacity','-')}** · RPM **{st.get('rpm','-')}** · PEN **{st.get('penetration','-')}**"
    if cat == "melee":
        return f"DMG **{st.get('damage','-')}** · RNG **{st.get('range','-')}** · KB **{st.get('knockback','-')}**"
    if cat == "suit":
        return f"ARM **{st.get('armor','-')}** · STR **+{st.get('strength','-')}** · SPD **{st.get('speed','-')}** · V-RES **{int(round(st.get('vres',0)*100))}%**"
    if cat in ("tool", "pet"):
        pw = st.get("power_mult", 1.0)
        return f"Power **{pw:.2f}x** (vs `{st.get('base','vanilla')}`)"
    if cat == "zombie":
        sc = m.get("scale", 1.0)
        return f"HP **{st.get('health','-')}** · DMG **{st.get('damage','-')}** · Gold **${st.get('money','-')}** · SPD **{st.get('speed','-')}** · Scale **{sc:.2f}x**"
    return "-"


def md_esc(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


def build_table(items, sprite_rel, is_zombie=False):
    lines = []
    if is_zombie:
        lines.append("| Sprite | Name | Origin | Day | Stats | Lore & Field Notes |")
        lines.append("|:---:|---|---|:---:|---|---|")
    else:
        lines.append("| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |")
        lines.append("|:---:|---|---|:---:|---:|---|---|")
    for m in items:
        sp = sprite_rel[m["res_key"]]
        img_tag = f'<img src="{sp}" alt="{md_esc(m["title"])}" height="36">'
        orig = f"{m.get('faction','')}" + (f" · {m.get('origin','')}" if m.get("origin") else "")
        if is_zombie:
            lines.append(f"| {img_tag} | **{md_esc(m['title'])}** | {md_esc(m.get('origin',''))} | D{m['day']}+ | {fmt_stats(m)} | {md_esc(m.get('desc',''))} |")
        else:
            lines.append(f"| {img_tag} | **{md_esc(m['title'])}** | {md_esc(orig)} | D{m['day']} | ${m['cost']:,} | {fmt_stats(m)} | {md_esc(m.get('desc',''))} |")
    return "\n".join(lines)


def write_catalog_and_readme(manifest, sprite_rel, audio_count):
    tac_set = {"items/" + k for k in C.TAC_KEYS}
    tac_weapons = [m for m in manifest if m["res_key"] in tac_set]
    elite_weapons = [m for m in manifest if m["category"] == "weapon" and m["res_key"] not in tac_set]
    melee = [m for m in manifest if m["category"] == "melee"]
    suits = [m for m in manifest if m["category"] == "suit"]
    tools = [m for m in manifest if m["category"] == "tool"]
    pets = [m for m in manifest if m["category"] == "pet"]
    zombies = [m for m in manifest if m["category"] == "zombie"]

    sprite_rel_docs = {k: v.replace("docs/", "") for k, v in sprite_rel.items()}

    catalog = f"""# Re-TACCED — Complete 48-Entity Elite Arsenal & Lore Catalog

Every custom item, companion, suit, tool, and enemy added by **They Are Coming: Re-TACCED** (`v1.30.1-v12`, Curated Elite Edition). Zero filler, zero lazy recolors — every single entry is hand-crafted to the **TAC-10 quality benchmark** with original 2x HD pixel art, custom bullet casings & FX, dedicated animations, and from-scratch absolute stats.

> Back to [README.md](../README.md) · Read the full [Project RE-TACCED Lore Bible](../lore/LORE_BIBLE.md)

---

## 1. TAC Vault Biometric Drop-Pods (10 Prototype Weapons)

{build_table(tac_weapons, sprite_rel_docs)}

---

## 2. Sector-07 Elite Firearms & Bow (12 Hand-Pixelled Weapons)

{build_table(elite_weapons, sprite_rel_docs)}

---

## 3. Elite Melee Weapons (8)

{build_table(melee, sprite_rel_docs)}

---

## 4. Elite Combat Suits (6)

{build_table(suits, sprite_rel_docs)}

---

## 5. Tactical Tools & Traps (6)

{build_table(tools, sprite_rel_docs)}

---

## 6. Pets & Autonomous Support (3)

{build_table(pets, sprite_rel_docs)}

---

## 7. Iconic Sector-07 Infected & Overlord Dreadnought Boss (3)

{build_table(zombies, sprite_rel_docs, is_zombie=True)}
"""
    cat_path = os.path.join(ROOT, "docs", "ITEMS_CATALOG.md")
    with open(cat_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(catalog)
    print(f"OK wrote {cat_path}")

    readme = f"""![They Are Coming: Re-TACCED Banner](docs/images/banner.png)

<p align="center">
  <strong>They Are Coming: Re-TACCED (Elite Edition)</strong> — A handcrafted content expansion, runtime mod menu, off-world lore overhaul, and 60 FPS animated startup cinematic for <strong>They Are Coming: Zombie Defense 1.30.1</strong> (Android <code>arm64-v8a</code>).
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1.30.1--v12-36C98B?style=flat-square" alt="Version">
  <img src="https://img.shields.io/badge/Platform-Android%20arm64--v8a-203B52?style=flat-square" alt="Platform">
  <img src="https://img.shields.io/badge/Curated%20Elite-+48%20Handcrafted-EC8434?style=flat-square" alt="Curated Entities">
  <img src="https://img.shields.io/badge/Runtime%20Patches-68%20ARM64-6EA0F0?style=flat-square" alt="Patches">
  <img src="https://img.shields.io/badge/Custom%20Audio-{audio_count}%20FSB5%20%2B%20Intro-B482F0?style=flat-square" alt="Audio">
  <img src="https://img.shields.io/badge/License-GPL--3.0-F0B050?style=flat-square" alt="License">
</p>

---

## Table of Contents

- [Download & Install](#download--install)
- [Cinematic Startup Intro (`Re-TAC`)](#cinematic-startup-intro-re-tac)
- [World Lore: Project RE-TACCED (Origin: Unknown)](#world-lore-project-re-tacced-origin-unknown)
- [Mod Menu & Site-09 Field Codex](#mod-menu--site-09-field-codex)
- [Curated Elite Roster (+48 Handcrafted Entities)](#curated-elite-roster-48-handcrafted-entities)
  - [Full Item & Enemy Showcase (All 48 with Final Sprites, Stats & Lore)](#full-item--enemy-showcase)
- [How It Works](#how-it-works)
- [Note to OnHit Studio](#note-to-onhit-studio)
- [License](#license)

---

## Download & Install

Grab the pre-built, directly installable APK from the [latest GitHub release](https://github.com/Partypixelparty/TheyAreComing-Mod/releases/latest) (`TheyAreComing_1.30.1_Mod.apk`).

1. Uninstall the Play Store version first if it is already installed (this APK uses a different signing key).
2. Open `TheyAreComing_1.30.1_Mod.apk` on your Android device (Android 6.0+, `arm64-v8a`). Allow installs from unknown sources if prompted.
3. Launch the game and grant **"Display over other apps"** so the floating **RE-TACCED MOD** button appears.

---

## Cinematic Startup Intro (`Re-TAC`)

![Re-TAC Authentic Pixel-Art Intro Storyboard](docs/images/intro_preview.png)

Launching the game plays an **11.2-second authentic *They Are Coming* pixel-art cinematic** rendered on a crisp `320×180` virtual pixel framebuffer using the game's actual pixel fonts (`Graph-35-pix` & `DisposableDroidBB`) and a custom stereo soundtrack (`retacced_intro.wav`):

1. **Bullet-Fired Entrance:** A heavy rifle fires from off-screen left with a blocky TAC muzzle flash, smoke plume, and spinning brass shell bouncing on the asphalt — launching **`Partypixelparty`** flying in with **`Made By`** stamped cleanly above.
2. **Physics Shatter:** After a slow, weighty hold over the dusk street, fracture cracks spiderweb across the lettering before it shatters into ~200 real physics pixel chunks that tumble and bounce across the road.
3. **Anomaly-00 & `Re-TAC` Reveal:** A pale violet-cyan meteorite streaks down behind the distant St. Jude Orphanage silhouette as shadowy pixel zombies begin shuffling in — flanking weapon silhouettes lock in and the iconic blood-red, black-outlined **`Re-TAC`** logo slams in letter-by-letter with pixel blood drips.

- **100% Unity-safe:** Runs in its own isolated Android Activity (`ReTaccedIntroActivity`) *before* `UnityPlayerActivity` initializes, releasing its `AudioTrack` cleanly before FMOD starts.
- **Instant tap-to-skip & Replayable:** Tap anywhere (or press Back) to skip, toggle in **Settings**, or replay anytime from the **Lore** Codex panel.

---

## World Lore: Project RE-TACCED (Origin: Unknown)

> Read the complete archive in **[lore/LORE_BIBLE.md](lore/LORE_BIBLE.md)** or directly in-game via the **Lore** button inside the mod menu.

Neither the pathogen nor the energy powering Dr. Reedham's experimental arsenal came from Earth.

Years before Day 1, a cold, blackened meteorite — designated **Anomaly-00** — fell north of Sector-07. No ships, no invasion: just a dead, faintly humming stone veined with pale violet-cyan filaments. **Dr. Reedham** quietly sealed it inside the locked cellar beneath the abandoned **St. Jude Orphanage** (**Vault Site-09**). When its containment glass cracked, dormant non-terrestrial spores embedded in the rock triggered the outbreak — while its unstable energy fueled Reedham's basement cloning lab and ten classified weapon prototypes.

During Week 1, **Convoy RE-TACCED** (*Recovered Tactical Arsenal & Containment Cache — Emergency Directive*) tried to evacuate those **10 sealed biometric drop-pods** down Highway 9. The convoy collapsed when a live shard ruptured inside the lead armored truck, fusing **Commander Vance** inside his crimson juggernaut rig into the **Overlord Dreadnought**.

- **Why experimental & energy weapons exist:** Every morning you hold the barricade, the orphanage relay decrypts another drop-pod along Highway 9 (Days 5–16). The **Helios-50 Railgun** (Pod #04) taps a stabilized Anomaly-00 capacitor cell to punch straight through armored Riot Husks; the **Hyperion-X Pulse** (Pod #10) channels raw violet discharge from the stone's core with no earthly brass required.
- **Four Supply Lines:** Every item belongs to one of four cohesive factions — **TAC Vault**, **Ironwood Militia**, **Precinct-9 & Foundry**, and **Nightwatch Perimeter Ops** — each with integrated in-game shop lore.
- **Off-World Mutation:** The non-terrestrial strain adapts to its fallen hosts: the **Precinct-9 Shield Husk**, **Orphanage Sump Trooper**, and **Subject-00 (Overlord Dreadnought)** past Day 10.

---

## Mod Menu & Site-09 Field Codex

![RE-TACCED Mod Menu and Content Breakdown](docs/images/mod_menu_preview.png)

The floating overlay can be docked, resized, adjusted in opacity (`40%–100%`), or collapsed to a tiny dot. All toggles default to **OFF** except **Ad-Free** (ON by default), and settings persist across sessions.

- **Site-09 Field Codex (`Lore` button):** In-game declassified lore dossiers covering Anomaly-00, Convoy RE-TACCED, all 10 drop-pods, the 4 factions, Sector-07 threats, plus a one-tap **Replay Re-TACCED Intro** button.
- **Shop:** Gold Multiplier (`1x–10000x`), Free Shop, Unlimited Shop Purchases (non-weapons), Kill Gold (`16x`), All Items from Day 1, Bundle Purchases (`1–250`), Ad-Free, plus instant `+1k / +10k / +100k` Gold actions.
- **Combat:** God Mode, Infinite Ammo, One-Hit Kill, Rapid Fire (`3x`), Extra Damage (`2x–500x`), No Recoil / Shake, Auto Fire, No Weapon Cooldown, Auto Pistol, Instant Reload, Infinite Penetration, Infinite Range & Burst (`1–30`), Super Knockback & Melee.
- **Player:** Player Speed (`1x–10x`), Max Health & Strength, No Vomit Damage, Infinite Kick, Super Pets (Fast Eggs), Max Armor / No Backlash.
- **World:** Infinite Traps & Barriers, Zombie Speed (`0%–300%`), Zombie Freeze (`0x`), No Zombies, Custom Wave Size (`1–100`), More Time (`4x`), No Game Over, Insta Place, Super Turret & Max 999, Infinite Placement, 100% Recycle Refund, plus **Skip Day**, **Set Day (1–9999)**, and **Nuke Zombies**.

---

## Curated Elite Roster (+48 Handcrafted Entities)

Quality over bloat. Every single one of the **48 entities** is crafted to the **TAC-10 benchmark**: original row-by-row 2x HD borderless pixel art (visually audited), custom bullet casings & 3-channel muzzle/glow/shell FX on every firearm, dedicated per-weapon `AnimatorController`s, FMOD-verified FSB5 audio, and **from-scratch hand-tuned absolute stats** (zero lazy percentage multipliers, zero duplicate recolors, zero walls/turrets clutter).

| Category | Added | Craftsmanship Highlights |
| --- | ---: | --- |
| **TAC Vault Prototypes** | 10 | Biometric drop-pod signature weapons (Days 5–16) with custom casings & FX |
| **Sector-07 Elite Firearms** | 12 | Hand-pixelled sidearms, SMG, carbines, shotguns, GPMG, .50 BMG, flamer & carbon bow |
| **Elite Melee Weapons** | 8 | Prybar, sawback bowie, sledge, bearded axe, ripper saw, odachi, Anomaly-00 katana & halberd |
| **Elite Combat Suits** | 6 | Full 2x HD custom armored ragdolls with absolute armor, strength, speed, kick & vomit resistance |
| **Tactical Tools & Traps** | 6 | Steel caltrops, telemetry wristpad, bear trap, foundry floor saw, thermite & artillery flare |
| **Pets & Support** | 3 | Sable German Shepherd K9 **Rex**, **Hawkeye Recon Drone**, and **Site-09 Auto-Mortar** |
| **Iconic Infected & Boss** | 3 | **Precinct-9 Shield Husk**, **Orphanage Sump Trooper**, and **Overlord Dreadnought** (`1050 HP`) |
| **Custom Audio** | {audio_count} + Intro | FMOD-verified FSB5 PCM16 SFX + stereo Re-TACCED cinematic soundtrack |

### Visual Showcases

#### All 22 Hand-Pixelled Weapons (10 TAC Vault + 12 Elite Firearms)
![All 22 handcrafted weapons](docs/images/weapons_showcase.png)

#### All 8 Elite Melee Weapons & 6 Tactical Tools
![All 8 elite melee weapons and 6 tools](docs/images/melee_tools_showcase.png)

#### All 6 Elite Combat Suits & 3 Pets / Support Units
![All 6 elite suits and 3 pets](docs/images/suits_pets_showcase.png)

#### All 3 Iconic Sector-07 Infected & Overlord Dreadnought Boss
![All 3 iconic Sector-07 zombies and Overlord Dreadnought](docs/images/zombies_showcase.png)

---

### Full Item & Enemy Showcase

Expand any category below to inspect **every single item's final sprite, faction, unlock day, cost, absolute stats, and in-game lore** — or browse the full standalone page in **[docs/ITEMS_CATALOG.md](docs/ITEMS_CATALOG.md)**.

<details open>
<summary><strong>TAC Vault Biometric Drop-Pods — 10 Prototype Weapons</strong></summary>

{build_table(tac_weapons, sprite_rel)}

</details>

<details>
<summary><strong>Sector-07 Elite Firearms & Bow — 12 Hand-Pixelled Weapons</strong></summary>

{build_table(elite_weapons, sprite_rel)}

</details>

<details>
<summary><strong>Elite Melee Weapons — 8 Items</strong></summary>

{build_table(melee, sprite_rel)}

</details>

<details>
<summary><strong>Elite Combat Suits — 6 Items</strong></summary>

{build_table(suits, sprite_rel)}

</details>

<details>
<summary><strong>Tactical Tools & Traps — 6 Items</strong></summary>

{build_table(tools, sprite_rel)}

</details>

<details>
<summary><strong>Pets & Autonomous Support — 3 Companions</strong></summary>

{build_table(pets, sprite_rel)}

</details>

<details>
<summary><strong>Iconic Sector-07 Infected & Overlord Dreadnought — 3 Enemies</strong></summary>

{build_table(zombies, sprite_rel, is_zombie=True)}

</details>

---

## How It Works

- **Original Binary Integrity:** The shipped `libil2cpp.so` is kept **byte-for-byte identical** to the original Play Store game. At startup, `ModApp` loads `libmodtac.so` (16 KB ELF page-aligned), verifies every original ARM64 word before writing, installs the 68 runtime patches and code caves (`0x2439400..0x2439738`), and polls `mod_config.txt` every 250 ms.
- **Asset & Lore Pipeline:** All 48 handcrafted entities, 2x HD multi-bucket sprite atlases, per-weapon `AnimatorController`s, FMOD-verified FSB5 `.resource` clips, Anomaly-00 lore (`lore/item_lore.json`), and the Re-TACCED intro audio (`intro/gen_intro_audio.py`) are built reproducibly via `workflow/build_all.py`.
- **Clean Repo Policy:** No copyrighted game binaries or original APKs are stored in this repository. See **[BUILDING.md](BUILDING.md)** to build the APK yourself from your own copy of the game.

---

## Note to OnHit Studio

Hey OnHit Studio, if anyone from the team ever stumbles across this repo: I got banned from your Discord server several years ago and honestly can't remember the reason anymore XD. If you feel like unbanning me, I'd love to hang out in the server again, and maybe we could even talk about working together as a dev on something.

---

## License

This project is licensed under the **GNU General Public License v3.0**. See [LICENSE](LICENSE) for the full text.

Developed and maintained by **Partypixelparty**.
"""
    readme_path = os.path.join(ROOT, "README.md")
    with open(readme_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)
    print(f"OK wrote {readme_path}")


def main():
    manifest = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    smap = json.load(open(SMAP_PATH, encoding="utf-8"))
    audio_man = json.load(open(AUDIO_MAN_PATH, encoding="utf-8"))
    audio_count = len(audio_man)
    sprite_rel = export_all_sprites(manifest, smap)
    render_weapons_showcase(manifest)
    render_melee_tools_showcase(manifest, smap)
    render_suits_pets_showcase(manifest, smap)
    render_zombies_showcase(manifest, smap)
    render_banner()
    render_menu_preview(audio_count)
    write_catalog_and_readme(manifest, sprite_rel, audio_count)


if __name__ == "__main__":
    main()

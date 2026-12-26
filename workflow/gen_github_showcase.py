# -*- coding: utf-8 -*-
"""Generate all Re-TACCED GitHub showcase assets, individual 143 item sprites,
zombies showcase, updated banner & mod menu preview, docs/ITEMS_CATALOG.md, and README.md.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402
import gen_custom_items as TAC  # noqa: E402
from draw_expansion_sprites import compose, font, layout  # noqa: E402

SPRITES_OUT = os.path.join(C.DOCS_IMG, "sprites")
MANIFEST_PATH = os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json")
LORE_PATH = os.path.join(ROOT, "lore", "item_lore.json")
SMAP_PATH = os.path.join(C.EXP_SPRITE_DIR, "sprite_map.json")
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
RED = (240, 96, 96)

TAC_SPRITE_PARTS = {
    "items/tacvortex":   ["tacvortex_body", "tacvortex_mag"],
    "items/tacbreach":   ["tacbreach_body", "tacbreach_pump"],
    "items/tacaegis":    ["tacaegis_body", "tacaegis_mag"],
    "items/tacrail":     ["tacrail_body", "tacrail_mag"],
    "items/tacspectre":  ["tacspectre_body", "tacspectre_mag"],
    "items/tacwraith":   ["tacwraith_body", "tacwraith_mag"],
    "items/tactitan":    ["tactitan_body", "tactitan_mag"],
    "items/tacphantom":  ["tacphantom_body", "tacphantom_mag"],
    "items/tacnova":     ["tacnova_body", "tacnova_mag"],
    "items/tachyperion": ["tachyperion_body", "tachyperion_mag"],
}


def trim_alpha(im: Image.Image) -> Image.Image:
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def fit_box(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    im = trim_alpha(im)
    w, h = im.size
    if w == 0 or h == 0:
        return im
    # Nearest-neighbor integer upscaling where possible for razor-sharp pixel art
    scale = min(max_w / w, max_h / h)
    if scale >= 1.0:
        k = max(1, int(scale))
        nw, nh = w * k, h * k
    else:
        nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    return im.resize((nw, nh), Image.NEAREST)


def render_tinted_zombie_icon(base_obj: C.Base, pal_name: str, is_spitter: bool) -> Image.Image:
    """Render a crisp 2x pixel zombie torso/head bust for zombies that only tint sharedassets0 limbs."""
    rgb = C.PAL[pal_name][0]
    acc = C.PAL[pal_name][1]
    # Build clean 16x22 pixel-art zombie silhouette tinted with the exact expansion palette
    w, h = 16, 22
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    skin = (
        int(115 * (0.55 + 0.45 * rgb[0] / 255.0)),
        int(142 * (0.55 + 0.45 * rgb[1] / 255.0)),
        int(108 * (0.55 + 0.45 * rgb[2] / 255.0)),
        255,
    )
    skin_d = (max(0, skin[0] - 28), max(0, skin[1] - 28), max(0, skin[2] - 24), 255)
    shirt = (rgb[0], rgb[1], rgb[2], 255)
    shirt_d = (max(0, rgb[0] - 32), max(0, rgb[1] - 32), max(0, rgb[2] - 32), 255)
    glow = (acc[0], acc[1], acc[2], 255)
    pants = (44, 48, 56, 255)
    # Head
    for y in range(2, 8):
        for x in range(5, 11):
            px[x, y] = skin if x < 9 else skin_d
    # Eyes / jaw
    px[9, 4] = glow
    px[7, 4] = glow
    if is_spitter:
        for x in range(6, 10):
            px[x, 6] = (145, 226, 68, 255)
        px[8, 7] = (145, 226, 68, 255)
    else:
        for x in range(6, 10):
            px[x, 6] = (165, 36, 36, 255)
    # Torso + outstretched arms
    for y in range(8, 15):
        for x in range(4, 12):
            px[x, y] = shirt if y < 13 else shirt_d
    for x in range(11, 15):
        px[x, 9] = skin
        px[x, 10] = skin_d
    if is_spitter:
        px[6, 10] = (145, 226, 68, 255)
        px[7, 11] = (145, 226, 68, 255)
    else:
        px[5, 10] = (186, 44, 48, 255)
        px[9, 11] = (186, 44, 48, 255)
    # Legs
    for y in range(15, 21):
        for x in (5, 6, 9, 10):
            px[x, y] = pants
    return im.resize((w * 3, h * 3), Image.NEAREST)


def export_all_sprites(manifest, smap):
    os.makedirs(SPRITES_OUT, exist_ok=True)
    # Clean old files
    for fn in os.listdir(SPRITES_OUT):
        if fn.endswith(".png"):
            os.remove(os.path.join(SPRITES_OUT, fn))

    z_pal = {"zombies/" + C.exp_res_suffix(e[0]): e[3] for e in C.Z}
    b = C.Base()
    saved = {}

    for m in manifest:
        rk = m["res_key"]
        cat = m["category"]
        slug = rk.replace("/", "_")
        out_path = os.path.join(SPRITES_OUT, f"{slug}.png")

        if rk in TAC_SPRITE_PARTS:
            # Show body sprite (clean crisp horizontal weapon)
            body = Image.open(os.path.join(C.SPRITE_DIR, TAC_SPRITE_PARTS[rk][0] + ".png")).convert("RGBA")
            im = fit_box(body, 148, 52)
        elif rk in smap:
            if cat == "weapon":
                # Pick primary weapon body sprite (largest sprite) for clean table preview
                parts = [Image.open(os.path.join(C.EXP_SPRITE_DIR, fn)).convert("RGBA")
                         for fn in smap[rk]["sprites"].values()]
                parts.sort(key=lambda x: x.width * x.height, reverse=True)
                im = fit_box(parts[0], 148, 52)
            elif cat in ("melee", "tool"):
                im = fit_box(compose(rk, smap[rk], z=2, max_parts=3), 96, 60)
            elif cat in ("suit", "pet"):
                im = fit_box(compose(rk, smap[rk], z=2, max_parts=4), 120, 56)
            else:
                im = fit_box(compose(rk, smap[rk], z=2, max_parts=4), 116, 62)
        else:
            # Fallback for non-DogClaf zombies (bilespitter, feralrunner)
            pal = z_pal.get(rk, "olive")
            im = render_tinted_zombie_icon(b, pal, is_spitter=("spitter" in rk))

        im.save(out_path, optimize=True)
        saved[rk] = f"docs/images/sprites/{slug}.png"

    assert len(saved) == 143, f"expected 143 exported sprites, got {len(saved)}"
    print(f"OK exported all {len(saved)} individual sprites -> {SPRITES_OUT}")
    return saved


def render_zombies_showcase(manifest, sprite_rel):
    zombies = [m for m in manifest if m["category"] == "zombie"]
    cols = 4
    pad = 18
    tile_w, tile_h = 300, 142
    rows = (len(zombies) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 92 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 72], fill=(24, 30, 40))
    d.text((pad, 14), "Sector-07 Infected & Boss Roster (13 New Enemies)", font=font(24), fill=TXT)
    d.text((pad, 46), "12 Highway-9 / Precinct-9 / Foundry variants + Subject-00 'Overlord Dreadnought' (2.5x HP, 4x bounty)", font=font(13), fill=RED)

    for idx, z in enumerate(zombies):
        r, c = divmod(idx, cols)
        x = pad + c * tile_w
        y = 88 + r * tile_h
        is_boss = z["res_key"].endswith("overlord")
        outline = RED if is_boss else LINE
        fill = (42, 24, 28) if is_boss else PANEL
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=fill, outline=outline, width=2)
        title_col = AMBER if is_boss else TXT
        d.text((x + 12, y + 8), z["title"], font=font(15), fill=title_col)
        tag = "APEX BOSS" if is_boss else f"Day {z['day']}+"
        d.text((x + tile_w - 16 - d.textlength(tag, font=font(12)), y + 10), tag, font=font(12), fill=RED if is_boss else MINT)

        sp = Image.open(os.path.join(ROOT, sprite_rel[z["res_key"]])).convert("RGBA")
        sp = fit_box(sp, 110, 66)
        img.alpha_composite(sp, (x + 14, y + 36))

        st = z["stats"]
        sx = x + 136
        d.text((sx, y + 38), f"HP:    {st['health']:.0f}", font=font(13), fill=TXT)
        d.text((sx, y + 56), f"DMG:   {st['damage']:.1f}", font=font(13), fill=DIM)
        d.text((sx, y + 74), f"Gold:  ${st['money']}", font=font(13), fill=AMBER)
        d.text((sx, y + 92), f"Speed: {st.get('speed', 1.0):.2f}  ({z.get('scale', 1.0):.2f}x)", font=font(12), fill=DIM)
        d.text((x + 12, y + 112), z.get("origin", ""), font=font(11), fill=MINT if not is_boss else AMBER)

    out = os.path.join(C.DOCS_IMG, "zombies_showcase.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK zombies showcase -> {out} ({W}x{H})")


def render_banner(smap):
    W, H = 1280, 440
    img = Image.new("RGBA", (W, H), (11, 15, 22, 255))
    d = ImageDraw.Draw(img)
    for x in range(0, W, 32):
        d.line([(x, 0), (x, H)], fill=(18, 24, 34))
    for y in range(0, H, 32):
        d.line([(0, y), (W, y)], fill=(18, 24, 34))

    # Showcase rack on right
    tac = ["tactitan_body", "tacrail_body", "tacvortex_body", "tachyperion_body", "tacnova_body"]
    y = 26
    x0 = 765
    for i, n in enumerate(tac):
        im = Image.open(os.path.join(C.SPRITE_DIR, n + ".png")).convert("RGBA")
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        img.alpha_composite(im, (x0 + (i % 2) * 28, y))
        y += im.height + 16

    mx = 1115
    for res in ("items/expexecutioner", "items/expcolossus"):
        if res in smap:
            im = compose(res, smap[res], z=2, max_parts=3)
            if im.height > H - 64:
                im = im.resize((max(1, im.width * (H - 64) // im.height), H - 64), Image.NEAREST)
            img.alpha_composite(im, (mx, 34))
            mx += im.width + 20

    # Left hero block
    d.rectangle([0, 0, 735, H], fill=(11, 15, 22, 238))
    d.line([(735, 24), (735, H - 24)], fill=(54, 201, 139, 140), width=2)

    d.text((54, 42), "THEY ARE COMING  //  SECTOR-07 EXPANSION", font=font(18), fill=MINT)
    d.text((52, 74), "Re-TACCED", font=font(74), fill=TXT)
    d.text((54, 168), "Mod Menu  •  +143 Entities  •  Site-09 Lore  •  Cinematic Intro", font=font(17), fill=CYAN)
    d.text((54, 204), "68 runtime ARM64 patches  |  37 toggles  |  In-game Field Codex", font=font(16), fill=DIM)
    d.text((54, 230), "65 guns, 23 melee, 14 suits, 20 tools, 8 pets, 13 zombies + Overlord", font=font(15), fill=DIM)

    # Badges
    d.rounded_rectangle([54, 282, 304, 326], radius=8, fill=(29, 77, 60), outline=GREEN, width=2)
    d.text((74, 294), "v1.30.1-v11  |  arm64", font=font(17), fill=TXT)

    d.rounded_rectangle([320, 282, 578, 326], radius=8, fill=(33, 54, 74), outline=CYAN, width=2)
    d.text((340, 294), "100% Custom 2x HD Art", font=font(17), fill=TXT)

    d.text((54, 368), "Developed & maintained by Partypixelparty", font=font(18), fill=AMBER)

    out = os.path.join(C.DOCS_IMG, "banner.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK banner -> {out}")


def render_menu_preview(audio_count: int):
    W, H = 1220, 650
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    f_h, f_t, f_s = font(21), font(15), font(13)

    # Left: Phone-style overlay panel mockup
    px0, py0, px1, py1 = 36, 36, 468, 614
    d.rounded_rectangle([px0, py0, px1, py1], radius=16, fill=PANEL, outline=LINE, width=2)
    d.rounded_rectangle([px0, py0, px1, py0 + 62], radius=16, fill=(32, 40, 54))
    d.text((px0 + 18, py0 + 12), "RE-TACCED MOD", font=f_h, fill=TXT)
    d.text((px0 + 18, py0 + 40), "Made by Partypixelparty  •  Active 68/68", font=font(12), fill=MINT)
    # Lore + Settings chips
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

    # Right: Breakdown
    rx = 516
    d.text((rx, 42), "What Re-TACCED adds", font=font(28), fill=TXT)
    d.text((rx, 82), "Single signed APK. Original libil2cpp.so stays byte-identical;", font=f_t, fill=DIM)
    d.text((rx, 104), "all 68 ARM64 patches apply dynamically via libmodtac.so at runtime.", font=f_t, fill=DIM)
    rows = [
        ("Firearms & Bows", 65, (236, 132, 52)),
        ("Custom Audio", audio_count, (180, 130, 240)),
        ("Melee Weapons", 23, (200, 206, 216)),
        ("Tactical Tools", 20, GREEN),
        ("Combat Suits", 14, (110, 160, 240)),
        ("Infected & Boss", 13, RED),
        ("Pets & Support", 8, (240, 210, 90)),
    ]
    y = 148
    max_n = max(r[1] for r in rows)
    for name, n, col in rows:
        d.text((rx, y), name, font=font(17), fill=TXT)
        bw = max(24, int(n / max_n * 420))
        d.rounded_rectangle([rx + 180, y + 2, rx + 180 + bw, y + 24], radius=6, fill=col)
        d.text((rx + 190 + bw, y + 2), str(n), font=font(17), fill=TXT)
        y += 42

    d.line([(rx, y + 8), (W - 36, y + 8)], fill=LINE, width=2)
    d.text((rx, y + 24), "v11 Polish & Architecture", font=font(20), fill=AMBER)
    notes = [
        "60 FPS animated 'Re-TACCED' startup cinematic with custom stereo soundtrack",
        "In-game Vault Site-09 Field Codex (Lore button) + Replay Intro button",
        "All 143 entities wired with cohesive Project RE-TACCED world lore",
        "100% independent 2x HD atlases, per-gun AnimatorControllers & FSB5 audio",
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
        img_tag = f'<img src="{sp}" alt="{md_esc(m["title"])}" height="34">'
        orig = f"{m.get('faction','')}" + (f" · {m.get('origin','')}" if m.get("origin") else "")
        if is_zombie:
            lines.append(f"| {img_tag} | **{md_esc(m['title'])}** | {md_esc(m.get('origin',''))} | D{m['day']}+ | {fmt_stats(m)} | {md_esc(m.get('desc',''))} |")
        else:
            lines.append(f"| {img_tag} | **{md_esc(m['title'])}** | {md_esc(orig)} | D{m['day']} | ${m['cost']:,} | {fmt_stats(m)} | {md_esc(m.get('desc',''))} |")
    return "\n".join(lines)


def write_catalog_and_readme(manifest, sprite_rel, audio_count):
    tac_set = {"items/" + k for k in C.TAC_KEYS}
    tac_weapons = [m for m in manifest if m["res_key"] in tac_set]
    exp_weapons = [m for m in manifest if m["category"] == "weapon" and m["res_key"] not in tac_set]
    melee = [m for m in manifest if m["category"] == "melee"]
    suits = [m for m in manifest if m["category"] == "suit"]
    tools = [m for m in manifest if m["category"] == "tool"]
    pets = [m for m in manifest if m["category"] == "pet"]
    zombies = [m for m in manifest if m["category"] == "zombie"]

    # Helper with relative path adjustment for docs/ITEMS_CATALOG.md (lives inside docs/)
    sprite_rel_docs = {k: v.replace("docs/", "") for k, v in sprite_rel.items()}

    catalog = f"""# Re-TACCED — Complete 143-Entity Arsenal & Lore Catalog

Every custom item, companion, suit, tool, and enemy added by **They Are Coming: Re-TACCED** (`v1.30.1-v11`), showing its final 2x HD pixel-art sprite, supply faction, unlock day, cost, exact in-game stats, and integrated Vault Site-09 lore.

> Back to [README.md](../README.md) · Read the full [Project RE-TACCED Lore Bible](../lore/LORE_BIBLE.md)

---

## 1. TAC Vault Biometric Drop-Pods (10 Prototype Weapons)

{build_table(tac_weapons, sprite_rel_docs)}

---

## 2. Sector-07 Firearms & Bows (55 Weapons)

{build_table(exp_weapons, sprite_rel_docs)}

---

## 3. Melee Weapons (23)

{build_table(melee, sprite_rel_docs)}

---

## 4. Combat Suits (14)

{build_table(suits, sprite_rel_docs)}

---

## 5. Tactical Tools & Traps (20)

{build_table(tools, sprite_rel_docs)}

---

## 6. Pets & Autonomous Support (8)

{build_table(pets, sprite_rel_docs)}

---

## 7. Sector-07 Infected & Overlord Dreadnought Boss (13)

{build_table(zombies, sprite_rel_docs, is_zombie=True)}
"""
    cat_path = os.path.join(ROOT, "docs", "ITEMS_CATALOG.md")
    with open(cat_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(catalog)
    print(f"OK wrote {cat_path}")

    readme = f"""![They Are Coming: Re-TACCED Banner](docs/images/banner.png)

<p align="center">
  <strong>They Are Coming: Re-TACCED</strong> — A full-scale content expansion, runtime mod menu, world-lore overhaul, and animated startup cinematic for <strong>They Are Coming: Zombie Defense 1.30.1</strong> (Android <code>arm64-v8a</code>).
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1.30.1--v11-36C98B?style=flat-square" alt="Version">
  <img src="https://img.shields.io/badge/Platform-Android%20arm64--v8a-203B52?style=flat-square" alt="Platform">
  <img src="https://img.shields.io/badge/New%20Entities-+143-EC8434?style=flat-square" alt="New Entities">
  <img src="https://img.shields.io/badge/Runtime%20Patches-68%20ARM64-6EA0F0?style=flat-square" alt="Patches">
  <img src="https://img.shields.io/badge/Custom%20Audio-{audio_count}%20FSB5%20%2B%20Intro-B482F0?style=flat-square" alt="Audio">
  <img src="https://img.shields.io/badge/License-GPL--3.0-F0B050?style=flat-square" alt="License">
</p>

---

## Table of Contents

- [Download & Install](#download--install)
- [Cinematic Startup Intro (Re-TACCED)](#cinematic-startup-intro-re-tacced)
- [World Lore: Project RE-TACCED](#world-lore-project-re-tacced)
- [Mod Menu & Site-09 Field Codex](#mod-menu--site-09-field-codex)
- [Content Expansion (+143 Entities)](#content-expansion-143-entities)
  - [Full Item & Enemy Showcase (All 143 with Sprites, Stats & Lore)](#full-item--enemy-showcase)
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

## Cinematic Startup Intro (`Re-TACCED`)

![Re-TACCED Cinematic Intro Storyboard](docs/images/intro_preview.png)

Launching the game now plays a custom **60 FPS hardware-accelerated cinematic intro** with a **synthesized stereo soundtrack** (`retacced_intro.wav`), animated radar sweep, actual 2x HD pixel-art weapon fly-by, cyan railgun charge beam, and metallic **Re-TACCED** title slam.

- **100% Unity-safe:** Runs in its own isolated Android Activity (`ReTaccedIntroActivity`) *before* `UnityPlayerActivity` initializes, cleanly releasing its `AudioTrack` before FMOD starts.
- **Instant tap-to-skip:** Tap anywhere (or press Back) to jump straight into the game.
- **Toggleable & Replayable:** Toggle startup playback on/off in **Settings**, or rewatch it anytime from the in-game **Lore (Site-09 Codex)** panel.

---

## World Lore: Project RE-TACCED (Origin: Unknown)

> Read the complete archive in **[lore/LORE_BIBLE.md](lore/LORE_BIBLE.md)** or directly in-game via the **Lore** button inside the mod menu.

Neither the pathogen nor the energy powering Dr. Reedham's experimental arsenal came from Earth.

Years before Day 1, a cold, blackened meteorite — designated **Anomaly-00** — fell north of Sector-07. No ships, no invasion: just a dead, faintly humming stone veined with pale violet-cyan filaments. **Dr. Reedham** quietly sealed it inside the locked cellar beneath the abandoned **St. Jude Orphanage** (**Vault Site-09**). When its containment glass cracked, dormant non-terrestrial spores embedded in the rock triggered the outbreak — while its unstable energy fueled Reedham's basement cloning lab and ten classified weapon prototypes.

During Week 1, **Convoy RE-TACCED** (*Recovered Tactical Arsenal & Containment Cache — Emergency Directive*) tried to evacuate those **10 sealed biometric drop-pods** down Highway 9. The convoy collapsed when a live shard ruptured inside the lead armored truck, fusing **Commander Vance** inside his crimson juggernaut rig into the **Overlord Dreadnought**.

- **Why experimental & energy weapons exist:** Every morning you hold the barricade, the orphanage relay decrypts another drop-pod along Highway 9 (Days 5–16). The **Helios-50 Railgun** (Pod #04) taps a stabilized Anomaly-00 capacitor cell to punch straight through armored Riot Husks; the **Hyperion-X Pulse** (Pod #10) channels raw violet discharge from the stone's core with no earthly brass required.
- **Four Supply Lines:** Every item in the shop belongs to one of four grounded factions — **TAC Vault**, **Ironwood Militia**, **Precinct-9 & Foundry**, and **Nightwatch Perimeter Ops** — each with integrated in-game lore.
- **Off-World Mutation:** The non-terrestrial strain adapts to its fallen hosts across Highway 9, the Orphanage Sump, Foundry District, and Precinct-9 — culminating in **Subject-00 (Overlord Dreadnought)** past Day 10.

---

## Mod Menu & Site-09 Field Codex

![RE-TACCED Mod Menu and Content Breakdown](docs/images/mod_menu_preview.png)

The floating overlay can be docked, resized, adjusted in opacity (`40%–100%`), or collapsed to a tiny dot. All toggles default to **OFF** except **Ad-Free** (ON by default), and settings persist across sessions.

- **Site-09 Field Codex (`Lore` button):** In-game declassified lore dossiers covering Convoy RE-TACCED, all 10 drop-pods, the 4 factions, Sector-07 threats, plus a one-tap **Replay Re-TACCED Intro** button.
- **Shop:** Gold Multiplier (`1x–10000x`), Free Shop, Unlimited Shop Purchases (non-weapons), Kill Gold (`16x`), All Items from Day 1, Bundle Purchases (`1–250`), Ad-Free, plus instant `+1k / +10k / +100k` Gold actions.
- **Combat:** God Mode, Infinite Ammo, One-Hit Kill, Rapid Fire (`3x`), Extra Damage (`2x–500x`), No Recoil / Shake, Auto Fire, No Weapon Cooldown, Auto Pistol, Instant Reload, Infinite Penetration, Infinite Range & Burst (`1–30`), Super Knockback & Melee.
- **Player:** Player Speed (`1x–10x`), Max Health & Strength, No Vomit Damage, Infinite Kick, Super Pets (Fast Eggs), Max Armor / No Backlash.
- **World:** Infinite Traps & Barriers, Zombie Speed (`0%–300%`), Zombie Freeze (`0x`), No Zombies, Custom Wave Size (`1–100`), More Time (`4x`), No Game Over, Insta Place, Super Turret & Max 999, Infinite Placement, 100% Recycle Refund, plus **Skip Day**, **Set Day (1–9999)**, and **Nuke Zombies**.

---

## Content Expansion (+143 Entities)

Every custom entity uses **100% independent 2x HD borderless pixel-art atlases**, dedicated `AnimatorController` state machines (full-magazine firing & reload animations work cleanly on every gun), custom FMOD-verified FSB5 PCM16 audio clips, and balanced day-by-day shop progression. No walls or turrets clutter the tool roster.

| Category | Added | Highlights |
| --- | ---: | --- |
| **TAC Vault Prototypes** | 10 | Biometric drop-pod signature weapons (Days 5–16) with custom shells & FX |
| **Firearms & Bows** | 55 | Sidearms, SMGs, rifles, DMRs, shotguns, LMGs, launchers, flamers & bows |
| **Melee Weapons** | 23 | Knives, crowbars, bats, axes, katanas, broadswords, polearms & trench shovel |
| **Combat Suits** | 14 | Rebalanced armor, carry strength, speed, kick & vomit resistance |
| **Tools & Traps** | 20 | Grenades, mines, caltrops, buzzsaw, thermite, flares, wristpad & rations |
| **Pets & Support** | 8 | Guard dogs, golden hen, arctic tiger, quad-drone, sentry bot, mortar & bear |
| **Infected & Boss** | 13 | 12 Sector-07 variants + scaled-up **Overlord Dreadnought** boss (`2.5x` HP) |
| **Custom Audio** | {audio_count} + Intro | FMOD-verified FSB5 PCM16 SFX + stereo Re-TACCED cinematic soundtrack |

### Visual Showcases

#### All 65 Custom Weapons
![All 65 custom weapons](docs/images/weapons_showcase.png)

#### All 23 Melee Weapons & 20 Tactical Tools
![All 23 melee weapons and 20 tools](docs/images/melee_tools_showcase.png)

#### All 14 Combat Suits, 8 Pets & Support Units
![All 14 suits and 8 pets](docs/images/suits_pets_showcase.png)

#### All 13 Sector-07 Infected & Overlord Dreadnought Boss
![All 13 Sector-07 zombies and Overlord Dreadnought](docs/images/zombies_showcase.png)

---

### Full Item & Enemy Showcase

Expand any category below to inspect **every single item's final sprite, faction, unlock day, cost, stats, and in-game lore description** — or browse the full standalone page in **[docs/ITEMS_CATALOG.md](docs/ITEMS_CATALOG.md)**.

<details>
<summary><strong>TAC Vault Biometric Drop-Pods — 10 Prototype Weapons</strong></summary>

{build_table(tac_weapons, sprite_rel)}

</details>

<details>
<summary><strong>Sector-07 Firearms & Bows — 55 Weapons</strong></summary>

{build_table(exp_weapons, sprite_rel)}

</details>

<details>
<summary><strong>Melee Weapons — 23 Items</strong></summary>

{build_table(melee, sprite_rel)}

</details>

<details>
<summary><strong>Combat Suits — 14 Items</strong></summary>

{build_table(suits, sprite_rel)}

</details>

<details>
<summary><strong>Tactical Tools & Traps — 20 Items</strong></summary>

{build_table(tools, sprite_rel)}

</details>

<details>
<summary><strong>Pets & Autonomous Support — 8 Companions</strong></summary>

{build_table(pets, sprite_rel)}

</details>

<details>
<summary><strong>Sector-07 Infected & Overlord Dreadnought — 13 Enemies</strong></summary>

{build_table(zombies, sprite_rel, is_zombie=True)}

</details>

---

## How It Works

- **Original Binary Integrity:** The shipped `libil2cpp.so` is kept **byte-for-byte identical** to the original Play Store game. At startup, `ModApp` loads `libmodtac.so` (16 KB ELF page-aligned), locates `libil2cpp.so` in memory, verifies every original ARM64 word before writing, installs the 68 runtime patches and code caves (`0x2439400..0x2439738`), and polls `mod_config.txt` every 250 ms.
- **Asset & Lore Pipeline:** All 143 custom entities, 2x HD multi-bucket sprite atlases, per-weapon `AnimatorController`s, FMOD-verified FSB5 `.resource` clips, Vault Site-09 lore (`lore/item_lore.json`), and the Re-TACCED intro audio (`intro/gen_intro_audio.py`) are built reproducibly via `workflow/build_all.py`.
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
    render_zombies_showcase(manifest, sprite_rel)
    render_banner(smap)
    render_menu_preview(audio_count)
    write_catalog_and_readme(manifest, sprite_rel, audio_count)


if __name__ == "__main__":
    main()

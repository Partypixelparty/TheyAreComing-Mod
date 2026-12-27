# -*- coding: utf-8 -*-
"""Generate ALL 106-Entity Re-TAC GitHub showcase assets (v1.30.1-v13):
  - 106 individual final 2x HD sprites in docs/images/sprites/
  - docs/images/weapons_showcase.png     (all 46 hand-pixelled weapons + mags + casings)
  - docs/images/melee_tools_showcase.png (all 20 melee + 14 tools)
  - docs/images/suits_pets_showcase.png  (all 12 combat suits + 3 pets/support)
  - docs/images/zombies_showcase.png     (all 11 realistic lore-integrated zombies & boss)
  - docs/images/banner.png & docs/images/mod_menu_preview.png
  - docs/ITEMS_CATALOG.md & brand-new README.md
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402
from draw_elite_weapons import make  # noqa: E402

SPRITES_OUT = os.path.join(C.DOCS_IMG, "sprites")
MANIFEST_PATH = os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json")
SMAP_PATH = os.path.join(C.ELITE_SPRITE_DIR, "elite_sprite_map.json")
AUDIO_MAN_PATH = os.path.join(C.AUDIO_DIR, "audio_manifest.json")

BG = (15, 19, 25)
PANEL = (25, 31, 41)
LINE = (46, 56, 72)
TXT = (232, 238, 246)
DIM = (148, 160, 176)
GREEN = (54, 201, 139)
MINT = (124, 240, 190)
AMBER = (240, 176, 80)
CYAN = (96, 229, 255)
RED = (218, 74, 74)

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
    "items/expp9":         ["expp9_body", "expp9_mag", "expp9_shell"],
    "items/expsheriff":    ["expsheriff_body", "expsheriff_cock", "expsheriff_shell"],
    "items/expchicago":    ["expchicago_body", "expchicago_mag", "expchicago_shell"],
    "items/expbasilisk":   ["expbasilisk_body", "expbasilisk_mag", "expbasilisk_shell"],
    "items/expgoliath":    ["expgoliath_body", "expgoliath_mag", "expgoliath_shell"],
    "items/expfalcon":     ["expfalcon_body", "expfalcon_mag", "expfalcon_shell"],
    "items/expmarauder":   ["expmarauder_body", "expmarauder_cock", "expmarauder_shell"],
    "items/expural":       ["expural_body", "expural_mag", "expural_shell"],
    "items/expironwall":   ["expironwall_body", "expironwall_mag", "expironwall_shell"],
    "items/expravenbow":   ["expravenbow_icon", "expravenbow_arrow"],
    "items/expironclad":   ["expironclad_body", "expironclad_mag", "expironclad_shell"],
    "items/expdragon":     ["expdragon_body", "expdragon_head", "expdragon_mag"],
    # 24 Real-World Firearms
    "items/exprwpython":   ["rwpython_body", "rwpython_mag", "rwpython_shell"],
    "items/exprwm9a3":     ["rwm9a3_body", "rwm9a3_mag", "rwm9a3_shell"],
    "items/exprwusp45":    ["rwusp45_body", "rwusp45_mag", "rwusp45_shell"],
    "items/exprwskorpion": ["rwskorpion_body", "rwskorpion_mag", "rwskorpion_shell"],
    "items/exprwmp7":      ["rwmp7_body", "rwmp7_mag", "rwmp7_shell"],
    "items/exprwump45":    ["rwump45_body", "rwump45_mag", "rwump45_shell"],
    "items/exprwppsh41":   ["rwppsh41_body", "rwppsh41_mag", "rwppsh41_shell"],
    "items/exprwsks":      ["rwsks_body", "rwsks_mag", "rwsks_shell"],
    "items/exprwenfield":  ["rwenfield_body", "rwenfield_mag", "rwenfield_shell"],
    "items/exprwwin94":    ["rwwin94_body", "rwwin94_mag", "rwwin94_shell"],
    "items/exprwg36c":     ["rwg36c_body", "rwg36c_mag", "rwg36c_shell"],
    "items/exprwfnfal":    ["rwfnfal_body", "rwfnfal_mag", "rwfnfal_shell"],
    "items/exprwfamas":    ["rwfamas_body", "rwfamas_mag", "rwfamas_shell"],
    "items/exprwasval":    ["rwasval_body", "rwasval_mag", "rwasval_shell"],
    "items/exprwm14ebr":   ["rwm14ebr_body", "rwm14ebr_mag", "rwm14ebr_shell"],
    "items/exprwspas12":   ["rwspas12_body", "rwspas12_cock", "rwspas12_shell"],
    "items/exprwithaca":   ["rwithaca_body", "rwithaca_cock", "rwithaca_shell"],
    "items/exprwwin1887":  ["rwwin1887_body", "rwwin1887_shell"],
    "items/exprwsaiga12k": ["rwsaiga12k_body", "rwsaiga12k_mag", "rwsaiga12k_shell"],
    "items/exprwrpd":      ["rwrpd_body", "rwrpd_mag", "rwrpd_shell"],
    "items/exprwmg3":      ["rwmg3_body", "rwmg3_mag", "rwmg3_shell"],
    "items/exprwsvd":      ["rwsvd_body", "rwsvd_mag", "rwsvd_shell"],
    "items/exprwm200":     ["rwm200_body", "rwm200_mag", "rwm200_shell"],
    "items/exprwm202":     ["rwm202_body", "rwm202_shell"],
    # 4 Custom-Animated Native-Density Endgame Firearms
    "items/expeghydra":    ["eg_hydra_body", "eg_hydra_mag", "eg_hydra_shell"],
    "items/expegvalkyrie": ["eg_valkyrie_icon", "eg_valkyrie_arrow"],
    "items/expegragnarok": ["eg_ragnarok_body", "eg_ragnarok_proj"],
    "items/expegaetherion":["eg_aetherion_body", "eg_aetherion_part4", "eg_aetherion_mag"],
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
    priority = (
        "_icon", "_body", "_132", "_12", "_39", "_4", "_3", "_56", "_44",
        "_52", "_57", "_210", "_200", "_31", "_243", "_139", "_165", "_191",
        "_99", "_222", "_7", "_24", "_201", "_65", "_74", "_41", "_29", "_45", "_55",
    )
    return sorted(fns, key=lambda f: (not any(k in f for k in priority), f))


def make_tinted_zombie_icon(rk: str) -> Image.Image:
    """Crisp pixel zombie portrait for the 2 non-DogClaf tinted infected (Quarantine Sprinter & Infected Paramedic)."""
    if rk == "zombies/expzmedic":
        pal = {
            "s": (132, 146, 134, 255), "d": (86, 98, 88, 255), "e": (182, 54, 48, 255),
            "c": (52, 68, 96, 255), "h": (36, 48, 70, 255), "w": (196, 202, 208, 255),
            "r": (166, 46, 46, 255), "b": (108, 122, 64, 255), "k": (34, 38, 44, 255),
        }
        rows = [
            "......ssssss......",
            ".....ssssssss.....",
            ".....sddssdds.....",
            ".....sdesseds.....",
            ".....sssbbsss.....",
            "......ssbbss......",
            ".....cccccccc.....",
            "....ccwwrwwwcc....",
            "...cccwrrrwcccc...",
            "...ssccwwrwwccs...",
            "..sssccchhhccss...",
            "..dd.cccccccc.dd..",
            ".....cccccccc.....",
            ".....hhhhhhhh.....",
            ".....hhh..hhh.....",
            ".....hhh..hhh.....",
            ".....hhh..hhh.....",
            ".....kkk..kkk.....",
        ]
    else:
        # Quarantine Sprinter (scrubs + lunging pose)
        pal = {
            "s": (138, 152, 134, 255), "d": (88, 102, 86, 255), "e": (192, 56, 48, 255),
            "c": (94, 124, 108, 255), "h": (64, 88, 76, 255), "r": (122, 34, 34, 255),
            "k": (42, 46, 52, 255),
        }
        rows = [
            ".......ssssss.....",
            "......ssssssss....",
            "......sddssdds....",
            "......sdesseds....",
            "......sssrrsss....",
            ".......ssssss.....",
            "....cccccccc......",
            "...cccrrccccc.....",
            "..ssscccccccss....",
            ".ddd.cccccc..ss...",
            ".....cchhhc.......",
            ".....cccccc.......",
            "....hhhhhhhh......",
            "...hhh....hhh.....",
            "..hhh......hhh....",
            "..kk........kk....",
            "..................",
            "..................",
        ]
    return make(rows, pal, (18, len(rows)))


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
            fns = list(smap[rk]["sprites"].values())
            im = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, max_parts=2), 120, 62)
        elif cat == "tool":
            fns = sorted_part_files(smap, rk)
            im = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, max_parts=3), 120, 60)
        elif rk == "items/exphawkeye":
            im = fit_box(Image.open(os.path.join(C.ELITE_SPRITE_DIR, "exphawkeye_132.png")).convert("RGBA"), 116, 62)
        elif rk == "items/explongbow":
            im = fit_box(Image.open(os.path.join(C.ELITE_SPRITE_DIR, "explongbow_12.png")).convert("RGBA"), 96, 62)
        elif rk in smap:
            fns = sorted_part_files(smap, rk)
            im = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, max_parts=4), 126, 62)
        else:
            im = fit_box(make_tinted_zombie_icon(rk), 72, 62)

        im.save(out_path, optimize=True)
        saved[rk] = f"docs/images/sprites/{slug}.png"

    assert len(saved) == 111, f"expected 111 exported sprites, got {len(saved)}"
    print(f"OK exported all {len(saved)} individual sprites -> {SPRITES_OUT}")
    return saved


def render_weapons_showcase(manifest):
    weapons = [m for m in manifest if m["category"] == "weapon"]
    cols = 4
    pad = 16
    tile_w, tile_h = 330, 114
    rows = (len(weapons) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 88 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 70], fill=(24, 30, 40))
    d.text((pad, 13), "All 50 Hand-Pixelled Weapons (10 TAC + 12 Elite + 24 Real-World + 4 Endgame)", font=font(21), fill=TXT)
    d.text((pad, 44), "100% native TAC PPU=16 pixel density (zero mixels) • Matte mil-spec palette • Custom casings & FX", font=font(13), fill=MINT)

    for idx, m in enumerate(weapons):
        r, c = divmod(idx, cols)
        x = pad + c * tile_w
        y = 82 + r * tile_h
        rk = m["res_key"]
        is_tac = rk in TAC_SPRITE_PARTS
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8,
                            fill=PANEL, outline=(54, 150, 118) if is_tac else LINE, width=2 if is_tac else 1)
        d.text((x + 12, y + 7), m["title"], font=font(14), fill=TXT)
        tag = "TAC VAULT" if is_tac else f"Day {m['day']}"
        d.text((x + tile_w - 16 - d.textlength(tag, font=font(12)), y + 8), tag, font=font(12), fill=CYAN if is_tac else AMBER)

        if is_tac:
            parts = [fn + ".png" for fn in TAC_SPRITE_PARTS[rk]]
            comp = compose_parts(parts, C.SPRITE_DIR, z=3, gap=10, max_parts=3)
        else:
            parts = [fn + ".png" for fn in ELITE_WEAPON_PARTS[rk]]
            comp = compose_parts(parts, C.ELITE_SPRITE_DIR, z=3, gap=10, max_parts=3)
        comp = fit_box(comp, tile_w - 28, 52)
        img.alpha_composite(comp, (x + 12, y + 30 + max(0, (52 - comp.height) // 2)))

        st = m["stats"]
        stat_line = f"DMG {st['damage']} · CAP {st['capacity']} · RPM {int(st['rpm'])} · ${m['cost']:,}"
        d.text((x + 12, y + tile_h - 23), stat_line, font=font(11), fill=DIM)

    out = os.path.join(C.DOCS_IMG, "weapons_showcase.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK weapons showcase -> {out} ({W}x{H})")


def render_melee_tools_showcase(manifest, smap):
    items = [m for m in manifest if m["category"] in ("melee", "tool")]
    cols = 5
    pad = 16
    tile_w, tile_h = 266, 126
    rows = (len(items) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 88 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 70], fill=(24, 30, 40))
    d.text((pad, 13), "21 Hand-Pixelled Melee Weapons & 14 Tactical Tools (Incl. Eclipse Void-Blade)", font=font(22), fill=TXT)
    d.text((pad, 44), "Real-world blades, breaching gear, grenades, mines, rations & traps • Custom SFX", font=font(13), fill=MINT)

    for idx, m in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * tile_w
        y = 82 + r * tile_h
        rk = m["res_key"]
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=PANEL, outline=LINE, width=1)
        d.text((x + 10, y + 7), m["title"], font=font(13), fill=TXT)
        tag = f"D{m['day']}"
        d.text((x + tile_w - 14 - d.textlength(tag, font=font(11)), y + 8), tag, font=font(11), fill=MINT if m["category"] == "tool" else AMBER)

        fns = sorted_part_files(smap, rk)
        comp = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, gap=8, max_parts=3), tile_w - 24, 68)
        img.alpha_composite(comp, (x + 10, y + 28 + max(0, (68 - comp.height) // 2)))
        st = m.get("stats") or {}
        if m["category"] == "melee":
            line = f"DMG {st['damage']} · RNG {st['range']} · KB {st['knockback']} · ${m['cost']:,}"
        else:
            line = f"Tool · Power {st.get('power_mult',1.0):.2f}x · ${m['cost']:,}"
        d.text((x + 10, y + tile_h - 22), line, font=font(10), fill=DIM)

    out = os.path.join(C.DOCS_IMG, "melee_tools_showcase.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK melee & tools showcase -> {out} ({W}x{H})")


def render_suits_pets_showcase(manifest, smap):
    items = [m for m in manifest if m["category"] in ("suit", "pet")]
    cols = 3
    pad = 16
    tile_w, tile_h = 410, 134
    rows = (len(items) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 88 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 70], fill=(24, 30, 40))
    d.text((pad, 13), "12 Realistic Combat Suits & 3 Pets / Support Units (Native TAC Density)", font=font(22), fill=TXT)
    d.text((pad, 44), "Firefighter, Ghillie, Paramedic, GIGN, Altyn, EOD-9, Riot, CBRN, Exo + K9 Rex, Drone & Mortar", font=font(13), fill=MINT)

    for idx, m in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * tile_w
        y = 82 + r * tile_h
        rk = m["res_key"]
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=PANEL, outline=LINE, width=1)
        d.text((x + 12, y + 7), m["title"], font=font(14), fill=TXT)
        tag = f"{m['category'].upper()} · D{m['day']} · ${m['cost']:,}"
        d.text((x + tile_w - 16 - d.textlength(tag, font=font(11)), y + 9), tag, font=font(11), fill=CYAN if m["category"] == "suit" else AMBER)

        if rk == "items/exphawkeye":
            comp = fit_box(compose_parts(["exphawkeye_132.png", "exphawkeye_160.png", "exphawkeye_117.png"], C.ELITE_SPRITE_DIR, z=2, gap=10, max_parts=3), tile_w - 28, 72)
        elif rk == "items/explongbow":
            comp = fit_box(Image.open(os.path.join(C.ELITE_SPRITE_DIR, "explongbow_12.png")).convert("RGBA"), 104, 72)
        else:
            fns = sorted_part_files(smap, rk)
            comp = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, gap=8, max_parts=5), tile_w - 28, 72)
        img.alpha_composite(comp, (x + 12, y + 30 + max(0, (72 - comp.height) // 2)))

        st = m.get("stats") or {}
        if m["category"] == "suit":
            line = f"ARM {st['armor']:.0f} · STR +{st['strength']} · SPD {st['speed']:+.2f} · V-RES {int(round(st['vres']*100))}%"
        else:
            line = f"Support Power {st.get('power_mult',1.0):.2f}x · Companion"
        d.text((x + 12, y + tile_h - 23), line, font=font(11), fill=DIM)

    out = os.path.join(C.DOCS_IMG, "suits_pets_showcase.png")
    img.convert("RGB").save(out, optimize=True)
    print(f"OK suits & pets showcase -> {out} ({W}x{H})")


def render_zombies_showcase(manifest, smap):
    zombies = [m for m in manifest if m["category"] == "zombie"]
    cols = 3
    pad = 16
    tile_w, tile_h = 410, 146
    rows = (len(zombies) + cols - 1) // cols
    W = pad * 2 + cols * tile_w
    H = 88 + rows * tile_h + pad
    img = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 70], fill=(24, 30, 40))
    d.text((pad, 13), "11 Realistic, Gritty, Lore-Integrated Infected & Apex Boss", font=font(23), fill=TXT)
    d.text((pad, 44), "Weathered native TAC pixel art • Sprinters, spitters, feral K9, SWAT, riot shield & Overlord Dreadnought", font=font(13), fill=RED)

    for idx, z in enumerate(zombies):
        r, c = divmod(idx, cols)
        x = pad + c * tile_w
        y = 82 + r * tile_h
        is_boss = z["res_key"].endswith("overlord")
        outline = RED if is_boss else LINE
        fill = (38, 22, 26) if is_boss else PANEL
        d.rounded_rectangle([x + 2, y, x + tile_w - 8, y + tile_h - 8], radius=8, fill=fill, outline=outline, width=2 if is_boss else 1)
        d.text((x + 12, y + 8), z["title"], font=font(15), fill=AMBER if is_boss else TXT)
        tag = "APEX BOSS" if is_boss else f"Day {z['day']}+"
        d.text((x + tile_w - 16 - d.textlength(tag, font=font(11)), y + 10), tag, font=font(11), fill=RED if is_boss else MINT)

        if z["res_key"] in smap:
            fns = sorted_part_files(smap, z["res_key"])
            comp = fit_box(compose_parts(fns, C.ELITE_SPRITE_DIR, z=2, gap=6, max_parts=4), 170, 86)
        else:
            comp = fit_box(make_tinted_zombie_icon(z["res_key"]), 96, 84)
        img.alpha_composite(comp, (x + 14, y + 34 + max(0, (86 - comp.height) // 2)))

        st = z["stats"]
        sx = x + 196
        d.text((sx, y + 36), f"HP:    {st['health']:.0f}", font=font(13), fill=TXT)
        d.text((sx, y + 56), f"DMG:   {st['damage']:.1f}", font=font(13), fill=DIM)
        d.text((sx, y + 76), f"Gold:  ${st['money']}", font=font(13), fill=AMBER)
        extra_t = "Spitter" if st.get("vomit", 0) > 0 else ("Feral K9" if st.get("dog", 0) else ("Sprinter" if st.get("speed", 1) >= 2.5 else "Armored/Heavy"))
        d.text((sx, y + 96), f"SPD {st.get('speed', 1.0):.2f} · {extra_t}", font=font(11), fill=MINT if not is_boss else RED)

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
        (C.ELITE_SPRITE_DIR, "eg_hydra_body.png"),
        (C.ELITE_SPRITE_DIR, "eg_ragnarok_body.png"),
        (C.ELITE_SPRITE_DIR, "eg_valkyrie_icon.png"),
        (C.ELITE_SPRITE_DIR, "rwm200_body.png"),
        (C.SPRITE_DIR, "tacrail_body.png"),
    ]
    y = 22
    x0 = 758
    for i, (folder, fn) in enumerate(picks):
        im = Image.open(os.path.join(folder, fn)).convert("RGBA")
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        img.alpha_composite(im, (x0 + (i % 2) * 24, y))
        y += im.height + 14

    mx = 1138
    for fn in ("eg_eclipse_152.png", "exprwfireaxe_141.png"):
        im = Image.open(os.path.join(C.ELITE_SPRITE_DIR, fn)).convert("RGBA")
        im = im.resize((im.width * 5, im.height * 5), Image.NEAREST)
        img.alpha_composite(im, (mx, 56))
        mx += im.width + 20

    d.rectangle([0, 0, 735, H], fill=(11, 15, 22, 240))
    d.line([(735, 24), (735, H - 24)], fill=(208, 46, 46, 170), width=2)

    d.text((54, 40), "THEY ARE COMING 1.30.1  //  MOD & EXPANSION", font=font(18), fill=MINT)
    d.text((52, 72), "Re-TAC", font=font(82), fill=RED)
    d.text((54, 172), "111 Hand-Crafted Entities  •  5 Animated Endgame  •  11 Zombies", font=font(16), fill=CYAN)
    d.text((54, 206), "50 firearms & bows  |  21 melee  |  12 suits  |  14 tools  |  3 pets  |  11 zombies", font=font(13), fill=DIM)
    d.text((54, 232), "68 runtime ARM64 patches  |  37 live toggles  |  Custom Unity AnimationClips", font=font(14), fill=DIM)

    d.rounded_rectangle([54, 282, 304, 326], radius=8, fill=(29, 77, 60), outline=GREEN, width=2)
    d.text((74, 294), "v1.30.1-v16  |  arm64", font=font(17), fill=TXT)

    d.rounded_rectangle([320, 282, 668, 326], radius=8, fill=(52, 24, 28), outline=RED, width=2)
    d.text((340, 294), "Custom ARM64 Weapon Mechanics", font=font(17), fill=TXT)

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
    d.text((rx, 42), "Re-TAC v16 Custom Mechanics", font=font(27), fill=TXT)
    d.text((rx, 82), "Real runtime ARM64/C weapon mechanics in libmodtac.so + custom", font=f_t, fill=DIM)
    d.text((rx, 104), "Unity reload/idle/melee clips + zero vanilla PPtrCurve sprite leaks.", font=f_t, fill=DIM)
    rows = [
        ("Firearms & Bows", 50, (236, 132, 52)),
        ("Melee Weapons", 21, (200, 206, 216)),
        ("Tactical Tools", 14, GREEN),
        ("Combat Suits", 12, (110, 160, 240)),
        ("Outbreak Zombies", 11, RED),
        ("Pets & Support", 3, (240, 210, 90)),
        ("FSB5 Audio Clips", audio_count, (170, 132, 232)),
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
    d.text((rx, y + 24), "What's New in v16", font=font(20), fill=AMBER)
    notes = [
        "3 new native ARM64 C hooks powering unique non-vanilla weapon mechanics",
        "Spin-up overdrive, EMP chain-arc, stasis collapse, void siphon & napalm",
        "Fixed M202 FLASH & Hawkeye PPtrCurve leaks (0 vanilla sprite reverts!)",
        "13 bespoke custom-keyframed Unity AnimationClips (Idle + Reload + Melee)",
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
        return f"Power **{pw:.2f}x**"
    if cat == "zombie":
        sc = m.get("scale", 1.0)
        extra = ""
        if st.get("vomit", 0) > 0:
            extra = " · **Spitter**"
        elif st.get("dog", 0):
            extra = " · **Feral K9**"
        elif st.get("speed", 1) >= 2.5:
            extra = " · **Sprinter**"
        return f"HP **{st.get('health','-')}** · DMG **{st.get('damage','-')}** · Gold **${st.get('money','-')}** · SPD **{st.get('speed','-')}**{extra}" + (f" · Scale **{sc:.2f}x**" if sc != 1.0 else "")
    return "-"


def md_esc(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


def build_table(items, sprite_rel, is_zombie=False):
    lines = []
    if is_zombie:
        lines.append("| Sprite | Name | Deploy | Stats | Description |")
        lines.append("|:---:|---|:---:|---|---|")
    else:
        lines.append("| Sprite | Name | Day | Cost | Stats | Description |")
        lines.append("|:---:|---|:---:|---:|---|---|")
    for m in items:
        sp = sprite_rel[m["res_key"]]
        img_tag = f'<img src="{sp}" alt="{md_esc(m["title"])}" height="36">'
        if is_zombie:
            lines.append(f"| {img_tag} | **{md_esc(m['title'])}** | D{m['day']}+ | {fmt_stats(m)} | {md_esc(m.get('desc',''))} |")
        else:
            lines.append(f"| {img_tag} | **{md_esc(m['title'])}** | D{m['day']} | ${m['cost']:,} | {fmt_stats(m)} | {md_esc(m.get('desc',''))} |")
    return "\n".join(lines)


def write_catalog_and_readme(manifest, sprite_rel, audio_count):
    tac_set = {"items/" + k for k in C.TAC_KEYS}
    eg_items = [m for m in manifest if m["res_key"].startswith("items/expeg")]
    tac_weapons = [m for m in manifest if m["res_key"] in tac_set]
    rw_weapons = [m for m in manifest if m["category"] == "weapon" and m["res_key"].startswith("items/exprw")]
    elite_weapons = [m for m in manifest if m["category"] == "weapon" and m["res_key"] not in tac_set and not m["res_key"].startswith("items/exprw") and not m["res_key"].startswith("items/expeg")]
    melee = [m for m in manifest if m["category"] == "melee"]
    suits = [m for m in manifest if m["category"] == "suit"]
    tools = [m for m in manifest if m["category"] == "tool"]
    pets = [m for m in manifest if m["category"] == "pet"]
    zombies = [m for m in manifest if m["category"] == "zombie"]

    sprite_rel_docs = {k: v.replace("docs/", "") for k, v in sprite_rel.items()}

    catalog = f"""# Re-TAC — Complete 111-Entity Arsenal & Bestiary Catalog

Every custom firearm, custom-animated endgame prototype, melee weapon, combat suit, tactical tool, companion, and zombie added by **They Are Coming: Re-TAC** (`v1.30.1-v16`) — unified to true native `PPU=16` pixel density, zero `PPtrCurve` sprite leaks, and powered by custom runtime ARM64/C mechanics in `libmodtac.so`.

> Back to [README.md](../README.md) · Read the full [Re-TAC World Lore Bible](../lore/LORE_BIBLE.md)

---

## 0. Custom-Animated Endgame Apex Prototypes (5 Original Items)

{build_table(eg_items, sprite_rel_docs)}

---

## 1. TAC Vault Prototypes (10 Weapons)

{build_table(tac_weapons, sprite_rel_docs)}

---

## 2. Real-World Firearms (24 New Weapons)

{build_table(rw_weapons, sprite_rel_docs)}

---

## 3. Elite Tactical Firearms & Bow (12 Weapons)

{build_table(elite_weapons, sprite_rel_docs)}

---

## 4. Hand-Pixelled Melee Weapons (20)

{build_table(melee, sprite_rel_docs)}

---

## 5. Combat Suits (12)

{build_table(suits, sprite_rel_docs)}

---

## 6. Tactical Tools & Field Gear (14)

{build_table(tools, sprite_rel_docs)}

---

## 7. Pets & Support Units (3)

{build_table(pets, sprite_rel_docs)}

---

## 8. Outbreak Infected & Apex Boss (11 Zombies)

{build_table(zombies, sprite_rel_docs, is_zombie=True)}
"""
    cat_path = os.path.join(ROOT, "docs", "ITEMS_CATALOG.md")
    with open(cat_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(catalog)
    print(f"OK wrote {cat_path}")

    readme = f"""![They Are Coming: Re-TAC Banner](docs/images/banner.png)

<p align="center">
  <strong>They Are Coming: Re-TAC</strong> — A massive 111-entity handcrafted content expansion (including 5 original custom-animated Endgame prototypes), runtime ARM64 mod menu, world lore overhaul, and cinematic pixel-art startup intro for <strong>They Are Coming: Zombie Defense 1.30.1</strong> (Android <code>arm64-v8a</code>).
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1.30.1--v16-36C98B?style=flat-square" alt="Version">
  <img src="https://img.shields.io/badge/Platform-Android%20arm64--v8a-203B52?style=flat-square" alt="Platform">
  <img src="https://img.shields.io/badge/Handcrafted%20Content-+111%20Entities-EC8434?style=flat-square" alt="Entities">
  <img src="https://img.shields.io/badge/Animated%20Endgame-5%20Original%20Items-B482F0?style=flat-square" alt="Endgame">
  <img src="https://img.shields.io/badge/New%20Zombies-11%20Realistic%20Types-DA4A4A?style=flat-square" alt="Zombies">
  <img src="https://img.shields.io/badge/License-GPL--3.0-F0B050?style=flat-square" alt="License">
</p>

---

## Quick Links

- [Download & Install](#download--install)
- [Cinematic Intro (`Re-TAC`)](#cinematic-intro-re-tac)
- [World Lore (`Anomaly-00` & Vault Site-09)](#world-lore-anomaly-00--vault-site-09)
- [Mod Menu & Field Codex](#mod-menu--field-codex)
- [111 Hand-Crafted Entities](#111-hand-crafted-entities)
  - [Complete Item & Zombie Tables (Sprites, Stats & Descriptions)](#complete-item--zombie-tables)
- [Technical Architecture](#technical-architecture)
- [Note to OnHit Studio](#note-to-onhit-studio)
- [License](#license)

---

## Download & Install

Download the directly installable signed APK (`TheyAreComing_1.30.1_Mod.apk`) from the [latest GitHub release](https://github.com/Partypixelparty/TheyAreComing-Mod/releases/latest) or build it yourself using [BUILDING.md](BUILDING.md).

1. Uninstall the Play Store build first if installed (custom signing key).
2. Install `TheyAreComing_1.30.1_Mod.apk` on Android 6.0+ (`arm64-v8a`).
3. Launch the game and allow **"Display over other apps"** so the floating **RE-TACCED MOD** button is available.

---

## Cinematic Intro (`Re-TAC`)

![Re-TAC Cinematic Intro Storyboard](docs/images/intro_preview.png)

Every launch opens with a sleek **5.6-second widescreen pixel-art cutscene** rendered natively at `320×180` using *They Are Coming*'s authentic pixel font (`Graph-35-pix`) and a synthesized stereo soundtrack (`retacced_intro.wav`):

- **Widescreen dusk street:** A blackened meteorite streaks down behind the distant St. Jude Orphanage silhouette as pixel zombies begin shuffling across the road.
- **Gunshot & reveal:** A sharp rifle muzzle flash lights the street, ejecting a spinning brass shell onto the asphalt as billowing pixel smoke clears to reveal the blood-red, black-outlined **`Re-TAC`** title dripping slowly down the frame.
- **Unity-safe & skippable:** Runs in an isolated Android Activity (`ReTaccedIntroActivity`) before Unity/FMOD initializes, releases audio cleanly, supports instant tap-to-skip, and can be toggled or replayed anytime from the mod menu.

---

## World Lore (`Anomaly-00` & Vault Site-09)

> Full archive in **[lore/LORE_BIBLE.md](lore/LORE_BIBLE.md)** and readable in-game via the **Lore** button inside the mod menu.

Neither the pathogen nor the power behind Dr. Reedham's experimental prototypes came from Earth. Years before Day 1, a cold, blackened meteorite — **Anomaly-00** — struck the ash flats north of town. Dr. Reedham sealed it beneath the abandoned **St. Jude Orphanage** (**Vault Site-09**). When its containment glass cracked, dormant off-world spores triggered the outbreak, while shaved fragments of the stone fueled Reedham's cloning lab and ten classified **TAC Vault** weapon prototypes (**Helios-50 Railgun**, **Hyperion-X Pulse**, **Titan-108 AMR**, and more).

When quarantine collapsed, an evacuation convoy tried to move Reedham's vault pods alongside police, fire, and reserve armory crates down Highway 9. The convoy fell when a live shard ruptured inside Commander Vance's armored truck, leaving him trapped inside his battle-scarred dark-crimson EOD armor as the **Overlord Dreadnought**. Every day you survive, scavengers recover more real-world firearms, emergency gear, surplus weapons, and TAC Vault pods from the fallen perimeter.

---

## Mod Menu & Field Codex

![RE-TACCED Mod Menu and Content Breakdown](docs/images/mod_menu_preview.png)

- **37 live toggles & actions** across **Shop**, **Combat**, **Player**, **World**, **Settings**, and the in-game **Site-09 Field Codex** (`Lore`).
- All gameplay cheats default to **OFF** (only **Ad-Free** defaults to **ON**) so vanilla progression is preserved out of the box.
- Dockable, resizable floating overlay with opacity slider (`40%–100%`), one-tap presets, undo, and persistent config.

---

## 111 Hand-Crafted Entities

Every single sprite across all **111 entities** is hand-pixelled from scratch, visually audited, and unified to **true native `PPU=16` pixel density** with calibrated matte *They Are Coming* color grading (**zero mixels** next to vanilla weapons, hands, and zombies) — including **5 completely original, custom-animated Endgame items** powered by 7 bespoke Unity `AnimationClip`s (`m_DenseClip`).

| Category | Count | Highlights |
| --- | ---: | --- |
| **Animated Endgame Apex** | **5** | **Custom ARM64/C mechanics + custom Idle/Reload/Melee clips:** *Hydra-800* (dynamic `1400→3400` RPM spin-up + armor shred), *Valkyrie Arc-Bow* (3-target EMP Chain-Arc + `2.2s` stun), *Ragnarok* (6-target thermobaric shockwave + armor strip + burn), *Aetherion* (beam charge `38→62` + stasis + 5-hit void collapse), *Eclipse Void-Blade* (`+18` Void Siphon armor lifesteal + 2-target ranged crimson shockwave) |
| **Firearms & Bows (Total)** | **50** | 4 Endgame + 10 TAC Vault + 12 Elite + 24 real-world classics |
| **Melee Weapons (Total)** | **21** | *Eclipse Void-Blade* + 20 hand-pixelled blades, axes & breaching tools |
| **Combat Suits** | **12** | *Highway Scavenger Coat, Firefighter Turnout Gear, Ghillie Sniper Suit, SWAT Riot Armor, Paramedic Trauma Rig, Military CBRN Suit, GIGN Tactical Suit, Powered Exo Frame, Altyn Heavy Armor, Nightwatch Ballistic Suit, Bomb Disposal EOD-9, Bastion EOD Juggernaut* |
| **Tactical Tools** | **14** | *MRE Ration Pack, Barbed Wire Roll, Road Flare, M67 Frag Grenade, M84 Stun Grenade, Tactical Walkie-Talkie, M18A1 Claymore, C4 Satchel Charge, Steel Caltrop Pouch, Tactical Wrist Pad, Serrated Bear Trap, Industrial Floor Saw, Thermite Breach Charge, Artillery Signal Flare* |
| **Pets & Support** | **3** | Sable German Shepherd K9 **Rex**, **Hawkeye Recon Drone**, and **Heavy Auto-Mortar** |
| **Outbreak Zombies** | **11** | *Highway Walker, Infected Paramedic, Quarantine Sprinter, Outbreak Biker, Foundry Fireman, Feral K9 Hound, SWAT Breacher, Perimeter Trooper, Riot Shield Officer, CBRN Spitter*, and the **Overlord Dreadnought** apex boss (`1050 HP`) |
| **Custom Audio** | **{audio_count} + Intro** | FMOD-verified FSB5 PCM16 clips + stereo cinematic intro audio |

### Visual Showcases

#### All 50 Hand-Pixelled Weapons (4 Endgame + 10 TAC Vault + 12 Elite + 24 Real-World)
![All 50 handcrafted weapons](docs/images/weapons_showcase.png)

#### All 21 Hand-Pixelled Melee Weapons & 14 Tactical Tools
![All 21 melee weapons and 14 tactical tools](docs/images/melee_tools_showcase.png)

#### All 12 Realistic Combat Suits & 3 Pets / Support Units
![All 12 combat suits and 3 pets](docs/images/suits_pets_showcase.png)

#### All 11 Realistic, Gritty, Lore-Integrated Zombies & Apex Boss
![All 11 outbreak zombies and Overlord Dreadnought](docs/images/zombies_showcase.png)

---

### Complete Item & Zombie Tables

Expand any section below to inspect every entity's final sprite, unlock day, price, absolute stats, and clean in-game description — or view the full page at **[docs/ITEMS_CATALOG.md](docs/ITEMS_CATALOG.md)**.

<details open>
<summary><strong>Custom-Animated Endgame Apex Prototypes — 5 Original Items</strong></summary>

{build_table(eg_items, sprite_rel)}

</details>

<details>
<summary><strong>Real-World Firearms — 24 New Weapons</strong></summary>

{build_table(rw_weapons, sprite_rel)}

</details>

<details>
<summary><strong>TAC Vault Prototypes — 10 Weapons</strong></summary>

{build_table(tac_weapons, sprite_rel)}

</details>

<details>
<summary><strong>Elite Tactical Firearms & Bow — 12 Weapons</strong></summary>

{build_table(elite_weapons, sprite_rel)}

</details>

<details>
<summary><strong>Melee Weapons — 20 Items</strong></summary>

{build_table(melee, sprite_rel)}

</details>

<details>
<summary><strong>Combat Suits — 12 Items</strong></summary>

{build_table(suits, sprite_rel)}

</details>

<details>
<summary><strong>Tactical Tools & Gear — 14 Items</strong></summary>

{build_table(tools, sprite_rel)}

</details>

<details>
<summary><strong>Pets & Support — 3 Units</strong></summary>

{build_table(pets, sprite_rel)}

</details>

<details open>
<summary><strong>Outbreak Infected & Apex Boss — 11 Zombies</strong></summary>

{build_table(zombies, sprite_rel, is_zombie=True)}

</details>

---

## Technical Architecture

- **Zero Binary Tampering:** `libil2cpp.so` remains **byte-for-byte identical** to Play Store `1.30.1`. `libmodtac.so` (16 KB ELF page-aligned) verifies every original ARM64 instruction word before patching `68/68` sites and code caves (`0x2439400..0x2439738`) in memory.
- **Reproducible Asset Pipeline:** Multi-bucket 2x HD Unity sprite atlases (`14` weapon, `2` tools, `2` playerbody, `4` DogClaf), dedicated `AnimatorController`s, custom `BulletShell` casings & 3-channel FX, and FMOD-verified FSB5 `.resource` clips (stored uncompressed `ZIP_STORED`) built via `workflow/build_all.py`.
- **Clean Repo Policy:** No copyrighted APKs, `.so` binaries, `.resource` audio, or extracted font binaries are committed.

---

## Note to OnHit Studio

Hey OnHit Studio, if anyone from the team ever stumbles across this repo: I got banned from your Discord server several years ago and honestly can't remember the reason anymore XD. If you feel like unbanning me, I'd love to hang out in the server again, and maybe we could even talk about working together as a dev on something.

---

## License

Licensed under the **GNU General Public License v3.0** — see [LICENSE](LICENSE).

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

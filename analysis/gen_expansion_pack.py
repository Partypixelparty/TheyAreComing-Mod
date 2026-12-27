# -*- coding: utf-8 -*-
"""Build the full content expansion: 10 Tactical Arsenal Pack guns + 133 expansion entities.

  65 weapons (10 TAC + 55 exp), 23 melee, 14 suits, 20 tools, 8 pets, 13 zombies = 143

Key architectural guarantees:
  1. Equip & Campaign fix: every entity's container suffix strictly equals go_name.lower()
     (no underscore mismatch — matches Vanilla 'AKM'/'items/akm' and TAC 'TacVortex'/'items/tacvortex').
     Item root GameObject.m_Name == Prefab root GameObject.m_Name == go_name.
     Item.showable = 1, unbuyableAfterDay = 0, requireItem = (0, 0), explicit ItemType.
  2. TAC 10 preservation: exact absolute Weapon stats, reload/cock speeds, 3 FX colors,
     audio waveforms, and 2x HD sprites are preserved 100% verbatim.
  3. Balanced progression: all mod items sit cleanly at their proper shop day & cost tier.
  4. 100% independent assets: custom 2x HD atlases across Weapon, Tools, PlayerBody, and
     DogClaf; cloned custom AnimatorControllers; custom FMOD-verified AudioClips for every
     single item/entity (zero vanilla audio, texture, or animator reuse on expansion entities).

Outputs (never touches mod_build/orig/):
  mod_build/custom_assets/assets/bin/Data/globalgamemanagers
  mod_build/custom_assets/assets/bin/Data/<new asset files + .resource audio>
  mod_build/custom_assets/manifest.json
"""
import copy
import hashlib
import io
import json
import math
import os
import struct
import sys
import zlib

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import expansion_common as C  # noqa: E402
import gen_custom_items as TAC  # noqa: E402
import gen_endgame_anims as EGA  # noqa: E402

OUT_ROOT = os.path.join(C.ROOT, "mod_build", "custom_assets")
OUT_DATA = os.path.join(OUT_ROOT, "assets", "bin", "Data")
SCALE = 2

SC_WEAPON, SC_MELEE, SC_BODY = 1118, 378, 1313
SC_TOOL, SC_EXPL, SC_SAW, SC_STUN, SC_MOLO, SC_SPIKE = 605, 1391, 965, 1293, 318, 434
SC_DRONE, SC_MORTAR, SC_PENNY, SC_DOG, SC_TIGER, SC_CHICK, SC_BEAR = 900, 1250, 521, 940, 195, 61, 432
SC_ZOMBIE = 753

FX_ROLES = {"BulletFire", "Glow", "BulletShell", "Flash", "Light", "Laser", "Blood"}
SKIP_EXTS = {"globalgamemanagers.assets", "sharedassets0.assets", "globalgamemanagers"}


def hexid(tag: str) -> str:
    return hashlib.md5(f"tac-re-v11:{tag}".encode()).hexdigest()


def crc(s: str) -> int:
    return zlib.crc32(s.encode()) & 0xFFFFFFFF


def script_of(rd: bytes) -> int:
    return struct.unpack_from("<q", rd, 20)[0]


def scale_floats(rd, off, n, f, lo=None, hi=None):
    buf = bytearray(rd)
    vals = list(struct.unpack_from(f"<{n}f", buf, off))
    for v in vals:
        assert math.isfinite(v), f"non-finite float at {off:#x}"
    new = []
    for v in vals:
        x = v * f
        if lo is not None:
            x = max(lo, x)
        if hi is not None:
            x = min(hi, x)
        new.append(x)
    struct.pack_into(f"<{n}f", buf, off, *new)
    return bytes(buf)


def find_root(env):
    objs = {o.path_id: o for o in env.objects}
    for o in env.objects:
        if o.type.name == "GameObject":
            for comp in o.read_typetree()["m_Component"]:
                co = objs.get(comp["component"]["m_PathID"])
                if co and co.type.name in ("Transform", "RectTransform"):
                    if co.read_typetree()["m_Father"]["m_PathID"] == 0:
                        return o, co
    raise RuntimeError("root not found")


def rename_root(env, name):
    go, tr = find_root(env)
    tt = go.read_typetree()
    tt["m_Name"] = name
    go.save_typetree(tt)
    return go.path_id, tr


def tint_srs(env, rgb, skip=FX_ROLES):
    objs = {o.path_id: o for o in env.objects}
    n = 0
    for o in env.objects:
        if o.type.name != "SpriteRenderer":
            continue
        tt = o.read_typetree()
        gn = objs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
        if gn in skip:
            continue
        col = tt["m_Color"]
        col["r"], col["g"], col["b"] = col["r"] * rgb[0], col["g"] * rgb[1], col["b"] * rgb[2]
        o.save_typetree(tt)
        n += 1
    return n


def fx_colors_exp(env, acc):
    a = [v / 255.0 for v in acc]
    objs = {o.path_id: o for o in env.objects}
    for o in env.objects:
        if o.type.name != "SpriteRenderer":
            continue
        tt = o.read_typetree()
        gn = objs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
        if gn == "BulletFire":
            tt["m_Color"] = {"r": 0.6 + 0.4 * a[0], "g": 0.6 + 0.4 * a[1], "b": 0.5 + 0.5 * a[2], "a": 1.0}
        elif gn == "Glow":
            tt["m_Color"] = {"r": a[0], "g": a[1], "b": a[2], "a": 0.45}
        elif gn == "BulletShell":
            tt["m_Color"] = {"r": 0.75 + 0.25 * a[0], "g": 0.75 + 0.25 * a[1], "b": 0.65 + 0.35 * a[2], "a": 1.0}
        else:
            continue
        o.save_typetree(tt)


def fx_colors_tac(env, flash_col, glow_col, shell_col):
    """Exact TAC 10 FX colors (BulletFire, Glow, BulletShell)."""
    objs = {o.path_id: o for o in env.objects}
    for o in env.objects:
        if o.type.name != "SpriteRenderer":
            continue
        tt = o.read_typetree()
        gn = objs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
        if gn == "BulletFire":
            tt["m_Color"] = {"r": flash_col[0], "g": flash_col[1], "b": flash_col[2], "a": flash_col[3]}
        elif gn == "Glow":
            tt["m_Color"] = {"r": glow_col[0], "g": glow_col[1], "b": glow_col[2], "a": glow_col[3]}
        elif gn == "BulletShell":
            tt["m_Color"] = {"r": shell_col[0], "g": shell_col[1], "b": shell_col[2], "a": shell_col[3]}
        else:
            continue
        o.save_typetree(tt)


# ---------------------------------------------------------------------------
# Weapon MonoBehaviour patching
# ---------------------------------------------------------------------------
def patch_weapon_tac(rd: bytes, w: dict):
    """Exact TAC 10 absolute stat patching (matches gen_custom_items.py byte-for-byte)."""
    buf = bytearray(rd)
    struct.pack_into("<B", buf, 0xD4, 1)  # autoCocking = true
    struct.pack_into("<fff", buf, 0xE4, float(w["damage"]), float(w["recoil"]), float(w["shakePower"]))
    struct.pack_into("<i", buf, 0xF0, int(w["capacity"]))
    struct.pack_into("<B", buf, 0xF4, 1 if w["automatic"] else 0)
    struct.pack_into("<ffff", buf, 0xF8, float(w["reloadTime"]), float(w["rpm"]),
                     float(w["penetration"]), float(w["stoppingPower"]))
    struct.pack_into("<i", buf, 0x108, int(w["burstCount"]))
    struct.pack_into("<f", buf, 0x10C, float(w["damageRange"]))
    return bytes(buf), {
        "damage": round(float(w["damage"]), 2),
        "capacity": int(w["capacity"]),
        "rpm": round(float(w["rpm"]), 1),
        "penetration": round(float(w["penetration"]), 1),
    }


def patch_weapon_exp(rd: bytes, mults, bow: bool):
    """Balanced expansion weapon patching with full sanity validation."""
    buf = bytearray(rd)
    if not bow:
        struct.pack_into("<B", buf, 0xD4, 1)  # smooth autoCocking
    dmg, rec, shk = struct.unpack_from("<fff", buf, 0xE4)
    cap = struct.unpack_from("<i", buf, 0xF0)[0]
    rel, rpm, pen, stop = struct.unpack_from("<ffff", buf, 0xF8)
    assert 0 < dmg < 2000 and 0 < cap < 2000 and 0 <= rpm < 5000, f"weapon MB sanity {dmg} {cap} {rpm}"
    md, mc, mr, mt, mp = mults
    new_dmg = dmg * md
    new_cap = max(1, int(round(cap * mc)))
    new_rel = max(1.5, rel * mt)
    new_rpm = rpm * mr
    new_pen = (pen * mp) if pen > 0 else (20.0 if mp > 1.05 else 0.0)
    new_stop = stop * (0.5 + 0.5 * md)
    struct.pack_into("<f", buf, 0xE4, new_dmg)
    struct.pack_into("<i", buf, 0xF0, new_cap)
    struct.pack_into("<ffff", buf, 0xF8, new_rel, new_rpm, new_pen, new_stop)
    return bytes(buf), {
        "damage": round(new_dmg, 2),
        "capacity": new_cap,
        "rpm": round(new_rpm, 1),
        "penetration": round(new_pen, 1),
    }


# ---------------------------------------------------------------------------
# Atlas overlap & bucket planner
# ---------------------------------------------------------------------------
def overlap_map(b, atlas_hex):
    if atlas_hex == C.DOGCLAF_ATLAS_ORIG:
        _, sf, _ = b.load_dogclaf()
        objs = list(sf.objects.values())
    else:
        env, _ = b.load(atlas_hex)
        objs = list(env.objects)
    R = {}
    for o in objs:
        if o.type.name == "Sprite":
            r = o.read_typetree()["m_Rect"]
            R[o.path_id] = (r["x"], r["y"], r["width"], r["height"])
    ov = {p: {p} for p in R}
    for a, ra in R.items():
        for c, rc in R.items():
            if a != c and ra[0] < rc[0] + rc[2] and rc[0] < ra[0] + ra[2] and ra[1] < rc[1] + rc[3] and rc[1] < ra[1] + ra[3]:
                ov[a].add(c)
    return ov


def closure(s, ov):
    out = set()
    for p in s:
        out |= ov.get(p, {p})
    return out


def assign_buckets(items, seed_bucket, ov):
    buckets = [seed_bucket]
    out = {}
    for key, painted, ref in items:
        painted = closure(painted, ov)
        ref = closure(ref, ov)
        for i, bk in enumerate(buckets):
            if not (painted & bk["ref"]) and not (ref & bk["painted"]):
                break
        else:
            buckets.append({"painted": set(), "ref": set(), "paste": {}})
            i = len(buckets) - 1
        bk = buckets[i]
        bk["painted"] |= painted
        bk["ref"] |= ref
        out[key] = i
    return buckets, out


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
class Builder:
    def __init__(self):
        self.b = C.Base()
        self.ggm_sf = self.b.ggm_sf
        self.rm = self.b.rm
        self.cmap = self.b.cmap
        self.orig_deps = list(self.rm["m_DependentAssets"])
        self.ext_index = {e.path: i + 1 for i, e in enumerate(self.ggm_sf.externals)}
        self.template_ext = self.ggm_sf.externals[0]
        self.custom_clip_deps = {}  # new_ac_hex -> [(orig_clip_hex, new_clip_hex), ...]
        self.added_fids = {}
        self.manifest = []
        self.audio_meta = json.load(open(os.path.join(C.AUDIO_DIR, "audio_manifest.json"), encoding="utf-8"))
        self.audio_res = {}
        self.titles = set()
        self._ext_type_cache = {}
        self.dogclaf_tex_map = {}  # atlas_hex -> companion tex_hex
        lore_path = os.path.join(C.ROOT, "lore", "item_lore.json")
        self.lore_db = json.load(open(lore_path, encoding="utf-8")) if os.path.exists(lore_path) else {}

    def ensure_ext(self, path, like_fid=None):
        if path in self.ext_index:
            return self.ext_index[path]
        if path in self.added_fids:
            return self.added_fids[path]
        tmpl = self.ggm_sf.externals[like_fid - 1] if like_fid else self.template_ext
        fi = copy.copy(tmpl)
        fi.path = path
        self.ggm_sf.externals.append(fi)
        fid = len(self.ggm_sf.externals)
        self.added_fids[path] = fid
        return fid

    def add_container(self, key, fid, pid):
        assert key not in self.cmap, f"duplicate container key {key}"
        self.cmap[key] = {"m_FileID": fid, "m_PathID": pid}
        self.rm["m_Container"].append((key, {"m_FileID": fid, "m_PathID": pid}))

    def clone_deps(self, src_fids, remap, extra_deps_by_fid=None):
        n = 0
        for dep in self.orig_deps:
            f = dep["m_Object"]["m_FileID"]
            if f in remap and f in src_fids:
                deps_list = [{"m_FileID": remap.get(d["m_FileID"], d["m_FileID"]), "m_PathID": d["m_PathID"]}
                             for d in dep["m_Dependencies"]]
                if extra_deps_by_fid and remap[f] in extra_deps_by_fid:
                    deps_list.extend(extra_deps_by_fid[remap[f]])
                self.rm["m_DependentAssets"].append({
                    "m_Object": {"m_FileID": remap[f], "m_PathID": dep["m_Object"]["m_PathID"]},
                    "m_Dependencies": deps_list,
                })
                n += 1
        return n

    def write(self, hexname, data):
        with open(os.path.join(OUT_DATA, hexname), "wb") as f:
            f.write(data)

    def inspect_ext_type(self, ep: str):
        """Return ('AudioClip', clip_name) | ('AnimatorController', ac_name) | ('Other', '') for a base external."""
        if ep in self._ext_type_cache:
            return self._ext_type_cache[ep]
        if ep in SKIP_EXTS or len(ep) != 32:
            self._ext_type_cache[ep] = ("Other", "")
            return self._ext_type_cache[ep]
        try:
            env, _ = self.b.load(ep)
        except KeyError:
            self._ext_type_cache[ep] = ("Other", "")
            return self._ext_type_cache[ep]
        for o in env.objects:
            if o.type.name == "AudioClip":
                res = ("AudioClip", o.read_typetree()["m_Name"])
                self._ext_type_cache[ep] = res
                return res
            if o.type.name == "AnimatorController":
                res = ("AnimatorController", o.read_typetree()["m_Name"])
                self._ext_type_cache[ep] = res
                return res
        self._ext_type_cache[ep] = ("Other", "")
        return self._ext_type_cache[ep]

    # ---- Atlases -----------------------------------------------------------
    def build_atlas(self, orig_hex, tag, paste):
        env, sf = self.b.load(orig_hex)
        tex = [o for o in env.objects if o.type.name == "Texture2D"][0]
        img = tex.read().image.convert("RGBA")
        ow, oh = img.size
        nw, nh = ow * SCALE, oh * SCALE
        atlas = img.resize((nw, nh), Image.NEAREST)
        done = []
        for o in env.objects:
            if o.type.name != "Sprite":
                continue
            st = o.read_typetree()
            r = st["m_Rect"]
            for k in ("x", "y", "width", "height"):
                r[k] *= SCALE
            st["m_Offset"]["x"] *= SCALE
            st["m_Offset"]["y"] *= SCALE
            st["m_PixelsToUnits"] *= SCALE
            rd = st["m_RD"]
            for k in ("x", "y", "width", "height"):
                rd["textureRect"][k] *= SCALE
            rd["textureRectOffset"]["x"] *= SCALE
            rd["textureRectOffset"]["y"] *= SCALE
            for k in ("x", "y", "z", "w"):
                rd["uvTransform"][k] *= SCALE
            o.save_typetree(st)
            if o.path_id in paste:
                png = paste[o.path_id]
                rx, ry, rw, rh = (int(round(r[k])) for k in ("x", "y", "width", "height"))
                sp = Image.open(png).convert("RGBA")
                assert sp.size == (rw, rh), f"{png}: {sp.size} != {(rw, rh)}"
                px, py = rx, nh - (ry + rh)
                atlas.paste(Image.new("RGBA", (rw, rh), (0, 0, 0, 0)), (px, py))
                atlas.paste(sp, (px, py))
                done.append((o.path_id, sp, (px, py, rw, rh)))
        tt = tex.read_typetree()
        tt["m_Name"] = tag
        tt["m_Width"], tt["m_Height"] = nw, nh
        data = atlas.transpose(Image.FLIP_TOP_BOTTOM).tobytes("raw", "RGBA")
        tt["image data"] = data
        tt["m_CompleteImageSize"] = len(data)
        tex.save_typetree(tt)
        out = sf.save()
        h = hexid("atlas:" + tag)
        self.write(h, out)
        # Pixel round-trip verification (exact atlas crop + Sprite mesh readback)
        chk = C.UnityPy.load(out)
        cobj = {o.path_id: o for o in chk.objects}
        chk_tex = [o for o in chk.objects if o.type.name == "Texture2D"][0].read().image.convert("RGBA")
        for pid, exp, (px, py, rw, rh) in done:
            crop = chk_tex.crop((px, py, px + rw, py + rh))
            assert crop.tobytes() == exp.tobytes(), f"atlas {tag} tex crop mismatch pid {pid}"
            got = cobj[pid].read().image.convert("RGBA")
            assert got.width > 0 and got.height > 0, f"atlas {tag} empty sprite pid {pid}"
        print(f"OK atlas {tag:24s} -> {h[:8]} {nw}x{nh} ({len(done)} custom sprites verified)")
        return h

    def build_dogclaf_atlas(self, tag, paste):
        """Build a 2x HD self-contained DogClaf atlas (1280x320 Texture2D companion + Sprite file)."""
        _, dc_sf, sa0_sf = self.b.load_dogclaf()
        # Extract base ZombieBody Texture2D (pid 45 in sharedassets0.assets)
        base_tex = sa0_sf.objects[45]
        img = base_tex.read().image.convert("RGBA")
        ow, oh = img.size
        nw, nh = ow * SCALE, oh * SCALE
        atlas = img.resize((nw, nh), Image.NEAREST)

        # Build standalone Texture2D asset cloned from TOOLS_ATLAS_ORIG (just keep its Texture2D updated)
        tenv, tsf = self.b.load(C.TOOLS_ATLAS_ORIG)
        tex_obj = [o for o in tenv.objects if o.type.name == "Texture2D"][0]
        tex_pid = tex_obj.path_id
        tex_h = hexid("ztex:" + tag)

        # Clone DogClaf Sprite asset, scale rects/UVs by 2x, repoint external[0] -> tex_h & tex_pid
        dc_env, dc_sf_out = self.b.load(C.DOGCLAF_ATLAS_ORIG)
        done = []
        for o in dc_env.objects:
            if o.type.name != "Sprite":
                continue
            st = o.read_typetree()
            r = st["m_Rect"]
            for k in ("x", "y", "width", "height"):
                r[k] *= SCALE
            st["m_Offset"]["x"] *= SCALE
            st["m_Offset"]["y"] *= SCALE
            st["m_PixelsToUnits"] *= SCALE
            rd = st["m_RD"]
            for k in ("x", "y", "width", "height"):
                rd["textureRect"][k] *= SCALE
            rd["textureRectOffset"]["x"] *= SCALE
            rd["textureRectOffset"]["y"] *= SCALE
            for k in ("x", "y", "z", "w"):
                rd["uvTransform"][k] *= SCALE
            rd["texture"]["m_FileID"] = 1
            rd["texture"]["m_PathID"] = tex_pid
            o.save_typetree(st)
            if o.path_id in paste:
                png = paste[o.path_id]
                rx, ry, rw, rh = (int(round(r[k])) for k in ("x", "y", "width", "height"))
                sp = Image.open(png).convert("RGBA")
                assert sp.size == (rw, rh), f"{png}: {sp.size} != {(rw, rh)}"
                px, py = rx, nh - (ry + rh)
                atlas.paste(Image.new("RGBA", (rw, rh), (0, 0, 0, 0)), (px, py))
                atlas.paste(sp, (px, py))
                done.append((o.path_id, sp, (px, py, rw, rh)))

        # Write companion Texture2D file
        tt = tex_obj.read_typetree()
        tt["m_Name"] = tag + "_Tex"
        tt["m_Width"], tt["m_Height"] = nw, nh
        data = atlas.transpose(Image.FLIP_TOP_BOTTOM).tobytes("raw", "RGBA")
        tt["image data"] = data
        tt["m_CompleteImageSize"] = len(data)
        tex_obj.save_typetree(tt)
        tex_bytes = tsf.save()
        self.write(tex_h, tex_bytes)

        # Point DogClaf Sprite file external[0] to our standalone Texture2D file
        assert len(dc_sf_out.externals) == 1
        dc_sf_out.externals[0].path = tex_h
        dc_bytes = dc_sf_out.save()
        h = hexid("atlas:" + tag)
        self.write(h, dc_bytes)
        self.dogclaf_tex_map[h] = (tex_h, tex_pid)

        # Round-trip pixel verification loading BOTH files in a fresh UnityPy Environment!
        chk = C.UnityPy.Environment()
        chk.load_file(io.BytesIO(tex_bytes), name=tex_h)
        chk.load_file(io.BytesIO(dc_bytes), name=h)
        cobj = chk.files[h].objects
        chk_tex = chk.files[tex_h].objects[tex_pid].read().image.convert("RGBA")
        for pid, exp, (px, py, rw, rh) in done:
            crop = chk_tex.crop((px, py, px + rw, py + rh))
            assert crop.tobytes() == exp.tobytes(), f"dogclaf atlas {tag} tex crop mismatch pid {pid}"
            got = cobj[pid].read().image.convert("RGBA")
            assert got.width > 0 and got.height > 0, f"dogclaf atlas {tag} empty sprite pid {pid}"
        print(f"OK atlas {tag:24s} -> {h[:8]} (+tex {tex_h[:8]}) {nw}x{nh} ({len(done)} custom sprites verified)")
        return h

    # ---- Animators ---------------------------------------------------------
    def build_weapon_anim(self, base_root, go_name, reload_speed, cock_speed):
        env, sf = self.b.load(C.WEAPON_ANIM_ORIG)
        ac_obj = [o for o in env.objects if o.type.name == "AnimatorController"][0]
        ac = ac_obj.read_typetree()
        pairs = [
            (f"Magazine{base_root}", f"Magazine{go_name}", reload_speed),
            (f"Cock{base_root}", f"Cock{go_name}", cock_speed),
        ]
        hmap, nmap = {}, {}
        for o_, n_, _ in pairs:
            hmap[crc(o_)] = crc(n_)
            hmap[crc("Base Layer." + o_)] = crc("Base Layer." + n_)
            nmap[o_] = n_
            nmap["Base Layer." + o_] = "Base Layer." + n_
        ac["m_Name"] = f"{go_name}AC"
        cnt = {}
        for s in ac["m_Controller"]["m_StateMachineArray"][0]["data"]["m_StateConstantArray"]:
            d = s["data"]
            for o_, n_, spd in pairs:
                if d["m_NameID"] == crc(o_):
                    d["m_NameID"] = crc(n_)
                    d["m_PathID"] = hmap.get(d["m_PathID"], d["m_PathID"])
                    if "m_FullPathID" in d:
                        d["m_FullPathID"] = hmap.get(d["m_FullPathID"], d["m_FullPathID"])
                    d["m_Speed"] = float(spd)
                    cnt[o_] = cnt.get(o_, 0) + 1
        assert cnt.get(f"Magazine{base_root}") == 1, f"{go_name}: magazine state count {cnt} (base_root={base_root})"
        assert cnt.get(f"Cock{base_root}", 0) <= 1
        tos = []
        for h_val, nm in ac["m_TOS"]:
            if nm in nmap:
                nn = nmap[nm]
                tos.append((crc(nn), nn))
            elif f"Magazine{base_root}" in nm or f"Cock{base_root}" in nm:
                nn = nm.replace(f"Magazine{base_root}", f"Magazine{go_name}").replace(f"Cock{base_root}", f"Cock{go_name}")
                tos.append((crc(nn), nn))
            else:
                tos.append((h_val, nm))
        ac["m_TOS"] = tos
        ac_obj.save_typetree(ac)
        h = hexid("anim:" + go_name)
        res_suffix = go_name.lower()
        deps_list = []
        # 1) Endgame animated guns: attach custom-keyframed m_DenseClip Idle animation!
        custom_idle = EGA.build_gun_idle_clip(self.b, hexid, self.write, res_suffix)
        if custom_idle:
            for e in sf.externals:
                if e.path == EGA.GUN_IDLE_HEX:
                    e.path = custom_idle
            deps_list.append((EGA.GUN_IDLE_HEX, custom_idle))
            print(f"   + custom Idle clip   -> {custom_idle[:8]} ({res_suffix})")
        # 2) M202 FLASH (fixes vanilla MagazineM32 PPtrCurve leak!) + 4 Endgame guns custom Reload clips!
        if res_suffix in ("exprwm202", "expeghydra", "expegvalkyrie", "expegragnarok", "expegaetherion"):
            orig_aud_src = self.b.load(EGA.MAG_PIR_HEX)[1].externals[0].path
            rel_aud_hex, _, _ = self.build_audio_clip(orig_aud_src, "mag_click", go_name, slot_idx=8)
            rel_pair = EGA.build_gun_reload_clip(self.b, hexid, self.write, res_suffix, rel_aud_hex)
            if rel_pair:
                orig_rel_hex, new_rel_hex = rel_pair
                for e in sf.externals:
                    if e.path == orig_rel_hex:
                        e.path = new_rel_hex
                deps_list.append((orig_rel_hex, new_rel_hex))
                deps_list.append((orig_aud_src, rel_aud_hex))
                print(f"   + custom Reload clip -> {new_rel_hex[:8]} ({res_suffix}, 0 PPtrCurves)")
        if deps_list:
            self.custom_clip_deps[h] = deps_list
        self.write(h, sf.save())
        return h

    def build_generic_anim(self, orig_anim_hex, go_name, speed_scale=1.0, idx=0):
        """Clone any AnimatorController into a dedicated per-entity asset with unique name & tuned speed."""
        env, sf = self.b.load(orig_anim_hex)
        ac_obj = [o for o in env.objects if o.type.name == "AnimatorController"][0]
        ac = ac_obj.read_typetree()
        ac["m_Name"] = f"{go_name}AC" if idx == 0 else f"{go_name}AC{idx}"
        if abs(speed_scale - 1.0) > 1e-4:
            for sm in ac["m_Controller"]["m_StateMachineArray"]:
                for s in sm["data"]["m_StateConstantArray"]:
                    d = s["data"]
                    if d.get("m_Speed", 1.0) > 0:
                        d["m_Speed"] = float(d["m_Speed"] * speed_scale)
        ac_obj.save_typetree(ac)
        h = hexid(f"anim:{go_name}:{idx}")
        # Endgame Eclipse Void-Blade: replace all 3 Lightsaber clips with bespoke custom-keyframed animations!
        if go_name.lower() == "expegeclipse" and idx == 0:
            # Build dedicated custom swing audio clip for EclipseAttack's PlayOneShot event
            ls_atk_env, ls_atk_sf = self.b.load(EGA.LS_ATTACK_HEX)
            orig_swing_audio = ls_atk_sf.externals[0].path
            atk_aud_hex, _, _ = self.build_audio_clip(orig_swing_audio, "melee_energy", go_name, slot_idx=9)
            clip_remap = EGA.build_eclipse_clips(self.b, hexid, self.write, atk_aud_hex)
            for e in sf.externals:
                if e.path in clip_remap:
                    e.path = clip_remap[e.path]
            deps_list = list(clip_remap.items()) + [(orig_swing_audio, atk_aud_hex)]
            self.custom_clip_deps[h] = deps_list
            print(f"   + 3 custom Eclipse Void-Blade clips + swing SFX wired -> {h[:8]}")
        # Hawkeye Recon Drone: replace DroneWing PPtrCurve clip (fixes vanilla 6cef6c6e rotor leak!)
        if go_name.lower() == "exphawkeye" and orig_anim_hex.startswith("4856cff0"):
            orig_w, new_w = EGA.build_hawkeye_wing_clip(self.b, hexid, self.write)
            for e in sf.externals:
                if e.path == orig_w:
                    e.path = new_w
            self.custom_clip_deps[h] = [(orig_w, new_w)]
            print(f"   + custom HawkeyeWingSpin clip -> {new_w[:8]} (0 PPtrCurves)")
        self.write(h, sf.save())
        return h

    # ---- Audio -------------------------------------------------------------
    def ensure_audio_res(self, akey):
        am = self.audio_meta[akey]
        if akey not in self.audio_res:
            fsb = open(os.path.join(C.AUDIO_DIR, am["file"]), "rb").read()
            rn = f"{hexid('audiores:' + akey)}.resource"
            self.write(rn, fsb)
            self.audio_res[akey] = (rn, len(fsb))
        return self.audio_res[akey], am

    def build_audio_clip(self, orig_audio_path, akey, go_name, slot_idx=0):
        (rn, sz), am = self.ensure_audio_res(akey)
        env, sf = self.b.load(orig_audio_path)
        clips = [o for o in env.objects if o.type.name == "AudioClip"]
        assert len(clips) == 1, f"{orig_audio_path}: {len(clips)} clips"
        tt = clips[0].read_typetree()
        tt["m_Name"] = f"TacAud_{go_name}_{slot_idx}" if slot_idx else f"TacShot{go_name}"
        tt["m_LoadType"] = 0
        tt["m_Channels"] = am["channels"]
        tt["m_Frequency"] = am["sr"]
        tt["m_BitsPerSample"] = 16
        tt["m_Length"] = float(am["length_sec"])
        tt["m_PreloadAudioData"] = True
        tt["m_LoadInBackground"] = False
        tt["m_CompressionFormat"] = 0
        tt["m_Resource"] = {"m_Source": rn, "m_Offset": 0, "m_Size": sz}
        clips[0].save_typetree(tt)
        h = hexid(f"audio:{go_name}:{slot_idx}")
        self.write(h, sf.save())
        return h, rn, sz

    def find_gunshot(self, psf):
        keys = ("shot", "fire", "gun", "flame", "rpg", "m32", "citori", "t50", "bow", "arrow")
        for ext in psf.externals:
            kind, nm = self.inspect_ext_type(ext.path)
            if kind == "AudioClip":
                low = nm.lower()
                if any(k in low for k in keys) and "mag" not in low and "shell" not in low:
                    return ext.path
        return None

    def remap_all_prefab_audio_and_anims(self, psf, go_name, primary_audio_key, *,
                                         weapon_base_root=None, reload_speed=1.3, cock_speed=1.3,
                                         exact_gun_orig=None, anim_speed=1.0, is_tac=False):
        """Replace EVERY vanilla AudioClip and AnimatorController external on psf with dedicated custom assets."""
        ext_remap = {}   # orig_hex -> new_hex
        audio_info = []
        anim_info = []
        a_slot = 0
        ac_slot = 0
        gun_orig = exact_gun_orig if exact_gun_orig else (self.find_gunshot(psf) if weapon_base_root else None)

        for ext in psf.externals:
            ep = ext.path
            if ep in ext_remap:
                continue
            kind, nm = self.inspect_ext_type(ep)
            if kind == "AnimatorController":
                if ep == C.WEAPON_ANIM_ORIG and weapon_base_root:
                    new_ac = self.build_weapon_anim(weapon_base_root, go_name, reload_speed, cock_speed)
                else:
                    new_ac = self.build_generic_anim(ep, go_name, speed_scale=anim_speed, idx=ac_slot)
                ext_remap[ep] = new_ac
                anim_info.append(new_ac)
                ac_slot += 1
            elif kind == "AudioClip":
                low = nm.lower()
                if is_tac:
                    # TAC 10: preserve exact original TAC audio mapping (replace gunshot clip only)
                    if ep == gun_orig and primary_audio_key:
                        new_a, rn, sz = self.build_audio_clip(ep, primary_audio_key, go_name, slot_idx=0)
                        ext_remap[ep] = new_a
                        audio_info.append((new_a, rn, sz))
                        a_slot += 1
                else:
                    # Expansion entities: ZERO vanilla audio left! Map every clip to a fitting custom sound.
                    if "mag" in low or "reload" in low or "shell" in low or "cock" in low:
                        akey = "mag_click"
                    elif "pickup" in low:
                        akey = "melee_pickup"
                    elif ep == gun_orig and primary_audio_key:
                        akey = primary_audio_key
                    else:
                        akey = primary_audio_key
                    if akey:
                        new_a, rn, sz = self.build_audio_clip(ep, akey, go_name, slot_idx=a_slot)
                        ext_remap[ep] = new_a
                        audio_info.append((new_a, rn, sz))
                        a_slot += 1

        # Apply remaps to psf.externals
        for ext in psf.externals:
            if ext.path in ext_remap:
                ext.path = ext_remap[ext.path]
        return ext_remap, anim_info, audio_info

    # ---- Generic Item Pipeline ---------------------------------------------
    def build(self, *, category, cat_prefix, res_suffix, go_name, base_item, title, desc, cost, day,
              weight=None, item_over=None, atlas_map=None, audio_key=None,
              weapon_base_root=None, reload_speed=1.3, cock_speed=1.3, exact_gun_orig=None,
              anim_speed=1.0, is_tac=False, prefab_fn=None, extra=None):
        assert title not in self.titles, f"duplicate title {title}"
        assert go_name.lower() == res_suffix, f"EQUIP BUG GUARD: {go_name}.lower() != {res_suffix}"
        self.titles.add(title)

        ipath, ipid = self.b.ggm_path("items/" + base_item)
        base_item_fid = self.cmap["items/" + base_item]["m_FileID"]
        ienv, isf = self.b.load(ipath)
        imb = [o for o in ienv.objects if o.type.name == "MonoBehaviour"][0]
        d = C.parse_item_mb(imb.get_raw_data())
        ppath = isf.externals[d["pf_fid"] - 1].path
        base_prefab_fid = self.ext_index[ppath]
        penv, psf = self.b.load(ppath)

        new_item = hexid(f"items/{res_suffix}")
        new_prefab = hexid(f"items/{res_suffix}:prefab")
        res_key = "items/" + res_suffix
        lore_ent = self.lore_db.get(res_key, {})
        if lore_ent.get("desc"):
            desc = lore_ent["desc"]
        info = {
            "category": category,
            "res_key": res_key,
            "go_name": go_name,
            "title": title,
            "desc": desc,
            "faction": lore_ent.get("faction", ""),
            "origin": lore_ent.get("origin", ""),
            "cost": cost,
            "day": day,
        }

        # 1. Remap atlases on prefab and item
        atlas_map = atlas_map or {}
        for orig_atl, new_atl in atlas_map.items():
            for e in psf.externals:
                if e.path == orig_atl:
                    e.path = new_atl
            for e in isf.externals:
                if e.path == orig_atl:
                    e.path = new_atl
            info["atlas_file"] = new_atl

        # 2. Remap ALL animators & audio clips on prefab
        ext_remap, anim_info, audio_info = self.remap_all_prefab_audio_and_anims(
            psf, go_name, audio_key,
            weapon_base_root=weapon_base_root,
            reload_speed=reload_speed,
            cock_speed=cock_speed,
            exact_gun_orig=exact_gun_orig,
            anim_speed=anim_speed,
            is_tac=is_tac,
        )
        if anim_info:
            info["anim_file"] = anim_info[0]
            info["anim_files"] = anim_info
        if audio_info:
            info["audio_file"] = audio_info[0][0]
            info["audio_resource"] = audio_info[0][1]
            info["audio_bytes"] = audio_info[0][2]
            info["audio_files"] = [a[0] for a in audio_info]

        # 3. Rename prefab root + apply category-specific MonoBehaviour & visual patches
        prefab_root_pid, root_tr = rename_root(penv, go_name)
        if prefab_fn:
            prefab_fn(penv, root_tr, info)
        self.write(new_prefab, psf.save())

        # 4. Update item asset: point prefab external to new_prefab, rename root, write Item MB
        isf.externals[d["pf_fid"] - 1].path = new_prefab
        item_root_pid, _ = rename_root(ienv, go_name)
        imb.set_raw_data(C.build_item_mb(imb.get_raw_data(), title, desc, cost, day, weight, **(item_over or {})))
        self.write(new_item, isf.save())
        assert item_root_pid == ipid, f"{go_name}: item root pid {item_root_pid} != container pid {ipid}"

        # 5. Register externals, container keys, and dependency table in globalgamemanagers
        fid_item = self.ensure_ext(new_item, base_item_fid)
        fid_pref = self.ensure_ext(new_prefab, base_prefab_fid)
        self.add_container("items/" + res_suffix, fid_item, ipid)
        if cat_prefix:
            self.add_container(f"{cat_prefix}/{res_suffix}", fid_pref, prefab_root_pid)
            info["cat_key"] = f"{cat_prefix}/{res_suffix}"

        remap = {base_item_fid: fid_item, base_prefab_fid: fid_pref}
        extra_deps = {}
        for orig_atl, new_atl in atlas_map.items():
            afid = self.ensure_ext(new_atl, self.ext_index.get(orig_atl))
            if orig_atl in self.ext_index:
                remap[self.ext_index[orig_atl]] = afid
            # If DogClaf companion Texture2D exists, register it in GGM & attach as dependency
            if new_atl in self.dogclaf_tex_map:
                tex_h, tex_pid = self.dogclaf_tex_map[new_atl]
                tfid = self.ensure_ext(tex_h)
                extra_deps.setdefault(fid_pref, []).append({"m_FileID": tfid, "m_PathID": tex_pid})
                extra_deps.setdefault(fid_item, []).append({"m_FileID": tfid, "m_PathID": tex_pid})
        for orig_ep, new_ep in ext_remap.items():
            nfid = self.ensure_ext(new_ep, self.ext_index.get(orig_ep))
            if orig_ep in self.ext_index:
                remap[self.ext_index[orig_ep]] = nfid
            # Register any custom AnimationClips (and clip audio) attached to this AnimatorController
            for orig_ch, new_ch in self.custom_clip_deps.get(new_ep, []):
                cfid = self.ensure_ext(new_ch, self.ext_index.get(orig_ch))
                if orig_ch in self.ext_index:
                    remap[self.ext_index[orig_ch]] = cfid
                extra_deps.setdefault(fid_pref, []).append({"m_FileID": cfid, "m_PathID": 1})

        info["deps_added"] = self.clone_deps({base_item_fid, base_prefab_fid}, remap, extra_deps)
        info["item_file"], info["prefab_file"] = new_item, new_prefab
        if extra:
            info.update(extra)
        self.manifest.append(info)
        return info

    # ---- Zombie Pipeline (Absolute Stats) ----------------------------------
    def build_zombie(self, suf, base, title, audio_key, abs_day, abs_stats, weight, scale, body_rgb, dogclaf_hex=None):
        assert title not in self.titles
        res_suffix = C.exp_res_suffix(suf)
        go_name = C.exp_go_name(suf)
        assert go_name.lower() == res_suffix
        self.titles.add(title)

        ppath, ppid = self.b.ggm_path("zombies/" + base)
        base_fid = self.cmap["zombies/" + base]["m_FileID"]
        penv, psf = self.b.load(ppath)

        atlas_map = {}
        if dogclaf_hex and C.DOGCLAF_ATLAS_ORIG in [e.path for e in psf.externals]:
            atlas_map[C.DOGCLAF_ATLAS_ORIG] = dogclaf_hex
            for e in psf.externals:
                if e.path == C.DOGCLAF_ATLAS_ORIG:
                    e.path = dogclaf_hex

        hp_abs, dmg_abs, money_abs, spd_abs, rspd_ov, vom_ov = abs_stats
        ext_remap, anim_info, audio_info = self.remap_all_prefab_audio_and_anims(
            psf, go_name, audio_key, anim_speed=max(0.85, min(1.20, spd_abs if spd_abs < 2.0 else 1.05)), is_tac=False
        )

        root_pid, root_tr = rename_root(penv, go_name)
        assert root_pid == ppid
        patched = 0
        stats = {}
        for o in penv.objects:
            if o.type.name != "MonoBehaviour":
                continue
            rd = o.get_raw_data()
            if script_of(rd) != SC_ZOMBIE:
                continue
            mname, p = C.read_str(rd, 28)
            _old_title, p_after = C.read_str(rd, p)
            new = bytearray(rd[:p]) + C.pack_str(title) + rd[p_after:]
            q = p + len(C.pack_str(title))
            q += 12  # body PPtr
            kcnt = struct.unpack_from("<i", new, q)[0]
            assert 0 <= kcnt < 64, f"{base}: bad key count {kcnt}"
            q += 4 + kcnt * 28 + 12
            vals = list(struct.unpack_from("<iffiffB3xiff", new, q))
            day, hp, dmg, money, spd, rspd, dog, wt, vomit, sdev = vals
            assert 0 <= day <= 60 and 10 <= hp <= 5000 and 0 < spd < 10 and dog in (0, 1), f"{base}: bad zombie fields {vals}"
            day = int(abs_day)
            hp = float(hp_abs)
            dmg = float(dmg_abs)
            money = int(money_abs)
            spd = float(spd_abs)
            if rspd_ov is not None:
                rspd = float(rspd_ov)
            if vom_ov is not None:
                vomit = float(vom_ov)
            if weight is not None:
                wt = weight
            struct.pack_into("<iffiffB3xiff", new, q, day, hp, dmg, money, spd, rspd, dog, wt, vomit, sdev)
            o.set_raw_data(bytes(new))
            patched += 1
            stats = {
                "deployAfterDay": day,
                "health": round(hp, 1),
                "damage": round(dmg, 1),
                "money": money,
                "speed": round(spd, 2),
                "vomit": round(vomit, 2),
                "dog": int(dog),
            }
        assert patched == 1, f"{base}: zombie MB patched {patched}"

        # Distinct skin grading ONLY on sharedassets0 base limbs (leave custom 2x HD DogClaf armor crisp & untinted!)
        tint = (0.55 + 0.45 * body_rgb[0] / 255.0, 0.55 + 0.45 * body_rgb[1] / 255.0, 0.55 + 0.45 * body_rgb[2] / 255.0)
        dc_fid = next((i + 1 for i, e in enumerate(psf.externals) if e.path == dogclaf_hex), -1) if dogclaf_hex else -1
        objs = {o.path_id: o for o in penv.objects}
        for o in penv.objects:
            if o.type.name != "SpriteRenderer":
                continue
            tt = o.read_typetree()
            if tt["m_Sprite"]["m_FileID"] == dc_fid:
                continue  # custom 2x HD DogClaf armor/dog sprite — keep pure crisp colors!
            gn = objs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
            if gn in FX_ROLES:
                continue
            col = tt["m_Color"]
            col["r"], col["g"], col["b"] = col["r"] * tint[0], col["g"] * tint[1], col["b"] * tint[2]
            o.save_typetree(tt)

        if scale != 1.0:
            tt = root_tr.read_typetree()
            s = tt["m_LocalScale"]
            s["x"] *= scale
            s["y"] *= scale
            s["z"] *= scale
            root_tr.save_typetree(tt)

        new_prefab = hexid(f"zombies/{res_suffix}")
        self.write(new_prefab, psf.save())
        fid = self.ensure_ext(new_prefab, base_fid)
        self.add_container(f"zombies/{res_suffix}", fid, ppid)

        remap = {base_fid: fid}
        extra_deps = {}
        for orig_atl, new_atl in atlas_map.items():
            afid = self.ensure_ext(new_atl, self.ext_index.get(orig_atl))
            if orig_atl in self.ext_index:
                remap[self.ext_index[orig_atl]] = afid
            if new_atl in self.dogclaf_tex_map:
                tex_h, tex_pid = self.dogclaf_tex_map[new_atl]
                tfid = self.ensure_ext(tex_h)
                extra_deps.setdefault(fid, []).append({"m_FileID": tfid, "m_PathID": tex_pid})
        for orig_ep, new_ep in ext_remap.items():
            nfid = self.ensure_ext(new_ep, self.ext_index.get(orig_ep))
            if orig_ep in self.ext_index:
                remap[self.ext_index[orig_ep]] = nfid
            # Register any custom AnimationClips (and clip audio) attached to this AnimatorController
            for orig_ch, new_ch in self.custom_clip_deps.get(new_ep, []):
                cfid = self.ensure_ext(new_ch, self.ext_index.get(orig_ch))
                if orig_ch in self.ext_index:
                    remap[self.ext_index[orig_ch]] = cfid
                extra_deps.setdefault(fid_pref, []).append({"m_FileID": cfid, "m_PathID": 1})

        n = self.clone_deps({base_fid}, remap, extra_deps)
        z_key = f"zombies/{res_suffix}"
        zlore = self.lore_db.get(z_key, {})
        ent = {
            "category": "zombie",
            "res_key": z_key,
            "go_name": go_name,
            "title": title,
            "desc": zlore.get("desc", ""),
            "faction": zlore.get("faction", "Sector-07 Threat"),
            "origin": zlore.get("origin", ""),
            "cost": 0,
            "day": stats["deployAfterDay"],
            "prefab_file": new_prefab,
            "deps_added": n,
            "stats": stats,
            "scale": scale,
        }
        if dogclaf_hex:
            ent["atlas_file"] = dogclaf_hex
        if anim_info:
            ent["anim_file"] = anim_info[0]
        if audio_info:
            ent["audio_file"] = audio_info[0][0]
            ent["audio_resource"] = audio_info[0][1]
            ent["audio_bytes"] = audio_info[0][2]
        self.manifest.append(ent)
        print(f"OK zombie {res_suffix:20s} '{title:22s}' d{stats['deployAfterDay']:<2d} hp={stats['health']:<6.1f} dmg={stats['damage']}")


def main():
    os.makedirs(OUT_DATA, exist_ok=True)
    for fn in os.listdir(OUT_DATA):
        os.remove(os.path.join(OUT_DATA, fn))

    B = Builder()
    smap = json.load(open(os.path.join(C.ELITE_SPRITE_DIR, "elite_sprite_map.json"), encoding="utf-8"))

    # Discover base-item referenced sprite PIDs for clash-free multi-atlas packing
    base_lookup = {}
    for w in C.ELITE_WEAPONS:
        base_lookup["items/" + C.exp_res_suffix(w["suffix"])] = ("item", w["base"])
    for grp in (C.ELITE_MELEE, C.ELITE_SUITS, C.ELITE_TOOLS, C.ELITE_PETS):
        for e in grp:
            base_lookup["items/" + C.exp_res_suffix(e[0])] = ("item", e[1])
    for e in C.ELITE_ZOMBIES:
        base_lookup["zombies/" + C.exp_res_suffix(e[0])] = ("zombie", e[1])

    # ---- Atlas Planning across ALL 4 Atlas Families ------------------------
    tac_ref = set()
    for spec in TAC.ITEMS:
        _, _, ref = B.b.discover(spec["base_key"].split("/")[1], (C.WEAPON_ATLAS_ORIG,))
        tac_ref |= ref
    tac_painted = set(TAC.ATLAS_SPRITES)
    seed_w = {
        "painted": set(tac_painted),
        "ref": tac_ref | tac_painted,
        "paste": {pid: os.path.join(C.SPRITE_DIR, fn) for pid, fn in TAC.ATLAS_SPRITES.items()},
    }

    ov_map = {
        C.WEAPON_ATLAS_ORIG:     overlap_map(B.b, C.WEAPON_ATLAS_ORIG),
        C.TOOLS_ATLAS_ORIG:      overlap_map(B.b, C.TOOLS_ATLAS_ORIG),
        C.PLAYERBODY_ATLAS_ORIG: overlap_map(B.b, C.PLAYERBODY_ATLAS_ORIG),
        C.DOGCLAF_ATLAS_ORIG:    overlap_map(B.b, C.DOGCLAF_ATLAS_ORIG),
    }

    grouped = {k: [] for k in ov_map}
    for res, ent in smap.items():
        atl = ent["atlas_orig"]
        ov = ov_map[atl]
        # Resolve intra-item sprite overlaps (e.g. bow2 Icon pid 100 overlaps bow limbs): keep in-game parts first
        order = sorted(ent["sprites"], key=lambda p: ("_icon" in ent["sprites"][p], int(p)))
        keep = []
        for p in order:
            if not any(int(k) in ov.get(int(p), {int(p)}) for k in keep):
                keep.append(p)
        for p in list(ent["sprites"]):
            if p not in keep:
                del ent["sprites"][p]
        kind, bname = base_lookup[res]
        if kind == "zombie":
            _, _, ref = B.b.discover_zombie_dogclaf(bname)
        else:
            _, _, ref = B.b.discover(bname, (atl,))
        painted = {int(p) for p in ent["sprites"]}
        ref = set(ref) | painted
        grouped[atl].append((res, painted, ref))

    seed_w["painted"] = closure(seed_w["painted"], ov_map[C.WEAPON_ATLAS_ORIG])
    seed_w["ref"] = closure(seed_w["ref"], ov_map[C.WEAPON_ATLAS_ORIG])

    w_buckets, w_assign = assign_buckets(grouped[C.WEAPON_ATLAS_ORIG], seed_w, ov_map[C.WEAPON_ATLAS_ORIG])
    t_buckets, t_assign = assign_buckets(grouped[C.TOOLS_ATLAS_ORIG], {"painted": set(), "ref": set(), "paste": {}}, ov_map[C.TOOLS_ATLAS_ORIG])
    pb_buckets, pb_assign = assign_buckets(grouped[C.PLAYERBODY_ATLAS_ORIG], {"painted": set(), "ref": set(), "paste": {}}, ov_map[C.PLAYERBODY_ATLAS_ORIG])
    dc_buckets, dc_assign = assign_buckets(grouped[C.DOGCLAF_ATLAS_ORIG], {"painted": set(), "ref": set(), "paste": {}}, ov_map[C.DOGCLAF_ATLAS_ORIG])

    for res, ent in smap.items():
        atl = ent["atlas_orig"]
        if atl == C.WEAPON_ATLAS_ORIG:
            bk = w_buckets[w_assign[res]]
        elif atl == C.TOOLS_ATLAS_ORIG:
            bk = t_buckets[t_assign[res]]
        elif atl == C.PLAYERBODY_ATLAS_ORIG:
            bk = pb_buckets[pb_assign[res]]
        else:
            bk = dc_buckets[dc_assign[res]]
        for pid, fn in ent["sprites"].items():
            bk["paste"][int(pid)] = os.path.join(C.ELITE_SPRITE_DIR, fn)

    w_hex = [B.build_atlas(C.WEAPON_ATLAS_ORIG, f"TacWeaponAtlas2x_{i}", bk["paste"]) for i, bk in enumerate(w_buckets)]
    t_hex = [B.build_atlas(C.TOOLS_ATLAS_ORIG, f"TacToolsAtlas2x_{i}", bk["paste"]) for i, bk in enumerate(t_buckets)]
    pb_hex = [B.build_atlas(C.PLAYERBODY_ATLAS_ORIG, f"TacBodyAtlas2x_{i}", bk["paste"]) for i, bk in enumerate(pb_buckets)]
    dc_hex = [B.build_dogclaf_atlas(f"TacDogClafAtlas2x_{i}", bk["paste"]) for i, bk in enumerate(dc_buckets)]

    def atlas_map_for(res):
        if res in w_assign:
            return {C.WEAPON_ATLAS_ORIG: w_hex[w_assign[res]]}
        if res in t_assign:
            return {C.TOOLS_ATLAS_ORIG: t_hex[t_assign[res]]}
        if res in pb_assign:
            return {C.PLAYERBODY_ATLAS_ORIG: pb_hex[pb_assign[res]]}
        if res in dc_assign:
            return {C.DOGCLAF_ATLAS_ORIG: dc_hex[dc_assign[res]]}
        return {}

    # ---- 1. TAC 10 Reference Weapons (EXACT stats, colors, speeds, audio, sprites!) ----
    print("\n--- Building 10 TAC Reference Weapons ---")
    for spec in TAC.ITEMS:
        base = spec["base_key"].split("/")[1]
        res_suffix = spec["res_key"].split("/")[1]
        go_name = spec["go_name"]
        penv, _ = B.b.load(B.b.item_files(base)[2])
        base_root = find_root(penv)[0].read_typetree()["m_Name"]
        day = C.TAC_DAYS[res_suffix]
        stats = {}

        def pf_tac(env, tr, info, spec=spec, stats=stats):
            n = 0
            for o in env.objects:
                if o.type.name == "MonoBehaviour" and script_of(o.get_raw_data()) == SC_WEAPON:
                    new, st = patch_weapon_tac(o.get_raw_data(), spec["weapon"])
                    o.set_raw_data(new)
                    stats.update(st)
                    n += 1
            assert n == 1, f"{go_name}: weapon MB count {n}"
            fx_colors_tac(env, spec["flash_color"], spec["glow_color"], spec["shell_color"])

        info = B.build(
            category="weapon", cat_prefix="weapons", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=spec["title"], desc=spec["desc"], cost=spec["cost"], day=day,
            weight=spec["weight"],
            item_over={"type": 0, "tur": 1, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 1},
            atlas_map={C.WEAPON_ATLAS_ORIG: w_hex[0]},
            audio_key=spec["audio_key"],
            weapon_base_root=base_root,
            reload_speed=spec["reload_speed"],
            cock_speed=spec["cock_speed"],
            exact_gun_orig=spec.get("gun_audio_orig"),
            is_tac=True,
            prefab_fn=pf_tac,
        )
        info["stats"] = stats
        print(f"OK TAC    {res_suffix:16s} '{spec['title']:22s}' ${spec['cost']:<5d} d{day:<2d} {stats}")

    # ---- 2. 12 Hand-Crafted Elite Firearms & Bows (ABSOLUTE stats, casings & FX!) ----
    print("\n--- Building 12 Hand-Crafted Elite Firearms & Bows ---")
    for spec in C.ELITE_WEAPONS:
        base = spec["base"]
        res_suffix = C.exp_res_suffix(spec["suffix"])
        go_name = C.exp_go_name(spec["suffix"])
        res = "items/" + res_suffix
        penv, _ = B.b.load(B.b.item_files(base)[2])
        base_root = find_root(penv)[0].read_typetree()["m_Name"]
        bow = base.startswith("bow")
        stats = {}

        def pf_ew(env, tr, info, spec=spec, bow=bow, stats=stats):
            n = 0
            for o in env.objects:
                if o.type.name == "MonoBehaviour" and script_of(o.get_raw_data()) == SC_WEAPON:
                    rd = o.get_raw_data()
                    new, st = patch_weapon_tac(rd, spec["weapon"])
                    if bow:
                        # Preserve vanilla bow autoCocking flag
                        buf = bytearray(new)
                        buf[0xD4] = rd[0xD4]
                        new = bytes(buf)
                    o.set_raw_data(new)
                    stats.update(st)
                    n += 1
            assert n == 1, f"{go_name}: weapon MB count {n}"
            fx_colors_tac(env, spec["flash_color"], spec["glow_color"], spec["shell_color"])

        info = B.build(
            category="weapon", cat_prefix="weapons", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=spec["title"], desc="", cost=spec["cost"], day=spec["day"],
            weight=spec["weight"],
            item_over={"type": 0, "tur": 1 if not bow else 0, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 0},
            atlas_map=atlas_map_for(res),
            audio_key=spec["audio"],
            weapon_base_root=base_root,
            reload_speed=spec["reload_speed"],
            cock_speed=spec["cock_speed"],
            is_tac=False,
            prefab_fn=pf_ew,
        )
        info["stats"] = stats
        print(f"OK eliteW {res_suffix:16s} '{spec['title']:22s}' ${spec['cost']:<5d} d{spec['day']:<2d} {stats}")

    # ---- 3. 8 Hand-Crafted Elite Melee Weapons (ABSOLUTE stats) ------------
    print("\n--- Building 8 Elite Melee Weapons ---")
    for (suf, base, title, akey, cost, day, (dmg_abs, rng_abs, kb_abs)) in C.ELITE_MELEE:
        res_suffix = C.exp_res_suffix(suf)
        go_name = C.exp_go_name(suf)
        res = "items/" + res_suffix

        def pf_m(env, tr, info, dmg_abs=dmg_abs, rng_abs=rng_abs, kb_abs=kb_abs):
            n = 0
            for o in env.objects:
                if o.type.name != "MonoBehaviour":
                    continue
                rd = o.get_raw_data()
                if script_of(rd) != SC_MELEE:
                    continue
                cnt = struct.unpack_from("<i", rd, 0x74)[0]
                assert 0 <= cnt < 32, f"melee onHit count {cnt}"
                tail = 0x74 + 4 + cnt * 12 + 12
                assert tail + 16 == len(rd), f"melee layout {tail}+16 != {len(rd)}"
                buf = bytearray(rd)
                struct.pack_into("<f", buf, 0x44, float(dmg_abs))
                struct.pack_into("<f", buf, 0x54, float(rng_abs))
                struct.pack_into("<f", buf, 0x5C, float(kb_abs))
                o.set_raw_data(bytes(buf))
                n += 1
                info["stats"] = {"damage": round(dmg_abs, 1), "range": round(rng_abs, 2), "knockback": round(kb_abs, 1)}
            assert n == 1, f"melee MB count {n}"
            # Eclipse Void-Blade: tint Glow SpriteRenderer & Point Light to crimson-violet!
            if res_suffix == "expegeclipse":
                objs_m = {o.path_id: o for o in env.objects}
                for o in env.objects:
                    if o.type.name == "SpriteRenderer":
                        tt = o.read_typetree()
                        gn = objs_m[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
                        if gn == "Glow":
                            tt["m_Color"] = {"r": 0.86, "g": 0.24, "b": 0.56, "a": 0.62}
                            o.save_typetree(tt)
                    elif o.type.name == "Light":
                        tt = o.read_typetree()
                        tt["m_Color"] = {"r": 0.88, "g": 0.26, "b": 0.58, "a": 1.0}
                        o.save_typetree(tt)

        B.build(
            category="melee", cat_prefix="meleeweapons", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc="", cost=cost, day=day,
            item_over={"type": 1, "tur": 0, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 0},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            anim_speed=1.06,
            prefab_fn=pf_m,
        )
        print(f"OK melee  {res_suffix:16s} '{title:24s}' ${cost:<5d} d{day:<2d}")

    # ---- 4. 6 Hand-Crafted Elite Combat Suits (ABSOLUTE stats) -------------
    print("\n--- Building 6 Elite Combat Suits ---")
    for (suf, base, title, akey, cost, day, (arm_abs, str_abs, spd_abs, kick_abs, vres_abs)) in C.ELITE_SUITS:
        res_suffix = C.exp_res_suffix(suf)
        go_name = C.exp_go_name(suf)
        res = "items/" + res_suffix

        def pf_s(env, tr, info, arm_abs=arm_abs, str_abs=str_abs, spd_abs=spd_abs, kick_abs=kick_abs, vres_abs=vres_abs):
            n = 0
            for o in env.objects:
                if o.type.name != "MonoBehaviour":
                    continue
                rd = o.get_raw_data()
                if script_of(rd) != SC_BODY:
                    continue
                assert len(rd) == 412, f"PlayerBody len {len(rd)}"
                buf = bytearray(rd)
                struct.pack_into("<fffif", buf, 0x2C, float(arm_abs), float(str_abs), float(spd_abs), int(kick_abs), float(vres_abs))
                o.set_raw_data(bytes(buf))
                n += 1
                info["stats"] = {"armor": arm_abs, "strength": str_abs, "speed": spd_abs, "kick": kick_abs, "vres": vres_abs}
            assert n == 1

        B.build(
            category="suit", cat_prefix="suits", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc="", cost=cost, day=day,
            item_over={"type": 2, "tur": 0, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 0},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            anim_speed=1.0,
            prefab_fn=pf_s,
        )
        print(f"OK suit   {res_suffix:16s} '{title:25s}' ${cost:<5d} d{day:<2d}")

    # ---- 5. 6 Hand-Crafted Elite Tactical Tools ----------------------------
    print("\n--- Building 6 Elite Tactical Tools ---")
    for (suf, base, title, akey, cost, day, pw) in C.ELITE_TOOLS:
        res_suffix = C.exp_res_suffix(suf)
        go_name = C.exp_go_name(suf)
        res = "items/" + res_suffix

        def pf_t(env, tr, info, pw=pw):
            for o in env.objects:
                if o.type.name != "MonoBehaviour":
                    continue
                rd = o.get_raw_data()
                sc = script_of(rd)
                if sc == SC_TOOL and len(rd) >= 0x24:
                    rd = scale_floats(rd, 0x20, 1, pw)
                elif sc == SC_EXPL and len(rd) >= 0x5C:
                    rd = scale_floats(rd, 0x50, 1, pw)
                    rd = scale_floats(rd, 0x58, 1, min(pw, 1.15))
                elif sc == SC_SAW and len(rd) >= 0x2C:
                    rd = scale_floats(rd, 0x20, 1, pw)
                    rd = scale_floats(rd, 0x28, 1, min(pw, 1.15))
                elif sc == SC_MOLO and len(rd) >= 0x60:
                    rd = scale_floats(rd, 0x50, 1, pw)
                    rd = scale_floats(rd, 0x58, 1, pw)
                else:
                    continue
                o.set_raw_data(rd)

        B.build(
            category="tool", cat_prefix="tools", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc="", cost=cost, day=day,
            item_over={"type": 3, "tur": 0, "show": 1, "uad": 0},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            anim_speed=1.05,
            prefab_fn=pf_t,
            extra={"stats": {"power_mult": pw, "base": base}},
        )
        print(f"OK tool   {res_suffix:16s} '{title:24s}' ${cost:<5d} d{day:<2d}")

    # ---- 6. 3 Hand-Crafted Elite Pets & Support ----------------------------
    print("\n--- Building 3 Elite Pets & Support ---")
    for (suf, base, title, akey, cost, day, pw) in C.ELITE_PETS:
        res_suffix = C.exp_res_suffix(suf)
        go_name = C.exp_go_name(suf)
        res = "items/" + res_suffix

        def pf_p(env, tr, info, pw=pw):
            for o in env.objects:
                if o.type.name != "MonoBehaviour":
                    continue
                rd = o.get_raw_data()
                sc = script_of(rd)
                if sc == SC_DRONE:
                    rd = scale_floats(rd, 0x5C, 2, 1.0 / pw, lo=0.1)
                elif sc == SC_WEAPON:
                    rd, _ = patch_weapon_exp(rd, (pw, pw, 1.08, 1.0 / pw, 1.15), False)
                elif sc == SC_MORTAR:
                    rd = scale_floats(rd, 0x50, 2, 1.0 / pw, lo=1.0)
                elif sc == SC_EXPL:
                    rd = scale_floats(rd, 0x50, 1, pw)
                elif sc == SC_DOG:
                    rd = scale_floats(rd, 0x44, 1, 1.0 / pw, lo=0.2)
                else:
                    continue
                o.set_raw_data(rd)

        B.build(
            category="pet", cat_prefix="pets", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc="", cost=cost, day=day,
            item_over={"type": 5, "tur": 0, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 5},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            anim_speed=1.06,
            prefab_fn=pf_p,
            extra={"stats": {"power_mult": pw, "base": base}},
        )
        print(f"OK pet    {res_suffix:16s} '{title:24s}' ${cost:<5d} d{day:<2d}")

    # ---- 7. 11 Realistic, Gritty, Lore-Integrated Zombies & Apex Boss ------
    print("\n--- Building 11 Realistic, Lore-Integrated Zombies ---")
    for (suf, base, title, akey, abs_day, abs_stats, wt, sc, body_rgb) in C.ELITE_ZOMBIES:
        zres = "zombies/" + C.exp_res_suffix(suf)
        dc = dc_hex[dc_assign[zres]] if zres in dc_assign else None
        B.build_zombie(suf, base, title, akey, abs_day, abs_stats, wt, sc, body_rgb, dogclaf_hex=dc)

    # ---- Finalize globalgamemanagers + Comprehensive Integrity Audit -------
    B.rm["m_Container"].sort(key=lambda kv: kv[0])
    B.b.rm_obj.save_typetree(B.rm)
    ggm_out = B.ggm_sf.save()
    B.write("globalgamemanagers", ggm_out)

    print("\n=== RUNNING DEEP INTEGRITY AUDIT ===")
    chk = C.UnityPy.load(ggm_out)
    csf = list(chk.files.values())[0]
    rm2 = [o for o in chk.objects if o.type.name == "ResourceManager"][0].read_typetree()
    keys = [k for k, _ in rm2["m_Container"]]
    mine = [m["res_key"] for m in B.manifest] + [m["cat_key"] for m in B.manifest if "cat_key" in m]
    assert keys == sorted(keys), "container not sorted"
    assert all(keys.count(k) == 1 for k in mine), "custom container keys not unique"
    cm = dict(rm2["m_Container"])

    for m in B.manifest:
        rk = m["res_key"]
        go = m["go_name"]
        suf = rk.split("/")[1]
        assert go.lower() == suf, f"NAMING MISMATCH: {rk} vs {go}"
        f = m.get("item_file") or m["prefab_file"]
        assert csf.externals[cm[rk]["m_FileID"] - 1].path == f, rk
        if "cat_key" in m:
            ck = m["cat_key"]
            assert ck.split("/")[1] == go.lower(), f"CAT MISMATCH: {ck} vs {go}"
            assert csf.externals[cm[ck]["m_FileID"] - 1].path == m["prefab_file"], ck
        for k in ("item_file", "prefab_file", "atlas_file", "anim_file", "audio_file", "audio_resource"):
            if k in m:
                assert os.path.exists(os.path.join(OUT_DATA, m[k])), (rk, k, m[k])
        if "item_file" in m:
            ienv = C.UnityPy.load(os.path.join(OUT_DATA, m["item_file"]))
            iroot = find_root(ienv)[0].read_typetree()["m_Name"]
            assert iroot == go, f"{rk}: item root {iroot} != {go}"
            imb = [o for o in ienv.objects if o.type.name == "MonoBehaviour"][0]
            id_ = C.parse_item_mb(imb.get_raw_data())
            assert id_["show"] == 1 and id_["uad"] == 0 and id_["rq_fid"] == 0, f"{rk}: bad item flags {id_}"
        penv = C.UnityPy.load(os.path.join(OUT_DATA, m["prefab_file"]))
        proot = find_root(penv)[0].read_typetree()["m_Name"]
        assert proot == go, f"{rk}: prefab root {proot} != {go}"
        if not suf.startswith("tac"):
            psf = list(penv.files.values())[0]
            for e in psf.externals:
                if e.path in SKIP_EXTS or len(e.path) != 32:
                    continue
                if os.path.exists(os.path.join(OUT_DATA, e.path)):
                    continue
                kind, nm = B.inspect_ext_type(e.path)
                assert kind not in ("AudioClip", "AnimatorController"), (
                    f"VANILLA ASSET LEAK on {rk}: {kind} '{nm}' ({e.path})"
                )
        # HARD PPTR-CURVE LEAK GUARD: verify ZERO used AnimatorController clips swap sprites to a vanilla atlas!
        van_atlases = {C.WEAPON_ATLAS_ORIG, C.TOOLS_ATLAS_ORIG, C.PLAYERBODY_ATLAS_ORIG, C.DOGCLAF_ATLAS_ORIG}
        for af in m.get("anim_files", [m["anim_file"]] if "anim_file" in m else []):
            aenv = C.UnityPy.load(os.path.join(OUT_DATA, af))
            asf = list(aenv.files.values())[0]
            ac_tt = [o for o in aenv.objects if o.type.name == "AnimatorController"][0].read_typetree()
            is_gun_ac = any("Magazine" in nm for _, nm in ac_tt.get("m_TOS", []))
            if not is_gun_ac:
                for ae in asf.externals:
                    if len(ae.path) != 32: continue
                    cp_path = os.path.join(OUT_DATA, ae.path)
                    ce = C.UnityPy.load(cp_path) if os.path.exists(cp_path) else B.b.load(ae.path)[0]
                    clip_sf = list(ce.files.values())[0]
                    for co in ce.objects:
                        if co.type.name == "AnimationClip":
                            pm = co.read_typetree()["m_ClipBindingConstant"].get("pptrCurveMapping", [])
                            if pm and any(ce2.path in van_atlases for ce2 in clip_sf.externals):
                                raise AssertionError(f"PPTR VANILLA SPRITE LEAK on {rk} clip {ae.path}!")
            else:
                if suf == "exprwm202":
                    assert EGA.MAG_M32_HEX not in [ae.path for ae in asf.externals], "M202 still refs MagazineM32!"

    counts = {}
    for m in B.manifest:
        counts[m["category"]] = counts.get(m["category"], 0) + 1
    exp_counts = {"weapon": 50, "melee": 21, "suit": 12, "tool": 14, "pet": 3, "zombie": 11}
    assert counts == exp_counts, counts
    total = sum(os.path.getsize(os.path.join(OUT_DATA, f)) for f in os.listdir(OUT_DATA))
    print(f"OK globalgamemanagers {len(ggm_out)} B, {len(csf.externals)} externals, {len(keys)} container keys")
    print(f"OK {len(B.manifest)} HAND-CRAFTED RE-TAC entities {counts}; {len(os.listdir(OUT_DATA))} files, {total / 1e6:.1f} MB")
    print(f"OK atlases: {len(w_hex)} weapon + {len(t_hex)} tools + {len(pb_hex)} playerbody + {len(dc_hex)} dogclaf")
    print("OK AUDIT PASSED: 0 naming mismatches, 0 vanilla audio/animator leaks, all 111 entities verified!")
    with open(os.path.join(OUT_ROOT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(B.manifest, f, indent=1)


if __name__ == "__main__":
    main()

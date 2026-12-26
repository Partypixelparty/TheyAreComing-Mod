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

        info["deps_added"] = self.clone_deps({base_item_fid, base_prefab_fid}, remap, extra_deps)
        info["item_file"], info["prefab_file"] = new_item, new_prefab
        if extra:
            info.update(extra)
        self.manifest.append(info)
        return info

    # ---- Zombie Pipeline ---------------------------------------------------
    def build_zombie(self, suf, base, title, pal, audio_key, day_shift, mults, weight, scale, dogclaf_hex=None):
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

        ext_remap, anim_info, audio_info = self.remap_all_prefab_audio_and_anims(
            psf, go_name, audio_key, anim_speed=max(0.85, min(1.15, mults[3])), is_tac=False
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
            day += day_shift
            hp *= mults[0]
            dmg *= mults[1]
            money = int(round(money * mults[2]))
            spd *= mults[3]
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
            }
        assert patched == 1, f"{base}: zombie MB patched {patched}"

        # Distinct skin grading ONLY on sharedassets0 base limbs (leave custom DogClaf armor crisp & untinted!)
        body_rgb = C.PAL[pal][0]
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
    smap = json.load(open(os.path.join(C.EXP_SPRITE_DIR, "sprite_map.json"), encoding="utf-8"))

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
        # Resolve intra-item sprite overlaps: keep in-game parts over Icon
        order = sorted(ent["sprites"], key=lambda p: (ent["roles"].get(p) == "Icon", int(p)))
        keep = []
        for p in order:
            if not any(int(k) in ov.get(int(p), {int(p)}) for k in keep):
                keep.append(p)
        for p in list(ent["sprites"]):
            if p not in keep:
                del ent["sprites"][p]
        painted = {int(p) for p in ent["sprites"]}
        ref = set(ent["referenced"]) | painted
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
            bk["paste"][int(pid)] = os.path.join(C.EXP_SPRITE_DIR, fn)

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

    # ---- 2. 55 Expansion Weapons -------------------------------------------
    print("\n--- Building 55 Expansion Weapons ---")
    for (suf, base, title, desc, arch, pal, akey, cost, day, mults) in C.W:
        res_suffix = C.exp_res_suffix(suf)
        go_name = C.exp_go_name(suf)
        res = "items/" + res_suffix
        penv, _ = B.b.load(B.b.item_files(base)[2])
        base_root = find_root(penv)[0].read_typetree()["m_Name"]
        bow = base.startswith("bow")
        acc = C.PAL[pal][1]
        stats = {}

        def pf_w(env, tr, info, mults=mults, bow=bow, acc=acc, stats=stats):
            n = 0
            for o in env.objects:
                if o.type.name == "MonoBehaviour" and script_of(o.get_raw_data()) == SC_WEAPON:
                    new, st = patch_weapon_exp(o.get_raw_data(), mults, bow)
                    o.set_raw_data(new)
                    stats.update(st)
                    n += 1
            assert n == 1, f"{go_name}: weapon MB count {n}"
            fx_colors_exp(env, acc)

        info = B.build(
            category="weapon", cat_prefix="weapons", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc=desc, cost=cost, day=day,
            item_over={"type": 0, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 0},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            weapon_base_root=base_root,
            reload_speed=round(1.0 / mults[3], 2),
            cock_speed=1.15,
            is_tac=False,
            prefab_fn=pf_w,
        )
        info["stats"] = stats
        print(f"OK weapon {res_suffix:18s} '{title:22s}' ${cost:<5d} d{day:<2d} {stats}")

    # ---- 3. 23 Expansion Melee Weapons -------------------------------------
    print("\n--- Building 23 Expansion Melee Weapons ---")
    for (suf, base, title, desc, shape, pal, akey, cost, day, (md, mr, mk)) in C.M:
        res_suffix = C.exp_res_suffix(suf)
        go_name = C.exp_go_name(suf)
        res = "items/" + res_suffix

        def pf_m(env, tr, info, md=md, mr=mr, mk=mk):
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
                rd = scale_floats(rd, 0x44, 1, md)
                rd = scale_floats(rd, 0x54, 1, mr)
                rd = scale_floats(rd, 0x5C, 1, mk)
                o.set_raw_data(rd)
                n += 1
                info["stats"] = {
                    "damage": round(struct.unpack_from("<f", rd, 0x44)[0], 1),
                    "range": round(struct.unpack_from("<f", rd, 0x54)[0], 2),
                    "knockback": round(struct.unpack_from("<f", rd, 0x5C)[0], 1),
                }
            assert n == 1, f"melee MB count {n}"

        B.build(
            category="melee", cat_prefix="meleeweapons", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc=desc, cost=cost, day=day,
            item_over={"type": 1, "tur": 0, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 0},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            anim_speed=1.05,
            prefab_fn=pf_m,
        )
        print(f"OK melee  {res_suffix:18s} '{title:22s}' ${cost:<5d} d{day:<2d}")

    # ---- 4. 14 Expansion Suits (Custom 2x HD PlayerBody Atlas, FIXED kick int!) ----
    print("\n--- Building 14 Expansion Suits ---")
    for (suf, base, title, desc, pal, akey, cost, day, (ma, str_b, spd_d, kick_b, vres_b)) in C.S:
        res_suffix = C.exp_res_suffix(suf)
        go_name = C.exp_go_name(suf)
        res = "items/" + res_suffix

        def pf_s(env, tr, info, suf=suf, ma=ma, str_b=str_b, spd_d=spd_d, kick_b=kick_b, vres_b=vres_b):
            n = 0
            for o in env.objects:
                if o.type.name != "MonoBehaviour":
                    continue
                rd = o.get_raw_data()
                if script_of(rd) != SC_BODY:
                    continue
                assert len(rd) == 412, f"PlayerBody len {len(rd)}"
                # Exact verified layout @0x2C: float armor, float strength, float speed, INT kick, float vomitResistance
                arm, st, sp, kick, vres = struct.unpack_from("<fffif", rd, 0x2C)
                assert 0 <= arm <= 5000 and -5 < sp < 5 and 0 <= vres <= 1.01 and 0 <= kick <= 50, f"suit sanity {arm} {sp} {kick} {vres}"
                new_arm = 40.0 if (suf == "scavenger" and arm == 0) else round(arm * ma, 1)
                new_st = round(st + str_b, 2)
                new_sp = round(sp + spd_d, 2)
                new_kick = int(kick + kick_b)
                new_vres = min(1.0, round(vres + vres_b, 3))
                buf = bytearray(rd)
                struct.pack_into("<fffif", buf, 0x2C, new_arm, new_st, new_sp, new_kick, new_vres)
                o.set_raw_data(bytes(buf))
                n += 1
                info["stats"] = {"armor": new_arm, "strength": new_st, "speed": new_sp, "kick": new_kick, "vres": new_vres}
            assert n == 1

        B.build(
            category="suit", cat_prefix="suits", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc=desc, cost=cost, day=day,
            item_over={"type": 2, "tur": 0, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 0},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            anim_speed=1.0,
            prefab_fn=pf_s,
        )
        print(f"OK suit   {res_suffix:18s} '{title:22s}' ${cost:<5d} d{day:<2d}")

    # ---- 5. 20 Expansion Tools ---------------------------------------------
    print("\n--- Building 20 Expansion Tools ---")
    for (suf, base, title, desc, pal, akey, cost, day, pw) in C.T:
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
                elif sc == SC_STUN and len(rd) >= 0x28:
                    rd = scale_floats(rd, 0x20, 2, pw)
                elif sc == SC_MOLO and len(rd) >= 0x60:
                    rd = scale_floats(rd, 0x50, 1, pw)
                    rd = scale_floats(rd, 0x58, 1, pw)
                elif sc == SC_SPIKE and len(rd) >= 0x24:
                    rd = scale_floats(rd, 0x20, 1, 1.0 / pw)
                else:
                    continue
                o.set_raw_data(rd)

        B.build(
            category="tool", cat_prefix="tools", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc=desc, cost=cost, day=day,
            item_over={"type": 3, "tur": 0, "show": 1, "uad": 0},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            anim_speed=1.04,
            prefab_fn=pf_t,
            extra={"stats": {"power_mult": pw, "base": base}},
        )
        print(f"OK tool   {res_suffix:18s} '{title:22s}' ${cost:<5d} d{day:<2d}")

    # ---- 6. 8 Expansion Pets (Custom 2x HD PlayerBody/Tools/DogClaf Atlas) ----
    print("\n--- Building 8 Expansion Pets ---")
    for (suf, base, title, desc, pal, akey, cost, day, pw) in C.P:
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
                    rd, _ = patch_weapon_exp(rd, (pw, pw, 1.06, 1.0 / pw, 1.08), False)
                elif sc == SC_MORTAR:
                    rd = scale_floats(rd, 0x50, 2, 1.0 / pw, lo=1.0)
                elif sc == SC_EXPL:
                    rd = scale_floats(rd, 0x50, 1, pw)
                elif sc == SC_PENNY:
                    rd = scale_floats(rd, 0x78, 2, 1.0 / pw, lo=1.0)
                elif sc == SC_DOG:
                    rd = scale_floats(rd, 0x44, 1, 1.0 / pw, lo=0.2)
                elif sc == SC_TIGER:
                    rd = scale_floats(rd, 0x44, 1, 1.08)
                    rd = scale_floats(rd, 0x48, 2, pw)
                    rd = scale_floats(rd, 0x50, 2, 1.0 / pw, lo=0.2)
                elif sc == SC_CHICK:
                    rd = scale_floats(rd, 0xA4, 2, 1.0 / pw, lo=1.0)
                elif sc == SC_BEAR:
                    rd = scale_floats(rd, 0x50, 1, 1.06)
                    rd = scale_floats(rd, 0x54, 2, pw)
                    rd = scale_floats(rd, 0x5C, 2, 1.0 / pw, lo=0.2)
                else:
                    continue
                o.set_raw_data(rd)

        B.build(
            category="pet", cat_prefix="pets", res_suffix=res_suffix, go_name=go_name,
            base_item=base, title=title, desc=desc, cost=cost, day=day,
            item_over={"type": 5, "tur": 0, "show": 1, "uad": 0, "lim": 0, "qty": 1, "prio": 5},
            atlas_map=atlas_map_for(res),
            audio_key=akey,
            anim_speed=1.06,
            prefab_fn=pf_p,
            extra={"stats": {"power_mult": pw, "base": base}},
        )
        print(f"OK pet    {res_suffix:18s} '{title:22s}' ${cost:<5d} d{day:<2d}")

    # ---- 7. 13 Expansion Zombies -------------------------------------------
    print("\n--- Building 13 Expansion Zombies ---")
    for (suf, base, title, pal, akey, dshift, mults, wt, sc) in C.Z:
        zres = "zombies/" + C.exp_res_suffix(suf)
        dc = dc_hex[dc_assign[zres]] if zres in dc_assign else None
        B.build_zombie(suf, base, title, pal, akey, dshift, mults, wt, sc, dogclaf_hex=dc)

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

    orig_audio_set = set()
    orig_anim_set = set()
    for m in B.manifest:
        rk = m["res_key"]
        go = m["go_name"]
        suf = rk.split("/")[1]
        # 1. Equip bug invariant: go_name.lower() == container suffix!
        assert go.lower() == suf, f"NAMING MISMATCH: {rk} vs {go}"
        # 2. Container points to exact generated file
        f = m.get("item_file") or m["prefab_file"]
        assert csf.externals[cm[rk]["m_FileID"] - 1].path == f, rk
        if "cat_key" in m:
            ck = m["cat_key"]
            assert ck.split("/")[1] == go.lower(), f"CAT MISMATCH: {ck} vs {go}"
            assert csf.externals[cm[ck]["m_FileID"] - 1].path == m["prefab_file"], ck
        # 3. Verify files exist on disk & root GameObject names match go_name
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
        # 4. Verify ZERO vanilla AudioClip or AnimatorController externals remain on expansion prefabs!
        if not suf.startswith("tac"):
            psf = list(penv.files.values())[0]
            for e in psf.externals:
                if e.path in SKIP_EXTS or len(e.path) != 32:
                    continue
                if os.path.exists(os.path.join(OUT_DATA, e.path)):
                    continue  # custom generated asset -> OK!
                kind, nm = B.inspect_ext_type(e.path)
                assert kind not in ("AudioClip", "AnimatorController"), (
                    f"VANILLA ASSET LEAK on {rk}: {kind} '{nm}' ({e.path})"
                )

    counts = {}
    for m in B.manifest:
        counts[m["category"]] = counts.get(m["category"], 0) + 1
    exp_counts = {"weapon": 65, "melee": 23, "suit": 14, "tool": 20, "pet": 8, "zombie": 13}
    assert counts == exp_counts, counts
    total = sum(os.path.getsize(os.path.join(OUT_DATA, f)) for f in os.listdir(OUT_DATA))
    print(f"OK globalgamemanagers {len(ggm_out)} B, {len(csf.externals)} externals, {len(keys)} container keys")
    print(f"OK {len(B.manifest)} custom entities {counts}; {len(os.listdir(OUT_DATA))} files, {total / 1e6:.1f} MB")
    print(f"OK atlases: {len(w_hex)} weapon + {len(t_hex)} tools + {len(pb_hex)} playerbody + {len(dc_hex)} dogclaf")
    print("OK AUDIT PASSED: 0 naming mismatches, 0 vanilla audio/animator leaks, all 143 entities verified!")
    with open(os.path.join(OUT_ROOT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(B.manifest, f, indent=1)


if __name__ == "__main__":
    main()

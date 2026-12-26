# -*- coding: utf-8 -*-
"""Build the full content expansion: 10 Tactical Arsenal Pack guns + 133 new entities.

  65 weapons, 23 melee, 14 suits, 20 tools, 8 pets, 13 zombies = 143

Outputs (never touches mod_build/orig/):
  mod_build/custom_assets/assets/bin/Data/globalgamemanagers
  mod_build/custom_assets/assets/bin/Data/<new asset files + .resource audio>
  mod_build/custom_assets/manifest.json
"""
import copy
import hashlib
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


def hexid(tag):
    return hashlib.md5(f"tac-re-v10:{tag}".encode()).hexdigest()


def crc(s):
    return zlib.crc32(s.encode()) & 0xFFFFFFFF


def script_of(rd):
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


def fx_colors(env, acc):
    a = [v / 255 for v in acc]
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
        else:
            continue
        o.save_typetree(tt)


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
        self.atlas_fids = {}
        self.manifest = []
        self.audio_meta = json.load(open(os.path.join(C.AUDIO_DIR, "audio_manifest.json"), encoding="utf-8"))
        self.audio_res = {}
        self.titles = set()

    # ---- ggm helpers -----------------------------------------------------
    def add_ext(self, path, like_fid=None):
        tmpl = self.ggm_sf.externals[like_fid - 1] if like_fid else self.template_ext
        fi = copy.copy(tmpl)
        fi.path = path
        self.ggm_sf.externals.append(fi)
        return len(self.ggm_sf.externals)

    def add_container(self, key, fid, pid):
        assert key not in self.cmap, f"duplicate container key {key}"
        self.cmap[key] = {"m_FileID": fid, "m_PathID": pid}
        self.rm["m_Container"].append((key, {"m_FileID": fid, "m_PathID": pid}))

    def clone_deps(self, remap):
        n = 0
        for dep in self.orig_deps:
            f = dep["m_Object"]["m_FileID"]
            if f in remap and f in self._dep_src:
                self.rm["m_DependentAssets"].append({
                    "m_Object": {"m_FileID": remap[f], "m_PathID": dep["m_Object"]["m_PathID"]},
                    "m_Dependencies": [{"m_FileID": remap.get(d["m_FileID"], d["m_FileID"]), "m_PathID": d["m_PathID"]}
                                       for d in dep["m_Dependencies"]],
                })
                n += 1
        return n

    def write(self, hexname, data):
        with open(os.path.join(OUT_DATA, hexname), "wb") as f:
            f.write(data)

    # ---- atlases -----------------------------------------------------------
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
            st["m_Offset"]["x"] *= SCALE; st["m_Offset"]["y"] *= SCALE
            st["m_PixelsToUnits"] *= SCALE
            rd = st["m_RD"]
            for k in ("x", "y", "width", "height"):
                rd["textureRect"][k] *= SCALE
            rd["textureRectOffset"]["x"] *= SCALE; rd["textureRectOffset"]["y"] *= SCALE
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
                done.append((o.path_id, sp))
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
        chk = C.UnityPy.load(out)
        cobj = {o.path_id: o for o in chk.objects}
        for pid, exp in done:
            got = cobj[pid].read().image.convert("RGBA")
            assert got.tobytes() == exp.tobytes(), f"atlas {tag} pixel mismatch pid {pid}"
        print(f"OK atlas {tag:22s} -> {h[:8]} {nw}x{nh} ({len(done)} custom sprites pixel-verified)")
        return h

    def atlas_fid(self, orig_hex, h):
        if h not in self.atlas_fids:
            self.atlas_fids[h] = self.add_ext(h, self.ext_index.get(orig_hex))
        return self.atlas_fids[h]

    # ---- animator ----------------------------------------------------------
    def build_anim(self, base_name, go_name, reload_speed, cock_speed):
        env, sf = self.b.load(C.WEAPON_ANIM_ORIG)
        ac_obj = [o for o in env.objects if o.type.name == "AnimatorController"][0]
        ac = ac_obj.read_typetree()
        pairs = [(f"Magazine{base_name}", f"Magazine{go_name}", reload_speed), (f"Cock{base_name}", f"Cock{go_name}", cock_speed)]
        hmap, nmap = {}, {}
        for o_, n_, _ in pairs:
            hmap[crc(o_)] = crc(n_); hmap[crc("Base Layer." + o_)] = crc("Base Layer." + n_)
            nmap[o_] = n_; nmap["Base Layer." + o_] = "Base Layer." + n_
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
        assert cnt.get(f"Magazine{base_name}") == 1, f"{go_name}: magazine state count {cnt}"
        assert cnt.get(f"Cock{base_name}", 0) <= 1
        tos = []
        for h, nm in ac["m_TOS"]:
            if nm in nmap:
                nn = nmap[nm]; tos.append((crc(nn), nn))
            elif f"Magazine{base_name}" in nm or f"Cock{base_name}" in nm:
                nn = nm.replace(f"Magazine{base_name}", f"Magazine{go_name}").replace(f"Cock{base_name}", f"Cock{go_name}")
                tos.append((crc(nn), nn))
            else:
                tos.append((h, nm))
        ac["m_TOS"] = tos
        ac_obj.save_typetree(ac)
        h = hexid("anim:" + go_name)
        self.write(h, sf.save())
        return h

    # ---- audio ---------------------------------------------------------------
    def find_gunshot(self, psf):
        skip = {"globalgamemanagers.assets", "sharedassets0.assets", C.WEAPON_ATLAS_ORIG, C.WEAPON_ANIM_ORIG}
        keys = ("shot", "fire", "gun", "flame", "rpg", "m32", "citori", "t50")
        for ext in psf.externals:
            if ext.path in skip or len(ext.path) != 32:
                continue
            try:
                env, _ = self.b.load(ext.path)
            except KeyError:
                continue
            clips = [o for o in env.objects if o.type.name == "AudioClip"]
            for co in clips:
                nm = co.read_typetree()["m_Name"].lower()
                if any(k in nm for k in keys) and "mag" not in nm and "shell" not in nm:
                    return ext.path
        return None

    def build_audio(self, orig_audio_path, akey, go_name):
        am = self.audio_meta[akey]
        if akey not in self.audio_res:
            fsb = open(os.path.join(C.AUDIO_DIR, am["file"]), "rb").read()
            rn = f"{hexid('audiores:' + akey)}.resource"
            self.write(rn, fsb)
            self.audio_res[akey] = (rn, len(fsb))
        rn, sz = self.audio_res[akey]
        env, sf = self.b.load(orig_audio_path)
        clips = [o for o in env.objects if o.type.name == "AudioClip"]
        assert len(clips) == 1, f"{orig_audio_path}: {len(clips)} clips"
        tt = clips[0].read_typetree()
        tt["m_Name"] = f"TacShot{go_name}"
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
        h = hexid("audio:" + go_name)
        self.write(h, sf.save())
        return h, rn, sz

    # ---- generic item pipeline -----------------------------------------------
    def build(self, *, category, cat_prefix, res_suffix, go_name, base_item, title, desc, cost, day,
              weight=None, item_over=None, atlas_orig=None, atlas_hex=None, anim=None, audio=None,
              prefab_fn=None, item_tint=None, extra=None):
        assert title not in self.titles, f"duplicate title {title}"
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
        remap_ggm = {base_item_fid: None, base_prefab_fid: None}
        info = {"category": category, "res_key": "items/" + res_suffix, "go_name": go_name,
                "title": title, "cost": cost, "day": day}

        # prefab externals
        if atlas_orig:
            n = 0
            for e in psf.externals:
                if e.path == atlas_orig:
                    e.path = atlas_hex; n += 1
            info["atlas_file"] = atlas_hex
        if anim:
            n = 0
            for e in psf.externals:
                if e.path == C.WEAPON_ANIM_ORIG:
                    e.path = anim; n += 1
            assert n == 1, f"{go_name}: anim ext count {n}"
            info["anim_file"] = anim
        if audio:
            orig_a, new_a, rn, sz = audio
            n = 0
            for e in psf.externals:
                if e.path == orig_a:
                    e.path = new_a; n += 1
            assert n == 1, f"{go_name}: audio ext count {n}"
            info.update(audio_file=new_a, audio_resource=rn, audio_bytes=sz)

        prefab_root_pid, root_tr = rename_root(penv, go_name)
        if prefab_fn:
            prefab_fn(penv, root_tr, info)
        self.write(new_prefab, psf.save())

        # item asset
        if atlas_orig and atlas_orig in [e.path for e in isf.externals]:
            for e in isf.externals:
                if e.path == atlas_orig:
                    e.path = atlas_hex
        isf.externals[d["pf_fid"] - 1].path = new_prefab
        item_root_pid, _ = rename_root(ienv, go_name)
        imb.set_raw_data(C.build_item_mb(imb.get_raw_data(), title, desc, cost, day, weight, **(item_over or {})))
        if item_tint:
            tint_srs(ienv, item_tint)
        self.write(new_item, isf.save())
        assert item_root_pid == ipid, f"{go_name}: item root pid {item_root_pid} != container pid {ipid}"

        fid_item = self.add_ext(new_item, base_item_fid)
        fid_pref = self.add_ext(new_prefab, base_prefab_fid)
        self.add_container("items/" + res_suffix, fid_item, ipid)
        if cat_prefix:
            self.add_container(f"{cat_prefix}/{res_suffix}", fid_pref, prefab_root_pid)
            info["cat_key"] = f"{cat_prefix}/{res_suffix}"
        remap = {base_item_fid: fid_item, base_prefab_fid: fid_pref}
        if atlas_orig and atlas_orig in self.ext_index:
            remap[self.ext_index[atlas_orig]] = self.atlas_fid(atlas_orig, atlas_hex)
        if anim and C.WEAPON_ANIM_ORIG in self.ext_index:
            remap[self.ext_index[C.WEAPON_ANIM_ORIG]] = self.add_ext(anim)
        elif anim:
            self.add_ext(anim)
        if audio:
            if audio[0] in self.ext_index:
                remap[self.ext_index[audio[0]]] = self.add_ext(audio[1], self.ext_index[audio[0]])
            else:
                self.add_ext(audio[1])
        if atlas_orig:
            self.atlas_fid(atlas_orig, atlas_hex)
        self._dep_src = {base_item_fid, base_prefab_fid}
        info["deps_added"] = self.clone_deps(remap)
        info["item_file"], info["prefab_file"] = new_item, new_prefab
        if extra:
            info.update(extra)
        self.manifest.append(info)
        return info

    def build_zombie(self, suf, base, title, tint, day_shift, mults, weight, scale):
        assert title not in self.titles
        self.titles.add(title)
        ppath, ppid = self.b.ggm_path("zombies/" + base)
        base_fid = self.cmap["zombies/" + base]["m_FileID"]
        penv, psf = self.b.load(ppath)
        go_name = "Exp" + suf.capitalize()
        root_pid, root_tr = rename_root(penv, go_name)
        assert root_pid == ppid
        patched = 0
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
            q += 12                                          # body PPtr
            kcnt = struct.unpack_from("<i", new, q)[0]
            assert 0 <= kcnt < 64, f"{base}: bad key count {kcnt}"
            q += 4 + kcnt * 28 + 12
            vals = list(struct.unpack_from("<iffiffB3xiff", new, q))
            day, hp, dmg, money, spd, rspd, dog, wt, vomit, sdev = vals
            assert 0 <= day <= 60 and 10 <= hp <= 5000 and 0 < spd < 10 and dog in (0, 1), f"{base}: bad zombie fields {vals}"
            day += day_shift
            hp *= mults[0]; dmg *= mults[1]; money = int(round(money * mults[2])); spd *= mults[3]
            if weight is not None:
                wt = weight
            struct.pack_into("<iffiffB3xiff", new, q, day, hp, dmg, money, spd, rspd, dog, wt, vomit, sdev)
            o.set_raw_data(bytes(new))
            patched += 1
            stats = {"deployAfterDay": day, "health": round(hp, 1), "damage": round(dmg, 1), "money": money}
        assert patched == 1, f"{base}: zombie MB patched {patched}"
        tint_srs(penv, tint)
        if scale != 1.0:
            tt = root_tr.read_typetree()
            s = tt["m_LocalScale"]
            s["x"] *= scale; s["y"] *= scale; s["z"] *= scale
            root_tr.save_typetree(tt)
        new_prefab = hexid(f"zombies/exp_{suf}")
        self.write(new_prefab, psf.save())
        fid = self.add_ext(new_prefab, base_fid)
        self.add_container(f"zombies/exp_{suf}", fid, ppid)
        self._dep_src = {base_fid}
        n = self.clone_deps({base_fid: fid})
        self.manifest.append({"category": "zombie", "res_key": f"zombies/exp_{suf}", "go_name": go_name, "title": title,
                              "cost": 0, "day": stats["deployAfterDay"], "prefab_file": new_prefab, "deps_added": n,
                              "stats": stats, "scale": scale})
        print(f"OK zombie {suf:16s} '{title}' day={stats['deployAfterDay']} hp={stats['health']}")


# ---------------------------------------------------------------------------
def patch_weapon(rd, mults, bow):
    buf = bytearray(rd)
    if not bow:
        struct.pack_into("<B", buf, 0xD4, 1)
    dmg, rec, shk = struct.unpack_from("<fff", buf, 0xE4)
    cap = struct.unpack_from("<i", buf, 0xF0)[0]
    rel, rpm, pen, stop = struct.unpack_from("<ffff", buf, 0xF8)
    assert 0 < dmg < 2000 and 0 < cap < 2000 and 0 <= rpm < 5000, f"weapon MB sanity {dmg} {cap} {rpm}"
    md, mc, mr, mt, mp = mults
    struct.pack_into("<f", buf, 0xE4, dmg * md)
    struct.pack_into("<i", buf, 0xF0, max(1, int(round(cap * mc))))
    struct.pack_into("<ffff", buf, 0xF8, rel * mt, rpm * mr, pen * mp, stop * md)
    return bytes(buf), {"damage": round(dmg * md, 2), "capacity": max(1, int(round(cap * mc))), "rpm": round(rpm * mr, 1)}


def overlap_map(b, atlas_hex):
    env, _ = b.load(atlas_hex)
    R = {}
    for o in env.objects:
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
    """items: list of (key, painted set, referenced set). Returns key -> bucket idx."""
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


def main():
    os.makedirs(OUT_DATA, exist_ok=True)
    for fn in os.listdir(OUT_DATA):
        os.remove(os.path.join(OUT_DATA, fn))
    B = Builder()
    smap = json.load(open(os.path.join(C.EXP_SPRITE_DIR, "sprite_map.json"), encoding="utf-8"))

    # ---- atlas planning ----------------------------------------------------
    tac_ref = set()
    for spec in TAC.ITEMS:
        _, painted, ref = B.b.discover(spec["base_key"].split("/")[1])
        tac_ref |= ref
    tac_painted = set(TAC.ATLAS_SPRITES)
    seed_w = {"painted": set(tac_painted), "ref": tac_ref | tac_painted,
              "paste": {pid: os.path.join(C.SPRITE_DIR, fn) for pid, fn in TAC.ATLAS_SPRITES.items()}}
    ov_w = overlap_map(B.b, C.WEAPON_ATLAS_ORIG)
    ov_t = overlap_map(B.b, C.TOOLS_ATLAS_ORIG)
    w_items, t_items = [], []
    for res, ent in smap.items():
        ov = ov_w if ent["atlas_orig"] == C.WEAPON_ATLAS_ORIG else ov_t
        # sprites of one item that share atlas pixels: keep the in-game parts, drop the icon
        order = sorted(ent["sprites"], key=lambda p: (ent["roles"][p] == "Icon", p))
        keep = []
        for p in order:
            if not any(int(k) in ov[int(p)] for k in keep):
                keep.append(p)
        for p in list(ent["sprites"]):
            if p not in keep:
                del ent["sprites"][p]
        painted = {int(p) for p in ent["sprites"]}
        ref = set(ent["referenced"]) | painted
        (w_items if ent["atlas_orig"] == C.WEAPON_ATLAS_ORIG else t_items).append((res, painted, ref))
    seed_w["painted"] = closure(seed_w["painted"], ov_w)
    seed_w["ref"] = closure(seed_w["ref"], ov_w)
    w_buckets, w_assign = assign_buckets(w_items, seed_w, ov_w)
    t_buckets, t_assign = assign_buckets(t_items, {"painted": set(), "ref": set(), "paste": {}}, ov_t)
    for res, ent in smap.items():
        bk = (w_buckets[w_assign[res]] if res in w_assign else t_buckets[t_assign[res]])
        for pid, fn in ent["sprites"].items():
            bk["paste"][int(pid)] = os.path.join(C.EXP_SPRITE_DIR, fn)
    w_hex = [B.build_atlas(C.WEAPON_ATLAS_ORIG, f"TacWeaponAtlas2x_{i}", bk["paste"]) for i, bk in enumerate(w_buckets)]
    t_hex = [B.build_atlas(C.TOOLS_ATLAS_ORIG, f"TacToolsAtlas2x_{i}", bk["paste"]) for i, bk in enumerate(t_buckets)]

    def atlas_for(res):
        if res in w_assign:
            return C.WEAPON_ATLAS_ORIG, w_hex[w_assign[res]]
        return C.TOOLS_ATLAS_ORIG, t_hex[t_assign[res]]

    # ---- weapons -------------------------------------------------------------
    def weapon(res_suffix, go_name, base, title, desc, cost, day, weight, akey, mults, reload_speed, acc, atlas_hex, flash=None):
        base_name = B.b.load(B.b.item_files(base)[2])
        penv, psf = base_name
        base_root = find_root(penv)[0].read_typetree()["m_Name"]
        bow = base.startswith("bow")
        anim = B.build_anim(base_root, go_name, reload_speed, reload_speed)
        audio = None
        if akey:
            orig_a = B.find_gunshot(psf)
            assert orig_a, f"{base}: no gunshot clip"
            new_a, rn, sz = B.build_audio(orig_a, akey, go_name)
            audio = (orig_a, new_a, rn, sz)
        stats = {}

        def pf(env, tr, info):
            n = 0
            for o in env.objects:
                if o.type.name == "MonoBehaviour" and script_of(o.get_raw_data()) == SC_WEAPON:
                    new, st = patch_weapon(o.get_raw_data(), mults, bow)
                    o.set_raw_data(new); stats.update(st); n += 1
            assert n == 1, f"{go_name}: weapon MB count {n}"
            fx_colors(env, acc)
        info = B.build(category="weapon", cat_prefix="weapons", res_suffix=res_suffix, go_name=go_name, base_item=base,
                       title=title, desc=desc, cost=cost, day=day, weight=weight, atlas_orig=C.WEAPON_ATLAS_ORIG,
                       atlas_hex=atlas_hex, anim=anim, audio=audio, prefab_fn=pf)
        info["stats"] = stats
        print(f"OK weapon {res_suffix:16s} '{title:22s}' ${cost:<5d} d{day:<2d} {stats}")

    for spec in TAC.ITEMS:
        base = spec["base_key"].split("/")[1]
        w = spec["weapon"]
        bstats = None
        # Tactical Arsenal Pack keeps its absolute stats: convert to multipliers against the base
        penv, _ = B.b.load(B.b.item_files(base)[2])
        for o in penv.objects:
            if o.type.name == "MonoBehaviour" and script_of(o.get_raw_data()) == SC_WEAPON:
                rd = o.get_raw_data()
                d0 = struct.unpack_from("<f", rd, 0xE4)[0]; c0 = struct.unpack_from("<i", rd, 0xF0)[0]
                r0, rpm0, p0, _ = struct.unpack_from("<ffff", rd, 0xF8)
                bstats = (w["damage"] / d0, w["capacity"] / c0, w["rpm"] / rpm0 if rpm0 else 1.0, w["reloadTime"] / r0 if r0 else 1.0,
                          w["penetration"] / p0 if p0 else 1.0)
        acc = tuple(int(v * 255) for v in spec["flash_color"][:3])
        weapon(spec["res_key"].split("/")[1], spec["go_name"], base, spec["title"], spec["desc"], spec["cost"], 0,
               spec["weight"], spec["audio_key"], bstats, spec["reload_speed"], acc, w_hex[0])

    # spread days for new content: ~35% day 0 is already encoded in the roster
    for (suf, base, title, desc, arch, pal, akey, cost, day, mults) in C.W:
        res = "items/exp_" + suf
        acc = C.PAL[pal][1]
        go = "Exp" + suf[0].upper() + suf[1:]
        weapon("exp_" + suf, go, base, title, desc, cost, day, None, akey, mults, 1.3, acc, atlas_for(res)[1])

    # ---- melee ---------------------------------------------------------------
    for (suf, base, title, desc, shape, pal, cost, day, (md, mr, mk)) in C.M:
        res = "items/exp_" + suf
        ao, ah = atlas_for(res)

        def pf(env, tr, info, md=md, mr=mr, mk=mk):
            n = 0
            for o in env.objects:
                if o.type.name == "MonoBehaviour":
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
                    o.set_raw_data(rd); n += 1
                    info["stats"] = {"damage": round(struct.unpack_from("<f", rd, 0x44)[0], 1)}
            assert n == 1, f"melee MB count {n}"
        B.build(category="melee", cat_prefix="meleeweapons", res_suffix="exp_" + suf, go_name="Exp" + suf.capitalize(),
                base_item=base, title=title, desc=desc, cost=cost, day=day, atlas_orig=ao, atlas_hex=ah, prefab_fn=pf)
        print(f"OK melee  {suf:16s} '{title}'")

    # ---- suits ---------------------------------------------------------------
    for (suf, base, title, desc, tint, cost, day, (ma, ms, msp, mk)) in C.S:
        def pf(env, tr, info, tint=tint, ma=ma, ms=ms, msp=msp, mk=mk):
            n = 0
            for o in env.objects:
                if o.type.name == "MonoBehaviour":
                    rd = o.get_raw_data()
                    if script_of(rd) != SC_BODY:
                        continue
                    assert len(rd) == 412, f"PlayerBody len {len(rd)}"
                    arm, st, sp, kick, vres = struct.unpack_from("<5f", rd, 0x2C)
                    assert 0 <= arm <= 5000 and -5 < sp < 5 and 0 <= vres <= 1, f"suit sanity {arm} {sp} {vres}"
                    arm = arm * ma + 50.0                       # every suit gets a bit of armor
                    st = st * ms + (1.0 if ms > 1.04 else 0.0)
                    sp = sp * 0.8 if sp < 0 else sp + (msp - 1.0) * 2.0   # soften penalties, boost light suits
                    vres = min(1.0, vres * 1.1 + 0.05)
                    buf = bytearray(rd)
                    struct.pack_into("<5f", buf, 0x2C, arm, st, sp, kick * mk, vres)
                    o.set_raw_data(bytes(buf)); n += 1
                    info["stats"] = {"armor": round(arm, 1), "strength": round(st, 2), "speed": round(sp, 2)}
            assert n == 1
            tint_srs(env, tint, skip=FX_ROLES | {"Hand"})
        B.build(category="suit", cat_prefix="suits", res_suffix="exp_" + suf, go_name="Exp" + suf.capitalize(),
                base_item=base, title=title, desc=desc, cost=cost, day=day, prefab_fn=pf, item_tint=tint)
        print(f"OK suit   {suf:16s} '{title}'")

    # ---- tools ---------------------------------------------------------------
    for (suf, base, title, desc, pal, cost, day, pw) in C.T:
        res = "items/exp_" + suf
        ao, ah = atlas_for(res)

        def pf(env, tr, info, pw=pw):
            for o in env.objects:
                if o.type.name != "MonoBehaviour":
                    continue
                rd = o.get_raw_data()
                sc = script_of(rd)
                if sc == SC_TOOL and len(rd) >= 0x24:
                    rd = scale_floats(rd, 0x20, 1, pw)
                elif sc == SC_EXPL and len(rd) >= 0x5C:
                    rd = scale_floats(rd, 0x50, 1, pw); rd = scale_floats(rd, 0x58, 1, min(pw, 1.3))
                elif sc == SC_SAW and len(rd) >= 0x2C:
                    rd = scale_floats(rd, 0x20, 1, pw); rd = scale_floats(rd, 0x28, 1, min(pw, 1.2))
                elif sc == SC_STUN and len(rd) >= 0x28:
                    rd = scale_floats(rd, 0x20, 2, pw)
                elif sc == SC_MOLO and len(rd) >= 0x60:
                    rd = scale_floats(rd, 0x50, 1, pw); rd = scale_floats(rd, 0x58, 1, pw)
                elif sc == SC_SPIKE and len(rd) >= 0x24:
                    rd = scale_floats(rd, 0x20, 1, 1.0 / pw)
                else:
                    continue
                o.set_raw_data(rd)
        B.build(category="tool", cat_prefix="tools", res_suffix="exp_" + suf, go_name="Exp" + suf.capitalize(),
                base_item=base, title=title, desc=desc, cost=cost, day=day, atlas_orig=ao, atlas_hex=ah, prefab_fn=pf)
        print(f"OK tool   {suf:16s} '{title}'")

    # ---- pets ----------------------------------------------------------------
    for (suf, base, title, desc, tint, cost, day, pw) in C.P:
        def pf(env, tr, info, tint=tint, pw=pw):
            for o in env.objects:
                if o.type.name != "MonoBehaviour":
                    continue
                rd = o.get_raw_data()
                sc = script_of(rd)
                if sc == SC_DRONE:
                    rd = scale_floats(rd, 0x5C, 2, 1.0 / pw, lo=0.1)
                elif sc == SC_WEAPON:
                    rd, _ = patch_weapon(rd, (pw, pw, 1.1, 1.0 / pw, 1.1), False)
                elif sc == SC_MORTAR:
                    rd = scale_floats(rd, 0x50, 2, 1.0 / pw, lo=1.0)
                elif sc == SC_EXPL:
                    rd = scale_floats(rd, 0x50, 1, pw)
                elif sc == SC_PENNY:
                    rd = scale_floats(rd, 0x78, 2, 1.0 / pw, lo=1.0)
                elif sc == SC_DOG:
                    rd = scale_floats(rd, 0x44, 1, 1.0 / pw, lo=0.2)
                elif sc == SC_TIGER:
                    rd = scale_floats(rd, 0x44, 1, 1.15)
                    rd = scale_floats(rd, 0x48, 2, pw)
                    rd = scale_floats(rd, 0x50, 2, 1.0 / pw, lo=0.2)
                elif sc == SC_CHICK:
                    rd = scale_floats(rd, 0xA4, 2, 1.0 / pw, lo=1.0)
                elif sc == SC_BEAR:
                    rd = scale_floats(rd, 0x50, 1, 1.1)
                    rd = scale_floats(rd, 0x54, 2, pw)
                    rd = scale_floats(rd, 0x5C, 2, 1.0 / pw, lo=0.2)
                else:
                    continue
                o.set_raw_data(rd)
            tint_srs(env, tint)
        B.build(category="pet", cat_prefix="pets", res_suffix="exp_" + suf, go_name="Exp" + suf.capitalize(),
                base_item=base, title=title, desc=desc, cost=cost, day=day, prefab_fn=pf, item_tint=tint)
        print(f"OK pet    {suf:16s} '{title}'")

    # ---- zombies -------------------------------------------------------------
    for z in C.Z:
        B.build_zombie(*z)

    # ---- finalize --------------------------------------------------------------
    B.rm["m_Container"].sort(key=lambda kv: kv[0])
    B.b.rm_obj.save_typetree(B.rm)
    ggm_out = B.ggm_sf.save()
    B.write("globalgamemanagers", ggm_out)

    chk = C.UnityPy.load(ggm_out)
    csf = list(chk.files.values())[0]
    rm2 = [o for o in chk.objects if o.type.name == "ResourceManager"][0].read_typetree()
    keys = [k for k, _ in rm2["m_Container"]]
    mine = [m["res_key"] for m in B.manifest] + [m["cat_key"] for m in B.manifest if "cat_key" in m]
    assert keys == sorted(keys), "container not sorted"
    assert all(keys.count(k) == 1 for k in mine), "custom container keys not unique"
    cm = dict(rm2["m_Container"])
    for m in B.manifest:
        f = m.get("item_file") or m["prefab_file"]
        assert csf.externals[cm[m["res_key"]]["m_FileID"] - 1].path == f, m["res_key"]
        if "cat_key" in m:
            assert csf.externals[cm[m["cat_key"]]["m_FileID"] - 1].path == m["prefab_file"], m["cat_key"]
        for k in ("item_file", "prefab_file", "atlas_file", "anim_file", "audio_file", "audio_resource"):
            if k in m:
                assert os.path.exists(os.path.join(OUT_DATA, m[k])), (m["res_key"], k)
    counts = {}
    for m in B.manifest:
        counts[m["category"]] = counts.get(m["category"], 0) + 1
    exp = {"weapon": 65, "melee": 23, "suit": 14, "tool": 20, "pet": 8, "zombie": 13}
    assert counts == exp, counts
    total = sum(os.path.getsize(os.path.join(OUT_DATA, f)) for f in os.listdir(OUT_DATA))
    print(f"\nOK globalgamemanagers {len(ggm_out)} B, {len(csf.externals)} externals, {len(keys)} container keys")
    print(f"OK {len(B.manifest)} custom entities {counts}; {len(os.listdir(OUT_DATA))} files, {total/1e6:.1f} MB")
    print(f"OK atlases: {len(w_hex)} weapon + {len(t_hex)} tools")
    with open(os.path.join(OUT_ROOT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(B.manifest, f, indent=1)


if __name__ == "__main__":
    main()

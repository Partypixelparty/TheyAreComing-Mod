# -*- coding: utf-8 -*-
"""Deep inspect Lightsaber/DroneWing/Gun AnimationClips and the 5 new endgame base prefabs."""
import os, struct, sys, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C

def crc(s): return zlib.crc32(s.encode("utf-8")) & 0xFFFFFFFF

b = C.Base()

# 1. Inspect Lightsaber AC & clips, DroneWing AC & clips
for name, pref in [("Lightsaber", "3cb05e73"), ("DroneWing", "4856cff0"), ("GroundSaw", "43c08f93")]:
    full = next((e.path for e in b.ggm_sf.externals if e.path.startswith(pref)), None)
    env, sf = b.load(full)
    ac = [o for o in env.objects if o.type.name == "AnimatorController"][0].read_typetree()
    print(f"\n=== {name} ({full}) ===")
    for ptr in ac["m_AnimationClips"]:
        cp = sf.externals[ptr["m_FileID"] - 1].path
        ce, _ = b.load(cp)
        co = [o for o in ce.objects if o.type.name == "AnimationClip"][0]
        ct = co.read_typetree()
        mc = ct["m_MuscleClip"]
        cl = mc["m_Clip"]["data"]
        dc, sc, cc = cl["m_DenseClip"], cl["m_StreamedClip"], cl["m_ConstantClip"]
        gb = ct["m_ClipBindingConstant"]["genericBindings"]
        ev = ct.get("m_Events", [])
        print(f"  clip '{ct['m_Name']}' ({cp[:8]}) stop={mc['m_StopTime']:.3f} loop={mc['m_LoopTime']} "
              f"streamed={sc['curveCount']}/{len(sc['data'])} dense={dc['m_CurveCount']}x{dc['m_FrameCount']}@{dc['m_SampleRate']} "
              f"const={len(cc['data'])} events={[(e['time'], e['functionName']) for e in ev]}")
        print(f"    bindings={gb}")

# 2. Inspect exact sprite rects, BulletShells, Weapon/Melee stats, and AC states for the 5 endgame bases
ac_env, ac_sf = b.load(C.WEAPON_ANIM_ORIG)
ac_tt = [o for o in ac_env.objects if o.type.name == "AnimatorController"][0].read_typetree()
clip_by_name = {}
for ptr in ac_tt["m_AnimationClips"]:
    cp = ac_sf.externals[ptr["m_FileID"] - 1].path
    ce, _ = b.load(cp)
    co = [o for o in ce.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    clip_by_name[ct["m_Name"]] = (cp, ct)

print("\n=== 5 ENDGAME BASES ===")
for base in ("pir4", "bow3", "minigun", "rpg7", "lightsaber"):
    atl, painted, _ = b.discover(base)
    _, _, pp = b.item_files(base)
    penv, psf = b.load(pp)
    objs = {o.path_id: o for o in penv.objects}
    root = ""
    child_paths = []
    # Build transform paths
    tr_map = {}
    for o in penv.objects:
        if o.type.name == "Transform":
            tt = o.read_typetree()
            gn = objs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
            tr_map[o.path_id] = (gn, tt["m_Father"]["m_PathID"])
    def get_path(tid):
        parts = []
        cur = tid
        while cur in tr_map:
            gn, par = tr_map[cur]
            if par == 0:
                break
            parts.append(gn)
            cur = par
        return "/".join(reversed(parts))
    for tid, (gn, par) in tr_map.items():
        if par == 0:
            root = gn
        else:
            p = get_path(tid)
            child_paths.append((p, crc(p)))

    shells = []
    pexts = [e.path for e in psf.externals]
    if C.WEAPON_ATLAS_ORIG in pexts:
        afid = pexts.index(C.WEAPON_ATLAS_ORIG) + 1
        rects, names, _ = b.atlas_info(C.WEAPON_ATLAS_ORIG)
        for o in penv.objects:
            if o.type.name == "SpriteRenderer":
                tt = o.read_typetree()
                sp = tt["m_Sprite"]
                if sp["m_FileID"] == afid and sp["m_PathID"] in rects:
                    role = objs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
                    if role == "BulletShell":
                        w, h = rects[sp["m_PathID"]]
                        shells.append((sp["m_PathID"], 2*w, 2*h))
    print(f"\nBASE {base} (root={root}) atl={str(atl)[:8]}")
    print(f"  parts={[(p, r, nm, w, h) for p, (r, nm, w, h) in sorted(painted.items())]}")
    print(f"  shells={shells}")
    for cn in (f"Magazine{root}", f"Cock{root}"):
        if cn in clip_by_name:
            cp, ct = clip_by_name[cn]
            mc = ct["m_MuscleClip"]
            cl = mc["m_Clip"]["data"]
            print(f"  gun_clip {cn} ({cp[:8]}) stop={mc['m_StopTime']:.3f} events={[(e['time'], e['functionName']) for e in ct.get('m_Events',[])]}")
            print(f"    bindings={ct['m_ClipBindingConstant']['genericBindings']}")
            # Resolve binding path CRCs to child_paths
            pm = {h: p for p, h in child_paths}
            pm[0] = "<ROOT>"
            print(f"    resolved_paths={[(pm.get(g['path'], g['path']), g['attribute'], g['typeID']) for g in ct['m_ClipBindingConstant']['genericBindings']]}")

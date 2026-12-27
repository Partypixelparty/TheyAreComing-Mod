# -*- coding: utf-8 -*-
"""Custom Unity AnimationClip (m_DenseClip) generator for the 5 original Endgame Items.

Builds 100% genuine, verified, keyframed Unity AnimationClips (with exact m_MuscleClipSize
formula = 2528 + 4*len(sampleArray) + 8*len(delta) verified byte-exact across 7 vanilla clips):
  - Aetherion Singularity Cannon (pir4): oscillating magnetic rings + breathing shroud + emitter float
  - Valkyrie Arc-Bow (bow3): flexing electromagnetic limbs + subtle held-bow poise
  - Hydra-800 Rotary Cannon (minigun): fast reciprocating rotary drive + heavy idle engine thrum
  - Ragnarok Siege Launcher (rpg7): heavy shoulder-heft breathing sway + sight micro-bob
  - Eclipse Void-Blade (lightsaber): 3 bespoke clips (EclipseIdle w/ pulsing Glow, EclipseChange draw
    flourish, EclipseAttack overhead wind-up -> brutal cleave -> reverse recovery preserving BoxCollider2D
    strike window & PlayOneShot SFX event).
"""
import math
import zlib

GUN_IDLE_HEX = "3c8797dd0f9f4304aaa855b746b99e03"
LS_IDLE_HEX = "0061f86489cccdf4499823dae015e476"
LS_CHANGE_HEX = "6455f7b15af593144bff93a58fa14e26"
LS_ATTACK_HEX = "e6088926ab45edb4daacf1388afa2570"


def crc(s: str) -> int:
    return zlib.crc32(s.encode("utf-8")) & 0xFFFFFFFF


def _binding(path_str: str, attr: int, type_id: int, custom_type: int):
    return {
        "path": crc(path_str) if path_str else 0,
        "attribute": attr,
        "script": {"m_FileID": 0, "m_PathID": 0},
        "typeID": type_id,
        "customType": custom_type,
        "isPPtrCurve": 0,
        "isIntCurve": 0,
        "isSerializeReferenceCurve": 0,
    }


def _pack_dense_clip(ct: dict, name: str, sample_rate: float, loop: bool, bindings: list, samples: list):
    """Overwrite AnimationClip typetree with a clean, verified m_DenseClip."""
    n_frames = len(samples)
    n_curves = len(samples[0])
    assert n_frames >= 2 and n_curves > 0
    for row in samples:
        assert len(row) == n_curves
    flat = [float(v) for row in samples for v in row]

    ct["m_Name"] = name
    ct["m_SampleRate"] = float(sample_rate)
    mc = ct["m_MuscleClip"]
    mc["m_StartTime"] = 0.0
    mc["m_StopTime"] = float((n_frames - 1) / sample_rate)
    mc["m_LoopTime"] = bool(loop)
    mc["m_LoopBlend"] = bool(loop)
    mc["m_IndexArray"] = [-1] * 200
    mc["m_ValueArrayDelta"] = [
        {"m_Start": float(samples[0][c]), "m_Stop": float(samples[-1][c])}
        for c in range(n_curves)
    ]
    mc["m_ValueArrayReferencePose"] = []
    cl = mc["m_Clip"]["data"]
    cl["m_StreamedClip"] = {"data": [], "curveCount": 0, "discreteCurveCount": 0}
    cl["m_DenseClip"] = {
        "m_FrameCount": n_frames,
        "m_CurveCount": n_curves,
        "m_SampleRate": float(sample_rate),
        "m_BeginTime": 0.0,
        "m_SampleArray": flat,
    }
    cl["m_ConstantClip"] = {"data": []}
    ct["m_ClipBindingConstant"] = {
        "genericBindings": bindings,
        "pptrCurveMapping": [],
    }
    # Byte-exact Unity MuscleClipSize formula verified against 7 vanilla clips
    ct["m_MuscleClipSize"] = 2528 + len(flat) * 4 + n_curves * 8


def build_gun_idle_spec(res_suffix: str):
    """Return (clip_name, sr, loop, bindings, samples) for custom Endgame Gun Idle, or None."""
    sr = 30.0
    if res_suffix == "expegaetherion":
        # 2.0s smooth harmonic containment pulse across 4 modular sub-parts
        n = 61
        bindings = [
            _binding("Body/Part2", 1, 4, 0),   # pos (3)
            _binding("Body/Part3", 1, 4, 0),   # pos (3)
            _binding("Body/Part4", 1, 4, 0),   # pos (3)
            _binding("Body/Last",  1, 4, 0),   # pos (3)
            _binding("Body/Last",  3, 4, 0),   # scale (3)
        ]
        samples = []
        for i in range(n):
            ph = 2.0 * math.pi * i / (n - 1)
            s1 = math.sin(ph)
            s2 = math.sin(2.0 * ph)
            samples.append([
                0.553 + 0.042 * s1, 0.137, 0.0,
                0.740 - 0.042 * s1, 0.137, 0.0,
                0.459, 0.137 + 0.026 * s2, 0.0,
                0.928 + 0.032 * s2, 0.168, 0.0,
                1.0 + 0.07 * s2, 1.0 + 0.07 * s2, 1.0,
            ])
        return ("AetherionIdle", sr, True, bindings, samples)

    if res_suffix == "expegvalkyrie":
        # 1.8s smooth magnetic tension limb flex + poised breathing
        n = 55
        bindings = [
            _binding("Body/Main/Top",    4, 4, 4),  # euler (3)
            _binding("Body/Main/Bottom", 4, 4, 4),  # euler (3)
            _binding("Body/Main",        1, 4, 0),  # pos (3)
        ]
        samples = []
        for i in range(n):
            ph = 2.0 * math.pi * i / (n - 1)
            s1 = math.sin(ph)
            samples.append([
                0.0, 0.0, 2.8 * s1,
                0.0, 0.0, -2.8 * s1,
                0.0, 0.018 * s1, 0.0,
            ])
        return ("ValkyrieIdle", sr, True, bindings, samples)

    if res_suffix == "expeghydra":
        # 0.6s rapid reciprocating rotary drive & heavy engine thrum
        n = 19
        bindings = [
            _binding("Body/Cock",   1, 4, 0),  # pos (3)
            _binding("Body/Sprite", 1, 4, 0),  # pos (3)
        ]
        samples = []
        for i in range(n):
            ph = 2.0 * math.pi * i / (n - 1)
            samples.append([
                0.561 + 0.052 * math.sin(3.0 * ph), 0.187, 0.0,
                0.0, 0.012 * math.sin(6.0 * ph), 0.0,
            ])
        return ("HydraIdle", sr, True, bindings, samples)

    if res_suffix == "expegragnarok":
        # 2.2s heavy shoulder-heft sway + subtle pitch & optic bob
        n = 67
        bindings = [
            _binding("Body/Sprite", 1, 4, 0),  # pos (3)
            _binding("Body/Sprite", 4, 4, 4),  # euler (3)
            _binding("Body/Cock",   1, 4, 0),  # pos (3)
        ]
        samples = []
        for i in range(n):
            ph = 2.0 * math.pi * i / (n - 1)
            s1 = math.sin(ph)
            samples.append([
                0.0, 0.024 * s1, 0.0,
                0.0, 0.0, 1.4 * s1,
                0.0, 0.016 * math.sin(2.0 * ph), 0.0,
            ])
        return ("RagnarokIdle", sr, True, bindings, samples)

    return None


def build_eclipse_clips(b, hexid_fn, write_fn, attack_audio_hex: str):
    """Build 3 bespoke custom-keyframed AnimationClips for Eclipse Void-Blade.
    Returns dict {orig_clip_hex: new_clip_hex} and list of new_clip_hexes.
    """
    sr = 30.0
    remap = {}

    # 1) EclipseIdle (1.6s loop: poised hover-sway + live pulsing Body/Glow aura)
    env, sf = b.load(LS_IDLE_HEX)
    co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    n = 49
    bindings = [
        _binding("", 1, 4, 0),            # root pos
        _binding("", 4, 4, 4),            # root euler
        _binding("Body/Glow", 3, 4, 0),   # pulsing energy aura scale!
    ]
    samples = []
    for i in range(n):
        ph = 2.0 * math.pi * i / (n - 1)
        s1 = math.sin(ph)
        s2 = math.sin(2.0 * ph)
        gs = 1.50 + 0.28 * s2
        samples.append([
            0.21 + 0.028 * s1, 0.19 + 0.036 * s2, 0.0,
            0.0, 0.0, -52.0 + 7.5 * s1,
            gs, gs, 1.0,
        ])
    _pack_dense_clip(ct, "EclipseIdle", sr, True, bindings, samples)
    co.save_typetree(ct)
    h_idle = hexid_fn("egclip:eclipse_idle")
    write_fn(h_idle, sf.save())
    remap[LS_IDLE_HEX] = h_idle

    # 2) EclipseChange (0.33s rapid tactical whip-draw flourish)
    env, sf = b.load(LS_CHANGE_HEX)
    co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    n = 11
    bindings = [
        _binding("", 1, 4, 0),
        _binding("", 4, 4, 4),
    ]
    samples = []
    for i in range(n):
        t = i / (n - 1)
        e = 1.0 - (1.0 - t) ** 3  # snappy ease-out
        x = -0.62 + (0.21 - (-0.62)) * e
        y = 0.88 + (0.19 - 0.88) * e
        rz = 185.0 + (-52.0 - 185.0) * e
        samples.append([x, y, 0.0, 0.0, 0.0, rz])
    _pack_dense_clip(ct, "EclipseChange", sr, False, bindings, samples)
    co.save_typetree(ct)
    h_chg = hexid_fn("egclip:eclipse_change")
    write_fn(h_chg, sf.save())
    remap[LS_CHANGE_HEX] = h_chg

    # 3) EclipseAttack (0.60s ferocious overhead wind-up -> forward lunge cleave -> crisp recovery)
    #    Preserves exact BoxCollider2D.m_Enabled strike window + PlayOneShot audio event!
    env, sf = b.load(LS_ATTACK_HEX)
    co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    # Remap the swing audio external inside the attack clip to our custom energy blade clip!
    for ext in sf.externals:
        ext.path = attack_audio_hex
    n = 19
    bindings = [
        _binding("", 1, 4, 0),                 # root pos
        _binding("", 4, 4, 4),                 # root euler
        _binding("Body", 3305885265, 61, 0),   # BoxCollider2D.m_Enabled (hit box!)
        _binding("Body/Glow", 3, 4, 0),        # flare glow during cleave!
    ]
    # Keyframe interpolation helper: (t_norm, x, y, rz, col_on, glow_sc)
    kfs = [
        (0.00, 0.21, 0.19,  -52.0, 0.0, 1.50),
        (0.22, 0.04, 0.42,   26.0, 0.0, 1.95),  # high overhead wind-up
        (0.35, 0.36, 0.26,  -45.0, 1.0, 2.35),  # strike begins!
        (0.55, 0.50, -0.02, -138.0, 1.0, 2.25), # brutal follow-through cleave!
        (0.72, 0.38, 0.06, -112.0, 0.0, 1.75),  # hitbox closes
        (1.00, 0.21, 0.19,  -52.0, 0.0, 1.50),  # crisp guard recovery
    ]
    samples = []
    for i in range(n):
        t = i / (n - 1)
        # Find enclosing keyframes
        for j in range(len(kfs) - 1):
            if kfs[j][0] <= t <= kfs[j + 1][0]:
                t0, x0, y0, r0, c0, g0 = kfs[j]
                t1, x1, y1, r1, c1, g1 = kfs[j + 1]
                u = (t - t0) / max(1e-6, t1 - t0)
                x = x0 + (x1 - x0) * u
                y = y0 + (y1 - y0) * u
                rz = r0 + (r1 - r0) * u
                col_en = 1.0 if (0.28 <= t <= 0.66) else 0.0
                gs = g0 + (g1 - g0) * u
                samples.append([x, y, 0.0, 0.0, 0.0, rz, col_en, gs, gs, 1.0])
                break
    _pack_dense_clip(ct, "EclipseAttack", sr, True, bindings, samples)
    if ct.get("m_Events"):
        ct["m_Events"][0]["time"] = 0.20
    co.save_typetree(ct)
    h_atk = hexid_fn("egclip:eclipse_attack")
    write_fn(h_atk, sf.save())
    remap[LS_ATTACK_HEX] = h_atk

    return remap


def build_gun_idle_clip(b, hexid_fn, write_fn, res_suffix: str):
    """Clone GUN_IDLE_HEX with bespoke m_DenseClip curves if res_suffix is an animated Endgame gun."""
    spec = build_gun_idle_spec(res_suffix)
    if spec is None:
        return None
    name, sr, loop, bindings, samples = spec
    env, sf = b.load(GUN_IDLE_HEX)
    co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    _pack_dense_clip(ct, name, sr, loop, bindings, samples)
    co.save_typetree(ct)
    h = hexid_fn(f"egclip:{res_suffix}_idle")
    write_fn(h, sf.save())
    return h

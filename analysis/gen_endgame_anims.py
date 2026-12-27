# -*- coding: utf-8 -*-
"""Custom Unity AnimationClip (m_DenseClip) generator for:
  - 5 Original Endgame Items (4 Idle + 4 Reload + 3 Eclipse Melee = 11 bespoke clips!)
  - M202 FLASH Reload fix (strips vanilla MagazineM32 PPtrCurve so it NEVER turns into an M32!)
  - Hawkeye Recon Drone Rotor fix (strips vanilla DroneWing PPtrCurve so it stays custom steel-blue!)

All clips use verified byte-exact m_MuscleClipSize = 2528 + 4*len(sampleArray) + 8*len(delta)
with ZERO PPtrCurve vanilla atlas leaks.
"""
import math
import zlib

GUN_IDLE_HEX = "3c8797dd0f9f4304aaa855b746b99e03"
LS_IDLE_HEX = "0061f86489cccdf4499823dae015e476"
LS_CHANGE_HEX = "6455f7b15af593144bff93a58fa14e26"
LS_ATTACK_HEX = "e6088926ab45edb4daacf1388afa2570"

MAG_M32_HEX = "98fddd17dadb7074e8519046d2149fca"
MAG_MINIGUN_HEX = "505b57a2cc58e4c4190901a955577768"
MAG_BOW3_HEX = "ef3ccec6e2d71c740af4169c1cd67f25"
MAG_RPG7_HEX = "226f6d0faebed2e4399ca481c1fd8169"
MAG_PIR_HEX = "f4275652179a936498b832273e46de8a"
DRONE_WING_HEX = "853cb0912874d4541929693ded92937a"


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
    """Overwrite AnimationClip typetree with a clean, verified m_DenseClip (zero PPtrCurves)."""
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


def _event(t: float, fn: str, fid: int = 0):
    return {
        "time": float(t),
        "functionName": fn,
        "data": "",
        "objectReferenceParameter": {"m_FileID": int(fid), "m_PathID": 1 if fid else 0},
        "floatParameter": 0.0,
        "intParameter": 0,
        "messageOptions": 0,
    }


def _interp_kf(kfs, t):
    for j in range(len(kfs) - 1):
        if kfs[j][0] <= t <= kfs[j + 1][0]:
            t0, t1 = kfs[j][0], kfs[j + 1][0]
            u = (t - t0) / max(1e-6, t1 - t0)
            u = u * u * (3.0 - 2.0 * u)  # smoothstep
            return [kfs[j][k] + (kfs[j + 1][k] - kfs[j][k]) * u for k in range(1, len(kfs[j]))]
    return list(kfs[-1][1:])


# =========================================================================
# 1. Custom Idle Clips for the 4 Endgame Firearms
# =========================================================================
def build_gun_idle_spec(res_suffix: str):
    sr = 30.0
    if res_suffix == "expegaetherion":
        n = 61
        bindings = [
            _binding("Body/Part2", 1, 4, 0),
            _binding("Body/Part3", 1, 4, 0),
            _binding("Body/Part4", 1, 4, 0),
            _binding("Body/Last",  1, 4, 0),
            _binding("Body/Last",  3, 4, 0),
        ]
        samples = []
        for i in range(n):
            ph = 2.0 * math.pi * i / (n - 1)
            s1, s2 = math.sin(ph), math.sin(2.0 * ph)
            samples.append([
                0.553 + 0.042 * s1, 0.137, 0.0,
                0.740 - 0.042 * s1, 0.137, 0.0,
                0.459, 0.137 + 0.026 * s2, 0.0,
                0.928 + 0.032 * s2, 0.168, 0.0,
                1.0 + 0.07 * s2, 1.0 + 0.07 * s2, 1.0,
            ])
        return ("AetherionIdle", sr, True, bindings, samples)

    if res_suffix == "expegvalkyrie":
        n = 55
        bindings = [
            _binding("Body/Main/Top",    4, 4, 4),
            _binding("Body/Main/Bottom", 4, 4, 4),
            _binding("Body/Main",        1, 4, 0),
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
        n = 19
        bindings = [
            _binding("Body/Cock",   1, 4, 0),
            _binding("Body/Sprite", 1, 4, 0),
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
        n = 67
        bindings = [
            _binding("Body/Sprite", 1, 4, 0),
            _binding("Body/Sprite", 4, 4, 4),
            _binding("Body/Cock",   1, 4, 0),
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


def build_gun_idle_clip(b, hexid_fn, write_fn, res_suffix: str):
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


# =========================================================================
# 2. Custom Reload Clips (M202 FLASH PPtrCurve fix + 4 Endgame Gun Reloads!)
#    Returns (orig_clip_hex, new_clip_hex) or None.
# =========================================================================
def build_gun_reload_clip(b, hexid_fn, write_fn, res_suffix: str, reload_audio_hex: str):
    sr = 30.0
    if res_suffix == "exprwm202":
        # FIX: Replaces MagazineM32 (which had a PPtrCurve swapping Body/Sprite back to vanilla M32!)
        # Clean 2.6s quad-tube rear rocket-clip reload with ZERO PPtrCurve & ZERO vanilla atlas refs!
        env, sf = b.load(MAG_M32_HEX)
        # Replace ALL externals (including vanilla f82e09f3 at index 0!) with our custom reload audio
        for ext in sf.externals:
            ext.path = reload_audio_hex
        co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
        ct = co.read_typetree()
        dur = 2.6
        n = int(round(dur * sr)) + 1
        bindings = [
            _binding("Body/Sprite", 1, 4, 0),  # pos
            _binding("Body/Sprite", 4, 4, 4),  # euler
        ]
        # (t_norm, x, y, rz) — tilt quad launcher upward, rear-load rocket pack, snap level
        kfs = [
            (0.00,  0.00, 0.00,  0.0),
            (0.18, -0.06, 0.08, 16.0),
            (0.45, -0.10, 0.12, 22.0),
            (0.72, -0.04, 0.06, 14.0),
            (0.86,  0.04, 0.00, -4.0),  # firm breech lock kick
            (1.00,  0.00, 0.00,  0.0),
        ]
        samples = []
        for i in range(n):
            t = i / (n - 1)
            x, y, rz = _interp_kf(kfs, t)
            samples.append([x, y, 0.0, 0.0, 0.0, rz])
        _pack_dense_clip(ct, "ReloadM202Flash", sr, True, bindings, samples)
        ct["m_Events"] = [
            _event(0.30, "PlayAudio", 2),
            _event(0.75, "StopAnimator", 0),
            _event(1.45, "PlayAudio", 2),
            _event(1.90, "MagazineChanged", 0),
            _event(2.25, "PlayAudio", 2),
            _event(2.55, "Cocked", 0),
        ]
        co.save_typetree(ct)
        h = hexid_fn("egclip:m202_reload")
        write_fn(h, sf.save())
        return (MAG_M32_HEX, h)

    if res_suffix == "expeghydra":
        env, sf = b.load(MAG_MINIGUN_HEX)
        for ext in sf.externals:
            ext.path = reload_audio_hex
        co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
        ct = co.read_typetree()
        dur = 3.0
        n = int(round(dur * sr)) + 1
        bindings = [
            _binding("Body/Sprite", 1, 4, 0),
            _binding("Body/Sprite", 4, 4, 4),
            _binding("Body/Cock",   1, 4, 0),
        ]
        kfs = [
            (0.00,  0.00,  0.00,   0.0, 0.561),
            (0.18, -0.04, -0.10, -14.0, 0.500),  # dip heavy gun to drop spent drum
            (0.42, -0.06, -0.14, -18.0, 0.480),
            (0.68,  0.02, -0.04,  -6.0, 0.620),  # slam new ammo drum + cycle drive
            (0.86,  0.04,  0.04,   5.0, 0.580),  # heavy lock heave
            (1.00,  0.00,  0.00,   0.0, 0.561),
        ]
        samples = []
        for i in range(n):
            x, y, rz, cx = _interp_kf(kfs, i / (n - 1))
            samples.append([x, y, 0.0, 0.0, 0.0, rz, cx, 0.187, 0.0])
        _pack_dense_clip(ct, "ReloadHydra", sr, True, bindings, samples)
        ct["m_Events"] = [
            _event(0.25, "PlayAudio", 1),
            _event(0.75, "MagazineReleased", 0),
            _event(0.95, "StopAnimator", 0),
            _event(1.45, "PlayAudio", 1),
            _event(1.85, "MagazineChanged", 0),
            _event(2.55, "PlayAudio", 1),
            _event(2.95, "Cocked", 0),
        ]
        co.save_typetree(ct)
        h = hexid_fn("egclip:hydra_reload")
        write_fn(h, sf.save())
        return (MAG_MINIGUN_HEX, h)

    if res_suffix == "expegvalkyrie":
        env, sf = b.load(MAG_BOW3_HEX)
        for ext in sf.externals:
            ext.path = reload_audio_hex
        co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
        ct = co.read_typetree()
        dur = 0.85
        n = int(round(dur * sr)) + 1
        bindings = [
            _binding("Body/Main/Top",    4, 4, 4),
            _binding("Body/Main/Bottom", 4, 4, 4),
            _binding("Body/Main",        1, 4, 0),
            _binding("Body/MagazineWell/MagazinePos/Magazine", 3305885265, 212, 0),
        ]
        kfs = [
            (0.00,  0.0,  0.00),
            (0.28, -4.0, -0.05),   # relax limbs while nocking new lance
            (0.68,  9.5,  0.04),   # full electromagnetic draw tension!
            (1.00,  2.5,  0.00),
        ]
        samples = []
        for i in range(n):
            t = i / (n - 1)
            ang, my = _interp_kf(kfs, t)
            mag_vis = 1.0 if t >= 0.48 else 0.0
            samples.append([0.0, 0.0, ang, 0.0, 0.0, -ang, 0.0, my, 0.0, mag_vis])
        _pack_dense_clip(ct, "ReloadValkyrie", sr, True, bindings, samples)
        ct["m_Events"] = [
            _event(0.25, "PlayAudio", 1),
            _event(0.30, "StopAnimator", 0),
            _event(0.55, "PlayDrawStingAudio", 1),
            _event(0.68, "MagazineChanged", 0),
            _event(0.83, "Cocked", 0),
        ]
        co.save_typetree(ct)
        h = hexid_fn("egclip:valkyrie_reload")
        write_fn(h, sf.save())
        return (MAG_BOW3_HEX, h)

    if res_suffix == "expegragnarok":
        env, sf = b.load(MAG_RPG7_HEX)
        for ext in sf.externals:
            ext.path = reload_audio_hex
        co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
        ct = co.read_typetree()
        dur = 3.2
        n = int(round(dur * sr)) + 1
        bindings = [
            _binding("Body/Sprite", 1, 4, 0),
            _binding("Body/Sprite", 4, 4, 4),
            _binding("Body/MagazineWell/MagazinePos/Magazine", 3305885265, 212, 0),
        ]
        kfs = [
            (0.00,  0.00, 0.00,  0.0),
            (0.20, -0.08, 0.06, 24.0),  # tilt muzzle upward to ram warhead
            (0.55, -0.10, 0.08, 28.0),
            (0.74, -0.04, 0.03, 12.0),  # seat warhead lock
            (0.88,  0.04, -0.02, -5.0), # shoulder level slam
            (1.00,  0.00, 0.00,  0.0),
        ]
        samples = []
        for i in range(n):
            t = i / (n - 1)
            x, y, rz = _interp_kf(kfs, t)
            mag_vis = 1.0 if t >= 0.56 else 0.0
            samples.append([x, y, 0.0, 0.0, 0.0, rz, mag_vis])
        _pack_dense_clip(ct, "ReloadRagnarok", sr, True, bindings, samples)
        ct["m_Events"] = [
            _event(0.15, "PlayAudio", 1),
            _event(0.55, "StopAnimator", 0),
            _event(1.25, "PlayAudio", 1),
            _event(1.85, "MagazineChanged", 0),
            _event(2.65, "PlayAudio", 1),
            _event(3.15, "Cocked", 0),
        ]
        co.save_typetree(ct)
        h = hexid_fn("egclip:ragnarok_reload")
        write_fn(h, sf.save())
        return (MAG_RPG7_HEX, h)

    if res_suffix == "expegaetherion":
        env, sf = b.load(MAG_PIR_HEX)
        for ext in sf.externals:
            ext.path = reload_audio_hex
        co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
        ct = co.read_typetree()
        dur = 1.9
        n = int(round(dur * sr)) + 1
        bindings = [
            _binding("Body/Part2", 1, 4, 0),
            _binding("Body/Part3", 1, 4, 0),
            _binding("Body/Part4", 1, 4, 0),
            _binding("Body/Last",  1, 4, 0),
        ]
        # Containment rings flare wide open during core swap, then snap tight on re-ignition!
        kfs = [
            (0.00, 0.553, 0.740, 0.137, 0.928),
            (0.25, 0.450, 0.845, 0.245, 1.030),  # vent rings open
            (0.58, 0.440, 0.855, 0.255, 1.040),  # core swap
            (0.82, 0.575, 0.715, 0.115, 0.905),  # magnetic snap-clamp!
            (1.00, 0.553, 0.740, 0.137, 0.928),
        ]
        samples = []
        for i in range(n):
            p2x, p3x, p4y, lx = _interp_kf(kfs, i / (n - 1))
            samples.append([p2x, 0.137, 0.0, p3x, 0.137, 0.0, 0.459, p4y, 0.0, lx, 0.168, 0.0])
        _pack_dense_clip(ct, "ReloadAetherion", sr, True, bindings, samples)
        ct["m_Events"] = [
            _event(0.35, "PlayAudio", 1),
            _event(0.40, "MagazineReleased", 0),
            _event(0.95, "StopAnimator", 0),
            _event(1.10, "PlayAudio", 1),
            _event(1.18, "MagazineChanged", 0),
            _event(1.52, "PlayAudio", 1),
            _event(1.88, "Cocked", 0),
        ]
        co.save_typetree(ct)
        h = hexid_fn("egclip:aetherion_reload")
        write_fn(h, sf.save())
        return (MAG_PIR_HEX, h)

    return None


# =========================================================================
# 3. Custom Hawkeye Recon Drone Rotor Spin Clip (eliminates DroneWing PPtrCurve leak!)
# =========================================================================
def build_hawkeye_wing_clip(b, hexid_fn, write_fn):
    env, sf = b.load(DRONE_WING_HEX)
    sf.externals.clear()  # drop vanilla 6cef6c6e completely!
    co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    sr = 30.0
    n = 7  # 0.20s ultra-crisp rotor spin loop
    bindings = [_binding("", 3, 4, 0)]  # root localScale
    samples = []
    for i in range(n):
        ph = 2.0 * math.pi * i / (n - 1)
        sx = 0.15 + 0.85 * abs(math.cos(ph))
        samples.append([sx, 1.0, 1.0])
    _pack_dense_clip(ct, "HawkeyeWingSpin", sr, True, bindings, samples)
    co.save_typetree(ct)
    h = hexid_fn("egclip:hawkeye_wing")
    write_fn(h, sf.save())
    return (DRONE_WING_HEX, h)


# =========================================================================
# 4. 3 Bespoke Melee Clips for Eclipse Void-Blade
# =========================================================================
def build_eclipse_clips(b, hexid_fn, write_fn, attack_audio_hex: str):
    sr = 30.0
    remap = {}

    env, sf = b.load(LS_IDLE_HEX)
    co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    n = 49
    bindings = [
        _binding("", 1, 4, 0),
        _binding("", 4, 4, 4),
        _binding("Body/Glow", 3, 4, 0),
    ]
    samples = []
    for i in range(n):
        ph = 2.0 * math.pi * i / (n - 1)
        s1, s2 = math.sin(ph), math.sin(2.0 * ph)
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

    env, sf = b.load(LS_CHANGE_HEX)
    co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    n = 11
    bindings = [_binding("", 1, 4, 0), _binding("", 4, 4, 4)]
    samples = []
    for i in range(n):
        t = i / (n - 1)
        e = 1.0 - (1.0 - t) ** 3
        samples.append([-0.62 + 0.83 * e, 0.88 - 0.69 * e, 0.0, 0.0, 0.0, 185.0 - 237.0 * e])
    _pack_dense_clip(ct, "EclipseChange", sr, False, bindings, samples)
    co.save_typetree(ct)
    h_chg = hexid_fn("egclip:eclipse_change")
    write_fn(h_chg, sf.save())
    remap[LS_CHANGE_HEX] = h_chg

    env, sf = b.load(LS_ATTACK_HEX)
    co = [o for o in env.objects if o.type.name == "AnimationClip"][0]
    ct = co.read_typetree()
    for ext in sf.externals:
        ext.path = attack_audio_hex
    n = 19
    bindings = [
        _binding("", 1, 4, 0),
        _binding("", 4, 4, 4),
        _binding("Body", 3305885265, 61, 0),
        _binding("Body/Glow", 3, 4, 0),
    ]
    kfs = [
        (0.00, 0.21,  0.19,  -52.0, 1.50),
        (0.22, 0.04,  0.42,   26.0, 1.95),
        (0.35, 0.36,  0.26,  -45.0, 2.35),
        (0.55, 0.50, -0.02, -138.0, 2.25),
        (0.72, 0.38,  0.06, -112.0, 1.75),
        (1.00, 0.21,  0.19,  -52.0, 1.50),
    ]
    samples = []
    for i in range(n):
        t = i / (n - 1)
        x, y, rz, gs = _interp_kf(kfs, t)
        col_en = 1.0 if (0.28 <= t <= 0.66) else 0.0
        samples.append([x, y, 0.0, 0.0, 0.0, rz, col_en, gs, gs, 1.0])
    _pack_dense_clip(ct, "EclipseAttack", sr, True, bindings, samples)
    if ct.get("m_Events"):
        ct["m_Events"][0]["time"] = 0.20
    co.save_typetree(ct)
    h_atk = hexid_fn("egclip:eclipse_attack")
    write_fn(h_atk, sf.save())
    remap[LS_ATTACK_HEX] = h_atk

    return remap

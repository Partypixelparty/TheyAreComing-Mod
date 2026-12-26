# -*- coding: utf-8 -*-
"""Synthesize 10 genuinely unique, punchy weapon firing sounds (FSB5 PCM16, 22050 Hz).

Every clip is verified directly with pyfmodex (real FMOD engine) to guarantee clean
Android Unity AudioClip playback!
Outputs:
  mod_build/custom_audio/<key>.resource  (FSB5 PCM16 binary)
  mod_build/custom_audio/audio_manifest.json
"""
import hashlib
import json
import math
import os
import random
import struct
import fmod_toolkit
import pyfmodex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "mod_build", "custom_audio")
SR = 22050

def clamp16(v: float) -> int:
    if v > 32767.0:
        return 32767
    if v < -32768.0:
        return -32768
    return int(v)

def lp_filter(samples, alpha):
    out = []
    acc = 0.0
    for s in samples:
        acc += alpha * (s - acc)
        out.append(acc)
    return out

def synth_gunshot(kind: str, seed: int):
    rng = random.Random(seed)
    if kind == "viper":
        # Tight suppressed AP DMR snap: punchy 125->48Hz thump + filtered hiss + bolt click
        dur = 0.24
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 48.0 + 135.0 * math.exp(-t * 42.0)
            ph += 2 * math.pi * f / SR
            thump = math.sin(ph) * math.exp(-t * 28.0) * 0.72
            noise = (rng.random() * 2 - 1) * math.exp(-t * 45.0) * 0.65
            click = math.sin(2 * math.pi * 2400 * t) * math.exp(-((t - 0.032) ** 2) / 0.000018) * 0.25
            raw.append(thump + noise + click)
        raw = lp_filter(raw, 0.48)
    elif kind == "riot":
        # Brutal 4-gauge flak boom: massive sub punch + wide crack + gritty echo tail
        dur = 0.48
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 36.0 + 140.0 * math.exp(-t * 24.0)
            ph += 2 * math.pi * f / SR
            sub = math.tanh(2.2 * math.sin(ph)) * math.exp(-t * 11.0) * 0.90
            crack = (rng.random() * 2 - 1) * (math.exp(-t * 26.0) * 0.85 + math.exp(-t * 6.5) * 0.28)
            raw.append(sub + crack)
        raw = lp_filter(raw, 0.62)
    elif kind == "vulcan":
        # Meaty heavy belt-fed SAW roar: sharp metallic snap + brass punch
        dur = 0.26
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 62.0 + 180.0 * math.exp(-t * 36.0)
            ph += 2 * math.pi * f / SR
            body = math.tanh(1.8 * math.sin(ph)) * math.exp(-t * 20.0) * 0.78
            snap = (rng.random() * 2 - 1) * math.exp(-t * 30.0) * 0.75
            ring = math.sin(2 * math.pi * 1120 * t) * math.exp(-t * 48.0) * 0.16
            raw.append(body + snap + ring)
        raw = lp_filter(raw, 0.72)
    elif kind == "helios":
        # Electromagnetic railgun: supersonic crack + downward cyan harmonic sweep
        dur = 0.42
        n = int(SR * dur)
        raw = []
        ph1 = 0.0
        ph2 = 0.0
        for i in range(n):
            t = i / SR
            f1 = 140.0 + 1650.0 * math.exp(-t * 15.0)
            f2 = 70.0 + 620.0 * math.exp(-t * 12.0)
            ph1 += 2 * math.pi * f1 / SR
            ph2 += 2 * math.pi * f2 / SR
            zap = (math.sin(ph1) * 0.45 + math.sin(ph2) * 0.40) * math.exp(-t * 9.0)
            crack = (rng.random() * 2 - 1) * math.exp(-t * 38.0) * 0.85
            sub = math.sin(2 * math.pi * 55 * t) * math.exp(-t * 14.0) * 0.50
            raw.append(math.tanh(1.6 * (zap + crack + sub)))
    elif kind == "spectre":
        # Silky ultra-fast suppressed PDW whisper-pop
        dur = 0.16
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 110.0 + 210.0 * math.exp(-t * 55.0)
            ph += 2 * math.pi * f / SR
            pop = math.sin(ph) * math.exp(-t * 38.0) * 0.65
            hiss = (rng.random() * 2 - 1) * math.exp(-t * 58.0) * 0.50
            raw.append(pop + hiss)
        raw = lp_filter(raw, 0.42)
    elif kind == "wraith":
        # Punchy rapid vector SMG rattle
        dur = 0.18
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 88.0 + 195.0 * math.exp(-t * 48.0)
            ph += 2 * math.pi * f / SR
            punch = math.tanh(1.5 * math.sin(ph)) * math.exp(-t * 32.0) * 0.72
            bite = (rng.random() * 2 - 1) * math.exp(-t * 40.0) * 0.68
            raw.append(punch + bite)
        raw = lp_filter(raw, 0.68)
    elif kind == "titan":
        # Massive anti-tank autocannon boom + long rolling shockwave
        dur = 0.62
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 30.0 + 125.0 * math.exp(-t * 16.0)
            ph += 2 * math.pi * f / SR
            sub = math.tanh(2.5 * math.sin(ph)) * math.exp(-t * 7.5) * 0.95
            blast = (rng.random() * 2 - 1) * (math.exp(-t * 18.0) * 0.90 + math.exp(-t * 4.5) * 0.35)
            raw.append(sub + blast)
        raw = lp_filter(raw, 0.54)
    elif kind == "phantom":
        # Muffled subsonic marksman thud + metallic bolt clack
        dur = 0.28
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 62.0 + 110.0 * math.exp(-t * 34.0)
            ph += 2 * math.pi * f / SR
            thud = math.sin(ph) * math.exp(-t * 22.0) * 0.78
            air = (rng.random() * 2 - 1) * math.exp(-t * 50.0) * 0.40
            bolt = math.sin(2 * math.pi * 1780 * t) * math.exp(-((t - 0.055) ** 2) / 0.000022) * 0.22
            raw.append(thud + air + bolt)
        raw = lp_filter(raw, 0.36)
    elif kind == "nova":
        # Chunky drum-fed auto-shotgun thump + gas hiss
        dur = 0.34
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 48.0 + 150.0 * math.exp(-t * 28.0)
            ph += 2 * math.pi * f / SR
            boom = math.tanh(2.0 * math.sin(ph)) * math.exp(-t * 16.0) * 0.85
            spray = (rng.random() * 2 - 1) * math.exp(-t * 22.0) * 0.72
            raw.append(boom + spray)
        raw = lp_filter(raw, 0.58)
    elif kind == "hyperion":
        # Sci-fi plasma pulse chirp + sizzling energy tail
        dur = 0.28
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 190.0 + 1080.0 * math.exp(-t * 22.0)
            ph += 2 * math.pi * f / SR
            pulse = (math.sin(ph) * 0.58 + math.sin(ph * 1.99) * 0.22) * math.exp(-t * 13.0)
            sizz = (rng.random() * 2 - 1) * math.exp(-t * 26.0) * 0.35
            raw.append(math.tanh(1.6 * (pulse + sizz)))
    elif kind == "revolver":
        # Heavy .44/.357 magnum hand cannon: sharp crack + deep cylinder thump + metallic ring
        dur = 0.36
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 52.0 + 165.0 * math.exp(-t * 32.0)
            ph += 2 * math.pi * f / SR
            thump = math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 15.0) * 0.85
            crack = (rng.random() * 2 - 1) * (math.exp(-t * 28.0) * 0.82 + math.exp(-t * 7.0) * 0.25)
            ring = math.sin(2 * math.pi * 1380 * t) * math.exp(-t * 26.0) * 0.16
            raw.append(thump + crack + ring)
        raw = lp_filter(raw, 0.66)
    elif kind == "pistol":
        # Crisp 9mm service sidearm snap: bright transient + quick pop
        dur = 0.17
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 86.0 + 240.0 * math.exp(-t * 52.0)
            ph += 2 * math.pi * f / SR
            pop = math.sin(ph) * math.exp(-t * 34.0) * 0.72
            snap = (rng.random() * 2 - 1) * math.exp(-t * 46.0) * 0.72
            raw.append(pop + snap)
        raw = lp_filter(raw, 0.70)
    elif kind == "smg":
        # Rapid 9mm/.45 closed-bolt rattle pop
        dur = 0.14
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 104.0 + 215.0 * math.exp(-t * 58.0)
            ph += 2 * math.pi * f / SR
            body = math.sin(ph) * math.exp(-t * 40.0) * 0.68
            clack = (rng.random() * 2 - 1) * math.exp(-t * 52.0) * 0.62
            raw.append(body + clack)
        raw = lp_filter(raw, 0.62)
    elif kind == "carbine":
        # Mid-length 5.56 assault carbine bark
        dur = 0.22
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 66.0 + 190.0 * math.exp(-t * 38.0)
            ph += 2 * math.pi * f / SR
            bark = math.tanh(1.6 * math.sin(ph)) * math.exp(-t * 24.0) * 0.78
            rip = (rng.random() * 2 - 1) * math.exp(-t * 35.0) * 0.75
            raw.append(bark + rip)
        raw = lp_filter(raw, 0.74)
    elif kind == "battlerifle":
        # Full-power 7.62 NATO battle rifle punch
        dur = 0.30
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 46.0 + 175.0 * math.exp(-t * 28.0)
            ph += 2 * math.pi * f / SR
            thump = math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 17.0) * 0.84
            crack = (rng.random() * 2 - 1) * (math.exp(-t * 30.0) * 0.80 + math.exp(-t * 8.0) * 0.20)
            raw.append(thump + crack)
        raw = lp_filter(raw, 0.68)
    elif kind == "ww2rifle":
        # Classic wood-stock bolt rifle (Kar98/M1): resonant hollow report + wood crack
        dur = 0.40
        n = int(SR * dur)
        raw = []
        ph1 = 0.0
        ph2 = 0.0
        for i in range(n):
            t = i / SR
            f1 = 44.0 + 150.0 * math.exp(-t * 22.0)
            f2 = 320.0 + 210.0 * math.exp(-t * 34.0)
            ph1 += 2 * math.pi * f1 / SR
            ph2 += 2 * math.pi * f2 / SR
            sub = math.tanh(1.8 * math.sin(ph1)) * math.exp(-t * 12.0) * 0.82
            wood = math.sin(ph2) * math.exp(-t * 26.0) * 0.30
            blast = (rng.random() * 2 - 1) * math.exp(-t * 22.0) * 0.78
            raw.append(sub + wood + blast)
        raw = lp_filter(raw, 0.56)
    elif kind == "pump":
        # Punchy pump shotgun blast + rack-clack followup
        dur = 0.38
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 42.0 + 145.0 * math.exp(-t * 26.0)
            ph += 2 * math.pi * f / SR
            boom = math.tanh(2.1 * math.sin(ph)) * math.exp(-t * 15.0) * 0.88
            spread = (rng.random() * 2 - 1) * math.exp(-t * 20.0) * 0.76
            rack = (math.sin(2 * math.pi * 920 * t) + 0.5 * math.sin(2 * math.pi * 1750 * t)) * math.exp(-((t - 0.19) ** 2) / 0.000025) * 0.22
            raw.append(boom + spread + rack)
        raw = lp_filter(raw, 0.60)
    elif kind == "doublebarrel":
        # Massive sawed-off double barrel boom
        dur = 0.44
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 36.0 + 140.0 * math.exp(-t * 20.0)
            ph += 2 * math.pi * f / SR
            sub = math.tanh(2.4 * math.sin(ph)) * math.exp(-t * 11.0) * 0.94
            roar = (rng.random() * 2 - 1) * (math.exp(-t * 18.0) * 0.86 + math.exp(-t * 6.0) * 0.28)
            raw.append(sub + roar)
        raw = lp_filter(raw, 0.58)
    elif kind == "lmg":
        # Heavy GPMG/DP-28 belt-fed chugger
        dur = 0.24
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 52.0 + 160.0 * math.exp(-t * 34.0)
            ph += 2 * math.pi * f / SR
            chug = math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 22.0) * 0.82
            belt = (rng.random() * 2 - 1) * math.exp(-t * 28.0) * 0.72
            raw.append(chug + belt)
        raw = lp_filter(raw, 0.76)
    elif kind == "minigun":
        # Rotary multi-barrel M134 high-RPM buzzsaw shot
        dur = 0.15
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 118.0 + 260.0 * math.exp(-t * 64.0)
            ph += 2 * math.pi * f / SR
            buzz = math.tanh(1.7 * math.sin(ph)) * math.exp(-t * 44.0) * 0.78
            metal = (rng.random() * 2 - 1) * math.exp(-t * 50.0) * 0.68
            raw.append(buzz + metal)
        raw = lp_filter(raw, 0.72)
    elif kind == "heavy50":
        # Huge .50 BMG heavy machinegun hammer
        dur = 0.48
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 34.0 + 135.0 * math.exp(-t * 19.0)
            ph += 2 * math.pi * f / SR
            hammer = math.tanh(2.3 * math.sin(ph)) * math.exp(-t * 11.0) * 0.92
            blast = (rng.random() * 2 - 1) * (math.exp(-t * 20.0) * 0.84 + math.exp(-t * 6.0) * 0.30)
            raw.append(hammer + blast)
        raw = lp_filter(raw, 0.56)
    elif kind == "sniper":
        # High-velocity .338/.308 bolt sniper whip-crack + echo tail
        dur = 0.42
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 58.0 + 215.0 * math.exp(-t * 46.0)
            ph += 2 * math.pi * f / SR
            whip = (rng.random() * 2 - 1) * (math.exp(-t * 48.0) * 0.95 + math.exp(-t * 10.0) * 0.34)
            sub = math.sin(ph) * math.exp(-t * 18.0) * 0.72
            tail = math.sin(2 * math.pi * 410 * t) * math.exp(-t * 12.0) * 0.15
            raw.append(whip + sub + tail)
        raw = lp_filter(raw, 0.64)
    elif kind == "launcher":
        # Underbarrel grenade launcher thoomp + metallic breech ping
        dur = 0.40
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 40.0 + 120.0 * math.exp(-t * 20.0)
            ph += 2 * math.pi * f / SR
            thoomp = math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 14.0) * 0.90
            air = (rng.random() * 2 - 1) * math.exp(-t * 24.0) * 0.45
            ping = math.sin(2 * math.pi * 1480 * t) * math.exp(-((t - 0.085) ** 2) / 0.00004) * 0.24
            raw.append(thoomp + air + ping)
        raw = lp_filter(raw, 0.48)
    elif kind == "rocket":
        # RPG/AT4 rocket ignition whoosh + propellant hiss
        dur = 0.52
        n = int(SR * dur)
        raw = []
        ph = 0.0
        for i in range(n):
            t = i / SR
            f = 46.0 + 95.0 * math.exp(-t * 16.0)
            ph += 2 * math.pi * f / SR
            ignite = math.tanh(1.8 * math.sin(ph)) * math.exp(-t * 9.0) * 0.78
            whoosh = (rng.random() * 2 - 1) * (math.exp(-t * 12.0) * 0.68 + math.exp(-t * 4.0) * 0.25)
            raw.append(ignite + whoosh)
        raw = lp_filter(raw, 0.44)
    elif kind == "flamer":
        # Pressurized jet flamethrower whoosh + roaring low rumble
        dur = 0.34
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            env = min(1.0, t / 0.03) * math.exp(-t * 5.5)
            hiss = (rng.random() * 2 - 1) * env * 0.72
            rumble = math.sin(2 * math.pi * (115.0 - 45.0 * t) * t) * env * 0.44
            raw.append(hiss + rumble)
        raw = lp_filter(raw, 0.32)
    else:
        raise ValueError(kind)

    # Normalize to crisp loud peak (~0.88)
    peak = max(abs(x) for x in raw) or 1.0
    scale = 28500.0 / peak
    return [clamp16(x * scale) for x in raw]

def make_fsb5_pcm16(samples_mono, sr=SR):
    freq_map = {8000: 1, 11000: 2, 11025: 3, 16000: 4, 22050: 5, 24000: 6, 32000: 7, 44100: 8, 48000: 9}
    fidx = freq_map[sr]
    n = len(samples_mono)
    pcm = struct.pack(f"<{n}h", *samples_mono)
    pad = (-len(pcm)) % 16
    pcm_pad = pcm + b"\x00" * pad
    meta = (0) | (fidx << 1) | (0 << 5) | (0 << 6) | (n << 34)
    hdr = struct.pack("<4sIIIIIIII", b"FSB5", 1, 1, 8, 0, len(pcm_pad), 2, 1, 0)
    hdr += hashlib.md5(pcm_pad).digest() + b"\x00" * 8
    return hdr + struct.pack("<Q", meta) + pcm_pad

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for fn in os.listdir(OUT_DIR):
        os.remove(os.path.join(OUT_DIR, fn))

    kinds = [
        "viper", "riot", "vulcan", "helios", "spectre",
        "wraith", "titan", "phantom", "nova", "hyperion",
        "revolver", "pistol", "smg", "carbine", "battlerifle",
        "ww2rifle", "pump", "doublebarrel", "lmg", "minigun",
        "heavy50", "sniper", "launcher", "rocket", "flamer",
    ]
    sys = pyfmodex.System()
    sys.init(maxchannels=2)
    manifest = {}
    for i, kind in enumerate(kinds):
        samples = synth_gunshot(kind, 1000 + i)
        fsb = make_fsb5_pcm16(samples, SR)
        # Verify directly with REAL FMOD!
        snd = sys.create_sound(
            fsb,
            mode=pyfmodex.flags.MODE.OPENMEMORY | pyfmodex.flags.MODE.CREATESAMPLE,
            exinfo=pyfmodex.structure_declarations.CREATESOUNDEXINFO(length=len(fsb)),
        )
        sub = snd.get_subsound(0)
        ms = sub.get_length(pyfmodex.enums.TIMEUNIT.MS)
        snd.release()
        fn = f"{kind}.resource"
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(fsb)
        manifest[kind] = {
            "file": fn,
            "size": len(fsb),
            "sr": SR,
            "channels": 1,
            "length_sec": round(len(samples) / SR, 4),
            "fmod_ms": ms,
        }
        print(f"  OK FMOD {kind:10s}: {len(fsb):6d} B, {ms:3d} ms @ {SR} Hz mono PCM16")
    sys.release()
    with open(os.path.join(OUT_DIR, "audio_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Synthesize FMOD-verified FSB5 PCM16 (22050 Hz mono) sound effects for:
  - All 10 Tactical Arsenal Pack weapons (UNTOUCHED exact reference waveforms & seeds)
  - All 55 expansion weapons (including bows + custom magazine reload click)
  - All 23 melee weapons (slash, chop, blunt, metal, shear, chainsaw, energy, pickup)
  - All 14 combat suits (light, tactical, heavy footsteps)
  - All 20 tools (blast, stun, flame, saw, strike, metal trap, beep, pop)
  - All 8 pets (dog, chick, tiger, drone, cat, sentry, mortar, bear)
  - All 13 zombies (groan, spit, rush, heavy, dog, armor hit)

Every single clip is verified directly through pyfmodex (real FMOD engine).
Outputs:
  mod_build/custom_audio/<key>.resource
  mod_build/custom_audio/audio_manifest.json
"""
import hashlib
import json
import math
import os
import random
import struct
import fmod_toolkit  # noqa: F401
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


def hp_filter(samples, alpha):
    out = []
    prev_x = 0.0
    prev_y = 0.0
    for x in samples:
        y = alpha * (prev_y + x - prev_x)
        prev_x = x
        prev_y = y
        out.append(y)
    return out


def synth_sound(kind: str, seed: int):
    rng = random.Random(seed)
    peak_target = 28500.0

    # --- 10 TAC Reference Weapons (exact original waveforms) ---
    if kind == "viper":
        dur = 0.24
        n = int(SR * dur)
        raw, ph = [], 0.0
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
        dur = 0.48
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 36.0 + 140.0 * math.exp(-t * 24.0)
            ph += 2 * math.pi * f / SR
            sub = math.tanh(2.2 * math.sin(ph)) * math.exp(-t * 11.0) * 0.90
            crack = (rng.random() * 2 - 1) * (math.exp(-t * 26.0) * 0.85 + math.exp(-t * 6.5) * 0.28)
            raw.append(sub + crack)
        raw = lp_filter(raw, 0.62)
    elif kind == "vulcan":
        dur = 0.26
        n = int(SR * dur)
        raw, ph = [], 0.0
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
        dur = 0.42
        n = int(SR * dur)
        raw, ph1, ph2 = [], 0.0, 0.0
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
        dur = 0.16
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 110.0 + 210.0 * math.exp(-t * 55.0)
            ph += 2 * math.pi * f / SR
            pop = math.sin(ph) * math.exp(-t * 38.0) * 0.65
            hiss = (rng.random() * 2 - 1) * math.exp(-t * 58.0) * 0.50
            raw.append(pop + hiss)
        raw = lp_filter(raw, 0.42)
    elif kind == "wraith":
        dur = 0.18
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 88.0 + 195.0 * math.exp(-t * 48.0)
            ph += 2 * math.pi * f / SR
            punch = math.tanh(1.5 * math.sin(ph)) * math.exp(-t * 32.0) * 0.72
            bite = (rng.random() * 2 - 1) * math.exp(-t * 40.0) * 0.68
            raw.append(punch + bite)
        raw = lp_filter(raw, 0.68)
    elif kind == "titan":
        dur = 0.62
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 30.0 + 125.0 * math.exp(-t * 16.0)
            ph += 2 * math.pi * f / SR
            sub = math.tanh(2.5 * math.sin(ph)) * math.exp(-t * 7.5) * 0.95
            blast = (rng.random() * 2 - 1) * (math.exp(-t * 18.0) * 0.90 + math.exp(-t * 4.5) * 0.35)
            raw.append(sub + blast)
        raw = lp_filter(raw, 0.54)
    elif kind == "phantom":
        dur = 0.28
        n = int(SR * dur)
        raw, ph = [], 0.0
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
        dur = 0.34
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 48.0 + 150.0 * math.exp(-t * 28.0)
            ph += 2 * math.pi * f / SR
            boom = math.tanh(2.0 * math.sin(ph)) * math.exp(-t * 16.0) * 0.85
            spray = (rng.random() * 2 - 1) * math.exp(-t * 22.0) * 0.72
            raw.append(boom + spray)
        raw = lp_filter(raw, 0.58)
    elif kind == "hyperion":
        dur = 0.28
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 190.0 + 1080.0 * math.exp(-t * 22.0)
            ph += 2 * math.pi * f / SR
            pulse = (math.sin(ph) * 0.58 + math.sin(ph * 1.99) * 0.22) * math.exp(-t * 13.0)
            sizz = (rng.random() * 2 - 1) * math.exp(-t * 26.0) * 0.35
            raw.append(math.tanh(1.6 * (pulse + sizz)))

    # --- Expansion Firearms & Bows ---
    elif kind == "revolver":
        dur = 0.36
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 52.0 + 165.0 * math.exp(-t * 32.0)
            ph += 2 * math.pi * f / SR
            thump = math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 15.0) * 0.85
            crack = (rng.random() * 2 - 1) * (math.exp(-t * 28.0) * 0.82 + math.exp(-t * 7.0) * 0.25)
            ring = math.sin(2 * math.pi * 1380 * t) * math.exp(-t * 26.0) * 0.16
            raw.append(thump + crack + ring)
        raw = lp_filter(raw, 0.66)
    elif kind == "magnum":
        dur = 0.42
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 42.0 + 190.0 * math.exp(-t * 26.0)
            ph += 2 * math.pi * f / SR
            boom = math.tanh(2.3 * math.sin(ph)) * math.exp(-t * 12.0) * 0.92
            crack = (rng.random() * 2 - 1) * (math.exp(-t * 22.0) * 0.88 + math.exp(-t * 6.0) * 0.30)
            ring = math.sin(2 * math.pi * 1640 * t) * math.exp(-t * 20.0) * 0.18
            raw.append(boom + crack + ring)
        raw = lp_filter(raw, 0.64)
    elif kind == "pistol":
        dur = 0.17
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 86.0 + 240.0 * math.exp(-t * 52.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.sin(ph) * math.exp(-t * 34.0) * 0.72 + (rng.random() * 2 - 1) * math.exp(-t * 46.0) * 0.72)
        raw = lp_filter(raw, 0.70)
    elif kind == "pistol_45":
        dur = 0.22
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 64.0 + 195.0 * math.exp(-t * 38.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(1.7 * math.sin(ph)) * math.exp(-t * 24.0) * 0.82 + (rng.random() * 2 - 1) * math.exp(-t * 36.0) * 0.76)
        raw = lp_filter(raw, 0.62)
    elif kind == "smg":
        dur = 0.14
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 104.0 + 215.0 * math.exp(-t * 58.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.sin(ph) * math.exp(-t * 40.0) * 0.68 + (rng.random() * 2 - 1) * math.exp(-t * 52.0) * 0.62)
        raw = lp_filter(raw, 0.62)
    elif kind == "smg_fast":
        dur = 0.12
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 128.0 + 245.0 * math.exp(-t * 68.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(1.4 * math.sin(ph)) * math.exp(-t * 46.0) * 0.70 + (rng.random() * 2 - 1) * math.exp(-t * 60.0) * 0.65)
        raw = lp_filter(raw, 0.68)
    elif kind == "smg_sub":
        dur = 0.18
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 74.0 + 160.0 * math.exp(-t * 44.0)
            ph += 2 * math.pi * f / SR
            bolt = math.sin(2 * math.pi * 1550 * t) * math.exp(-((t - 0.025) ** 2) / 0.000015) * 0.20
            raw.append(math.sin(ph) * math.exp(-t * 30.0) * 0.76 + (rng.random() * 2 - 1) * math.exp(-t * 42.0) * 0.56 + bolt)
        raw = lp_filter(raw, 0.54)
    elif kind == "carbine":
        dur = 0.22
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 66.0 + 190.0 * math.exp(-t * 38.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(1.6 * math.sin(ph)) * math.exp(-t * 24.0) * 0.78 + (rng.random() * 2 - 1) * math.exp(-t * 35.0) * 0.75)
        raw = lp_filter(raw, 0.74)
    elif kind == "battlerifle":
        dur = 0.30
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 46.0 + 175.0 * math.exp(-t * 28.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 17.0) * 0.84 + (rng.random() * 2 - 1) * (math.exp(-t * 30.0) * 0.80 + math.exp(-t * 8.0) * 0.20))
        raw = lp_filter(raw, 0.68)
    elif kind == "ww2rifle":
        dur = 0.40
        n = int(SR * dur)
        raw, ph1, ph2 = [], 0.0, 0.0
        for i in range(n):
            t = i / SR
            f1 = 44.0 + 150.0 * math.exp(-t * 22.0)
            f2 = 320.0 + 210.0 * math.exp(-t * 34.0)
            ph1 += 2 * math.pi * f1 / SR
            ph2 += 2 * math.pi * f2 / SR
            raw.append(math.tanh(1.8 * math.sin(ph1)) * math.exp(-t * 12.0) * 0.82 + math.sin(ph2) * math.exp(-t * 26.0) * 0.30 + (rng.random() * 2 - 1) * math.exp(-t * 22.0) * 0.78)
        raw = lp_filter(raw, 0.56)
    elif kind == "pump":
        dur = 0.38
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 42.0 + 145.0 * math.exp(-t * 26.0)
            ph += 2 * math.pi * f / SR
            rack = (math.sin(2 * math.pi * 920 * t) + 0.5 * math.sin(2 * math.pi * 1750 * t)) * math.exp(-((t - 0.19) ** 2) / 0.000025) * 0.22
            raw.append(math.tanh(2.1 * math.sin(ph)) * math.exp(-t * 15.0) * 0.88 + (rng.random() * 2 - 1) * math.exp(-t * 20.0) * 0.76 + rack)
        raw = lp_filter(raw, 0.60)
    elif kind == "doublebarrel":
        dur = 0.44
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 36.0 + 140.0 * math.exp(-t * 20.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(2.4 * math.sin(ph)) * math.exp(-t * 11.0) * 0.94 + (rng.random() * 2 - 1) * (math.exp(-t * 18.0) * 0.86 + math.exp(-t * 6.0) * 0.28))
        raw = lp_filter(raw, 0.58)
    elif kind == "lmg":
        dur = 0.24
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 52.0 + 160.0 * math.exp(-t * 34.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 22.0) * 0.82 + (rng.random() * 2 - 1) * math.exp(-t * 28.0) * 0.72)
        raw = lp_filter(raw, 0.76)
    elif kind == "minigun":
        dur = 0.15
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 118.0 + 260.0 * math.exp(-t * 64.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(1.7 * math.sin(ph)) * math.exp(-t * 44.0) * 0.78 + (rng.random() * 2 - 1) * math.exp(-t * 50.0) * 0.68)
        raw = lp_filter(raw, 0.72)
    elif kind == "heavy50":
        dur = 0.48
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 34.0 + 135.0 * math.exp(-t * 19.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(2.3 * math.sin(ph)) * math.exp(-t * 11.0) * 0.92 + (rng.random() * 2 - 1) * (math.exp(-t * 20.0) * 0.84 + math.exp(-t * 6.0) * 0.30))
        raw = lp_filter(raw, 0.56)
    elif kind == "sniper":
        dur = 0.42
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 58.0 + 215.0 * math.exp(-t * 46.0)
            ph += 2 * math.pi * f / SR
            raw.append((rng.random() * 2 - 1) * (math.exp(-t * 48.0) * 0.95 + math.exp(-t * 10.0) * 0.34) + math.sin(ph) * math.exp(-t * 18.0) * 0.72 + math.sin(2 * math.pi * 410 * t) * math.exp(-t * 12.0) * 0.15)
        raw = lp_filter(raw, 0.64)
    elif kind == "launcher":
        dur = 0.40
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 40.0 + 120.0 * math.exp(-t * 20.0)
            ph += 2 * math.pi * f / SR
            ping = math.sin(2 * math.pi * 1480 * t) * math.exp(-((t - 0.085) ** 2) / 0.00004) * 0.24
            raw.append(math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 14.0) * 0.90 + (rng.random() * 2 - 1) * math.exp(-t * 24.0) * 0.45 + ping)
        raw = lp_filter(raw, 0.48)
    elif kind == "rocket":
        dur = 0.52
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 46.0 + 95.0 * math.exp(-t * 16.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.tanh(1.8 * math.sin(ph)) * math.exp(-t * 9.0) * 0.78 + (rng.random() * 2 - 1) * (math.exp(-t * 12.0) * 0.68 + math.exp(-t * 4.0) * 0.25))
        raw = lp_filter(raw, 0.44)
    elif kind == "flamer":
        dur = 0.34
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            env = min(1.0, t / 0.03) * math.exp(-t * 5.5)
            raw.append((rng.random() * 2 - 1) * env * 0.72 + math.sin(2 * math.pi * (115.0 - 45.0 * t) * t) * env * 0.44)
        raw = lp_filter(raw, 0.32)
    elif kind in ("bow_light", "bow_med", "bow_heavy"):
        # Taut bowstring twang + arrow fletching whoosh
        base_f = {"bow_light": 185.0, "bow_med": 148.0, "bow_heavy": 112.0}[kind]
        dur = {"bow_light": 0.24, "bow_med": 0.28, "bow_heavy": 0.34}[kind]
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = base_f + 90.0 * math.exp(-t * 28.0)
            ph += 2 * math.pi * f / SR
            twang = (math.sin(ph) * 0.70 + math.sin(ph * 2.02) * 0.28 + math.sin(ph * 3.05) * 0.12) * math.exp(-t * 14.0)
            whoosh = (rng.random() * 2 - 1) * math.exp(-((t - 0.035) ** 2) / 0.0012) * 0.55
            raw.append(twang + whoosh)
        raw = lp_filter(raw, 0.52)
    elif kind == "mag_click":
        # Crisp mechanical magazine latch / bolt clack
        dur = 0.16
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            c1 = (math.sin(2 * math.pi * 1650 * t) + 0.6 * (rng.random() * 2 - 1)) * math.exp(-((t - 0.025) ** 2) / 0.000018)
            c2 = (math.sin(2 * math.pi * 2300 * t) + 0.5 * (rng.random() * 2 - 1)) * math.exp(-((t - 0.095) ** 2) / 0.000022)
            raw.append(c1 * 0.85 + c2 * 0.70)
        peak_target = 22000.0

    # --- Melee Impacts & Loops ---
    elif kind == "melee_slash":
        dur = 0.20
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            swish = (rng.random() * 2 - 1) * math.exp(-((t - 0.03) ** 2) / 0.0008) * 0.80
            bite = math.sin(2 * math.pi * (1900 - 1100 * t) * t) * math.exp(-t * 28.0) * 0.45
            raw.append(swish + bite)
        raw = hp_filter(raw, 0.82)
    elif kind == "melee_chop":
        dur = 0.26
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 75.0 + 180.0 * math.exp(-t * 36.0)
            ph += 2 * math.pi * f / SR
            thud = math.tanh(1.9 * math.sin(ph)) * math.exp(-t * 18.0) * 0.85
            cleave = (rng.random() * 2 - 1) * math.exp(-t * 30.0) * 0.72
            raw.append(thud + cleave)
        raw = lp_filter(raw, 0.56)
    elif kind == "melee_blunt":
        dur = 0.24
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 58.0 + 150.0 * math.exp(-t * 34.0)
            ph += 2 * math.pi * f / SR
            crack = math.tanh(2.1 * math.sin(ph)) * math.exp(-t * 16.0) * 0.90
            wood = math.sin(2 * math.pi * 430 * t) * math.exp(-t * 26.0) * 0.32
            raw.append(crack + wood + (rng.random() * 2 - 1) * math.exp(-t * 42.0) * 0.45)
        raw = lp_filter(raw, 0.50)
    elif kind == "melee_metal":
        dur = 0.30
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            clang = (math.sin(2 * math.pi * 780 * t) * 0.5 + math.sin(2 * math.pi * 1310 * t) * 0.35 + math.sin(2 * math.pi * 2140 * t) * 0.22) * math.exp(-t * 14.0)
            hit = (rng.random() * 2 - 1) * math.exp(-t * 48.0) * 0.75
            raw.append(clang + hit)
    elif kind == "melee_shear":
        dur = 0.16
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            snip = (math.sin(2 * math.pi * 2450 * t) + math.sin(2 * math.pi * 3400 * t) * 0.5) * math.exp(-t * 32.0) * 0.65
            scrape = (rng.random() * 2 - 1) * math.exp(-t * 40.0) * 0.60
            raw.append(snip + scrape)
    elif kind == "melee_saw":
        # Two-stroke chainsaw buzz
        dur = 0.46
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 92.0 + 26.0 * math.sin(2 * math.pi * 7.5 * t)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.04) * min(1.0, (dur - t) / 0.04)
            saw_wave = math.tanh(2.4 * (math.sin(ph) + 0.5 * math.sin(ph * 2) + 0.25 * math.sin(ph * 3)))
            grit = (rng.random() * 2 - 1) * 0.30
            raw.append((saw_wave * 0.75 + grit) * env)
        raw = lp_filter(raw, 0.52)
    elif kind == "melee_energy":
        dur = 0.28
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 220.0 + 720.0 * math.exp(-t * 18.0)
            ph += 2 * math.pi * f / SR
            hum = (math.sin(ph) * 0.6 + math.sin(ph * 1.5) * 0.35) * math.exp(-t * 12.0)
            arc = (rng.random() * 2 - 1) * math.exp(-t * 32.0) * 0.40
            raw.append(math.tanh(1.5 * (hum + arc)))
    elif kind == "melee_pickup":
        dur = 0.14
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            raw.append((math.sin(2 * math.pi * 880 * t) * 0.45 + math.sin(2 * math.pi * 1520 * t) * 0.35 + (rng.random() * 2 - 1) * 0.25) * math.exp(-t * 38.0))
        peak_target = 21000.0

    # --- Suit Footsteps ---
    elif kind in ("step_light", "step_tac", "step_heavy"):
        dur = {"step_light": 0.10, "step_tac": 0.13, "step_heavy": 0.18}[kind]
        base_f = {"step_light": 115.0, "step_tac": 82.0, "step_heavy": 54.0}[kind]
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = base_f + 75.0 * math.exp(-t * 48.0)
            ph += 2 * math.pi * f / SR
            thump = math.sin(ph) * math.exp(-t * 32.0) * 0.80
            gravel = (rng.random() * 2 - 1) * math.exp(-t * 45.0) * 0.45
            clank = (math.sin(2 * math.pi * 640 * t) * math.exp(-t * 35.0) * 0.22) if kind == "step_heavy" else 0.0
            raw.append(thump + gravel + clank)
        raw = lp_filter(raw, 0.42)
        peak_target = 18000.0

    # --- Tool Effects ---
    elif kind == "tool_blast":
        dur = 0.65
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 28.0 + 115.0 * math.exp(-t * 14.0)
            ph += 2 * math.pi * f / SR
            sub = math.tanh(2.5 * math.sin(ph)) * math.exp(-t * 6.5) * 0.95
            roar = (rng.random() * 2 - 1) * (math.exp(-t * 14.0) * 0.88 + math.exp(-t * 4.2) * 0.36)
            raw.append(sub + roar)
        raw = lp_filter(raw, 0.50)
    elif kind == "tool_stun":
        dur = 0.48
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            pop = (rng.random() * 2 - 1) * math.exp(-t * 35.0) * 0.90
            ring = math.sin(2 * math.pi * 3150 * t) * math.exp(-t * 7.5) * 0.42
            raw.append(pop + ring)
    elif kind == "tool_flame":
        dur = 0.46
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            shatter = (math.sin(2 * math.pi * 2900 * t) + math.sin(2 * math.pi * 4100 * t) * 0.6) * math.exp(-t * 42.0) * 0.45
            woosh = (rng.random() * 2 - 1) * min(1.0, t / 0.04) * math.exp(-t * 5.2) * 0.80
            raw.append(shatter + woosh)
        raw = lp_filter(raw, 0.40)
    elif kind == "tool_metal":
        dur = 0.22
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            snap = (math.sin(2 * math.pi * 1120 * t) * 0.55 + math.sin(2 * math.pi * 2240 * t) * 0.35 + (rng.random() * 2 - 1) * 0.60) * math.exp(-t * 28.0)
            raw.append(snap)
    elif kind == "tool_saw":
        dur = 0.42
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 240.0 + 35.0 * math.sin(2 * math.pi * 11 * t)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.03) * min(1.0, (dur - t) / 0.03)
            raw.append((math.tanh(2.0 * math.sin(ph)) * 0.65 + (rng.random() * 2 - 1) * 0.30) * env)
        raw = lp_filter(raw, 0.60)
    elif kind == "tool_strike":
        dur = 0.72
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            jet = (rng.random() * 2 - 1) * math.exp(-((t - 0.16) ** 2) / 0.012) * 0.55
            f = 32.0 + 110.0 * math.exp(-max(0.0, t - 0.18) * 10.0)
            ph += 2 * math.pi * f / SR
            boom = (math.tanh(2.4 * math.sin(ph)) * math.exp(-max(0.0, t - 0.18) * 6.0) * 0.90) if t >= 0.18 else 0.0
            raw.append(jet + boom)
        raw = lp_filter(raw, 0.48)
    elif kind == "tool_beep":
        dur = 0.24
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            b1 = math.sin(2 * math.pi * 1420 * t) * (1.0 if 0.01 <= t <= 0.08 else 0.0)
            b2 = math.sin(2 * math.pi * 1880 * t) * (1.0 if 0.11 <= t <= 0.21 else 0.0)
            raw.append((b1 + b2) * 0.75)
        peak_target = 21000.0
    elif kind == "tool_pop":
        dur = 0.16
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 160.0 + 280.0 * math.exp(-t * 40.0)
            ph += 2 * math.pi * f / SR
            raw.append(math.sin(ph) * math.exp(-t * 28.0) * 0.82 + (rng.random() * 2 - 1) * math.exp(-t * 50.0) * 0.35)
        peak_target = 22000.0

    # --- Pets ---
    elif kind == "pet_dog":
        dur = 0.24
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 220.0 + 260.0 * math.exp(-((t - 0.05) ** 2) / 0.0018) - 120.0 * t
            ph += 2 * math.pi * max(80.0, f) / SR
            env = min(1.0, t / 0.015) * math.exp(-t * 12.0)
            raw.append((math.tanh(1.8 * math.sin(ph)) * 0.75 + (rng.random() * 2 - 1) * 0.28) * env)
        raw = lp_filter(raw, 0.48)
    elif kind == "pet_chick":
        dur = 0.20
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 950.0 + 550.0 * math.sin(2 * math.pi * 14 * t) * math.exp(-t * 8.0)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.015) * math.exp(-t * 14.0)
            raw.append(math.sin(ph) * env * 0.80)
        peak_target = 21000.0
    elif kind == "pet_tiger":
        dur = 0.42
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 110.0 + 90.0 * math.exp(-t * 6.0) + 18.0 * math.sin(2 * math.pi * 24 * t)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.04) * math.exp(-t * 4.5)
            raw.append((math.tanh(2.2 * math.sin(ph)) * 0.72 + (rng.random() * 2 - 1) * 0.42) * env)
        raw = lp_filter(raw, 0.40)
    elif kind == "pet_drone":
        dur = 0.20
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 130.0 + 220.0 * math.exp(-t * 50.0)
            ph += 2 * math.pi * f / SR
            rotor = math.sin(2 * math.pi * 290 * t) * 0.22
            raw.append(math.tanh(1.5 * math.sin(ph)) * math.exp(-t * 32.0) * 0.72 + (rng.random() * 2 - 1) * math.exp(-t * 44.0) * 0.58 + rotor * math.exp(-t * 8.0))
        raw = lp_filter(raw, 0.64)
    elif kind == "pet_cat":
        dur = 0.26
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 540.0 + 260.0 * math.sin(math.pi * t / dur)
            ph += 2 * math.pi * f / SR
            env = math.sin(math.pi * t / dur)
            raw.append((math.sin(ph) * 0.7 + math.sin(ph * 2.0) * 0.25) * env)
        peak_target = 19000.0
    elif kind == "pet_penny":
        dur = 0.34
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 64.0 + 185.0 * math.exp(-t * 36.0)
            ph += 2 * math.pi * f / SR
            raw.append((rng.random() * 2 - 1) * math.exp(-t * 34.0) * 0.85 + math.sin(ph) * math.exp(-t * 16.0) * 0.70)
        raw = lp_filter(raw, 0.58)
    elif kind == "pet_mortar":
        dur = 0.48
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 42.0 + 110.0 * math.exp(-t * 18.0)
            ph += 2 * math.pi * f / SR
            thump = math.tanh(2.2 * math.sin(ph)) * math.exp(-t * 11.0) * 0.90
            tube = math.sin(2 * math.pi * 260 * t) * math.exp(-t * 16.0) * 0.30
            raw.append(thump + tube + (rng.random() * 2 - 1) * math.exp(-t * 20.0) * 0.40)
        raw = lp_filter(raw, 0.46)
    elif kind == "pet_bear":
        dur = 0.50
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 68.0 + 48.0 * math.exp(-t * 5.0) + 14.0 * math.sin(2 * math.pi * 19 * t)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.05) * math.exp(-t * 3.8)
            raw.append((math.tanh(2.4 * math.sin(ph)) * 0.80 + (rng.random() * 2 - 1) * 0.36) * env)
        raw = lp_filter(raw, 0.34)

    # --- Zombies ---
    elif kind == "zmb_groan":
        dur = 0.44
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 88.0 - 22.0 * t + 12.0 * math.sin(2 * math.pi * 14 * t)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.06) * math.exp(-t * 3.6)
            raw.append((math.tanh(1.9 * math.sin(ph)) * 0.72 + (rng.random() * 2 - 1) * 0.28) * env)
        raw = lp_filter(raw, 0.32)
    elif kind == "zmb_spit":
        dur = 0.30
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            env = min(1.0, t / 0.025) * math.exp(-t * 9.5)
            hiss = (rng.random() * 2 - 1) * env * 0.82
            gurgle = math.sin(2 * math.pi * (240 + 180 * math.sin(2 * math.pi * 28 * t)) * t) * env * 0.34
            raw.append(hiss + gurgle)
        raw = lp_filter(raw, 0.56)
    elif kind == "zmb_rush":
        dur = 0.32
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 165.0 + 120.0 * math.exp(-t * 8.0) + 22.0 * math.sin(2 * math.pi * 26 * t)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.02) * math.exp(-t * 6.0)
            raw.append((math.tanh(2.1 * math.sin(ph)) * 0.70 + (rng.random() * 2 - 1) * 0.45) * env)
        raw = lp_filter(raw, 0.48)
    elif kind == "zmb_heavy":
        dur = 0.54
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 54.0 + 32.0 * math.exp(-t * 4.5) + 10.0 * math.sin(2 * math.pi * 15 * t)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.06) * math.exp(-t * 3.2)
            raw.append((math.tanh(2.4 * math.sin(ph)) * 0.82 + (rng.random() * 2 - 1) * 0.32) * env)
        raw = lp_filter(raw, 0.30)
    elif kind == "zmb_dog":
        dur = 0.26
        n = int(SR * dur)
        raw, ph = [], 0.0
        for i in range(n):
            t = i / SR
            f = 185.0 + 210.0 * math.exp(-t * 14.0) + 28.0 * math.sin(2 * math.pi * 30 * t)
            ph += 2 * math.pi * f / SR
            env = min(1.0, t / 0.02) * math.exp(-t * 9.0)
            raw.append((math.tanh(2.2 * math.sin(ph)) * 0.72 + (rng.random() * 2 - 1) * 0.42) * env)
        raw = lp_filter(raw, 0.50)
    elif kind == "zmb_armor":
        # Metallic bullet ricochet / armor plate ping
        dur = 0.22
        n = int(SR * dur)
        raw = []
        for i in range(n):
            t = i / SR
            ping = (math.sin(2 * math.pi * 1420 * t) * 0.55 + math.sin(2 * math.pi * 2380 * t) * 0.35 + math.sin(2 * math.pi * 3190 * t) * 0.20) * math.exp(-t * 22.0)
            thud = (rng.random() * 2 - 1) * math.exp(-t * 50.0) * 0.65
            raw.append(ping + thud)
    else:
        raise ValueError(f"Unknown audio kind: {kind}")

    peak = max(abs(x) for x in raw) or 1.0
    scale = peak_target / peak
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

    # First 10 indices MUST stay identical to preserve exact TAC 10 reference seeds (1000..1009)!
    kinds = [
        # TAC 10 (seeds 1000..1009)
        "viper", "riot", "vulcan", "helios", "spectre",
        "wraith", "titan", "phantom", "nova", "hyperion",
        # Expansion Weapons + Bows + Reload Click
        "revolver", "pistol", "pistol_45", "magnum",
        "smg", "smg_fast", "smg_sub",
        "carbine", "battlerifle", "ww2rifle",
        "pump", "doublebarrel", "lmg", "minigun", "heavy50",
        "sniper", "launcher", "rocket", "flamer",
        "bow_light", "bow_med", "bow_heavy", "mag_click",
        # Melee
        "melee_slash", "melee_chop", "melee_blunt", "melee_metal",
        "melee_shear", "melee_saw", "melee_energy", "melee_pickup",
        # Suits
        "step_light", "step_tac", "step_heavy",
        # Tools
        "tool_blast", "tool_stun", "tool_flame", "tool_metal",
        "tool_saw", "tool_strike", "tool_beep", "tool_pop",
        # Pets
        "pet_dog", "pet_chick", "pet_tiger", "pet_drone",
        "pet_cat", "pet_penny", "pet_mortar", "pet_bear",
        # Zombies
        "zmb_groan", "zmb_spit", "zmb_rush", "zmb_heavy", "zmb_dog", "zmb_armor",
    ]

    sys_fmod = pyfmodex.System()
    sys_fmod.init(maxchannels=2)
    manifest = {}
    total_bytes = 0
    for i, kind in enumerate(kinds):
        samples = synth_sound(kind, 1000 + i)
        fsb = make_fsb5_pcm16(samples, SR)
        snd = sys_fmod.create_sound(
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
        total_bytes += len(fsb)
        manifest[kind] = {
            "file": fn,
            "size": len(fsb),
            "sr": SR,
            "channels": 1,
            "length_sec": round(len(samples) / SR, 4),
            "fmod_ms": ms,
        }
    sys_fmod.release()
    with open(os.path.join(OUT_DIR, "audio_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"OK FMOD-verified {len(kinds)} unique audio clips ({total_bytes / 1024:.1f} KB total) -> {OUT_DIR}")


if __name__ == "__main__":
    main()

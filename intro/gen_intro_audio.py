# -*- coding: utf-8 -*-
"""Synthesize the 6.8-second stereo cinematic audio for the Re-TACCED startup intro.

Output:
  intro/assets/retacced_intro.wav (22050 Hz, 16-bit Stereo PCM, ~600 KB)
  Also copies the 4 featured 2x HD pixel-art sprites into intro/assets/ for Android Canvas rendering.
"""
import math
import os
import random
import shutil
import struct
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "intro", "assets")
SPRITE_DIR = os.path.join(ROOT, "mod_build", "custom_sprites")

SR = 22050
DUR = 6.80
N = int(SR * DUR)


def clamp16(v: float) -> int:
    if v > 32767.0:
        return 32767
    if v < -32768.0:
        return -32768
    return int(v)


def smoothstep(a: float, b: float, x: float) -> float:
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    t = (x - a) / (b - a)
    return t * t * (3.0 - 2.0 * t)


def gen_intro_wav():
    os.makedirs(OUT_DIR, exist_ok=True)
    rng = random.Random(20261226)

    L = [0.0] * N
    R = [0.0] * N

    # --- Layer 1: Deep Bunker Sub-Drone (0.00s .. 6.60s) ---
    ph_a, ph_b, ph_c = 0.0, 0.0, 0.0
    for i in range(N):
        t = i / SR
        env = smoothstep(0.02, 0.65, t) * (1.0 - smoothstep(5.85, 6.65, t))
        # Subtle detuned stereo sub-drone (D1=36.71 Hz + A1=55.0 Hz + D2=73.42 Hz)
        f_a = 36.71 if t >= 2.80 else 41.20 * (1.0 - 0.08 * smoothstep(2.0, 2.8, t))
        ph_a += 2.0 * math.pi * f_a / SR
        ph_b += 2.0 * math.pi * (f_a * 1.498) / SR
        ph_c += 2.0 * math.pi * (f_a * 2.004) / SR
        sub = math.sin(ph_a) * 0.34 + math.sin(ph_b) * 0.14
        shimmer = math.sin(ph_c) * 0.08 * (0.5 + 0.5 * math.sin(2.0 * math.pi * 0.65 * t))
        L[i] += (sub + shimmer) * env
        R[i] += (sub - shimmer * 0.85) * env

    # --- Layer 2: Radar Sonar Pings (0.25s left, 0.92s right) + Terminal Blips ---
    for ping_t, pan in ((0.25, -0.45), (0.92, 0.45)):
        i0 = int(ping_t * SR)
        for k in range(int(0.55 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            f = 1120.0 - 140.0 * math.exp(-dt * 12.0)
            s = (math.sin(2.0 * math.pi * f * dt) * 0.6 + math.sin(2.0 * math.pi * f * 2.0 * dt) * 0.18)
            s *= math.exp(-dt * 8.5) * 0.28
            # Subtle delayed echo
            if dt > 0.14:
                de = dt - 0.14
                s += math.sin(2.0 * math.pi * 1060.0 * de) * math.exp(-de * 11.0) * 0.09
            L[idx] += s * (0.5 - 0.4 * pan)
            R[idx] += s * (0.5 + 0.4 * pan)

    # Crisp telemetry key-clicks (0.18s .. 1.32s)
    for k_idx in range(18):
        kt = 0.18 + k_idx * 0.062 + (k_idx % 3) * 0.011
        i0 = int(kt * SR)
        for k in range(int(0.014 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            s = (math.sin(2.0 * math.pi * (2400.0 + (k_idx % 5) * 260.0) * dt) * 0.5 + (rng.random() * 2 - 1) * 0.35)
            s *= math.exp(-dt * 280.0) * 0.11
            L[idx] += s * 0.7
            R[idx] += s * 0.4

    # --- Layer 3: Tension Riser & Mechanical Bolt-Rack + Railgun Charge (1.35s .. 2.80s) ---
    # Mechanical bolt clack at 1.58s and 1.72s
    for bt, f0 in ((1.58, 1650.0), (1.72, 2150.0)):
        i0 = int(bt * SR)
        for k in range(int(0.09 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            clack = (rng.random() * 2 - 1) * math.exp(-dt * 65.0) * 0.42
            metal = math.sin(2.0 * math.pi * f0 * dt) * math.exp(-dt * 48.0) * 0.24
            s = (clack + metal) * 0.55
            L[idx] += s * 0.85
            R[idx] += s * 0.95

    # Distant muted tactical 3-round tracer burst (1.92s, 2.02s, 2.12s)
    for bi, gt in enumerate((1.92, 2.02, 2.12)):
        i0 = int(gt * SR)
        pan = -0.35 + bi * 0.35
        ph = 0.0
        for k in range(int(0.11 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            ph += 2.0 * math.pi * (68.0 + 180.0 * math.exp(-dt * 45.0)) / SR
            s = (math.sin(ph) * 0.45 + (rng.random() * 2 - 1) * 0.48) * math.exp(-dt * 34.0) * 0.32
            L[idx] += s * (0.6 - 0.35 * pan)
            R[idx] += s * (0.6 + 0.35 * pan)

    # Helios-50 Railgun capacitor charge whine + industrial riser (1.45s .. 2.79s)
    ph_r1, ph_r2 = 0.0, 0.0
    i_start, i_end = int(1.45 * SR), int(2.80 * SR)
    for idx in range(i_start, i_end):
        u = (idx - i_start) / float(i_end - i_start)
        f1 = 140.0 + 1480.0 * (u ** 2.4)
        f2 = 70.0 + 360.0 * (u ** 1.8)
        ph_r1 += 2.0 * math.pi * f1 / SR
        ph_r2 += 2.0 * math.pi * f2 / SR
        env = (u ** 1.6) * (1.0 - smoothstep(0.96, 1.0, u))
        whine = (math.sin(ph_r1) * 0.32 + math.sin(ph_r1 * 2.0) * 0.10 + math.sin(ph_r2) * 0.28)
        air = (rng.random() * 2 - 1) * 0.14 * (u ** 2.0)
        L[idx] += (whine + air) * env * 0.58
        R[idx] += (whine * 0.96 - air * 0.85) * env * 0.58

    # --- Layer 4: THE "Re-TACCED" TITLE SLAM IMPACT (2.80s) ---
    i_slam = int(2.80 * SR)
    ph_drop = 0.0
    for k in range(int(1.65 * SR)):
        idx = i_slam + k
        if idx >= N:
            break
        dt = k / SR
        # Massive cinematic sub-drop (125 Hz -> 32 Hz)
        f_drop = 32.0 + 93.0 * math.exp(-dt * 9.5)
        ph_drop += 2.0 * math.pi * f_drop / SR
        sub_hit = math.tanh(2.4 * math.sin(ph_drop)) * math.exp(-dt * 2.6) * 0.72
        # Metallic bunker slam transient + crack
        crack = (rng.random() * 2 - 1) * (math.exp(-dt * 34.0) * 0.65 + math.exp(-dt * 7.5) * 0.22)
        anvil = (math.sin(2.0 * math.pi * 412.0 * dt) * 0.26 +
                 math.sin(2.0 * math.pi * 887.0 * dt) * 0.18 +
                 math.sin(2.0 * math.pi * 1540.0 * dt) * 0.12) * math.exp(-dt * 6.5)
        L[idx] += sub_hit + crack * 0.92 + anvil * 0.85
        R[idx] += sub_hit + crack * 0.88 + anvil * 1.05

    # --- Layer 5: Heroic Dark Tactical Synth Pad + Arpeggio (2.82s .. 6.20s) ---
    # D minor tactical power chord: D2(73.42), A2(110.0), D3(146.83), F3(174.61), A3(220.0), C4(261.63)
    chord_freqs = [
        (73.42, 0.22, -0.1),
        (110.00, 0.18, 0.15),
        (146.83, 0.16, -0.25),
        (174.61, 0.13, 0.30),
        (220.00, 0.11, -0.35),
        (293.66, 0.08, 0.40),
    ]
    chord_ph = [0.0] * len(chord_freqs)
    chord_ph2 = [0.0] * len(chord_freqs)
    for idx in range(int(2.80 * SR), int(6.50 * SR)):
        t = idx / SR
        dt = t - 2.80
        env = smoothstep(0.0, 0.18, dt) * (1.0 - smoothstep(2.85, 3.65, dt))
        # Subtle rhythmic breathing pulse
        pulse = 0.82 + 0.18 * math.sin(2.0 * math.pi * 2.0 * dt)
        sl, sr = 0.0, 0.0
        for j, (fr, amp, pan) in enumerate(chord_freqs):
            chord_ph[j] += 2.0 * math.pi * fr / SR
            chord_ph2[j] += 2.0 * math.pi * (fr * 1.0045) / SR
            # Soft warm brass-like wave (fundamental + gentle 2nd/3rd harmonics)
            w1 = math.sin(chord_ph[j]) * 0.72 + math.sin(chord_ph[j] * 2.0) * 0.20 + math.sin(chord_ph[j] * 3.0) * 0.08
            w2 = math.sin(chord_ph2[j]) * 0.72 + math.sin(chord_ph2[j] * 2.0) * 0.20
            val = (w1 + w2) * 0.5 * amp
            sl += val * (0.55 - 0.35 * pan)
            sr += val * (0.55 + 0.35 * pan)
        L[idx] += sl * env * pulse
        R[idx] += sr * env * pulse

    # Shimmering tactical arpeggio (3.15s .. 5.55s)
    arp_notes = [293.66, 349.23, 440.00, 523.25, 440.00, 349.23, 293.66, 440.00, 587.33, 523.25, 440.00, 349.23]
    for ni, nf in enumerate(arp_notes):
        nt = 3.15 + ni * 0.20
        i0 = int(nt * SR)
        pan = -0.45 if (ni % 2 == 0) else 0.45
        for k in range(int(0.32 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            s = (math.sin(2.0 * math.pi * nf * dt) * 0.75 + math.sin(2.0 * math.pi * nf * 2.0 * dt) * 0.22)
            s *= smoothstep(0.0, 0.008, dt) * math.exp(-dt * 9.5) * 0.14
            L[idx] += s * (0.55 - 0.4 * pan)
            R[idx] += s * (0.55 + 0.4 * pan)

    # --- Layer 6: Clean CRT Power-Down Sweep (6.05s .. 6.72s) ---
    i_pd = int(6.05 * SR)
    ph_pd = 0.0
    for k in range(int(0.65 * SR)):
        idx = i_pd + k
        if idx >= N:
            break
        dt = k / SR
        f = 520.0 * math.exp(-dt * 4.8) + 42.0
        ph_pd += 2.0 * math.pi * f / SR
        s = math.sin(ph_pd) * smoothstep(0.0, 0.04, dt) * math.exp(-dt * 5.2) * 0.16
        L[idx] += s
        R[idx] += s

    # --- Gentle Low-Pass Polish + Soft Limiter + Click-Free Edges ---
    acc_l, acc_r = 0.0, 0.0
    alpha = 0.76
    for i in range(N):
        acc_l += alpha * (L[i] - acc_l)
        acc_r += alpha * (R[i] - acc_r)
        L[i] = acc_l
        R[i] = acc_r

    peak = max(max(abs(x) for x in L), max(abs(x) for x in R), 1e-6)
    gain = 0.90 / peak
    pcm = bytearray(N * 4)
    for i in range(N):
        t = i / SR
        edge = smoothstep(0.0, 0.03, t) * (1.0 - smoothstep(DUR - 0.12, DUR - 0.01, t))
        sl = math.tanh(L[i] * gain * 1.15) * edge
        sr = math.tanh(R[i] * gain * 1.15) * edge
        struct.pack_into("<hh", pcm, i * 4, clamp16(sl * 30500.0), clamp16(sr * 30500.0))

    wav_path = os.path.join(OUT_DIR, "retacced_intro.wav")
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(pcm))
    print(f"OK intro audio: {wav_path} ({os.path.getsize(wav_path)} bytes, {DUR:.2f}s stereo {SR}Hz)")

    # Copy 4 crisp 2x HD pixel-art sprites for the intro montage
    picks = {
        "titan.png": "tactitan_body.png",
        "rail.png": "tacrail_body.png",
        "viper.png": "tacvortex_body.png",
        "hyperion.png": "tachyperion_body.png",
    }
    for dst_name, src_name in picks.items():
        shutil.copyfile(os.path.join(SPRITE_DIR, src_name), os.path.join(OUT_DIR, dst_name))
    print(f"OK intro sprites copied: {list(picks.keys())}")


if __name__ == "__main__":
    gen_intro_wav()

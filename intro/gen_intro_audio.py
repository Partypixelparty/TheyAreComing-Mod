# -*- coding: utf-8 -*-
"""Build all Re-TAC cinematic intro assets:
  1. Extracts authentic TAC game fonts (Graph-35-pix.ttf & DisposableDroidBB.ttf) from mod_build/orig/base.apk
     into intro/assets/ (gitignored, bundled cleanly into APK assets/intro/).
  2. Copies crisp 2x HD pixel weapon sprites (titan.png, rail.png) into intro/assets/.
  3. Synthesizes the 11.20-second TAC-authentic stereo PCM soundtrack (intro/assets/retacced_intro.wav):
       0.00-0.75s  Eerie quiet night street wind + dark tension drone
       0.75s       Heavy rifle bolt-rack / slide clack
       1.05s       Thunderous rifle gunshot + ballistic bullet whiz + bouncing brass shell (tink-tink!)
       1.85-1.95s  Heavy lock-in skid for 'Partypixelparty' + crisp stamp for 'Made By'
       2.10-4.80s  Slow brooding survival hold + distant zombie groan (3.40s)
       4.85-5.20s  Fracture crackles -> 5.20s HEAVY SHATTER + clattering debris on asphalt
       6.25-6.95s  Off-world Anomaly-00 meteorite whistle -> distant earth-shaking impact thud (6.90s)
       7.25s       Steel weapon lock-in clank
       7.45-7.90s  6 heavy percussive hits for R - e - - - T - A - C + brooding survival chord fade
"""
import io
import math
import os
import random
import shutil
import struct
import wave
import zipfile

import UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
OUT_DIR = os.path.join(ROOT, "intro", "assets")
SPRITE_DIR = os.path.join(ROOT, "mod_build", "custom_sprites")

SR = 22050
DUR = 11.20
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


def extract_tac_fonts():
    os.makedirs(OUT_DIR, exist_ok=True)
    needed = {
        "Graph-35-pix": "tac_title.ttf",
        "DisposableDroidBB": "tac_ui.ttf",
    }
    found = {}
    with zipfile.ZipFile(ORIG_APK) as z:
        # Graph-35-pix lives in 47cb9bd1a3763ea4cb989ccaa1d22042; DisposableDroidBB in sharedassets0.assets
        targets = [
            ["assets/bin/Data/47cb9bd1a3763ea4cb989ccaa1d22042"],
            sorted([n for n in z.namelist() if n.startswith("assets/bin/Data/sharedassets0.assets")],
                   key=lambda s: int(s.split(".split")[1]) if ".split" in s else -1),
        ]
        for parts in targets:
            raw = b"".join(z.read(p) for p in parts if p in z.namelist())
            if not raw:
                continue
            env = UnityPy.load(io.BytesIO(raw))
            for o in env.objects:
                if o.type.name == "Font":
                    f = o.read()
                    nm = getattr(f, "m_Name", "")
                    if nm in needed:
                        fdata = bytes(getattr(f, "m_FontData", b"") or b"")
                        dst = os.path.join(OUT_DIR, needed[nm])
                        with open(dst, "wb") as fp:
                            fp.write(fdata)
                        found[nm] = len(fdata)
    assert len(found) == 2, f"Expected both TAC fonts, found: {found}"
    print(f"OK extracted genuine TAC fonts: {found}")


def gen_intro_wav():
    os.makedirs(OUT_DIR, exist_ok=True)
    rng = random.Random(13372026)

    L = [0.0] * N
    R = [0.0] * N

    # --- Layer 1: Dark Eerie Night-Street Wind + Brooding Low Drone (0.00s .. 11.0s) ---
    wind_l, wind_r = 0.0, 0.0
    ph_d1, ph_d2 = 0.0, 0.0
    for i in range(N):
        t = i / SR
        env = smoothstep(0.0, 0.9, t) * (1.0 - smoothstep(10.0, 11.1, t))
        # Soft filtered night wind
        wl = rng.random() * 2.0 - 1.0
        wr = rng.random() * 2.0 - 1.0
        wind_l += 0.045 * (wl - wind_l)
        wind_r += 0.045 * (wr - wind_r)
        gust = 0.55 + 0.45 * math.sin(2.0 * math.pi * 0.22 * t)
        # Deep gritty survival bass (D1=36.7 Hz + A1=55.0 Hz)
        f1 = 36.71 if t < 6.90 else 32.70  # drops darker to C1 after meteorite impact!
        ph_d1 += 2.0 * math.pi * f1 / SR
        ph_d2 += 2.0 * math.pi * (f1 * 1.497) / SR
        drone_amp = 0.14 if t < 1.8 else (0.20 if t < 6.9 else 0.28)
        drone = (math.sin(ph_d1) * 0.72 + math.sin(ph_d2) * 0.28) * drone_amp
        L[i] += (wind_l * 0.26 * gust + drone) * env
        R[i] += (wind_r * 0.26 * gust + drone * 0.96) * env

    # --- Layer 2: Heavy Rifle Slide-Rack / Bolt Clack (0.72s & 0.84s, left-panned) ---
    for bt, freq, amp in ((0.72, 1620.0, 0.42), (0.84, 2180.0, 0.50)):
        i0 = int(bt * SR)
        for k in range(int(0.085 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            clack = (rng.random() * 2 - 1) * math.exp(-dt * 62.0) * 0.55
            metal = (math.sin(2.0 * math.pi * freq * dt) * 0.35 +
                     math.sin(2.0 * math.pi * (freq * 1.62) * dt) * 0.18) * math.exp(-dt * 42.0)
            s = (clack + metal) * amp
            L[idx] += s * 1.05
            R[idx] += s * 0.55

    # --- Layer 3: THUNDEROUS RIFLE GUNSHOT (1.05s) + Bullet Whiz + Bouncing Shell Casing ---
    i_shot = int(1.05 * SR)
    ph_g = 0.0
    for k in range(int(0.85 * SR)):
        idx = i_shot + k
        if idx >= N:
            break
        dt = k / SR
        f = 34.0 + 185.0 * math.exp(-dt * 22.0)
        ph_g += 2.0 * math.pi * f / SR
        sub = math.tanh(2.6 * math.sin(ph_g)) * math.exp(-dt * 9.5) * 0.95
        crack = (rng.random() * 2 - 1) * (math.exp(-dt * 32.0) * 0.95 + math.exp(-dt * 5.2) * 0.34)
        # Left-to-right stereo slam as blast travels down street
        pan_l = 1.05 * math.exp(-dt * 1.2) + 0.35
        pan_r = 0.65 + 0.45 * smoothstep(0.0, 0.25, dt)
        L[idx] += (sub + crack) * 0.78 * pan_l
        R[idx] += (sub + crack) * 0.78 * pan_r

    # Bullet supersonic whiz panning left -> center (1.08s .. 1.72s)
    i_whiz = int(1.08 * SR)
    whiz_n = int(0.64 * SR)
    ph_w = 0.0
    for k in range(whiz_n):
        idx = i_whiz + k
        if idx >= N:
            break
        u = k / float(whiz_n)
        f = 1900.0 - 1250.0 * (u ** 0.75)
        ph_w += 2.0 * math.pi * f / SR
        env = math.sin(math.pi * u) ** 0.7
        s = (math.sin(ph_w) * 0.22 + (rng.random() * 2 - 1) * 0.26) * env * 0.34
        L[idx] += s * (1.1 - 0.8 * u)
        R[idx] += s * (0.3 + 0.8 * u)

    # Spinning brass shell casing bouncing twice on asphalt (1.55s & 1.92s)
    for ct, amp in ((1.55, 0.24), (1.92, 0.14)):
        i0 = int(ct * SR)
        for k in range(int(0.14 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            tink = (math.sin(2.0 * math.pi * 4320.0 * dt) * 0.55 +
                    math.sin(2.0 * math.pi * 6180.0 * dt) * 0.32 +
                    math.sin(2.0 * math.pi * 2940.0 * dt) * 0.20) * math.exp(-dt * 34.0) * amp
            L[idx] += tink * 1.0
            R[idx] += tink * 0.55

    # Crisp heavy lock-in thud for "Partypixelparty" (1.82s) + subtle click for "Made By" (1.98s)
    for tt, f0, amp in ((1.82, 92.0, 0.42), (1.98, 1280.0, 0.16)):
        i0 = int(tt * SR)
        for k in range(int(0.16 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            s = math.sin(2.0 * math.pi * f0 * dt) * math.exp(-dt * 24.0) * amp
            L[idx] += s
            R[idx] += s

    # --- Layer 4: Distant Eerie Zombie Groan during Slow Hold (3.35s .. 4.35s) ---
    i_z = int(3.35 * SR)
    z_n = int(0.95 * SR)
    ph_z = 0.0
    for k in range(z_n):
        idx = i_z + k
        if idx >= N:
            break
        u = k / float(z_n)
        f = 96.0 - 24.0 * u + 7.0 * math.sin(2.0 * math.pi * 6.5 * u)
        ph_z += 2.0 * math.pi * f / SR
        rasp = math.tanh(2.5 * (math.sin(ph_z) * 0.6 + math.sin(ph_z * 2.03) * 0.35 + (rng.random() * 2 - 1) * 0.12))
        env = smoothstep(0.0, 0.25, u) * (1.0 - smoothstep(0.65, 1.0, u))
        L[idx] += rasp * env * 0.11
        R[idx] += rasp * env * 0.18

    # --- Layer 5: Fracture Crackles (4.85s..5.18s) -> MASSIVE SHATTER (5.20s) + Debris Clatter ---
    for ct in (4.85, 4.96, 5.05, 5.13):
        i0 = int(ct * SR)
        for k in range(int(0.045 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            s = ((rng.random() * 2 - 1) * 0.55 + math.sin(2.0 * math.pi * 3400.0 * dt) * 0.35) * math.exp(-dt * 90.0) * 0.36
            L[idx] += s * 0.9
            R[idx] += s * 1.0

    # 5.20s Shatter Blast!
    i_sh = int(5.20 * SR)
    ph_s = 0.0
    for k in range(int(0.95 * SR)):
        idx = i_sh + k
        if idx >= N:
            break
        dt = k / SR
        ph_s += 2.0 * math.pi * (38.0 + 130.0 * math.exp(-dt * 15.0)) / SR
        boom = math.tanh(2.2 * math.sin(ph_s)) * math.exp(-dt * 6.5) * 0.72
        shatter = (rng.random() * 2 - 1) * (math.exp(-dt * 14.0) * 0.75 + math.exp(-dt * 4.5) * 0.25)
        tinkle = math.sin(2.0 * math.pi * (2400.0 + 900.0 * math.sin(dt * 45.0)) * dt) * math.exp(-dt * 9.0) * 0.22
        L[idx] += (boom + shatter * 0.85 + tinkle) * 0.76
        R[idx] += (boom + shatter * 0.95 - tinkle * 0.7) * 0.76

    # Scattered pixel debris hitting asphalt road (5.50s .. 6.18s)
    for j in range(12):
        dt0 = 5.52 + j * 0.055 + (j % 3) * 0.015
        pan = -0.6 + 1.2 * ((j * 7) % 11) / 10.0
        i0 = int(dt0 * SR)
        for k in range(int(0.04 * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            s = ((rng.random() * 2 - 1) * 0.5 + math.sin(2.0 * math.pi * (1400.0 + j * 140.0) * dt) * 0.3) * math.exp(-dt * 85.0) * (0.16 * (1.0 - j * 0.05))
            L[idx] += s * (0.6 - 0.35 * pan)
            R[idx] += s * (0.6 + 0.35 * pan)

    # --- Layer 6: Off-World Anomaly-00 Meteorite Whistle (6.20s..6.90s) -> Distant Earth Impact (6.90s) ---
    i_m0, i_m1 = int(6.20 * SR), int(6.92 * SR)
    ph_m = 0.0
    for idx in range(i_m0, i_m1):
        u = (idx - i_m0) / float(i_m1 - i_m0)
        f = 1580.0 - 1120.0 * (u ** 1.2)
        ph_m += 2.0 * math.pi * f / SR
        env = smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.92, 1.0, u))
        s = (math.sin(ph_m) * 0.26 + (rng.random() * 2 - 1) * 0.22 * u) * env * 0.42
        L[idx] += s * (0.4 + 0.6 * u)
        R[idx] += s * (1.0 - 0.3 * u)

    # Distant bone-rattling meteorite thud + eerie Anomaly-00 crystal harmonic (6.90s)
    i_imp = int(6.90 * SR)
    ph_im = 0.0
    for k in range(int(1.60 * SR)):
        idx = i_imp + k
        if idx >= N:
            break
        dt = k / SR
        ph_im += 2.0 * math.pi * (28.0 + 78.0 * math.exp(-dt * 8.0)) / SR
        thud = math.tanh(2.4 * math.sin(ph_im)) * math.exp(-dt * 2.8) * 0.68
        # Subtle eerie non-terrestrial harmonic resonance (not sci-fi laser — haunting glass crystal!)
        crys = (math.sin(2.0 * math.pi * 587.33 * dt) * 0.14 +
                math.sin(2.0 * math.pi * 830.61 * dt) * 0.09) * smoothstep(0.0, 0.18, dt) * math.exp(-dt * 1.9)
        L[idx] += thud + crys * 0.85
        R[idx] += thud + crys * 1.05

    # --- Layer 7: Weapon Silhouettes Steel Lock (7.25s) + 6 Heavy Stamp Hits for "R-e---T-A-C" (7.45s..7.90s) ---
    i_lk = int(7.25 * SR)
    for k in range(int(0.14 * SR)):
        idx = i_lk + k
        if idx >= N:
            break
        dt = k / SR
        s = ((rng.random() * 2 - 1) * math.exp(-dt * 45.0) * 0.45 +
             math.sin(2.0 * math.pi * 1140.0 * dt) * math.exp(-dt * 28.0) * 0.30) * 0.55
        L[idx] += s
        R[idx] += s

    # 6 staggered letter stamps (7.45, 7.53, 7.61, 7.69, 7.77, 7.85) with big final slam on 'C'
    for li in range(6):
        lt = 7.45 + li * 0.08
        is_last = (li == 5)
        i0 = int(lt * SR)
        ph_l = 0.0
        dur_l = 0.85 if is_last else 0.18
        for k in range(int(dur_l * SR)):
            idx = i0 + k
            if idx >= N:
                break
            dt = k / SR
            ph_l += 2.0 * math.pi * ((32.0 if is_last else 58.0) + 95.0 * math.exp(-dt * 18.0)) / SR
            hit = math.tanh(2.2 * math.sin(ph_l)) * math.exp(-dt * (3.2 if is_last else 16.0)) * (0.78 if is_last else 0.42)
            snap = (rng.random() * 2 - 1) * math.exp(-dt * 35.0) * (0.58 if is_last else 0.30)
            pan = -0.35 + 0.70 * (li / 5.0)
            L[idx] += (hit + snap) * (0.75 - 0.25 * pan)
            R[idx] += (hit + snap) * (0.75 + 0.25 * pan)

    # --- Layer 8: Brooding Survival-Horror Low Brass/Strings Swell under "Re-TAC" (7.85s .. 11.10s) ---
    # Dark C minor / tritone-touched survival chord: C2(65.4), G2(98.0), C3(130.8), Eb3(155.6), G3(196.0)
    chord = [(65.41, 0.22, -0.15), (98.00, 0.17, 0.15), (130.81, 0.14, -0.28), (155.56, 0.11, 0.30), (196.00, 0.07, -0.35)]
    cph = [0.0] * len(chord)
    for idx in range(int(7.80 * SR), N):
        t = idx / SR
        dt = t - 7.80
        env = smoothstep(0.0, 0.35, dt) * (1.0 - smoothstep(2.25, 3.30, dt))
        sl, sr = 0.0, 0.0
        for j, (fr, amp, pan) in enumerate(chord):
            cph[j] += 2.0 * math.pi * fr / SR
            w = math.sin(cph[j]) * 0.72 + math.sin(cph[j] * 2.0) * 0.20 + math.sin(cph[j] * 3.0) * 0.08
            sl += w * amp * (0.6 - 0.3 * pan)
            sr += w * amp * (0.6 + 0.3 * pan)
        L[idx] += sl * env
        R[idx] += sr * env

    # --- Smooth Master Filter + Soft Limiter + Click-Free Edges ---
    acc_l, acc_r = 0.0, 0.0
    for i in range(N):
        acc_l += 0.72 * (L[i] - acc_l)
        acc_r += 0.72 * (R[i] - acc_r)
        L[i] = acc_l
        R[i] = acc_r

    peak = max(max(abs(x) for x in L), max(abs(x) for x in R), 1e-6)
    gain = 0.90 / peak
    pcm = bytearray(N * 4)
    for i in range(N):
        t = i / SR
        edge = smoothstep(0.0, 0.04, t) * (1.0 - smoothstep(DUR - 0.16, DUR - 0.01, t))
        sl = math.tanh(L[i] * gain * 1.12) * edge
        sr = math.tanh(R[i] * gain * 1.12) * edge
        struct.pack_into("<hh", pcm, i * 4, clamp16(sl * 30500.0), clamp16(sr * 30500.0))

    wav_path = os.path.join(OUT_DIR, "retacced_intro.wav")
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(pcm))
    print(f"OK intro audio: {wav_path} ({os.path.getsize(wav_path)} bytes, {DUR:.2f}s stereo {SR}Hz)")

    # Copy featured crisp 2x HD pixel-art sprites for the Re-TAC intro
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
    extract_tac_fonts()
    gen_intro_wav()

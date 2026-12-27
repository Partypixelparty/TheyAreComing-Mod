# -*- coding: utf-8 -*-
"""Build all Re-TAC cinematic intro assets (short 5.60s pure-cinematic cut):
  1. Extracts authentic TAC fonts (Graph-35-pix.ttf & DisposableDroidBB.ttf) from mod_build/orig/base.apk.
  2. Copies featured crisp 2x HD pixel sprites (titan.png, rail.png, viper.png, hyperion.png).
  3. Synthesizes the 5.60s TAC-native stereo PCM cinematic audio (intro/assets/retacced_intro.wav):
       0.00-0.60s  Quiet dark dusk wind + ominous low survival sub-drone
       0.55-1.10s  Distant off-world meteorite whistle -> muted deep earth thud (1.10s)
       1.35s       Sharp heavy rifle gunshot + spinning brass shell bouncing on asphalt (1.85s, 2.18s)
       1.52s       Heavy cinematic sub-drop impact + brooding C-minor survival chord swell for 'Re-TAC'
       4.75-5.60s  Clean reverb tail fade to pure silence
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
DUR = 5.60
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
    needed = {"Graph-35-pix": "tac_title.ttf", "DisposableDroidBB": "tac_ui.ttf"}
    found = {}
    with zipfile.ZipFile(ORIG_APK) as z:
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
                        with open(os.path.join(OUT_DIR, needed[nm]), "wb") as fp:
                            fp.write(fdata)
                        found[nm] = len(fdata)
    assert len(found) == 2, f"Expected both TAC fonts, found: {found}"
    print(f"OK extracted genuine TAC fonts: {found}")


def gen_intro_wav():
    os.makedirs(OUT_DIR, exist_ok=True)
    rng = random.Random(20261227)

    L = [0.0] * N
    R = [0.0] * N

    # --- Layer 1: Dark Dusk Wind + Deep Survival Sub-Drone ---
    wl_acc, wr_acc = 0.0, 0.0
    ph1, ph2 = 0.0, 0.0
    for i in range(N):
        t = i / SR
        env = smoothstep(0.0, 0.55, t) * (1.0 - smoothstep(4.65, 5.55, t))
        wl_acc += 0.045 * ((rng.random() * 2 - 1) - wl_acc)
        wr_acc += 0.045 * ((rng.random() * 2 - 1) - wr_acc)
        f1 = 36.71 if t < 1.50 else 32.70
        ph1 += 2.0 * math.pi * f1 / SR
        ph2 += 2.0 * math.pi * (f1 * 1.498) / SR
        drone = (math.sin(ph1) * 0.72 + math.sin(ph2) * 0.28) * (0.18 if t < 1.50 else 0.28)
        L[i] += (wl_acc * 0.24 + drone) * env
        R[i] += (wr_acc * 0.24 + drone * 0.96) * env

    # --- Layer 2: Distant Off-World Meteorite Whistle (0.50s..1.10s) -> Earth Thud (1.10s) ---
    i0, i1 = int(0.50 * SR), int(1.12 * SR)
    ph_m = 0.0
    for idx in range(i0, i1):
        u = (idx - i0) / float(i1 - i0)
        ph_m += 2.0 * math.pi * (1480.0 - 1040.0 * (u ** 1.15)) / SR
        env = smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.92, 1.0, u))
        s = (math.sin(ph_m) * 0.22 + (rng.random() * 2 - 1) * 0.18 * u) * env * 0.36
        L[idx] += s * (0.4 + 0.55 * u)
        R[idx] += s * (0.95 - 0.3 * u)

    i_imp = int(1.10 * SR)
    ph_im = 0.0
    for k in range(int(0.85 * SR)):
        idx = i_imp + k
        if idx >= N:
            break
        dt = k / SR
        ph_im += 2.0 * math.pi * (28.0 + 72.0 * math.exp(-dt * 8.0)) / SR
        thud = math.tanh(2.2 * math.sin(ph_im)) * math.exp(-dt * 3.8) * 0.58
        L[idx] += thud
        R[idx] += thud

    # --- Layer 3: Sharp Rifle Gunshot Crack (1.35s) + Brass Shell Bounce (1.82s, 2.16s) ---
    i_sh = int(1.35 * SR)
    ph_g = 0.0
    for k in range(int(0.65 * SR)):
        idx = i_sh + k
        if idx >= N:
            break
        dt = k / SR
        ph_g += 2.0 * math.pi * (38.0 + 180.0 * math.exp(-dt * 24.0)) / SR
        sub = math.tanh(2.5 * math.sin(ph_g)) * math.exp(-dt * 11.0) * 0.85
        crack = (rng.random() * 2 - 1) * (math.exp(-dt * 34.0) * 0.90 + math.exp(-dt * 6.0) * 0.28)
        L[idx] += (sub + crack) * 0.72
        R[idx] += (sub + crack) * 0.64

    for ct, amp in ((1.82, 0.22), (2.16, 0.13)):
        i_c = int(ct * SR)
        for k in range(int(0.13 * SR)):
            idx = i_c + k
            if idx >= N:
                break
            dt = k / SR
            tink = (math.sin(2.0 * math.pi * 4320.0 * dt) * 0.55 +
                    math.sin(2.0 * math.pi * 6140.0 * dt) * 0.30) * math.exp(-dt * 34.0) * amp
            L[idx] += tink * 0.95
            R[idx] += tink * 0.60

    # --- Layer 4: Massive 'Re-TAC' Title Slam (1.52s) + Brooding Survival-Horror Swell ---
    i_slam = int(1.52 * SR)
    ph_s = 0.0
    for k in range(int(1.60 * SR)):
        idx = i_slam + k
        if idx >= N:
            break
        dt = k / SR
        ph_s += 2.0 * math.pi * (30.0 + 102.0 * math.exp(-dt * 10.5)) / SR
        boom = math.tanh(2.4 * math.sin(ph_s)) * math.exp(-dt * 2.5) * 0.82
        anvil = (math.sin(2.0 * math.pi * 392.0 * dt) * 0.22 +
                 math.sin(2.0 * math.pi * 784.0 * dt) * 0.14) * math.exp(-dt * 6.5)
        L[idx] += boom + anvil * 0.9
        R[idx] += boom + anvil * 1.05

    chord = [(65.41, 0.24, -0.15), (98.00, 0.19, 0.15), (130.81, 0.16, -0.25),
             (155.56, 0.12, 0.28), (196.00, 0.08, -0.35)]
    cph = [0.0] * len(chord)
    for idx in range(int(1.55 * SR), N):
        t = idx / SR
        dt = t - 1.55
        env = smoothstep(0.0, 0.30, dt) * (1.0 - smoothstep(2.85, 4.00, dt))
        sl, sr = 0.0, 0.0
        for j, (fr, amp, pan) in enumerate(chord):
            cph[j] += 2.0 * math.pi * fr / SR
            w = math.sin(cph[j]) * 0.72 + math.sin(cph[j] * 2.0) * 0.20 + math.sin(cph[j] * 3.0) * 0.08
            sl += w * amp * (0.6 - 0.3 * pan)
            sr += w * amp * (0.6 + 0.3 * pan)
        L[idx] += sl * env
        R[idx] += sr * env

    # Master low-pass + limiter + click-free fade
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
        edge = smoothstep(0.0, 0.04, t) * (1.0 - smoothstep(DUR - 0.18, DUR - 0.01, t))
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

    for dst_name, src_name in (("titan.png", "tactitan_body.png"), ("rail.png", "tacrail_body.png"),
                               ("viper.png", "tacvortex_body.png"), ("hyperion.png", "tachyperion_body.png")):
        shutil.copyfile(os.path.join(SPRITE_DIR, src_name), os.path.join(OUT_DIR, dst_name))


if __name__ == "__main__":
    extract_tac_fonts()
    gen_intro_wav()

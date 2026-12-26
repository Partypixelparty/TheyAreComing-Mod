# -*- coding: utf-8 -*-
"""Build script for the They Are Coming (1.30.1) arm64-v8a mod APKM."""
import json, os, shutil, struct, subprocess, sys, zipfile

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "mod_build")
ORIG = os.path.join(BUILD, "orig")
WORK = os.path.join(BUILD, "work")
OUT = os.path.join(ROOT, "mod_out")
APKS_OUT = os.path.join(OUT, "apks")

SDK = os.path.join(os.environ.get("ANDROID_HOME") or os.path.join(os.path.expanduser("~"), "AppData", "Local", "Android", "Sdk"), "build-tools", "36.0.0")
ZIPALIGN = os.path.join(SDK, "zipalign.exe")
APKSIGNER = os.path.join(SDK, "apksigner.bat")

KS = os.path.join(BUILD, "tac_mod.keystore")
KS_PASS = "tacmod123"
KS_ALIAS = "tacmod"

# --- Patch table (RVA in libil2cpp.so, arm64) ---
# expected original word, new word, description
PATCHES = [
    (0x10D76CC, 0xFC1D0FE8, 0xD65F03C0, "Player::Hurt: prologue -> RET (God Mode)"),
    (0x10AF638, 0x0B130129, 0x0B132929, "CampaignGame::Income: add w9,w9,w19 -> lsl #10 (x1024 Gold)"),
    (0x10BF0B0, 0x540003AA, 0xD503201F, "CampaignShop::Choose: buyMax check -> NOP"),
    (0x10BF0C8, 0x540009AA, 0x1400004D, "CampaignShop::Choose: gold check -> unconditional branch to deduction"),
    (0x10BF208, 0x4B160108, 0xD503201F, "CampaignShop::Choose: gold deduction -> NOP"),
    (0x10BF150, 0x540006CA, 0x14000036, "CampaignShop::Choose: balance check -> unconditional branch to deduction"),
    (0x10BF234, 0x4B160108, 0xD503201F, "CampaignShop::Choose: balance deduction -> NOP"),
    (0x10C0DFC, 0x340005E8, 0x1400002F, "CampaignShop::Start: item.limit check -> unconditional branch (ignore limit)"),
    (0x10D3FAC, 0x51000508, 0xD503201F, "Weapon::Fire: ammo decrement -> NOP (unlimited ammo)"),
    (0x10B0A4C, 0x1E203820, 0x1E2703E0, "Body::OnHit: fsub s0,s1,s0 -> fmov s0,wzr (one hit kill)"),
    (0x10D14C4, 0x94002CE7, 0x9400041F, "MainMenu::Awake: SaveLoad.SaveString -> MainMenu::EnableAdFree (AdFree)"),
]

# ELF: RX segment starts at file offset 0xe08904 / VA 0xe0c904. All patched RVAs are in it.
VA_MINUS_OFF = 0x4000


def rva2off(va):
    return va - VA_MINUS_OFF


def run(cmd):
    print("RUN:", " ".join(cmd))
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        raise SystemExit(f"command failed with code {r.returncode}: {cmd}")
    return r.stdout


def build_lib():
    src = os.path.join(ORIG, "libil2cpp.so")
    dst = os.path.join(WORK, "libil2cpp.so")
    data = bytearray(open(src, "rb").read())
    for va, old, new, desc in PATCHES:
        off = rva2off(va)
        cur = struct.unpack_from("<I", data, off)[0]
        if cur != old:
            raise SystemExit(f"unexpected original instruction at {va:#x}: {cur:#010x} != {old:#010x} ({desc})")
        struct.pack_into("<I", data, off, new)
        print(f"PATCH {va:#010x} off={off:#x} {old:#010x} -> {new:#010x}  {desc}")
    open(dst, "wb").write(data)
    return bytes(data)


def repack_apk(src, dst, replacements=None):
    replacements = replacements or {}
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            name = info.filename
            upper = name.upper()
            if name == "stamp-cert-sha256":
                print("  drop", name)
                continue
            if upper == "META-INF/MANIFEST.MF" or (upper.startswith("META-INF/") and upper.endswith((".SF", ".RSA", ".DSA", ".EC"))):
                print("  drop old signature", name)
                continue
            if name in replacements:
                data = replacements[name]
            else:
                data = zin.read(info)
            zi = zipfile.ZipInfo(name, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.internal_attr = info.internal_attr
            zi.create_system = info.create_system
            zi.comment = info.comment
            zout.writestr(zi, data)
    print(f"repacked {os.path.basename(src)} -> {dst} ({os.path.getsize(dst)} bytes)")


def ensure_keystore():
    if os.path.exists(KS):
        print("keystore exists:", KS)
        return
    run([
        "keytool", "-genkeypair", "-v",
        "-keystore", KS, "-storetype", "PKCS12",
        "-storepass", KS_PASS, "-keypass", KS_PASS,
        "-alias", KS_ALIAS, "-keyalg", "RSA", "-keysize", "2048",
        "-validity", "10000",
        "-dname", "CN=They Are Coming Mod, OU=Modding, O=Local, L=Local, ST=Local, C=DE",
    ])


def sign(inp, outp):
    if os.path.exists(outp):
        os.remove(outp)
    run([
        "cmd", "/c", APKSIGNER, "sign",
        "--ks", KS, "--ks-key-alias", KS_ALIAS,
        "--ks-pass", f"pass:{KS_PASS}", "--key-pass", f"pass:{KS_PASS}",
        "--min-sdk-version", "23",
        "--v1-signing-enabled", "true",
        "--v2-signing-enabled", "true",
        "--v3-signing-enabled", "true",
        "--out", outp, inp,
    ])


def main():
    for d in [WORK, OUT, APKS_OUT]:
        os.makedirs(d, exist_ok=True)

    print("=== 1. patch libil2cpp.so ===")
    patched_lib = build_lib()

    print("=== 2. repack base + split ===")
    repack_apk(os.path.join(ORIG, "base.apk"), os.path.join(WORK, "base_unsigned.apk"))
    repack_apk(
        os.path.join(ORIG, "split_config.arm64_v8a.apk"),
        os.path.join(WORK, "split_unsigned.apk"),
        {"lib/arm64-v8a/libil2cpp.so": patched_lib},
    )

    print("=== 3. zipalign (16 KB page support) ===")
    run([ZIPALIGN, "-f", "-P", "16", "4", os.path.join(WORK, "base_unsigned.apk"), os.path.join(WORK, "base_aligned.apk")])
    run([ZIPALIGN, "-f", "-P", "16", "4", os.path.join(WORK, "split_unsigned.apk"), os.path.join(WORK, "split_aligned.apk")])

    print("=== 4. keystore ===")
    ensure_keystore()

    print("=== 5. sign ===")
    base_signed = os.path.join(WORK, "base_signed.apk")
    split_signed = os.path.join(WORK, "split_signed.apk")
    sign(os.path.join(WORK, "base_aligned.apk"), base_signed)
    sign(os.path.join(WORK, "split_aligned.apk"), split_signed)

    print("=== 6. verify ===")
    for apk in [base_signed, split_signed]:
        run([ZIPALIGN, "-c", "-P", "16", "4", apk])
        out = run(["cmd", "/c", APKSIGNER, "verify", "--verbose", "--print-certs", "--min-sdk-version", "23", apk])
        if "Verified using v2 scheme (APK Signature Scheme v2): true" not in out or "Verified using v3 scheme (APK Signature Scheme v3): true" not in out:
            print("WARNING: verify output check did not find v2/v3 true")

    print("=== 7. copy APKs + build APKM bundle ===")
    shutil.copyfile(base_signed, os.path.join(APKS_OUT, "base.apk"))
    shutil.copyfile(split_signed, os.path.join(APKS_OUT, "split_config.arm64_v8a.apk"))

    info = json.load(open(os.path.join(ORIG, "info.json"), encoding="utf-8"))
    info["apk_title"] = "They Are Coming Zombie Defense 1.30.1 (Mod)"
    info["release_title"] = "They Are Coming Zombie Defense 1.30.1 (Mod)"
    info["variant"] = "(arm64-v8a) (nodpi) (Android 6.0+) [Mod]"
    info["arches"] = ["arm64-v8a"]
    info_bytes = json.dumps(info, indent=4, ensure_ascii=False).encode("utf-8")

    apkm_path = os.path.join(OUT, "TheyAreComing_1.30.1_mod_arm64.apkm")
    with zipfile.ZipFile(apkm_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("info.json", info_bytes)
        z.write(os.path.join(ORIG, "icon.png"), "icon.png")
        z.write(base_signed, "base.apk")
        z.write(split_signed, "split_config.arm64_v8a.apk")
    print("APKM:", apkm_path, os.path.getsize(apkm_path), "bytes")

    # save patched lib + patch list for reference
    shutil.copyfile(os.path.join(WORK, "libil2cpp.so"), os.path.join(WORK, "libil2cpp.patched.so"))
    print("DONE")


if __name__ == "__main__":
    main()

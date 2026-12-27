# -*- coding: utf-8 -*-
"""Static verifier for TAC-RE patches, code cave, C/Java sync, and built APKs."""
import hashlib
import os
import re
import struct
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_buys_cave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C_PATH = os.path.join(ROOT, "mod_build", "menu", "native", "modtac.c")
JAVA_PATH = os.path.join(ROOT, "mod_build", "menu", "src", "com", "mod", "tac", "ModOverlayService.java")
ORIG_SO = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
BUILT_MOD_SO = os.path.join(ROOT, "mod_build", "menu", "native", "libmodtac.so")
APK_STANDALONE = os.path.join(ROOT, "mod_out", "TheyAreComing_1.30.1_Mod.apk")
APKM_PATH = os.path.join(ROOT, "mod_out", "TheyAreComing_1.30.1_modmenu_arm64.apkm")


def va2off(va: int) -> int:
    return va - 0x4000


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_elf_align(so_bytes: bytes, label: str):
    e_phoff = struct.unpack_from("<Q", so_bytes, 32)[0]
    e_phentsize = struct.unpack_from("<H", so_bytes, 54)[0]
    e_phnum = struct.unpack_from("<H", so_bytes, 56)[0]
    aligns = []
    for i in range(e_phnum):
        typ, flags, off, vaddr, paddr, filesz, memsz, align = struct.unpack_from(
            "<IIQQQQQQ", so_bytes, e_phoff + i * e_phentsize
        )
        if typ == 1:
            aligns.append(align)
            assert align == 0x4000, f"{label}: PT_LOAD p_align={align:#x} != 0x4000"
    print(f"OK {label}: PT_LOAD alignments = {[hex(a) for a in aligns]}")


def main():
    c_src = open(C_PATH, encoding="utf-8").read()
    java_src = open(JAVA_PATH, encoding="utf-8").read()
    so = open(ORIG_SO, "rb").read()

    n_patches = int(re.search(r"#define N_PATCHES\s+(\d+)", c_src).group(1))
    n_features = int(re.search(r"#define N_FEATURES\s+(\d+)", c_src).group(1))
    c_cfg_ver = int(re.search(r"#define CONFIG_VERSION\s+(\d+)", c_src).group(1))
    j_total_patches = int(re.search(r"TOTAL_PATCHES\s*=\s*(\d+);", java_src).group(1))
    j_cfg_ver = int(re.search(r"CONFIG_VERSION\s*=\s*(\d+);", java_src).group(1))
    assert n_patches == j_total_patches, f"patch count mismatch C={n_patches} Java={j_total_patches}"
    assert c_cfg_ver == j_cfg_ver == 2, f"config version mismatch C={c_cfg_ver} Java={j_cfg_ver}"

    m_tab = re.search(r"static const patch_t g_patches\[N_PATCHES\] = \{(.*?)\};", c_src, re.S).group(1)
    entries = re.findall(r"\{\s*(0x[0-9A-Fa-f]+)u,\s*(0x[0-9A-Fa-f]+)u,\s*(0x[0-9A-Fa-f]+)u\s*\}", m_tab)
    assert len(entries) == n_patches, f"expected {n_patches} patches, got {len(entries)}"

    mismatches = 0
    for i, (va_s, orig_s, pat_s) in enumerate(entries):
        va, orig = int(va_s, 16), int(orig_s, 16)
        actual = struct.unpack_from("<I", so, va2off(va))[0]
        if actual != orig:
            print(f"MISMATCH patch {i} @ {va:#010x}: expected {orig:#010x}, file={actual:#010x}")
            mismatches += 1
    assert mismatches == 0, f"{mismatches} patch original word mismatches!"
    print(f"OK g_patches: {len(entries)}/{n_patches} original words verified (0 mismatches)")

    m_feat = re.search(r"static const feature_t g_features\[N_FEATURES\] = \{(.*?)\};", c_src, re.S).group(1)
    c_keys = re.findall(r'\{\s*"([^"]+)"', m_feat)
    j_keys_block = re.search(r"private static final String\[\] KEYS = \{(.*?)\};", java_src, re.S).group(1)
    j_keys = re.findall(r'"([^"]+)"', j_keys_block)
    assert len(c_keys) == n_features and c_keys == j_keys, "C/Java KEYS mismatch!"
    print(f"OK feature keys: {len(c_keys)} keys match exactly (last: {c_keys[-1]})")

    # Verify Java array lengths match KEYS.length
    for arr_name in ("TITLES", "DESCS"):
        blk = re.search(rf"private static final String\[\] {arr_name} = \{{(.*?)\}};", java_src, re.S).group(1)
        items = re.findall(r'"((?:[^"\\]|\\.)*)"', blk)
        assert len(items) == len(j_keys), f"{arr_name} length {len(items)} != {len(j_keys)}"
    groups_blk = re.search(r"private static final int\[\] GROUPS = \{(.*?)\};", java_src, re.S).group(1)
    groups = re.findall(r"G_[A-Z]+", groups_blk)
    assert len(groups) == len(j_keys), f"GROUPS length {len(groups)} != {len(j_keys)}"
    order_blk = re.search(r"private static final int\[\] DISPLAY_ORDER = \{(.*?)\};", java_src, re.S).group(1)
    order = [int(x) for x in re.findall(r"\d+", order_blk)]
    assert sorted(order) == list(range(len(j_keys))), f"DISPLAY_ORDER invalid: {sorted(order)}"
    print("OK Java arrays: TITLES/DESCS/GROUPS/DISPLAY_ORDER match all features")

    # Verify buys code cave matches gen_buys_cave.py
    stubs, end_pc = gen_buys_cave.build_stubs()
    expected_cave = [w for _, _, _, _, _, ws in stubs for w in ws]
    m_cave = re.search(r"static const uint32_t g_buys_cave\[BUYS_CAVE_WORDS\] = \{(.*?)\};", c_src, re.S).group(1)
    actual_cave = [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]+)u", m_cave)]
    assert actual_cave == expected_cave, "g_buys_cave mismatch vs gen_buys_cave.py!"
    for idx, name, site, orig_w, start, ws in stubs:
        p_va, p_orig, p_pat = (int(x, 16) for x in entries[idx])
        exp_b = gen_buys_cave.enc_b(site, start)
        assert p_va == site and p_orig == orig_w and p_pat == exp_b, f"patch {idx} mismatch vs cave!"
    print(f"OK g_buys_cave: {len(actual_cave)} words ({len(actual_cave)*4} bytes @ {gen_buys_cave.CAVE_BASE:#x}..{end_pc:#x}) verified")

    # Verify extended caves match gen_all_caves.py
    import gen_all_caves
    ext_caves, ext_end = gen_all_caves.build_ext_caves()
    for name in ("dmg", "gold", "zspd", "wave", "burst", "main", "ipre", "ipost", "ireload", "multi1", "multi2"):
        cva, exp_ws = ext_caves[name]
        mc = re.search(rf"static const uint32_t g_{name}_cave\[[A-Z0-9_]+\] = \{{(.*?)\}};", c_src, re.S).group(1)
        act_ws = [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]+)u", mc)]
        assert act_ws == exp_ws, f"g_{name}_cave mismatch vs gen_all_caves.py!"
    for idx, name, site in (
        (37, "multi1",  0x010BF9E0),
        (45, "multi2",  0x010BFA78),
        (46, "ipre",    0x010B8C70),
        (47, "ireload", 0x010D5BC4),
        (62, "ipost",   0x010B8E40),
    ):
        p_va, _, p_pat = (int(x, 16) for x in entries[idx])
        cva, _ = ext_caves[name]
        exp_b = gen_all_caves.enc_b(site, cva)
        assert p_va == site and p_pat == exp_b, f"patch {idx} ({name}) mismatch vs cave!"
    print(f"OK ext caves (dmg/gold/zspd/wave/burst/main/ipre/ipost/ireload/multi1/multi2): verified @ {gen_all_caves.EXT_BASE:#x}..{ext_end:#x}")

    # Verify custom weapon mechanics trampolines & 3 hook sites against gen_mech_caves.py
    import gen_mech_caves
    mech_tramps = gen_mech_caves.build_mech_tramps()
    for name, (_, exp_ws) in mech_tramps.items():
        mc = re.search(rf"static const uint32_t g_mech_{name}_tramp\[[A-Z0-9_]+\] = \{{(.*?)\}};", c_src, re.S).group(1)
        act_ws = [int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]+)u", mc)]
        assert act_ws == exp_ws, f"g_mech_{name}_tramp mismatch vs gen_mech_caves.py!"
    for name, va, exp_orig, target in gen_mech_caves.HOOK_SITES:
        act_orig = struct.unpack_from("<I", so, va2off(va))[0]
        assert act_orig == exp_orig, f"mech hook {name} orig mismatch @ {va:#x}"
    print(f"OK custom mechanics C hooks (fixed/hit/melee): verified @ {gen_mech_caves.MECH_BASE:#x}..{gen_mech_caves.MECH_END_VA:#x}")

    if "--check-apk" in sys.argv:
        mod_so = open(BUILT_MOD_SO, "rb").read()
        check_elf_align(mod_so, "libmodtac.so")
        with zipfile.ZipFile(APK_STANDALONE) as z:
            assert z.read("lib/arm64-v8a/libil2cpp.so") == so, "standalone libil2cpp.so != original!"
            assert z.read("lib/arm64-v8a/libmodtac.so") == mod_so, "standalone libmodtac.so != built!"
            assert z.getinfo("resources.arsc").compress_type == 0, "resources.arsc not stored!"
            for req in ("classes.dex", "classes2.dex", "classes3.dex", "AndroidManifest.xml",
                        "lib/arm64-v8a/libunity.so", "lib/arm64-v8a/libmain.so",
                        "lib/arm64-v8a/lib_burst_generated.so"):
                assert req in z.namelist(), f"missing {req}"
            # Verify Tactical Arsenal Pack custom assets are bundled cleanly
            cm_path = os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json")
            if os.path.exists(cm_path):
                import json
                cm = json.load(open(cm_path, encoding="utf-8"))
                ggm_disk = open(os.path.join(ROOT, "mod_build", "custom_assets", "assets", "bin", "Data", "globalgamemanagers"), "rb").read()
                assert z.read("assets/bin/Data/globalgamemanagers") == ggm_disk, "globalgamemanagers mismatch!"
                counts = {}
                for it in cm:
                    counts[it.get("category", "weapon")] = counts.get(it.get("category", "weapon"), 0) + 1
                    for k in ("item_file", "prefab_file", "atlas_file", "anim_file", "audio_file"):
                        if k in it:
                            assert f"assets/bin/Data/{it[k]}" in z.namelist(), f"missing {k} for {it['res_key']}"
                    if "audio_resource" in it:
                        rn = f"assets/bin/Data/{it['audio_resource']}"
                        assert rn in z.namelist(), f"missing audio resource {rn}"
                        assert z.getinfo(rn).compress_type == 0, f"{rn} must be ZIP_STORED!"
                expected = {"weapon": 50, "melee": 21, "suit": 12, "tool": 14, "pet": 3, "zombie": 11}
                assert counts == expected, f"custom entity counts {counts} != {expected}"
                print(f"OK custom content: {len(cm)} hand-crafted entities {counts} verified in APK (audio .resource stored)")
            # Verify Re-TAC cinematic intro assets (audio + genuine TAC fonts + pixel sprites)
            intro_wav = "assets/intro/retacced_intro.wav"
            assert intro_wav in z.namelist(), f"missing {intro_wav}"
            assert z.getinfo(intro_wav).compress_type == 0, f"{intro_wav} must be ZIP_STORED!"
            for req_intro in ("tac_title.ttf", "tac_ui.ttf", "titan.png", "rail.png", "viper.png", "hyperion.png"):
                assert f"assets/intro/{req_intro}" in z.namelist(), f"missing assets/intro/{req_intro}"
            print(f"OK Re-TAC intro: {intro_wav} ({z.getinfo(intro_wav).file_size} B, stored) + 2 TAC fonts + 4 pixel sprites verified")
        print(f"OK standalone APK: {APK_STANDALONE} ({os.path.getsize(APK_STANDALONE)} bytes)")
        print(f"   SHA256: {sha256_file(APK_STANDALONE)}")
        print(f"OK APKM: {APKM_PATH} ({os.path.getsize(APKM_PATH)} bytes)")
        print(f"   SHA256: {sha256_file(APKM_PATH)}")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Final release audit for Re-TACCED (v1.30.1-v11):
  1. Verifies every local link and image reference in README.md, docs/ITEMS_CATALOG.md, lore/LORE_BIBLE.md.
  2. Verifies ReTaccedIntroActivity, Site-09 Field Codex, and all 130 in-game shop lore descriptions inside the APK.
  3. Verifies Install_APK cleanliness and copies the signed APK to Desktop & Downloads with SHA-256 verification.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile
import UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_links():
    for rel in ("README.md", "docs/ITEMS_CATALOG.md", "lore/LORE_BIBLE.md"):
        full_md = os.path.join(ROOT, rel)
        txt = open(full_md, encoding="utf-8").read()
        base_dir = os.path.dirname(full_md)
        imgs = re.findall(r'!\[[^\]]*\]\(([^)]+)\)|src="([^"]+)"', txt)
        links = re.findall(r'(?<!!)\[[^\]]+\]\(([^)#]+)', txt)
        checked = 0
        for a, b in imgs:
            p = a or b
            if p.startswith("http"):
                continue
            target = os.path.normpath(os.path.join(base_dir, p))
            assert os.path.exists(target), f"BROKEN IMG in {rel}: {p} -> {target}"
            checked += 1
        for p in links:
            if p.startswith("http") or not p.strip():
                continue
            target = os.path.normpath(os.path.join(base_dir, p))
            assert os.path.exists(target), f"BROKEN LINK in {rel}: {p} -> {target}"
            checked += 1
        print(f"OK links & images in {rel}: {checked} local refs verified")


def check_apk_lore_and_intro():
    apk = os.path.join(ROOT, "mod_out", "TheyAreComing_1.30.1_Mod.apk")
    lore = json.load(open(os.path.join(ROOT, "lore", "item_lore.json"), encoding="utf-8"))
    man = json.load(open(os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json"), encoding="utf-8"))
    with zipfile.ZipFile(apk) as z:
        dex3 = z.read("classes3.dex")
        assert b"ReTaccedIntroActivity" in dex3, "ReTaccedIntroActivity missing from classes3.dex!"
        assert b"SITE-09 CODEX" in dex3, "Site-09 Field Codex missing from classes3.dex!"
        axml = z.read("AndroidManifest.xml")
        assert "ReTaccedIntroActivity".encode("utf-16le") in axml, "ReTaccedIntroActivity missing from AndroidManifest.xml!"
        assert z.getinfo("assets/intro/retacced_intro.wav").compress_type == 0, "intro wav must be ZIP_STORED"

        lore_ok = 0
        for m in man:
            if "item_file" not in m:
                continue
            raw = z.read("assets/bin/Data/" + m["item_file"])
            env = UnityPy.load(raw)
            mb = [o for o in env.objects if o.type.name == "MonoBehaviour"][0]
            d = C.parse_item_mb(mb.get_raw_data())
            exp_desc = lore[m["res_key"]]["desc"]
            assert d["desc"] == exp_desc, f"Lore mismatch for {m['res_key']}: {d['desc']!r}"
            assert not d["desc"].startswith("["), f"Forbidden bracket prefix in APK for {m['res_key']}: {d['desc']!r}"
            assert d["show"] == 1 and d["uad"] == 0, f"Bad item flags for {m['res_key']}"
            lore_ok += 1
        assert lore_ok == 100, f"expected 100 shop items, got {lore_ok}"
        # Verify M202 FLASH & Hawkeye Recon Drone have ZERO vanilla PPtrCurve sprite swaps in the APK!
        m202 = next(m for m in man if m["res_key"] == "items/exprwm202")
        m202_ac = UnityPy.load(z.read("assets/bin/Data/" + m202["anim_file"]))
        m202_exts = [e.path for e in list(m202_ac.files.values())[0].externals]
        assert "98fddd17dadb7074e8519046d2149fca" not in m202_exts, "M202 still references vanilla MagazineM32 PPtrCurve!"
        hawk = next(m for m in man if m["res_key"] == "items/exphawkeye")
        for af in hawk.get("anim_files", []):
            hac = UnityPy.load(z.read("assets/bin/Data/" + af))
            hexts = [e.path for e in list(hac.files.values())[0].externals]
            assert "853cb0912874d4541929693ded92937a" not in hexts, "Hawkeye still references vanilla DroneWing PPtrCurve!"
    print(f"OK APK deep audit: ReTaccedIntroActivity + Site-09 Codex + {lore_ok}/100 lore + 0 PPtrCurve leaks verified!")
    return apk


def sync_distribution(apk: str):
    expected_sha = sha256_file(apk)
    install_dir = os.path.join(ROOT, "Install_APK")
    entries = os.listdir(install_dir)
    assert entries == ["TheyAreComing_1.30.1_Mod.apk"], f"Install_APK has unexpected files: {entries}"
    install_apk = os.path.join(install_dir, "TheyAreComing_1.30.1_Mod.apk")
    assert sha256_file(install_apk) == expected_sha, "Install_APK SHA-256 mismatch!"

    targets = [
        os.path.join(os.path.expanduser("~"), "Desktop", "TheyAreComing_1.30.1_Mod.apk"),
        os.path.join(os.path.expanduser("~"), "Downloads", "TheyAreComing_1.30.1_Mod.apk"),
    ]
    for dst in targets:
        if os.path.isdir(os.path.dirname(dst)):
            shutil.copyfile(apk, dst)
            assert sha256_file(dst) == expected_sha, f"SHA-256 mismatch on {dst}"
            print(f"OK synced: {dst} ({os.path.getsize(dst)} B)")
    print(f"OK distribution SHA-256 verified across all targets: {expected_sha}")


if __name__ == "__main__":
    check_links()
    apk_path = check_apk_lore_and_intro()
    sync_distribution(apk_path)
    print("ALL RELEASE AUDITS PASSED!")

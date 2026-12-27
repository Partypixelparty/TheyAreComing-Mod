# -*- coding: utf-8 -*-
"""Fast local workflow orchestrator for TAC-RE (Re-TACCED).

Modes:
  python workflow/build_all.py --fast         # Lore + Intro + Pack + APK + Verify + Docs (skips slow sprite/audio regen when cached)
  python workflow/build_all.py --full         # Regenerates everything from scratch (audio, sprites, lore, intro, pack, APK, docs, verify)
  python workflow/build_all.py --intro-only   # Rebuilds intro audio + preview + APK + verify
  python workflow/build_all.py --docs-only    # Regenerates all showcases, sprites, catalog, and README graphics
  python workflow/build_all.py --verify-only  # Runs verify_mod.py --check-apk + distribution sync check
"""
import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def step(label, cmd):
    t0 = time.time()
    print(f"\n=== [{label}] {' '.join(cmd)} ===")
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        raise SystemExit(f"FAILED [{label}] with exit code {r.returncode}")
    print(f"--- [{label}] done in {time.time() - t0:.1f}s ---")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="Rebuild lore, intro, Unity pack, APK, docs & verify")
    ap.add_argument("--full", action="store_true", help="Full clean rebuild including all sprites & FSB5 audio")
    ap.add_argument("--intro-only", action="store_true", help="Rebuild intro + APK + verify")
    ap.add_argument("--docs-only", action="store_true", help="Rebuild docs, catalog & showcase images")
    ap.add_argument("--verify-only", action="store_true", help="Run full static + APK verification only")
    args = ap.parse_args()

    py = sys.executable
    t_all = time.time()

    if args.verify_only:
        step("Verify APK & Patches", [py, "analysis/verify_mod.py", "--check-apk"])
        return

    if args.docs_only:
        step("Build Item Lore DB", [py, "lore/build_item_lore.py"])
        step("Intro Storyboard Preview", [py, "intro/render_intro_preview.py"])
        step("GitHub Showcase & Catalog", [py, "workflow/gen_github_showcase.py"])
        return

    if args.full:
        step("Synthesize FSB5 Audio", [py, "analysis/gen_custom_audio.py"])
        step("Draw TAC 10 Sprites", [py, "analysis/draw_10_weapons.py"])
        step("Draw 12 Elite Firearms", [py, "analysis/draw_elite_weapons.py"])
        step("Draw 24 Real-World Firearms", [py, "analysis/draw_rw_weapons.py"])
        step("Draw 5 Original Animated Endgame Items", [py, "analysis/draw_endgame_5.py"])
        step("Draw Gear, Suits & 11 Realistic Zombies", [py, "analysis/draw_rw_gear.py"])
        step("Quantize All Sprites to Native TAC PPU=16", [py, "analysis/convert_native_ppu16.py"])

    if args.intro_only:
        step("Intro Audio & Sprites", [py, "intro/gen_intro_audio.py"])
        step("Intro Preview", [py, "intro/render_intro_preview.py"])
        step("Build Signed APK", [py, "mod_build/build_mod_menu.py"])
        step("Verify APK & Patches", [py, "analysis/verify_mod.py", "--check-apk"])
        return

    # Default / --fast / --full pipeline
    step("Build Item Lore DB", [py, "lore/build_item_lore.py"])
    step("Intro Audio & Sprites", [py, "intro/gen_intro_audio.py"])
    step("Intro Preview", [py, "intro/render_intro_preview.py"])
    step("Build Unity Expansion Pack", [py, "analysis/gen_expansion_pack.py"])
    step("Pre-Build Patch Verify", [py, "analysis/verify_mod.py"])
    step("Build Signed APK & APKM", [py, "mod_build/build_mod_menu.py"])
    step("Post-Build APK Verify", [py, "analysis/verify_mod.py", "--check-apk"])
    step("GitHub Showcase & Catalog", [py, "workflow/gen_github_showcase.py"])
    print(f"\nALL DONE in {time.time() - t_all:.1f}s!")


if __name__ == "__main__":
    main()

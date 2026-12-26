# Building from source

This repository contains only the mod source code, lore database, intro generator, asset generation scripts, and custom sprites/sounds. You need your own copy of *They Are Coming 1.30.1* (`arm64-v8a`) to produce an installable APK.

## Prerequisites

- Python 3.10+ with `UnityPy`, `Pillow`, `numpy`, `scipy`, and `pyfmodex` / `fmod_toolkit` (for full FSB5 audio regeneration)
- Java JDK (tested with JDK 21 and JDK 27)
- Android SDK (`build-tools` with `zipalign`, `apksigner`, `d8`, and a `platforms/android-*/android.jar`)
- Android NDK r27+ (`clang` for `aarch64-linux-android23`)
- `apktool` jar placed under `mod_build/tools/`
- Original game split APKs (`base.apk`, `split_config.arm64_v8a.apk`, `icon.png`, `info.json`, plus extracted `libil2cpp.so`) placed in `mod_build/orig/`
- Decompiled `base_dec/` folder under `mod_build/menu/` (created via `apktool d mod_build/orig/base.apk -o mod_build/menu/base_dec` with `ModMenuActivity`, `ReTaccedIntroActivity`, and `ModOverlayService` declared in `AndroidManifest.xml`)

### Environment variables

`mod_build/build_mod_menu.py` picks up standard environment variables automatically:

- `ANDROID_HOME` or `ANDROID_SDK_ROOT`
- `JAVA_HOME`
- `ANDROID_NDK_HOME` or `ANDROID_NDK_ROOT`
- `TAC_KEYSTORE`, `TAC_KEYSTORE_PASS`, `TAC_KEY_ALIAS` (optional; defaults to `mod_build/tac_mod.keystore`)

## Fast one-command build

Run from the repository root using the local workflow runner:

```powershell
# Fast rebuild (uses cached FSB5 audio & expansion sprites; rebuilds lore, intro, Unity pack, APK, docs & verify)
python workflow\build_all.py --fast

# Full clean rebuild from scratch (regenerates all 66 FSB5 audio clips & 2x HD sprites too)
python workflow\build_all.py --full

# Final release & link audit (checks APK lore descriptions, intro assets, and syncs Install_APK/Desktop/Downloads)
python workflow\audit_release.py
```

The signed standalone APK is written to `mod_out/TheyAreComing_1.30.1_Mod.apk` (with a verified single-APK copy in `Install_APK/`). `verify_mod.py --check-apk` checks every original instruction word, ELF 16 KB alignment, `libil2cpp.so` integrity, all 143 custom assets, uncompressed `.resource` audio storage, and the `Re-TACCED` intro assets.

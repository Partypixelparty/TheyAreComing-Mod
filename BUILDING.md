# Building from source

This repository contains only the mod source code, asset generation scripts and custom sprites/sounds. You need your own copy of *They Are Coming 1.30.1* (`arm64-v8a`) to produce an installable APK.

## Prerequisites

- Python 3.10+ with `UnityPy`, `Pillow`, `numpy` and `scipy`
- Java JDK (tested with JDK 21 and JDK 27)
- Android SDK (`build-tools` with `zipalign`, `apksigner`, `d8`, and a `platforms/android-*/android.jar`)
- Android NDK r27+ (`clang` for `aarch64-linux-android23`)
- `apktool` jar placed under `mod_build/tools/`
- Original game split APKs (`base.apk`, `split_config.arm64_v8a.apk`, `icon.png`, `info.json`, plus extracted `libil2cpp.so`) placed in `mod_build/orig/`
- Decompiled `base_dec/` folder under `mod_build/menu/` (created via `apktool d mod_build/orig/base.apk -o mod_build/menu/base_dec` with `ModApp` wired in `AndroidManifest.xml`)

### Environment variables

`mod_build/build_mod_menu.py` picks up standard environment variables automatically:

- `ANDROID_HOME` or `ANDROID_SDK_ROOT`
- `JAVA_HOME`
- `ANDROID_NDK_HOME` or `ANDROID_NDK_ROOT`
- `TAC_KEYSTORE`, `TAC_KEYSTORE_PASS`, `TAC_KEY_ALIAS` (optional; defaults to `mod_build/tac_mod.keystore`)

## Build steps

Run from the repository root:

```powershell
python analysis\gen_custom_audio.py
python analysis\draw_custom_sprites.py
python analysis\draw_10_weapons.py
python analysis\draw_expansion_sprites.py
python analysis\gen_expansion_pack.py
python analysis\verify_mod.py
python mod_build\build_mod_menu.py
python analysis\verify_mod.py --check-apk
```

The signed standalone APK is written to `mod_out/TheyAreComing_1.30.1_Mod.apk` (with a copy in `Install_APK/`). `verify_mod.py --check-apk` checks every original instruction word, ELF 16 KB alignment, `libil2cpp.so` integrity, all 143 custom assets and uncompressed storage for `.resource` audio files.

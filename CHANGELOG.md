# Changelog

## v1.30.1-v10

- Added 133 new non-energy expansion entities on top of the 10 Tactical Arsenal Pack weapons (143 total: 65 weapons, 23 melee, 14 suits, 20 tools without walls or turrets, 8 pets/support, 13 zombies including the Overlord Dreadnought boss).
- Expanded synthesized FMOD-verified FSB5 weapon audio pool to 25 clips.
- Multi-atlas 2x sprite packer handles overlapping vanilla sprite rects without collisions.
- Fixed `noarmorback` restore-on-disable and `g_state.placecount` tracking in `libmodtac.so`.
- Set Ad-Free enabled by default.
- Made build script toolchain and keystore paths configurable via environment variables.

## v1.30.1-v9

- Added 10 custom Tactical Arsenal Pack weapons with 2x pixel art, custom shells, per-weapon `AnimatorController` fixes (full-magazine firing and reloads) and custom FSB5 audio.
- Removed experimental custom walls and turrets.

## v1.30.1-v1..v8

- Built the runtime ARM64 patch engine (`libmodtac.so`, 68 patches, 37 toggles) and Android floating overlay menu (`ModOverlayService`), keeping `libil2cpp.so` unmodified on disk.

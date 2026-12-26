# Changelog

## v1.30.1-v12 — Re-TACCED: Elite Edition (True TAC-10 Craftsmanship + Off-World Lore)

- **Curated 48-Entity Elite Roster (Zero Filler / Zero Lazy Recolors):** Replaced the bloated procedural 133-item multiplier expansion with a razor-sharp, visually-verified **48-entity roster** built strictly to the **TAC-10 benchmark** (10 TAC Vault Prototypes + 12 Hand-Pixelled Elite Firearms + 8 Elite Melee + 6 Elite Combat Suits + 6 Tactical Tools + 3 Pets/Support + 3 Iconic Sector-07 Threats & Overlord Dreadnought).
- **Hand-Pixelled Art, Custom Casings & Absolute Stats:** Every single one of the 12 new elite firearms (`analysis/draw_elite_weapons.py`) is hand-pixelled row-by-row with custom magazines, custom 2x HD ejected bullet casings (`BulletShell`), 3-channel muzzle/glow/shell FX, dedicated `AnimatorController`s, and from-scratch hand-tuned **absolute stats** (no percentage multipliers). All melee, suits, tools, pets (including sable German Shepherd K9 *Rex*, *Hawkeye Recon Drone*, *Site-09 Auto-Mortar*), and zombies (*Shield Husk*, *Sump Trooper*, Anomaly-00-veined *Overlord Dreadnought*) are individually hand-crafted and visually audited.
- **Mysterious Off-World Origin (`Anomaly-00`):** Rewrote `lore/LORE_BIBLE.md`, all 48 entity lore entries, the Site-09 Field Codex, and the animated `Re-TACCED` intro around **Anomaly-00** — a blackened off-world meteorite shard sealed inside Dr. Reedham's locked St. Jude Orphanage basement (Vault Site-09) that triggered the non-terrestrial pathogen and powered the TAC Vault prototypes.

## v1.30.1-v11 — Re-TACCED (World Lore, Cinematic Intro & Showcase)

- **Project RE-TACCED World Lore:** Authored a complete in-universe backstory (`lore/LORE_BIBLE.md` + `lore/item_lore.json`) tying Dr. Reedham's basement Vault Site-09, Convoy RE-TACCED's 10 biometric drop-pods (including the *Helios-50 Railgun* and *Hyperion-X Pulse*), four supply factions (*TAC Vault*, *Ironwood Militia*, *Precinct-9 & Foundry*, *Nightwatch Ops*), and Sector-07's infected evolution (*Overlord Dreadnought*) into all 143 entities.
- **In-Game Lore Integration:** Updated all 130 custom shop item descriptions directly inside the Unity `Item` assets and added an interactive **Site-09 Field Codex** (`Lore` button) inside the floating mod menu.
- **Animated `Re-TACCED` Cinematic Intro:** Added `ReTaccedIntroActivity` — a hardware-accelerated 60 FPS native Android Canvas intro with custom synthesized stereo PCM soundtrack (`assets/intro/retacced_intro.wav`), animated radar uplink, actual 2x HD pixel-art weapon fly-by, cyan railgun charge, glitch logo slam, instant tap-to-skip, Settings toggle, and in-game Replay button. Runs completely isolated before `UnityPlayerActivity` so Unity stability and FMOD are untouched.
- **100% Independent 2x HD Visuals & Audio:** Multi-atlas packer across Weapon, Tools, PlayerBody, and DogClaf atlases, fixed equip naming invariants (`go_name.lower() == res_suffix`), fixed suit `kick` field typing, and expanded FMOD-verified FSB5 audio pool to 66 clips.
- **Optimized Local Workflow & GitHub Showcase:** Added `workflow/build_all.py` and `workflow/gen_github_showcase.py`, exported all 143 individual item/enemy sprites (`docs/images/sprites/`), added `docs/images/zombies_showcase.png`, `docs/images/intro_preview.png`, and `docs/ITEMS_CATALOG.md`, and refreshed `README.md`.

## v1.30.1-v10

- Added 133 new expansion entities on top of the 10 Tactical Arsenal Pack weapons (143 total: 65 weapons, 23 melee, 14 suits, 20 tools without walls or turrets, 8 pets/support, 13 zombies including the Overlord Dreadnought boss).
- Multi-atlas 2x sprite packer handles overlapping vanilla sprite rects without collisions.
- Fixed `noarmorback` restore-on-disable and `g_state.placecount` tracking in `libmodtac.so`.
- Set Ad-Free enabled by default.
- Made build script toolchain and keystore paths configurable via environment variables.

## v1.30.1-v9

- Added 10 custom Tactical Arsenal Pack weapons with 2x pixel art, custom shells, per-weapon `AnimatorController` fixes (full-magazine firing and reloads) and custom FSB5 audio.
- Removed experimental custom walls and turrets.

## v1.30.1-v1..v8

- Built the runtime ARM64 patch engine (`libmodtac.so`, 68 patches, 37 toggles) and Android floating overlay menu (`ModOverlayService`), keeping `libil2cpp.so` unmodified on disk.

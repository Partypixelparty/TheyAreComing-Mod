# Changelog

## v1.30.1-v16 — True Runtime ARM64/C Custom Weapon Mechanics & Zero `PPtrCurve` Leaks

- **Fixed `M202 FLASH` & `Hawkeye Recon Drone` Vanilla Sprite Reverts (`PPtrCurve` Leaks):**
  - Replaced vanilla `MagazineM32` (`98fddd17`, which had a `PPtrCurve` overwriting `M202 FLASH` with vanilla M32 sprites after 1 reload) with a custom-keyframed `ReloadM202Flash` clip (`0 PPtrCurves`, `0` vanilla atlas refs).
  - Replaced vanilla `DroneWing` (`853cb091`, which swapped Hawkeye's spinning rotor back to vanilla `6cef6c6e`) with a custom `HawkeyeWingSpin` scale-oscillation clip.
  - Added **4 bespoke custom reload `AnimationClip`s** (`ReloadHydra`, `ReloadValkyrie`, `ReloadRagnarok`, `ReloadAetherion` — 13 custom-keyframed clips total) plus a hard CI/APK `PPtrCurve` leak assertion in `gen_expansion_pack.py` and `audit_release.py`.
- **True Custom Non-Vanilla Weapon Mechanics in C/ARM64 (`libmodtac.so`):** Added 3 Capstone-verified runtime ARM64 C-hook trampolines (`0x02439740..0x024397C4` on `CampaignGame::FixedUpdate`, `Zombie::OnHit`, and `MeleeWeapon::OnTriggerEnter2D`, keeping all 68 mod-menu patches & `libil2cpp.so` on disk 100% intact):
  - **Hydra-800 Rotary Cannon:** Live dynamic RPM spin-up (`1,400 → 3,400 RPM` while holding fire, smooth spin-down on release) + Tungsten Armor Shred (`DropItem()` every 3rd hit).
  - **Valkyrie Arc-Bow:** EMP Chain-Arc Lightning jumping to 3 additional zombies (`65%` bonus damage + `2.2s` stun).
  - **Ragnarok Siege Launcher:** 6-target Thermobaric Overpressure Wave (armor strip + `140` blast damage + `1.8s` stun + 4s burn DoT).
  - **Aetherion Singularity Cannon:** Sustained beam overcharge (`38 → 62 DMG`), Singularity Stasis (`1.8s` root + slow), and 5-hit Void Collapse AoE (`85 DMG` + `2.0s` stun across 4 zombies).
  - **Eclipse Void-Blade:** Void Siphon (`+18` suit armor lifesteal per cleave) + Crimson Void Shockwave hitting & stunning 2 zombies behind the target.
  - **M202 FLASH:** True Incendiary Napalm Burn DoT (`4s` burn across 4 clustered targets).
  - **Helios-50 Railgun & Hyperion-X Pulse:** Electromagnetic armor strip + `1.0s` EMP stagger (`Helios-50`), and Anomaly-00 Cryo-Slow (`Hyperion-X`).

## v1.30.1-v15 — Native TAC `PPU=16` Pixel Density & Matte Palette Unification (Zero Mixels)

- **100% Native Pixel-Density Unification (`453/453` Sprites):** Converted all remaining 2x HD sprites across the entire 111-entity roster (`27` TAC Vault + `403` Elite/Real-World/Melee/Suit/Tool/Pet/Zombie sprites, alongside the `23` already-native Endgame sprites) onto the exact native *They Are Coming* `PPU=16` texel grid (`analysis/convert_native_ppu16.py`) with binary alpha and contrast-preserving detail selection — completely eliminating mixels between modded items, player hands, and vanilla assets.
- **Authentic Matte Mil-Spec Color Grading:** Matched every weapon, melee tool, suit, companion, and zombie to the darker, moodier matte steel/wood/olive luminance profile of vanilla `base.apk` while preserving crisp optic sights, metallic blade bevels, and TAC Vault / Anomaly-00 energy cores.
- **Full Visual Audit & Fresh Showcase:** Re-exported all 111 individual sprites, regenerated all showcase graphics & `README.md`, rebuilt and deep-audited the signed APK (`111` entities, `100/100` clean lore, `68/68` patches).

## v1.30.1-v14 — 5 Original Custom-Animated Endgame Items (Native TAC Pixel Density)

- **5 Completely Original, Custom-Animated Endgame Items (111 Total Entities):** Hand-pixelled from scratch at **true native `PPU=16` pixel density** (zero mixels vs. vanilla game world, matte dark *They Are Coming* palette) with **7 bespoke keyframed Unity `AnimationClip`s (`m_DenseClip`)** and never-before-used engine archetypes:
  1. **Hydra-800 Rotary Cannon** (`minigun`, Day 25, `$32,000`): 6-barrel heat-blued rotary gatling cannon (`2,600 RPM`, `240` cap) with custom animated reciprocating drive & idle engine thrum (`HydraIdle`).
  2. **Valkyrie Arc-Bow** (`bow3`, Day 28, `$39,500`): Matte-obsidian & bronze electromagnetic warbow firing piercing tungsten-plasma lances (non-explosive) with custom flexing magnetic limb animation (`ValkyrieIdle`).
  3. **Ragnarok Siege Launcher** (`rpg7`, Day 30, `$44,000`): Shoulder-fired tandem thermobaric boss-killer (`950 DMG`) with custom weighted shoulder-heft sway & optic bob (`RagnarokIdle`).
  4. **Aetherion Singularity Cannon** (`pir4`, Day 32, `$48,000`): 8-part modular Anomaly-00 particle beam cannon with 4-stage overload discharge and custom counter-phase oscillating magnetic containment rings (`AetherionIdle`).
  5. **Eclipse Void-Blade** (`lightsaber`, Day 34, `$46,000`): Asymmetrical meteorite-alloy energy warblade (`72 DMG`, `1.35` reach, crimson-violet `Glow` & `Point Light`) with **3 bespoke melee `AnimationClip`s** (`EclipseIdle` w/ pulsing aura, `EclipseChange` whip-draw flourish, `EclipseAttack` overhead wind-up → brutal lunge cleave → crisp recovery).

## v1.30.1-v13 — Re-TAC: Real-World Expansion, 11 Realistic Zombies & Short Cinematic Intro

- **+50 Brand-New Hand-Pixelled Real-World Items (106 Total Entities):** Hand-crafted from scratch at 2x HD (zero copied vanilla sprites) to match the borderless mil-spec look of *They Are Coming*:
  - **24 New Real-World Firearms:** *Colt Python .357, Beretta M9A3, USP .45 Tactical, Skorpion vz. 61, MP7A1, UMP-45, PPSh-41, SKS Carbine, Lee-Enfield No.4, Winchester 1894, G36C, FN FAL, FAMAS F1, AS VAL, M14 EBR, SPAS-12, Ithaca 37 Trench, Winchester 1887, Saiga-12K Tactical, RPD Machine Gun, MG3, SVD Dragunov, CheyTac M200*, and *M202 FLASH* — each with custom magazines, custom ejected casings, 3-channel FX, and hand-tuned absolute stats.
  - **12 New Real-World Melee Weapons:** *Ka-Bar USMC, Aluminum Bat, Fireman's Halligan, Combat E-Tool, Kukri Machete, Bolt Cutters, Fire Axe, Ice Axe, Trench Mace, Sledgehammer, Shirasaya Katana*, and *Naginata*.
  - **6 New Real-World Combat Suits:** *Firefighter Turnout Gear, Ghillie Sniper Suit, Paramedic Trauma Rig, GIGN Tactical Suit, Altyn Heavy Armor*, and *Bomb Disposal EOD-9*.
  - **8 New Real-World Tactical Tools:** *MRE Ration Pack, Barbed Wire Roll, Road Flare, M67 Frag Grenade, M84 Stun Grenade, Tactical Walkie-Talkie, M18A1 Claymore*, and *C4 Satchel Charge*.
- **11 Realistic, Gritty, Lore-Integrated Zombies:** Replaced the previous neon-striped zombies with 11 grounded, weathered infected archetypes matching vanilla *They Are Coming* — *Highway Walker, Infected Paramedic, Quarantine Sprinter, Outbreak Biker, Foundry Fireman, Feral K9 Hound, SWAT Breacher, Perimeter Trooper, Riot Shield Officer, CBRN Spitter*, and a rebuilt, battle-scarred **Overlord Dreadnought** apex boss (zero neon blocks).
- **Texture Polish Pass & Clean Naming:** Polished existing combat suits, *Rex* (German Shepherd K9 fur/harness), *Ural-74M*, *M2 Incinerator*, *Kestrel-9*, *Obsidian Resonance Blade*, and *Thermite Breach Charge*. Stripped all `[Faction]` / `[Sector]` / `[Pod]` prefix tags from every item name and description across the entire game.
- **Short Pure-Cinematic `Re-TAC` Intro (5.6s):** Rewrote `ReTaccedIntroActivity` into a sleek 5.6-second `320×180` widescreen pixel-art cutscene using the game's authentic `Graph-35-pix` font, focusing solely on the stark blood-red **`Re-TAC`** title reveal with rifle flash, bouncing brass casing, pixel smoke, and shuffling silhouettes.
- **Rebuilt GitHub Showcase & Full Visual QA:** Visually audited every single sprite sheet and rebuilt `README.md`, `docs/ITEMS_CATALOG.md`, `lore/LORE_BIBLE.md`, and all showcase graphics for all 106 entities.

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

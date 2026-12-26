![They Are Coming: Re-TACCED Banner](docs/images/banner.png)

<p align="center">
  <strong>They Are Coming: Re-TACCED (Elite Edition)</strong> — A handcrafted content expansion, runtime mod menu, off-world lore overhaul, and 60 FPS animated startup cinematic for <strong>They Are Coming: Zombie Defense 1.30.1</strong> (Android <code>arm64-v8a</code>).
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1.30.1--v12-36C98B?style=flat-square" alt="Version">
  <img src="https://img.shields.io/badge/Platform-Android%20arm64--v8a-203B52?style=flat-square" alt="Platform">
  <img src="https://img.shields.io/badge/Curated%20Elite-+48%20Handcrafted-EC8434?style=flat-square" alt="Curated Entities">
  <img src="https://img.shields.io/badge/Runtime%20Patches-68%20ARM64-6EA0F0?style=flat-square" alt="Patches">
  <img src="https://img.shields.io/badge/Custom%20Audio-66%20FSB5%20%2B%20Intro-B482F0?style=flat-square" alt="Audio">
  <img src="https://img.shields.io/badge/License-GPL--3.0-F0B050?style=flat-square" alt="License">
</p>

---

## Table of Contents

- [Download & Install](#download--install)
- [Cinematic Startup Intro (`Re-TAC`)](#cinematic-startup-intro-re-tac)
- [World Lore: Project RE-TACCED (Origin: Unknown)](#world-lore-project-re-tacced-origin-unknown)
- [Mod Menu & Site-09 Field Codex](#mod-menu--site-09-field-codex)
- [Curated Elite Roster (+48 Handcrafted Entities)](#curated-elite-roster-48-handcrafted-entities)
  - [Full Item & Enemy Showcase (All 48 with Final Sprites, Stats & Lore)](#full-item--enemy-showcase)
- [How It Works](#how-it-works)
- [Note to OnHit Studio](#note-to-onhit-studio)
- [License](#license)

---

## Download & Install

Grab the pre-built, directly installable APK from the [latest GitHub release](https://github.com/Partypixelparty/TheyAreComing-Mod/releases/latest) (`TheyAreComing_1.30.1_Mod.apk`).

1. Uninstall the Play Store version first if it is already installed (this APK uses a different signing key).
2. Open `TheyAreComing_1.30.1_Mod.apk` on your Android device (Android 6.0+, `arm64-v8a`). Allow installs from unknown sources if prompted.
3. Launch the game and grant **"Display over other apps"** so the floating **RE-TACCED MOD** button appears.

---

## Cinematic Startup Intro (`Re-TAC`)

![Re-TAC Authentic Pixel-Art Intro Storyboard](docs/images/intro_preview.png)

Launching the game plays an **11.2-second authentic *They Are Coming* pixel-art cinematic** rendered on a crisp `320×180` virtual pixel framebuffer using the game's actual pixel fonts (`Graph-35-pix` & `DisposableDroidBB`) and a custom stereo soundtrack (`retacced_intro.wav`):

1. **Bullet-Fired Entrance:** A heavy rifle fires from off-screen left with a blocky TAC muzzle flash, smoke plume, and spinning brass shell bouncing on the asphalt — launching **`Partypixelparty`** flying in with **`Made By`** stamped cleanly above.
2. **Physics Shatter:** After a slow, weighty hold over the dusk street, fracture cracks spiderweb across the lettering before it shatters into ~200 real physics pixel chunks that tumble and bounce across the road.
3. **Anomaly-00 & `Re-TAC` Reveal:** A pale violet-cyan meteorite streaks down behind the distant St. Jude Orphanage silhouette as shadowy pixel zombies begin shuffling in — flanking weapon silhouettes lock in and the iconic blood-red, black-outlined **`Re-TAC`** logo slams in letter-by-letter with pixel blood drips.

- **100% Unity-safe:** Runs in its own isolated Android Activity (`ReTaccedIntroActivity`) *before* `UnityPlayerActivity` initializes, releasing its `AudioTrack` cleanly before FMOD starts.
- **Instant tap-to-skip & Replayable:** Tap anywhere (or press Back) to skip, toggle in **Settings**, or replay anytime from the **Lore** Codex panel.

---

## World Lore: Project RE-TACCED (Origin: Unknown)

> Read the complete archive in **[lore/LORE_BIBLE.md](lore/LORE_BIBLE.md)** or directly in-game via the **Lore** button inside the mod menu.

Neither the pathogen nor the energy powering Dr. Reedham's experimental arsenal came from Earth.

Years before Day 1, a cold, blackened meteorite — designated **Anomaly-00** — fell north of Sector-07. No ships, no invasion: just a dead, faintly humming stone veined with pale violet-cyan filaments. **Dr. Reedham** quietly sealed it inside the locked cellar beneath the abandoned **St. Jude Orphanage** (**Vault Site-09**). When its containment glass cracked, dormant non-terrestrial spores embedded in the rock triggered the outbreak — while its unstable energy fueled Reedham's basement cloning lab and ten classified weapon prototypes.

During Week 1, **Convoy RE-TACCED** (*Recovered Tactical Arsenal & Containment Cache — Emergency Directive*) tried to evacuate those **10 sealed biometric drop-pods** down Highway 9. The convoy collapsed when a live shard ruptured inside the lead armored truck, fusing **Commander Vance** inside his crimson juggernaut rig into the **Overlord Dreadnought**.

- **Why experimental & energy weapons exist:** Every morning you hold the barricade, the orphanage relay decrypts another drop-pod along Highway 9 (Days 5–16). The **Helios-50 Railgun** (Pod #04) taps a stabilized Anomaly-00 capacitor cell to punch straight through armored Riot Husks; the **Hyperion-X Pulse** (Pod #10) channels raw violet discharge from the stone's core with no earthly brass required.
- **Four Supply Lines:** Every item belongs to one of four cohesive factions — **TAC Vault**, **Ironwood Militia**, **Precinct-9 & Foundry**, and **Nightwatch Perimeter Ops** — each with integrated in-game shop lore.
- **Off-World Mutation:** The non-terrestrial strain adapts to its fallen hosts: the **Precinct-9 Shield Husk**, **Orphanage Sump Trooper**, and **Subject-00 (Overlord Dreadnought)** past Day 10.

---

## Mod Menu & Site-09 Field Codex

![RE-TACCED Mod Menu and Content Breakdown](docs/images/mod_menu_preview.png)

The floating overlay can be docked, resized, adjusted in opacity (`40%–100%`), or collapsed to a tiny dot. All toggles default to **OFF** except **Ad-Free** (ON by default), and settings persist across sessions.

- **Site-09 Field Codex (`Lore` button):** In-game declassified lore dossiers covering Anomaly-00, Convoy RE-TACCED, all 10 drop-pods, the 4 factions, Sector-07 threats, plus a one-tap **Replay Re-TACCED Intro** button.
- **Shop:** Gold Multiplier (`1x–10000x`), Free Shop, Unlimited Shop Purchases (non-weapons), Kill Gold (`16x`), All Items from Day 1, Bundle Purchases (`1–250`), Ad-Free, plus instant `+1k / +10k / +100k` Gold actions.
- **Combat:** God Mode, Infinite Ammo, One-Hit Kill, Rapid Fire (`3x`), Extra Damage (`2x–500x`), No Recoil / Shake, Auto Fire, No Weapon Cooldown, Auto Pistol, Instant Reload, Infinite Penetration, Infinite Range & Burst (`1–30`), Super Knockback & Melee.
- **Player:** Player Speed (`1x–10x`), Max Health & Strength, No Vomit Damage, Infinite Kick, Super Pets (Fast Eggs), Max Armor / No Backlash.
- **World:** Infinite Traps & Barriers, Zombie Speed (`0%–300%`), Zombie Freeze (`0x`), No Zombies, Custom Wave Size (`1–100`), More Time (`4x`), No Game Over, Insta Place, Super Turret & Max 999, Infinite Placement, 100% Recycle Refund, plus **Skip Day**, **Set Day (1–9999)**, and **Nuke Zombies**.

---

## Curated Elite Roster (+48 Handcrafted Entities)

Quality over bloat. Every single one of the **48 entities** is crafted to the **TAC-10 benchmark**: original row-by-row 2x HD borderless pixel art (visually audited), custom bullet casings & 3-channel muzzle/glow/shell FX on every firearm, dedicated per-weapon `AnimatorController`s, FMOD-verified FSB5 audio, and **from-scratch hand-tuned absolute stats** (zero lazy percentage multipliers, zero duplicate recolors, zero walls/turrets clutter).

| Category | Added | Craftsmanship Highlights |
| --- | ---: | --- |
| **TAC Vault Prototypes** | 10 | Biometric drop-pod signature weapons (Days 5–16) with custom casings & FX |
| **Sector-07 Elite Firearms** | 12 | Hand-pixelled sidearms, SMG, carbines, shotguns, GPMG, .50 BMG, flamer & carbon bow |
| **Elite Melee Weapons** | 8 | Prybar, sawback bowie, sledge, bearded axe, ripper saw, odachi, Anomaly-00 katana & halberd |
| **Elite Combat Suits** | 6 | Full 2x HD custom armored ragdolls with absolute armor, strength, speed, kick & vomit resistance |
| **Tactical Tools & Traps** | 6 | Steel caltrops, telemetry wristpad, bear trap, foundry floor saw, thermite & artillery flare |
| **Pets & Support** | 3 | Sable German Shepherd K9 **Rex**, **Hawkeye Recon Drone**, and **Site-09 Auto-Mortar** |
| **Iconic Infected & Boss** | 3 | **Precinct-9 Shield Husk**, **Orphanage Sump Trooper**, and **Overlord Dreadnought** (`1050 HP`) |
| **Custom Audio** | 66 + Intro | FMOD-verified FSB5 PCM16 SFX + stereo Re-TACCED cinematic soundtrack |

### Visual Showcases

#### All 22 Hand-Pixelled Weapons (10 TAC Vault + 12 Elite Firearms)
![All 22 handcrafted weapons](docs/images/weapons_showcase.png)

#### All 8 Elite Melee Weapons & 6 Tactical Tools
![All 8 elite melee weapons and 6 tools](docs/images/melee_tools_showcase.png)

#### All 6 Elite Combat Suits & 3 Pets / Support Units
![All 6 elite suits and 3 pets](docs/images/suits_pets_showcase.png)

#### All 3 Iconic Sector-07 Infected & Overlord Dreadnought Boss
![All 3 iconic Sector-07 zombies and Overlord Dreadnought](docs/images/zombies_showcase.png)

---

### Full Item & Enemy Showcase

Expand any category below to inspect **every single item's final sprite, faction, unlock day, cost, absolute stats, and in-game lore** — or browse the full standalone page in **[docs/ITEMS_CATALOG.md](docs/ITEMS_CATALOG.md)**.

<details open>
<summary><strong>TAC Vault Biometric Drop-Pods — 10 Prototype Weapons</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_tacvortex.png" alt="MK-9 Viper Carbine" height="36"> | **MK-9 Viper Carbine** | TAC Vault · Drop-Pod #06 | D9 | $2,600 | DMG **14.0** · CAP **30** · RPM **720.0** · PEN **220.0** | [TAC Pod #06] Site-09's suppressed OD carbine from the orphanage bunker. Emerald optic and 30-round AP mags built for quiet sweeps. |
| <img src="docs/images/sprites/items_tacbreach.png" alt="Riot-X12 Flak Cannon" height="36"> | **Riot-X12 Flak Cannon** | TAC Vault · Drop-Pod #01 | D5 | $1,950 | DMG **12.0** · CAP **8** · RPM **240.0** · PEN **140.0** | [TAC Pod #01] Vault containment breacher firing 4-gauge flak hulls. Built to stop cellar breaches before they reached the stairs. |
| <img src="docs/images/sprites/items_tacaegis.png" alt="Vulcan-7 SAW" height="36"> | **Vulcan-7 SAW** | TAC Vault · Drop-Pod #09 | D11 | $3,900 | DMG **8.5** · CAP **160** · RPM **940.0** · PEN **180.0** | [TAC Pod #09] Titanium suppression SAW unbolted from Site-09's blast gate. Feeds a 160-round amber tracer belt at 940 RPM. |
| <img src="docs/images/sprites/items_tacrail.png" alt="Helios-50 Railgun" height="36"> | **Helios-50 Railgun** | TAC Vault · Drop-Pod #04 // Anomaly-00 | D10 | $3,400 | DMG **32.0** · CAP **10** · RPM **195.0** · PEN **750.0** | [TAC Pod #04] Reedham's off-world capacitor railgun. Taps an Anomaly-00 shard to hurl tungsten slugs straight through Riot Husks. |
| <img src="docs/images/sprites/items_tacspectre.png" alt="Spectre-9K PDW" height="36"> | **Spectre-9K PDW** | TAC Vault · Drop-Pod #03 | D7 | $2,100 | DMG **7.0** · CAP **60** · RPM **1150.0** · PEN **130.0** | [TAC Pod #03] Linked to Operator SPECTER's perimeter squad. Whisper-suppressed 1150 RPM graphite PDW with arctic-teal top mag. |
| <img src="docs/images/sprites/items_tacwraith.png" alt="Wraith-44 Vector" height="36"> | **Wraith-44 Vector** | TAC Vault · Drop-Pod #02 | D6 | $2,250 | DMG **9.0** · CAP **45** · RPM **1280.0** · PEN **120.0** | [TAC Pod #02] Issued to Site-09 cellar guards beneath the orphanage. Counter-recoil desert SMG dumping 45 rounds in a blink. |
| <img src="docs/images/sprites/items_tactitan.png" alt="Titan-108 AMR" height="36"> | **Titan-108 AMR** | TAC Vault · Drop-Pod #07 | D16 | $4,800 | DMG **55.0** · CAP **12** · RPM **165.0** · PEN **950.0** | [TAC Pod #07] Pulled from Convoy RE-TACCED's overturned lead truck. The only ballistic cannon rated to crack Overlord armor. |
| <img src="docs/images/sprites/items_tacphantom.png" alt="Phantom-VSS Blackout" height="36"> | **Phantom-VSS Blackout** | TAC Vault · Drop-Pod #05 | D8 | $2,950 | DMG **18.0** · CAP **24** · RPM **520.0** · PEN **320.0** | [TAC Pod #05] Subsonic night-watch DMR from Reedham's vault. Silences mutated sump spitters before their shrieks draw a horde. |
| <img src="docs/images/sprites/items_tacnova.png" alt="Nova-12 Drum Auto" height="36"> | **Nova-12 Drum Auto** | TAC Vault · Drop-Pod #08 | D9 | $3,300 | DMG **10.0** · CAP **24** · RPM **340.0** · PEN **160.0** | [TAC Pod #08] Hazard-trimmed auto-shotgun built to clear flooded decontamination tunnels beneath the locked orphanage basement. |
| <img src="docs/images/sprites/items_tachyperion.png" alt="Hyperion-X Pulse" height="36"> | **Hyperion-X Pulse** | TAC Vault · Drop-Pod #10 // Anomaly-00 | D12 | $4,200 | DMG **19.0** · CAP **40** · RPM **680.0** · PEN **420.0** | [TAC Pod #10] Reverse-engineered from the meteorite core in Site-09. Fires unstable violet energy pulses—no earthly brass required. |

</details>

<details>
<summary><strong>Sector-07 Elite Firearms & Bow — 12 Hand-Pixelled Weapons</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expp9.png" alt="Kestrel-9 Tactical" height="36"> | **Kestrel-9 Tactical** | Precinct-9 · Tactical Sidearm | D1 | $550 | DMG **4.8** · CAP **19** · RPM **820.0** · PEN **35.0** | [Precinct-9] Compensated matte-graphite 9mm with amber RMR dot and tritium sights. Pulled from a locked patrol captain's safe. |
| <img src="docs/images/sprites/items_expsheriff.png" alt="Precinct-9 Breacher" height="36"> | **Precinct-9 Breacher** | Precinct-9 · Riot Cruiser | D2 | $900 | DMG **5.2** · CAP **6** · RPM **135.0** · PEN **45.0** | [Precinct-9] Navy-blued 12-gauge pump with perforated heatshield and crimson breacher shells. Held the south bridge on Night 1. |
| <img src="docs/images/sprites/items_expchicago.png" alt="Chicago Typewriter" height="36"> | **Chicago Typewriter** | Ironwood · History Hall Vault | D4 | $1,950 | DMG **5.2** · CAP **42** · RPM **810.0** · PEN **40.0** | [Ironwood] Blued finned-barrel submachine gun with rich walnut stock and 42-round feed. Liberated from the City Museum armory. |
| <img src="docs/images/sprites/items_expbasilisk.png" alt="Basilisk .50 AE" height="36"> | **Basilisk .50 AE** | Nightwatch · Officer Hand Cannon | D5 | $2,200 | DMG **12.5** · CAP **8** · RPM **390.0** · PEN **175.0** | [Nightwatch] Brushed-stainless .50 AE long-slide with ventilated barrel and crimson sight. Punches clean through armored skulls. |
| <img src="docs/images/sprites/items_expgoliath.png" alt="Goliath .500 Hunter" height="36"> | **Goliath .500 Hunter** | Ironwood · Backcountry Cache | D7 | $2,500 | DMG **16.0** · CAP **5** · RPM **260.0** · PEN **260.0** | [Ironwood] Ported .500 magnum hunter with rosewood grip and scoped rail. Built for grizzlies—now built to stop mutated brutes. |
| <img src="docs/images/sprites/items_expfalcon.png" alt="Falcon-C4 Operator" height="36"> | **Falcon-C4 Operator** | Nightwatch · Perimeter Carbine | D9 | $3,100 | DMG **7.2** · CAP **34** · RPM **810.0** · PEN **115.0** | [Nightwatch] Coyote-tan & charcoal M-LOK carbine with amber holo-sight and 34-round windowed mag. Highway 9 checkpoint workhorse. |
| <img src="docs/images/sprites/items_expmarauder.png" alt="Marauder M4 Combat" height="36"> | **Marauder M4 Combat** | Nightwatch · Convoy Breacher | D9 | $4,200 | DMG **6.4** · CAP **7** · RPM **210.0** · PEN **90.0** | [Nightwatch] Desert-FDE semi-auto combat 12-gauge with skeleton stock and micro red-dot. Rapid gas cycling shreds charging packs. |
| <img src="docs/images/sprites/items_expural.png" alt="Ural-74M Recon" height="36"> | **Ural-74M Recon** | Nightwatch · Recon Unit | D10 | $2,850 | DMG **8.8** · CAP **32** · RPM **660.0** · PEN **145.0** | [Nightwatch] Modernized steel rifle with plum polymer furniture, emerald side-optic, and curved bakelite mag. Runs filthy, hits hard. |
| <img src="docs/images/sprites/items_expironwall.png" alt="Ironwall-240 GPMG" height="36"> | **Ironwall-240 GPMG** | Nightwatch · Convoy Guntruck | D13 | $7,400 | DMG **9.2** · CAP **120** · RPM **800.0** · PEN **185.0** | [Nightwatch] Heavy sand-shrouded 120-round belt-fed GPMG dismounted from Convoy RE-TACCED's turret ring. Pure lane denial. |
| <img src="docs/images/sprites/items_expravenbow.png" alt="Raven Carbon Bow" height="36"> | **Raven Carbon Bow** | Nightwatch · Silent Recon | D18 | $14,500 | DMG **265.0** · CAP **1** · RPM **135.0** · PEN **420.0** | [Nightwatch] Matte-carbon compound bow with emerald cams and tungsten broadheads. Dead silent, piercing straight through armor. |
| <img src="docs/images/sprites/items_expironclad.png" alt="Ironclad .50 BMG" height="36"> | **Ironclad .50 BMG** | Foundry · Masterwork Forge | D22 | $31,000 | DMG **68.0** · CAP **10** · RPM **175.0** · PEN **1450.0** | [Foundry] Forged-steel .50 BMG anti-materiel rifle with shark-gill copper brake and cyan-glare optic. Built to drop juggernauts. |
| <img src="docs/images/sprites/items_expdragon.png" alt="Foundry Incinerator" height="36"> | **Foundry Incinerator** | Foundry · Containment Bay | D35 | $36,500 | DMG **5.4** · CAP **65** · RPM **560.0** · PEN **420.0** | [Foundry] Industrial crimson twin-tank incinerator built alongside Dr. Reedham's early flamers. Purges mutated swarms in seconds. |

</details>

<details>
<summary><strong>Elite Melee Weapons — 8 Items</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_exppryking.png" alt="Foundry Prybar" height="36"> | **Foundry Prybar** | Foundry · Rescue Engine | D1 | $420 | DMG **14.0** · RNG **0.55** · KB **68.0** | [Foundry] Crimson-forged steel wrecking bar pulled from a fire truck. Cracks barricaded supply crates and skulls alike. |
| <img src="docs/images/sprites/items_expbowie.png" alt="Sector-7 Bowie" height="36"> | **Sector-7 Bowie** | Ironwood · Highway Scout | D3 | $1,200 | DMG **25.0** · RNG **0.56** · KB **18.0** | [Ironwood] Sawback clip-point combat bowie with brass guard and stacked leather hilt. Fast, surgical backup steel. |
| <img src="docs/images/sprites/items_expforgemaul.png" alt="Anvil Sledge" height="36"> | **Anvil Sledge** | Foundry · Anvil Bay | D5 | $1,050 | DMG **21.0** · RNG **0.4** · KB **260.0** | [Foundry] Copper-collared steel sledgehammer from the smelter floor. Sends rushing walkers flying backward in heaps. |
| <img src="docs/images/sprites/items_expbearded.png" alt="Ironwood Bearded Axe" height="36"> | **Ironwood Bearded Axe** | Ironwood · Heritage Armory | D8 | $2,300 | DMG **27.0** · RNG **0.42** · KB **82.0** | [Ironwood] Hooked carbon-steel bearded axe on rawhide-wrapped ash. Hooks riot shields aside before delivering a fatal chop. |
| <img src="docs/images/sprites/items_expripper.png" alt="Hazard Ripper Saw" height="36"> | **Hazard Ripper Saw** | Foundry · Clearing Crew | D12 | $4,200 | DMG **38.0** · RNG **0.88** · KB **95.0** | [Foundry] Olive & hazard-orange two-stroke timber saw with extended toothed bar. Loud, messy, unstoppable in a tight lane. |
| <img src="docs/images/sprites/items_expodachi.png" alt="Crimson Odachi" height="36"> | **Crimson Odachi** | Nightwatch · Reedham's Study | D19 | $17,500 | DMG **48.0** · RNG **1.12** · KB **65.0** | [Nightwatch] Crimson-lacquered great katana kept beside Muramasa in Dr. Reedham's study. Sweeping reach, clean decapitations. |
| <img src="docs/images/sprites/items_expobsidian.png" alt="Obsidian Resonance Blade" height="36"> | **Obsidian Resonance Blade** | TAC Vault · Anomaly-00 Forge | D26 | $21,000 | DMG **56.0** · RNG **1.3** · KB **185.0** | [TAC Vault] Black carbon katana veined with pale violet Anomaly-00 filament. Hums softly whenever off-world infected step near. |
| <img src="docs/images/sprites/items_exphalberd.png" alt="Site-09 Halberd" height="36"> | **Site-09 Halberd** | Nightwatch · Vault Guard | D30 | $20,500 | DMG **42.0** · RNG **1.05** · KB **95.0** | [Nightwatch] Heavy reinforced poleaxe uniting spear tip, curved axe bit, and hook. Keeps armored infected well outside bite range. |

</details>

<details>
<summary><strong>Elite Combat Suits — 6 Items</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expscavenger.png" alt="Highway Scavenger Coat" height="36"> | **Highway Scavenger Coat** | Ironwood · Highway 9 Salvage | D1 | $380 | ARM **60.0** · STR **+0.5** · SPD **0.12** · V-RES **10%** | [Ironwood] Patched leather-and-canvas survivor coat stitched from Highway 9 wreckage. Nimble, light, shrugs off early bites. |
| <img src="docs/images/sprites/items_expprecinct.png" alt="Precinct-9 Riot Armor" height="36"> | **Precinct-9 Riot Armor** | Precinct-9 · Riot Platoon | D7 | $2,100 | ARM **475.0** · STR **+0.5** · SPD **-0.05** · V-RES **25%** | [Precinct-9] Navy ballistic riot armor with polycarbonate visor helmet and steel greaves. Standard defense against street mobs. |
| <img src="docs/images/sprites/items_expcbrn.png" alt="SPECTER CBRN Rig" height="36"> | **SPECTER CBRN Rig** | Nightwatch · SPECTER Unit | D10 | $3,200 | ARM **375.0** · STR **+0.5** · SPD **0.04** · V-RES **99%** | [Nightwatch] Sealed woodland hazmat & twin-canister mask modeled on Operator SPECTER's rig. Virtually immune to sump bile. |
| <img src="docs/images/sprites/items_exptitanexo.png" alt="Site-09 Exo Frame" height="36"> | **Site-09 Exo Frame** | TAC Vault · Anomaly-00 Powercell | D15 | $11,500 | ARM **620.0** · STR **+7.5** · SPD **0.05** · V-RES **30%** | [TAC Vault] Graphite hydraulic exosuit driven by a shielded Anomaly-00 micro-cell. Massive strength boost for heavy cannons. |
| <img src="docs/images/sprites/items_expnightwatch.png" alt="Nightwatch Ballistic Suit" height="36"> | **Nightwatch Ballistic Suit** | Nightwatch · Elite Garrison | D18 | $12,000 | ARM **820.0** · STR **+1.0** · SPD **-0.18** · V-RES **50%** | [Nightwatch] Blued titanium ballistic suit with emerald night-vision visor. Issued to Sector-07's perimeter veterans. |
| <img src="docs/images/sprites/items_expbastion.png" alt="Bastion EOD Juggernaut" height="36"> | **Bastion EOD Juggernaut** | TAC Vault · Convoy EOD | D28 | $21,500 | ARM **1520.0** · STR **+1.5** · SPD **-1.1** · V-RES **45%** | [TAC Vault] Desert-sand EOD juggernaut armor—the sister suit to the Overlord's cursed rig, safely scrubbed of off-world spores. |

</details>

<details>
<summary><strong>Tactical Tools & Traps — 6 Items</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expcaltrops.png" alt="Steel Caltrop Pouch" height="36"> | **Steel Caltrop Pouch** | Ironwood · Roadside Ambush | D1 | $260 | Power **1.20x** (vs `banana`) | [Ironwood] Canvas pouch of welded steel caltrops. Scatters across Highway 9 asphalt to trip rushing packs cold. |
| <img src="docs/images/sprites/items_expwristpad.png" alt="Site-09 Telemetry Pad" height="36"> | **Site-09 Telemetry Pad** | TAC Vault · Orphanage Relay | D3 | $1,200 | Power **1.00x** (vs `smartwatch`) | [TAC Vault] Rugged cyan-screen wrist terminal synced to the St. Jude Orphanage relay dish, displaying live wave telemetry. |
| <img src="docs/images/sprites/items_expjawtrap.png" alt="Serrated Bear Trap" height="36"> | **Serrated Bear Trap** | Ironwood · Timberline Cabin | D6 | $1,150 | Power **1.25x** (vs `animaltrap`) | [Ironwood] Heavy spring-steel bear trap with serrated clamping jaws. Locks armored walkers dead in their tracks. |
| <img src="docs/images/sprites/items_expbuzzsaw.png" alt="Foundry Floor Saw" height="36"> | **Foundry Floor Saw** | Foundry · Mill Trap | D9 | $3,500 | Power **1.22x** (vs `groundsaw`) | [Foundry] High-RPM steel mill disc bolted to hazard-orange guide rails. Slices through frontline hordes all night long. |
| <img src="docs/images/sprites/items_expthermite.png" alt="Thermite Breach Charge" height="36"> | **Thermite Breach Charge** | Foundry · Breach Locker | D13 | $1,500 | Power **1.35x** (vs `molotov`) | [Foundry] Copper-cased white-hot thermite charge built to cut rail steel—melts straight through armored zombie waves. |
| <img src="docs/images/sprites/items_expsmokeflare.png" alt="Artillery Signal Flare" height="36"> | **Artillery Signal Flare** | Nightwatch · Artillery Net | D14 | $3,100 | Power **1.25x** (vs `airsupport`) | [Nightwatch] Crimson signal flare tuned to the surviving coastal artillery net. Calls down a devastating barrage on demand. |

</details>

<details>
<summary><strong>Pets & Autonomous Support — 3 Companions</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_exprex.png" alt="Rex (Precinct-9 K9)" height="36"> | **Rex (Precinct-9 K9)** | Precinct-9 · K9 Kennel | D5 | $2,500 | Power **1.20x** (vs `pet1`) | [Precinct-9] Loyal sable German Shepherd K9 wearing his navy Precinct-9 collar. Fearless lunge keeps stragglers off the fence. |
| <img src="docs/images/sprites/items_exphawkeye.png" alt="Hawkeye Recon Drone" height="36"> | **Hawkeye Recon Drone** | TAC Vault · Convoy Overwatch | D20 | $25,500 | Power **1.22x** (vs `drone1`) | [TAC Vault] Steel-blue tactical quad-drone recovered from Convoy RE-TACCED. Tracks targets with cyan optics and crisp burst fire. |
| <img src="docs/images/sprites/items_explongbow.png" alt="Site-09 Auto-Mortar" height="36"> | **Site-09 Auto-Mortar** | TAC Vault · Bunker Battery | D34 | $39,500 | Power **1.20x** (vs `mortar`) | [TAC Vault] Olive heavy automated mortar unbolted from the orphanage roof. Faster shell cadence keeps late hordes pinned back. |

</details>

<details>
<summary><strong>Iconic Sector-07 Infected & Overlord Dreadnought — 3 Enemies</strong></summary>

| Sprite | Name | Origin | Day | Stats | Lore & Field Notes |
|:---:|---|---|:---:|---|---|
| <img src="docs/images/sprites/zombies_expshieldhusk.png" alt="Precinct-9 Shield Husk" height="36"> | **Precinct-9 Shield Husk** | Precinct-9 Riot Line | D12+ | HP **280.0** · DMG **48.0** · Gold **$95** · SPD **1.02** · Scale **1.00x** | Fallen riot officer fused behind a scarred teal ballistic shield. Shrugs off light gunfire—bring penetration or explosives. |
| <img src="docs/images/sprites/zombies_exptoxictrooper.png" alt="Orphanage Sump Trooper" height="36"> | **Orphanage Sump Trooper** | Orphanage Sump Containment | D16+ | HP **290.0** · DMG **52.0** · Gold **$105** · SPD **1.04** · Scale **1.00x** | Fallen CBRN trooper whose ruptured tanks vent glowing green-violet Anomaly-00 spore bile across your barricades. |
| <img src="docs/images/sprites/zombies_expoverlord.png" alt="Overlord Dreadnought" height="36"> | **Overlord Dreadnought** | Subject-00 // Anomaly-00 Breach | D10+ | HP **1050.0** · DMG **92.0** · Gold **$350** · SPD **0.86** · Scale **1.26x** | Commander Vance, fused to crimson Site-09 armor by a ruptured Anomaly-00 shard. Towering apex boss (1050 HP, $350 bounty). |

</details>

---

## How It Works

- **Original Binary Integrity:** The shipped `libil2cpp.so` is kept **byte-for-byte identical** to the original Play Store game. At startup, `ModApp` loads `libmodtac.so` (16 KB ELF page-aligned), verifies every original ARM64 word before writing, installs the 68 runtime patches and code caves (`0x2439400..0x2439738`), and polls `mod_config.txt` every 250 ms.
- **Asset & Lore Pipeline:** All 48 handcrafted entities, 2x HD multi-bucket sprite atlases, per-weapon `AnimatorController`s, FMOD-verified FSB5 `.resource` clips, Anomaly-00 lore (`lore/item_lore.json`), and the Re-TACCED intro audio (`intro/gen_intro_audio.py`) are built reproducibly via `workflow/build_all.py`.
- **Clean Repo Policy:** No copyrighted game binaries or original APKs are stored in this repository. See **[BUILDING.md](BUILDING.md)** to build the APK yourself from your own copy of the game.

---

## Note to OnHit Studio

Hey OnHit Studio, if anyone from the team ever stumbles across this repo: I got banned from your Discord server several years ago and honestly can't remember the reason anymore XD. If you feel like unbanning me, I'd love to hang out in the server again, and maybe we could even talk about working together as a dev on something.

---

## License

This project is licensed under the **GNU General Public License v3.0**. See [LICENSE](LICENSE) for the full text.

Developed and maintained by **Partypixelparty**.

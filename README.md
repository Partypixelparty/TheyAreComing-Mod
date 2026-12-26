![They Are Coming: Re-TACCED Banner](docs/images/banner.png)

<p align="center">
  <strong>They Are Coming: Re-TACCED</strong> — A full-scale content expansion, runtime mod menu, world-lore overhaul, and animated startup cinematic for <strong>They Are Coming: Zombie Defense 1.30.1</strong> (Android <code>arm64-v8a</code>).
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1.30.1--v11-36C98B?style=flat-square" alt="Version">
  <img src="https://img.shields.io/badge/Platform-Android%20arm64--v8a-203B52?style=flat-square" alt="Platform">
  <img src="https://img.shields.io/badge/New%20Entities-+143-EC8434?style=flat-square" alt="New Entities">
  <img src="https://img.shields.io/badge/Runtime%20Patches-68%20ARM64-6EA0F0?style=flat-square" alt="Patches">
  <img src="https://img.shields.io/badge/Custom%20Audio-66%20FSB5%20%2B%20Intro-B482F0?style=flat-square" alt="Audio">
  <img src="https://img.shields.io/badge/License-GPL--3.0-F0B050?style=flat-square" alt="License">
</p>

---

## Table of Contents

- [Download & Install](#download--install)
- [Cinematic Startup Intro (Re-TACCED)](#cinematic-startup-intro-re-tacced)
- [World Lore: Project RE-TACCED](#world-lore-project-re-tacced)
- [Mod Menu & Site-09 Field Codex](#mod-menu--site-09-field-codex)
- [Content Expansion (+143 Entities)](#content-expansion-143-entities)
  - [Full Item & Enemy Showcase (All 143 with Sprites, Stats & Lore)](#full-item--enemy-showcase)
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

## Cinematic Startup Intro (`Re-TACCED`)

![Re-TACCED Cinematic Intro Storyboard](docs/images/intro_preview.png)

Launching the game now plays a custom **60 FPS hardware-accelerated cinematic intro** with a **synthesized stereo soundtrack** (`retacced_intro.wav`), animated radar sweep, actual 2x HD pixel-art weapon fly-by, cyan railgun charge beam, and metallic **Re-TACCED** title slam.

- **100% Unity-safe:** Runs in its own isolated Android Activity (`ReTaccedIntroActivity`) *before* `UnityPlayerActivity` initializes, cleanly releasing its `AudioTrack` before FMOD starts.
- **Instant tap-to-skip:** Tap anywhere (or press Back) to jump straight into the game.
- **Toggleable & Replayable:** Toggle startup playback on/off in **Settings**, or rewatch it anytime from the in-game **Lore (Site-09 Codex)** panel.

---

## World Lore: Project RE-TACCED (Origin: Unknown)

> Read the complete archive in **[lore/LORE_BIBLE.md](lore/LORE_BIBLE.md)** or directly in-game via the **Lore** button inside the mod menu.

Neither the pathogen nor the energy powering Dr. Reedham's experimental arsenal came from Earth.

Years before Day 1, a cold, blackened meteorite — designated **Anomaly-00** — fell north of Sector-07. No ships, no invasion: just a dead, faintly humming stone veined with pale violet-cyan filaments. **Dr. Reedham** quietly sealed it inside the locked cellar beneath the abandoned **St. Jude Orphanage** (**Vault Site-09**). When its containment glass cracked, dormant non-terrestrial spores embedded in the rock triggered the outbreak — while its unstable energy fueled Reedham's basement cloning lab and ten classified weapon prototypes.

During Week 1, **Convoy RE-TACCED** (*Recovered Tactical Arsenal & Containment Cache — Emergency Directive*) tried to evacuate those **10 sealed biometric drop-pods** down Highway 9. The convoy collapsed when a live shard ruptured inside the lead armored truck, fusing **Commander Vance** inside his crimson juggernaut rig into the **Overlord Dreadnought**.

- **Why experimental & energy weapons exist:** Every morning you hold the barricade, the orphanage relay decrypts another drop-pod along Highway 9 (Days 5–16). The **Helios-50 Railgun** (Pod #04) taps a stabilized Anomaly-00 capacitor cell to punch straight through armored Riot Husks; the **Hyperion-X Pulse** (Pod #10) channels raw violet discharge from the stone's core with no earthly brass required.
- **Four Supply Lines:** Every item in the shop belongs to one of four grounded factions — **TAC Vault**, **Ironwood Militia**, **Precinct-9 & Foundry**, and **Nightwatch Perimeter Ops** — each with integrated in-game lore.
- **Off-World Mutation:** The non-terrestrial strain adapts to its fallen hosts across Highway 9, the Orphanage Sump, Foundry District, and Precinct-9 — culminating in **Subject-00 (Overlord Dreadnought)** past Day 10.

---

## Mod Menu & Site-09 Field Codex

![RE-TACCED Mod Menu and Content Breakdown](docs/images/mod_menu_preview.png)

The floating overlay can be docked, resized, adjusted in opacity (`40%–100%`), or collapsed to a tiny dot. All toggles default to **OFF** except **Ad-Free** (ON by default), and settings persist across sessions.

- **Site-09 Field Codex (`Lore` button):** In-game declassified lore dossiers covering Convoy RE-TACCED, all 10 drop-pods, the 4 factions, Sector-07 threats, plus a one-tap **Replay Re-TACCED Intro** button.
- **Shop:** Gold Multiplier (`1x–10000x`), Free Shop, Unlimited Shop Purchases (non-weapons), Kill Gold (`16x`), All Items from Day 1, Bundle Purchases (`1–250`), Ad-Free, plus instant `+1k / +10k / +100k` Gold actions.
- **Combat:** God Mode, Infinite Ammo, One-Hit Kill, Rapid Fire (`3x`), Extra Damage (`2x–500x`), No Recoil / Shake, Auto Fire, No Weapon Cooldown, Auto Pistol, Instant Reload, Infinite Penetration, Infinite Range & Burst (`1–30`), Super Knockback & Melee.
- **Player:** Player Speed (`1x–10x`), Max Health & Strength, No Vomit Damage, Infinite Kick, Super Pets (Fast Eggs), Max Armor / No Backlash.
- **World:** Infinite Traps & Barriers, Zombie Speed (`0%–300%`), Zombie Freeze (`0x`), No Zombies, Custom Wave Size (`1–100`), More Time (`4x`), No Game Over, Insta Place, Super Turret & Max 999, Infinite Placement, 100% Recycle Refund, plus **Skip Day**, **Set Day (1–9999)**, and **Nuke Zombies**.

---

## Content Expansion (+143 Entities)

Every custom entity uses **100% independent 2x HD borderless pixel-art atlases**, dedicated `AnimatorController` state machines (full-magazine firing & reload animations work cleanly on every gun), custom FMOD-verified FSB5 PCM16 audio clips, and balanced day-by-day shop progression. No walls or turrets clutter the tool roster.

| Category | Added | Highlights |
| --- | ---: | --- |
| **TAC Vault Prototypes** | 10 | Biometric drop-pod signature weapons (Days 5–16) with custom shells & FX |
| **Firearms & Bows** | 55 | Sidearms, SMGs, rifles, DMRs, shotguns, LMGs, launchers, flamers & bows |
| **Melee Weapons** | 23 | Knives, crowbars, bats, axes, katanas, broadswords, polearms & trench shovel |
| **Combat Suits** | 14 | Rebalanced armor, carry strength, speed, kick & vomit resistance |
| **Tools & Traps** | 20 | Grenades, mines, caltrops, buzzsaw, thermite, flares, wristpad & rations |
| **Pets & Support** | 8 | Guard dogs, golden hen, arctic tiger, quad-drone, sentry bot, mortar & bear |
| **Infected & Boss** | 13 | 12 Sector-07 variants + scaled-up **Overlord Dreadnought** boss (`2.5x` HP) |
| **Custom Audio** | 66 + Intro | FMOD-verified FSB5 PCM16 SFX + stereo Re-TACCED cinematic soundtrack |

### Visual Showcases

#### All 65 Custom Weapons
![All 65 custom weapons](docs/images/weapons_showcase.png)

#### All 23 Melee Weapons & 20 Tactical Tools
![All 23 melee weapons and 20 tools](docs/images/melee_tools_showcase.png)

#### All 14 Combat Suits, 8 Pets & Support Units
![All 14 suits and 8 pets](docs/images/suits_pets_showcase.png)

#### All 13 Sector-07 Infected & Overlord Dreadnought Boss
![All 13 Sector-07 zombies and Overlord Dreadnought](docs/images/zombies_showcase.png)

---

### Full Item & Enemy Showcase

Expand any category below to inspect **every single item's final sprite, faction, unlock day, cost, stats, and in-game lore description** — or browse the full standalone page in **[docs/ITEMS_CATALOG.md](docs/ITEMS_CATALOG.md)**.

<details>
<summary><strong>TAC Vault Biometric Drop-Pods — 10 Prototype Weapons</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_tacvortex.png" alt="MK-9 Viper Carbine" height="34"> | **MK-9 Viper Carbine** | TAC Vault · Drop-Pod #06 | D9 | $2,600 | DMG **14.0** · CAP **30** · RPM **720.0** · PEN **220.0** | [TAC Pod #06] Site-09's suppressed OD carbine from the orphanage bunker. Emerald optic and 30-round AP mags built for quiet sweeps. |
| <img src="docs/images/sprites/items_tacbreach.png" alt="Riot-X12 Flak Cannon" height="34"> | **Riot-X12 Flak Cannon** | TAC Vault · Drop-Pod #01 | D5 | $1,950 | DMG **12.0** · CAP **8** · RPM **240.0** · PEN **140.0** | [TAC Pod #01] Vault containment breacher firing 4-gauge flak hulls. Built to stop cellar breaches before they reached the stairs. |
| <img src="docs/images/sprites/items_tacaegis.png" alt="Vulcan-7 SAW" height="34"> | **Vulcan-7 SAW** | TAC Vault · Drop-Pod #09 | D11 | $3,900 | DMG **8.5** · CAP **160** · RPM **940.0** · PEN **180.0** | [TAC Pod #09] Titanium suppression SAW unbolted from Site-09's blast gate. Feeds a 160-round amber tracer belt at 940 RPM. |
| <img src="docs/images/sprites/items_tacrail.png" alt="Helios-50 Railgun" height="34"> | **Helios-50 Railgun** | TAC Vault · Drop-Pod #04 // Anomaly-00 | D10 | $3,400 | DMG **32.0** · CAP **10** · RPM **195.0** · PEN **750.0** | [TAC Pod #04] Reedham's off-world capacitor railgun. Taps an Anomaly-00 shard to hurl tungsten slugs straight through Riot Husks. |
| <img src="docs/images/sprites/items_tacspectre.png" alt="Spectre-9K PDW" height="34"> | **Spectre-9K PDW** | TAC Vault · Drop-Pod #03 | D7 | $2,100 | DMG **7.0** · CAP **60** · RPM **1150.0** · PEN **130.0** | [TAC Pod #03] Linked to Operator SPECTER's perimeter squad. Whisper-suppressed 1150 RPM graphite PDW with arctic-teal top mag. |
| <img src="docs/images/sprites/items_tacwraith.png" alt="Wraith-44 Vector" height="34"> | **Wraith-44 Vector** | TAC Vault · Drop-Pod #02 | D6 | $2,250 | DMG **9.0** · CAP **45** · RPM **1280.0** · PEN **120.0** | [TAC Pod #02] Issued to Site-09 cellar guards beneath the orphanage. Counter-recoil desert SMG dumping 45 rounds in a blink. |
| <img src="docs/images/sprites/items_tactitan.png" alt="Titan-108 AMR" height="34"> | **Titan-108 AMR** | TAC Vault · Drop-Pod #07 | D16 | $4,800 | DMG **55.0** · CAP **12** · RPM **165.0** · PEN **950.0** | [TAC Pod #07] Pulled from Convoy RE-TACCED's overturned lead truck. The only ballistic cannon rated to crack Overlord armor. |
| <img src="docs/images/sprites/items_tacphantom.png" alt="Phantom-VSS Blackout" height="34"> | **Phantom-VSS Blackout** | TAC Vault · Drop-Pod #05 | D8 | $2,950 | DMG **18.0** · CAP **24** · RPM **520.0** · PEN **320.0** | [TAC Pod #05] Subsonic night-watch DMR from Reedham's vault. Silences mutated sump spitters before their shrieks draw a horde. |
| <img src="docs/images/sprites/items_tacnova.png" alt="Nova-12 Drum Auto" height="34"> | **Nova-12 Drum Auto** | TAC Vault · Drop-Pod #08 | D9 | $3,300 | DMG **10.0** · CAP **24** · RPM **340.0** · PEN **160.0** | [TAC Pod #08] Hazard-trimmed auto-shotgun built to clear flooded decontamination tunnels beneath the locked orphanage basement. |
| <img src="docs/images/sprites/items_tachyperion.png" alt="Hyperion-X Pulse" height="34"> | **Hyperion-X Pulse** | TAC Vault · Drop-Pod #10 // Anomaly-00 | D12 | $4,200 | DMG **19.0** · CAP **40** · RPM **680.0** · PEN **420.0** | [TAC Pod #10] Reverse-engineered from the meteorite core in Site-09. Fires unstable violet energy pulses—no earthly brass required. |

</details>

<details>
<summary><strong>Sector-07 Firearms & Bows — 55 Weapons</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_exprangersix.png" alt="Ranger Six" height="34"> | **Ranger Six** | Ironwood · Highway 9 Patrol | D1 | $480 | DMG **4.4** · CAP **6** · RPM **712.5** · PEN **20.0** | [Ironwood] County ranger's blued six-shooter found at Milepost 4. Heavy underlug steadies every desperate headshot. |
| <img src="docs/images/sprites/items_expkestrelp9.png" alt="Kestrel P9" height="34"> | **Kestrel P9** | Precinct-9 · Patrol Issue | D1 | $520 | DMG **4.2** · CAP **19** · RPM **780.0** · PEN **0.0** | [Precinct-9] Standard-issue polymer 9mm with high-vis orange slide trim. Pulled from a locked cruiser glovebox. |
| <img src="docs/images/sprites/items_expwarden45.png" alt="Warden .45" height="34"> | **Warden .45** | Ironwood · Watchtower Armory | D2 | $500 | DMG **5.6** · CAP **7** · RPM **528.0** · PEN **20.0** | [Ironwood] Walnut-gripped .45 carried by the old quarantine warden. Slow, heavy, and stops runners dead in their tracks. |
| <img src="docs/images/sprites/items_expkestrellong.png" alt="Kestrel P9 Long" height="34"> | **Kestrel P9 Long** | Precinct-9 · SWAT Locker | D3 | $950 | DMG **4.16** · CAP **36** · RPM **1184.5** · PEN **0.0** | [Precinct-9] Stretched Kestrel service frame paired with a 36-round stick mag for long hallway holds. |
| <img src="docs/images/sprites/items_expkestrelauto.png" alt="Kestrel Auto" height="34"> | **Kestrel Auto** | Nightwatch · Backplate Mod | D4 | $1,250 | DMG **3.8** · CAP **21** · RPM **937.5** · PEN **0.0** | [Nightwatch] Illicit select-fire Kestrel conversion from a contractor kitbag. Blistering fire rate, wild muzzle climb. |
| <img src="docs/images/sprites/items_expbasilisk50.png" alt="Basilisk .50" height="34"> | **Basilisk .50** | Nightwatch · Officer Sidearm | D5 | $2,100 | DMG **9.9** · CAP **7** · RPM **352.8** · PEN **123.2** | [Nightwatch] Brushed-chrome .50 hand cannon prized by Convoy officers. Loud enough to rattle barricade planks. |
| <img src="docs/images/sprites/items_expgoliath500.png" alt="Goliath .500" height="34"> | **Goliath .500** | Ironwood · Backcountry Cache | D6 | $2,350 | DMG **11.2** · CAP **5** · RPM **712.5** · PEN **172.5** | [Ironwood] Ported .500 magnum revolver kept for grizzly country—now repurposed to split armored zombie skulls. |
| <img src="docs/images/sprites/items_exphornetdrum.png" alt="Hornet Drum" height="34"> | **Hornet Drum** | Nightwatch · Convoy Escort | D7 | $1,650 | DMG **3.8** · CAP **55** · RPM **1288.0** · PEN **0.0** | [Nightwatch] Compact machine pistol feeding from an olive 55-round drum. Built for gunners pinned inside wrecked vans. |
| <img src="docs/images/sprites/items_exptempest50.png" alt="Tempest .50" height="34"> | **Tempest .50** | Foundry · Workshop Custom | D9 | $3,200 | DMG **25.76** · CAP **1** · RPM **180.0** · PEN **448.0** | [Foundry] Single-shot breech hand cannon forged in the steelworks. One thunderous .50 round, zero subtle intentions. |
| <img src="docs/images/sprites/items_expwardencustom.png" alt="Warden .45 Custom" height="34"> | **Warden .45 Custom** | Nightwatch · Commander's Vault | D20 | $10,800 | DMG **5.7** · CAP **8** · RPM **594.0** · PEN **20.0** | [Nightwatch] Gold-inlaid competition .45 from the District-4 safe. Match trigger and stock turn a sidearm into a laser. |
| <img src="docs/images/sprites/items_expfoxhound.png" alt="Foxhound L2" height="34"> | **Foxhound L2** | Ironwood · Surplus Crate | D4 | $1,400 | DMG **4.24** · CAP **34** · RPM **577.5** · PEN **0.0** | [Ironwood] Side-fed desert-tan surplus SMG unearthed from a civil-defense bunker. Simple, reliable, never jams. |
| <img src="docs/images/sprites/items_expchicagodrum.png" alt="Chicago Drum" height="34"> | **Chicago Drum** | Ironwood · Museum Vault | D5 | $1,950 | DMG **4.24** · CAP **32** · RPM **795.0** · PEN **0.0** | [Ironwood] Walnut-and-blued vintage tommy gun liberated from the City History Hall. Still clears a street with style. |
| <img src="docs/images/sprites/items_expgrenadiermp.png" alt="Grenadier MP" height="34"> | **Grenadier MP** | Ironwood · Collector's Stash | D6 | $2,050 | DMG **4.32** · CAP **34** · RPM **572.0** · PEN **0.0** | [Ironwood] Forest-painted open-bolt relic with folding wire stock. Steady low recoil makes every 9mm count. |
| <img src="docs/images/sprites/items_expchicagoxl.png" alt="Chicago XL" height="34"> | **Chicago XL** | Ironwood · Underground Cache | D7 | $2,850 | DMG **4.2** · CAP **110** · RPM **787.5** · PEN **0.0** | [Ironwood] Crimson-lacquered heavy-drum Chicago rebuilt by local gunsmiths for nonstop corridor suppression. |
| <img src="docs/images/sprites/items_expviperk.png" alt="Viper-K" height="34"> | **Viper-K** | Nightwatch · Close-Protection | D8 | $2,150 | DMG **4.32** · CAP **32** · RPM **848.0** · PEN **0.0** | [Nightwatch] Roller-delayed PDW with tritium green night sights. Favored by vault couriers clearing tight stairwells. |
| <img src="docs/images/sprites/items_expharrowbar.png" alt="Harrow BAR" height="34"> | **Harrow BAR** | Ironwood · National Guard | D8 | $3,400 | DMG **8.64** · CAP **22** · RPM **520.0** · PEN **88.0** | [Ironwood] Heavy olive automatic rifle pulled from an old armory rack. Anchors a chokepoint with full-power rounds. |
| <img src="docs/images/sprites/items_expharrowdrum.png" alt="Harrow Drum" height="34"> | **Harrow Drum** | Ironwood · Armory Retrofit | D10 | $4,400 | DMG **8.64** · CAP **45** · RPM **520.0** · PEN **88.0** | [Ironwood] Plum-furnished Harrow modified with an extended high-capacity feed for protracted night waves. |
| <img src="docs/images/sprites/items_exphuntsman.png" alt="Huntsman 30-06" height="34"> | **Huntsman 30-06** | Ironwood · Lodge Rack | D5 | $1,450 | DMG **22.0** · CAP **5** · RPM **126.0** · PEN **201.6** | [Ironwood] Oiled walnut 30-06 bolt-action from the northern ranger cabin. Clean, hard-hitting shots down the road. |
| <img src="docs/images/sprites/items_expliberator.png" alt="Liberator" height="34"> | **Liberator** | Ironwood · Surplus Vault | D6 | $1,500 | DMG **9.9** · CAP **8** · RPM **371.0** · PEN **88.0** | [Ironwood] Woodland-finished eight-round en-bloc classic. That unmistakable ping still echoes across Sector-07. |
| <img src="docs/images/sprites/items_exppioneer.png" alt="Pioneer Lever" height="34"> | **Pioneer Lever** | Ironwood · Frontier Estate | D8 | $4,200 | DMG **22.0** · CAP **5** · RPM **129.6** · PEN **280.0** | [Ironwood] Brass-trimmed heavy lever-action built for rugged trail work. Cycles fast and punches straight through crowds. |
| <img src="docs/images/sprites/items_expural7.png" alt="Ural-7" height="34"> | **Ural-7** | Nightwatch · Eastern Contract | D9 | $2,550 | DMG **6.48** · CAP **34** · RPM **618.0** · PEN **88.0** | [Nightwatch] Stamped receiver with plum polymer furniture and 34-round ribbed mag. Runs filthy, hits hard. |
| <img src="docs/images/sprites/items_expfalconc4.png" alt="Falcon C4" height="34"> | **Falcon C4** | Nightwatch · Perimeter Carbine | D9 | $2,950 | DMG **5.4** · CAP **33** · RPM **787.5** · PEN **55.0** | [Nightwatch] Graphite flat-top carbine with orange mag window. Workhorse rifle of the Highway 9 checkpoint teams. |
| <img src="docs/images/sprites/items_explongshot.png" alt="Longshot SR" height="34"> | **Longshot SR** | Nightwatch · Overwatch Team | D9 | $3,400 | DMG **8.96** · CAP **11** · RPM **126.0** · PEN **230.0** | [Nightwatch] Gold-ringed bullpup precision rifle recovered from the overpass sniper nest. Built to pop distant spitters. |
| <img src="docs/images/sprites/items_expfalconnight.png" alt="Falcon Night" height="34"> | **Falcon Night** | Nightwatch · Recon Unit | D10 | $3,350 | DMG **5.5** · CAP **34** · RPM **810.0** · PEN **56.0** | [Nightwatch] Short-barrel matte-black Falcon tuned for rapid target transitions when the floodlights flicker out. |
| <img src="docs/images/sprites/items_expdelta16.png" alt="Delta-16" height="34"> | **Delta-16** | Precinct-9 · Armory Reserve | D11 | $3,100 | DMG **6.48** · CAP **32** · RPM **735.0** · PEN **110.0** | [Precinct-9] Navy triangular-handguard service rifle from the municipal reserve. Flat-shooting and steady under pressure. |
| <img src="docs/images/sprites/items_expuralmarksman.png" alt="Ural Marksman" height="34"> | **Ural Marksman** | Nightwatch · DMR Conversion | D11 | $3,500 | DMG **7.68** · CAP **24** · RPM **432.0** · PEN **100.0** | [Nightwatch] Scoped desert-tan Ural rebuilt for heavy-hitting precision. Slower cycle, brutal stopping power. |
| <img src="docs/images/sprites/items_expdeltadmr.png" alt="Delta DMR" height="34"> | **Delta DMR** | Nightwatch · Overwatch Issue | D12 | $3,800 | DMG **7.68** · CAP **24** · RPM **525.0** · PEN **125.0** | [Nightwatch] Heavy-barrel woodland DMR tuned for long-lane penetration. Trades raw rate of fire for surgical lethality. |
| <img src="docs/images/sprites/items_expbrigand.png" alt="Brigand Drum" height="34"> | **Brigand Drum** | Nightwatch · Convoy Heavy | D12 | $4,900 | DMG **7.56** · CAP **55** · RPM **630.0** · PEN **121.0** | [Nightwatch] Sand-and-teal battle rifle fitted with a 55-round drum. Held the south ramp until ammo ran dry. |
| <img src="docs/images/sprites/items_expironclad1.png" alt="Ironclad MK1" height="34"> | **Ironclad MK1** | Foundry · Bunker Forge | D23 | $32,500 | DMG **11.0** · CAP **11** · RPM **157.5** · PEN **1344.0** | [Foundry] Forged-steel anti-materiel rifle hand-machined in Sector-07's machine shop. Thunderous, deliberate, devastating. |
| <img src="docs/images/sprites/items_expironclad2.png" alt="Ironclad MK2" height="34"> | **Ironclad MK2** | Foundry · Masterwork Forge | D43 | $39,500 | DMG **11.2** · CAP **11** · RPM **162.0** · PEN **1380.0** | [Foundry] Copper-sleeved Ironclad MK2 with Reedham-tuned action. Faster cycling and enough punch to stagger juggernauts. |
| <img src="docs/images/sprites/items_expstubby.png" alt="Stubby" height="34"> | **Stubby** | Foundry · Dockyard Salvage | D1 | $500 | DMG **4.32** · CAP **3** · RPM **124.8** · PEN **0.0** | [Foundry] Sawn-down rust-steel breacher kept under a truck seat. Three shells, brutal close-range kick. |
| <img src="docs/images/sprites/items_expsheriff870.png" alt="Sheriff 870" height="34"> | **Sheriff 870** | Precinct-9 · Cruiser Rack | D2 | $850 | DMG **4.32** · CAP **6** · RPM **124.8** · PEN **0.0** | [Precinct-9] Navy police pump-action with reinforced steel receiver. Dependable workhorse of the first outbreak night. |
| <img src="docs/images/sprites/items_expgamekeeper.png" alt="Gamekeeper O/U" height="34"> | **Gamekeeper O/U** | Ironwood · Manor Gunroom | D3 | $950 | DMG **22.0** · CAP **2** · RPM **371.0** · PEN **88.0** | [Ironwood] Engraved walnut over-under with gold inlays. Two crisp barrels that still earn their keep at the fence. |
| <img src="docs/images/sprites/items_expbulldog590.png" alt="Bulldog 590" height="34"> | **Bulldog 590** | Precinct-9 · Riot Reserve | D4 | $1,550 | DMG **4.32** · CAP **11** · RPM **126.0** · PEN **0.0** | [Precinct-9] Olive box-fed trench pump with hazard-yellow sights. Reloads like a rifle, hits like a sledgehammer. |
| <img src="docs/images/sprites/items_exptaiga12.png" alt="Taiga-12" height="34"> | **Taiga-12** | Nightwatch · Woodland Patrol | D7 | $2,450 | DMG **4.32** · CAP **11** · RPM **371.0** · PEN **0.0** | [Nightwatch] Forest-camo mag-fed auto shotgun built on a rugged stamped body. Shreds sprinting packs in seconds. |
| <img src="docs/images/sprites/items_expmarauder.png" alt="Marauder Semi-12" height="34"> | **Marauder Semi-12** | Nightwatch · Convoy Breacher | D9 | $4,300 | DMG **4.32** · CAP **6** · RPM **127.2** · PEN **0.0** | [Nightwatch] Desert-tan tactical semi-auto 12-gauge. Fast gas cycling keeps rushing bikers off your barricades. |
| <img src="docs/images/sprites/items_expbreacherbp.png" alt="Breacher BP" height="34"> | **Breacher BP** | Precinct-9 · Entry Team | D10 | $2,800 | DMG **21.6** · CAP **6** · RPM **315.0** · PEN **86.4** | [Precinct-9] Compact teal-vented bullpup 12-gauge designed for clearing cramped apartment stairwells. |
| <img src="docs/images/sprites/items_expbreacherlong.png" alt="Breacher Long" height="34"> | **Breacher Long** | Nightwatch · Heavy Entry | D11 | $3,600 | DMG **21.6** · CAP **11** · RPM **315.0** · PEN **86.4** | [Nightwatch] Crimson-finished bullpup fitted with an extended stick mag for sustained close-quarters wall defense. |
| <img src="docs/images/sprites/items_expmaraudertac.png" alt="Marauder Tactical" height="34"> | **Marauder Tactical** | Foundry · Hazard Response | D16 | $7,600 | DMG **4.4** · CAP **6** · RPM **129.6** · PEN **0.0** | [Foundry] Hazard-orange tactical Marauder with extended tube and rails. Built for emergency containment sweeps. |
| <img src="docs/images/sprites/items_exprattler.png" alt="Rattler Drum MG" height="34"> | **Rattler Drum MG** | Ironwood · Fortress Museum | D8 | $3,950 | DMG **8.64** · CAP **22** · RPM **468.0** · PEN **110.0** | [Ironwood] Copper-jacketed vintage pan-fed machine gun restored by militia armorers. Rattles like a freight train. |
| <img src="docs/images/sprites/items_expvolga.png" alt="Volga GPMG" height="34"> | **Volga GPMG** | Nightwatch · Heavy Support | D11 | $6,500 | DMG **7.56** · CAP **55** · RPM **676.0** · PEN **143.0** | [Nightwatch] Belt-fed plum GPMG with steel bipod. Pulled from an abandoned eastern checkpoint on Highway 9. |
| <img src="docs/images/sprites/items_expironwall.png" alt="Ironwall 240" height="34"> | **Ironwall 240** | Nightwatch · Convoy Guntruck | D13 | $7,500 | DMG **7.56** · CAP **110** · RPM **780.0** · PEN **121.0** | [Nightwatch] Sand-shrouded 240 belt-fed LMG dismounted from Convoy RE-TACCED's turret ring. Pure lane denial. |
| <img src="docs/images/sprites/items_exprattlerbelt.png" alt="Rattler Belt MG" height="34"> | **Rattler Belt MG** | Foundry · Belt Retrofit | D14 | $6,800 | DMG **8.64** · CAP **110** · RPM **468.0** · PEN **110.0** | [Foundry] Teal water-cooled Rattler converted to feed 110-round canvas belts without losing its vintage bark. |
| <img src="docs/images/sprites/items_expironwallarctic.png" alt="Ironwall Arctic" height="34"> | **Ironwall Arctic** | Nightwatch · North Perimeter | D15 | $8,800 | DMG **7.7** · CAP **115** · RPM **810.0** · PEN **123.2** | [Nightwatch] Winter-camo Ironwall with tuned gas regulator and quick-swap feed tray for relentless late waves. |
| <img src="docs/images/sprites/items_expgatling.png" alt="Gatling Storm" height="34"> | **Gatling Storm** | TAC Vault · Gate Turret | D26 | $22,500 | DMG **7.42** · CAP **220** · RPM **3120.0** · PEN **140.4** | [TAC Vault] Six-barrel brushed-steel rotary cannon unbolted from Site-09's bunker door. Turns hordes into mist. |
| <img src="docs/images/sprites/items_expbonesaw.png" alt="Bonesaw 42" height="34"> | **Bonesaw 42** | Ironwood · Vault Relic | D27 | $24,500 | DMG **10.8** · CAP **55** · RPM **1260.0** · PEN **270.0** | [Ironwood] Bone-painted buzzsaw MG with a blistering cyclic rate. Militia veterans swear it never stops singing. |
| <img src="docs/images/sprites/items_expmadeuce.png" alt="Ma Deuce" height="34"> | **Ma Deuce** | Nightwatch · Bridge Pillbox | D33 | $33,500 | DMG **24.84** · CAP **55** · RPM **468.0** · PEN **336.0** | [Nightwatch] Olive .50-caliber heavy machine gun salvaged from the bridge blockade. Punches straight through brute armor. |
| <img src="docs/images/sprites/items_expinfernof1.png" alt="Inferno F1" height="34"> | **Inferno F1** | Foundry · Decontam Crew | D9 | $2,650 | DMG **1.1** · CAP **44** · RPM **500.0** · PEN **300.0** | [Foundry] Pressurized hazard-orange torch built alongside Dr. Reedham's early flamers. Purges infected clusters fast. |
| <img src="docs/images/sprites/items_expsledge.png" alt="Sledge RPG" height="34"> | **Sledge RPG** | Nightwatch · Anti-Armor Kit | D16 | $9,000 | DMG **660.0** · CAP **1** · RPM **60.0** · PEN **300.0** | [Nightwatch] Copper-banded shoulder rocket launcher kept to halt hijacked vehicles—now aimed at armored brutes. |
| <img src="docs/images/sprites/items_expthumper40.png" alt="Thumper 40" height="34"> | **Thumper 40** | Precinct-9 · Riot Grenadier | D22 | $13,500 | DMG **990.0** · CAP **1** · RPM **120.0** · PEN **300.0** | [Precinct-9] Break-action 40mm thumper in walnut and hazard orange. Lobs high-explosive arcs right over the fence. |
| <img src="docs/images/sprites/items_exphailstorm.png" alt="Hailstorm Six" height="34"> | **Hailstorm Six** | Nightwatch · Heavy Ordnance | D36 | $38,500 | DMG **486.0** · CAP **6** · RPM **126.0** · PEN **300.0** | [Nightwatch] Six-chamber revolving 40mm launcher salvaged from Convoy RE-TACCED's ordnance trailer. Clears entire lanes. |
| <img src="docs/images/sprites/items_expdragonbreath.png" alt="Dragon's Breath" height="34"> | **Dragon's Breath** | Foundry · Smelter Mk2 | D39 | $41,500 | DMG **4.4** · CAP **56** · RPM **500.0** · PEN **300.0** | [Foundry] Crimson high-pressure industrial incinerator with a deeper fuel tank. Reedham's personal favorite for late waves. |
| <img src="docs/images/sprites/items_exphunterrecurve.png" alt="Hunter Recurve" height="34"> | **Hunter Recurve** | Ironwood · Ranger Outpost | D3 | $950 | DMG **5.6** · CAP **1** · RPM **127.2** · PEN **17.2** | [Ironwood] Quiet walnut recurve strung with brass-tipped hunting arrows. Saves ammo when every bullet counts. |
| <img src="docs/images/sprites/items_expravencomposite.png" alt="Raven Composite" height="34"> | **Raven Composite** | Nightwatch · Silent Recon | D23 | $15,500 | DMG **220.0** · CAP **1** · RPM **126.0** · PEN **20.0** | [Nightwatch] Matte-black tactical composite bow with emerald dampeners. Silent, surgical, and deeply armor-piercing. |
| <img src="docs/images/sprites/items_expwardenlongbow.png" alt="Warden Longbow" height="34"> | **Warden Longbow** | Ironwood · Old Guard | D37 | $40,000 | DMG **5.6** · CAP **1** · RPM **127.2** · PEN **34.5** | [Ironwood] Heavy rust-and-bone war bow crafted by Ironwood's master bowyer. Drives broadheads straight through steel. |

</details>

<details>
<summary><strong>Melee Weapons — 23 Items</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expboxcutter.png" alt="Box Cutter" height="34"> | **Box Cutter** | Foundry · Supply Depot | D1 | $220 | DMG **11.0** · RNG **0.5** · KB **5.0** | [Foundry] Retractable orange warehouse blade. Not glorious, but fast and sharp when a runner grabs your sleeve. |
| <img src="docs/images/sprites/items_exppryking.png" alt="Pry King" height="34"> | **Pry King** | Foundry · Rescue Truck | D2 | $420 | DMG **11.0** · RNG **0.51** · KB **54.0** | [Foundry] Crimson forged pry bar pulled from a fire engine. Opens locked supply crates and zombie skulls alike. |
| <img src="docs/images/sprites/items_expslugger.png" alt="Spiked Slugger" height="34"> | **Spiked Slugger** | Ironwood · Street Workshop | D3 | $950 | DMG **22.0** · RNG **1.0** · KB **162.0** | [Ironwood] Walnut ash bat banded with steel rings and iron studs. Simple neighborhood engineering that hits hard. |
| <img src="docs/images/sprites/items_expbowie.png" alt="Ranger Bowie" height="34"> | **Ranger Bowie** | Ironwood · Scout Kit | D3 | $1,250 | DMG **22.0** · RNG **0.51** · KB **5.0** | [Ironwood] Stacked-leather survival bowie carried by Highway 9 scouts. Balanced for quick, lethal close-in slashes. |
| <img src="docs/images/sprites/items_expminerspick.png" alt="Miner's Pick" height="34"> | **Miner's Pick** | Foundry · Tunnel Crew | D4 | $850 | DMG **16.5** · RNG **0.31** · KB **54.0** | [Foundry] Heavy tan-hafted steel pick from the subway dig beneath Site-09. Built specifically to split riot helmets. |
| <img src="docs/images/sprites/items_expforgemaul.png" alt="Forge Maul" height="34"> | **Forge Maul** | Foundry · Anvil Bay | D6 | $980 | DMG **16.5** · RNG **0.3** · KB **220.0** | [Foundry] Copper-collared blacksmith maul. Sends frontline walkers flying backward like bowling pins. |
| <img src="docs/images/sprites/items_exphedgesnap.png" alt="Hedge Snapper" height="34"> | **Hedge Snapper** | Ironwood · Park Grounds | D6 | $950 | DMG **5.6** · RNG **0.3** · KB **20.0** | [Ironwood] Forest-gripped heavy landscaping shears honed on a bench grinder. Snaps cleanly through grabbing arms. |
| <img src="docs/images/sprites/items_exppike.png" alt="Pike" height="34"> | **Pike** | Ironwood · Barricade Guard | D7 | $1,400 | DMG **22.0** · RNG **0.31** · KB **21.2** | [Ironwood] Long ash-shafted defense pike forged to poke through fence gaps while keeping infected out of bite range. |
| <img src="docs/images/sprites/items_expsplitter.png" alt="Lumberjack Splitter" height="34"> | **Lumberjack Splitter** | Ironwood · Timber Camp | D8 | $1,750 | DMG **16.5** · RNG **0.51** · KB **54.0** | [Ironwood] Heavy orange-wedge splitting axe from Ironwood's lumber yard. Cleaves deep with satisfying knockback. |
| <img src="docs/images/sprites/items_expbearded.png" alt="Bearded Axe" height="34"> | **Bearded Axe** | Ironwood · Heritage Hall | D8 | $2,300 | DMG **22.0** · RNG **0.31** · KB **54.0** | [Ironwood] Hooked steel bearded axe wrapped in rawhide. Pulls riot shields aside before delivering the killing chop. |
| <img src="docs/images/sprites/items_expronin.png" alt="Ronin Blade" height="34"> | **Ronin Blade** | Nightwatch · District-4 Estate | D10 | $3,400 | DMG **16.5** · RNG **0.52** · KB **50.0** | [Nightwatch] Navy-wrapped katana rescued from the District-4 dojo. Balanced dark-steel edge slices cleanly through packs. |
| <img src="docs/images/sprites/items_expbarbedbat.png" alt="Barbed Wire Bat" height="34"> | **Barbed Wire Bat** | Ironwood · Highway 9 | D11 | $9,800 | DMG **54.0** · RNG **1.0** · KB **216.0** | [Ironwood] Heavy rust-stained hardwood bat laced with perimeter razor wire. Brutal deterrent for fence climbers. |
| <img src="docs/images/sprites/items_expripper.png" alt="Ripper Saw" height="34"> | **Ripper Saw** | Foundry · Clearing Crew | D12 | $4,100 | DMG **33.0** · RNG **0.83** · KB **80.0** | [Foundry] Olive two-stroke timber saw with an extended toothed bar. Loud, messy, and unstoppable in a tight doorway. |
| <img src="docs/images/sprites/items_expexecutioner.png" alt="Executioner" height="34"> | **Executioner** | Ironwood · Museum Armory | D12 | $4,100 | DMG **24.2** · RNG **0.83** · KB **110.0** | [Ironwood] Double-bit bone-hilted war axe with deep steel bevels. Swings heavy and scatters everything in front. |
| <img src="docs/images/sprites/items_expframer.png" alt="Framer's Claw" height="34"> | **Framer's Claw** | Foundry · Barricade Crew | D12 | $8,800 | DMG **11.2** · RNG **0.51** · KB **54.0** | [Foundry] Precision-milled steel framing hammer. Builds your walls by day and caves in helmets by night. |
| <img src="docs/images/sprites/items_expcolossus.png" alt="Colossus Greatsword" height="34"> | **Colossus Greatsword** | Nightwatch · Collector Vault | D14 | $9,000 | DMG **22.0** · RNG **1.04** · KB **86.4** | [Nightwatch] Two-handed slab of forged steel wrapped in bone leather. Takes muscle to swing, drops brutes in rows. |
| <img src="docs/images/sprites/items_exptwinreapers.png" alt="Twin Reapers" height="34"> | **Twin Reapers** | Ironwood · Workshop Custom | D17 | $11,000 | DMG **27.5** · RNG **0.83** · KB **30.0** | [Ironwood] Plum-handled twin industrial blades bolted into dual shears. Built for clean multi-target crowd control. |
| <img src="docs/images/sprites/items_expodachi.png" alt="Crimson Odachi" height="34"> | **Crimson Odachi** | Nightwatch · Reedham's Wall | D20 | $17,800 | DMG **43.2** · RNG **1.04** · KB **50.0** | [Nightwatch] Crimson-lacquered great katana kept beside Muramasa in Dr. Reedham's study. Lethal reach, zero mercy. |
| <img src="docs/images/sprites/items_expbleacher.png" alt="Bleacher Stool" height="34"> | **Bleacher Stool** | Foundry · Evac Stadium | D22 | $17,500 | DMG **43.2** · RNG **1.0** · KB **330.0** | [Foundry] Welded teal steel folding stool from the Sector-07 evacuation bleachers. Heavy, loud, ridiculously effective. |
| <img src="docs/images/sprites/items_expgilded.png" alt="Gilded Broadsword" height="34"> | **Gilded Broadsword** | Nightwatch · Site-09 Annex | D24 | $17,800 | DMG **54.0** · RNG **1.04** · KB **52.0** | [Nightwatch] Tempered gold-hilted broadsword laced with trace Anomaly-00 ore. Hums faintly whenever infected step near. |
| <img src="docs/images/sprites/items_expobsidian.png" alt="Obsidian Katana" height="34"> | **Obsidian Katana** | Nightwatch · SPECTER Cache | D28 | $19,800 | DMG **48.6** · RNG **1.25** · KB **150.0** | [Nightwatch] Black-forged carbon katana with gold tsuba. Rumored to belong to Operator SPECTER's close-quarters trainer. |
| <img src="docs/images/sprites/items_exphalberd.png" alt="Halberd" height="34"> | **Halberd** | Nightwatch · Museum Vault | D31 | $19,800 | DMG **32.4** · RNG **0.83** · KB **43.2** | [Nightwatch] Steel poleaxe uniting spear tip, axe bit, and armor hook. Keeps armored brutes squarely at arm's length. |
| <img src="docs/images/sprites/items_exptrenchshovel.png" alt="Trench Shovel" height="34"> | **Trench Shovel** | Ironwood · Veteran's Trunk | D45 | $41,500 | DMG **74.5** · RNG **1.02** · KB **162.0** | [Ironwood] Razor-honed olive entrenching spade with reinforced D-grip. The ultimate survivor's legend—ask no questions. |

</details>

<details>
<summary><strong>Combat Suits — 14 Items</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expscavenger.png" alt="Scavenger Coat" height="34"> | **Scavenger Coat** | Ironwood · Highway 9 Salvage | D1 | $350 | ARM **40.0** · STR **+0.0** · SPD **0.1** · V-RES **5%** | [Ironwood] Patched brown coat stitched from canvas tarps and biker leather. Light, nimble, and shrugs off early scratches. |
| <img src="docs/images/sprites/items_expbiohazard.png" alt="Biohazard Mk2" height="34"> | **Biohazard Mk2** | Foundry · Sump Containment | D3 | $750 | ARM **112.0** · STR **+0.0** · SPD **0.0** · V-RES **85%** | [Foundry] Sealed olive-lime containment suit with filtered hood. Built for crews cleaning quarantine bile sumps. |
| <img src="docs/images/sprites/items_expcontractor.png" alt="Desert Contractor" height="34"> | **Desert Contractor** | Nightwatch · Convoy Escort | D5 | $950 | ARM **220.0** · STR **+0.0** · SPD **0.05** · V-RES **15%** | [Nightwatch] Desert-tan plate carrier and combat boots from Convoy RE-TACCED's security detail. Balanced protection and speed. |
| <img src="docs/images/sprites/items_expcourier.png" alt="Courier Suit" height="34"> | **Courier Suit** | Nightwatch · Vault Runner | D6 | $1,750 | ARM **0.0** · STR **+1.5** · SPD **1.15** · V-RES **0%** | [Nightwatch] Tailored crimson-charcoal suit worn by Site-09 data couriers. Built for fast sprints between drop zones. |
| <img src="docs/images/sprites/items_expsteelworker.png" alt="Steelworker Rig" height="34"> | **Steelworker Rig** | Foundry · Blast Furnace | D7 | $2,300 | ARM **115.0** · STR **+1.5** · SPD **0.0** · V-RES **5%** | [Foundry] Hi-vis orange foundry rig with steel-capped boots and heat aprons. Heavy-duty protection with extra lifting power. |
| <img src="docs/images/sprites/items_expprecinct.png" alt="Precinct Riot Gear" height="34"> | **Precinct Riot Gear** | Precinct-9 · Riot Platoon | D8 | $1,950 | ARM **440.0** · STR **+0.0** · SPD **-0.08** · V-RES **20%** | [Precinct-9] Navy armored riot suit with polycarbonate visor and shin plates. Standard defense against highway mobs. |
| <img src="docs/images/sprites/items_expcbrnranger.png" alt="CBRN Ranger" height="34"> | **CBRN Ranger** | Nightwatch · SPECTER Unit | D10 | $2,900 | ARM **336.0** · STR **+0.0** · SPD **0.0** · V-RES **99%** | [Nightwatch] Woodland military hazmat rig with twin-canister mask. Patterned directly after Operator SPECTER's gear. |
| <img src="docs/images/sprites/items_explineman.png" alt="Lineman Armor" height="34"> | **Lineman Armor** | Foundry · Grid Repair | D11 | $4,800 | ARM **336.0** · STR **+0.0** · SPD **0.0** · V-RES **40%** | [Foundry] Insulated teal arc-plate armor wired to substation capacitors. Jolts grabbing zombies right off your chest. |
| <img src="docs/images/sprites/items_exptitanexo.png" alt="Titan Exo Frame" height="34"> | **Titan Exo Frame** | TAC Vault · Site-09 Prototype | D15 | $11,000 | ARM **550.0** · STR **+7.0** · SPD **0.0** · V-RES **25%** | [TAC Vault] Graphite powered exosuit running off a shielded Anomaly-00 micro-cell. Boosts carry strength for heavy cannons. |
| <img src="docs/images/sprites/items_expnightwatch.png" alt="Nightwatch Armor" height="34"> | **Nightwatch Armor** | Nightwatch · Elite Garrison | D17 | $11,200 | ARM **770.0** · STR **+0.0** · SPD **-0.25** · V-RES **45%** | [Nightwatch] Deep blued anti-zombie armor plated with silver ballistic alloy. Issued to Sector-07's night perimeter veterans. |
| <img src="docs/images/sprites/items_expshogun.png" alt="Shogun Lacquer" height="34"> | **Shogun Lacquer** | Nightwatch · District-4 Vault | D19 | $13,500 | ARM **660.0** · STR **+5.5** · SPD **0.0** · V-RES **15%** | [Nightwatch] Black-and-gold lacquered lamellar armor reinforced with modern Kevlar backing beneath a horned kabuto. |
| <img src="docs/images/sprites/items_expforeman.png" alt="Foreman Harness" height="34"> | **Foreman Harness** | Foundry · Heavy Rigging | D19 | $14,500 | ARM **715.0** · STR **+4.5** · SPD **0.0** · V-RES **30%** | [Foundry] Reinforced amber industrial exo-harness and hard-shell visor. Built to haul girders—and swing heavy weapons. |
| <img src="docs/images/sprites/items_exptemplar.png" alt="Templar Plate" height="34"> | **Templar Plate** | Nightwatch · Museum Alloy | D21 | $14,500 | ARM **990.0** · STR **+4.5** · SPD **-0.8** · V-RES **25%** | [Nightwatch] Brushed-chrome full plate lined with ballistic padding and crimson surcoat trim. Surprisingly agile steel. |
| <img src="docs/images/sprites/items_expbastion.png" alt="Bastion EOD" height="34"> | **Bastion EOD** | TAC Vault · Convoy EOD | D29 | $20,000 | ARM **1430.0** · STR **+0.0** · SPD **-1.35** · V-RES **35%** | [TAC Vault] Desert-sand bomb-disposal armor—the sister suit to the Overlord's cursed rig, safely scrubbed and reinforced. |

</details>

<details>
<summary><strong>Tactical Tools & Traps — 20 Items</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expcaltrops.png" alt="Caltrop Pouch" height="34"> | **Caltrop Pouch** | Ironwood · Roadside Ambush | D1 | $260 | Power **1.10x** (vs `banana`) | [Ironwood] Canvas pouch of welded steel caltrops. Scatters across asphalt to trip sprinting runners cold. |
| <img src="docs/images/sprites/items_expwristpad.png" alt="Tactical Wristpad" height="34"> | **Tactical Wristpad** | TAC Vault · Site-09 Telemetry | D3 | $1,150 | Power **1.00x** (vs `smartwatch`) | [TAC Vault] Rugged teal wrist terminal synced to Vault Site-09's relay tower, displaying live wave intel. |
| <img src="docs/images/sprites/items_expfirebottle.png" alt="Firebottle" height="34"> | **Firebottle** | Ironwood · Garage Brew | D4 | $480 | Power **1.12x** (vs `molotov`) | [Ironwood] Rag-wrapped glass incendiary mixed with foundry oil. Burns steadier and hotter than street gasoline. |
| <img src="docs/images/sprites/items_expspikestrip.png" alt="Spike Strip" height="34"> | **Spike Strip** | Precinct-9 · Roadblock Kit | D4 | $480 | Power **1.12x** (vs `spikebarrier`) | [Precinct-9] Folding steel pursuit spikes pulled from Highway 9 patrol trunks. Shreds ankles and stalls rushing waves. |
| <img src="docs/images/sprites/items_exprallyflag.png" alt="Rally Flag" height="34"> | **Rally Flag** | Precinct-9 · Command Post | D6 | $580 | Power **1.10x** (vs `checkpoint`) | [Precinct-9] Navy tactical beacon pole used to mark defensive rally lines across the barricade zone. |
| <img src="docs/images/sprites/items_exppineapple.png" alt="Pineapple Frag" height="34"> | **Pineapple Frag** | Ironwood · Surplus Crate | D6 | $600 | Power **1.12x** (vs `grenade`) | [Ironwood] Ribbed olive fragmentation grenade from the old guard bunker. Throws a wider, denser storm of steel shrapnel. |
| <img src="docs/images/sprites/items_expjawtrap.png" alt="Jaw Trap" height="34"> | **Jaw Trap** | Ironwood · Timberline Cabin | D6 | $1,150 | Power **1.12x** (vs `animaltrap`) | [Ironwood] Heavy spring-steel bear trap with serrated clamping jaws. Locks hulking walkers dead in their tracks. |
| <img src="docs/images/sprites/items_expfragmine.png" alt="Fragment Mine" height="34"> | **Fragment Mine** | Nightwatch · Perimeter Defense | D7 | $620 | Power **1.12x** (vs `claymoremine`) | [Nightwatch] Forest-green directional charge packed with 700 steel pellets. Point toward the horde and let it sing. |
| <img src="docs/images/sprites/items_exptripwire.png" alt="Tripwire Mine" height="34"> | **Tripwire Mine** | Nightwatch · Tunnel Ambush | D9 | $520 | Power **1.12x** (vs `proximitymine`) | [Nightwatch] Matte-black low-profile proximity mine from Convoy RE-TACCED. Triggers cleanly the instant feet cross its sensor. |
| <img src="docs/images/sprites/items_expstuncan.png" alt="Stun Canister" height="34"> | **Stun Canister** | Precinct-9 · SWAT Entry | D9 | $720 | Power **1.15x** (vs `flashbang`) | [Precinct-9] Arctic-white concussive flash canister. Blinds and disorients charging packs to buy crucial reload time. |
| <img src="docs/images/sprites/items_expbuzzsaw.png" alt="Buzzsaw Trap" height="34"> | **Buzzsaw Trap** | Foundry · Mill Trap | D9 | $3,400 | Power **1.12x** (vs `groundsaw`) | [Foundry] High-RPM steel mill saw bolted to orange guide rails. Slices through ankles and crawlers all night long. |
| <img src="docs/images/sprites/items_expclusterfrag.png" alt="Cluster Frag" height="34"> | **Cluster Frag** | Nightwatch · Ordnance Crate | D10 | $950 | Power **1.22x** (vs `grenade`) | [Nightwatch] Heavy plum-cased fragmentation charge packed with secondary shrapnel for dense late-wave mobs. |
| <img src="docs/images/sprites/items_expdecoy.png" alt="Decoy Grenade" height="34"> | **Decoy Grenade** | Foundry · Workshop Prank | D11 | $950 | Power **1.12x** (vs `duckgrenade`) | [Foundry] Hazard-orange noisemaker rigged by Reedham's techs. Draws zombies into one tight clump before detonating. |
| <img src="docs/images/sprites/items_expnapalmjar.png" alt="Napalm Jar" height="34"> | **Napalm Jar** | Foundry · Chemical Bay | D11 | $3,400 | Power **1.15x** (vs `molotov2`) | [Foundry] Sealed orange gel-fuel canister that coats the street in a long-burning wall of sticky flame. |
| <img src="docs/images/sprites/items_expcontact.png" alt="Contact Grenade" height="34"> | **Contact Grenade** | Nightwatch · Breacher Kit | D12 | $950 | Power **1.12x** (vs `impactgrenade`) | [Nightwatch] Crimson percussion grenade with instant impact fuse. Zero bounce, zero delay—just immediate detonation. |
| <img src="docs/images/sprites/items_expsmokeflare.png" alt="Smoke Flare Strike" height="34"> | **Smoke Flare Strike** | Nightwatch · Air-Support Net | D13 | $2,900 | Power **1.12x** (vs `airsupport`) | [Nightwatch] Crimson signal flare tuned to the surviving coastal artillery net. Calls down a devastating barrage. |
| <img src="docs/images/sprites/items_expthermite.png" alt="Thermite Canister" height="34"> | **Thermite Canister** | Foundry · Welding Locker | D14 | $1,450 | Power **1.22x** (vs `molotov`) | [Foundry] Copper-cased white-hot thermite charge built to cut rail steel—melts straight through armored zombie packs. |
| <img src="docs/images/sprites/items_expbreachermine.png" alt="Breacher Mine" height="34"> | **Breacher Mine** | Nightwatch · Convoy Sapper | D14 | $1,350 | Power **1.24x** (vs `claymoremine`) | [Nightwatch] Rust-cased shaped demolition charge salvaged from sapper trucks. Focused blast shreds heavy brutes. |
| <img src="docs/images/sprites/items_expration.png" alt="Field Ration" height="34"> | **Field Ration** | TAC Vault · Emergency Pack | D19 | $3,400 | Power **1.12x** (vs `milk`) | [TAC Vault] Sealed tan Site-09 field ration tin packed with high-calorie emergency supplies and pet treats. |
| <img src="docs/images/sprites/items_expradiobeacon.png" alt="Radio Beacon" height="34"> | **Radio Beacon** | TAC Vault · Relay Transceiver | D25 | $19,500 | Power **1.10x** (vs `cellphone`) | [TAC Vault] Olive field transceiver broadcasting Convoy RE-TACCED's emergency siren to lure infected off target. |

</details>

<details>
<summary><strong>Pets & Autonomous Support — 8 Companions</strong></summary>

| Sprite | Name | Faction / Origin | Day | Cost | Stats | In-Game Lore Description |
|:---:|---|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_exprex.png" alt="Rex" height="34"> | **Rex** | Precinct-9 · K9 Kennel | D5 | $2,400 | Power **1.12x** (vs `pet1`) | [Precinct-9] Retired shepherd K9 who refused to abandon Highway 9. Loyal, fearless, with a blistering lunge. |
| <img src="docs/images/sprites/items_expnugget.png" alt="Nugget" height="34"> | **Nugget** | Ironwood · Reedham's Coop | D8 | $3,500 | Power **1.12x** (vs `pet3`) | [Ironwood] Crested golden bantam hen raised beside Goldie in Reedham's coop. Steadily lays gleaming bonus eggs. |
| <img src="docs/images/sprites/items_expsabre.png" alt="Sabre" height="34"> | **Sabre** | Ironwood · Metro Sanctuary | D19 | $18,500 | Power **1.12x** (vs `pet2`) | [Ironwood] Sleek arctic white tiger rescued from the collapsed wildlife park. Tears through frontlines like snow lightning. |
| <img src="docs/images/sprites/items_exphawkeye.png" alt="Hawkeye Drone" height="34"> | **Hawkeye Drone** | TAC Vault · Convoy Overwatch | D22 | $25,000 | Power **1.12x** (vs `drone1`) | [TAC Vault] Steel-blue tactical quad-drone recovered from Convoy RE-TACCED. Tracks targets with crisp overhead bursts. |
| <img src="docs/images/sprites/items_expshadow.png" alt="Shadow" height="34"> | **Shadow** | Ironwood · Basement Stray | D27 | $31,000 | Power **1.00x** (vs `pet5`) | [Ironwood] Obsidian black cat with glowing emerald eyes who sleeps on Reedham's ammo crates. Quiet stride, lucky charm. |
| <img src="docs/images/sprites/items_exprosie.png" alt="Rosie Mk2" height="34"> | **Rosie Mk2** | TAC Vault · Site-09 Robotics | D31 | $36,000 | Power **1.12x** (vs `penny`) | [TAC Vault] Crimson-plated sister unit to Penny, rebuilt by Dr. Reedham with an upgraded precision sentry rifle. |
| <img src="docs/images/sprites/items_explongbowmortar.png" alt="Longbow Mortar" height="34"> | **Longbow Mortar** | TAC Vault · Bunker Battery | D36 | $39,500 | Power **1.12x** (vs `mortar`) | [TAC Vault] Olive automated defense mortar salvaged from Site-09's roof. Faster reload cadence keeps hordes pinned back. |
| <img src="docs/images/sprites/items_expgrizzly.png" alt="Grizzly" height="34"> | **Grizzly** | Ironwood · Northern Ridge | D39 | $39,500 | Power **1.12x** (vs `pet4`) | [Ironwood] Towering Kodiak brown bear who followed the smell of rations to the fence. Mauls armored brutes effortlessly. |

</details>

<details>
<summary><strong>Sector-07 Infected & Overlord Dreadnought — 13 Enemies</strong></summary>

| Sprite | Name | Origin | Day | Stats | Lore & Field Notes |
|:---:|---|---|:---:|---|---|
| <img src="docs/images/sprites/zombies_exproadghoul.png" alt="Road Ghoul" height="34"> | **Road Ghoul** | Highway 9 Ambush | D6+ | HP **141.6** · DMG **33.0** · Gold **$56** · SPD **1.0** · Scale **1.00x** | Fallen highway motorist dragged out of the Pileup on Mile 7. Tougher hide and relentless shamble. |
| <img src="docs/images/sprites/zombies_expbilespitter.png" alt="Bile Spitter" height="34"> | **Bile Spitter** | Orphanage Sump | D8+ | HP **118.0** · DMG **33.0** · Gold **$50** · SPD **1.0** · Scale **1.00x** | Sump walker mutated by off-world spore runoff beneath the orphanage. Lobs violently caustic bile across barricades. |
| <img src="docs/images/sprites/zombies_expferalrunner.png" alt="Feral Runner" height="34"> | **Feral Runner** | Red-Zone Pack | D10+ | HP **115.0** · DMG **22.0** · Gold **$69** · SPD **3.24** · Scale **1.00x** | Hyper-accelerated runner rewired by Anomaly-00's cellular strain. Closes distance faster than turrets can track. |
| <img src="docs/images/sprites/zombies_expbikerrusher.png" alt="Biker Rusher" height="34"> | **Biker Rusher** | Highway 9 Gang | D12+ | HP **141.6** · DMG **22.4** · Gold **$75** · SPD **3.71** · Scale **1.00x** | Armored leather-jacket biker turned reckless sprinter during the convoy ambush. Hits barricades hard. |
| <img src="docs/images/sprites/zombies_expbloatedtank.png" alt="Bloated Tank" height="34"> | **Bloated Tank** | Containment Sump | D14+ | HP **625.0** · DMG **172.5** · Gold **$88** · SPD **0.77** · Scale **1.04x** | Swollen plum-veined behemoth mutated by leaking chemical runoff. Absorbs punishment to shield smaller walkers. |
| <img src="docs/images/sprites/zombies_expcharredfireman.png" alt="Charred Fireman" height="34"> | **Charred Fireman** | Foundry Blaze | D14+ | HP **360.0** · DMG **33.6** · Gold **$72** · SPD **3.0** · Scale **1.00x** | Scorched Foundry firefighter still sealed in orange turnout gear. Heavy frame shrugs off light gunfire. |
| <img src="docs/images/sprites/zombies_exprabidhound.png" alt="Rabid Hound" height="34"> | **Rabid Hound** | Fallen Kennel | D15+ | HP **84.0** · DMG **22.4** · Gold **$52** · SPD **3.78** · Scale **1.00x** | Infected crimson guard hound broken loose from the quarantine perimeter. Low profile, fast bite. |
| <img src="docs/images/sprites/zombies_exppatrolwalker.png" alt="Patrol Walker" height="34"> | **Patrol Walker** | Precinct-9 | D17+ | HP **240.0** · DMG **44.8** · Gold **$84** · SPD **1.0** · Scale **1.00x** | Fallen Precinct-9 patrol officer still wearing blued body armor. Requires steady fire or armor penetration. |
| <img src="docs/images/sprites/zombies_expsprintersoldier.png" alt="Sprinter Soldier" height="34"> | **Sprinter Soldier** | Nightwatch Recon | D19+ | HP **230.0** · DMG **44.8** · Gold **$84** · SPD **3.24** · Scale **1.00x** | Infected woodland perimeter trooper who kept his combat reflexes. Sprints in tactical armor. |
| <img src="docs/images/sprites/zombies_expshieldhusk.png" alt="Riot Shield Husk" height="34"> | **Riot Shield Husk** | Precinct-9 Riot | D21+ | HP **250.0** · DMG **44.8** · Gold **$84** · SPD **0.98** · Scale **1.00x** | Riot officer fused behind a teal ballistic shield. Shrugs off low-penetration fire until flanked or blasted. |
| <img src="docs/images/sprites/zombies_exparmoredbrute.png" alt="Armored Brute" height="34"> | **Armored Brute** | Convoy Guard | D24+ | HP **520.0** · DMG **70.8** · Gold **$105** · SPD **0.95** · Scale **1.05x** | Heavy steel-plated Site-09 guard infected during the breach. Massive health pool and devastating melee strikes. |
| <img src="docs/images/sprites/zombies_exptoxictrooper.png" alt="Toxic Trooper" height="34"> | **Toxic Trooper** | CBRN Containment | D28+ | HP **244.0** · DMG **46.0** · Gold **$84** · SPD **1.0** · Scale **1.00x** | Fallen chemical-warfare trooper whose ruptured tanks vent weaponized bile at anyone holding the line. |
| <img src="docs/images/sprites/zombies_expoverlord.png" alt="Overlord Dreadnought" height="34"> | **Overlord Dreadnought** | Subject-00 // Anomaly-00 Breach | D30+ | HP **1000.0** · DMG **84.0** · Gold **$300** · SPD **0.85** · Scale **1.26x** | Commander Vance, fused to crimson Site-09 armor after a live Anomaly-00 shard ruptured in his truck. Apex boss (2.5x HP, 4x bounty). |

</details>

---

## How It Works

- **Original Binary Integrity:** The shipped `libil2cpp.so` is kept **byte-for-byte identical** to the original Play Store game. At startup, `ModApp` loads `libmodtac.so` (16 KB ELF page-aligned), locates `libil2cpp.so` in memory, verifies every original ARM64 word before writing, installs the 68 runtime patches and code caves (`0x2439400..0x2439738`), and polls `mod_config.txt` every 250 ms.
- **Asset & Lore Pipeline:** All 143 custom entities, 2x HD multi-bucket sprite atlases, per-weapon `AnimatorController`s, FMOD-verified FSB5 `.resource` clips, Vault Site-09 lore (`lore/item_lore.json`), and the Re-TACCED intro audio (`intro/gen_intro_audio.py`) are built reproducibly via `workflow/build_all.py`.
- **Clean Repo Policy:** No copyrighted game binaries or original APKs are stored in this repository. See **[BUILDING.md](BUILDING.md)** to build the APK yourself from your own copy of the game.

---

## Note to OnHit Studio

Hey OnHit Studio, if anyone from the team ever stumbles across this repo: I got banned from your Discord server several years ago and honestly can't remember the reason anymore XD. If you feel like unbanning me, I'd love to hang out in the server again, and maybe we could even talk about working together as a dev on something.

---

## License

This project is licensed under the **GNU General Public License v3.0**. See [LICENSE](LICENSE) for the full text.

Developed and maintained by **Partypixelparty**.

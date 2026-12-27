![They Are Coming: Re-TAC Banner](docs/images/banner.png)

<p align="center">
  <strong>They Are Coming: Re-TAC</strong> — A massive 111-entity handcrafted content expansion (including 5 original custom-animated Endgame prototypes), runtime ARM64 mod menu, world lore overhaul, and cinematic pixel-art startup intro for <strong>They Are Coming: Zombie Defense 1.30.1</strong> (Android <code>arm64-v8a</code>).
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v1.30.1--v16-36C98B?style=flat-square" alt="Version">
  <img src="https://img.shields.io/badge/Platform-Android%20arm64--v8a-203B52?style=flat-square" alt="Platform">
  <img src="https://img.shields.io/badge/Handcrafted%20Content-+111%20Entities-EC8434?style=flat-square" alt="Entities">
  <img src="https://img.shields.io/badge/Animated%20Endgame-5%20Original%20Items-B482F0?style=flat-square" alt="Endgame">
  <img src="https://img.shields.io/badge/New%20Zombies-11%20Realistic%20Types-DA4A4A?style=flat-square" alt="Zombies">
  <img src="https://img.shields.io/badge/License-GPL--3.0-F0B050?style=flat-square" alt="License">
</p>

---

## Quick Links

- [Download & Install](#download--install)
- [Cinematic Intro (`Re-TAC`)](#cinematic-intro-re-tac)
- [World Lore (`Anomaly-00` & Vault Site-09)](#world-lore-anomaly-00--vault-site-09)
- [Mod Menu & Field Codex](#mod-menu--field-codex)
- [111 Hand-Crafted Entities](#111-hand-crafted-entities)
  - [Complete Item & Zombie Tables (Sprites, Stats & Descriptions)](#complete-item--zombie-tables)
- [Technical Architecture](#technical-architecture)
- [Note to OnHit Studio](#note-to-onhit-studio)
- [License](#license)

---

## Download & Install

Download the directly installable signed APK (`TheyAreComing_1.30.1_Mod.apk`) from the [latest GitHub release](https://github.com/Partypixelparty/TheyAreComing-Mod/releases/latest) or build it yourself using [BUILDING.md](BUILDING.md).

1. Uninstall the Play Store build first if installed (custom signing key).
2. Install `TheyAreComing_1.30.1_Mod.apk` on Android 6.0+ (`arm64-v8a`).
3. Launch the game and allow **"Display over other apps"** so the floating **RE-TACCED MOD** button is available.

---

## Cinematic Intro (`Re-TAC`)

![Re-TAC Cinematic Intro Storyboard](docs/images/intro_preview.png)

Every launch opens with a sleek **5.6-second widescreen pixel-art cutscene** rendered natively at `320×180` using *They Are Coming*'s authentic pixel font (`Graph-35-pix`) and a synthesized stereo soundtrack (`retacced_intro.wav`):

- **Widescreen dusk street:** A blackened meteorite streaks down behind the distant St. Jude Orphanage silhouette as pixel zombies begin shuffling across the road.
- **Gunshot & reveal:** A sharp rifle muzzle flash lights the street, ejecting a spinning brass shell onto the asphalt as billowing pixel smoke clears to reveal the blood-red, black-outlined **`Re-TAC`** title dripping slowly down the frame.
- **Unity-safe & skippable:** Runs in an isolated Android Activity (`ReTaccedIntroActivity`) before Unity/FMOD initializes, releases audio cleanly, supports instant tap-to-skip, and can be toggled or replayed anytime from the mod menu.

---

## World Lore (`Anomaly-00` & Vault Site-09)

> Full archive in **[lore/LORE_BIBLE.md](lore/LORE_BIBLE.md)** and readable in-game via the **Lore** button inside the mod menu.

Neither the pathogen nor the power behind Dr. Reedham's experimental prototypes came from Earth. Years before Day 1, a cold, blackened meteorite — **Anomaly-00** — struck the ash flats north of town. Dr. Reedham sealed it beneath the abandoned **St. Jude Orphanage** (**Vault Site-09**). When its containment glass cracked, dormant off-world spores triggered the outbreak, while shaved fragments of the stone fueled Reedham's cloning lab and ten classified **TAC Vault** weapon prototypes (**Helios-50 Railgun**, **Hyperion-X Pulse**, **Titan-108 AMR**, and more).

When quarantine collapsed, an evacuation convoy tried to move Reedham's vault pods alongside police, fire, and reserve armory crates down Highway 9. The convoy fell when a live shard ruptured inside Commander Vance's armored truck, leaving him trapped inside his battle-scarred dark-crimson EOD armor as the **Overlord Dreadnought**. Every day you survive, scavengers recover more real-world firearms, emergency gear, surplus weapons, and TAC Vault pods from the fallen perimeter.

---

## Mod Menu & Field Codex

![RE-TACCED Mod Menu and Content Breakdown](docs/images/mod_menu_preview.png)

- **37 live toggles & actions** across **Shop**, **Combat**, **Player**, **World**, **Settings**, and the in-game **Site-09 Field Codex** (`Lore`).
- All gameplay cheats default to **OFF** (only **Ad-Free** defaults to **ON**) so vanilla progression is preserved out of the box.
- Dockable, resizable floating overlay with opacity slider (`40%–100%`), one-tap presets, undo, and persistent config.

---

## 111 Hand-Crafted Entities

Every single sprite across all **111 entities** is hand-pixelled from scratch, visually audited, and unified to **true native `PPU=16` pixel density** with calibrated matte *They Are Coming* color grading (**zero mixels** next to vanilla weapons, hands, and zombies) — including **5 completely original, custom-animated Endgame items** powered by 7 bespoke Unity `AnimationClip`s (`m_DenseClip`).

| Category | Count | Highlights |
| --- | ---: | --- |
| **Animated Endgame Apex** | **5** | **Custom ARM64/C mechanics + custom Idle/Reload/Melee clips:** *Hydra-800* (dynamic `1400→3400` RPM spin-up + armor shred), *Valkyrie Arc-Bow* (3-target EMP Chain-Arc + `2.2s` stun), *Ragnarok* (6-target thermobaric shockwave + armor strip + burn), *Aetherion* (beam charge `38→62` + stasis + 5-hit void collapse), *Eclipse Void-Blade* (`+18` Void Siphon armor lifesteal + 2-target ranged crimson shockwave) |
| **Firearms & Bows (Total)** | **50** | 4 Endgame + 10 TAC Vault + 12 Elite + 24 real-world classics |
| **Melee Weapons (Total)** | **21** | *Eclipse Void-Blade* + 20 hand-pixelled blades, axes & breaching tools |
| **Combat Suits** | **12** | *Highway Scavenger Coat, Firefighter Turnout Gear, Ghillie Sniper Suit, SWAT Riot Armor, Paramedic Trauma Rig, Military CBRN Suit, GIGN Tactical Suit, Powered Exo Frame, Altyn Heavy Armor, Nightwatch Ballistic Suit, Bomb Disposal EOD-9, Bastion EOD Juggernaut* |
| **Tactical Tools** | **14** | *MRE Ration Pack, Barbed Wire Roll, Road Flare, M67 Frag Grenade, M84 Stun Grenade, Tactical Walkie-Talkie, M18A1 Claymore, C4 Satchel Charge, Steel Caltrop Pouch, Tactical Wrist Pad, Serrated Bear Trap, Industrial Floor Saw, Thermite Breach Charge, Artillery Signal Flare* |
| **Pets & Support** | **3** | Sable German Shepherd K9 **Rex**, **Hawkeye Recon Drone**, and **Heavy Auto-Mortar** |
| **Outbreak Zombies** | **11** | *Highway Walker, Infected Paramedic, Quarantine Sprinter, Outbreak Biker, Foundry Fireman, Feral K9 Hound, SWAT Breacher, Perimeter Trooper, Riot Shield Officer, CBRN Spitter*, and the **Overlord Dreadnought** apex boss (`1050 HP`) |
| **Custom Audio** | **66 + Intro** | FMOD-verified FSB5 PCM16 clips + stereo cinematic intro audio |

### Visual Showcases

#### All 50 Hand-Pixelled Weapons (4 Endgame + 10 TAC Vault + 12 Elite + 24 Real-World)
![All 50 handcrafted weapons](docs/images/weapons_showcase.png)

#### All 21 Hand-Pixelled Melee Weapons & 14 Tactical Tools
![All 21 melee weapons and 14 tactical tools](docs/images/melee_tools_showcase.png)

#### All 12 Realistic Combat Suits & 3 Pets / Support Units
![All 12 combat suits and 3 pets](docs/images/suits_pets_showcase.png)

#### All 11 Realistic, Gritty, Lore-Integrated Zombies & Apex Boss
![All 11 outbreak zombies and Overlord Dreadnought](docs/images/zombies_showcase.png)

---

### Complete Item & Zombie Tables

Expand any section below to inspect every entity's final sprite, unlock day, price, absolute stats, and clean in-game description — or view the full page at **[docs/ITEMS_CATALOG.md](docs/ITEMS_CATALOG.md)**.

<details open>
<summary><strong>Custom-Animated Endgame Apex Prototypes — 5 Original Items</strong></summary>

| Sprite | Name | Day | Cost | Stats | Description |
|:---:|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expeghydra.png" alt="Hydra-800 Rotary Cannon" height="36"> | **Hydra-800 Rotary Cannon** | D25 | $32,000 | DMG **11.5** · CAP **240** · RPM **2600.0** · PEN **210.0** | Six-barrel rotary cannon that dynamically spins up from 1,400 to 3,400 RPM while firing and shreds zombie armor every 3rd hit. |
| <img src="docs/images/sprites/items_expegvalkyrie.png" alt="Valkyrie Arc-Bow" height="36"> | **Valkyrie Arc-Bow** | D28 | $39,500 | DMG **18.5** · CAP **1** · RPM **165.0** · PEN **420.0** | Electromagnetic obsidian warbow with flexing limbs. Arrows trigger EMP Chain-Arc lightning across 3 nearby zombies with 2.2s stun. |
| <img src="docs/images/sprites/items_expegragnarok.png" alt="Ragnarok Siege Launcher" height="36"> | **Ragnarok Siege Launcher** | D30 | $44,000 | DMG **950.0** · CAP **1** · RPM **72.0** · PEN **550.0** | Tandem thermobaric siege launcher. Direct impacts unleash a 6-target overpressure shockwave that strips armor and ignites hordes. |
| <img src="docs/images/sprites/items_expegaetherion.png" alt="Aetherion Singularity Cannon" height="36"> | **Aetherion Singularity Cannon** | D32 | $48,000 | DMG **38.0** · CAP **120** · RPM **480.0** · PEN **650.0** | Anomaly-00 beam cannon. Sustained fire overcharges damage (38->62), locks targets in stasis, and triggers a 5-hit void collapse. |
| <img src="docs/images/sprites/items_expegeclipse.png" alt="Eclipse Void-Blade" height="36"> | **Eclipse Void-Blade** | D34 | $46,000 | DMG **72.0** · RNG **1.35** · KB **210.0** | Meteorite-alloy warblade with custom 3-clip stance. Cleaves siphon +18 suit armor and fire a crimson shockwave through 2 zombies. |

</details>

<details>
<summary><strong>Real-World Firearms — 24 New Weapons</strong></summary>

| Sprite | Name | Day | Cost | Stats | Description |
|:---:|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_exprwpython.png" alt="Colt Python .357" height="36"> | **Colt Python .357** | D2 | $950 | DMG **9.8** · CAP **6** · RPM **310.0** · PEN **115.0** | Classic blued-steel .357 Magnum revolver with ventilated barrel rib and walnut grips. Smooth trigger and crisp stopping power. |
| <img src="docs/images/sprites/items_exprwm9a3.png" alt="Beretta M9A3" height="36"> | **Beretta M9A3** | D1 | $480 | DMG **4.5** · CAP **17** · RPM **840.0** · PEN **32.0** | Flat dark earth 9mm service pistol with threaded barrel and 17-round magazine. Dependable backup found at evacuation posts. |
| <img src="docs/images/sprites/items_exprwusp45.png" alt="USP .45 Tactical" height="36"> | **USP .45 Tactical** | D2 | $780 | DMG **6.4** · CAP **12** · RPM **680.0** · PEN **52.0** | Matte-black .45 ACP tactical pistol with raised suppressor sights and threaded muzzle. Heavy slugs stagger rushing infected. |
| <img src="docs/images/sprites/items_exprwskorpion.png" alt="Skorpion vz. 61" height="36"> | **Skorpion vz. 61** | D3 | $1,150 | DMG **3.6** · CAP **20** · RPM **950.0** · PEN **28.0** | Compact Cold War machine pistol with top-folding wire stock and walnut grip. Blistering close-quarters rate of fire. |
| <img src="docs/images/sprites/items_exprwmp7.png" alt="MP7A1" height="36"> | **MP7A1** | D6 | $2,350 | DMG **5.4** · CAP **40** · RPM **950.0** · PEN **88.0** | German 4.6mm personal defense weapon with folding foregrip and 40-round feed. High-velocity rounds zip straight through vests. |
| <img src="docs/images/sprites/items_exprwump45.png" alt="UMP-45" height="36"> | **UMP-45** | D4 | $1,650 | DMG **6.2** · CAP **25** · RPM **650.0** · PEN **52.0** | Boxy polymer .45 ACP submachine gun with side-folding stock. Controllable 650 RPM fire delivers heavy close-range knockback. |
| <img src="docs/images/sprites/items_exprwppsh41.png" alt="PPSh-41" height="36"> | **PPSh-41** | D5 | $2,100 | DMG **4.6** · CAP **35** · RPM **980.0** · PEN **42.0** | Iconic birch-stocked WWII submachine gun with perforated cooling jacket. Sprays 7.62 Tokarev rounds at nearly 1,000 RPM. |
| <img src="docs/images/sprites/items_exprwsks.png" alt="SKS Carbine" height="36"> | **SKS Carbine** | D4 | $1,550 | DMG **10.8** · CAP **10** · RPM **420.0** · PEN **135.0** | Semi-automatic 7.62x39 carbine with chestnut wood stock and folding steel bayonet. Rugged, accurate, and easy to maintain. |
| <img src="docs/images/sprites/items_exprwenfield.png" alt="Lee-Enfield No.4" height="36"> | **Lee-Enfield No.4** | D5 | $1,850 | DMG **17.5** · CAP **10** · RPM **195.0** · PEN **215.0** | Full-wood .303 British bolt-action rifle with brass buttplate and 10-round magazine. Fast bolt throw and punishing rifle rounds. |
| <img src="docs/images/sprites/items_exprwwin94.png" alt="Winchester 1894" height="36"> | **Winchester 1894** | D3 | $1,350 | DMG **14.2** · CAP **7** · RPM **230.0** · PEN **165.0** | Classic walnut-and-blued-steel .30-30 lever-action carbine. Slim, quick-handling, and still lethal decades after leaving the factory. |
| <img src="docs/images/sprites/items_exprwg36c.png" alt="G36C" height="36"> | **G36C** | D8 | $2,950 | DMG **6.9** · CAP **30** · RPM **780.0** · PEN **108.0** | Compact polymer 5.56 carbine with full top carry rail and folding stock. Crisp handling for tight street barricades. |
| <img src="docs/images/sprites/items_exprwfnfal.png" alt="FN FAL" height="36"> | **FN FAL** | D11 | $4,650 | DMG **12.4** · CAP **20** · RPM **650.0** · PEN **225.0** | Cold War 7.62 NATO battle rifle with OD green handguard and long flash hider. Heavy full-power rounds punch through multiple targets. |
| <img src="docs/images/sprites/items_exprwfamas.png" alt="FAMAS F1" height="36"> | **FAMAS F1** | D9 | $3,400 | DMG **6.6** · CAP **25** · RPM **940.0** · PEN **105.0** | French 5.56 bullpup rifle with signature carry handle and rapid 940 RPM cycle rate. Compact frame with full rifle velocity. |
| <img src="docs/images/sprites/items_exprwasval.png" alt="AS VAL" height="36"> | **AS VAL** | D12 | $5,200 | DMG **10.2** · CAP **20** · RPM **880.0** · PEN **195.0** | Integrally suppressed 9x39mm rifle with dark plum handguard. Heavy subsonic armor-piercing rounds cut down armored targets quietly. |
| <img src="docs/images/sprites/items_exprwm14ebr.png" alt="M14 EBR" height="36"> | **M14 EBR** | D13 | $5,800 | DMG **14.5** · CAP **20** · RPM **460.0** · PEN **255.0** | Stainless-chassis 7.62 designated marksman rifle with top scope and ventilated rail. Rapid semi-auto precision at long range. |
| <img src="docs/images/sprites/items_exprwspas12.png" alt="SPAS-12" height="36"> | **SPAS-12** | D9 | $3,850 | DMG **7.0** · CAP **8** · RPM **190.0** · PEN **105.0** | Italian dual-mode 12-gauge combat shotgun with perforated heatshield and top-folding steel stock. Devastating at close range. |
| <img src="docs/images/sprites/items_exprwithaca.png" alt="Ithaca 37 Trench" height="36"> | **Ithaca 37 Trench** | D3 | $1,250 | DMG **5.8** · CAP **5** · RPM **165.0** · PEN **55.0** | Bottom-ejecting 12-gauge trench shotgun with perforated barrel shroud and ribbed walnut pump. Slam-fires fast when cornered. |
| <img src="docs/images/sprites/items_exprwwin1887.png" alt="Winchester 1887" height="36"> | **Winchester 1887** | D4 | $1,600 | DMG **6.8** · CAP **5** · RPM **150.0** · PEN **70.0** | Shortened walnut-grip lever-action 12-gauge shotgun. Wide buckshot spread clears doorways and alleyways in a hurry. |
| <img src="docs/images/sprites/items_exprwsaiga12k.png" alt="Saiga-12K Tactical" height="36"> | **Saiga-12K Tactical** | D14 | $6,400 | DMG **6.6** · CAP **10** · RPM **285.0** · PEN **115.0** | AK-pattern semi-auto 12-gauge shotgun with ported brake, red-dot optic, and 10-round box magazines for rapid reloads. |
| <img src="docs/images/sprites/items_exprwrpd.png" alt="RPD Machine Gun" height="36"> | **RPD Machine Gun** | D12 | $6,900 | DMG **8.6** · CAP **100** · RPM **720.0** · PEN **155.0** | Classic belt-fed 7.62x39 light machine gun with walnut stock and 100-round olive belt drum. Built for sustained barricade defense. |
| <img src="docs/images/sprites/items_exprwmg3.png" alt="MG3" height="36"> | **MG3** | D17 | $11,800 | DMG **9.8** · CAP **120** · RPM **1120.0** · PEN **210.0** | Ferocious 7.62 NATO general-purpose machine gun with perforated shroud and 1,120 RPM cyclic rate. Saws entire waves in half. |
| <img src="docs/images/sprites/items_exprwsvd.png" alt="SVD Dragunov" height="36"> | **SVD Dragunov** | D14 | $7,800 | DMG **28.0** · CAP **10** · RPM **280.0** · PEN **480.0** | Semi-automatic 7.62x54R sniper rifle with skeleton walnut stock and PSO-1 scope. Fast follow-up shots pick off specials from afar. |
| <img src="docs/images/sprites/items_exprwm200.png" alt="CheyTac M200" height="36"> | **CheyTac M200** | D20 | $26,500 | DMG **62.0** · CAP **7** · RPM **165.0** · PEN **1350.0** | Tan .408 CheyTac Intervention anti-materiel rifle with fluted heavy barrel. Extreme penetration cuts cleanly through boss armor. |
| <img src="docs/images/sprites/items_exprwm202.png" alt="M202 FLASH" height="36"> | **M202 FLASH** | D19 | $24,000 | DMG **44.0** · CAP **4** · RPM **120.0** · PEN **320.0** | Four-tube incendiary rocket launcher. Rockets ignite clustered infected in a 4-second napalm burn DoT. |

</details>

<details>
<summary><strong>TAC Vault Prototypes — 10 Weapons</strong></summary>

| Sprite | Name | Day | Cost | Stats | Description |
|:---:|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_tacvortex.png" alt="MK-9 Viper Carbine" height="36"> | **MK-9 Viper Carbine** | D9 | $2,600 | DMG **14.0** · CAP **30** · RPM **720.0** · PEN **220.0** | Suppressed OD carbine recovered from the locked orphanage bunker. Fitted with a crisp optic and 30-round armor-piercing magazines. |
| <img src="docs/images/sprites/items_tacbreach.png" alt="Riot-X12 Flak Cannon" height="36"> | **Riot-X12 Flak Cannon** | D5 | $1,950 | DMG **12.0** · CAP **8** · RPM **240.0** · PEN **140.0** | Heavy containment shotgun built for cellar breaches beneath St. Jude. Fires 4-gauge flak hulls that shred rushing packs. |
| <img src="docs/images/sprites/items_tacaegis.png" alt="Vulcan-7 SAW" height="36"> | **Vulcan-7 SAW** | D11 | $3,900 | DMG **8.5** · CAP **160** · RPM **940.0** · PEN **180.0** | Titanium suppression SAW unbolted from the underground blast gate. Feeds a 160-round tracer belt at 940 RPM. |
| <img src="docs/images/sprites/items_tacrail.png" alt="Helios-50 Railgun" height="36"> | **Helios-50 Railgun** | D10 | $3,400 | DMG **32.0** · CAP **10** · RPM **195.0** · PEN **750.0** | Dr. Reedham's off-world capacitor railgun. Taps a shielded meteorite shard to hurl tungsten slugs straight through riot armor. |
| <img src="docs/images/sprites/items_tacspectre.png" alt="Spectre-9K PDW" height="36"> | **Spectre-9K PDW** | D7 | $2,100 | DMG **7.0** · CAP **60** · RPM **1150.0** · PEN **130.0** | Whisper-suppressed graphite PDW issued to perimeter containment teams. Dumps 60 rounds at 1,150 RPM with minimal recoil. |
| <img src="docs/images/sprites/items_tacwraith.png" alt="Wraith-44 Vector" height="36"> | **Wraith-44 Vector** | D6 | $2,250 | DMG **9.0** · CAP **45** · RPM **1280.0** · PEN **120.0** | Counter-recoil desert SMG carried by basement security guards. Blistering 1,280 RPM burst rate clears close lanes instantly. |
| <img src="docs/images/sprites/items_tactitan.png" alt="Titan-108 AMR" height="36"> | **Titan-108 AMR** | D16 | $4,800 | DMG **55.0** · CAP **12** · RPM **165.0** · PEN **950.0** | Heavy anti-materiel cannon salvaged from an overturned containment truck. Built to crack Overlord juggernaut plating. |
| <img src="docs/images/sprites/items_tacphantom.png" alt="Phantom-VSS Blackout" height="36"> | **Phantom-VSS Blackout** | D8 | $2,950 | DMG **18.0** · CAP **24** · RPM **520.0** · PEN **320.0** | Subsonic night-watch DMR from Reedham's vault. Drops toxic spitters silently before their shrieks draw a larger horde. |
| <img src="docs/images/sprites/items_tacnova.png" alt="Nova-12 Drum Auto" height="36"> | **Nova-12 Drum Auto** | D9 | $3,300 | DMG **10.0** · CAP **24** · RPM **340.0** · PEN **160.0** | Full-auto drum shotgun engineered to clear flooded decontamination tunnels beneath the old orphanage. |
| <img src="docs/images/sprites/items_tachyperion.png" alt="Hyperion-X Pulse" height="36"> | **Hyperion-X Pulse** | D12 | $4,200 | DMG **19.0** · CAP **40** · RPM **680.0** · PEN **420.0** | Reverse-engineered from the blackened meteorite core in Site-09. Fires unstable violet energy pulses with no brass required. |

</details>

<details>
<summary><strong>Elite Tactical Firearms & Bow — 12 Weapons</strong></summary>

| Sprite | Name | Day | Cost | Stats | Description |
|:---:|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expp9.png" alt="Kestrel-9 Tactical" height="36"> | **Kestrel-9 Tactical** | D1 | $550 | DMG **4.8** · CAP **19** · RPM **820.0** · PEN **35.0** | Compensated matte-graphite 9mm pistol with red-dot optic and tritium night sights. Pulled from a locked patrol captain's safe. |
| <img src="docs/images/sprites/items_expsheriff.png" alt="M870 Police" height="36"> | **M870 Police** | D2 | $900 | DMG **5.2** · CAP **6** · RPM **135.0** · PEN **45.0** | Blued steel 12-gauge police pump with perforated heatshield and side-saddle shells. Held the south bridge on Night 1. |
| <img src="docs/images/sprites/items_expchicago.png" alt="Chicago Typewriter" height="36"> | **Chicago Typewriter** | D4 | $1,950 | DMG **5.2** · CAP **42** · RPM **810.0** · PEN **40.0** | Blued finned-barrel submachine gun with rich walnut stock and 42-round feed. Liberated from the City Museum vault. |
| <img src="docs/images/sprites/items_expbasilisk.png" alt="Basilisk .50 AE" height="36"> | **Basilisk .50 AE** | D5 | $2,200 | DMG **12.5** · CAP **8** · RPM **390.0** · PEN **175.0** | Brushed-stainless .50 AE long-slide with ventilated barrel and fiber-optic sight. Punches clean through armored skulls. |
| <img src="docs/images/sprites/items_expgoliath.png" alt="Goliath .500 Hunter" height="36"> | **Goliath .500 Hunter** | D7 | $2,500 | DMG **16.0** · CAP **5** · RPM **260.0** · PEN **260.0** | Ported .500 magnum revolver with rosewood grip and scoped rail. Built for grizzlies—now built to stop armored brutes. |
| <img src="docs/images/sprites/items_expfalcon.png" alt="Falcon-C4 Operator" height="36"> | **Falcon-C4 Operator** | D9 | $3,100 | DMG **7.2** · CAP **34** · RPM **810.0** · PEN **115.0** | Coyote-tan M-LOK carbine with holographic sight and 34-round windowed magazine. Reliable workhorse from the Highway 9 blockade. |
| <img src="docs/images/sprites/items_expmarauder.png" alt="Marauder M4 Combat" height="36"> | **Marauder M4 Combat** | D9 | $4,200 | DMG **6.4** · CAP **7** · RPM **210.0** · PEN **90.0** | Desert-tan semi-auto combat 12-gauge with skeleton stock and micro red-dot. Rapid gas cycling shreds charging swarms. |
| <img src="docs/images/sprites/items_expural.png" alt="Ural-74M Recon" height="36"> | **Ural-74M Recon** | D10 | $2,850 | DMG **8.8** · CAP **32** · RPM **660.0** · PEN **145.0** | Modernized steel rifle with dark plum polymer furniture, side optic, and bakelite magazine. Runs filthy and hits hard. |
| <img src="docs/images/sprites/items_expironwall.png" alt="Ironwall-240 GPMG" height="36"> | **Ironwall-240 GPMG** | D13 | $7,400 | DMG **9.2** · CAP **120** · RPM **800.0** · PEN **185.0** | Heavy sand-shrouded 120-round belt-fed machine gun dismounted from a stranded convoy turret ring. Pure lane denial. |
| <img src="docs/images/sprites/items_expravenbow.png" alt="Raven Carbon Bow" height="36"> | **Raven Carbon Bow** | D7 | $2,400 | DMG **9.5** · CAP **1** · RPM **140.0** · PEN **55.0** | Matte-carbon compound bow with tuned cams and tungsten broadheads. Whisper-quiet arrows that drive deep without alerting herds. |
| <img src="docs/images/sprites/items_expironclad.png" alt="Ironclad .50 BMG" height="36"> | **Ironclad .50 BMG** | D22 | $31,000 | DMG **68.0** · CAP **10** · RPM **175.0** · PEN **1450.0** | Forged-steel .50 BMG anti-materiel rifle with shark-gill muzzle brake and long-range scope. Built to drop heavy juggernauts. |
| <img src="docs/images/sprites/items_expdragon.png" alt="M2 Incinerator" height="36"> | **M2 Incinerator** | D35 | $36,500 | DMG **5.4** · CAP **65** · RPM **560.0** · PEN **420.0** | Weathered crimson twin-tank flamethrower built for decontamination sweeps. Purges dense infected swarms in seconds. |

</details>

<details>
<summary><strong>Melee Weapons — 20 Items</strong></summary>

| Sprite | Name | Day | Cost | Stats | Description |
|:---:|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_exppryking.png" alt="Heavy Prybar" height="36"> | **Heavy Prybar** | D1 | $420 | DMG **14.0** · RNG **0.55** · KB **68.0** | Forged steel wrecking bar pulled from an abandoned rescue engine. Cracks barricaded supply crates and skulls alike. |
| <img src="docs/images/sprites/items_expbowie.png" alt="Bowie Knife" height="36"> | **Bowie Knife** | D3 | $1,200 | DMG **25.0** · RNG **0.56** · KB **18.0** | Sawback clip-point combat bowie with brass guard and stacked leather hilt. Fast, surgical backup steel. |
| <img src="docs/images/sprites/items_expforgemaul.png" alt="Anvil Sledge" height="36"> | **Anvil Sledge** | D5 | $1,050 | DMG **21.0** · RNG **0.4** · KB **260.0** | Copper-collared steel maul pulled from a foundry floor. Sends rushing walkers tumbling backward in heaps. |
| <img src="docs/images/sprites/items_expbearded.png" alt="Bearded Axe" height="36"> | **Bearded Axe** | D8 | $2,300 | DMG **27.0** · RNG **0.42** · KB **82.0** | Hooked carbon-steel bearded axe on rawhide-wrapped ash. Hooks riot shields aside before delivering a heavy chop. |
| <img src="docs/images/sprites/items_expripper.png" alt="Hazard Ripper Saw" height="36"> | **Hazard Ripper Saw** | D12 | $4,200 | DMG **38.0** · RNG **0.88** · KB **95.0** | Olive two-stroke timber saw with extended toothed bar. Loud, messy, and unstoppable in a tight choke point. |
| <img src="docs/images/sprites/items_expodachi.png" alt="Crimson Odachi" height="36"> | **Crimson Odachi** | D19 | $17,500 | DMG **48.0** · RNG **1.12** · KB **65.0** | Crimson-lacquered great katana kept in Dr. Reedham's locked study. Sweeping reach and clean decapitations. |
| <img src="docs/images/sprites/items_expobsidian.png" alt="Obsidian Resonance Blade" height="36"> | **Obsidian Resonance Blade** | D26 | $21,000 | DMG **56.0** · RNG **1.3** · KB **185.0** | Dark carbon blade veined with faint meteorite alloy along its fuller. Hums softly whenever heavy infected draw near. |
| <img src="docs/images/sprites/items_exphalberd.png" alt="Steel Halberd" height="36"> | **Steel Halberd** | D30 | $20,500 | DMG **42.0** · RNG **1.05** · KB **95.0** | Reinforced steel poleaxe combining spear tip, curved axe bit, and armor hook. Keeps armored infected well outside bite range. |
| <img src="docs/images/sprites/items_exprwkabar.png" alt="Ka-Bar USMC" height="36"> | **Ka-Bar USMC** | D1 | $680 | DMG **20.0** · RNG **0.52** · KB **16.0** | Parkerized USMC fighting knife with stacked leather washer grip. Lightweight, razor-sharp, and built to endure anything. |
| <img src="docs/images/sprites/items_exprwbat.png" alt="Aluminum Bat" height="36"> | **Aluminum Bat** | D1 | $360 | DMG **13.0** · RNG **0.58** · KB **125.0** | Brushed alloy baseball bat with taped grip. Rings loud on impact and knocks charging runners flat on their backs. |
| <img src="docs/images/sprites/items_exprwhalligan.png" alt="Fireman's Halligan" height="36"> | **Fireman's Halligan** | D2 | $620 | DMG **17.0** · RNG **0.6** · KB **84.0** | Forged firefighter forcible-entry bar uniting adze, blade, and tapered pike. Tears through doors and armored helmets. |
| <img src="docs/images/sprites/items_exprwetool.png" alt="Combat E-Tool" height="36"> | **Combat E-Tool** | D3 | $880 | DMG **19.0** · RNG **0.64** · KB **95.0** | Olive-drab military folding entrenching shovel with sharpened serrated edge. Dig trenches by day, split skulls by night. |
| <img src="docs/images/sprites/items_exprwkukri.png" alt="Kukri Machete" height="36"> | **Kukri Machete** | D4 | $1,450 | DMG **26.0** · RNG **0.58** · KB **42.0** | Forward-curved Nepalese Gurkha blade with brass bolster and rosewood handle. Weight-forward balance slices deep with every swing. |
| <img src="docs/images/sprites/items_exprwboltcut.png" alt="Bolt Cutters" height="36"> | **Bolt Cutters** | D4 | $1,100 | DMG **22.0** · RNG **0.52** · KB **58.0** | Heavy twin-jaw industrial bolt cutters with crimson steel handles. Snaps padlocks, chain-link fences, and bones. |
| <img src="docs/images/sprites/items_exprwfireaxe.png" alt="Fire Axe" height="36"> | **Fire Axe** | D6 | $1,950 | DMG **29.0** · RNG **0.56** · KB **92.0** | Classic red pick-head fire axe with polished steel bit and hickory haft. Reliable heavy chopping power from the first outbreak. |
| <img src="docs/images/sprites/items_exprwiceaxe.png" alt="Ice Axe" height="36"> | **Ice Axe** | D6 | $1,650 | DMG **26.0** · RNG **0.54** · KB **74.0** | Serrated steel alpine pick and adze on an anodized alloy shaft. Punches cleanly through riot visors and bike helmets. |
| <img src="docs/images/sprites/items_exprwmace.png" alt="Trench Mace" height="36"> | **Trench Mace** | D7 | $2,150 | DMG **28.0** · RNG **0.48** · KB **220.0** | Studded forged-iron trench club mounted on a scarred ash handle. Brutal close-quarters knockback with zero edge to dull. |
| <img src="docs/images/sprites/items_exprwsledge.png" alt="Sledgehammer" height="36"> | **Sledgehammer** | D10 | $3,400 | DMG **36.0** · RNG **0.72** · KB **310.0** | Twelve-pound cast-iron octagonal demolition hammer on a long hickory handle. Crushes armor and launches swarms backward. |
| <img src="docs/images/sprites/items_exprwkatana.png" alt="Shirasaya Katana" height="36"> | **Shirasaya Katana** | D15 | $8,900 | DMG **42.0** · RNG **0.98** · KB **52.0** | Mirror-polished curved steel katana fitted in clean pale magnolia wood. Effortless balance and lethal slashing speed. |
| <img src="docs/images/sprites/items_exprwnaginata.png" alt="Naginata" height="36"> | **Naginata** | D14 | $6,200 | DMG **34.0** · RNG **1.15** · KB **72.0** | Long lacquered walnut polearm tipped with a curved steel blade. Sweeps crowds back from well behind the front line. |
| <img src="docs/images/sprites/items_expegeclipse.png" alt="Eclipse Void-Blade" height="36"> | **Eclipse Void-Blade** | D34 | $46,000 | DMG **72.0** · RNG **1.35** · KB **210.0** | Meteorite-alloy warblade with custom 3-clip stance. Cleaves siphon +18 suit armor and fire a crimson shockwave through 2 zombies. |

</details>

<details>
<summary><strong>Combat Suits — 12 Items</strong></summary>

| Sprite | Name | Day | Cost | Stats | Description |
|:---:|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expscavenger.png" alt="Highway Scavenger Coat" height="36"> | **Highway Scavenger Coat** | D1 | $380 | ARM **60.0** · STR **+0.5** · SPD **0.12** · V-RES **10%** | Patched leather-and-canvas coat stitched together from roadside gear. Nimble, light, and shrugs off early bites. |
| <img src="docs/images/sprites/items_expprecinct.png" alt="SWAT Riot Armor" height="36"> | **SWAT Riot Armor** | D7 | $2,100 | ARM **475.0** · STR **+0.5** · SPD **-0.05** · V-RES **25%** | Matte-navy ballistic riot uniform with smoked visor helmet and shin guards. Dependable protection against street mobs. |
| <img src="docs/images/sprites/items_expcbrn.png" alt="Military CBRN Suit" height="36"> | **Military CBRN Suit** | D10 | $3,200 | ARM **375.0** · STR **+0.5** · SPD **0.04** · V-RES **99%** | Sealed woodland chemical suit with dual-filter gas mask. Virtually immune to corrosive zombie bile and spore clouds. |
| <img src="docs/images/sprites/items_exptitanexo.png" alt="Powered Exo Frame" height="36"> | **Powered Exo Frame** | D15 | $11,500 | ARM **620.0** · STR **+7.5** · SPD **0.05** · V-RES **30%** | Industrial gunmetal hydraulic exosuit with powered limb actuators. Massive strength boost for carrying heavy cannons. |
| <img src="docs/images/sprites/items_expnightwatch.png" alt="Nightwatch Ballistic Suit" height="36"> | **Nightwatch Ballistic Suit** | D18 | $12,000 | ARM **820.0** · STR **+1.0** · SPD **-0.18** · V-RES **50%** | Matte-slate night-ops armor with low-light visor and ceramic chest plates. Built for long nighttime holds. |
| <img src="docs/images/sprites/items_expbastion.png" alt="Bastion EOD Juggernaut" height="36"> | **Bastion EOD Juggernaut** | D28 | $21,500 | ARM **1520.0** · STR **+1.5** · SPD **-1.1** · V-RES **45%** | Coyote-tan heavy juggernaut armor—the sister suit to the Overlord's cursed rig, safely scrubbed before deployment. |
| <img src="docs/images/sprites/items_exprwfire.png" alt="Firefighter Turnout Gear" height="36"> | **Firefighter Turnout Gear** | D2 | $650 | ARM **135.0** · STR **+0.5** · SPD **0.02** · V-RES **35%** | Thick charcoal Nomex bunker coat with reflective trim and red turnout helmet. Shrugs off heat, bites, and debris. |
| <img src="docs/images/sprites/items_exprwghillie.png" alt="Ghillie Sniper Suit" height="36"> | **Ghillie Sniper Suit** | D5 | $1,450 | ARM **165.0** · STR **+0.5** · SPD **0.22** · V-RES **20%** | Shredded moss-and-burlap sniper camouflage cloak. Feather-light mobility lets you kite fast sprinters with ease. |
| <img src="docs/images/sprites/items_exprwmedic.png" alt="Paramedic Trauma Rig" height="36"> | **Paramedic Trauma Rig** | D8 | $1,950 | ARM **225.0** · STR **+0.5** · SPD **0.1** · V-RES **85%** | Navy EMT field uniform with red trauma pouch and medical respirator. Light, fast, and heavily resistant to bio-bile. |
| <img src="docs/images/sprites/items_exprwgign.png" alt="GIGN Tactical Suit" height="36"> | **GIGN Tactical Suit** | D12 | $4,600 | ARM **590.0** · STR **+0.8** · SPD **-0.08** · V-RES **35%** | Midnight-navy assault coveralls paired with a heavy lowered-visor ballistic helmet and reinforced plate carrier. |
| <img src="docs/images/sprites/items_exprwaltyn.png" alt="Altyn Heavy Armor" height="36"> | **Altyn Heavy Armor** | D16 | $8,900 | ARM **760.0** · STR **+1.0** · SPD **-0.16** · V-RES **45%** | Olive-titanium Spetsnaz Altyn helmet with lowered armored face shield and heavy ballistic vest. Built for point-blank fights. |
| <img src="docs/images/sprites/items_exprweod9.png" alt="Bomb Disposal EOD-9" height="36"> | **Bomb Disposal EOD-9** | D24 | $17,500 | ARM **1320.0** · STR **+1.2** · SPD **-0.92** · V-RES **50%** | Dark-slate EOD-9 bomb disposal suit with thick blast collar and layered Kevlar plating. Absorbs tremendous punishment. |

</details>

<details>
<summary><strong>Tactical Tools & Gear — 14 Items</strong></summary>

| Sprite | Name | Day | Cost | Stats | Description |
|:---:|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_expcaltrops.png" alt="Steel Caltrop Pouch" height="36"> | **Steel Caltrop Pouch** | D1 | $260 | Power **1.20x** | Canvas pouch of welded four-point steel caltrops. Scatters across asphalt to trip rushing packs cold. |
| <img src="docs/images/sprites/items_expwristpad.png" alt="Tactical Wrist Pad" height="36"> | **Tactical Wrist Pad** | D3 | $1,200 | Power **1.00x** | Rugged wrist terminal synced to the St. Jude relay dish, displaying live wave telemetry on the battlefield. |
| <img src="docs/images/sprites/items_expjawtrap.png" alt="Serrated Bear Trap" height="36"> | **Serrated Bear Trap** | D6 | $1,150 | Power **1.25x** | Heavy spring-steel bear trap with serrated clamping jaws. Locks armored walkers dead in their tracks. |
| <img src="docs/images/sprites/items_expbuzzsaw.png" alt="Industrial Floor Saw" height="36"> | **Industrial Floor Saw** | D9 | $3,500 | Power **1.22x** | High-RPM steel mill disc bolted to guide rails. Slices straight through advancing frontline hordes. |
| <img src="docs/images/sprites/items_expthermite.png" alt="Thermite Breach Charge" height="36"> | **Thermite Breach Charge** | D13 | $1,500 | Power **1.35x** | White-hot AN-M14 thermite charge built to cut rail steel—burns right through dense armored waves. |
| <img src="docs/images/sprites/items_expsmokeflare.png" alt="Artillery Signal Flare" height="36"> | **Artillery Signal Flare** | D14 | $3,100 | Power **1.25x** | Crimson signal flare tuned to the surviving coastal battery. Calls down a devastating artillery barrage on demand. |
| <img src="docs/images/sprites/items_exprwmre.png" alt="MRE Ration Pack" height="36"> | **MRE Ration Pack** | D1 | $320 | Power **1.15x** | Sealed military field ration pouch packed with calories and electrolytes. Restores stamina and health between waves. |
| <img src="docs/images/sprites/items_exprwbarbed.png" alt="Barbed Wire Roll" height="36"> | **Barbed Wire Roll** | D2 | $380 | Power **1.25x** | Spool of sharp steel concertina barbed wire. Unrolls across the lane to tangle and trip charging infected. |
| <img src="docs/images/sprites/items_exprwflare.png" alt="Road Flare" height="36"> | **Road Flare** | D2 | $460 | Power **1.10x** | Emergency red highway flare with magnesium striker cap. Ignites pooled fuel and scorches tightly packed zombies. |
| <img src="docs/images/sprites/items_exprwm67.png" alt="M67 Frag Grenade" height="36"> | **M67 Frag Grenade** | D4 | $750 | Power **1.22x** | Olive-drab US M67 fragmentation grenade with steel safety spoon. Reliable blast radius clears clustered hordes. |
| <img src="docs/images/sprites/items_exprwm84.png" alt="M84 Stun Grenade" height="36"> | **M84 Stun Grenade** | D5 | $680 | Power **1.20x** | Perforated steel M84 stun grenade. Blinding magnesium flash and thunderous bang halt charging packs in place. |
| <img src="docs/images/sprites/items_exprwradio.png" alt="Tactical Walkie-Talkie" height="36"> | **Tactical Walkie-Talkie** | D7 | $1,650 | Power **1.15x** | Rugged handheld tactical walkie-talkie locked to an open emergency channel. Summons timely field support. |
| <img src="docs/images/sprites/items_exprwclaymore.png" alt="M18A1 Claymore" height="36"> | **M18A1 Claymore** | D8 | $1,350 | Power **1.28x** | Curved olive M18A1 directional anti-personnel mine. Projects hundreds of steel bearings straight downrange. |
| <img src="docs/images/sprites/items_exprwc4.png" alt="C4 Satchel Charge" height="36"> | **C4 Satchel Charge** | D11 | $1,950 | Power **1.35x** | M112 block of military C4 plastic explosive with impact blasting cap. High-explosive punch against heavy armor. |

</details>

<details>
<summary><strong>Pets & Support — 3 Units</strong></summary>

| Sprite | Name | Day | Cost | Stats | Description |
|:---:|---|:---:|---:|---|---|
| <img src="docs/images/sprites/items_exprex.png" alt="Rex" height="36"> | **Rex** | D5 | $2,500 | Power **1.20x** | Loyal sable German Shepherd K9 wearing his tactical harness. Fearless lunges keep stragglers off your barricade. |
| <img src="docs/images/sprites/items_exphawkeye.png" alt="Hawkeye Recon Drone" height="36"> | **Hawkeye Recon Drone** | D20 | $25,500 | Power **1.22x** | Steel-blue tactical quad-drone recovered from an overturned convoy truck. Tracks targets with crisp aerial bursts. |
| <img src="docs/images/sprites/items_explongbow.png" alt="Heavy Auto-Mortar" height="36"> | **Heavy Auto-Mortar** | D34 | $39,500 | Power **1.20x** | Olive heavy automated mortar unbolted from the orphanage roof. Rapid indirect shells keep late waves pinned back. |

</details>

<details open>
<summary><strong>Outbreak Infected & Apex Boss — 11 Zombies</strong></summary>

| Sprite | Name | Deploy | Stats | Description |
|:---:|---|:---:|---|---|
| <img src="docs/images/sprites/zombies_expzwalker.png" alt="Highway Walker" height="36"> | **Highway Walker** | D3+ | HP **135.0** · DMG **32.0** · Gold **$50** · SPD **1.0** | Infected commuter still wearing a scuffed open-face highway helmet that deflects glancing headshots. |
| <img src="docs/images/sprites/zombies_expzmedic.png" alt="Infected Paramedic" height="36"> | **Infected Paramedic** | D5+ | HP **120.0** · DMG **32.0** · Gold **$55** · SPD **1.05** · **Spitter** | Fallen EMT overwhelmed during the St. Jude orphanage evacuation. Launches corrosive dark bile from mid-range. |
| <img src="docs/images/sprites/zombies_expzsprinter.png" alt="Quarantine Sprinter" height="36"> | **Quarantine Sprinter** | D6+ | HP **115.0** · DMG **24.0** · Gold **$60** · SPD **3.15** · **Sprinter** | Frenzied quarantine patient who breaks into a full sprint the moment gunfire echoes down the street. |
| <img src="docs/images/sprites/zombies_expzbiker.png" alt="Outbreak Biker" height="36"> | **Outbreak Biker** | D9+ | HP **145.0** · DMG **26.0** · Gold **$70** · SPD **3.55** · **Sprinter** | Fast-charging infected biker shielded by a battered burgundy motorcycle helmet. |
| <img src="docs/images/sprites/zombies_expzfireman.png" alt="Foundry Fireman" height="36"> | **Foundry Fireman** | D11+ | HP **340.0** · DMG **38.0** · Gold **$75** · SPD **2.85** · **Sprinter** · Scale **1.04x** | Soot-blackened heavy rescue firefighter in scorched turnout gear. High durability and relentless forward momentum. |
| <img src="docs/images/sprites/zombies_expzhound.png" alt="Feral K9 Hound" height="36"> | **Feral K9 Hound** | D12+ | HP **95.0** · DMG **26.0** · Gold **$55** · SPD **3.65** · **Feral K9** · Scale **1.02x** | Rabid feral guard hound in a torn tactical harness. Low profile and blistering speed slip past sloppy aim. |
| <img src="docs/images/sprites/zombies_expzswat.png" alt="SWAT Breacher" height="36"> | **SWAT Breacher** | D14+ | HP **240.0** · DMG **44.0** · Gold **$80** · SPD **1.05** · Scale **1.02x** | Fallen SWAT breacher still strapped into matte-navy ceramic chest plates and a ballistic helmet. |
| <img src="docs/images/sprites/zombies_expztrooper.png" alt="Perimeter Trooper" height="36"> | **Perimeter Trooper** | D16+ | HP **230.0** · DMG **42.0** · Gold **$85** · SPD **3.1** · **Sprinter** | Sprinting containment trooper in weathered olive battle dress and plate carrier. Closes distance fast under fire. |
| <img src="docs/images/sprites/zombies_expzshield.png" alt="Riot Shield Officer" height="36"> | **Riot Shield Officer** | D18+ | HP **290.0** · DMG **46.0** · Gold **$95** · SPD **1.0** · Scale **1.02x** | Armored riot officer advancing behind a scarred black-steel ballistic shield. Bring armor penetration or explosives. |
| <img src="docs/images/sprites/zombies_expzcbrn.png" alt="CBRN Spitter" height="36"> | **CBRN Spitter** | D21+ | HP **260.0** · DMG **48.0** · Gold **$100** · SPD **1.02** · **Spitter** · Scale **1.02x** | Fallen hazmat specialist whose ruptured tanks vent corrosive subterranean bile across your defenses. |
| <img src="docs/images/sprites/zombies_expoverlord.png" alt="Overlord Dreadnought" height="36"> | **Overlord Dreadnought** | D10+ | HP **1050.0** · DMG **90.0** · Gold **$350** · SPD **0.88** · Scale **1.22x** | Commander Vance in battle-scarred dark-crimson EOD juggernaut armor, twisted by the Site-09 cellar breach (1050 HP, $350 bounty). |

</details>

---

## Technical Architecture

- **Zero Binary Tampering:** `libil2cpp.so` remains **byte-for-byte identical** to Play Store `1.30.1`. `libmodtac.so` (16 KB ELF page-aligned) verifies every original ARM64 instruction word before patching `68/68` sites and code caves (`0x2439400..0x2439738`) in memory.
- **Reproducible Asset Pipeline:** Multi-bucket 2x HD Unity sprite atlases (`14` weapon, `2` tools, `2` playerbody, `4` DogClaf), dedicated `AnimatorController`s, custom `BulletShell` casings & 3-channel FX, and FMOD-verified FSB5 `.resource` clips (stored uncompressed `ZIP_STORED`) built via `workflow/build_all.py`.
- **Clean Repo Policy:** No copyrighted APKs, `.so` binaries, `.resource` audio, or extracted font binaries are committed.

---

## Note to OnHit Studio

Hey OnHit Studio, if anyone from the team ever stumbles across this repo: I got banned from your Discord server several years ago and honestly can't remember the reason anymore XD. If you feel like unbanning me, I'd love to hang out in the server again, and maybe we could even talk about working together as a dev on something.

---

## License

Licensed under the **GNU General Public License v3.0** — see [LICENSE](LICENSE).

Developed and maintained by **Partypixelparty**.

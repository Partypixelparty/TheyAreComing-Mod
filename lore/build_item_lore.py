# -*- coding: utf-8 -*-
"""Generate lore/item_lore.json — unified Anomaly-00 / Vault Site-09 worldbuilding
for all 106 hand-crafted Re-TAC entities (95 Shop Items + 11 Realistic Zombies).

STRICT RULE:
  - ZERO [Faction], [Sector], [Pod], or [Vault] bracket prefixes in any description!
  - Clean, grounded, immersive in-game descriptions (<= 155 chars) woven naturally
    into the world of They Are Coming.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402

LORE = {
    # =========================================================================
    # 10 TAC VAULT PROTOTYPES (Recovered from Dr. Reedham's Vault Site-09)
    # =========================================================================
    "items/tacvortex": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Suppressed OD carbine recovered from the locked orphanage bunker. Fitted with a crisp optic and 30-round armor-piercing magazines.",
    },
    "items/tacbreach": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Heavy containment shotgun built for cellar breaches beneath St. Jude. Fires 4-gauge flak hulls that shred rushing packs.",
    },
    "items/tacaegis": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Titanium suppression SAW unbolted from the underground blast gate. Feeds a 160-round tracer belt at 940 RPM.",
    },
    "items/tacrail": {
        "faction": "TAC Vault", "origin": "Anomaly-00 Prototype",
        "desc": "Dr. Reedham's off-world capacitor railgun. Taps a shielded meteorite shard to hurl tungsten slugs straight through riot armor.",
    },
    "items/tacspectre": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Whisper-suppressed graphite PDW issued to perimeter containment teams. Dumps 60 rounds at 1,150 RPM with minimal recoil.",
    },
    "items/tacwraith": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Counter-recoil desert SMG carried by basement security guards. Blistering 1,280 RPM burst rate clears close lanes instantly.",
    },
    "items/tactitan": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Heavy anti-materiel cannon salvaged from an overturned containment truck. Built to crack Overlord juggernaut plating.",
    },
    "items/tacphantom": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Subsonic night-watch DMR from Reedham's vault. Drops toxic spitters silently before their shrieks draw a larger horde.",
    },
    "items/tacnova": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Full-auto drum shotgun engineered to clear flooded decontamination tunnels beneath the old orphanage.",
    },
    "items/tachyperion": {
        "faction": "TAC Vault", "origin": "Anomaly-00 Prototype",
        "desc": "Reverse-engineered from the blackened meteorite core in Site-09. Fires unstable violet energy pulses with no brass required.",
    },

    # =========================================================================
    # 12 ELITE FIREARMS & BOW
    # =========================================================================
    "items/expp9": {
        "faction": "Police", "origin": "Patrol Armory",
        "desc": "Compensated matte-graphite 9mm pistol with red-dot optic and tritium night sights. Pulled from a locked patrol captain's safe.",
    },
    "items/expsheriff": {
        "faction": "Police", "origin": "Patrol Cruiser",
        "desc": "Blued steel 12-gauge police pump with perforated heatshield and side-saddle shells. Held the south bridge on Night 1.",
    },
    "items/expchicago": {
        "faction": "Civilian", "origin": "History Museum",
        "desc": "Blued finned-barrel submachine gun with rich walnut stock and 42-round feed. Liberated from the City Museum vault.",
    },
    "items/expbasilisk": {
        "faction": "Tactical", "origin": "Officer Sidearm",
        "desc": "Brushed-stainless .50 AE long-slide with ventilated barrel and fiber-optic sight. Punches clean through armored skulls.",
    },
    "items/expgoliath": {
        "faction": "Civilian", "origin": "Backcountry Cache",
        "desc": "Ported .500 magnum revolver with rosewood grip and scoped rail. Built for grizzlies—now built to stop armored brutes.",
    },
    "items/expfalcon": {
        "faction": "Military", "origin": "Highway Checkpoint",
        "desc": "Coyote-tan M-LOK carbine with holographic sight and 34-round windowed magazine. Reliable workhorse from the Highway 9 blockade.",
    },
    "items/expmarauder": {
        "faction": "Military", "origin": "Convoy Escort",
        "desc": "Desert-tan semi-auto combat 12-gauge with skeleton stock and micro red-dot. Rapid gas cycling shreds charging swarms.",
    },
    "items/expural": {
        "faction": "Military", "origin": "Recon Unit",
        "desc": "Modernized steel rifle with dark plum polymer furniture, side optic, and bakelite magazine. Runs filthy and hits hard.",
    },
    "items/expironwall": {
        "faction": "Military", "origin": "Convoy Guntruck",
        "desc": "Heavy sand-shrouded 120-round belt-fed machine gun dismounted from a stranded convoy turret ring. Pure lane denial.",
    },
    "items/expravenbow": {
        "faction": "Tactical", "origin": "Silent Recon",
        "desc": "Matte-carbon compound bow with tuned cams and tungsten broadheads. Whisper-quiet arrows that drive deep without alerting herds.",
    },
    "items/expironclad": {
        "faction": "Military", "origin": "Heavy Armory",
        "desc": "Forged-steel .50 BMG anti-materiel rifle with shark-gill muzzle brake and long-range scope. Built to drop heavy juggernauts.",
    },
    "items/expdragon": {
        "faction": "Industrial", "origin": "Containment Bay",
        "desc": "Weathered crimson twin-tank flamethrower built for decontamination sweeps. Purges dense infected swarms in seconds.",
    },

    # =========================================================================
    # 24 REAL-WORLD FIREARMS
    # =========================================================================
    "items/exprwpython": {
        "faction": "Police", "origin": "Detective Safe",
        "desc": "Classic blued-steel .357 Magnum revolver with ventilated barrel rib and walnut grips. Smooth trigger and crisp stopping power.",
    },
    "items/exprwm9a3": {
        "faction": "Military", "origin": "National Guard",
        "desc": "Flat dark earth 9mm service pistol with threaded barrel and 17-round magazine. Dependable backup found at evacuation posts.",
    },
    "items/exprwusp45": {
        "faction": "Tactical", "origin": "SWAT Locker",
        "desc": "Matte-black .45 ACP tactical pistol with raised suppressor sights and threaded muzzle. Heavy slugs stagger rushing infected.",
    },
    "items/exprwskorpion": {
        "faction": "Surplus", "origin": "Collector Cache",
        "desc": "Compact Cold War machine pistol with top-folding wire stock and walnut grip. Blistering close-quarters rate of fire.",
    },
    "items/exprwmp7": {
        "faction": "Tactical", "origin": "Security Detail",
        "desc": "German 4.6mm personal defense weapon with folding foregrip and 40-round feed. High-velocity rounds zip straight through vests.",
    },
    "items/exprwump45": {
        "faction": "Police", "origin": "SWAT Van",
        "desc": "Boxy polymer .45 ACP submachine gun with side-folding stock. Controllable 650 RPM fire delivers heavy close-range knockback.",
    },
    "items/exprwppsh41": {
        "faction": "Surplus", "origin": "War Museum",
        "desc": "Iconic birch-stocked WWII submachine gun with perforated cooling jacket. Sprays 7.62 Tokarev rounds at nearly 1,000 RPM.",
    },
    "items/exprwsks": {
        "faction": "Surplus", "origin": "Farmhouse Rack",
        "desc": "Semi-automatic 7.62x39 carbine with chestnut wood stock and folding steel bayonet. Rugged, accurate, and easy to maintain.",
    },
    "items/exprwenfield": {
        "faction": "Surplus", "origin": "Estate Gunroom",
        "desc": "Full-wood .303 British bolt-action rifle with brass buttplate and 10-round magazine. Fast bolt throw and punishing rifle rounds.",
    },
    "items/exprwwin94": {
        "faction": "Civilian", "origin": "Ranch Cabin",
        "desc": "Classic walnut-and-blued-steel .30-30 lever-action carbine. Slim, quick-handling, and still lethal decades after leaving the factory.",
    },
    "items/exprwg36c": {
        "faction": "Tactical", "origin": "Response Team",
        "desc": "Compact polymer 5.56 carbine with full top carry rail and folding stock. Crisp handling for tight street barricades.",
    },
    "items/exprwfnfal": {
        "faction": "Military", "origin": "Reserve Depot",
        "desc": "Cold War 7.62 NATO battle rifle with OD green handguard and long flash hider. Heavy full-power rounds punch through multiple targets.",
    },
    "items/exprwfamas": {
        "faction": "Military", "origin": "Peacekeeper Crate",
        "desc": "French 5.56 bullpup rifle with signature carry handle and rapid 940 RPM cycle rate. Compact frame with full rifle velocity.",
    },
    "items/exprwasval": {
        "faction": "Tactical", "origin": "Special Operations",
        "desc": "Integrally suppressed 9x39mm rifle with dark plum handguard. Heavy subsonic armor-piercing rounds cut down armored targets quietly.",
    },
    "items/exprwm14ebr": {
        "faction": "Military", "origin": "Overwatch Post",
        "desc": "Stainless-chassis 7.62 designated marksman rifle with top scope and ventilated rail. Rapid semi-auto precision at long range.",
    },
    "items/exprwspas12": {
        "faction": "Tactical", "origin": "Armory Locker",
        "desc": "Italian dual-mode 12-gauge combat shotgun with perforated heatshield and top-folding steel stock. Devastating at close range.",
    },
    "items/exprwithaca": {
        "faction": "Surplus", "origin": "Hardware Backroom",
        "desc": "Bottom-ejecting 12-gauge trench shotgun with perforated barrel shroud and ribbed walnut pump. Slam-fires fast when cornered.",
    },
    "items/exprwwin1887": {
        "faction": "Civilian", "origin": "Biker Hideout",
        "desc": "Shortened walnut-grip lever-action 12-gauge shotgun. Wide buckshot spread clears doorways and alleyways in a hurry.",
    },
    "items/exprwsaiga12k": {
        "faction": "Tactical", "origin": "Breach Squad",
        "desc": "AK-pattern semi-auto 12-gauge shotgun with ported brake, red-dot optic, and 10-round box magazines for rapid reloads.",
    },
    "items/exprwrpd": {
        "faction": "Military", "origin": "Surplus Crate",
        "desc": "Classic belt-fed 7.62x39 light machine gun with walnut stock and 100-round olive belt drum. Built for sustained barricade defense.",
    },
    "items/exprwmg3": {
        "faction": "Military", "origin": "Bunker Mount",
        "desc": "Ferocious 7.62 NATO general-purpose machine gun with perforated shroud and 1,120 RPM cyclic rate. Saws entire waves in half.",
    },
    "items/exprwsvd": {
        "faction": "Military", "origin": "Rooftop Nest",
        "desc": "Semi-automatic 7.62x54R sniper rifle with skeleton walnut stock and PSO-1 scope. Fast follow-up shots pick off specials from afar.",
    },
    "items/exprwm200": {
        "faction": "Military", "origin": "Long-Range Case",
        "desc": "Tan .408 CheyTac Intervention anti-materiel rifle with fluted heavy barrel. Extreme penetration cuts cleanly through boss armor.",
    },
    "items/exprwm202": {
        "faction": "Military", "origin": "Ordnance Bunker",
        "desc": "Four-tube olive-drab incendiary rocket launcher. Unleashes heavy explosive warheads that obliterate clustered armored waves.",
    },

    # =========================================================================
    # 5 ORIGINAL CUSTOM-ANIMATED ENDGAME ITEMS (Vault Site-09 Apex Prototypes)
    # =========================================================================
    "items/expeghydra": {
        "faction": "TAC Vault", "origin": "Endgame Prototype",
        "desc": "Six-barrel underslung industrial rotary cannon with reciprocating drive and heat-blued barrels. Unleashes 2,600 RPM of sustained lead.",
    },
    "items/expegvalkyrie": {
        "faction": "TAC Vault", "origin": "Endgame Prototype",
        "desc": "Matte-obsidian electromagnetic warbow with flexing arc limbs. Accelerates tungsten-plasma lances straight through armored waves.",
    },
    "items/expegragnarok": {
        "faction": "TAC Vault", "origin": "Endgame Prototype",
        "desc": "Shoulder-fired dual-rail siege launcher armed with an oversized tandem thermobaric warhead built to vaporize heavy bosses.",
    },
    "items/expegaetherion": {
        "faction": "TAC Vault", "origin": "Anomaly-00 Apex",
        "desc": "Vault Site-09's forbidden Anomaly-00 particle beam cannon with oscillating magnetic rings and four-stage overload discharge.",
    },
    "items/expegeclipse": {
        "faction": "TAC Vault", "origin": "Anomaly-00 Apex",
        "desc": "Asymmetrical meteorite-alloy warblade burning with a pulsing crimson-violet containment edge and custom overhead cleave stance.",
    },

    # =========================================================================
    # 20 HAND-PIXELLED MELEE WEAPONS (8 Elite + 12 Real-World)
    # =========================================================================
    "items/exppryking": {
        "faction": "Industrial", "origin": "Fire Truck",
        "desc": "Forged steel wrecking bar pulled from an abandoned rescue engine. Cracks barricaded supply crates and skulls alike.",
    },
    "items/expbowie": {
        "faction": "Civilian", "origin": "Outfitter Shop",
        "desc": "Sawback clip-point combat bowie with brass guard and stacked leather hilt. Fast, surgical backup steel.",
    },
    "items/expforgemaul": {
        "faction": "Industrial", "origin": "Machine Shop",
        "desc": "Copper-collared steel maul pulled from a foundry floor. Sends rushing walkers tumbling backward in heaps.",
    },
    "items/expbearded": {
        "faction": "Civilian", "origin": "Heritage Display",
        "desc": "Hooked carbon-steel bearded axe on rawhide-wrapped ash. Hooks riot shields aside before delivering a heavy chop.",
    },
    "items/expripper": {
        "faction": "Industrial", "origin": "Logging Crew",
        "desc": "Olive two-stroke timber saw with extended toothed bar. Loud, messy, and unstoppable in a tight choke point.",
    },
    "items/expodachi": {
        "faction": "Collector", "origin": "Reedham's Study",
        "desc": "Crimson-lacquered great katana kept in Dr. Reedham's locked study. Sweeping reach and clean decapitations.",
    },
    "items/expobsidian": {
        "faction": "TAC Vault", "origin": "Anomaly-00 Forge",
        "desc": "Dark carbon blade veined with faint meteorite alloy along its fuller. Hums softly whenever heavy infected draw near.",
    },
    "items/exphalberd": {
        "faction": "Collector", "origin": "Armory Hall",
        "desc": "Reinforced steel poleaxe combining spear tip, curved axe bit, and armor hook. Keeps armored infected well outside bite range.",
    },
    "items/exprwkabar": {
        "faction": "Military", "origin": "Surplus Pack",
        "desc": "Parkerized USMC fighting knife with stacked leather washer grip. Lightweight, razor-sharp, and built to endure anything.",
    },
    "items/exprwbat": {
        "faction": "Civilian", "origin": "High School Gym",
        "desc": "Brushed alloy baseball bat with taped grip. Rings loud on impact and knocks charging runners flat on their backs.",
    },
    "items/exprwhalligan": {
        "faction": "Emergency", "origin": "Engine Company 4",
        "desc": "Forged firefighter forcible-entry bar uniting adze, blade, and tapered pike. Tears through doors and armored helmets.",
    },
    "items/exprwetool": {
        "faction": "Military", "origin": "Field Pack",
        "desc": "Olive-drab military folding entrenching shovel with sharpened serrated edge. Dig trenches by day, split skulls by night.",
    },
    "items/exprwkukri": {
        "faction": "Military", "origin": "Surplus Locker",
        "desc": "Forward-curved Nepalese Gurkha blade with brass bolster and rosewood handle. Weight-forward balance slices deep with every swing.",
    },
    "items/exprwboltcut": {
        "faction": "Industrial", "origin": "Maintenance Shed",
        "desc": "Heavy twin-jaw industrial bolt cutters with crimson steel handles. Snaps padlocks, chain-link fences, and bones.",
    },
    "items/exprwfireaxe": {
        "faction": "Emergency", "origin": "Hallway Cabinet",
        "desc": "Classic red pick-head fire axe with polished steel bit and hickory haft. Reliable heavy chopping power from the first outbreak.",
    },
    "items/exprwiceaxe": {
        "faction": "Civilian", "origin": "Mountaineering Pack",
        "desc": "Serrated steel alpine pick and adze on an anodized alloy shaft. Punches cleanly through riot visors and bike helmets.",
    },
    "items/exprwmace": {
        "faction": "Surplus", "origin": "War Collection",
        "desc": "Studded forged-iron trench club mounted on a scarred ash handle. Brutal close-quarters knockback with zero edge to dull.",
    },
    "items/exprwsledge": {
        "faction": "Industrial", "origin": "Demolition Truck",
        "desc": "Twelve-pound cast-iron octagonal demolition hammer on a long hickory handle. Crushes armor and launches swarms backward.",
    },
    "items/exprwkatana": {
        "faction": "Collector", "origin": "Private Dojo",
        "desc": "Mirror-polished curved steel katana fitted in clean pale magnolia wood. Effortless balance and lethal slashing speed.",
    },
    "items/exprwnaginata": {
        "faction": "Collector", "origin": "Heritage Rack",
        "desc": "Long lacquered walnut polearm tipped with a curved steel blade. Sweeps crowds back from well behind the front line.",
    },

    # =========================================================================
    # 12 HAND-CRAFTED COMBAT SUITS (6 Elite + 6 Real-World)
    # =========================================================================
    "items/expscavenger": {
        "faction": "Civilian", "origin": "Highway Salvage",
        "desc": "Patched leather-and-canvas coat stitched together from roadside gear. Nimble, light, and shrugs off early bites.",
    },
    "items/expprecinct": {
        "faction": "Police", "origin": "Riot Platoon",
        "desc": "Matte-navy ballistic riot uniform with smoked visor helmet and shin guards. Dependable protection against street mobs.",
    },
    "items/expcbrn": {
        "faction": "Military", "origin": "Containment Team",
        "desc": "Sealed woodland chemical suit with dual-filter gas mask. Virtually immune to corrosive zombie bile and spore clouds.",
    },
    "items/exptitanexo": {
        "faction": "TAC Vault", "origin": "Vault Site-09",
        "desc": "Industrial gunmetal hydraulic exosuit with powered limb actuators. Massive strength boost for carrying heavy cannons.",
    },
    "items/expnightwatch": {
        "faction": "Tactical", "origin": "Perimeter Garrison",
        "desc": "Matte-slate night-ops armor with low-light visor and ceramic chest plates. Built for long nighttime holds.",
    },
    "items/expbastion": {
        "faction": "Military", "origin": "Convoy EOD",
        "desc": "Coyote-tan heavy juggernaut armor—the sister suit to the Overlord's cursed rig, safely scrubbed before deployment.",
    },
    "items/exprwfire": {
        "faction": "Emergency", "origin": "Fire Station",
        "desc": "Thick charcoal Nomex bunker coat with reflective trim and red turnout helmet. Shrugs off heat, bites, and debris.",
    },
    "items/exprwghillie": {
        "faction": "Military", "origin": "Recon Locker",
        "desc": "Shredded moss-and-burlap sniper camouflage cloak. Feather-light mobility lets you kite fast sprinters with ease.",
    },
    "items/exprwmedic": {
        "faction": "Emergency", "origin": "Ambulance Rig",
        "desc": "Navy EMT field uniform with red trauma pouch and medical respirator. Light, fast, and heavily resistant to bio-bile.",
    },
    "items/exprwgign": {
        "faction": "Tactical", "origin": "Counter-Terror Unit",
        "desc": "Midnight-navy assault coveralls paired with a heavy lowered-visor ballistic helmet and reinforced plate carrier.",
    },
    "items/exprwaltyn": {
        "faction": "Military", "origin": "Heavy Assault",
        "desc": "Olive-titanium Spetsnaz Altyn helmet with lowered armored face shield and heavy ballistic vest. Built for point-blank fights.",
    },
    "items/exprweod9": {
        "faction": "Military", "origin": "Bomb Squad",
        "desc": "Dark-slate EOD-9 bomb disposal suit with thick blast collar and layered Kevlar plating. Absorbs tremendous punishment.",
    },

    # =========================================================================
    # 14 HAND-PIXELLED TACTICAL TOOLS (6 Elite + 8 Real-World)
    # =========================================================================
    "items/expcaltrops": {
        "faction": "Civilian", "origin": "Roadside Workshop",
        "desc": "Canvas pouch of welded four-point steel caltrops. Scatters across asphalt to trip rushing packs cold.",
    },
    "items/expwristpad": {
        "faction": "TAC Vault", "origin": "Orphanage Relay",
        "desc": "Rugged wrist terminal synced to the St. Jude relay dish, displaying live wave telemetry on the battlefield.",
    },
    "items/expjawtrap": {
        "faction": "Civilian", "origin": "Timberline Cabin",
        "desc": "Heavy spring-steel bear trap with serrated clamping jaws. Locks armored walkers dead in their tracks.",
    },
    "items/expbuzzsaw": {
        "faction": "Industrial", "origin": "Sawmill Yard",
        "desc": "High-RPM steel mill disc bolted to guide rails. Slices straight through advancing frontline hordes.",
    },
    "items/expthermite": {
        "faction": "Military", "origin": "Breach Locker",
        "desc": "White-hot AN-M14 thermite charge built to cut rail steel—burns right through dense armored waves.",
    },
    "items/expsmokeflare": {
        "faction": "Military", "origin": "Artillery Net",
        "desc": "Crimson signal flare tuned to the surviving coastal battery. Calls down a devastating artillery barrage on demand.",
    },
    "items/exprwmre": {
        "faction": "Military", "origin": "Supply Drop",
        "desc": "Sealed military field ration pouch packed with calories and electrolytes. Restores stamina and health between waves.",
    },
    "items/exprwbarbed": {
        "faction": "Military", "origin": "Perimeter Fence",
        "desc": "Spool of sharp steel concertina barbed wire. Unrolls across the lane to tangle and trip charging infected.",
    },
    "items/exprwflare": {
        "faction": "Emergency", "origin": "Patrol Trunk",
        "desc": "Emergency red highway flare with magnesium striker cap. Ignites pooled fuel and scorches tightly packed zombies.",
    },
    "items/exprwm67": {
        "faction": "Military", "origin": "Munitions Crate",
        "desc": "Olive-drab US M67 fragmentation grenade with steel safety spoon. Reliable blast radius clears clustered hordes.",
    },
    "items/exprwm84": {
        "faction": "Tactical", "origin": "SWAT Belt",
        "desc": "Perforated steel M84 stun grenade. Blinding magnesium flash and thunderous bang halt charging packs in place.",
    },
    "items/exprwradio": {
        "faction": "Military", "origin": "Command Post",
        "desc": "Rugged handheld tactical walkie-talkie locked to an open emergency channel. Summons timely field support.",
    },
    "items/exprwclaymore": {
        "faction": "Military", "origin": "Checkpoint Crate",
        "desc": "Curved olive M18A1 directional anti-personnel mine. Projects hundreds of steel bearings straight downrange.",
    },
    "items/exprwc4": {
        "faction": "Military", "origin": "Demolition Kit",
        "desc": "M112 block of military C4 plastic explosive with impact blasting cap. High-explosive punch against heavy armor.",
    },

    # =========================================================================
    # 3 PETS & SUPPORT UNITS
    # =========================================================================
    "items/exprex": {
        "faction": "Police", "origin": "K9 Kennel",
        "desc": "Loyal sable German Shepherd K9 wearing his tactical harness. Fearless lunges keep stragglers off your barricade.",
    },
    "items/exphawkeye": {
        "faction": "TAC Vault", "origin": "Convoy Overwatch",
        "desc": "Steel-blue tactical quad-drone recovered from an overturned convoy truck. Tracks targets with crisp aerial bursts.",
    },
    "items/explongbow": {
        "faction": "TAC Vault", "origin": "Bunker Battery",
        "desc": "Olive heavy automated mortar unbolted from the orphanage roof. Rapid indirect shells keep late waves pinned back.",
    },

    # =========================================================================
    # 11 REALISTIC, GRITTY, LORE-INTEGRATED ZOMBIES & APEX BOSS
    # =========================================================================
    "zombies/expzwalker": {
        "faction": "Outbreak Infected", "origin": "Highway 9",
        "desc": "Infected commuter still wearing a scuffed open-face highway helmet that deflects glancing headshots.",
    },
    "zombies/expzmedic": {
        "faction": "Outbreak Infected", "origin": "St. Jude First Responder",
        "desc": "Fallen EMT overwhelmed during the St. Jude orphanage evacuation. Launches corrosive dark bile from mid-range.",
    },
    "zombies/expzsprinter": {
        "faction": "Outbreak Infected", "origin": "Quarantine Ward",
        "desc": "Frenzied quarantine patient who breaks into a full sprint the moment gunfire echoes down the street.",
    },
    "zombies/expzbiker": {
        "faction": "Outbreak Infected", "origin": "Interstate Pileup",
        "desc": "Fast-charging infected biker shielded by a battered burgundy motorcycle helmet.",
    },
    "zombies/expzfireman": {
        "faction": "Outbreak Infected", "origin": "Engine Company 4",
        "desc": "Soot-blackened heavy rescue firefighter in scorched turnout gear. High durability and relentless forward momentum.",
    },
    "zombies/expzhound": {
        "faction": "Outbreak Infected", "origin": "Kennel Breach",
        "desc": "Rabid feral guard hound in a torn tactical harness. Low profile and blistering speed slip past sloppy aim.",
    },
    "zombies/expzswat": {
        "faction": "Outbreak Infected", "origin": "Precinct Response",
        "desc": "Fallen SWAT breacher still strapped into matte-navy ceramic chest plates and a ballistic helmet.",
    },
    "zombies/expztrooper": {
        "faction": "Outbreak Infected", "origin": "Perimeter Blockade",
        "desc": "Sprinting containment trooper in weathered olive battle dress and plate carrier. Closes distance fast under fire.",
    },
    "zombies/expzshield": {
        "faction": "Outbreak Infected", "origin": "Riot Line",
        "desc": "Armored riot officer advancing behind a scarred black-steel ballistic shield. Bring armor penetration or explosives.",
    },
    "zombies/expzcbrn": {
        "faction": "Outbreak Infected", "origin": "Site-09 Containment",
        "desc": "Fallen hazmat specialist whose ruptured tanks vent corrosive subterranean bile across your defenses.",
    },
    "zombies/expoverlord": {
        "faction": "Apex Boss", "origin": "Vault Site-09 Breach",
        "desc": "Commander Vance in battle-scarred dark-crimson EOD juggernaut armor, twisted by the Site-09 cellar breach (1050 HP, $350 bounty).",
    },
}


def main():
    expected = {"items/" + k for k in C.TAC_KEYS}
    for w in C.ELITE_WEAPONS:
        expected.add("items/" + C.exp_res_suffix(w["suffix"]))
    for grp in (C.ELITE_MELEE, C.ELITE_SUITS, C.ELITE_TOOLS, C.ELITE_PETS):
        for e in grp:
            expected.add("items/" + C.exp_res_suffix(e[0]))
    for e in C.ELITE_ZOMBIES:
        expected.add("zombies/" + C.exp_res_suffix(e[0]))

    missing = expected - set(LORE.keys())
    extra = set(LORE.keys()) - expected
    assert not missing, f"Missing lore entries: {sorted(missing)}"
    assert not extra, f"Extra lore entries: {sorted(extra)}"

    max_len = 0
    for k, v in LORE.items():
        d = v["desc"].strip()
        assert d, f"Empty desc for {k}"
        assert not d.startswith("["), f"Forbidden bracket prefix in {k}: {d!r}"
        assert len(d) <= 155, f"Desc too long ({len(d)} chars) for {k}: {d!r}"
        max_len = max(max_len, len(d))

    out_path = os.path.join(ROOT, "lore", "item_lore.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(LORE, f, indent=2, ensure_ascii=False)
    print(f"OK wrote {out_path}: {len(LORE)} clean lore entries (0 bracket prefixes, max_len={max_len} chars)")


if __name__ == "__main__":
    main()

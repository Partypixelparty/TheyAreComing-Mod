# -*- coding: utf-8 -*-
"""Generate lore/item_lore.json — unified worldbuilding source of truth for all 143 Re-TACCED entities.

All in-game descriptions stay <= 165 chars so they fit cleanly in the shop UI without clipping.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402

# res_key -> {"faction": str, "origin": str, "desc": str}
LORE = {
    # =========================================================================
    # 10 TAC VAULT PROTOTYPES (Biometric Drop-Pods from Orphanage Vault Site-09)
    # =========================================================================
    "items/tacvortex": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #06",
        "desc": "[TAC Pod #06] Site-09's suppressed OD carbine from the orphanage bunker. Emerald optic and 30-round AP mags built for quiet sweeps.",
    },
    "items/tacbreach": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #01",
        "desc": "[TAC Pod #01] Vault containment breacher firing 4-gauge flak hulls. Built to stop cellar breaches before they reached the stairs.",
    },
    "items/tacaegis": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #09",
        "desc": "[TAC Pod #09] Titanium suppression SAW unbolted from Site-09's blast gate. Feeds a 160-round amber tracer belt at 940 RPM.",
    },
    "items/tacrail": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #04 // Anomaly-00",
        "desc": "[TAC Pod #04] Reedham's off-world capacitor railgun. Taps an Anomaly-00 shard to hurl tungsten slugs straight through Riot Husks.",
    },
    "items/tacspectre": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #03",
        "desc": "[TAC Pod #03] Linked to Operator SPECTER's perimeter squad. Whisper-suppressed 1150 RPM graphite PDW with arctic-teal top mag.",
    },
    "items/tacwraith": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #02",
        "desc": "[TAC Pod #02] Issued to Site-09 cellar guards beneath the orphanage. Counter-recoil desert SMG dumping 45 rounds in a blink.",
    },
    "items/tactitan": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #07",
        "desc": "[TAC Pod #07] Pulled from Convoy RE-TACCED's overturned lead truck. The only ballistic cannon rated to crack Overlord armor.",
    },
    "items/tacphantom": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #05",
        "desc": "[TAC Pod #05] Subsonic night-watch DMR from Reedham's vault. Silences mutated sump spitters before their shrieks draw a horde.",
    },
    "items/tacnova": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #08",
        "desc": "[TAC Pod #08] Hazard-trimmed auto-shotgun built to clear flooded decontamination tunnels beneath the locked orphanage basement.",
    },
    "items/tachyperion": {
        "faction": "TAC Vault",
        "origin": "Drop-Pod #10 // Anomaly-00",
        "desc": "[TAC Pod #10] Reverse-engineered from the meteorite core in Site-09. Fires unstable violet energy pulses—no earthly brass required.",
    },

    # =========================================================================
    # 55 EXPANSION FIREARMS & BOWS
    # =========================================================================
    # Sidearms (10)
    "items/exprangersix": {
        "faction": "Ironwood",
        "origin": "Highway 9 Patrol",
        "desc": "[Ironwood] County ranger's blued six-shooter found at Milepost 4. Heavy underlug steadies every desperate headshot.",
    },
    "items/expkestrelp9": {
        "faction": "Precinct-9",
        "origin": "Patrol Issue",
        "desc": "[Precinct-9] Standard-issue polymer 9mm with high-vis orange slide trim. Pulled from a locked cruiser glovebox.",
    },
    "items/expwarden45": {
        "faction": "Ironwood",
        "origin": "Watchtower Armory",
        "desc": "[Ironwood] Walnut-gripped .45 carried by the old quarantine warden. Slow, heavy, and stops runners dead in their tracks.",
    },
    "items/expkestrellong": {
        "faction": "Precinct-9",
        "origin": "SWAT Locker",
        "desc": "[Precinct-9] Stretched Kestrel service frame paired with a 36-round stick mag for long hallway holds.",
    },
    "items/expkestrelauto": {
        "faction": "Nightwatch",
        "origin": "Backplate Mod",
        "desc": "[Nightwatch] Illicit select-fire Kestrel conversion from a contractor kitbag. Blistering fire rate, wild muzzle climb.",
    },
    "items/expbasilisk50": {
        "faction": "Nightwatch",
        "origin": "Officer Sidearm",
        "desc": "[Nightwatch] Brushed-chrome .50 hand cannon prized by Convoy officers. Loud enough to rattle barricade planks.",
    },
    "items/expgoliath500": {
        "faction": "Ironwood",
        "origin": "Backcountry Cache",
        "desc": "[Ironwood] Ported .500 magnum revolver kept for grizzly country—now repurposed to split armored zombie skulls.",
    },
    "items/exphornetdrum": {
        "faction": "Nightwatch",
        "origin": "Convoy Escort",
        "desc": "[Nightwatch] Compact machine pistol feeding from an olive 55-round drum. Built for gunners pinned inside wrecked vans.",
    },
    "items/exptempest50": {
        "faction": "Foundry",
        "origin": "Workshop Custom",
        "desc": "[Foundry] Single-shot breech hand cannon forged in the steelworks. One thunderous .50 round, zero subtle intentions.",
    },
    "items/expwardencustom": {
        "faction": "Nightwatch",
        "origin": "Commander's Vault",
        "desc": "[Nightwatch] Gold-inlaid competition .45 from the District-4 safe. Match trigger and stock turn a sidearm into a laser.",
    },

    # SMGs (7)
    "items/expfoxhound": {
        "faction": "Ironwood",
        "origin": "Surplus Crate",
        "desc": "[Ironwood] Side-fed desert-tan surplus SMG unearthed from a civil-defense bunker. Simple, reliable, never jams.",
    },
    "items/expchicagodrum": {
        "faction": "Ironwood",
        "origin": "Museum Vault",
        "desc": "[Ironwood] Walnut-and-blued vintage tommy gun liberated from the City History Hall. Still clears a street with style.",
    },
    "items/expgrenadiermp": {
        "faction": "Ironwood",
        "origin": "Collector's Stash",
        "desc": "[Ironwood] Forest-painted open-bolt relic with folding wire stock. Steady low recoil makes every 9mm count.",
    },
    "items/expchicagoxl": {
        "faction": "Ironwood",
        "origin": "Underground Cache",
        "desc": "[Ironwood] Crimson-lacquered heavy-drum Chicago rebuilt by local gunsmiths for nonstop corridor suppression.",
    },
    "items/expviperk": {
        "faction": "Nightwatch",
        "origin": "Close-Protection",
        "desc": "[Nightwatch] Roller-delayed PDW with tritium green night sights. Favored by vault couriers clearing tight stairwells.",
    },
    "items/expharrowbar": {
        "faction": "Ironwood",
        "origin": "National Guard",
        "desc": "[Ironwood] Heavy olive automatic rifle pulled from an old armory rack. Anchors a chokepoint with full-power rounds.",
    },
    "items/expharrowdrum": {
        "faction": "Ironwood",
        "origin": "Armory Retrofit",
        "desc": "[Ironwood] Plum-furnished Harrow modified with an extended high-capacity feed for protracted night waves.",
    },

    # Rifles & Marksman (13)
    "items/exphuntsman": {
        "faction": "Ironwood",
        "origin": "Lodge Rack",
        "desc": "[Ironwood] Oiled walnut 30-06 bolt-action from the northern ranger cabin. Clean, hard-hitting shots down the road.",
    },
    "items/expliberator": {
        "faction": "Ironwood",
        "origin": "Surplus Vault",
        "desc": "[Ironwood] Woodland-finished eight-round en-bloc classic. That unmistakable ping still echoes across Sector-07.",
    },
    "items/exppioneer": {
        "faction": "Ironwood",
        "origin": "Frontier Estate",
        "desc": "[Ironwood] Brass-trimmed heavy lever-action built for rugged trail work. Cycles fast and punches straight through crowds.",
    },
    "items/expural7": {
        "faction": "Nightwatch",
        "origin": "Eastern Contract",
        "desc": "[Nightwatch] Stamped receiver with plum polymer furniture and 34-round ribbed mag. Runs filthy, hits hard.",
    },
    "items/expfalconc4": {
        "faction": "Nightwatch",
        "origin": "Perimeter Carbine",
        "desc": "[Nightwatch] Graphite flat-top carbine with orange mag window. Workhorse rifle of the Highway 9 checkpoint teams.",
    },
    "items/explongshot": {
        "faction": "Nightwatch",
        "origin": "Overwatch Team",
        "desc": "[Nightwatch] Gold-ringed bullpup precision rifle recovered from the overpass sniper nest. Built to pop distant spitters.",
    },
    "items/expfalconnight": {
        "faction": "Nightwatch",
        "origin": "Recon Unit",
        "desc": "[Nightwatch] Short-barrel matte-black Falcon tuned for rapid target transitions when the floodlights flicker out.",
    },
    "items/expdelta16": {
        "faction": "Precinct-9",
        "origin": "Armory Reserve",
        "desc": "[Precinct-9] Navy triangular-handguard service rifle from the municipal reserve. Flat-shooting and steady under pressure.",
    },
    "items/expuralmarksman": {
        "faction": "Nightwatch",
        "origin": "DMR Conversion",
        "desc": "[Nightwatch] Scoped desert-tan Ural rebuilt for heavy-hitting precision. Slower cycle, brutal stopping power.",
    },
    "items/expdeltadmr": {
        "faction": "Nightwatch",
        "origin": "Overwatch Issue",
        "desc": "[Nightwatch] Heavy-barrel woodland DMR tuned for long-lane penetration. Trades raw rate of fire for surgical lethality.",
    },
    "items/expbrigand": {
        "faction": "Nightwatch",
        "origin": "Convoy Heavy",
        "desc": "[Nightwatch] Sand-and-teal battle rifle fitted with a 55-round drum. Held the south ramp until ammo ran dry.",
    },
    "items/expironclad1": {
        "faction": "Foundry",
        "origin": "Bunker Forge",
        "desc": "[Foundry] Forged-steel anti-materiel rifle hand-machined in Sector-07's machine shop. Thunderous, deliberate, devastating.",
    },
    "items/expironclad2": {
        "faction": "Foundry",
        "origin": "Masterwork Forge",
        "desc": "[Foundry] Copper-sleeved Ironclad MK2 with Reedham-tuned action. Faster cycling and enough punch to stagger juggernauts.",
    },

    # Shotguns (9)
    "items/expstubby": {
        "faction": "Foundry",
        "origin": "Dockyard Salvage",
        "desc": "[Foundry] Sawn-down rust-steel breacher kept under a truck seat. Three shells, brutal close-range kick.",
    },
    "items/expsheriff870": {
        "faction": "Precinct-9",
        "origin": "Cruiser Rack",
        "desc": "[Precinct-9] Navy police pump-action with reinforced steel receiver. Dependable workhorse of the first outbreak night.",
    },
    "items/expgamekeeper": {
        "faction": "Ironwood",
        "origin": "Manor Gunroom",
        "desc": "[Ironwood] Engraved walnut over-under with gold inlays. Two crisp barrels that still earn their keep at the fence.",
    },
    "items/expbulldog590": {
        "faction": "Precinct-9",
        "origin": "Riot Reserve",
        "desc": "[Precinct-9] Olive box-fed trench pump with hazard-yellow sights. Reloads like a rifle, hits like a sledgehammer.",
    },
    "items/exptaiga12": {
        "faction": "Nightwatch",
        "origin": "Woodland Patrol",
        "desc": "[Nightwatch] Forest-camo mag-fed auto shotgun built on a rugged stamped body. Shreds sprinting packs in seconds.",
    },
    "items/expmarauder": {
        "faction": "Nightwatch",
        "origin": "Convoy Breacher",
        "desc": "[Nightwatch] Desert-tan tactical semi-auto 12-gauge. Fast gas cycling keeps rushing bikers off your barricades.",
    },
    "items/expbreacherbp": {
        "faction": "Precinct-9",
        "origin": "Entry Team",
        "desc": "[Precinct-9] Compact teal-vented bullpup 12-gauge designed for clearing cramped apartment stairwells.",
    },
    "items/expbreacherlong": {
        "faction": "Nightwatch",
        "origin": "Heavy Entry",
        "desc": "[Nightwatch] Crimson-finished bullpup fitted with an extended stick mag for sustained close-quarters wall defense.",
    },
    "items/expmaraudertac": {
        "faction": "Foundry",
        "origin": "Hazard Response",
        "desc": "[Foundry] Hazard-orange tactical Marauder with extended tube and rails. Built for emergency containment sweeps.",
    },

    # LMGs (8)
    "items/exprattler": {
        "faction": "Ironwood",
        "origin": "Fortress Museum",
        "desc": "[Ironwood] Copper-jacketed vintage pan-fed machine gun restored by militia armorers. Rattles like a freight train.",
    },
    "items/expvolga": {
        "faction": "Nightwatch",
        "origin": "Heavy Support",
        "desc": "[Nightwatch] Belt-fed plum GPMG with steel bipod. Pulled from an abandoned eastern checkpoint on Highway 9.",
    },
    "items/expironwall": {
        "faction": "Nightwatch",
        "origin": "Convoy Guntruck",
        "desc": "[Nightwatch] Sand-shrouded 240 belt-fed LMG dismounted from Convoy RE-TACCED's turret ring. Pure lane denial.",
    },
    "items/exprattlerbelt": {
        "faction": "Foundry",
        "origin": "Belt Retrofit",
        "desc": "[Foundry] Teal water-cooled Rattler converted to feed 110-round canvas belts without losing its vintage bark.",
    },
    "items/expironwallarctic": {
        "faction": "Nightwatch",
        "origin": "North Perimeter",
        "desc": "[Nightwatch] Winter-camo Ironwall with tuned gas regulator and quick-swap feed tray for relentless late waves.",
    },
    "items/expgatling": {
        "faction": "TAC Vault",
        "origin": "Gate Turret",
        "desc": "[TAC Vault] Six-barrel brushed-steel rotary cannon unbolted from Site-09's bunker door. Turns hordes into mist.",
    },
    "items/expbonesaw": {
        "faction": "Ironwood",
        "origin": "Vault Relic",
        "desc": "[Ironwood] Bone-painted buzzsaw MG with a blistering cyclic rate. Militia veterans swear it never stops singing.",
    },
    "items/expmadeuce": {
        "faction": "Nightwatch",
        "origin": "Bridge Pillbox",
        "desc": "[Nightwatch] Olive .50-caliber heavy machine gun salvaged from the bridge blockade. Punches straight through brute armor.",
    },

    # Launchers & Flamers (5)
    "items/expinfernof1": {
        "faction": "Foundry",
        "origin": "Decontam Crew",
        "desc": "[Foundry] Pressurized hazard-orange torch built alongside Dr. Reedham's early flamers. Purges infected clusters fast.",
    },
    "items/expsledge": {
        "faction": "Nightwatch",
        "origin": "Anti-Armor Kit",
        "desc": "[Nightwatch] Copper-banded shoulder rocket launcher kept to halt hijacked vehicles—now aimed at armored brutes.",
    },
    "items/expthumper40": {
        "faction": "Precinct-9",
        "origin": "Riot Grenadier",
        "desc": "[Precinct-9] Break-action 40mm thumper in walnut and hazard orange. Lobs high-explosive arcs right over the fence.",
    },
    "items/exphailstorm": {
        "faction": "Nightwatch",
        "origin": "Heavy Ordnance",
        "desc": "[Nightwatch] Six-chamber revolving 40mm launcher salvaged from Convoy RE-TACCED's ordnance trailer. Clears entire lanes.",
    },
    "items/expdragonbreath": {
        "faction": "Foundry",
        "origin": "Smelter Mk2",
        "desc": "[Foundry] Crimson high-pressure industrial incinerator with a deeper fuel tank. Reedham's personal favorite for late waves.",
    },

    # Bows (3)
    "items/exphunterrecurve": {
        "faction": "Ironwood",
        "origin": "Ranger Outpost",
        "desc": "[Ironwood] Quiet walnut recurve strung with brass-tipped hunting arrows. Saves ammo when every bullet counts.",
    },
    "items/expravencomposite": {
        "faction": "Nightwatch",
        "origin": "Silent Recon",
        "desc": "[Nightwatch] Matte-black tactical composite bow with emerald dampeners. Silent, surgical, and deeply armor-piercing.",
    },
    "items/expwardenlongbow": {
        "faction": "Ironwood",
        "origin": "Old Guard",
        "desc": "[Ironwood] Heavy rust-and-bone war bow crafted by Ironwood's master bowyer. Drives broadheads straight through steel.",
    },

    # =========================================================================
    # 23 EXPANSION MELEE WEAPONS
    # =========================================================================
    "items/expboxcutter": {
        "faction": "Foundry",
        "origin": "Supply Depot",
        "desc": "[Foundry] Retractable orange warehouse blade. Not glorious, but fast and sharp when a runner grabs your sleeve.",
    },
    "items/exppryking": {
        "faction": "Foundry",
        "origin": "Rescue Truck",
        "desc": "[Foundry] Crimson forged pry bar pulled from a fire engine. Opens locked supply crates and zombie skulls alike.",
    },
    "items/expslugger": {
        "faction": "Ironwood",
        "origin": "Street Workshop",
        "desc": "[Ironwood] Walnut ash bat banded with steel rings and iron studs. Simple neighborhood engineering that hits hard.",
    },
    "items/expbowie": {
        "faction": "Ironwood",
        "origin": "Scout Kit",
        "desc": "[Ironwood] Stacked-leather survival bowie carried by Highway 9 scouts. Balanced for quick, lethal close-in slashes.",
    },
    "items/expminerspick": {
        "faction": "Foundry",
        "origin": "Tunnel Crew",
        "desc": "[Foundry] Heavy tan-hafted steel pick from the subway dig beneath Site-09. Built specifically to split riot helmets.",
    },
    "items/expforgemaul": {
        "faction": "Foundry",
        "origin": "Anvil Bay",
        "desc": "[Foundry] Copper-collared blacksmith maul. Sends frontline walkers flying backward like bowling pins.",
    },
    "items/exphedgesnap": {
        "faction": "Ironwood",
        "origin": "Park Grounds",
        "desc": "[Ironwood] Forest-gripped heavy landscaping shears honed on a bench grinder. Snaps cleanly through grabbing arms.",
    },
    "items/exppike": {
        "faction": "Ironwood",
        "origin": "Barricade Guard",
        "desc": "[Ironwood] Long ash-shafted defense pike forged to poke through fence gaps while keeping infected out of bite range.",
    },
    "items/expsplitter": {
        "faction": "Ironwood",
        "origin": "Timber Camp",
        "desc": "[Ironwood] Heavy orange-wedge splitting axe from Ironwood's lumber yard. Cleaves deep with satisfying knockback.",
    },
    "items/expbearded": {
        "faction": "Ironwood",
        "origin": "Heritage Hall",
        "desc": "[Ironwood] Hooked steel bearded axe wrapped in rawhide. Pulls riot shields aside before delivering the killing chop.",
    },
    "items/expronin": {
        "faction": "Nightwatch",
        "origin": "District-4 Estate",
        "desc": "[Nightwatch] Navy-wrapped katana rescued from the District-4 dojo. Balanced dark-steel edge slices cleanly through packs.",
    },
    "items/expbarbedbat": {
        "faction": "Ironwood",
        "origin": "Highway 9",
        "desc": "[Ironwood] Heavy rust-stained hardwood bat laced with perimeter razor wire. Brutal deterrent for fence climbers.",
    },
    "items/expripper": {
        "faction": "Foundry",
        "origin": "Clearing Crew",
        "desc": "[Foundry] Olive two-stroke timber saw with an extended toothed bar. Loud, messy, and unstoppable in a tight doorway.",
    },
    "items/expexecutioner": {
        "faction": "Ironwood",
        "origin": "Museum Armory",
        "desc": "[Ironwood] Double-bit bone-hilted war axe with deep steel bevels. Swings heavy and scatters everything in front.",
    },
    "items/expframer": {
        "faction": "Foundry",
        "origin": "Barricade Crew",
        "desc": "[Foundry] Precision-milled steel framing hammer. Builds your walls by day and caves in helmets by night.",
    },
    "items/expcolossus": {
        "faction": "Nightwatch",
        "origin": "Collector Vault",
        "desc": "[Nightwatch] Two-handed slab of forged steel wrapped in bone leather. Takes muscle to swing, drops brutes in rows.",
    },
    "items/exptwinreapers": {
        "faction": "Ironwood",
        "origin": "Workshop Custom",
        "desc": "[Ironwood] Plum-handled twin industrial blades bolted into dual shears. Built for clean multi-target crowd control.",
    },
    "items/expodachi": {
        "faction": "Nightwatch",
        "origin": "Reedham's Wall",
        "desc": "[Nightwatch] Crimson-lacquered great katana kept beside Muramasa in Dr. Reedham's study. Lethal reach, zero mercy.",
    },
    "items/expbleacher": {
        "faction": "Foundry",
        "origin": "Evac Stadium",
        "desc": "[Foundry] Welded teal steel folding stool from the Sector-07 evacuation bleachers. Heavy, loud, ridiculously effective.",
    },
    "items/expgilded": {
        "faction": "Nightwatch",
        "origin": "Site-09 Annex",
        "desc": "[Nightwatch] Tempered gold-hilted broadsword laced with trace Anomaly-00 ore. Hums faintly whenever infected step near.",
    },
    "items/expobsidian": {
        "faction": "Nightwatch",
        "origin": "SPECTER Cache",
        "desc": "[Nightwatch] Black-forged carbon katana with gold tsuba. Rumored to belong to Operator SPECTER's close-quarters trainer.",
    },
    "items/exphalberd": {
        "faction": "Nightwatch",
        "origin": "Museum Vault",
        "desc": "[Nightwatch] Steel poleaxe uniting spear tip, axe bit, and armor hook. Keeps armored brutes squarely at arm's length.",
    },
    "items/exptrenchshovel": {
        "faction": "Ironwood",
        "origin": "Veteran's Trunk",
        "desc": "[Ironwood] Razor-honed olive entrenching spade with reinforced D-grip. The ultimate survivor's legend—ask no questions.",
    },

    # =========================================================================
    # 14 EXPANSION COMBAT SUITS
    # =========================================================================
    "items/expscavenger": {
        "faction": "Ironwood",
        "origin": "Highway 9 Salvage",
        "desc": "[Ironwood] Patched brown coat stitched from canvas tarps and biker leather. Light, nimble, and shrugs off early scratches.",
    },
    "items/expbiohazard": {
        "faction": "Foundry",
        "origin": "Sump Containment",
        "desc": "[Foundry] Sealed olive-lime containment suit with filtered hood. Built for crews cleaning quarantine bile sumps.",
    },
    "items/expcontractor": {
        "faction": "Nightwatch",
        "origin": "Convoy Escort",
        "desc": "[Nightwatch] Desert-tan plate carrier and combat boots from Convoy RE-TACCED's security detail. Balanced protection and speed.",
    },
    "items/expcourier": {
        "faction": "Nightwatch",
        "origin": "Vault Runner",
        "desc": "[Nightwatch] Tailored crimson-charcoal suit worn by Site-09 data couriers. Built for fast sprints between drop zones.",
    },
    "items/expsteelworker": {
        "faction": "Foundry",
        "origin": "Blast Furnace",
        "desc": "[Foundry] Hi-vis orange foundry rig with steel-capped boots and heat aprons. Heavy-duty protection with extra lifting power.",
    },
    "items/expprecinct": {
        "faction": "Precinct-9",
        "origin": "Riot Platoon",
        "desc": "[Precinct-9] Navy armored riot suit with polycarbonate visor and shin plates. Standard defense against highway mobs.",
    },
    "items/expcbrnranger": {
        "faction": "Nightwatch",
        "origin": "SPECTER Unit",
        "desc": "[Nightwatch] Woodland military hazmat rig with twin-canister mask. Patterned directly after Operator SPECTER's gear.",
    },
    "items/explineman": {
        "faction": "Foundry",
        "origin": "Grid Repair",
        "desc": "[Foundry] Insulated teal arc-plate armor wired to substation capacitors. Jolts grabbing zombies right off your chest.",
    },
    "items/exptitanexo": {
        "faction": "TAC Vault",
        "origin": "Site-09 Prototype",
        "desc": "[TAC Vault] Graphite powered exosuit running off a shielded Anomaly-00 micro-cell. Boosts carry strength for heavy cannons.",
    },
    "items/expnightwatch": {
        "faction": "Nightwatch",
        "origin": "Elite Garrison",
        "desc": "[Nightwatch] Deep blued anti-zombie armor plated with silver ballistic alloy. Issued to Sector-07's night perimeter veterans.",
    },
    "items/expshogun": {
        "faction": "Nightwatch",
        "origin": "District-4 Vault",
        "desc": "[Nightwatch] Black-and-gold lacquered lamellar armor reinforced with modern Kevlar backing beneath a horned kabuto.",
    },
    "items/expforeman": {
        "faction": "Foundry",
        "origin": "Heavy Rigging",
        "desc": "[Foundry] Reinforced amber industrial exo-harness and hard-shell visor. Built to haul girders—and swing heavy weapons.",
    },
    "items/exptemplar": {
        "faction": "Nightwatch",
        "origin": "Museum Alloy",
        "desc": "[Nightwatch] Brushed-chrome full plate lined with ballistic padding and crimson surcoat trim. Surprisingly agile steel.",
    },
    "items/expbastion": {
        "faction": "TAC Vault",
        "origin": "Convoy EOD",
        "desc": "[TAC Vault] Desert-sand bomb-disposal armor—the sister suit to the Overlord's cursed rig, safely scrubbed and reinforced.",
    },

    # =========================================================================
    # 20 EXPANSION TOOLS
    # =========================================================================
    "items/expcaltrops": {
        "faction": "Ironwood",
        "origin": "Roadside Ambush",
        "desc": "[Ironwood] Canvas pouch of welded steel caltrops. Scatters across asphalt to trip sprinting runners cold.",
    },
    "items/expwristpad": {
        "faction": "TAC Vault",
        "origin": "Site-09 Telemetry",
        "desc": "[TAC Vault] Rugged teal wrist terminal synced to Vault Site-09's relay tower, displaying live wave intel.",
    },
    "items/expfirebottle": {
        "faction": "Ironwood",
        "origin": "Garage Brew",
        "desc": "[Ironwood] Rag-wrapped glass incendiary mixed with foundry oil. Burns steadier and hotter than street gasoline.",
    },
    "items/expspikestrip": {
        "faction": "Precinct-9",
        "origin": "Roadblock Kit",
        "desc": "[Precinct-9] Folding steel pursuit spikes pulled from Highway 9 patrol trunks. Shreds ankles and stalls rushing waves.",
    },
    "items/exprallyflag": {
        "faction": "Precinct-9",
        "origin": "Command Post",
        "desc": "[Precinct-9] Navy tactical beacon pole used to mark defensive rally lines across the barricade zone.",
    },
    "items/exppineapple": {
        "faction": "Ironwood",
        "origin": "Surplus Crate",
        "desc": "[Ironwood] Ribbed olive fragmentation grenade from the old guard bunker. Throws a wider, denser storm of steel shrapnel.",
    },
    "items/expjawtrap": {
        "faction": "Ironwood",
        "origin": "Timberline Cabin",
        "desc": "[Ironwood] Heavy spring-steel bear trap with serrated clamping jaws. Locks hulking walkers dead in their tracks.",
    },
    "items/expfragmine": {
        "faction": "Nightwatch",
        "origin": "Perimeter Defense",
        "desc": "[Nightwatch] Forest-green directional charge packed with 700 steel pellets. Point toward the horde and let it sing.",
    },
    "items/exptripwire": {
        "faction": "Nightwatch",
        "origin": "Tunnel Ambush",
        "desc": "[Nightwatch] Matte-black low-profile proximity mine from Convoy RE-TACCED. Triggers cleanly the instant feet cross its sensor.",
    },
    "items/expstuncan": {
        "faction": "Precinct-9",
        "origin": "SWAT Entry",
        "desc": "[Precinct-9] Arctic-white concussive flash canister. Blinds and disorients charging packs to buy crucial reload time.",
    },
    "items/expbuzzsaw": {
        "faction": "Foundry",
        "origin": "Mill Trap",
        "desc": "[Foundry] High-RPM steel mill saw bolted to orange guide rails. Slices through ankles and crawlers all night long.",
    },
    "items/expclusterfrag": {
        "faction": "Nightwatch",
        "origin": "Ordnance Crate",
        "desc": "[Nightwatch] Heavy plum-cased fragmentation charge packed with secondary shrapnel for dense late-wave mobs.",
    },
    "items/expdecoy": {
        "faction": "Foundry",
        "origin": "Workshop Prank",
        "desc": "[Foundry] Hazard-orange noisemaker rigged by Reedham's techs. Draws zombies into one tight clump before detonating.",
    },
    "items/expnapalmjar": {
        "faction": "Foundry",
        "origin": "Chemical Bay",
        "desc": "[Foundry] Sealed orange gel-fuel canister that coats the street in a long-burning wall of sticky flame.",
    },
    "items/expcontact": {
        "faction": "Nightwatch",
        "origin": "Breacher Kit",
        "desc": "[Nightwatch] Crimson percussion grenade with instant impact fuse. Zero bounce, zero delay—just immediate detonation.",
    },
    "items/expsmokeflare": {
        "faction": "Nightwatch",
        "origin": "Air-Support Net",
        "desc": "[Nightwatch] Crimson signal flare tuned to the surviving coastal artillery net. Calls down a devastating barrage.",
    },
    "items/expthermite": {
        "faction": "Foundry",
        "origin": "Welding Locker",
        "desc": "[Foundry] Copper-cased white-hot thermite charge built to cut rail steel—melts straight through armored zombie packs.",
    },
    "items/expbreachermine": {
        "faction": "Nightwatch",
        "origin": "Convoy Sapper",
        "desc": "[Nightwatch] Rust-cased shaped demolition charge salvaged from sapper trucks. Focused blast shreds heavy brutes.",
    },
    "items/expration": {
        "faction": "TAC Vault",
        "origin": "Emergency Pack",
        "desc": "[TAC Vault] Sealed tan Site-09 field ration tin packed with high-calorie emergency supplies and pet treats.",
    },
    "items/expradiobeacon": {
        "faction": "TAC Vault",
        "origin": "Relay Transceiver",
        "desc": "[TAC Vault] Olive field transceiver broadcasting Convoy RE-TACCED's emergency siren to lure infected off target.",
    },

    # =========================================================================
    # 8 EXPANSION PETS & SUPPORT UNITS
    # =========================================================================
    "items/exprex": {
        "faction": "Precinct-9",
        "origin": "K9 Kennel",
        "desc": "[Precinct-9] Retired shepherd K9 who refused to abandon Highway 9. Loyal, fearless, with a blistering lunge.",
    },
    "items/expnugget": {
        "faction": "Ironwood",
        "origin": "Reedham's Coop",
        "desc": "[Ironwood] Crested golden bantam hen raised beside Goldie in Reedham's coop. Steadily lays gleaming bonus eggs.",
    },
    "items/expsabre": {
        "faction": "Ironwood",
        "origin": "Metro Sanctuary",
        "desc": "[Ironwood] Sleek arctic white tiger rescued from the collapsed wildlife park. Tears through frontlines like snow lightning.",
    },
    "items/exphawkeye": {
        "faction": "TAC Vault",
        "origin": "Convoy Overwatch",
        "desc": "[TAC Vault] Steel-blue tactical quad-drone recovered from Convoy RE-TACCED. Tracks targets with crisp overhead bursts.",
    },
    "items/expshadow": {
        "faction": "Ironwood",
        "origin": "Basement Stray",
        "desc": "[Ironwood] Obsidian black cat with glowing emerald eyes who sleeps on Reedham's ammo crates. Quiet stride, lucky charm.",
    },
    "items/exprosie": {
        "faction": "TAC Vault",
        "origin": "Site-09 Robotics",
        "desc": "[TAC Vault] Crimson-plated sister unit to Penny, rebuilt by Dr. Reedham with an upgraded precision sentry rifle.",
    },
    "items/explongbowmortar": {
        "faction": "TAC Vault",
        "origin": "Bunker Battery",
        "desc": "[TAC Vault] Olive automated defense mortar salvaged from Site-09's roof. Faster reload cadence keeps hordes pinned back.",
    },
    "items/expgrizzly": {
        "faction": "Ironwood",
        "origin": "Northern Ridge",
        "desc": "[Ironwood] Towering Kodiak brown bear who followed the smell of rations to the fence. Mauls armored brutes effortlessly.",
    },

    # =========================================================================
    # 13 EXPANSION ZOMBIES & BOSS (Sector-07 Infected Threats)
    # =========================================================================
    "zombies/exproadghoul": {
        "faction": "Sector-07 Threat",
        "origin": "Highway 9 Ambush",
        "desc": "Fallen highway motorist dragged out of the Pileup on Mile 7. Tougher hide and relentless shamble.",
    },
    "zombies/expbilespitter": {
        "faction": "Sector-07 Threat",
        "origin": "Orphanage Sump",
        "desc": "Sump walker mutated by off-world spore runoff beneath the orphanage. Lobs violently caustic bile across barricades.",
    },
    "zombies/expferalrunner": {
        "faction": "Sector-07 Threat",
        "origin": "Red-Zone Pack",
        "desc": "Hyper-accelerated runner rewired by Anomaly-00's cellular strain. Closes distance faster than turrets can track.",
    },
    "zombies/expbikerrusher": {
        "faction": "Sector-07 Threat",
        "origin": "Highway 9 Gang",
        "desc": "Armored leather-jacket biker turned reckless sprinter during the convoy ambush. Hits barricades hard.",
    },
    "zombies/expbloatedtank": {
        "faction": "Sector-07 Threat",
        "origin": "Containment Sump",
        "desc": "Swollen plum-veined behemoth mutated by leaking chemical runoff. Absorbs punishment to shield smaller walkers.",
    },
    "zombies/expcharredfireman": {
        "faction": "Sector-07 Threat",
        "origin": "Foundry Blaze",
        "desc": "Scorched Foundry firefighter still sealed in orange turnout gear. Heavy frame shrugs off light gunfire.",
    },
    "zombies/exprabidhound": {
        "faction": "Sector-07 Threat",
        "origin": "Fallen Kennel",
        "desc": "Infected crimson guard hound broken loose from the quarantine perimeter. Low profile, fast bite.",
    },
    "zombies/exppatrolwalker": {
        "faction": "Sector-07 Threat",
        "origin": "Precinct-9",
        "desc": "Fallen Precinct-9 patrol officer still wearing blued body armor. Requires steady fire or armor penetration.",
    },
    "zombies/expsprintersoldier": {
        "faction": "Sector-07 Threat",
        "origin": "Nightwatch Recon",
        "desc": "Infected woodland perimeter trooper who kept his combat reflexes. Sprints in tactical armor.",
    },
    "zombies/expshieldhusk": {
        "faction": "Sector-07 Threat",
        "origin": "Precinct-9 Riot",
        "desc": "Riot officer fused behind a teal ballistic shield. Shrugs off low-penetration fire until flanked or blasted.",
    },
    "zombies/exparmoredbrute": {
        "faction": "Sector-07 Threat",
        "origin": "Convoy Guard",
        "desc": "Heavy steel-plated Site-09 guard infected during the breach. Massive health pool and devastating melee strikes.",
    },
    "zombies/exptoxictrooper": {
        "faction": "Sector-07 Threat",
        "origin": "CBRN Containment",
        "desc": "Fallen chemical-warfare trooper whose ruptured tanks vent weaponized bile at anyone holding the line.",
    },
    "zombies/expoverlord": {
        "faction": "Sector-07 Apex",
        "origin": "Subject-00 // Anomaly-00 Breach",
        "desc": "Commander Vance, fused to crimson Site-09 armor after a live Anomaly-00 shard ruptured in his truck. Apex boss (2.5x HP, 4x bounty).",
    },
}


def main():
    expected = set()
    for k in C.TAC_KEYS:
        expected.add("items/" + k)
    for grp in (C.W, C.M, C.S, C.T, C.P):
        for e in grp:
            expected.add("items/" + C.exp_res_suffix(e[0]))
    for e in C.Z:
        expected.add("zombies/" + C.exp_res_suffix(e[0]))

    missing = expected - set(LORE.keys())
    extra = set(LORE.keys()) - expected
    assert not missing, f"Missing lore entries: {sorted(missing)}"
    assert not extra, f"Extra lore entries: {sorted(extra)}"

    max_len = 0
    for k, v in LORE.items():
        d = v["desc"]
        assert 40 <= len(d) <= 165, f"Bad desc len ({len(d)}) for {k}: {d}"
        max_len = max(max_len, len(d))

    out_path = os.path.join(ROOT, "lore", "item_lore.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(LORE, f, indent=2, ensure_ascii=False)
    print(f"OK lore/item_lore.json: {len(LORE)} entities verified (max desc len = {max_len} chars)")


if __name__ == "__main__":
    main()

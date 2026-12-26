# -*- coding: utf-8 -*-
"""Generate lore/item_lore.json — unified Anomaly-00 / Vault Site-09 worldbuilding for all 48 Curated Elite entities.

All in-game descriptions stay <= 155 chars so they fit cleanly in the shop UI without clipping.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C  # noqa: E402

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
    # 12 HAND-CRAFTED ELITE FIREARMS & BOWS
    # =========================================================================
    "items/expp9": {
        "faction": "Precinct-9",
        "origin": "Tactical Sidearm",
        "desc": "[Precinct-9] Compensated matte-graphite 9mm with amber RMR dot and tritium sights. Pulled from a locked patrol captain's safe.",
    },
    "items/expsheriff": {
        "faction": "Precinct-9",
        "origin": "Riot Cruiser",
        "desc": "[Precinct-9] Navy-blued 12-gauge pump with perforated heatshield and crimson breacher shells. Held the south bridge on Night 1.",
    },
    "items/expchicago": {
        "faction": "Ironwood",
        "origin": "History Hall Vault",
        "desc": "[Ironwood] Blued finned-barrel submachine gun with rich walnut stock and 42-round feed. Liberated from the City Museum armory.",
    },
    "items/expbasilisk": {
        "faction": "Nightwatch",
        "origin": "Officer Hand Cannon",
        "desc": "[Nightwatch] Brushed-stainless .50 AE long-slide with ventilated barrel and crimson sight. Punches clean through armored skulls.",
    },
    "items/expgoliath": {
        "faction": "Ironwood",
        "origin": "Backcountry Cache",
        "desc": "[Ironwood] Ported .500 magnum hunter with rosewood grip and scoped rail. Built for grizzlies—now built to stop mutated brutes.",
    },
    "items/expfalcon": {
        "faction": "Nightwatch",
        "origin": "Perimeter Carbine",
        "desc": "[Nightwatch] Coyote-tan & charcoal M-LOK carbine with amber holo-sight and 34-round windowed mag. Highway 9 checkpoint workhorse.",
    },
    "items/expmarauder": {
        "faction": "Nightwatch",
        "origin": "Convoy Breacher",
        "desc": "[Nightwatch] Desert-FDE semi-auto combat 12-gauge with skeleton stock and micro red-dot. Rapid gas cycling shreds charging packs.",
    },
    "items/expural": {
        "faction": "Nightwatch",
        "origin": "Recon Unit",
        "desc": "[Nightwatch] Modernized steel rifle with plum polymer furniture, emerald side-optic, and curved bakelite mag. Runs filthy, hits hard.",
    },
    "items/expironwall": {
        "faction": "Nightwatch",
        "origin": "Convoy Guntruck",
        "desc": "[Nightwatch] Heavy sand-shrouded 120-round belt-fed GPMG dismounted from Convoy RE-TACCED's turret ring. Pure lane denial.",
    },
    "items/expravenbow": {
        "faction": "Nightwatch",
        "origin": "Silent Recon",
        "desc": "[Nightwatch] Matte-carbon compound bow with emerald cams and tungsten broadheads. Dead silent, piercing straight through armor.",
    },
    "items/expironclad": {
        "faction": "Foundry",
        "origin": "Masterwork Forge",
        "desc": "[Foundry] Forged-steel .50 BMG anti-materiel rifle with shark-gill copper brake and cyan-glare optic. Built to drop juggernauts.",
    },
    "items/expdragon": {
        "faction": "Foundry",
        "origin": "Containment Bay",
        "desc": "[Foundry] Industrial crimson twin-tank incinerator built alongside Dr. Reedham's early flamers. Purges mutated swarms in seconds.",
    },

    # =========================================================================
    # 8 HAND-CRAFTED ELITE MELEE WEAPONS
    # =========================================================================
    "items/exppryking": {
        "faction": "Foundry",
        "origin": "Rescue Engine",
        "desc": "[Foundry] Crimson-forged steel wrecking bar pulled from a fire truck. Cracks barricaded supply crates and skulls alike.",
    },
    "items/expbowie": {
        "faction": "Ironwood",
        "origin": "Highway Scout",
        "desc": "[Ironwood] Sawback clip-point combat bowie with brass guard and stacked leather hilt. Fast, surgical backup steel.",
    },
    "items/expforgemaul": {
        "faction": "Foundry",
        "origin": "Anvil Bay",
        "desc": "[Foundry] Copper-collared steel sledgehammer from the smelter floor. Sends rushing walkers flying backward in heaps.",
    },
    "items/expbearded": {
        "faction": "Ironwood",
        "origin": "Heritage Armory",
        "desc": "[Ironwood] Hooked carbon-steel bearded axe on rawhide-wrapped ash. Hooks riot shields aside before delivering a fatal chop.",
    },
    "items/expripper": {
        "faction": "Foundry",
        "origin": "Clearing Crew",
        "desc": "[Foundry] Olive & hazard-orange two-stroke timber saw with extended toothed bar. Loud, messy, unstoppable in a tight lane.",
    },
    "items/expodachi": {
        "faction": "Nightwatch",
        "origin": "Reedham's Study",
        "desc": "[Nightwatch] Crimson-lacquered great katana kept beside Muramasa in Dr. Reedham's study. Sweeping reach, clean decapitations.",
    },
    "items/expobsidian": {
        "faction": "TAC Vault",
        "origin": "Anomaly-00 Forge",
        "desc": "[TAC Vault] Black carbon katana veined with pale violet Anomaly-00 filament. Hums softly whenever off-world infected step near.",
    },
    "items/exphalberd": {
        "faction": "Nightwatch",
        "origin": "Vault Guard",
        "desc": "[Nightwatch] Heavy reinforced poleaxe uniting spear tip, curved axe bit, and hook. Keeps armored infected well outside bite range.",
    },

    # =========================================================================
    # 6 HAND-CRAFTED ELITE COMBAT SUITS
    # =========================================================================
    "items/expscavenger": {
        "faction": "Ironwood",
        "origin": "Highway 9 Salvage",
        "desc": "[Ironwood] Patched leather-and-canvas survivor coat stitched from Highway 9 wreckage. Nimble, light, shrugs off early bites.",
    },
    "items/expprecinct": {
        "faction": "Precinct-9",
        "origin": "Riot Platoon",
        "desc": "[Precinct-9] Navy ballistic riot armor with polycarbonate visor helmet and steel greaves. Standard defense against street mobs.",
    },
    "items/expcbrn": {
        "faction": "Nightwatch",
        "origin": "SPECTER Unit",
        "desc": "[Nightwatch] Sealed woodland hazmat & twin-canister mask modeled on Operator SPECTER's rig. Virtually immune to sump bile.",
    },
    "items/exptitanexo": {
        "faction": "TAC Vault",
        "origin": "Anomaly-00 Powercell",
        "desc": "[TAC Vault] Graphite hydraulic exosuit driven by a shielded Anomaly-00 micro-cell. Massive strength boost for heavy cannons.",
    },
    "items/expnightwatch": {
        "faction": "Nightwatch",
        "origin": "Elite Garrison",
        "desc": "[Nightwatch] Blued titanium ballistic suit with emerald night-vision visor. Issued to Sector-07's perimeter veterans.",
    },
    "items/expbastion": {
        "faction": "TAC Vault",
        "origin": "Convoy EOD",
        "desc": "[TAC Vault] Desert-sand EOD juggernaut armor—the sister suit to the Overlord's cursed rig, safely scrubbed of off-world spores.",
    },

    # =========================================================================
    # 6 HAND-CRAFTED ELITE TACTICAL TOOLS
    # =========================================================================
    "items/expcaltrops": {
        "faction": "Ironwood",
        "origin": "Roadside Ambush",
        "desc": "[Ironwood] Canvas pouch of welded steel caltrops. Scatters across Highway 9 asphalt to trip rushing packs cold.",
    },
    "items/expwristpad": {
        "faction": "TAC Vault",
        "origin": "Orphanage Relay",
        "desc": "[TAC Vault] Rugged cyan-screen wrist terminal synced to the St. Jude Orphanage relay dish, displaying live wave telemetry.",
    },
    "items/expjawtrap": {
        "faction": "Ironwood",
        "origin": "Timberline Cabin",
        "desc": "[Ironwood] Heavy spring-steel bear trap with serrated clamping jaws. Locks armored walkers dead in their tracks.",
    },
    "items/expbuzzsaw": {
        "faction": "Foundry",
        "origin": "Mill Trap",
        "desc": "[Foundry] High-RPM steel mill disc bolted to hazard-orange guide rails. Slices through frontline hordes all night long.",
    },
    "items/expthermite": {
        "faction": "Foundry",
        "origin": "Breach Locker",
        "desc": "[Foundry] Copper-cased white-hot thermite charge built to cut rail steel—melts straight through armored zombie waves.",
    },
    "items/expsmokeflare": {
        "faction": "Nightwatch",
        "origin": "Artillery Net",
        "desc": "[Nightwatch] Crimson signal flare tuned to the surviving coastal artillery net. Calls down a devastating barrage on demand.",
    },

    # =========================================================================
    # 3 HAND-CRAFTED ELITE PETS & SUPPORT UNITS
    # =========================================================================
    "items/exprex": {
        "faction": "Precinct-9",
        "origin": "K9 Kennel",
        "desc": "[Precinct-9] Loyal sable German Shepherd K9 wearing his navy Precinct-9 collar. Fearless lunge keeps stragglers off the fence.",
    },
    "items/exphawkeye": {
        "faction": "TAC Vault",
        "origin": "Convoy Overwatch",
        "desc": "[TAC Vault] Steel-blue tactical quad-drone recovered from Convoy RE-TACCED. Tracks targets with cyan optics and crisp burst fire.",
    },
    "items/explongbow": {
        "faction": "TAC Vault",
        "origin": "Bunker Battery",
        "desc": "[TAC Vault] Olive heavy automated mortar unbolted from the orphanage roof. Faster shell cadence keeps late hordes pinned back.",
    },

    # =========================================================================
    # 3 ICONIC SECTOR-07 INFECTED & APEX BOSS
    # =========================================================================
    "zombies/expshieldhusk": {
        "faction": "Sector-07 Threat",
        "origin": "Precinct-9 Riot Line",
        "desc": "Fallen riot officer fused behind a scarred teal ballistic shield. Shrugs off light gunfire—bring penetration or explosives.",
    },
    "zombies/exptoxictrooper": {
        "faction": "Sector-07 Threat",
        "origin": "Orphanage Sump Containment",
        "desc": "Fallen CBRN trooper whose ruptured tanks vent glowing green-violet Anomaly-00 spore bile across your barricades.",
    },
    "zombies/expoverlord": {
        "faction": "Sector-07 Apex",
        "origin": "Subject-00 // Anomaly-00 Breach",
        "desc": "Commander Vance, fused to crimson Site-09 armor by a ruptured Anomaly-00 shard. Towering apex boss (1050 HP, $350 bounty).",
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
        d = v["desc"]
        assert 40 <= len(d) <= 155, f"Bad desc len ({len(d)}) for {k}: {d}"
        max_len = max(max_len, len(d))

    out_path = os.path.join(ROOT, "lore", "item_lore.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(LORE, f, indent=2, ensure_ascii=False)
    print(f"OK lore/item_lore.json: {len(LORE)} elite entities verified (max desc len = {max_len} chars)")


if __name__ == "__main__":
    main()

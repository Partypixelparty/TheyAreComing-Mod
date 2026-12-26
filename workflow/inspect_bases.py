# -*- coding: utf-8 -*-
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import expansion_common as C

b = C.Base()
print("=== VANILLA WEAPON BASE STATS ===")
for base in ("glock17", "deserteagle", "m500", "m1928", "m4", "akm", "remington870", "benellim4", "m240l", "flintmk1", "flamethrower2", "bow2"):
    ip, _, pp = b.item_files(base)
    ienv, _ = b.load(ip)
    id_ = C.parse_item_mb([o for o in ienv.objects if o.type.name == "MonoBehaviour"][0].get_raw_data())
    penv, _ = b.load(pp)
    for o in penv.objects:
        if o.type.name == "MonoBehaviour":
            rd = o.get_raw_data()
            if struct.unpack_from("<q", rd, 20)[0] == 1118:
                dmg, rec, shk = struct.unpack_from("<fff", rd, 0xE4)
                cap = struct.unpack_from("<i", rd, 0xF0)[0]
                auto = rd[0xF4]
                rel, rpm, pen, stop = struct.unpack_from("<ffff", rd, 0xF8)
                burst, rng = struct.unpack_from("<if", rd, 0x108)
                print(f"{base:15s} d{id_['bad']:2d} ${id_['cost']:5d} w={id_['weight']:.1f} | dmg={dmg:5.1f} rec={rec:4.1f} shk={shk:3.1f} cap={cap:3d} auto={auto} rel={rel:3.1f} rpm={rpm:6.1f} pen={pen:5.1f} stop={stop:5.1f} burst={burst} rng={rng:4.1f}")

print("\n=== DRONE1 & MORTAR ALL ATLASES ===")
for pbase in ("drone1", "mortar"):
    for atl in (C.WEAPON_ATLAS_ORIG, C.TOOLS_ATLAS_ORIG, C.PLAYERBODY_ATLAS_ORIG, C.DOGCLAF_ATLAS_ORIG):
        a, p, r = b.discover(pbase, (atl,))
        if p:
            print(pbase, atl[:8], sorted(p.items()))

print("\n=== VANILLA SUIT & MELEE BASE STATS ===")
for base in ("survivorsuit", "riotsuit", "militarychemicalsuit", "poweredsuit", "azsuit", "juggernautsuit"):
    ip, _, pp = b.item_files(base)
    ienv, _ = b.load(ip)
    id_ = C.parse_item_mb([o for o in ienv.objects if o.type.name == "MonoBehaviour"][0].get_raw_data())
    penv, _ = b.load(pp)
    for o in penv.objects:
        if o.type.name == "MonoBehaviour" and struct.unpack_from("<q", o.get_raw_data(), 20)[0] == 1313:
            arm, st, sp, kick, vr = struct.unpack_from("<fffif", o.get_raw_data(), 0x2C)
            print(f"S {base:22s} d{id_['bad']:2d} ${id_['cost']:5d} | arm={arm:6.1f} str={st:4.1f} spd={sp:4.2f} kick={kick:2d} vr={vr:.2f}")

for base in ("crowbar", "combatknife", "hammer", "vikingaxe", "chainsaw", "muramasa", "darksaber", "spear2"):
    ip, _, pp = b.item_files(base)
    ienv, _ = b.load(ip)
    id_ = C.parse_item_mb([o for o in ienv.objects if o.type.name == "MonoBehaviour"][0].get_raw_data())
    penv, _ = b.load(pp)
    for o in penv.objects:
        if o.type.name == "MonoBehaviour" and struct.unpack_from("<q", o.get_raw_data(), 20)[0] == 378:
            rd = o.get_raw_data()
            dmg = struct.unpack_from("<f", rd, 0x44)[0]
            rng = struct.unpack_from("<f", rd, 0x54)[0]
            kb = struct.unpack_from("<f", rd, 0x5C)[0]
            print(f"M {base:15s} d{id_['bad']:2d} ${id_['cost']:5d} | dmg={dmg:5.1f} rng={rng:4.2f} kb={kb:5.1f}")

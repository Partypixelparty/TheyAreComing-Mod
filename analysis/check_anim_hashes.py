# -*- coding: utf-8 -*-
import zipfile, zlib, UnityPy

z = zipfile.ZipFile(r"mod_build\orig\base.apk")
raw = z.read("assets/bin/Data/e94ba2f86cb459b4c8a8e592191d86e9")
ac = [o for o in UnityPy.load(raw).objects if o.type.name == "AnimatorController"][0].read_typetree()

# Check exact hash function (CRC32 vs Unity StringToHash)
for name in ("MagazineSCARH", "MagazineKS23", "MagazineM249", "MagazineSRSA2"):
    tos_hits = [h for h, s in ac["m_TOS"] if s == name]
    c = zlib.crc32(name.encode("utf-8")) & 0xFFFFFFFF
    print(f"{name:16s} tos={hex(tos_hits[0])} crc32={hex(c)} match={tos_hits[0]==c}")

tos = dict(ac["m_TOS"])
states = ac["m_Controller"]["m_StateMachineArray"][0]["data"]["m_StateConstantArray"]
print(f"\nTotal states: {len(states)}")
for i, s in enumerate(states):
    d = s["data"]
    nm = tos.get(d["m_NameID"], hex(d["m_NameID"]))
    if any(k in nm for k in ("SCARH", "KS23", "M249", "SRSA2")):
        print(f"  state {i:3d}: name={nm:20s} nameID={hex(d['m_NameID'])} pathID={hex(d['m_PathID'])} speed={d['m_Speed']:.2f}")

# Check m_TOS sorting
tos_hashes = [h for h, _ in ac["m_TOS"]]
print("\nm_TOS sorted by hash?:", tos_hashes == sorted(tos_hashes))
print("m_Controller params:", [(p["data"]["m_ID"], tos.get(p["data"]["m_ID"])) for p in ac["m_Controller"]["m_Values"]["data"]["m_ValueArray"]])

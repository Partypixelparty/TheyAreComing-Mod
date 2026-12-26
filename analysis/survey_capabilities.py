# -*- coding: utf-8 -*-
"""Extract all Assembly-CSharp game classes and key fields from dump.cs."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUMP = os.path.join(ROOT, "analysis", "Il2CppDumper", "dump.cs")
txt = open(DUMP, encoding="utf-8", errors="ignore").read()

# Find Assembly-CSharp TypeDefIndex range from image list at top of dump.cs
for ln in txt.splitlines()[:120]:
    if "Assembly-CSharp" in ln or "Image " in ln:
        if any(k in ln for k in ("Assembly-CSharp", "0:", "1:", "2:", "3:", "4:", "5:", "6:", "7:", "8:", "9:", "10:", "11:", "12:", "13:", "14:", "15:", "16:", "17:", "18:", "19:", "20:", "21:", "22:", "23:", "24:", "25:", "26:", "27:", "28:", "29:", "30:", "31:", "32:", "33:", "34:", "35:")):
            print(ln)

# Extract classes in Assembly-CSharp
blocks = re.split(r"(?=// Namespace: )", txt)
ac_classes = []
for b in blocks:
    m_idx = re.search(r"// TypeDefIndex:\s*(\d+)", b)
    if not m_idx:
        continue
    idx = int(m_idx.group(1))
    m_ns = re.match(r"// Namespace:\s*([^\r\n]*)", b)
    ns = m_ns.group(1).strip() if m_ns else ""
    m_cls = re.search(r"(?:public|internal|private)\s+(?:abstract\s+|sealed\s+|static\s+)*(class|struct|enum)\s+([^\s:<{]+)(?:\s*:\s*([^\r\n{]+))?", b)
    if not m_cls:
        continue
    kind, cname, base = m_cls.group(1), m_cls.group(2), (m_cls.group(3) or "").strip()
    if "." in cname or cname.startswith("<"):
        continue
    # Assembly-CSharp usually has empty namespace and mono behaviours / game types
    if ns == "" and idx > 3500:
        ac_classes.append((idx, kind, cname, base, b))

print(f"\nAssembly-CSharp root types ({len(ac_classes)}):")
for idx, kind, cname, base, _ in ac_classes:
    print(f"  [{idx}] {kind:6s} {cname:28s}" + (f" : {base.split('//')[0].strip()}" if base else ""))

print("\n=== DETAILED FIELDS OF CORE GAME CLASSES ===")
targets = {
    "Item", "ItemType", "Weapon", "WeaponOverload", "MeleeWeapon",
    "Tool", "Turret", "Player", "PlayerBody", "Suit", "Pet", "Chicken",
    "CampaignGame", "Zombie", "Bullet", "Explosive", "Grenade", "Landmine",
    "AirStrike", "Drone", "Laser", "Flamethrower", "Rocket", "Mortar", "Trap"
}
for idx, kind, cname, base, b in ac_classes:
    if cname in targets or any(w in cname.lower() for w in ("weapon", "bullet", "proj", "explo", "mine", "bomb", "suit", "pet", "turret", "tool", "trap", "zombie", "boss", "air", "fire", "flame", "laser", "shield", "drone", "skill", "buff", "perk")):
        print(f"\n--- {cname} ({kind} : {base.split('//')[0].strip()}) ---")
        for ln in b.splitlines():
            s = ln.strip()
            if not s or s.startswith("[") or s.startswith("// RVA") or s.startswith("// Namespace"):
                continue
            print("  " + s)

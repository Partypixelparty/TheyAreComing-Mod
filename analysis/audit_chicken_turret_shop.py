# -*- coding: utf-8 -*-
"""Inspect Turret::Start, Chicken::Start/CheckAndDeploy/DropEggEnd, and CampaignShop::Choose loop."""
import os, re, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO_PATH = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
DUMP = os.path.join(ROOT, "analysis", "Il2CppDumper", "dump.cs")

so = open(SO_PATH, "rb").read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

def dis(va_start, n):
    out = []
    for i in range(n):
        va = va_start + i * 4
        w = struct.unpack_from("<I", so, va - 0x4000)[0]
        ins = next(md.disasm(struct.pack("<I", w), va), None)
        out.append(f"  {va:08x}: {w:08x}  {ins.mnemonic:8s} {ins.op_str}")
    return "\n".join(out)

dump_txt = open(DUMP, encoding="utf-8", errors="ignore").read()
chk_blk = dump_txt.split("public class Chicken : MonoBehaviour")[1].split("public class Config")[0]
print("=== Chicken methods ===")
print(chk_blk)

for m in re.finditer(r"RVA:\s*(0x[0-9A-Fa-f]+)[^\n]*\n\t(?:public|private) void (\w+)\(", chk_blk):
    name = m.group(2)
    if name in ("Start", "CheckAndDeploy", "DropEggStart", "DropEggEnd"):
        va = int(m.group(1), 16)
        print(f"\n--- Chicken::{name} ({va:#x}) ---")
        print(dis(va, 85))

print("\n--- Turret::Start (0x10E55F0..0x10E56DC) ---")
print(dis(0x010E55F0, 60))

print("\n--- CampaignShop::Choose quantity loop (0x10BF960..0x10BFA8C) ---")
print(dis(0x010BF960, 76))

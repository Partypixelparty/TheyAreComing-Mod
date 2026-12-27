# -*- coding: utf-8 -*-
"""Generate and Capstone-verify the 3 ARM64 C-hook trampolines for custom weapon mechanics
(CampaignGame::FixedUpdate, Zombie::OnHit, MeleeWeapon::OnTriggerEnter2D).

Placed cleanly in the unused RX tail of libil2cpp.so starting at 0x02439740
(immediately after EXT_CAVE_END_VA = 0x02439738, zero overlap with any of the 68 mod-menu patches).
"""
import os, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO = os.path.join(ROOT, "mod_build", "orig", "libil2cpp.so")
data = open(SO, "rb").read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)


def va2off(va): return va - 0x4000
def word(va): return struct.unpack_from("<I", data, va2off(va))[0]


def enc_b(from_va, to_va):
    d = to_va - from_va
    assert d % 4 == 0 and -(1 << 27) <= d < (1 << 27), f"b OOR {d:#x}"
    return 0x14000000 | ((d >> 2) & 0x03FFFFFF)


def enc_cbz_x(rt, from_va, to_va):
    d = to_va - from_va
    assert d % 4 == 0 and -(1 << 20) <= d < (1 << 20)
    return 0xB4000000 | (((d >> 2) & 0x7FFFF) << 5) | rt


def enc_cbnz_x(rt, from_va, to_va):
    d = to_va - from_va
    assert d % 4 == 0 and -(1 << 20) <= d < (1 << 20)
    return 0xB5000000 | (((d >> 2) & 0x7FFFF) << 5) | rt


def enc_ldr_lit_x(rt, from_va, lit_va):
    d = lit_va - from_va
    assert d % 4 == 0
    return 0x58000000 | (((d >> 2) & 0x7FFFF) << 5) | rt


MECH_BASE        = 0x02439740
MECH_FN_FIXED_VA = 0x02439740  # .quad &tac_on_fixed_update
MECH_FN_HIT_VA   = 0x02439748  # .quad &tac_on_zombie_hit
MECH_FN_MELEE_VA = 0x02439750  # .quad &tac_on_melee_hit

FIXED_TRAMP_VA   = 0x02439758  # 7 words -> 0x02439774
HIT_TRAMP_VA     = 0x02439774  # 10 words -> 0x0243979C
MELEE_TRAMP_VA   = 0x0243979C  # 10 words -> 0x024397C4
MECH_END_VA      = 0x024397C4

HOOK_SITES = [
    ("fixed", 0x010BAE50, 0xB941EE68, FIXED_TRAMP_VA),  # CampaignGame::FixedUpdate: ldr w8, [x19, #0x1ec]
    ("hit",   0x010EA7A8, 0xB4001FF5, HIT_TRAMP_VA),    # Zombie::OnHit: cbz x21, #0x10eaba4
    ("melee", 0x010D2B80, 0xAA0003F4, MELEE_TRAMP_VA),  # MeleeWeapon::OnTriggerEnter2D: mov x20, x0
]


def build_mech_tramps():
    # Verify original words at all 3 hook sites against libil2cpp.so
    for name, va, exp_orig, _ in HOOK_SITES:
        act = word(va)
        assert act == exp_orig, f"{name} @ {va:#x}: orig {act:#010x} != {exp_orig:#010x}"

    tramps = {}

    # 1. FIXED_TRAMP @ 0x02439758 (7 words)
    s = FIXED_TRAMP_VA
    tramps["fixed"] = (s, [
        0xA9BF7BFD,                                  # +0:  stp x29, x30, [sp, #-0x10]!
        0xAA1303E0,                                  # +4:  mov x0, x19 (CampaignGame*)
        enc_ldr_lit_x(16, s + 8, MECH_FN_FIXED_VA),  # +8:  ldr x16, MECH_FN_FIXED_VA
        0xD63F0200,                                  # +12: blr x16
        0xA8C17BFD,                                  # +16: ldp x29, x30, [sp], #0x10
        0xB941EE68,                                  # +20: ldr w8, [x19, #0x1ec] (original)
        enc_b(s + 24, 0x010BAE54),                   # +24: b 0x010BAE54
    ])

    # 2. HIT_TRAMP @ 0x02439774 (10 words)
    s = HIT_TRAMP_VA
    tramps["hit"] = (s, [
        enc_cbnz_x(21, s + 0, s + 8),                # +0:  cbnz x21, +8 (BodyPart* != NULL)
        enc_b(s + 4, 0x010EABA4),                    # +4:  b 0x010EABA4 (original null branch)
        0xA9BF7BFD,                                  # +8:  stp x29, x30, [sp, #-0x10]!
        0xAA1303E0,                                  # +12: mov x0, x19 (Zombie*)
        0xAA1503E1,                                  # +16: mov x1, x21 (BodyPart*)
        0xAA1403E2,                                  # +20: mov x2, x20 (Weapon*)
        enc_ldr_lit_x(16, s + 24, MECH_FN_HIT_VA),   # +24: ldr x16, MECH_FN_HIT_VA
        0xD63F0200,                                  # +28: blr x16
        0xA8C17BFD,                                  # +32: ldp x29, x30, [sp], #0x10
        enc_b(s + 36, 0x010EA7AC),                   # +36: b 0x010EA7AC
    ])

    # 3. MELEE_TRAMP @ 0x0243979C (10 words)
    s = MELEE_TRAMP_VA
    tramps["melee"] = (s, [
        0xAA0003F4,                                  # +0:  mov x20, x0 (original)
        enc_cbz_x(20, s + 4, s + 36),                # +4:  cbz x20, +32 (skip if null)
        0xA9BF7BE8,                                  # +8:  stp x8, x30, [sp, #-0x10]!
        0xAA1303E0,                                  # +12: mov x0, x19 (MeleeWeapon*)
        0xAA1403E1,                                  # +16: mov x1, x20 (BodyPart*)
        enc_ldr_lit_x(16, s + 20, MECH_FN_MELEE_VA), # +20: ldr x16, MECH_FN_MELEE_VA
        0xD63F0200,                                  # +24: blr x16
        0xA8C17BE8,                                  # +28: ldp x8, x30, [sp], #0x10
        0xD503201F,                                  # +32: nop
        enc_b(s + 36, 0x010D2B84),                   # +36: b 0x010D2B84
    ])

    # Verify non-overlap & end boundary
    assert FIXED_TRAMP_VA + len(tramps["fixed"][1]) * 4 == HIT_TRAMP_VA
    assert HIT_TRAMP_VA + len(tramps["hit"][1]) * 4 == MELEE_TRAMP_VA
    assert MELEE_TRAMP_VA + len(tramps["melee"][1]) * 4 == MECH_END_VA
    return tramps


if __name__ == "__main__":
    tramps = build_mech_tramps()
    for name, va, orig, target in HOOK_SITES:
        b_ins = enc_b(va, target)
        print(f"HOOK {name:6s} @ 0x{va:08X}: orig=0x{orig:08X}u  patched=0x{b_ins:08X}u -> 0x{target:08X}")
    for name, (va, ws) in tramps.items():
        print(f"\nstatic const uint32_t g_mech_{name}_tramp[{len(ws)}] = {{")
        print("    " + ", ".join(f"0x{w:08X}u" for w in ws) + ",")
        print("};")
        raw = b"".join(struct.pack("<I", w) for w in ws)
        for ins in md.disasm(raw, va):
            print(f"  // 0x{ins.address:08X}: {ins.mnemonic:8s} {ins.op_str}")

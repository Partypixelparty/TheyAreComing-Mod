# -*- coding: utf-8 -*-
"""Generate and verify ARM64 code-cave stubs for consumable-only `buys` bypass."""
import struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

SO_PATH = r"mod_build\orig\libil2cpp.so"
CAVE_BASE = 0x02439400
CAVE_END_LIMIT = 0x0243A000  # Guaranteed within final RX page (4KB and 16KB safe)


def va2off(va: int) -> int:
    # PT_LOAD[1]: vaddr=0xe0c904, off=0xe08904 -> delta 0x4000
    return va - 0x4000


def enc_b(from_va: int, to_va: int) -> int:
    diff = to_va - from_va
    assert diff % 4 == 0 and -(1 << 27) <= diff < (1 << 27), f"b out of range: {diff:#x}"
    return 0x14000000 | ((diff >> 2) & 0x03FFFFFF)


def enc_bcond(from_va: int, to_va: int, cond: int) -> int:
    diff = to_va - from_va
    assert diff % 4 == 0 and -(1 << 20) <= diff < (1 << 20), f"bcond out of range: {diff:#x}"
    return 0x54000000 | (((diff >> 2) & 0x7FFFF) << 5) | cond


def enc_cbz_x(rt: int, from_va: int, to_va: int) -> int:
    diff = to_va - from_va
    assert diff % 4 == 0 and -(1 << 20) <= diff < (1 << 20)
    return 0xB4000000 | (((diff >> 2) & 0x7FFFF) << 5) | rt


def enc_cbz_w(rt: int, from_va: int, to_va: int) -> int:
    diff = to_va - from_va
    assert diff % 4 == 0 and -(1 << 20) <= diff < (1 << 20)
    return 0x34000000 | (((diff >> 2) & 0x7FFFF) << 5) | rt


def enc_cbnz_w(rt: int, from_va: int, to_va: int) -> int:
    diff = to_va - from_va
    assert diff % 4 == 0 and -(1 << 20) <= diff < (1 << 20)
    return 0x35000000 | (((diff >> 2) & 0x7FFFF) << 5) | rt


def enc_tbz_w(rt: int, bit: int, from_va: int, to_va: int) -> int:
    diff = to_va - from_va
    assert diff % 4 == 0 and -(1 << 15) <= diff < (1 << 15)
    b5 = (bit >> 5) & 1
    b40 = bit & 0x1F
    return 0x36000000 | (b5 << 31) | (b40 << 19) | (((diff >> 2) & 0x3FFF) << 5) | rt


def enc_ldr_x(rt: int, rn: int, off: int) -> int:
    assert off % 8 == 0
    return 0xF9400000 | ((off // 8) << 10) | (rn << 5) | rt


def enc_ldr_w(rt: int, rn: int, off: int) -> int:
    assert off % 4 == 0
    return 0xB9400000 | ((off // 4) << 10) | (rn << 5) | rt


def enc_cmp_w_imm(rn: int, imm: int) -> int:
    return 0x7100001F | (imm << 10) | (rn << 5)


def enc_cmp_w_reg(rn: int, rm: int) -> int:
    return 0x6B00001F | (rm << 16) | (rn << 5)


def enc_mov_w_1(rd: int) -> int:
    return 0x52800020 | rd


def enc_mov_w_0(rd: int) -> int:
    return 0x2A1F03E0 | rd


def build_stubs():
    stubs = []
    pc = CAVE_BASE

    def add(patch_idx, name, site, orig_word, builder):
        nonlocal pc
        start = pc
        words = builder(start)
        stubs.append((patch_idx, name, site, orig_word, start, words))
        pc += len(words) * 4

    # ItemType: Weapon=0, MeleeWeapon=1 (keep original limits)
    # Suit=2, Tool=3, Service=4, Pet=5, Gold=6 (bypass limits)

    # Patch 2 @ 0x010BF0B0 in CampaignShop::Choose:
    # orig: 0x540003AA (b.ge #0x10bf124); x19 = Item*, preserve w8, w9
    add(2, "p2_buymax", 0x010BF0B0, 0x540003AA, lambda s: [
        enc_cbz_x(19, s + 0, s + 24),          # +0:  cbz x19, .orig (+24)
        enc_ldr_w(16, 19, 0x3C),               # +4:  ldr w16, [x19, #0x3c]
        enc_cbz_w(16, s + 8, s + 24),          # +8:  cbz w16, .orig (+24)
        enc_cmp_w_imm(16, 1),                  # +12: cmp w16, #1
        enc_bcond(s + 16, s + 24, 0),          # +16: b.eq .orig (+24)
        enc_b(s + 20, 0x010BF0B4),             # +20: b #0x10bf0b4 (bypass)
        enc_cmp_w_reg(8, 9),                   # +24: cmp w8, w9 (.orig)
        enc_bcond(s + 28, s + 36, 11),         # +28: b.lt +8 (skip return)
        enc_b(s + 32, 0x010BF124),             # +32: b #0x10bf124 (original b.ge target)
        enc_b(s + 36, 0x010BF0B4),             # +36: b #0x10bf0b4 (continue)
    ])

    # Patch 7 @ 0x010C0DFC in CampaignShop::Start:
    # orig: 0x340005E8 (cbz w8, #0x10c0eb8); x24 = &itemClone (Item**), preserve w8
    add(7, "p7_limit", 0x010C0DFC, 0x340005E8, lambda s: [
        enc_ldr_x(16, 24, 0),                  # +0:  ldr x16, [x24]
        enc_cbz_x(16, s + 4, s + 28),          # +4:  cbz x16, .orig (+28)
        enc_ldr_w(16, 16, 0x3C),               # +8:  ldr w16, [x16, #0x3c]
        enc_cbz_w(16, s + 12, s + 28),         # +12: cbz w16, .orig (+28)
        enc_cmp_w_imm(16, 1),                  # +16: cmp w16, #1
        enc_bcond(s + 20, s + 28, 0),          # +20: b.eq .orig (+28)
        enc_b(s + 24, 0x010C0EB8),             # +24: b #0x10c0eb8 (bypass limit)
        enc_cbnz_w(8, s + 28, s + 36),         # +28: cbnz w8, +8 (.orig inverted)
        enc_b(s + 32, 0x010C0EB8),             # +32: b #0x10c0eb8 (original cbz target)
        enc_b(s + 36, 0x010C0E00),             # +36: b #0x10c0e00 (continue limit check)
    ])

    # Patch 11 @ 0x010BF468 in CampaignShop::Choose:
    # orig: 0x2A1F03E1 (mov w1, wzr); x19 = Item*
    add(11, "p11_moneybtn", 0x010BF468, 0x2A1F03E1, lambda s: [
        enc_cbz_x(19, s + 0, s + 28),          # +0:  cbz x19, .orig (+28)
        enc_ldr_w(16, 19, 0x3C),               # +4:  ldr w16, [x19, #0x3c]
        enc_cbz_w(16, s + 8, s + 28),          # +8:  cbz w16, .orig (+28)
        enc_cmp_w_imm(16, 1),                  # +12: cmp w16, #1
        enc_bcond(s + 16, s + 28, 0),          # +16: b.eq .orig (+28)
        enc_mov_w_1(1),                        # +20: mov w1, #1 (keep active)
        enc_b(s + 24, 0x010BF46C),             # +24: b #0x10bf46c
        enc_mov_w_0(1),                        # +28: mov w1, wzr (.orig: hide)
        enc_b(s + 32, 0x010BF46C),             # +32: b #0x10bf46c
    ])

    # Patch 12 @ 0x010BF488 in CampaignShop::Choose:
    # orig: 0x2A1F03E1 (mov w1, wzr); x19 = Item*
    add(12, "p12_goldbtn", 0x010BF488, 0x2A1F03E1, lambda s: [
        enc_cbz_x(19, s + 0, s + 28),          # +0:  cbz x19, .orig (+28)
        enc_ldr_w(16, 19, 0x3C),               # +4:  ldr w16, [x19, #0x3c]
        enc_cbz_w(16, s + 8, s + 28),          # +8:  cbz w16, .orig (+28)
        enc_cmp_w_imm(16, 1),                  # +12: cmp w16, #1
        enc_bcond(s + 16, s + 28, 0),          # +16: b.eq .orig (+28)
        enc_mov_w_1(1),                        # +20: mov w1, #1 (keep active)
        enc_b(s + 24, 0x010BF48C),             # +24: b #0x10bf48c
        enc_mov_w_0(1),                        # +28: mov w1, wzr (.orig: hide)
        enc_b(s + 32, 0x010BF48C),             # +32: b #0x10bf48c
    ])

    # Patch 13 @ 0x010BF4A8 in CampaignShop::Choose:
    # orig: 0x52800021 (mov w1, #1); x19 = Item*
    add(13, "p13_bought", 0x010BF4A8, 0x52800021, lambda s: [
        enc_cbz_x(19, s + 0, s + 28),          # +0:  cbz x19, .orig (+28)
        enc_ldr_w(16, 19, 0x3C),               # +4:  ldr w16, [x19, #0x3c]
        enc_cbz_w(16, s + 8, s + 28),          # +8:  cbz w16, .orig (+28)
        enc_cmp_w_imm(16, 1),                  # +12: cmp w16, #1
        enc_bcond(s + 16, s + 28, 0),          # +16: b.eq .orig (+28)
        enc_mov_w_0(1),                        # +20: mov w1, wzr (hide BoughtText)
        enc_b(s + 24, 0x010BF4AC),             # +24: b #0x10bf4ac
        enc_mov_w_1(1),                        # +28: mov w1, #1 (.orig: show BoughtText)
        enc_b(s + 32, 0x010BF4AC),             # +32: b #0x10bf4ac
    ])

    # Patch 15 @ 0x010C0C6C in CampaignShop::Start:
    # orig: 0x37000700 (tbnz w0, #0, #0x10c0d4c); x23 = &item (Item**), preserve w0
    add(15, "p15_outofstock", 0x010C0C6C, 0x37000700, lambda s: [
        enc_ldr_x(16, 23, 0),                  # +0:  ldr x16, [x23]
        enc_cbz_x(16, s + 4, s + 28),          # +4:  cbz x16, .orig (+28)
        enc_ldr_w(16, 16, 0x3C),               # +8:  ldr w16, [x16, #0x3c]
        enc_cbz_w(16, s + 12, s + 28),         # +12: cbz w16, .orig (+28)
        enc_cmp_w_imm(16, 1),                  # +16: cmp w16, #1
        enc_bcond(s + 20, s + 28, 0),          # +20: b.eq .orig (+28)
        enc_b(s + 24, 0x010C0C70),             # +24: b #0x10c0c70 (skip OutOfStock)
        enc_tbz_w(0, 0, s + 28, s + 36),       # +28: tbz w0, #0, +8 (.orig inverted)
        enc_b(s + 32, 0x010C0D4C),             # +32: b #0x10c0d4c (original tbnz target)
        enc_b(s + 36, 0x010C0C70),             # +36: b #0x10c0c70 (continue)
    ])

    assert pc <= CAVE_END_LIMIT, f"cave overflow: {pc:#x} > {CAVE_END_LIMIT:#x}"
    return stubs, pc


def main():
    data = open(SO_PATH, "rb").read()
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    stubs, end_pc = build_stubs()

    print(f"Cave range: {CAVE_BASE:#010x}..{end_pc:#010x} ({end_pc - CAVE_BASE} bytes)")
    print()

    for idx, name, site, orig_word, start, words in stubs:
        actual = struct.unpack_from("<I", data, va2off(site))[0]
        assert actual == orig_word, f"patch {idx}: expected {orig_word:#x}, got {actual:#x}"
        entry_b = enc_b(site, start)
        entry_ins = next(md.disasm(struct.pack("<I", entry_b), site))
        print(f"PATCH {idx:2d} {name:16s} @ {site:#010x} orig=0x{orig_word:08X} -> 0x{entry_b:08X} ({entry_ins.mnemonic} {entry_ins.op_str})")
        raw = b"".join(struct.pack("<I", w) for w in words)
        for ins in md.disasm(raw, start):
            w = struct.unpack_from("<I", ins.bytes, 0)[0]
            print(f"    {ins.address:08x}: 0x{w:08X}  {ins.mnemonic:8s} {ins.op_str}")
        print()

    print("/* C array for modtac.c */")
    all_words = []
    for idx, name, site, orig_word, start, words in stubs:
        off = (start - CAVE_BASE) // 4
        print(f"    /* {name}: patch {idx} @ {site:#010x}, cave +{off*4:#x} ({len(words)} insns) */")
        for i in range(0, len(words), 3):
            chunk = ", ".join(f"0x{w:08X}u" for w in words[i:i+3])
            print(f"    {chunk},")
        all_words.extend(words)
    print(f"/* total words: {len(all_words)} ({len(all_words)*4} bytes) */")


if __name__ == "__main__":
    main()

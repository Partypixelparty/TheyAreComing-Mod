# -*- coding: utf-8 -*-
"""Generate and Capstone-verify ALL new v5 patches and ARM64 code caves."""
import struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

SO = r"mod_build\orig\libil2cpp.so"
data = open(SO, "rb").read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

def va2off(va): return va - 0x4000
def word(va): return struct.unpack_from("<I", data, va2off(va))[0]

def enc_b(from_va, to_va):
    d = to_va - from_va
    assert d % 4 == 0 and -(1 << 27) <= d < (1 << 27), f"b OOR {d:#x}"
    return 0x14000000 | ((d >> 2) & 0x03FFFFFF)

def enc_bl(from_va, to_va):
    d = to_va - from_va
    assert d % 4 == 0 and -(1 << 27) <= d < (1 << 27), f"bl OOR {d:#x}"
    return 0x94000000 | ((d >> 2) & 0x03FFFFFF)

def enc_bcond(from_va, to_va, cond):
    d = to_va - from_va
    assert d % 4 == 0 and -(1 << 20) <= d < (1 << 20)
    return 0x54000000 | (((d >> 2) & 0x7FFFF) << 5) | cond

def enc_cbz_x(rt, from_va, to_va):
    d = to_va - from_va
    return 0xB4000000 | (((d >> 2) & 0x7FFFF) << 5) | rt

def enc_cbz_w(rt, from_va, to_va):
    d = to_va - from_va
    return 0x34000000 | (((d >> 2) & 0x7FFFF) << 5) | rt

def enc_cbnz_w(rt, from_va, to_va):
    d = to_va - from_va
    return 0x35000000 | (((d >> 2) & 0x7FFFF) << 5) | rt

def enc_ldr_lit_x(rt, from_va, lit_va):
    d = lit_va - from_va
    assert d % 4 == 0
    return 0x58000000 | (((d >> 2) & 0x7FFFF) << 5) | rt

def enc_ldr_w(rt, rn, off): return 0xB9400000 | ((off // 4) << 10) | (rn << 5) | rt
def enc_str_w(rt, rn, off): return 0xB9000000 | ((off // 4) << 10) | (rn << 5) | rt
def enc_ldr_x(rt, rn, off): return 0xF9400000 | ((off // 8) << 10) | (rn << 5) | rt
def enc_ldr_s(rt, rn, off): return 0xBD400000 | ((off // 4) << 10) | (rn << 5) | rt
def enc_add_w(rd, rn, rm): return 0x0B000000 | (rm << 16) | (rn << 5) | rd
def enc_mul_w(rd, rn, rm): return 0x1B007C00 | (rm << 16) | (rn << 5) | rd
def enc_sub_w_imm(rd, rn, imm): return 0x51000000 | (imm << 10) | (rn << 5) | rd
def enc_cmp_w_imm(rn, imm): return 0x7100001F | (imm << 10) | (rn << 5)
def enc_ldr_x_reg_lsl3(rt, rn, rm): return 0xF8607800 | (rm << 16) | (rn << 5) | rt  # ldr xt, [xn, xm, lsl #3]

# Offsets in mod_state_t (all 4-byte aligned, .bss in libmodtac.so)
ST_DMG      = 0x00  # float dmg_mult
ST_PLRSPD   = 0x04  # float player_speed
ST_ZMBSPD   = 0x08  # float zombie_speed
ST_GOLDMULT = 0x0C  # int32 gold_mult
ST_BURST    = 0x10  # int32 burst_count
ST_WAVESZ   = 0x14  # int32 wave_size
ST_ADDGOLD  = 0x18  # int32 pending_addgold
ST_SKIPDAY  = 0x1C  # int32 pending_skipday
ST_NUKE     = 0x20  # int32 pending_nuke
ST_SETDAY   = 0x24  # int32 pending_setday
ST_INSTA    = 0x28  # int32 instaplace_armed
ST_PLACECNT = 0x2C  # int32 placecount (1..250, for ItemType.Tool == 3 only)

EXT_BASE = 0x02439500
# 8-byte aligned literal slot holding &g_state right at EXT_BASE (patched at runtime!)
STATE_PTR_VA    = EXT_BASE            # 0x02439500 (8 bytes: .quad &g_state)
DMG_CAVE_VA     = 0x02439508          # 20 bytes
GOLD_CAVE_VA    = 0x0243951C          # 20 bytes
ZSPD_CAVE_VA    = 0x02439530          # 12 bytes
WAVE_CAVE_VA    = 0x0243953C          # 12 bytes
BRST_CAVE_VA    = 0x02439548          # 12 bytes
MAIN_CAVE_VA    = 0x02439560          # main-thread one-shot dispatcher (57 words -> 0x02439644)
IPRE_CAVE_VA    = 0x02439650          # instaplace pre-hook @ 0x010B8C70 (6 words -> 0x02439668)
IPOST_CAVE_VA   = 0x02439670          # instaplace post-hook @ 0x010B8E40 (20 words -> 0x024396C0)
IRELOAD_CAVE_VA = 0x024396C0          # instareload @ Weapon::Reload 0x010D5BC4 (14 words -> 0x024396F8)
MULTI1_CAVE_VA  = 0x024396F8          # multiitem @ 0x010BF9E0 (8 words -> 0x02439718)
MULTI2_CAVE_VA  = 0x02439718          # multiitem @ 0x010BFA78 (8 words -> 0x02439738)

def build_ext_caves():
    caves = {}

    # DMG_CAVE @ 0x02439508 (replaces 0x010B0A34: ldr s1, [x20, #0x28])
    s = DMG_CAVE_VA
    caves["dmg"] = (s, [
        enc_ldr_s(1, 20, 0x28),                  # +0:  ldr s1, [x20, #0x28]
        enc_ldr_lit_x(16, s + 4, STATE_PTR_VA),  # +4:  ldr x16, STATE_PTR
        enc_ldr_s(16, 16, ST_DMG),               # +8:  ldr s16, [x16, #ST_DMG]
        0x1E300821,                              # +12: fmul s1, s1, s16
        enc_b(s + 16, 0x010B0A38),               # +16: b #0x10b0a38
    ])

    # GOLD_CAVE @ 0x02439518 (replaces 0x010AF638: add w9, w9, w19)
    s = GOLD_CAVE_VA
    caves["gold"] = (s, [
        enc_ldr_lit_x(16, s + 0, STATE_PTR_VA),  # +0:  ldr x16, STATE_PTR
        enc_ldr_w(17, 16, ST_GOLDMULT),          # +4:  ldr w17, [x16, #ST_GOLDMULT]
        enc_mul_w(17, 19, 17),                   # +8:  mul w17, w19, w17
        enc_add_w(9, 9, 17),                     # +12: add w9, w9, w17
        enc_b(s + 16, 0x010AF63C),               # +16: b #0x10af63c
    ])

    # ZSPD_CAVE @ 0x02439528 (replaces 0x010E90B8: ldr s8, [x19, #0x48])
    s = ZSPD_CAVE_VA
    caves["zspd"] = (s, [
        enc_ldr_lit_x(16, s + 0, STATE_PTR_VA),  # +0:  ldr x16, STATE_PTR
        enc_ldr_s(8, 16, ST_ZMBSPD),             # +4:  ldr s8, [x16, #ST_ZMBSPD]
        enc_b(s + 8, 0x010E90BC),                # +8:  b #0x10e90bc
    ])

    # WAVE_CAVE @ 0x02439534 (replaces 0x010B7FFC: fcvtzs w8, s8)
    s = WAVE_CAVE_VA
    caves["wave"] = (s, [
        enc_ldr_lit_x(16, s + 0, STATE_PTR_VA),  # +0:  ldr x16, STATE_PTR
        enc_ldr_w(8, 16, ST_WAVESZ),             # +4:  ldr w8, [x16, #ST_WAVESZ]
        enc_b(s + 8, 0x010B8000),                # +8:  b #0x10b8000
    ])

    # BRST_CAVE @ 0x02439540 (replaces 0x010E86E0: ldr w8, [x19, #0xc0])
    s = BRST_CAVE_VA
    caves["burst"] = (s, [
        enc_ldr_lit_x(16, s + 0, STATE_PTR_VA),  # +0:  ldr x16, STATE_PTR
        enc_ldr_w(8, 16, ST_BURST),              # +4:  ldr w8, [x16, #ST_BURST]
        enc_b(s + 8, 0x010E86E4),                # +8:  b #0x10e86e4
    ])

    # Check non-overlap!
    items = sorted((va, va + len(ws) * 4, name) for name, (va, ws) in caves.items())
    for i in range(len(items) - 1):
        assert items[i][1] <= items[i+1][0], f"OVERLAP {items[i]} vs {items[i+1]}"

    # MAIN_CAVE @ 0x02439550 (replaces 0x010BAE4C: str wzr, [sp, #0xc] in CampaignGame::FixedUpdate)
    # x19 = CampaignGame* (this). Callee-saved x20, x21, x22, x30 are saved in prologue.
    # Safe to clobber x0-x18 (caller-saved), preserve x19! Save x20, x21, x22 on stack if used.
    s = MAIN_CAVE_VA
    # Use small stack frame: sub sp, sp, #0x30; stp x22, x21, [sp]; stp x20, x30, [sp, #0x10]
    w = []
    def emit(ins_word): w.append(ins_word)
    def pc(): return s + len(w) * 4

    # 1. Execute original instruction first: str wzr, [sp, #0xc]
    emit(0xB9000FFF)  # str wzr, [sp, #0xc]
    # Quick fast-path: check if ANY pending action != 0 before touching stack
    emit(enc_ldr_lit_x(16, pc(), STATE_PTR_VA))
    emit(enc_ldr_w(9, 16, ST_ADDGOLD))
    emit(enc_ldr_w(10, 16, ST_SKIPDAY))
    emit(0x2A0A0129)  # orr w9, w9, w10
    emit(enc_ldr_w(10, 16, ST_NUKE))
    emit(0x2A0A0129)  # orr w9, w9, w10
    emit(enc_ldr_w(10, 16, ST_SETDAY))
    emit(0x2A0A0129)  # orr w9, w9, w10
    idx_fast_cbnz = len(w); emit(0)  # placeholder: cbnz w9, .slow
    emit(enc_b(pc(), 0x010BAE50))    # return immediately!

    # .slow:
    va_slow = pc()
    w[idx_fast_cbnz] = enc_cbnz_w(9, s + idx_fast_cbnz * 4, va_slow)
    emit(0xA9BD57F6)  # stp x22, x21, [sp, #-0x30]!
    emit(0xA9017BF4)  # stp x20, x30, [sp, #0x10]
    emit(0xAA1003F4)  # mov x20, x16 (&g_state)

    # --- Action 1: pending_addgold ---
    emit(enc_ldr_w(21, 20, ST_ADDGOLD))
    idx_no_gold = len(w); emit(0)  # cbz w21, .check_day
    emit(enc_str_w(31, 20, ST_ADDGOLD))  # clear flag
    emit(0xAA1F03E0)  # mov x0, xzr
    emit(enc_bl(pc(), 0x010BFA90))  # DO.get_Player()
    idx_gold_null = len(w); emit(0)  # cbz x0, .check_day
    emit(enc_ldr_w(8, 0, 0x2C))     # player.gold
    emit(enc_add_w(8, 8, 21))       # + amount
    emit(enc_str_w(8, 0, 0x2C))     # store

    # .check_day:
    va_day = pc()
    w[idx_no_gold] = enc_cbz_w(21, s + idx_no_gold * 4, va_day)
    w[idx_gold_null] = enc_cbz_x(0, s + idx_gold_null * 4, va_day)

    # --- Action 2: pending_setday ---
    emit(enc_ldr_w(21, 20, ST_SETDAY))
    idx_no_day = len(w); emit(0)  # cbz w21, .check_nuke
    emit(enc_str_w(31, 20, ST_SETDAY))
    emit(enc_str_w(21, 19, 0x70))  # this.day = day
    emit(0xAA1F03E0)
    emit(enc_bl(pc(), 0x010BC838))  # DO.get_Campaign()
    idx_day_null = len(w); emit(0)  # cbz x0, .check_nuke
    emit(enc_str_w(21, 0, 0x70))    # campaign.day = day

    # .check_nuke:
    va_nuke = pc()
    w[idx_no_day] = enc_cbz_w(21, s + idx_no_day * 4, va_nuke)
    w[idx_day_null] = enc_cbz_x(0, s + idx_day_null * 4, va_nuke)

    # --- Action 3: pending_nuke (kill all active zombies backwards!) ---
    emit(enc_ldr_w(21, 20, ST_NUKE))
    idx_no_nuke = len(w); emit(0)  # cbz w21, .check_skip
    emit(enc_str_w(31, 20, ST_NUKE))
    emit(enc_ldr_x(22, 19, 0x128))  # x22 = this.zombies (List<Zombie>*)
    idx_zlist_null = len(w); emit(0)  # cbz x22, .check_skip
    emit(enc_ldr_w(21, 22, 0x18))   # w21 = list._size
    # .nuke_loop:
    va_nuke_loop = pc()
    emit(enc_sub_w_imm(21, 21, 1))  # w21--
    idx_nuke_done = len(w); emit(0) # b.lt .check_skip (cond=11)
    emit(enc_ldr_x(8, 22, 0x10))    # x8 = list._items (Il2CppArray*)
    idx_arr_null = len(w); emit(0)  # cbz x8, .check_skip
    emit(enc_ldr_w(9, 8, 0x18))     # array.max_length
    emit(0x6B0902BF)                # cmp w21, w9
    idx_oob = len(w); emit(0)       # b.hs .nuke_loop (cond=2)
    emit(0x91008108)                # add x8, x8, #0x20
    emit(enc_ldr_x_reg_lsl3(0, 8, 21)) # ldr x0, [x8, x21, lsl #3] (wait: 32-bit sign-ext! w21 >= 0 here)
    idx_z_null = len(w); emit(0)    # cbz x0, .nuke_loop
    emit(enc_bl(pc(), 0x010EA144))  # Zombie::Die()
    emit(enc_b(pc(), va_nuke_loop))

    # .check_skip:
    va_skip = pc()
    w[idx_no_nuke] = enc_cbz_w(21, s + idx_no_nuke * 4, va_skip)
    w[idx_zlist_null] = enc_cbz_x(22, s + idx_zlist_null * 4, va_skip)
    w[idx_nuke_done] = enc_bcond(s + idx_nuke_done * 4, va_skip, 11)
    w[idx_arr_null] = enc_cbz_x(8, s + idx_arr_null * 4, va_skip)
    w[idx_oob] = enc_bcond(s + idx_oob * 4, va_nuke_loop, 2)
    w[idx_z_null] = enc_cbz_x(0, s + idx_z_null * 4, va_nuke_loop)

    # --- Action 4: pending_skipday ---
    emit(enc_ldr_w(21, 20, ST_SKIPDAY))
    idx_no_skip = len(w); emit(0)  # cbz w21, .done
    emit(enc_str_w(31, 20, ST_SKIPDAY))
    emit(0xAA1303E0)  # mov x0, x19 (CampaignGame* this)
    emit(enc_bl(pc(), 0x010B8FE0))  # CampaignGame::Finish()

    # .done:
    va_done = pc()
    w[idx_no_skip] = enc_cbz_w(21, s + idx_no_skip * 4, va_done)
    emit(0xA9417BF4)  # ldp x20, x30, [sp, #0x10]
    emit(0xA8C357F6)  # ldp x22, x21, [sp], #0x30
    emit(enc_b(pc(), 0x010BAE50))

    caves["main"] = (s, w)
    assert pc() <= IPRE_CAVE_VA, f"MAIN_CAVE overflow into IPRE: {pc():#x}"

    # IPRE_CAVE @ 0x02439650 (replaces 0x010B8C70: cbz w9, #0x10b8ca0)
    # Preserves Playground path (w9 != 0) untouched; in Campaign (w9 == 0), arms
    # g_state.instaplace_armed = 1 and skips straight to 0x10b8ccc so Count/UI logic
    # runs while player.placingTool is still valid (preventing NullReferenceException).
    s = IPRE_CAVE_VA
    ipre = [
        enc_cbnz_w(9, s + 0, s + 20),           # +0:  cbnz w9, .playground (s+20)
        enc_ldr_lit_x(16, s + 4, STATE_PTR_VA), # +4:  ldr x16, STATE_PTR
        0x52800029,                             # +8:  mov w9, #1
        enc_str_w(9, 16, ST_INSTA),             # +12: str w9, [x16, #ST_INSTA]
        enc_b(s + 16, 0x010B8CCC),              # +16: b #0x10b8ccc
        enc_b(s + 20, 0x010B8C74),              # +20: b #0x10b8c74 (.playground)
    ]
    caves["ipre"] = (s, ipre)
    assert s + len(ipre) * 4 <= IPOST_CAVE_VA, f"IPRE overflow into IPOST"

    # IPOST_CAVE @ 0x02439670 (replaces 0x010B8E40: ldr x0, [x19, #0x140])
    # If instaplace_armed != 0, clears flag, calls PlayerBody::StartPlaceItem()
    # and EndPlaceItem() safely (with null checks), then runs original ldr x0, [x19, #0x140]
    # and resumes 0x10b8e44 (shows toolsView, hides toolsConfirmView).
    s = IPOST_CAVE_VA
    ip = []
    def emit_p(ins_word): ip.append(ins_word)
    def pc_p(): return s + len(ip) * 4

    emit_p(enc_ldr_lit_x(16, pc_p(), STATE_PTR_VA)) # ldr x16, STATE_PTR
    emit_p(enc_ldr_w(9, 16, ST_INSTA))              # ldr w9, [x16, #ST_INSTA]
    idx_p_skip = len(ip); emit_p(0)                 # cbz w9, .done
    emit_p(enc_str_w(31, 16, ST_INSTA))             # str wzr, [x16, #ST_INSTA]
    emit_p(0xA9BF7BFD)                              # stp x29, x30, [sp, #-0x10]!
    emit_p(enc_ldr_x(8, 19, 0x78))                  # ldr x8, [x19, #0x78] (player)
    idx_p_r1 = len(ip); emit_p(0)                   # cbz x8, .restore
    emit_p(enc_ldr_x(0, 8, 0x30))                   # ldr x0, [x8, #0x30] (playerBody)
    idx_p_r2 = len(ip); emit_p(0)                   # cbz x0, .restore
    emit_p(0xAA1F03E1)                              # mov x1, xzr
    emit_p(enc_bl(pc_p(), 0x010D84BC))              # bl PlayerBody::StartPlaceItem
    emit_p(enc_ldr_x(8, 19, 0x78))                  # ldr x8, [x19, #0x78] (player)
    idx_p_r3 = len(ip); emit_p(0)                   # cbz x8, .restore
    emit_p(enc_ldr_x(0, 8, 0x30))                   # ldr x0, [x8, #0x30] (playerBody)
    idx_p_r4 = len(ip); emit_p(0)                   # cbz x0, .restore
    emit_p(0xAA1F03E1)                              # mov x1, xzr
    emit_p(enc_bl(pc_p(), 0x010D84F0))              # bl PlayerBody::EndPlaceItem
    va_restore = pc_p()
    ip[idx_p_r1] = enc_cbz_x(8, s + idx_p_r1 * 4, va_restore)
    ip[idx_p_r2] = enc_cbz_x(0, s + idx_p_r2 * 4, va_restore)
    ip[idx_p_r3] = enc_cbz_x(8, s + idx_p_r3 * 4, va_restore)
    ip[idx_p_r4] = enc_cbz_x(0, s + idx_p_r4 * 4, va_restore)
    emit_p(0xA8C17BFD)                              # ldp x29, x30, [sp], #0x10
    va_p_done = pc_p()
    ip[idx_p_skip] = enc_cbz_w(9, s + idx_p_skip * 4, va_p_done)
    emit_p(enc_ldr_x(0, 19, 0x140))                 # original: ldr x0, [x19, #0x140]
    emit_p(enc_b(pc_p(), 0x010B8E44))               # b #0x10b8e44

    caves["ipost"] = (s, ip)
    assert pc_p() <= IRELOAD_CAVE_VA, f"IPOST overflow into IRELOAD: {pc_p():#x}"

    # IRELOAD_CAVE @ 0x024396C0 (replaces Weapon::Reload @ 0x010D5BC4: stp x30, x25, [sp, #-0x40]!)
    # Refills this.ammo = this.capacity, ensures this.animator is enabled, and tail-calls
    # Weapon::Cocked() (0x010E7B18) which sets cocked=1, onReload=0, and OpenFire() if trigger held.
    s = IRELOAD_CAVE_VA
    ir = [
        0xA9BE4FF4,                                 # +0:  stp x20, x19, [sp, #-0x20]!
        0xF9000BFE,                                 # +4:  str x30, [sp, #0x10]
        0xAA0003F3,                                 # +8:  mov x19, x0
        enc_ldr_w(8, 19, 0xA8),                     # +12: ldr w8, [x19, #0xa8] (capacity)
        enc_str_w(8, 19, 0x130),                    # +16: str w8, [x19, #0x130] (ammo)
        enc_ldr_x(0, 19, 0x28),                     # +20: ldr x0, [x19, #0x28] (animator)
        enc_cbz_x(0, s + 24, s + 40),               # +24: cbz x0, .skip_anim (s+40)
        0x52800021,                                 # +28: mov w1, #1
        0xAA1F03E2,                                 # +32: mov x2, xzr
        enc_bl(s + 36, 0x022193C4),                 # +36: bl Behaviour::set_enabled(true)
        0xAA1303E0,                                 # +40: mov x0, x19
        0xF9400BFE,                                 # +44: ldr x30, [sp, #0x10]
        0xA8C24FF4,                                 # +48: ldp x20, x19, [sp], #0x20
        enc_b(s + 52, 0x010E7B18),                  # +52: b Weapon::Cocked
    ]
    caves["ireload"] = (s, ir)
    assert s + len(ir) * 4 <= MULTI1_CAVE_VA, "IRELOAD overflow into MULTI1"

    # MULTI1_CAVE @ 0x024396F8 (replaces 0x010BF9E0: ldr w8, [x19, #0x64])
    # Applies placecount ONLY for ItemType.Tool == 3 (prevents 99x duplicate Weapons/Suits/Pets!).
    s = MULTI1_CAVE_VA
    m1 = [
        enc_ldr_w(8, 19, 0x3C),                     # +0:  ldr w8, [x19, #0x3c] (item.type)
        enc_cmp_w_imm(8, 3),                        # +4:  cmp w8, #3 (ItemType.Tool)
        enc_bcond(s + 8, s + 24, 1),                # +8:  b.ne .orig1 (cond=1 NE)
        enc_ldr_lit_x(16, s + 12, STATE_PTR_VA),    # +12: ldr x16, STATE_PTR
        enc_ldr_w(8, 16, ST_PLACECNT),              # +16: ldr w8, [x16, #ST_PLACECNT]
        enc_b(s + 20, 0x010BF9E4),                  # +20: b #0x10bf9e4
        enc_ldr_w(8, 19, 0x64),                     # +24: ldr w8, [x19, #0x64]
        enc_b(s + 28, 0x010BF9E4),                  # +28: b #0x10bf9e4
    ]
    caves["multi1"] = (s, m1)
    assert s + len(m1) * 4 <= MULTI2_CAVE_VA, "MULTI1 overflow into MULTI2"

    # MULTI2_CAVE @ 0x02439718 (replaces 0x010BFA78: ldr w8, [x19, #0x64])
    s = MULTI2_CAVE_VA
    m2 = [
        enc_ldr_w(8, 19, 0x3C),                     # +0:  ldr w8, [x19, #0x3c] (item.type)
        enc_cmp_w_imm(8, 3),                        # +4:  cmp w8, #3 (ItemType.Tool)
        enc_bcond(s + 8, s + 24, 1),                # +8:  b.ne .orig2 (cond=1 NE)
        enc_ldr_lit_x(16, s + 12, STATE_PTR_VA),    # +12: ldr x16, STATE_PTR
        enc_ldr_w(8, 16, ST_PLACECNT),              # +16: ldr w8, [x16, #ST_PLACECNT]
        enc_b(s + 20, 0x010BFA7C),                  # +20: b #0x10bfa7c
        enc_ldr_w(8, 19, 0x64),                     # +24: ldr w8, [x19, #0x64]
        enc_b(s + 28, 0x010BFA7C),                  # +28: b #0x10bfa7c
    ]
    caves["multi2"] = (s, m2)

    end_va = s + len(m2) * 4
    assert end_va <= 0x0243A000, f"EXT CAVE OVERFLOW: {end_va:#x}"
    return caves, end_va

def main():
    # Verify single-word patches first
    single = [
        ("instareload_auto",  0x010D3D7C, 0x1400060C, enc_b(0x010D3D7C, 0x010D5BC4)), # b Stop -> b Reload on empty while firing
        ("infpen",            0x010E7E8C, 0xBD40BA68, 0x1E27F008), # ldr s8, [x19,#0xb8] -> fmov s8, #31.0
        ("turret_nooverheat", 0x010E6394, 0xBD404A60, 0x1E2703E0), # ldr s0, [x19,#0x48] -> fmov s0, wzr
        ("turret_max",        0x010E5644, 0xB9408A68, 0x52807CE8), # ldr w8, [x19,#0x88] -> mov w8, #999
        ("superrange",        0x010E8478, 0xBD40C663, 0x1E27F003), # ldr s3, [x19,#0xc4] -> fmov s3, #31.0
        ("superrange_shotgun",0x010E86D4, 0x1E255003, 0x1E27F003), # fmov s3, #13.0 -> fmov s3, #31.0
        ("melee_multihit",    0x010D2B64, 0x5400276C, 0xD503201F), # b.gt -> nop
        ("super_kb_1",        0x010EA7D0, 0xBD40BE88, 0x1E27F008), # stoppingPower -> 31.0
        ("super_kb_2",        0x010EAB2C, 0xBD40BE88, 0x1E27F008), # stoppingPower -> 31.0
        ("infplace_1",        0x010B876C, 0x9414EAF7, 0xD503201F), # List.Remove -> nop
        ("infplace_2",        0x010B8A30, 0x9414EA46, 0xD503201F), # List.Remove -> nop
        ("fastrecycle",       0x010E43A4, 0xBD402288, 0x1E2E1008), # recycleRate -> 1.0 (100%)
        ("fasteggs_start",    0x010C43AC, 0x94454E3C, 0x1E2C1000), # Random.Range -> fmov s0, #0.5
        ("fasteggs_dropstart",0x010C492C, 0x94454CDC, 0x1E2C1000), # Random.Range -> fmov s0, #0.5
        ("fasteggs_dropend",  0x010C4AEC, 0x94454C6C, 0x1E2C1000), # Random.Range -> fmov s0, #0.5
        ("fasteggs_nocap",    0x010C49D8, 0x5400046A, 0xD503201F), # b.ge poop -> nop (always golden egg!)
    ]
    print("=== Single-word patches ===")
    for name, va, exp, pat in single:
        act = word(va)
        assert act == exp, f"{name}: exp {exp:#010x} got {act:#010x}"
        oi = next(md.disasm(struct.pack("<I", act), va))
        pi = next(md.disasm(struct.pack("<I", pat), va))
        print(f"  OK {name:18s} @ {va:#010x}: 0x{act:08X} ({oi.mnemonic} {oi.op_str}) -> 0x{pat:08X} ({pi.mnemonic} {pi.op_str})")

    # Verify cave entries
    caves, end_va = build_ext_caves()
    entry_sites = [
        ("dmg",     0x010B0A34, 0xBD402A81),
        ("gold",    0x010AF638, 0x0B130129),
        ("zspd",    0x010E90B8, 0xBD404A68),
        ("wave",    0x010B7FFC, 0x1E380108),
        ("burst",   0x010E86E0, 0xB940C268),
        ("main",    0x010BAE4C, 0xB9000FFF),
        ("ipre",    0x010B8C70, 0x34000189),
        ("ipost",   0x010B8E40, 0xF940A260),
        ("ireload", 0x010D5BC4, 0xA9BC67FE),
        ("multi1",  0x010BF9E0, 0xB9406668),
        ("multi2",  0x010BFA78, 0xB9406668),
    ]
    print(f"\n=== Extended caves (STATE_PTR @ {STATE_PTR_VA:#010x}, end @ {end_va:#010x}, {end_va - EXT_BASE} bytes) ===")
    for name, site, exp in entry_sites:
        act = word(site)
        assert act == exp, f"cave entry {name}: exp {exp:#010x} got {act:#010x}"
        cva, ws = caves[name]
        eb = enc_b(site, cva)
        print(f"\n  ENTRY {name:8s} @ {site:#010x}: 0x{act:08X} -> 0x{eb:08X} (b {cva:#x}) [{len(ws)} insns]")
        for i, ins_w in enumerate(ws):
            ins = next(md.disasm(struct.pack("<I", ins_w), cva + i * 4))
            print(f"    {ins.address:08x}: 0x{ins_w:08X}  {ins.mnemonic:8s} {ins.op_str}")

    print("\n=== C arrays ===")
    for name in ("dmg", "gold", "zspd", "wave", "burst", "main", "ipre", "ipost", "ireload", "multi1", "multi2"):
        cva, ws = caves[name]
        print(f"#define {name.upper()}_CAVE_VA 0x{cva:08X}u")
        print(f"#define {name.upper()}_CAVE_WORDS {len(ws)}")
        print(f"static const uint32_t g_{name}_cave[{len(ws)}] = {{")
        for i in range(0, len(ws), 4):
            print("    " + ", ".join(f"0x{x:08X}u" for x in ws[i:i+4]) + ",")
        print("};")

if __name__ == "__main__":
    main()

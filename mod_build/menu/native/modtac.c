#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/mman.h>
#include <link.h>
#include <android/log.h>
#include <jni.h>

#define LOG_TAG "TACMod"
#define LOGI(...) __android_log_print(ANDROID_LOG_INFO, LOG_TAG, __VA_ARGS__)
#define LOGE(...) __android_log_print(ANDROID_LOG_ERROR, LOG_TAG, __VA_ARGS__)

#define CONFIG_PATH "/data/data/dev.onhit.theyarecoming/files/mod_config.txt"

#define N_PATCHES 68
#define N_FEATURES 37
#define CONFIG_VERSION 2

/* Code-Caves im ungenutzten Tail der letzten RX-Page von libil2cpp.so (.plt endet bei 0x2439360). */
#define BUYS_CAVE_VA   0x02439400u
#define BUYS_CAVE_WORDS 57
#define EXT_STATE_PTR_VA 0x02439500u
#define DMG_CAVE_VA    0x02439508u
#define DMG_CAVE_WORDS 5
#define GOLD_CAVE_VA   0x0243951Cu
#define GOLD_CAVE_WORDS 5
#define ZSPD_CAVE_VA   0x02439530u
#define ZSPD_CAVE_WORDS 3
#define WAVE_CAVE_VA   0x0243953Cu
#define WAVE_CAVE_WORDS 3
#define BURST_CAVE_VA  0x02439548u
#define BURST_CAVE_WORDS 3
#define MAIN_CAVE_VA   0x02439560u
#define MAIN_CAVE_WORDS 57
#define IPRE_CAVE_VA   0x02439650u
#define IPRE_CAVE_WORDS 6
#define IPOST_CAVE_VA  0x02439670u
#define IPOST_CAVE_WORDS 20
#define IRELOAD_CAVE_VA    0x024396C0u
#define IRELOAD_CAVE_WORDS 14
#define MULTI1_CAVE_VA     0x024396F8u
#define MULTI1_CAVE_WORDS  8
#define MULTI2_CAVE_VA     0x02439718u
#define MULTI2_CAVE_WORDS  8
#define EXT_CAVE_END_VA    0x02439738u
#define MAIN_HOOK_PATCH 61

/* Custom Weapon Mechanics Engine (3 ARM64 C-hook trampolines @ 0x02439740..0x024397C4) */
#define MECH_BASE_VA       0x02439740u
#define MECH_FN_FIXED_VA   0x02439740u
#define MECH_FN_HIT_VA     0x02439748u
#define MECH_FN_MELEE_VA   0x02439750u
#define MECH_FIXED_TRAMP_VA 0x02439758u
#define MECH_FIXED_WORDS   7
#define MECH_HIT_TRAMP_VA  0x02439774u
#define MECH_HIT_WORDS     10
#define MECH_MELEE_TRAMP_VA 0x0243979Cu
#define MECH_MELEE_WORDS   10
#define MECH_END_VA        0x024397C4u

#define MECH_HOOK_FIXED_VA   0x010BAE50u
#define MECH_HOOK_FIXED_ORIG 0xB941EE68u
#define MECH_HOOK_FIXED_PAT  0x144DFA42u
#define MECH_HOOK_HIT_VA     0x010EA7A8u
#define MECH_HOOK_HIT_ORIG   0xB4001FF5u
#define MECH_HOOK_HIT_PAT    0x144D3BF3u
#define MECH_HOOK_MELEE_VA   0x010D2B80u
#define MECH_HOOK_MELEE_ORIG 0xAA0003F4u
#define MECH_HOOK_MELEE_PAT  0x144D9B07u

#define IL2CPP_OBJ_GETNAME_VA 0x0221FECCu
#define IL2CPP_TIME_GET_VA    0x022228F8u
#define IL2CPP_ZMB_DIE_VA     0x010EA144u
#define IL2CPP_ZMB_DROP_VA    0x010EA278u

typedef struct {
    uint32_t va;
    uint32_t orig;
    uint32_t patched;
} patch_t;

/* Alle Original-/Patch-Worte gegen libil2cpp.so (1.30.1 arm64) verifiziert. */
static const patch_t g_patches[N_PATCHES] = {
    { 0x010D76CCu, 0xFC1D0FE8u, 0xD65F03C0u }, /*  0 god        Player::Hurt -> RET */
    { 0x010AF638u, 0x0B130129u, 0x144E27B9u }, /*  1 gold       Income xN -> gold cave */
    { 0x010BF0B0u, 0x540003AAu, 0x144DE8D4u }, /*  2 buys       Choose buyMax -> cave (non-weapons) */
    { 0x010BF0C8u, 0x540009AAu, 0x1400004Du }, /*  3 freeshop   Gold-Check */
    { 0x010BF208u, 0x4B160108u, 0xD503201Fu }, /*  4 freeshop   Gold-Abzug */
    { 0x010BF150u, 0x540006CAu, 0x14000036u }, /*  5 freeshop   Balance-Check */
    { 0x010BF234u, 0x4B160108u, 0xD503201Fu }, /*  6 freeshop   Balance-Abzug */
    { 0x010C0DFCu, 0x340005E8u, 0x144DE18Bu }, /*  7 buys       Start Item.limit -> cave (non-weapons) */
    { 0x010D3FACu, 0x51000508u, 0xD503201Fu }, /*  8 ammo       Weapon::Fire ammo-- */
    { 0x010B0A4Cu, 0x1E203820u, 0x1E2703E0u }, /*  9 onehit     Body::OnHit health=0 */
    { 0x010D14C4u, 0x94002CE7u, 0x9400041Fu }, /* 10 adfree     MainMenu -> EnableAdFree */
    { 0x010BF468u, 0x2A1F03E1u, 0x144DE7FAu }, /* 11 buys       MoneyButton -> cave (non-weapons) */
    { 0x010BF488u, 0x2A1F03E1u, 0x144DE7FBu }, /* 12 buys       GoldButton -> cave (non-weapons) */
    { 0x010BF4A8u, 0x52800021u, 0x144DE7FCu }, /* 13 buys       BoughtText -> cave (non-weapons) */
    { 0x010C2FFCu, 0x4B080295u, 0x52800C75u }, /* 14 buys       Shop kein Auto-Finish */
    { 0x010C0C6Cu, 0x37000700u, 0x144DE214u }, /* 15 buys       Contains/OutOfStock -> cave (non-weapons) */
    { 0x010C0C90u, 0x5400048Au, 0x14000024u }, /* 16 alltag1    unbuyableAfterDay */
    { 0x010C1138u, 0x6B08027Fu, 0x14000031u }, /* 17 alltag1    Gold-Item Tag-Lock */
    { 0x010C1308u, 0x5400044Du, 0x14000022u }, /* 18 alltag1    Item Tag-Lock */
    { 0x010D3C00u, 0x52A84E08u, 0x52A83408u }, /* 19 rapidfire  Cooldown 60->20 (3x) */
    { 0x010D3C14u, 0x54FFFB8Cu, 0xD503201Fu }, /* 20 cooldown   Feuer-Cooldown aus */
    { 0x010D3BECu, 0x34FFFCC8u, 0xD503201Fu }, /* 21 autofire   onFire-Pruefung aus */
    { 0x010B0A34u, 0xBD402A81u, 0x144E22B5u }, /* 22 damage     Schaden xN -> dmg cave */
    { 0x010D3FE0u, 0xBD40A260u, 0x1E2703E0u }, /* 23 norecoil   recoil=0 */
    { 0x010D40B8u, 0xBD40A660u, 0x1E2703E0u }, /* 24 norecoil   shake=0 */
    { 0x010E30A0u, 0x1E283800u, 0xD503201Fu }, /* 25 inftraps   Tool::Hurt keine HP */
    { 0x010E30B4u, 0x540000A9u, 0xD503201Fu }, /* 26 inftraps   Tool::Hurt kein Die */
    { 0x010E6EB0u, 0x97FFC207u, 0xD503201Fu }, /* 27 novomit    Vomit kein Player::Hurt */
    { 0x010D7910u, 0x350003E8u, 0xD503201Fu }, /* 28 kick       isDead-Check aus */
    { 0x010D7968u, 0x37000120u, 0xD503201Fu }, /* 29 kick       Kick-Cooldown aus */
    { 0x010BB2D0u, 0x5400120Au, 0x14000090u }, /* 30 nozombies  AddZombie -> return */
    { 0x010B7FFCu, 0x1E380108u, 0x144E0550u }, /* 31 smallwaves +N Zombies/Welle -> wave cave */
    { 0x010BB15Cu, 0x1E224821u, 0x1E2A1001u }, /* 32 moretime   Timer x0.25 */
    { 0x010B9488u, 0x37000D88u, 0x140002B6u }, /* 33 nogameover Gameover -> return */
    { 0x010EA268u, 0xAA1F03E1u, 0x531C6C00u }, /* 34 killgold   zombie.money x16 (mov x1,xzr -> lsl w0,w0,#4) */
    { 0x010EA25Cu, 0xB40000C8u, 0xB40000C8u }, /* 35 killgold   keep original null check (no-op) */
    { 0x010EA260u, 0xB9404500u, 0xB9404500u }, /* 36 killgold   keep original money load (no-op) */
    { 0x010BF9E0u, 0xB9406668u, 0x144DE746u }, /* 37 multiitem  quantity = N via multi1 cave (tools) */
    { 0x010E90B8u, 0xBD404A68u, 0x144D411Eu }, /* 38 slowzombies Zombie.speed -> zspd cave */
    { 0x010D40F8u, 0x3942B268u, 0x52800028u }, /* 39 autopistol Weapon::Fire automatic=1 */
    { 0x010D3D60u, 0x34FFF388u, 0x34FFF128u }, /* 40 autofire   empty-mag cbz -> return (kein Negativ-Ammo) */
    { 0x010D3BD4u, 0x34FFFD88u, 0xD503201Fu }, /* 41 cooldown   cocked-Check aus */
    { 0x010D3B78u, 0x5400006Cu, 0xD503201Fu }, /* 42 cooldown   fireSince-Check aus */
    { 0x010B1AFCu, 0x5400226Cu, 0xD503201Fu }, /* 43 kick       kickCount > kickTotal aus */
    { 0x010E3254u, 0xFC190FECu, 0xD65F03C0u }, /* 44 inftraps   Tool::Die -> RET (explosionssicher) */
    { 0x010BFA78u, 0xB9406668u, 0x144DE728u }, /* 45 multiitem  loop-bottom quantity = N via multi2 cave (tools) */
    { 0x010B8C70u, 0x34000189u, 0x144E0278u }, /* 46 instaplace pre-hook -> ipre cave (skip anim, keep placingTool valid) */
    { 0x010D5BC4u, 0xA9BC67FEu, 0x144D8EBFu }, /* 47 instareload Weapon::Reload instant mag refill via ireload cave */
    { 0x010E7E8Cu, 0xBD40BA68u, 0x1E27F008u }, /* 48 infpen     ShotRaycast pen = 31.0 */
    { 0x010E8154u, 0x1E203908u, 0xD503201Fu }, /* 49 infpen     ShotRaycast pen decrement NOP */
    { 0x010E6394u, 0xBD404A60u, 0x1E2703E0u }, /* 50 turretboost Turret no overheat */
    { 0x010E5644u, 0xB9408A68u, 0x52807CE8u }, /* 51 turretboost Turret maxTurret = 999 */
    { 0x010E8478u, 0xBD40C663u, 0x1E27F003u }, /* 52 superrange Weapon::SendDamage range = 31.0 */
    { 0x010E86E0u, 0xB940C268u, 0x144D439Au }, /* 53 superrange burstCount -> burst cave */
    { 0x010D2B64u, 0x5400276Cu, 0xD503201Fu }, /* 54 supermelee MeleeWeapon unlimited multi-hit */
    { 0x010EA7D0u, 0xBD40BE88u, 0x1E27F008u }, /* 55 supermelee stoppingPower = 31.0 */
    { 0x010EAB2Cu, 0xBD40BE88u, 0x1E27F008u }, /* 56 supermelee stoppingPower = 31.0 */
    { 0x010B876Cu, 0x9414EAF7u, 0xD503201Fu }, /* 57 infplace   ConfirmPlaceTools keep item #1 */
    { 0x010B8A30u, 0x9414EA46u, 0xD503201Fu }, /* 58 infplace   ConfirmPlaceTools keep item #2 */
    { 0x010E43A4u, 0xBD402288u, 0x1E2E1008u }, /* 59 fastrecycle ToolRecycler recycleRate = 1.0 */
    { 0x010C43ACu, 0x94454E3Cu, 0x1E2C1000u }, /* 60 superpets  Chicken egg interval = 0.5s */
    { 0x010BAE4Cu, 0xB9000FFFu, 0x144DF9C5u }, /* 61 main_hook  CampaignGame::FixedUpdate dispatcher */
    { 0x010B8E40u, 0xF940A260u, 0x144E020Cu }, /* 62 instaplace post-hook -> ipost cave (Start/EndPlaceItem after UI update) */
    { 0x010D3D7Cu, 0x1400060Cu, 0x14000792u }, /* 63 instareload Weapon::Fire empty -> auto Reload */
    { 0x010E86D4u, 0x1E255003u, 0x1E27F003u }, /* 64 superrange shotgun burst range 13.0 -> 31.0 */
    { 0x010C492Cu, 0x94454CDCu, 0x1E2C1000u }, /* 65 superpets  Chicken::DropEggStart -> 0.5s */
    { 0x010C4AECu, 0x94454C6Cu, 0x1E2C1000u }, /* 66 superpets  Chicken::DropEggEnd -> 0.5s */
    { 0x010C49D8u, 0x5400046Au, 0xD503201Fu }, /* 67 superpets  Chicken::DropEggEnd bypass maxLayEgg cap */
};

/* Gemeinsamer RW-Statusblock im .bss von libmodtac.so (von allen Ext-Caves gelesen). */
typedef struct {
    float dmg_mult;          /* +0x00 */
    float player_speed;      /* +0x04 */
    float zombie_speed;      /* +0x08 */
    int32_t gold_mult;       /* +0x0C */
    int32_t burst_count;     /* +0x10 */
    int32_t wave_size;       /* +0x14 */
    int32_t pending_addgold; /* +0x18 */
    int32_t pending_skipday; /* +0x1C */
    int32_t pending_nuke;    /* +0x20 */
    int32_t pending_setday;  /* +0x24 */
    int32_t instaplace_armed;/* +0x28 */
    int32_t placecount;      /* +0x2C */
} mod_state_t;

static volatile mod_state_t g_state = {
    16.0f, 3.0f, 0.25f, 1024, 8, 1, 0, 0, 0, 0, 0, 99
};

/* Generiert und mit Capstone verifiziert via analysis/gen_all_caves.py. */
static const uint32_t g_dmg_cave[DMG_CAVE_WORDS] = {
    0xBD402A81u, 0x58FFFFB0u, 0xBD400210u, 0x1E300821u, 0x17B1DD48u,
};
static const uint32_t g_gold_cave[GOLD_CAVE_WORDS] = {
    0x58FFFF30u, 0xB9400E11u, 0x1B117E71u, 0x0B110129u, 0x17B1D844u,
};
static const uint32_t g_zspd_cave[ZSPD_CAVE_WORDS] = {
    0x58FFFE90u, 0xBD400A08u, 0x17B2BEE1u,
};
static const uint32_t g_wave_cave[WAVE_CAVE_WORDS] = {
    0x58FFFE30u, 0xB9401608u, 0x17B1FAAFu,
};
static const uint32_t g_burst_cave[BURST_CAVE_WORDS] = {
    0x58FFFDD0u, 0xB9401208u, 0x17B2BC65u,
};
static const uint32_t g_main_cave[MAIN_CAVE_WORDS] = {
    0xB9000FFFu, 0x58FFFCF0u, 0xB9401A09u, 0xB9401E0Au,
    0x2A0A0129u, 0xB940220Au, 0x2A0A0129u, 0xB940260Au,
    0x2A0A0129u, 0x35000049u, 0x17B20632u, 0xA9BD57F6u,
    0xA9017BF4u, 0xAA1003F4u, 0xB9401A95u, 0x34000115u,
    0xB9001A9Fu, 0xAA1F03E0u, 0x97B2193Au, 0xB4000080u,
    0xB9402C08u, 0x0B150108u, 0xB9002C08u, 0xB9402695u,
    0x340000F5u, 0xB900269Fu, 0xB9007275u, 0xAA1F03E0u,
    0x97B20C9Au, 0xB4000040u, 0xB9007015u, 0xB9402295u,
    0x34000235u, 0xB900229Fu, 0xF9409676u, 0xB40001D6u,
    0xB9401AD5u, 0x510006B5u, 0x5400016Bu, 0xF9400AC8u,
    0xB4000128u, 0xB9401909u, 0x6B0902BFu, 0x54FFFF42u,
    0x91008108u, 0xF8757900u, 0xB4FFFEE0u, 0x97B2C2CAu,
    0x17FFFFF5u, 0xB9401E95u, 0x34000095u, 0xB9001E9Fu,
    0xAA1303E0u, 0x97B1FE6Bu, 0xA9417BF4u, 0xA8C357F6u,
    0x17B20604u,
};
static const uint32_t g_ipre_cave[IPRE_CAVE_WORDS] = {
    0x350000A9u, 0x58FFF570u, 0x52800029u, 0xB9002A09u,
    0x17B1FD9Bu, 0x17B1FD84u,
};
static const uint32_t g_ipost_cave[IPOST_CAVE_WORDS] = {
    0x58FFF490u, 0xB9402A09u, 0x34000209u, 0xB9002A1Fu,
    0xA9BF7BFDu, 0xF9403E68u, 0xB4000168u, 0xF9401900u,
    0xB4000120u, 0xAA1F03E1u, 0x97B27B89u, 0xF9403E68u,
    0xB40000A8u, 0xF9401900u, 0xB4000060u, 0xAA1F03E1u,
    0x97B27B90u, 0xA8C17BFDu, 0xF940A260u, 0x17B1FDE2u,
};
static const uint32_t g_ireload_cave[IRELOAD_CAVE_WORDS] = {
    0xA9BE4FF4u, 0xF9000BFEu, 0xAA0003F3u, 0xB940AA68u,
    0xB9013268u, 0xF9401660u, 0xB4000080u, 0x52800021u,
    0xAA1F03E2u, 0x97F77F38u, 0xAA1303E0u, 0xF9400BFEu,
    0xA8C24FF4u, 0x17B2B909u,
};
static const uint32_t g_multi1_cave[MULTI1_CAVE_WORDS] = {
    0xB9403E68u, 0x71000D1Fu, 0x54000081u, 0x58FFEFF0u,
    0xB9402E08u, 0x17B218B6u, 0xB9406668u, 0x17B218B4u,
};
static const uint32_t g_multi2_cave[MULTI2_CAVE_WORDS] = {
    0xB9403E68u, 0x71000D1Fu, 0x54000081u, 0x58FFEEF0u,
    0xB9402E08u, 0x17B218D4u, 0xB9406668u, 0x17B218D2u,
};

/* Capstone-verified via analysis/gen_mech_caves.py */
static const uint32_t g_mech_fixed_tramp[MECH_FIXED_WORDS] = {
    0xA9BF7BFDu, 0xAA1303E0u, 0x58FFFF10u, 0xD63F0200u, 0xA8C17BFDu, 0xB941EE68u, 0x17B205B9u,
};
static const uint32_t g_mech_hit_tramp[MECH_HIT_WORDS] = {
    0xB5000055u, 0x17B2C50Bu, 0xA9BF7BFDu, 0xAA1303E0u, 0xAA1503E1u, 0xAA1403E2u, 0x58FFFDF0u, 0xD63F0200u, 0xA8C17BFDu, 0x17B2C405u,
};
static const uint32_t g_mech_melee_tramp[MECH_MELEE_WORDS] = {
    0xAA0003F4u, 0xB4000114u, 0xA9BF7BE8u, 0xAA1303E0u, 0xAA1403E1u, 0x58FFFD10u, 0xD63F0200u, 0xA8C17BE8u, 0xD503201Fu, 0x17B264F1u,
};

/*
 * Generiert und mit Capstone verifiziert via analysis/gen_buys_cave.py.
 * Laesst Limit-/Bestand-/Bought-Bypasses nur fuer Item.type != 0 && Item.type != 1 zu
 * (Weapon=0, MeleeWeapon=1 behalten ihre Original-Limits).
 */
static const uint32_t g_buys_cave[BUYS_CAVE_WORDS] = {
    /* p2_buymax: patch 2 @ 0x010bf0b0, cave +0x0 (10 insns) */
    0xB40000D3u, 0xB9403E70u, 0x34000090u,
    0x7100061Fu, 0x54000040u, 0x17B21728u,
    0x6B09011Fu, 0x5400004Bu, 0x17B21741u,
    0x17B21724u,
    /* p7_limit: patch 7 @ 0x010c0dfc, cave +0x28 (10 insns) */
    0xF9400310u, 0xB40000D0u, 0xB9403E10u,
    0x34000090u, 0x7100061Fu, 0x54000040u,
    0x17B21E9Eu, 0x35000048u, 0x17B21E9Cu,
    0x17B21E6Du,
    /* p11_moneybtn: patch 11 @ 0x010bf468, cave +0x50 (9 insns) */
    0xB40000F3u, 0xB9403E70u, 0x340000B0u,
    0x7100061Fu, 0x54000060u, 0x52800021u,
    0x17B21801u, 0x2A1F03E1u, 0x17B217FFu,
    /* p12_goldbtn: patch 12 @ 0x010bf488, cave +0x74 (9 insns) */
    0xB40000F3u, 0xB9403E70u, 0x340000B0u,
    0x7100061Fu, 0x54000060u, 0x52800021u,
    0x17B21800u, 0x2A1F03E1u, 0x17B217FEu,
    /* p13_bought: patch 13 @ 0x010bf4a8, cave +0x98 (9 insns) */
    0xB40000F3u, 0xB9403E70u, 0x340000B0u,
    0x7100061Fu, 0x54000060u, 0x2A1F03E1u,
    0x17B217FFu, 0x52800021u, 0x17B217FDu,
    /* p15_outofstock: patch 15 @ 0x010c0c6c, cave +0xbc (10 insns) */
    0xF94002F0u, 0xB40000D0u, 0xB9403E10u,
    0x34000090u, 0x7100061Fu, 0x54000040u,
    0x17B21DE7u, 0x36000040u, 0x17B21E1Cu,
    0x17B21DE4u,
};

typedef struct {
    const char *key;
    int patches[8];
    int count;
} feature_t;

static const feature_t g_features[N_FEATURES] = {
    { "god",         {  0 },          1 },
    { "gold",        {  1 },          1 },
    { "freeshop",    {  3,  4,  5,  6 }, 4 },
    { "buys",        {  2,  7, 11, 12, 13, 14, 15 }, 7 },
    { "ammo",        {  8 },          1 },
    { "onehit",      {  9 },          1 },
    { "adfree",      { 10 },          1 },
    { "rapidfire",   { 19 },          1 },
    { "damage",      { 22 },          1 },
    { "speed",       { -1 },          0 }, /* Laufzeit: Player.speed */
    { "maxstats",    { -1 },          0 }, /* Laufzeit: Config-Statics */
    { "norecoil",    { 23, 24 },      2 },
    { "autofire",    { 21, 40 },      2 },
    { "cooldown",    { 20, 41, 42 },  3 },
    { "inftraps",    { 25, 26, 44 },  3 },
    { "novomit",     { 27 },          1 },
    { "kick",        { 28, 29, 43 },  3 }, /* + Laufzeit: kickTotal */
    { "slowzombies", { 38 },          1 },
    { "nozombies",   { 30 },          1 },
    { "smallwaves",  { 31 },          1 },
    { "moretime",    { 32 },          1 },
    { "nogameover",  { 33 },          1 },
    { "killgold",    { 34, 35, 36 },  3 },
    { "alltag1",     { 16, 17, 18 },  3 },
    { "multiitem",   { 37, 45 },      2 }, /* + g_state.placecount via multi1/multi2 caves (tools) */
    { "autopistol",   { 39 },          1 }, /* Weapon.automatic = 1 in Weapon::Fire */
    { "instaplace",   { 46, 62 },     2 }, /* ConfirmPlaceTools instant (post-UI placement) */
    { "instareload",  { 47, 63 },      2 }, /* Weapon::Reload instant refill + empty-fire auto reload */
    { "infpen",       { 48, 49 },      2 }, /* ShotRaycast pen = 31.0, no decrement */
    { "turretboost",  { 50, 51 },      2 }, /* No overheat + maxTurret = 999 */
    { "superrange",   { 52, 53, 64 },  3 }, /* range = 31.0 + dynamic burstCount + shotgun range */
    { "supermelee",   { 54, 55, 56 },  3 }, /* melee multi-hit + stoppingPower 31.0 */
    { "infplace",     { 57, 58 },      2 }, /* keep item in inventory on place */
    { "fastrecycle",  { 59 },          1 }, /* recycleRate = 1.0 (100%) */
    { "superpets",    { 60, 65, 66, 67 }, 4 }, /* Chicken DropEggStart/DropEggEnd 0.5s + no egg cap */
    { "noarmorback",  { -1 },          0 }, /* Laufzeit: PlayerBody armor/backlash */
    { "zombiefreeze", { 38 },          1 }, /* Zombie.speed = 0.0 (overrides zspd) */
};

/* IL2CPP TypeInfo-Metadaten-Slots (enthalten Zeiger auf die Usage-Zelle) */
#define CONFIG_TYPEINFO_LIT  0x256F600u
#define PLAYER_TYPEINFO_LIT  0x256F648u
#define STATIC_FIELDS_OFF    0xB8u   /* Il2CppClass::static_fields */
#define CLASS_INIT_OFF       0xE0u   /* Il2CppClass::initialized */
#define PLAYER_INSTANCE_OFF  0x0u
#define PLAYER_SPEED_OFF     0xA8u
#define PLAYER_STRENGTH_OFF  0xACu
#define PLAYER_KICK_OFF      0xB0u
#define PLAYER_BODY_OFF      0x30u
#define BODY_ARMOR_OFF       0x28u
#define BODY_BACKLASH_OFF    0x3Cu
#define CONFIG_MAXHEALTH_OFF 0x10u
#define CONFIG_MAXSTR_OFF    0x14u
#define CONFIG_MAXKICK_OFF   0x1Cu

static uintptr_t g_cfg_sf = 0;
static uintptr_t g_plr_sf = 0;
static int g_cfg_orig_ok = 0;
static uint32_t g_orig_cfg_hp = 0;
static uint32_t g_orig_cfg_str = 0;
static int g_orig_cfg_kick = 0;
static int g_applied_cfg_state = 0;
static uintptr_t g_last_player = 0;
static int g_have_player_orig = 0;
static float g_orig_speed = 0.f;
static float g_orig_strength = 0.f;
static int g_orig_kick = 0;
static int g_applied_speed = 0;
static int g_applied_str = 0;
static int g_applied_kick = 0;
static uintptr_t g_last_body = 0;
static int g_have_body_orig = 0;
static float g_orig_armor = 0.f;
static float g_orig_backlash = 0.f;
static int g_applied_armor = 0;

static volatile int g_placecount = 99;
static volatile int g_dmgmult = 16;
static volatile int g_engine_state = 0;   /* 0 = waiting, 1 = active, 2 = patch check failed */
static volatile int g_patch_count = 0;
static int g_buys_cave_ready = 0;         /* 0 = uninit, 1 = ready, -1 = failed */
static int g_ext_cave_ready = 0;          /* 0 = uninit, 1 = ready, -1 = failed */
static int g_mech_ready = 0;              /* 0 = uninit, 1 = ready, -1 = failed */
static volatile uintptr_t g_il2cpp_base = 0;
static volatile uintptr_t g_active_cg = 0;

/* =========================================================================
 * Custom Weapon Mechanics Engine (runs on Unity main thread, 0 heap allocs)
 *   - Hydra-800 Rotary Cannon : dynamic RPM spin-up (1400 -> 3400) + armor shred
 *   - Valkyrie Arc-Bow        : EMP Chain-Arc lightning (3 targets + 2.2s stun)
 *   - Ragnarok Siege Launcher : thermobaric shockwave (6 targets + armor strip + burn)
 *   - Aetherion Singularity   : sustained beam charge (38 -> 62 dmg) + stasis + 5-hit void collapse
 *   - Eclipse Void-Blade      : Void Siphon (+18 armor lifesteal) + ranged crimson shockwave (2 targets)
 *   - M202 FLASH              : incendiary napalm burn DoT (4s burn across cluster)
 *   - Helios-50 Railgun       : electromagnetic armor strip + 1.0s EMP stagger
 *   - Hyperion-X Pulse        : Anomaly-00 cryo-slow (0.65x speed)
 * ========================================================================= */
#define BURN_SLOTS 24
typedef struct {
    uintptr_t zombie;
    float until_time;
    float dps;
} burn_slot_t;

static burn_slot_t g_burns[BURN_SLOTS];
static int g_in_mech = 0;
static uint32_t g_hydra_hits = 0;
static uint32_t g_aeth_hits = 0;
static float g_hydra_rpm = 1400.0f;
static float g_aeth_dmg = 38.0f;
static uintptr_t g_eclipse_max_body = 0;
static float g_eclipse_max_armor = 0.0f;

static inline int ptr_ok(uintptr_t p) {
    return (p > 0x10000u) && ((p & 7u) == 0);
}

static float il2cpp_now(void) {
    uintptr_t b = g_il2cpp_base;
    if (!b) return 0.0f;
    typedef float (*fn_t)(void *);
    return ((fn_t)(b + IL2CPP_TIME_GET_VA))(NULL);
}

static int il2cpp_name_prefix(void *obj, const char *prefix) {
    uintptr_t b = g_il2cpp_base;
    if (!b || !ptr_ok((uintptr_t)obj)) return 0;
    typedef void *(*fn_t)(void *, void *);
    uintptr_t str = (uintptr_t)((fn_t)(b + IL2CPP_OBJ_GETNAME_VA))(obj, NULL);
    if (!ptr_ok(str)) return 0;
    int32_t len = *(const int32_t *)(str + 0x10);
    if (len <= 0 || len > 128) return 0;
    const uint16_t *chars = (const uint16_t *)(str + 0x14);
    for (int i = 0; prefix[i]; i++) {
        if (i >= len || chars[i] != (uint16_t)(unsigned char)prefix[i]) return 0;
    }
    return 1;
}

static void mech_damage_zombie(uintptr_t z, float dmg) {
    if (!ptr_ok(z) || dmg <= 0.0f) return;
    uintptr_t body = *(const uintptr_t *)(z + 0x28);
    if (!ptr_ok(body)) return;
    if (*(const uint8_t *)(body + 0x91) != 0) return; /* already dead */
    float hp = *(volatile float *)(body + 0x28);
    hp -= dmg;
    *(volatile float *)(body + 0x28) = hp;
    if (hp <= 0.0f && g_il2cpp_base) {
        typedef void (*fn_die_t)(void *, void *);
        ((fn_die_t)(g_il2cpp_base + IL2CPP_ZMB_DIE_VA))((void *)z, NULL);
    }
}

static void mech_strip_armor(uintptr_t z) {
    if (!ptr_ok(z) || !g_il2cpp_base) return;
    typedef void (*fn_drop_t)(void *, void *);
    ((fn_drop_t)(g_il2cpp_base + IL2CPP_ZMB_DROP_VA))((void *)z, NULL);
}

static void mech_add_burn(uintptr_t z, float until_t, float dps) {
    if (!ptr_ok(z)) return;
    *(volatile uint8_t *)(z + 0x66) = 1; /* Zombie.isBurning = true */
    int empty = -1;
    for (int i = 0; i < BURN_SLOTS; i++) {
        if (g_burns[i].zombie == z) {
            if (until_t > g_burns[i].until_time) g_burns[i].until_time = until_t;
            if (dps > g_burns[i].dps) g_burns[i].dps = dps;
            return;
        }
        if (g_burns[i].zombie == 0 && empty < 0) empty = i;
    }
    int idx = (empty >= 0) ? empty : (int)(z % BURN_SLOTS);
    g_burns[idx].zombie = z;
    g_burns[idx].until_time = until_t;
    g_burns[idx].dps = dps;
}

static void mech_aoe_zombies(uintptr_t skip_z, int max_targets, float dmg, float stun_until, int do_burn, float burn_until, float burn_dps, int do_strip) {
    uintptr_t cg = g_active_cg;
    if (!ptr_ok(cg)) return;
    uintptr_t zlist = *(const uintptr_t *)(cg + 0x128);
    if (!ptr_ok(zlist)) return;
    uintptr_t items = *(const uintptr_t *)(zlist + 0x10);
    int32_t sz = *(const int32_t *)(zlist + 0x18);
    if (!ptr_ok(items) || sz <= 0) return;
    uint32_t cap = *(const uint32_t *)(items + 0x18);
    if (sz > (int32_t)cap) sz = (int32_t)cap;
    if (sz > 256) sz = 256;
    int hit = 0;
    for (int i = sz - 1; i >= 0 && hit < max_targets; i--) {
        uintptr_t z = *(const uintptr_t *)(items + 0x20 + (uintptr_t)i * 8u);
        if (!ptr_ok(z) || z == skip_z) continue;
        uintptr_t body = *(const uintptr_t *)(z + 0x28);
        if (!ptr_ok(body) || *(const uint8_t *)(body + 0x91) != 0) continue;
        if (stun_until > 0.0f) {
            if (stun_until > *(volatile float *)(z + 0x68)) {
                *(volatile float *)(z + 0x68) = stun_until; /* flummoxUntil */
            }
        }
        if (do_strip) mech_strip_armor(z);
        if (do_burn) mech_add_burn(z, burn_until, burn_dps);
        if (dmg > 0.0f) mech_damage_zombie(z, dmg);
        hit++;
    }
}

static void tac_on_fixed_update(void *cg_ptr) {
    if (g_in_mech) return;
    g_in_mech = 1;
    uintptr_t cg = (uintptr_t)cg_ptr;
    g_active_cg = cg;

    /* 1. Active weapon live mechanics (Hydra-800 rotary spin-up, Aetherion sustained core charge) */
    if (g_plr_sf && ptr_ok(g_plr_sf)) {
        uintptr_t plr = *(const uintptr_t *)(g_plr_sf + PLAYER_INSTANCE_OFF);
        if (ptr_ok(plr)) {
            uintptr_t w = *(const uintptr_t *)(plr + 0x50); /* Player.weapon */
            if (ptr_ok(w)) {
                uint8_t firing = *(const uint8_t *)(w + 0x12C); /* Weapon.onFire */
                if (il2cpp_name_prefix((void *)w, "ExpEghydra")) {
                    if (firing) {
                        g_hydra_rpm += 45.0f;
                        if (g_hydra_rpm > 3400.0f) g_hydra_rpm = 3400.0f;
                    } else {
                        g_hydra_rpm -= 65.0f;
                        if (g_hydra_rpm < 1400.0f) g_hydra_rpm = 1400.0f;
                    }
                    *(volatile float *)(w + 0xB4) = g_hydra_rpm;
                } else if (il2cpp_name_prefix((void *)w, "ExpEgaetherion")) {
                    if (firing) {
                        g_aeth_dmg += 0.55f;
                        if (g_aeth_dmg > 62.0f) g_aeth_dmg = 62.0f;
                    } else {
                        g_aeth_dmg -= 1.0f;
                        if (g_aeth_dmg < 38.0f) g_aeth_dmg = 38.0f;
                    }
                    *(volatile float *)(w + 0x9C) = g_aeth_dmg;
                }
            }
        }
    }

    /* 2. Safe incendiary napalm DoT ticks (ONLY dereferences zombies verified present in live cg->zombies!) */
    int any_burn = 0;
    for (int i = 0; i < BURN_SLOTS; i++) {
        if (g_burns[i].zombie != 0) { any_burn = 1; break; }
    }
    if (any_burn && ptr_ok(cg)) {
        float now = il2cpp_now();
        uintptr_t zlist = *(const uintptr_t *)(cg + 0x128);
        if (ptr_ok(zlist)) {
            uintptr_t items = *(const uintptr_t *)(zlist + 0x10);
            int32_t sz = *(const int32_t *)(zlist + 0x18);
            if (ptr_ok(items) && sz > 0) {
                uint32_t cap = *(const uint32_t *)(items + 0x18);
                if (sz > (int32_t)cap) sz = (int32_t)cap;
                if (sz > 256) sz = 256;
                for (int s = 0; s < BURN_SLOTS; s++) {
                    uintptr_t bz = g_burns[s].zombie;
                    if (!bz) continue;
                    if (now >= g_burns[s].until_time) {
                        g_burns[s].zombie = 0;
                        continue;
                    }
                    int alive_in_list = 0;
                    for (int i = 0; i < sz; i++) {
                        if (*(const uintptr_t *)(items + 0x20 + (uintptr_t)i * 8u) == bz) {
                            alive_in_list = 1;
                            break;
                        }
                    }
                    if (!alive_in_list) {
                        g_burns[s].zombie = 0;
                        continue;
                    }
                    mech_damage_zombie(bz, g_burns[s].dps * 0.02f); /* 50Hz FixedUpdate */
                }
            }
        }
    }
    g_in_mech = 0;
}

static void tac_on_zombie_hit(void *z_ptr, void *bp_ptr, void *w_ptr) {
    (void)bp_ptr;
    if (g_in_mech || !ptr_ok((uintptr_t)z_ptr) || !ptr_ok((uintptr_t)w_ptr)) return;
    g_in_mech = 1;
    uintptr_t z = (uintptr_t)z_ptr;
    uintptr_t w = (uintptr_t)w_ptr;
    float now = il2cpp_now();

    if (il2cpp_name_prefix((void *)w, "ExpEgvalkyrie")) {
        /* EMP Chain-Arc Lightning: arcs to up to 3 other zombies + 2.2s EMP stun */
        float wdmg = *(const float *)(w + 0x9C);
        *(volatile float *)(z + 0x68) = now + 2.2f;
        mech_aoe_zombies(z, 3, wdmg * 0.65f, now + 2.2f, 0, 0.0f, 0.0f, 0);
    } else if (il2cpp_name_prefix((void *)w, "ExpEghydra")) {
        /* Tungsten Armor Shred: every 3rd hit strips helmets/shields */
        g_hydra_hits++;
        if ((g_hydra_hits % 3u) == 0u) {
            mech_strip_armor(z);
        }
    } else if (il2cpp_name_prefix((void *)w, "ExpEgragnarok")) {
        /* Thermobaric Overpressure Wave: armor strip + ignition + 6-target blast wave */
        mech_strip_armor(z);
        mech_add_burn(z, now + 4.0f, 28.0f);
        mech_aoe_zombies(z, 6, 140.0f, now + 1.8f, 1, now + 4.0f, 24.0f, 1);
    } else if (il2cpp_name_prefix((void *)w, "ExpEgaetherion")) {
        /* Singularity Stasis + 5-hit Void Collapse AoE */
        *(volatile float *)(z + 0x90) = now + 1.8f; /* cannotMoveBeforeTime */
        float spd = *(volatile float *)(z + 0x48);
        if (spd > 0.35f) *(volatile float *)(z + 0x48) = spd * 0.55f;
        g_aeth_hits++;
        if ((g_aeth_hits % 5u) == 0u) {
            mech_aoe_zombies(z, 4, 85.0f, now + 2.0f, 0, 0.0f, 0.0f, 0);
        }
    } else if (il2cpp_name_prefix((void *)w, "ExpRwm202")) {
        /* M202 FLASH: True Incendiary Napalm Burn DoT across 4 targets */
        mech_add_burn(z, now + 4.0f, 22.0f);
        mech_aoe_zombies(z, 3, 18.0f, 0.0f, 1, now + 4.0f, 20.0f, 0);
    } else if (il2cpp_name_prefix((void *)w, "TacRail")) {
        /* Helios-50 Railgun: Electromagnetic Armor Strip + 1.0s EMP stagger */
        mech_strip_armor(z);
        *(volatile float *)(z + 0x68) = now + 1.0f;
    } else if (il2cpp_name_prefix((void *)w, "TacHyperion")) {
        /* Hyperion-X Pulse: Anomaly-00 Cryo-Slow */
        float spd = *(volatile float *)(z + 0x48);
        if (spd > 0.45f) *(volatile float *)(z + 0x48) = spd * 0.65f;
    }
    g_in_mech = 0;
}

static void tac_on_melee_hit(void *mw_ptr, void *bp_ptr) {
    if (g_in_mech || !ptr_ok((uintptr_t)mw_ptr) || !ptr_ok((uintptr_t)bp_ptr)) return;
    g_in_mech = 1;
    if (il2cpp_name_prefix(mw_ptr, "ExpEgeclipse")) {
        float now = il2cpp_now();
        /* 1. Void Siphon: restore +18 suit armor (capped at suit starting max) */
        if (g_plr_sf && ptr_ok(g_plr_sf)) {
            uintptr_t plr = *(const uintptr_t *)(g_plr_sf + PLAYER_INSTANCE_OFF);
            if (ptr_ok(plr)) {
                uintptr_t pb = *(const uintptr_t *)(plr + PLAYER_BODY_OFF);
                if (ptr_ok(pb)) {
                    float cur = *(volatile float *)(pb + BODY_ARMOR_OFF);
                    if (pb != g_eclipse_max_body) {
                        g_eclipse_max_body = pb;
                        g_eclipse_max_armor = (cur > 200.0f ? cur : 200.0f);
                    }
                    if (cur > g_eclipse_max_armor) g_eclipse_max_armor = cur;
                    float next = cur + 18.0f;
                    if (next > g_eclipse_max_armor) next = g_eclipse_max_armor;
                    *(volatile float *)(pb + BODY_ARMOR_OFF) = next;
                }
            }
        }
        /* 2. Crimson Void Shockwave: slice + stun next 2 zombies downrange */
        uintptr_t hit_body = *(const uintptr_t *)((uintptr_t)bp_ptr + 0x20);
        uintptr_t hit_z = ptr_ok(hit_body) ? *(const uintptr_t *)(hit_body + 0x20) : 0;
        mech_aoe_zombies(hit_z, 2, 45.0f, now + 1.5f, 0, 0.0f, 0.0f, 0);
    }
    g_in_mech = 0;
}

static int is_range_perms(uintptr_t p, size_t n, int need_exec);
static int read_insn(uintptr_t addr, uint32_t *out);
static int write_insn(uintptr_t addr, uint32_t value);

static int ensure_mech_hooks(uintptr_t base) {
    if (g_mech_ready != 0) return g_mech_ready == 1;
    g_il2cpp_base = base;
    uintptr_t start = base + MECH_BASE_VA;
    size_t bytes = (size_t)(MECH_END_VA - MECH_BASE_VA);
    if (!is_range_perms(start, bytes, 1)) {
        LOGE("mech cave 0x%lx (+%zu) not in r-x mapping", (unsigned long)start, bytes);
        g_mech_ready = -1;
        return 0;
    }
    /* Verify all 3 original hook words before touching anything */
    uint32_t w1 = 0, w2 = 0, w3 = 0;
    if (read_insn(base + MECH_HOOK_FIXED_VA, &w1) != 0 ||
        read_insn(base + MECH_HOOK_HIT_VA,   &w2) != 0 ||
        read_insn(base + MECH_HOOK_MELEE_VA, &w3) != 0 ||
        (w1 != MECH_HOOK_FIXED_ORIG && w1 != MECH_HOOK_FIXED_PAT) ||
        (w2 != MECH_HOOK_HIT_ORIG   && w2 != MECH_HOOK_HIT_PAT) ||
        (w3 != MECH_HOOK_MELEE_ORIG && w3 != MECH_HOOK_MELEE_PAT)) {
        LOGE("mech hook word verify failed: 0x%08x 0x%08x 0x%08x", w1, w2, w3);
        g_mech_ready = -1;
        return 0;
    }
    long ps = sysconf(_SC_PAGESIZE);
    if (ps <= 0) ps = 4096;
    uintptr_t page = start & ~(uintptr_t)(ps - 1);
    uintptr_t end_page = (start + bytes + (uintptr_t)ps - 1) & ~(uintptr_t)(ps - 1);
    size_t span = (size_t)(end_page - page);
    if (mprotect((void *)page, span, PROT_READ | PROT_WRITE | PROT_EXEC) != 0 &&
        mprotect((void *)page, span, PROT_READ | PROT_WRITE) != 0) {
        LOGE("mech cave mprotect failed");
        g_mech_ready = -1;
        return 0;
    }
    uintptr_t fn_fixed = (uintptr_t)&tac_on_fixed_update;
    uintptr_t fn_hit   = (uintptr_t)&tac_on_zombie_hit;
    uintptr_t fn_melee = (uintptr_t)&tac_on_melee_hit;
    memcpy((void *)(base + MECH_FN_FIXED_VA), &fn_fixed, sizeof(fn_fixed));
    memcpy((void *)(base + MECH_FN_HIT_VA),   &fn_hit,   sizeof(fn_hit));
    memcpy((void *)(base + MECH_FN_MELEE_VA), &fn_melee, sizeof(fn_melee));
    memcpy((void *)(base + MECH_FIXED_TRAMP_VA), g_mech_fixed_tramp, sizeof(g_mech_fixed_tramp));
    memcpy((void *)(base + MECH_HIT_TRAMP_VA),   g_mech_hit_tramp,   sizeof(g_mech_hit_tramp));
    memcpy((void *)(base + MECH_MELEE_TRAMP_VA), g_mech_melee_tramp, sizeof(g_mech_melee_tramp));
    __builtin___clear_cache((char *)start, (char *)(start + bytes));
    mprotect((void *)page, span, PROT_READ | PROT_EXEC);

    if (write_insn(base + MECH_HOOK_FIXED_VA, MECH_HOOK_FIXED_PAT) != 0 ||
        write_insn(base + MECH_HOOK_HIT_VA,   MECH_HOOK_HIT_PAT)   != 0 ||
        write_insn(base + MECH_HOOK_MELEE_VA, MECH_HOOK_MELEE_PAT) != 0) {
        LOGE("mech hook patch write failed");
        g_mech_ready = -1;
        return 0;
    }
    LOGI("custom weapon mechanics engine active (3 C hooks @ 0x%lx)", (unsigned long)start);
    g_mech_ready = 1;
    return 1;
}

JNIEXPORT void JNICALL Java_com_mod_tac_ModApp_nativeAddGold(JNIEnv *env, jclass clazz, jint amount) {
    (void)env; (void)clazz;
    if (amount > 0 && amount <= 10000000) g_state.pending_addgold = (int32_t)amount;
}

JNIEXPORT void JNICALL Java_com_mod_tac_ModApp_nativeSkipDay(JNIEnv *env, jclass clazz) {
    (void)env; (void)clazz;
    g_state.pending_skipday = 1;
}

JNIEXPORT void JNICALL Java_com_mod_tac_ModApp_nativeNukeZombies(JNIEnv *env, jclass clazz) {
    (void)env; (void)clazz;
    g_state.pending_nuke = 1;
}

JNIEXPORT void JNICALL Java_com_mod_tac_ModApp_nativeSetDay(JNIEnv *env, jclass clazz, jint day) {
    (void)env; (void)clazz;
    if (day >= 1 && day <= 9999) g_state.pending_setday = (int32_t)day;
}

JNIEXPORT jint JNICALL Java_com_mod_tac_ModApp_nativeStatus(JNIEnv *env, jclass clazz) {
    (void)env;
    (void)clazz;
    return g_engine_state;
}

JNIEXPORT jint JNICALL Java_com_mod_tac_ModApp_nativePatchCount(JNIEnv *env, jclass clazz) {
    (void)env;
    (void)clazz;
    return g_patch_count;
}

static int find_base_cb(struct dl_phdr_info *info, size_t size, void *data) {
    (void)size;
    if (info->dlpi_name && strstr(info->dlpi_name, "libil2cpp.so")) {
        *(uintptr_t *)data = (uintptr_t)info->dlpi_addr;
        return 1;
    }
    return 0;
}

static uintptr_t find_base_maps(void) {
    FILE *f = fopen("/proc/self/maps", "r");
    if (!f) return 0;
    char line[1024];
    uintptr_t result = 0;
    while (fgets(line, sizeof(line), f)) {
        if (!strstr(line, "libil2cpp.so")) continue;
        unsigned long start = 0, end = 0, off = 0;
        char perms[8] = {0};
        char path[512] = {0};
        if (sscanf(line, "%lx-%lx %7s %lx %*s %*s %511s",
                   &start, &end, perms, &off, path) == 5) {
            if (off == 0) {
                result = (uintptr_t)start;
                break;
            }
        }
    }
    fclose(f);
    return result;
}

static uintptr_t find_base(void) {
    uintptr_t base = 0;
    dl_iterate_phdr(find_base_cb, &base);
    if (!base) base = find_base_maps();
    return base;
}

static int protect_page(uintptr_t addr, int prot, uintptr_t *page_out, long *ps_out) {
    long ps = sysconf(_SC_PAGESIZE);
    if (ps <= 0) ps = 4096;
    uintptr_t page = addr & ~(uintptr_t)(ps - 1);
    if (mprotect((void *)page, (size_t)ps, prot) != 0) return -1;
    *page_out = page;
    *ps_out = ps;
    return 0;
}

static int read_insn(uintptr_t addr, uint32_t *out) {
    uintptr_t page; long ps;
    if (protect_page(addr, PROT_READ | PROT_WRITE | PROT_EXEC, &page, &ps) != 0 &&
        protect_page(addr, PROT_READ | PROT_WRITE, &page, &ps) != 0) {
        LOGE("read_insn: mprotect(%p) failed", (void *)addr);
        return -1;
    }
    *out = *(volatile uint32_t *)addr;
    mprotect((void *)page, (size_t)ps, PROT_READ | PROT_EXEC);
    return 0;
}

static int write_insn(uintptr_t addr, uint32_t value) {
    uintptr_t page; long ps;
    if (protect_page(addr, PROT_READ | PROT_WRITE | PROT_EXEC, &page, &ps) != 0) {
        if (protect_page(addr, PROT_READ | PROT_WRITE, &page, &ps) != 0) {
            LOGE("write_insn: mprotect(%p) failed", (void *)addr);
            return -1;
        }
    }
    *(volatile uint32_t *)addr = value;
    __builtin___clear_cache((char *)addr, (char *)addr + 4);
    mprotect((void *)page, (size_t)ps, PROT_READ | PROT_EXEC);
    return 0;
}

static uintptr_t read_ptr(uintptr_t addr) {
    return *(volatile uintptr_t *)addr;
}

/* Prueft, ob [p, p+n) in einem lesbaren (und optional ausfuehrbaren) Mapping liegt. */
static int is_range_perms(uintptr_t p, size_t n, int need_exec) {
    if (!p || p + n < p) return 0;
    FILE *f = fopen("/proc/self/maps", "r");
    if (!f) return 0;
    char line[512];
    int ok = 0;
    while (fgets(line, sizeof(line), f)) {
        unsigned long start = 0, end = 0;
        char perms[8] = {0};
        if (sscanf(line, "%lx-%lx %7s", &start, &end, perms) == 3) {
            if (perms[0] == 'r' && (!need_exec || perms[2] == 'x') &&
                p >= (uintptr_t)start && p <= (uintptr_t)end &&
                (uintptr_t)n <= (uintptr_t)end - p) {
                ok = 1;
                break;
            }
        }
    }
    fclose(f);
    return ok;
}

static int is_readable_range(uintptr_t p, size_t n) {
    return is_range_perms(p, n, 0);
}

static int ensure_buys_cave(uintptr_t base) {
    if (g_buys_cave_ready != 0) return g_buys_cave_ready == 1;
    uintptr_t start = base + BUYS_CAVE_VA;
    size_t bytes = sizeof(g_buys_cave);
    if (!is_range_perms(start, bytes, 1)) {
        LOGE("buys cave 0x%lx (+%zu) not in r-x mapping", (unsigned long)start, bytes);
        g_buys_cave_ready = -1;
        return 0;
    }
    long ps = sysconf(_SC_PAGESIZE);
    if (ps <= 0) ps = 4096;
    uintptr_t page = start & ~(uintptr_t)(ps - 1);
    uintptr_t end_page = (start + bytes + (uintptr_t)ps - 1) & ~(uintptr_t)(ps - 1);
    size_t span = (size_t)(end_page - page);
    if (mprotect((void *)page, span, PROT_READ | PROT_WRITE | PROT_EXEC) != 0) {
        if (mprotect((void *)page, span, PROT_READ | PROT_WRITE) != 0) {
            LOGE("buys cave mprotect(%p, %zu) failed", (void *)page, span);
            g_buys_cave_ready = -1;
            return 0;
        }
    }
    memcpy((void *)start, g_buys_cave, bytes);
    __builtin___clear_cache((char *)start, (char *)(start + bytes));
    mprotect((void *)page, span, PROT_READ | PROT_EXEC);
    for (size_t i = 0; i < BUYS_CAVE_WORDS; i++) {
        if (((volatile uint32_t *)start)[i] != g_buys_cave[i]) {
            LOGE("buys cave verify mismatch at word %zu", i);
            g_buys_cave_ready = -1;
            return 0;
        }
    }
    LOGI("buys cave installed and verified (%zu bytes @ 0x%lx)", bytes, (unsigned long)start);
    g_buys_cave_ready = 1;
    return 1;
}

/*
 * Loest die IL2CPP-TypeInfo-Metadaten-Slotkette auf:
 *   Lit-Slot -> Usage-Zelle -> Il2CppClass* -> static_fields*
 * Die Zelle wird vom Spiel selbst (il2cpp_codegen_initialize_runtime_metadata)
 * befuellt; solange sie noch einen Metadaten-Token enthaelt oder die Klasse
 * nicht initialisiert ist, wird der Zugriff uebersprungen.
 */
static int resolve_static_fields(uintptr_t base, uint32_t lit, uintptr_t *out) {
    uintptr_t cell, cls, sf;
    if (!is_readable_range(base + lit, 8)) return 0;
    cell = read_ptr(base + lit);
    if (!is_readable_range(cell, 8)) return 0;
    cls = read_ptr(cell);
    if (!is_readable_range(cls, 0x100)) return 0;
    if (*(volatile uint32_t *)(cls + CLASS_INIT_OFF) == 0) return 0;
    sf = read_ptr(cls + STATIC_FIELDS_OFF);
    if (!is_readable_range(sf, 0x20)) return 0;
    *out = sf;
    return 1;
}

static int ensure_ext_caves(uintptr_t base) {
    if (g_ext_cave_ready != 0) return g_ext_cave_ready == 1;
    uintptr_t start = base + EXT_STATE_PTR_VA;
    size_t bytes = (size_t)(EXT_CAVE_END_VA - EXT_STATE_PTR_VA);
    if (!is_range_perms(start, bytes, 1)) {
        LOGE("ext caves 0x%lx (+%zu) not in r-x mapping", (unsigned long)start, bytes);
        g_ext_cave_ready = -1;
        return 0;
    }
    long ps = sysconf(_SC_PAGESIZE);
    if (ps <= 0) ps = 4096;
    uintptr_t page = start & ~(uintptr_t)(ps - 1);
    uintptr_t end_page = (start + bytes + (uintptr_t)ps - 1) & ~(uintptr_t)(ps - 1);
    size_t span = (size_t)(end_page - page);
    if (mprotect((void *)page, span, PROT_READ | PROT_WRITE | PROT_EXEC) != 0) {
        if (mprotect((void *)page, span, PROT_READ | PROT_WRITE) != 0) {
            LOGE("ext caves mprotect(%p, %zu) failed", (void *)page, span);
            g_ext_cave_ready = -1;
            return 0;
        }
    }
    uintptr_t state_addr = (uintptr_t)&g_state;
    memcpy((void *)(base + EXT_STATE_PTR_VA), &state_addr, sizeof(state_addr));
    memcpy((void *)(base + DMG_CAVE_VA),   g_dmg_cave,   sizeof(g_dmg_cave));
    memcpy((void *)(base + GOLD_CAVE_VA),  g_gold_cave,  sizeof(g_gold_cave));
    memcpy((void *)(base + ZSPD_CAVE_VA),  g_zspd_cave,  sizeof(g_zspd_cave));
    memcpy((void *)(base + WAVE_CAVE_VA),  g_wave_cave,  sizeof(g_wave_cave));
    memcpy((void *)(base + BURST_CAVE_VA), g_burst_cave, sizeof(g_burst_cave));
    memcpy((void *)(base + MAIN_CAVE_VA),  g_main_cave,  sizeof(g_main_cave));
    memcpy((void *)(base + IPRE_CAVE_VA),  g_ipre_cave,  sizeof(g_ipre_cave));
    memcpy((void *)(base + IPOST_CAVE_VA), g_ipost_cave, sizeof(g_ipost_cave));
    memcpy((void *)(base + IRELOAD_CAVE_VA), g_ireload_cave, sizeof(g_ireload_cave));
    memcpy((void *)(base + MULTI1_CAVE_VA),  g_multi1_cave,  sizeof(g_multi1_cave));
    memcpy((void *)(base + MULTI2_CAVE_VA),  g_multi2_cave,  sizeof(g_multi2_cave));
    __builtin___clear_cache((char *)start, (char *)(start + bytes));
    mprotect((void *)page, span, PROT_READ | PROT_EXEC);
    for (size_t i = 0; i < MAIN_CAVE_WORDS; i++) {
        if (((volatile uint32_t *)(base + MAIN_CAVE_VA))[i] != g_main_cave[i]) {
            LOGE("main cave verify mismatch at word %zu", i);
            g_ext_cave_ready = -1;
            return 0;
        }
    }
    for (size_t i = 0; i < IPOST_CAVE_WORDS; i++) {
        if (((volatile uint32_t *)(base + IPOST_CAVE_VA))[i] != g_ipost_cave[i]) {
            LOGE("ipost cave verify mismatch at word %zu", i);
            g_ext_cave_ready = -1;
            return 0;
        }
    }
    for (size_t i = 0; i < IRELOAD_CAVE_WORDS; i++) {
        if (((volatile uint32_t *)(base + IRELOAD_CAVE_VA))[i] != g_ireload_cave[i]) {
            LOGE("ireload cave verify mismatch at word %zu", i);
            g_ext_cave_ready = -1;
            return 0;
        }
    }
    for (size_t i = 0; i < MULTI1_CAVE_WORDS; i++) {
        if (((volatile uint32_t *)(base + MULTI1_CAVE_VA))[i] != g_multi1_cave[i]) {
            LOGE("multi1 cave verify mismatch at word %zu", i);
            g_ext_cave_ready = -1;
            return 0;
        }
    }
    for (size_t i = 0; i < MULTI2_CAVE_WORDS; i++) {
        if (((volatile uint32_t *)(base + MULTI2_CAVE_VA))[i] != g_multi2_cave[i]) {
            LOGE("multi2 cave verify mismatch at word %zu", i);
            g_ext_cave_ready = -1;
            return 0;
        }
    }
    LOGI("ext caves installed and verified (%zu bytes @ 0x%lx, state=%p)",
         bytes, (unsigned long)start, (void *)state_addr);
    g_ext_cave_ready = 1;
    return 1;
}

typedef struct {
    int placecount;
    int dmgmult;
    int plrspeed;
    int zmbspeed_pct; /* 0 = freeze, 25 = 0.25x, 100 = 1x, 300 = 3x */
    int goldmult;
    int burstcount;
    int wavesize;
} mod_params_t;

static void read_config(int out[N_FEATURES], mod_params_t *mp) {
    for (int i = 0; i < N_FEATURES; i++) out[i] = 0;
    out[6] = 1; /* adfree ON by default */
    mp->placecount = 99;
    mp->dmgmult = 16;
    mp->plrspeed = 3;
    mp->zmbspeed_pct = 25;
    mp->goldmult = 1024;
    mp->burstcount = 8;
    mp->wavesize = 1;
    FILE *f = fopen(CONFIG_PATH, "r");
    if (!f) return;
    int cfg_version = 0;
    char line[256];
    while (fgets(line, sizeof(line), f)) {
        char *eq = strchr(line, '=');
        if (!eq) continue;
        *eq = '\0';
        char *key = line;
        char *val = eq + 1;
        while (*key == ' ' || *key == '\t') key++;
        char *ke = key + strlen(key);
        while (ke > key && (ke[-1] == ' ' || ke[-1] == '\t' || ke[-1] == '\r' || ke[-1] == '\n')) *--ke = '\0';
        while (*val == ' ' || *val == '\t') val++;
        if (strcmp(key, "config_version") == 0) {
            cfg_version = atoi(val);
            continue;
        }
        if (strcmp(key, "placecount") == 0) {
            int n = atoi(val); mp->placecount = n < 1 ? 1 : (n > 250 ? 250 : n); continue;
        }
        if (strcmp(key, "dmgmult") == 0) {
            int m = atoi(val); mp->dmgmult = m < 2 ? 2 : (m > 500 ? 500 : m); continue;
        }
        if (strcmp(key, "plrspeed") == 0) {
            int v = atoi(val); mp->plrspeed = v < 1 ? 1 : (v > 10 ? 10 : v); continue;
        }
        if (strcmp(key, "zmbspeed") == 0) {
            int v = atoi(val); mp->zmbspeed_pct = v < 0 ? 0 : (v > 300 ? 300 : v); continue;
        }
        if (strcmp(key, "goldmult") == 0) {
            int v = atoi(val); mp->goldmult = v < 1 ? 1 : (v > 10000 ? 10000 : v); continue;
        }
        if (strcmp(key, "burstcount") == 0) {
            int v = atoi(val); mp->burstcount = v < 1 ? 1 : (v > 30 ? 30 : v); continue;
        }
        if (strcmp(key, "wavesize") == 0) {
            int v = atoi(val); mp->wavesize = v < 1 ? 1 : (v > 100 ? 100 : v); continue;
        }
        int on = (val[0] == '1' || val[0] == 't' || val[0] == 'T');
        for (int i = 0; i < N_FEATURES; i++) {
            if (strcmp(key, g_features[i].key) == 0) {
                out[i] = on;
                break;
            }
        }
    }
    fclose(f);
    if (cfg_version < CONFIG_VERSION) {
        for (int i = 0; i < N_FEATURES; i++) out[i] = 0;
        out[6] = 1;
    }
}

/* Laufzeit-Stats: Config-Statics und Player-Instanz (defensiv, nur bei gueltigen Zeigern) */
static void apply_runtime_stats(uintptr_t base, int feat[N_FEATURES]) {
    if (!base) return;
    if (!g_cfg_sf) {
        if (!resolve_static_fields(base, CONFIG_TYPEINFO_LIT, &g_cfg_sf)) return;
    }
    if (!g_plr_sf) {
        if (!resolve_static_fields(base, PLAYER_TYPEINFO_LIT, &g_plr_sf)) return;
    }

    /* Config.playerMaxHealth (0x10), playerMaxStrength (0x14), playerMaxKickTotal (0x1C, int) */
    if (!g_cfg_orig_ok) {
        g_orig_cfg_hp = *(volatile uint32_t *)(g_cfg_sf + CONFIG_MAXHEALTH_OFF);
        g_orig_cfg_str = *(volatile uint32_t *)(g_cfg_sf + CONFIG_MAXSTR_OFF);
        g_orig_cfg_kick = *(volatile int *)(g_cfg_sf + CONFIG_MAXKICK_OFF);
        g_cfg_orig_ok = 1;
    }
    int want_hp = feat[10] ? 1 : 0;                   /* maxstats */
    int want_kick_limit = (feat[10] || feat[16]) ? 1 : 0; /* maxstats oder kick */
    int cfg_state = (want_hp ? 1 : 0) | (want_kick_limit ? 2 : 0);
    if (cfg_state != g_applied_cfg_state) {
        float hi = 9999.0f;
        uint32_t hi_bits;
        memcpy(&hi_bits, &hi, 4);
        *(volatile uint32_t *)(g_cfg_sf + CONFIG_MAXHEALTH_OFF) = want_hp ? hi_bits : g_orig_cfg_hp;
        *(volatile uint32_t *)(g_cfg_sf + CONFIG_MAXSTR_OFF) = want_hp ? hi_bits : g_orig_cfg_str;
        *(volatile int *)(g_cfg_sf + CONFIG_MAXKICK_OFF) = want_kick_limit ? 9999 : g_orig_cfg_kick;
        g_applied_cfg_state = cfg_state;
    }

    uintptr_t player = 0;
    if (is_readable_range(g_plr_sf + PLAYER_INSTANCE_OFF, 8)) {
        player = read_ptr(g_plr_sf + PLAYER_INSTANCE_OFF); /* Player.Instance */
    }
    if (!player || !is_readable_range(player, PLAYER_KICK_OFF + 4)) {
        g_last_player = 0;
        g_have_player_orig = 0;
        g_applied_speed = 0;
        g_applied_str = 0;
        g_applied_kick = 0;
        return;
    }
    if (player != g_last_player) {
        g_last_player = player;
        g_have_player_orig = 1;
        g_orig_speed = *(volatile float *)(player + PLAYER_SPEED_OFF);
        g_orig_strength = *(volatile float *)(player + PLAYER_STRENGTH_OFF);
        g_orig_kick = *(volatile int *)(player + PLAYER_KICK_OFF);
        g_applied_speed = 0;
        g_applied_str = 0;
        g_applied_kick = 0;
        LOGI("runtime player captured: %p speed=%f strength=%f kick=%d cfg=%p",
             (void *)player, g_orig_speed, g_orig_strength, g_orig_kick, (void *)g_cfg_sf);
    }
    if (!g_have_player_orig) return;

    /* Player.speed (0xA8) */
    if (feat[9]) {
        float mul = (float)g_state.player_speed;
        *(volatile float *)(player + PLAYER_SPEED_OFF) =
            (g_orig_speed > 0.f ? g_orig_speed * mul : 10.f * mul);
        g_applied_speed = 1;
    } else if (g_applied_speed) {
        *(volatile float *)(player + PLAYER_SPEED_OFF) = g_orig_speed;
        g_applied_speed = 0;
    }
    /* PlayerBody.armor (0x28) & backlashChance (0x3C) bei noarmorback (feat[35]) */
    if (is_readable_range(player + PLAYER_BODY_OFF, 8)) {
        uintptr_t body = read_ptr(player + PLAYER_BODY_OFF);
        if (body && is_readable_range(body, BODY_BACKLASH_OFF + 4)) {
            if (body != g_last_body) {
                g_last_body = body;
                g_have_body_orig = 1;
                g_orig_armor = *(volatile float *)(body + BODY_ARMOR_OFF);
                g_orig_backlash = *(volatile float *)(body + BODY_BACKLASH_OFF);
                g_applied_armor = 0;
            }
            if (g_have_body_orig) {
                if (feat[35]) {
                    *(volatile float *)(body + BODY_ARMOR_OFF) = 9999.0f;
                    *(volatile float *)(body + BODY_BACKLASH_OFF) = 0.0f;
                    g_applied_armor = 1;
                } else if (g_applied_armor) {
                    *(volatile float *)(body + BODY_ARMOR_OFF) = g_orig_armor;
                    *(volatile float *)(body + BODY_BACKLASH_OFF) = g_orig_backlash;
                    g_applied_armor = 0;
                }
            }
        } else {
            g_last_body = 0;
            g_have_body_orig = 0;
            g_applied_armor = 0;
        }
    } else {
        g_last_body = 0;
        g_have_body_orig = 0;
        g_applied_armor = 0;
    }
    /* Player.strength (0xAC) bei maxstats */
    if (feat[10]) {
        *(volatile float *)(player + PLAYER_STRENGTH_OFF) =
            (g_orig_strength > 0.f ? g_orig_strength * 3.f : 30.f);
        g_applied_str = 1;
    } else if (g_applied_str) {
        *(volatile float *)(player + PLAYER_STRENGTH_OFF) = g_orig_strength;
        g_applied_str = 0;
    }
    /* Player.kickTotal (0xB0) bei kick */
    if (feat[16]) {
        *(volatile int *)(player + PLAYER_KICK_OFF) = 9999;
        g_applied_kick = 1;
    } else if (g_applied_kick) {
        *(volatile int *)(player + PLAYER_KICK_OFF) = g_orig_kick;
        g_applied_kick = 0;
    }
}

static void *patch_thread(void *arg) {
    (void)arg;
    uintptr_t base = 0;
    int verified = 0;
    int ok = 0;
    uint32_t applied[N_PATCHES];
    for (int i = 0; i < N_PATCHES; i++) applied[i] = 0xFFFFFFFFu;

    for (;;) {
        if (!base) {
            base = find_base();
            if (base) LOGI("libil2cpp.so base = 0x%lx", (unsigned long)base);
        }
        if (base) {
            if (!verified) {
                verified = 1;
                ok = 1;
                for (int i = 0; i < N_PATCHES; i++) {
                    uint32_t cur = 0;
                    if (read_insn(base + g_patches[i].va, &cur) != 0) {
                        ok = 0;
                        break;
                    }
                    if (cur != g_patches[i].orig && cur != g_patches[i].patched) {
                        LOGE("unexpected instruction at 0x%x: 0x%08x (expected 0x%08x/0x%08x)",
                             g_patches[i].va, cur, g_patches[i].orig, g_patches[i].patched);
                        ok = 0;
                    }
                }
                if (!ok) {
                    LOGE("patch verification failed; mods disabled");
                    g_engine_state = 2;
                    g_patch_count = 0;
                } else {
                    LOGI("patch table verified (%d patches)", N_PATCHES);
                    g_engine_state = 1;
                }
            }
            if (ok) {
                int feat[N_FEATURES];
                mod_params_t mp;
                read_config(feat, &mp);
                g_placecount = mp.placecount;
                g_dmgmult = mp.dmgmult;

                /* Live-Parameter in g_state aktualisieren (sofort fuer alle Caves sichtbar). */
                g_state.dmg_mult = (float)mp.dmgmult;
                g_state.player_speed = (float)mp.plrspeed;
                g_state.zombie_speed = feat[36] ? 0.0f : ((float)mp.zmbspeed_pct / 100.0f);
                g_state.gold_mult = mp.goldmult;
                g_state.burst_count = mp.burstcount;
                g_state.wave_size = mp.wavesize;
                g_state.placecount = mp.placecount;

                /* Code-Caves installieren; bei Fehler betroffene Features sicher deaktivieren. */
                if (feat[3] && !ensure_buys_cave(base)) {
                    feat[3] = 0;
                }
                int ext_ok = ensure_ext_caves(base);
                ensure_mech_hooks(base);
                if (!ext_ok) {
                    feat[1] = 0;
                    feat[8] = 0;
                    feat[17] = 0;
                    feat[19] = 0;
                    feat[24] = 0;
                    feat[26] = 0;
                    feat[27] = 0;
                    feat[30] = 0;
                    feat[36] = 0;
                }

                int applied_count = 0;
                for (int p = 0; p < N_PATCHES; p++) {
                    int want = 0;
                    if (p == MAIN_HOOK_PATCH) {
                        want = ext_ok ? 1 : 0;
                    } else {
                        for (int fi = 0; fi < N_FEATURES; fi++) {
                            for (int k = 0; k < g_features[fi].count; k++) {
                                if (g_features[fi].patches[k] == p) {
                                    if (feat[fi]) want = 1;
                                }
                            }
                        }
                    }
                    uint32_t word = want ? g_patches[p].patched : g_patches[p].orig;
                    if (applied[p] != word) {
                        if (write_insn(base + g_patches[p].va, word) == 0) {
                            applied[p] = word;
                        }
                    }
                    if (applied[p] != 0xFFFFFFFFu) applied_count++;
                }
                g_patch_count = applied_count;
                apply_runtime_stats(base, feat);
            }
        }
        usleep(250000);
    }
    return NULL;
}

__attribute__((constructor))
static void mod_init(void) {
    pthread_t th;
    if (pthread_create(&th, NULL, patch_thread, NULL) == 0) {
        pthread_detach(th);
    } else {
        LOGE("failed to start patch thread");
    }
}

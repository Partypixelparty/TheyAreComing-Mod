package com.mod.tac;

import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.provider.Settings;
import android.text.InputFilter;
import android.text.InputType;
import android.util.DisplayMetrics;
import android.util.Log;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.Button;
import android.widget.CompoundButton;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

/** Floating in-game mod menu (SYSTEM_ALERT_WINDOW), English UI. */
public class ModOverlayService extends Service {
    private static final String TAG = "TACModOverlay";
    private static final String CONFIG_FILE = "mod_config.txt";
    private static final int CONFIG_VERSION = 2;
    private static final int TOTAL_PATCHES = 68;

    private static final String[] KEYS = {
            "god", "gold", "freeshop", "buys", "ammo", "onehit", "adfree",
            "rapidfire", "damage", "speed", "maxstats", "norecoil",
            "autofire", "cooldown", "inftraps", "novomit", "kick",
            "slowzombies", "nozombies", "smallwaves", "moretime",
            "nogameover", "killgold", "alltag1", "multiitem", "autopistol",
            "instaplace",
            "instareload", "infpen", "turretboost", "superrange", "supermelee",
            "infplace", "fastrecycle", "superpets", "noarmorback", "zombiefreeze"
    };
    private static final String[] TITLES = {
            "God Mode",
            "Gold Multiplier",
            "Free Shop",
            "Unlimited Shop Purchases",
            "Infinite Ammo",
            "One-Hit Kill",
            "Ad-Free",
            "Rapid Fire (3x)",
            "Extra Damage",
            "Player Speed",
            "Max Health & Strength",
            "No Recoil / Shake",
            "Auto Fire",
            "No Weapon Cooldown",
            "Infinite Traps & Barriers",
            "No Vomit Damage",
            "Infinite Kick",
            "Zombie Speed",
            "No Zombies",
            "Custom Wave Size",
            "More Time (4x)",
            "No Game Over",
            "Kill Gold (16x)",
            "All Items from Day 1",
            "Bundle Purchases",
            "Auto Pistol",
            "Insta Place",
            "Instant Reload",
            "Infinite Penetration",
            "Super Turret & Max 999",
            "Infinite Range & Burst",
            "Super Knockback & Melee",
            "Infinite Placement",
            "100% Recycle Refund",
            "Super Pets (Fast Eggs)",
            "Max Armor / No Backlash",
            "Zombie Freeze (0x)"
    };
    private static final String[] DESCS = {
            "Blocks all damage from zombies, traps and vomit.",
            "Multiplies all income by the chosen factor (1x-10000x).",
            "Shop purchases cost no gold.",
            "Removes purchase, stock and bought limits for non-weapon items (weapons keep original limits).",
            "Firing never consumes ammunition.",
            "Any hit drops zombie health to zero.",
            "Disables ads in the game (enabled by default).",
            "Reduces the weapon fire interval to one third.",
            "Multiplies weapon damage by the chosen multiplier (2x-500x).",
            "Scales player movement speed (1x-10x).",
            "Sets max health, strength and kick limit to 9999.",
            "Removes weapon recoil and camera shake.",
            "Weapons keep firing without holding the trigger (stops at 0 ammo).",
            "Removes fire cooldown, fire delay and cocking wait.",
            "Placed traps & barriers take no damage and cannot be destroyed.",
            "Zombie vomit deals no damage to the player.",
            "No kick cooldown, unlimited targets and kick total 9999.",
            "Scales zombie speed (0% freeze up to 300% turbo).",
            "Stops new zombies from spawning (build mode).",
            "Sets extra zombies spawned per wave (1-100).",
            "Day and wave timers run four times slower.",
            "Ignores defeat and keeps the game running.",
            "Earn 16 times more gold for every zombie killed.",
            "Removes day locks and lock icons from all shop items.",
            "Each tool/trap/barricade purchase adds the chosen amount (1-250) to your inventory.",
            "Semi-auto weapons (e.g. pistols) keep firing while holding the trigger.",
            "Places barricades, traps and tools instantly without animation.",
            "Reloads in zero time (both on tap and automatically when magazine empties).",
            "Bullets pierce through all zombies in a line.",
            "Turrets never overheat and allow up to 999 turrets.",
            "Boosts rifle & shotgun range and sets shotgun burst pellets (1-30).",
            "Unlimited melee multi-hit and massive stopping power.",
            "Placing traps or barricades does not consume them from inventory.",
            "Tool Recycler always refunds 100% of item value.",
            "Pet chickens continuously drop golden eggs every 0.5 seconds (no cap).",
            "Sets armor to 9999 and disables weapon backlash.",
            "Freezes all newly spawned zombies completely in place."
    };

    private static final int G_ALL = 0;
    private static final int G_COMBAT = 1;
    private static final int G_PLAYER = 2;
    private static final int G_WORLD = 3;
    private static final int G_SHOP = 4;

    private static final int[] GROUPS = {
            G_COMBAT, G_SHOP, G_SHOP, G_SHOP, G_COMBAT, G_COMBAT, G_SHOP,
            G_COMBAT, G_COMBAT, G_PLAYER, G_PLAYER, G_COMBAT,
            G_COMBAT, G_COMBAT, G_WORLD, G_PLAYER, G_PLAYER,
            G_WORLD, G_WORLD, G_WORLD, G_WORLD, G_WORLD, G_SHOP, G_SHOP, G_SHOP,
            G_COMBAT, G_WORLD,
            G_COMBAT, G_COMBAT, G_WORLD, G_COMBAT, G_COMBAT,
            G_WORLD, G_WORLD, G_PLAYER, G_PLAYER, G_WORLD
    };
    private static final int[] DISPLAY_ORDER = {
            4, 27, 7, 12, 25, 13, 8, 5, 28, 30, 31, 11, 0,
            9, 10, 35, 16, 15, 34,
            26, 32, 14, 29, 33, 36, 17, 18, 19, 20, 21,
            1, 2, 3, 22, 23, 24, 6
    };
    private static final String[] TAB_NAMES = {"All", "Combat", "Player", "World", "Shop"};
    private static final String[] SIZE_NAMES = {"Small", "Medium", "Large"};
    private static final String[] LAYOUT_NAMES = {"Floating", "Left", "Right"};
    private static final int[] OPACITY_PRESETS = {40, 60, 80, 90, 100};

    private static final int BG_PANEL = 0xF50F1216;
    private static final int CARD = 0xFF1B222C;
    private static final int CARD_ACTIVE = 0xFF182B24;
    private static final int CARD_STROKE = 0xFF2D3745;
    private static final int CARD_STROKE_ACTIVE = 0xFF36C98B;
    private static final int ACCENT = 0xFF36C98B;
    private static final int ACCENT_TEXT = 0xFF7CF0BE;
    private static final int ACCENT_BG = 0xFF1D4D3C;
    private static final int TEXT = 0xFFF1F5F9;
    private static final int SUBTEXT = 0xFF94A3B3;
    private static final int BTN_BG = 0xFF24303D;
    private static final int BTN_TEXT = 0xFFE2E8F0;
    private static final int CLOSE_BG = 0xFF2C3643;
    private static final int CHIP_BG = 0xFF1B222C;
    private static final int WARN = 0xFFF87171;
    private static final int DANGER_BG = 0xFF4A262B;
    private static final int DANGER_TEXT = 0xFFFCA5A5;

    /* Style tables: Small / Medium / Large (compact header for max feature list space) */
    private static final int[] PANEL_W_DP = {308, 364, 420};
    private static final int[] PANEL_CAP_DP = {440, 560, 680};
    private static final int[] BUBBLE_DP = {46, 52, 60};
    private static final int[] HIDDEN_BUBBLE_DP = {22, 24, 28};
    private static final int[] PANEL_PAD_DP = {7, 9, 11};
    private static final int[] CARD_PAD_H_DP = {9, 10, 12};
    private static final int[] CARD_PAD_V_DP = {5, 6, 8};
    private static final int[] CARD_GAP_DP = {4, 5, 6};
    private static final int[] CARD_RADIUS_DP = {8, 9, 11};
    private static final float[] TITLE_SP = {12.5f, 14.0f, 15.5f};
    private static final float[] DESC_SP = {9.5f, 10.5f, 11.5f};
    private static final float[] HEADER_SP = {13.5f, 15.0f, 16.5f};
    private static final float[] STATUS_SP = {8.5f, 9.5f, 10.0f};
    private static final float[] BTN_SP = {10.0f, 11.0f, 12.0f};
    private static final float[] BUBBLE_SP = {11.5f, 13.5f, 16.0f};

    private final boolean[] values = new boolean[KEYS.length];
    private Switch[] switches = new Switch[KEYS.length];
    private LinearLayout[] cards = new LinearLayout[KEYS.length];

    private int placecount = 99;
    private int dmgMult = 16;
    private int plrSpeed = 3;
    private int zmbSpeed = 25;
    private int goldMult = 1024;
    private int burstCount = 8;
    private int waveSize = 1;
    private int targetDay = 1;
    private int menuOpacity = 100;
    private boolean hidden = false;
    private int menuSize = 1;
    private int menuLayout = 0;
    private boolean showDesc = true;
    private boolean introEnabled = true;
    private int selectedGroup = G_COMBAT;
    private boolean currentSettings = false;
    private boolean currentCodex = false;

    private boolean undoAvailable = false;
    private boolean[] undoValues = null;
    private int undoPlace = 99;

    private boolean updating = false;
    private boolean expanded = false;
    private boolean attached = false;
    private boolean statusRunning = false;
    private boolean destroyed = false;

    /* Current style values */
    private int panelWidthDp, panelCapDp, bubbleDp, hiddenBubbleDp, panelPadDp;
    private int cardPadH, cardPadV, cardGapDp, cardRadiusDp;
    private float titleSp, descSp, headerSp, statusSp, btnSp, bubbleTextSp;

    /* Screen and panel geometry */
    private int screenW = 720, screenH = 1280;
    private int curPanelW = 0, curPanelH = 0;
    private float restoreX = 0f, restoreY = 0f;
    private boolean hasRestore = false;

    private WindowManager wm;
    private WindowManager.LayoutParams params;
    private LinearLayout root;
    private LinearLayout panel;
    private TextView bubble;
    private TextView titleText;
    private TextView statusText;
    private TextView codexBtn;
    private TextView actionBtn;
    private LinearLayout presetsRow;
    private HorizontalScrollView tabScroll;
    private final TextView[] tabChips = new TextView[TAB_NAMES.length];
    private TextView[] presetButtons;
    private TextView undoBtn;
    private ScrollView contentScroll;
    private LinearLayout contentBox;
    private TextView countText;
    private TextView dmgMultText;
    private EditText dayInput;
    private boolean overlayFocusable = false;

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable statusTick = new Runnable() {
        @Override
        public void run() {
            if (!statusRunning || destroyed || !attached) return;
            try {
                updateEngineStatus();
            } catch (Throwable t) {
                Log.e(TAG, "status tick failed", t);
            }
            if (statusRunning && !destroyed && attached) {
                handler.postDelayed(this, 1000);
            }
        }
    };
    private final ModApp.GameLifecycleListener lifecycleListener = new ModApp.GameLifecycleListener() {
        @Override
        public void onGameForeground() {
            handler.post(new Runnable() {
                @Override
                public void run() {
                    handleGameForeground();
                }
            });
        }

        @Override
        public void onGameBackground() {
            handler.post(new Runnable() {
                @Override
                public void run() {
                    handleGameBackground();
                }
            });
        }

        @Override
        public void onGameClosed() {
            handler.post(new Runnable() {
                @Override
                public void run() {
                    handleGameClosed();
                }
            });
        }
    };

    private int dp(int v) {
        return (int) (v * getResources().getDisplayMetrics().density + 0.5f);
    }

    private int clamp(int v, int lo, int hi) {
        if (hi < lo) return lo;
        return v < lo ? lo : (v > hi ? hi : v);
    }

    private int parseInt(String s, int def) {
        try {
            return Integer.parseInt(s);
        } catch (Exception e) {
            return def;
        }
    }

    private GradientDrawable rounded(int color, int radiusDp) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radiusDp));
        return g;
    }

    private GradientDrawable roundedStroke(int fill, int strokeColor, int strokeDp, int radiusDp) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(fill);
        g.setCornerRadius(dp(radiusDp));
        g.setStroke(Math.max(1, dp(strokeDp)), strokeColor);
        return g;
    }

    private void applyStyle() {
        int s = clamp(menuSize, 0, 2);
        panelWidthDp = PANEL_W_DP[s];
        panelCapDp = PANEL_CAP_DP[s];
        bubbleDp = BUBBLE_DP[s];
        hiddenBubbleDp = HIDDEN_BUBBLE_DP[s];
        panelPadDp = PANEL_PAD_DP[s];
        cardPadH = CARD_PAD_H_DP[s];
        cardPadV = CARD_PAD_V_DP[s];
        cardGapDp = CARD_GAP_DP[s];
        cardRadiusDp = CARD_RADIUS_DP[s];
        titleSp = TITLE_SP[s];
        descSp = DESC_SP[s];
        headerSp = HEADER_SP[s];
        statusSp = STATUS_SP[s];
        btnSp = BTN_SP[s];
        bubbleTextSp = BUBBLE_SP[s];
    }

    private File configFile() {
        return new File(getFilesDir(), CONFIG_FILE);
    }

    /* ----------------------------- config ----------------------------- */

    private void loadConfig() {
        for (int i = 0; i < values.length; i++) values[i] = false;
        values[6] = true; /* Ad-Free ON by default */
        placecount = 99;
        dmgMult = 16;
        plrSpeed = 3;
        zmbSpeed = 25;
        goldMult = 1024;
        burstCount = 8;
        waveSize = 1;
        menuOpacity = 100;
        hidden = false;
        menuSize = 1;
        menuLayout = 0;
        showDesc = true;
        introEnabled = true;
        selectedGroup = G_COMBAT;
        int cfgVersion = 0;
        File f = configFile();
        if (!f.exists()) {
            saveConfig();
            return;
        }
        try (BufferedReader br = new BufferedReader(new InputStreamReader(
                new FileInputStream(f), StandardCharsets.UTF_8))) {
            String line;
            while ((line = br.readLine()) != null) {
                line = line.trim();
                int eq = line.indexOf('=');
                if (eq <= 0) continue;
                String key = line.substring(0, eq).trim();
                String val = line.substring(eq + 1).trim();
                if ("config_version".equals(key)) {
                    cfgVersion = parseInt(val, 0);
                } else if ("placecount".equals(key)) {
                    placecount = clamp(parseInt(val, 99), 1, 250);
                } else if ("dmgmult".equals(key)) {
                    dmgMult = clamp(parseInt(val, 16), 2, 500);
                } else if ("plrspeed".equals(key)) {
                    plrSpeed = clamp(parseInt(val, 3), 1, 10);
                } else if ("zmbspeed".equals(key)) {
                    zmbSpeed = clamp(parseInt(val, 25), 0, 300);
                } else if ("goldmult".equals(key)) {
                    goldMult = clamp(parseInt(val, 1024), 1, 10000);
                } else if ("burstcount".equals(key)) {
                    burstCount = clamp(parseInt(val, 8), 1, 30);
                } else if ("wavesize".equals(key)) {
                    waveSize = clamp(parseInt(val, 1), 1, 100);
                } else if ("menu_opacity".equals(key)) {
                    menuOpacity = clamp(parseInt(val, 100), 40, 100);
                } else if ("hidden".equals(key)) {
                    hidden = "1".equals(val) || "true".equalsIgnoreCase(val);
                } else if ("menu_size".equals(key)) {
                    menuSize = clamp(parseInt(val, 1), 0, 2);
                } else if ("menu_layout".equals(key)) {
                    menuLayout = clamp(parseInt(val, 0), 0, 2);
                } else if ("menu_desc".equals(key)) {
                    showDesc = "1".equals(val) || "true".equalsIgnoreCase(val);
                } else if ("intro_enabled".equals(key)) {
                    introEnabled = "1".equals(val) || "true".equalsIgnoreCase(val);
                } else if ("menu_tab".equals(key)) {
                    selectedGroup = clamp(parseInt(val, G_COMBAT), 0, 4);
                } else {
                    for (int i = 0; i < KEYS.length; i++) {
                        if (KEYS[i].equals(key)) {
                            values[i] = "1".equals(val) || "true".equalsIgnoreCase(val);
                            break;
                        }
                    }
                }
            }
        } catch (Exception ignored) {
        }
        if (cfgVersion < CONFIG_VERSION) {
            /* One-time migration: old configs reset features to OFF except Ad-Free, keep menu prefs. */
            for (int i = 0; i < values.length; i++) values[i] = false;
            values[6] = true;
            saveConfig();
        }
    }

    private void saveConfig() {
        StringBuilder sb = new StringBuilder();
        sb.append("config_version=").append(CONFIG_VERSION).append('\n');
        for (int i = 0; i < KEYS.length; i++) {
            sb.append(KEYS[i]).append('=').append(values[i] ? '1' : '0').append('\n');
        }
        sb.append("placecount=").append(placecount).append('\n');
        sb.append("dmgmult=").append(dmgMult).append('\n');
        sb.append("plrspeed=").append(plrSpeed).append('\n');
        sb.append("zmbspeed=").append(zmbSpeed).append('\n');
        sb.append("goldmult=").append(goldMult).append('\n');
        sb.append("burstcount=").append(burstCount).append('\n');
        sb.append("wavesize=").append(waveSize).append('\n');
        sb.append("menu_opacity=").append(menuOpacity).append('\n');
        sb.append("hidden=").append(hidden ? '1' : '0').append('\n');
        sb.append("menu_size=").append(menuSize).append('\n');
        sb.append("menu_layout=").append(menuLayout).append('\n');
        sb.append("menu_desc=").append(showDesc ? '1' : '0').append('\n');
        sb.append("intro_enabled=").append(introEnabled ? '1' : '0').append('\n');
        sb.append("menu_tab=").append(selectedGroup).append('\n');
        byte[] data = sb.toString().getBytes(StandardCharsets.UTF_8);
        File dir = getFilesDir();
        File tmp = new File(dir, CONFIG_FILE + ".tmp");
        File dst = configFile();
        try {
            try (FileOutputStream fos = new FileOutputStream(tmp)) {
                fos.write(data);
                fos.getFD().sync();
            }
            if (!tmp.renameTo(dst)) {
                try (FileOutputStream fos = new FileOutputStream(dst)) {
                    fos.write(data);
                }
                tmp.delete();
            }
        } catch (Exception e) {
            Log.e(TAG, "saveConfig failed", e);
        }
    }

    /* --------------------------- screen geometry --------------------------- */

    private void refreshScreenMetrics() {
        try {
            DisplayMetrics dm = new DisplayMetrics();
            wm.getDefaultDisplay().getRealMetrics(dm);
            screenW = Math.max(dm.widthPixels, 1);
            screenH = Math.max(dm.heightPixels, 1);
        } catch (Throwable ignored) {
        }
    }

    private int currentBubbleSizePx() {
        return dp(hidden ? hiddenBubbleDp : bubbleDp);
    }

    private void updateBubbleVisual() {
        if (bubble == null) return;
        int sizePx = currentBubbleSizePx();
        ViewGroup.LayoutParams lp = bubble.getLayoutParams();
        if (lp == null) {
            lp = new LinearLayout.LayoutParams(sizePx, sizePx);
        } else {
            lp.width = sizePx;
            lp.height = sizePx;
        }
        bubble.setLayoutParams(lp);
        bubble.setText(hidden ? "" : "MOD");
        bubble.setTextSize(TypedValue.COMPLEX_UNIT_SP, bubbleTextSp);
        float baseAlpha = menuOpacity / 100.0f;
        bubble.setAlpha(hidden ? Math.min(0.55f, baseAlpha) : baseAlpha);
        if (panel != null) panel.setAlpha(baseAlpha);
        int radiusDp = Math.max(8, (int) Math.round((hidden ? hiddenBubbleDp : bubbleDp) / 2.0));
        bubble.setBackground(rounded(0xE636C98B, radiusDp));
        bubble.requestLayout();
    }

    private void updatePanelMetrics() {
        refreshScreenMetrics();
        int maxW = Math.max(dp(220), screenW - dp(12));
        curPanelW = Math.min(dp(panelWidthDp), maxW);
        int gap = expanded ? 0 : dp(6);
        int bubblePx = expanded ? 0 : currentBubbleSizePx();
        int avail = screenH - dp(12) - bubblePx - gap;
        int panelH = Math.min(dp(panelCapDp), avail);
        if (panelH < dp(150)) panelH = Math.max(dp(120), avail);
        curPanelH = Math.max(dp(120), panelH);
        if (panel != null) {
            LinearLayout.LayoutParams lp = (LinearLayout.LayoutParams) panel.getLayoutParams();
            if (lp == null) {
                lp = new LinearLayout.LayoutParams(curPanelW, curPanelH);
            }
            lp.width = curPanelW;
            lp.height = curPanelH;
            lp.topMargin = gap;
            panel.setLayoutParams(lp);
        }
    }

    private void positionExpanded() {
        int margin = dp(6);
        int rootH = curPanelH;
        if (menuLayout == 1) {
            params.x = margin;
        } else if (menuLayout == 2) {
            params.x = Math.max(margin, screenW - curPanelW - margin);
        } else {
            params.x = clamp(params.x, margin, Math.max(margin, screenW - curPanelW - margin));
        }
        params.y = clamp(params.y, margin, Math.max(margin, screenH - rootH - margin));
    }

    private void positionCollapsed() {
        int margin = dp(8);
        int b = currentBubbleSizePx();
        if (menuLayout == 1) {
            params.x = margin;
        } else if (menuLayout == 2) {
            params.x = Math.max(margin, screenW - b - margin);
        } else {
            params.x = clamp(params.x, 0, Math.max(0, screenW - b));
        }
        params.y = clamp(params.y, margin, Math.max(margin, screenH - b - margin));
    }

    private void updateWindow() {
        if (!attached || root == null) return;
        try {
            wm.updateViewLayout(root, params);
        } catch (Exception ignored) {
        }
    }

    private void setOverlayFocusable(boolean focusable, View targetInput) {
        try {
            if (params == null) return;
            if (overlayFocusable != focusable) {
                overlayFocusable = focusable;
                if (focusable) {
                    params.flags &= ~WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE;
                } else {
                    params.flags |= WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE;
                }
                updateWindow();
            }
            final InputMethodManager imm = (InputMethodManager) getSystemService(Context.INPUT_METHOD_SERVICE);
            if (focusable && targetInput != null) {
                final View inp = targetInput;
                inp.post(new Runnable() {
                    @Override
                    public void run() {
                        try {
                            inp.requestFocus();
                            if (imm != null) {
                                imm.showSoftInput(inp, InputMethodManager.SHOW_IMPLICIT);
                            }
                        } catch (Throwable ignored) {
                        }
                    }
                });
            } else if (!focusable) {
                if (imm != null) {
                    View tokenView = targetInput != null ? targetInput : (dayInput != null ? dayInput : root);
                    if (tokenView != null && tokenView.getWindowToken() != null) {
                        imm.hideSoftInputFromWindow(tokenView.getWindowToken(), 0);
                    }
                }
                if (dayInput != null) dayInput.clearFocus();
            }
        } catch (Throwable t) {
            Log.e(TAG, "setOverlayFocusable failed", t);
        }
    }

    private void setExpanded(boolean on) {
        try {
            if (panel == null) return;
            if (on) {
                if (expanded) return;
                refreshScreenMetrics();
                if (menuLayout == 0) {
                    restoreX = params.x;
                    restoreY = params.y;
                    hasRestore = true;
                } else {
                    hasRestore = false;
                }
                expanded = true;
                if (bubble != null) bubble.setVisibility(View.GONE);
                updateBubbleVisual();
                updatePanelMetrics();
                panel.setVisibility(View.VISIBLE);
                positionExpanded();
                if (root != null) root.requestLayout();
                updateWindow();
            } else {
                setOverlayFocusable(false, null);
                boolean wasExpanded = expanded;
                expanded = false;
                panel.setVisibility(View.GONE);
                if (bubble != null) bubble.setVisibility(View.VISIBLE);
                updateBubbleVisual();
                if (menuLayout == 0 && hasRestore) {
                    params.x = (int) restoreX;
                    params.y = (int) restoreY;
                    hasRestore = false;
                }
                if (wasExpanded || root != null) {
                    refreshScreenMetrics();
                    positionCollapsed();
                }
                if (root != null) root.requestLayout();
                updateWindow();
            }
        } catch (Throwable t) {
            Log.e(TAG, "setExpanded failed", t);
        }
    }

    /* ------------------------------ UI build ------------------------------ */

    private TextView makeTextButton(String text, int bgColor, int textColor, float sp) {
        TextView b = new TextView(this);
        b.setText(text);
        b.setTextColor(textColor);
        b.setTextSize(TypedValue.COMPLEX_UNIT_SP, sp);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setGravity(Gravity.CENTER);
        b.setSingleLine(true);
        b.setPadding(dp(10), dp(6), dp(10), dp(6));
        b.setBackground(rounded(bgColor, 9));
        b.setClickable(true);
        b.setFocusable(true);
        return b;
    }

    private void buildUi() {
        applyStyle();
        refreshScreenMetrics();

        root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(menuLayout == 2 ? Gravity.END : Gravity.START);
        root.setBackgroundColor(Color.TRANSPARENT);
        root.setClickable(false);
        root.setOnTouchListener(new View.OnTouchListener() {
            @Override
            public boolean onTouch(View v, MotionEvent ev) {
                if (ev.getAction() == MotionEvent.ACTION_OUTSIDE && overlayFocusable) {
                    setOverlayFocusable(false, null);
                }
                return false;
            }
        });

        bubble = new TextView(this);
        bubble.setTypeface(Typeface.DEFAULT_BOLD);
        bubble.setGravity(Gravity.CENTER);
        bubble.setTextColor(Color.WHITE);
        bubble.setElevation(dp(4));
        root.addView(bubble, new LinearLayout.LayoutParams(dp(bubbleDp), dp(bubbleDp)));
        setupBubbleTouch();

        panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setBackground(roundedStroke(BG_PANEL, CARD_STROKE, 1, 13));
        panel.setPadding(dp(panelPadDp), dp(panelPadDp), dp(panelPadDp), dp(panelPadDp));
        panel.setAlpha(menuOpacity / 100.0f);
        root.addView(panel, new LinearLayout.LayoutParams(dp(panelWidthDp), dp(panelCapDp)));

        panel.addView(buildHeader());

        presetsRow = buildPresetsRow();
        LinearLayout.LayoutParams plp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        plp.topMargin = dp(4);
        plp.bottomMargin = dp(4);
        panel.addView(presetsRow, plp);

        tabScroll = buildTabs();
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        tlp.bottomMargin = dp(4);
        panel.addView(tabScroll, tlp);

        View divider = new View(this);
        divider.setBackgroundColor(CARD_STROKE);
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, Math.max(1, dp(1) / 2));
        dlp.bottomMargin = dp(4);
        panel.addView(divider, dlp);

        contentScroll = new ScrollView(this);
        contentScroll.setFillViewport(false);
        contentScroll.setVerticalScrollBarEnabled(true);
        contentScroll.setScrollbarFadingEnabled(false);
        contentScroll.setSmoothScrollingEnabled(true);
        contentScroll.setOverScrollMode(View.OVER_SCROLL_IF_CONTENT_SCROLLS);
        contentBox = new LinearLayout(this);
        contentBox.setOrientation(LinearLayout.VERTICAL);
        contentScroll.addView(contentBox, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        panel.addView(contentScroll, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));

        switches = new Switch[KEYS.length];
        cards = new LinearLayout[KEYS.length];
        rebuildContent();
        applyHeaderMode();
        updatePanelMetrics();
        updateEngineStatus();
    }

    private LinearLayout buildHeader() {
        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.VERTICAL);

        LinearLayout topRow = new LinearLayout(this);
        topRow.setOrientation(LinearLayout.HORIZONTAL);
        topRow.setGravity(Gravity.CENTER_VERTICAL);

        titleText = new TextView(this);
        titleText.setText("RE-TACCED MOD");
        titleText.setTextColor(TEXT);
        titleText.setTextSize(TypedValue.COMPLEX_UNIT_SP, headerSp);
        titleText.setTypeface(Typeface.DEFAULT_BOLD);
        titleText.setIncludeFontPadding(false);
        titleText.setSingleLine(true);
        topRow.addView(titleText, new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        codexBtn = makeTextButton("Lore", 0xFF21364A, 0xFF93C5FD, btnSp - 0.5f);
        codexBtn.setPadding(dp(8), dp(3), dp(8), dp(3));
        codexBtn.setIncludeFontPadding(false);
        codexBtn.setBackground(rounded(0xFF21364A, 7));
        codexBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                toggleCodexView();
            }
        });
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.rightMargin = dp(4);
        topRow.addView(codexBtn, clp);

        actionBtn = makeTextButton("Settings", BTN_BG, BTN_TEXT, btnSp - 0.5f);
        actionBtn.setPadding(dp(8), dp(3), dp(8), dp(3));
        actionBtn.setIncludeFontPadding(false);
        actionBtn.setBackground(rounded(BTN_BG, 7));
        actionBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                toggleSettingsView();
            }
        });
        LinearLayout.LayoutParams alp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        alp.rightMargin = dp(4);
        topRow.addView(actionBtn, alp);

        TextView closeBtn = makeTextButton("-", CLOSE_BG, BTN_TEXT, btnSp);
        closeBtn.setPadding(dp(10), dp(3), dp(10), dp(3));
        closeBtn.setIncludeFontPadding(false);
        closeBtn.setBackground(rounded(CLOSE_BG, 7));
        closeBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                setExpanded(false);
            }
        });
        topRow.addView(closeBtn, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        header.addView(topRow);

        LinearLayout metaRow = new LinearLayout(this);
        metaRow.setOrientation(LinearLayout.HORIZONTAL);
        metaRow.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        mlp.topMargin = dp(2);

        TextView creditText = new TextView(this);
        creditText.setText("Made by Partypixelparty");
        creditText.setTextColor(ACCENT_TEXT);
        creditText.setTextSize(TypedValue.COMPLEX_UNIT_SP, statusSp);
        creditText.setTypeface(Typeface.DEFAULT_BOLD);
        creditText.setIncludeFontPadding(false);
        creditText.setSingleLine(true);
        metaRow.addView(creditText);

        TextView sep = new TextView(this);
        sep.setText("  •  ");
        sep.setTextColor(SUBTEXT);
        sep.setTextSize(TypedValue.COMPLEX_UNIT_SP, statusSp);
        sep.setIncludeFontPadding(false);
        metaRow.addView(sep);

        statusText = new TextView(this);
        statusText.setText("Waiting...");
        statusText.setTextColor(SUBTEXT);
        statusText.setTextSize(TypedValue.COMPLEX_UNIT_SP, statusSp);
        statusText.setIncludeFontPadding(false);
        statusText.setSingleLine(true);
        metaRow.addView(statusText, new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        header.addView(metaRow, mlp);
        return header;
    }

    private LinearLayout buildPresetsRow() {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);

        presetButtons = new TextView[4];
        presetButtons[0] = makePresetButton("All On", ACCENT_BG, ACCENT_TEXT);
        presetButtons[1] = makePresetButton("All Off", DANGER_BG, DANGER_TEXT);
        presetButtons[2] = makePresetButton("Build", 0xFF203B52, 0xFF93C5FD);
        undoBtn = makePresetButton("Undo", BTN_BG, BTN_TEXT);
        presetButtons[3] = undoBtn;

        presetButtons[0].setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                boolean[] all = new boolean[KEYS.length];
                Arrays.fill(all, true);
                applyPreset(all);
            }
        });
        presetButtons[1].setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                applyPreset(new boolean[KEYS.length]);
            }
        });
        presetButtons[2].setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                boolean[] build = new boolean[KEYS.length];
                int[] onIdx = {0, 2, 3, 4, 6, 13, 14, 17, 19, 20, 22, 23, 24, 26, 32};
                for (int i : onIdx) build[i] = true;
                applyPreset(build);
            }
        });
        undoBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                undoPreset();
            }
        });

        for (int i = 0; i < presetButtons.length; i++) {
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                    0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            if (i < presetButtons.length - 1) lp.rightMargin = dp(4);
            row.addView(presetButtons[i], lp);
        }
        updateUndoButton();
        return row;
    }

    private TextView makePresetButton(String text, int bg, int textColor) {
        TextView b = makeTextButton(text, bg, textColor, btnSp - 0.5f);
        b.setPadding(dp(2), dp(4), dp(2), dp(4));
        b.setIncludeFontPadding(false);
        b.setBackground(rounded(bg, 7));
        return b;
    }

    private HorizontalScrollView buildTabs() {
        tabScroll = new HorizontalScrollView(this);
        tabScroll.setHorizontalScrollBarEnabled(false);
        tabScroll.setOverScrollMode(View.OVER_SCROLL_NEVER);
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        for (int i = 0; i < TAB_NAMES.length; i++) {
            final int group = i;
            TextView chip = makeTextButton(TAB_NAMES[i], CHIP_BG, SUBTEXT, btnSp - 0.5f);
            chip.setPadding(dp(9), dp(3), dp(9), dp(3));
            chip.setIncludeFontPadding(false);
            chip.setBackground(rounded(CHIP_BG, 7));
            chip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    selectGroup(group);
                }
            });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
            if (i < TAB_NAMES.length - 1) lp.rightMargin = dp(4);
            row.addView(chip, lp);
            tabChips[i] = chip;
        }
        tabScroll.addView(row, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        return tabScroll;
    }

    private void setupBubbleTouch() {
        final float[] down = new float[2];
        final int[] startParams = new int[2];
        final boolean[] dragged = new boolean[1];
        bubble.setOnTouchListener(new View.OnTouchListener() {
            @Override
            public boolean onTouch(View v, MotionEvent ev) {
                try {
                    switch (ev.getAction()) {
                        case MotionEvent.ACTION_DOWN:
                            down[0] = ev.getRawX();
                            down[1] = ev.getRawY();
                            startParams[0] = params.x;
                            startParams[1] = params.y;
                            dragged[0] = false;
                            return true;
                        case MotionEvent.ACTION_MOVE:
                            if (expanded) return true;
                            int dx = (int) (ev.getRawX() - down[0]);
                            int dy = (int) (ev.getRawY() - down[1]);
                            if (Math.abs(dx) > 6 || Math.abs(dy) > 6) dragged[0] = true;
                            if (dragged[0]) {
                                int b = currentBubbleSizePx();
                                params.x = clamp(startParams[0] + dx, 0, Math.max(0, screenW - b));
                                params.y = clamp(startParams[1] + dy, 0, Math.max(0, screenH - b));
                                updateWindow();
                            }
                            return true;
                        case MotionEvent.ACTION_UP:
                        case MotionEvent.ACTION_CANCEL:
                            if (!dragged[0] && ev.getAction() == MotionEvent.ACTION_UP) {
                                if (hidden) {
                                    hidden = false;
                                    saveConfig();
                                    setExpanded(true);
                                } else if (expanded) {
                                    setExpanded(false);
                                } else {
                                    setExpanded(true);
                                }
                            }
                            return true;
                        default:
                            return false;
                    }
                } catch (Throwable t) {
                    Log.e(TAG, "bubble touch failed", t);
                    return true;
                }
            }
        });
    }

    private void applyHeaderMode() {
        if (titleText == null) return;
        boolean subMode = currentSettings || currentCodex;
        if (currentCodex) {
            titleText.setText("SITE-09 CODEX");
        } else if (currentSettings) {
            titleText.setText("MENU SETTINGS");
        } else {
            titleText.setText("RE-TACCED MOD");
        }
        if (codexBtn != null) {
            codexBtn.setText(currentCodex ? "Back" : "Lore");
            codexBtn.setBackground(rounded(currentCodex ? ACCENT_BG : 0xFF21364A, 7));
            codexBtn.setTextColor(currentCodex ? ACCENT_TEXT : 0xFF93C5FD);
        }
        actionBtn.setText(currentSettings ? "Done" : "Settings");
        actionBtn.setBackground(rounded(currentSettings ? ACCENT_BG : BTN_BG, 7));
        actionBtn.setTextColor(currentSettings ? ACCENT_TEXT : BTN_TEXT);
        if (presetsRow != null) {
            presetsRow.setVisibility(subMode ? View.GONE : View.VISIBLE);
        }
        if (tabScroll != null) {
            tabScroll.setVisibility(subMode ? View.GONE : View.VISIBLE);
        }
    }

    private void toggleCodexView() {
        try {
            setOverlayFocusable(false, null);
            currentCodex = !currentCodex;
            if (currentCodex) currentSettings = false;
            applyHeaderMode();
            rebuildContent();
        } catch (Throwable t) {
            Log.e(TAG, "toggleCodexView failed", t);
        }
    }

    private void toggleSettingsView() {
        try {
            setOverlayFocusable(false, null);
            currentSettings = !currentSettings;
            if (currentSettings) currentCodex = false;
            applyHeaderMode();
            rebuildContent();
        } catch (Throwable t) {
            Log.e(TAG, "toggleSettingsView failed", t);
        }
    }

    private void selectGroup(int group) {
        try {
            setOverlayFocusable(false, null);
            if (selectedGroup == group && !currentSettings && !currentCodex) return;
            selectedGroup = clamp(group, 0, 4);
            currentSettings = false;
            currentCodex = false;
            applyHeaderMode();
            saveConfig();
            rebuildContent();
        } catch (Throwable t) {
            Log.e(TAG, "selectGroup failed", t);
        }
    }

    private void updateTabStyles() {
        for (int i = 0; i < tabChips.length; i++) {
            if (tabChips[i] == null) continue;
            boolean active = i == selectedGroup;
            tabChips[i].setBackground(rounded(active ? ACCENT_BG : CHIP_BG, 9));
            tabChips[i].setTextColor(active ? ACCENT_TEXT : SUBTEXT);
            tabChips[i].setTypeface(Typeface.DEFAULT, active ? Typeface.BOLD : Typeface.NORMAL);
        }
    }

    /* ------------------------------ content ------------------------------ */

    private void rebuildContent() {
        if (contentBox == null) return;
        try {
            setOverlayFocusable(false, null);
            dayInput = null;
            contentBox.removeAllViews();
            countText = null;
            dmgMultText = null;
            Arrays.fill(switches, null);
            Arrays.fill(cards, null);
            updateTabStyles();
            if (currentCodex) {
                buildCodexContent();
            } else if (currentSettings) {
                buildSettingsContent();
            } else {
                buildFeatureContent();
            }
            contentScroll.scrollTo(0, 0);
        } catch (Throwable t) {
            Log.e(TAG, "rebuildContent failed", t);
        }
    }

    private GradientDrawable cardBackground(boolean active) {
        return roundedStroke(active ? CARD_ACTIVE : CARD,
                active ? CARD_STROKE_ACTIVE : CARD_STROKE, 1, cardRadiusDp);
    }

    private void updateCardStyle(int idx, boolean active) {
        if (idx >= 0 && idx < cards.length && cards[idx] != null) {
            cards[idx].setBackground(cardBackground(active));
        }
    }

    private void buildFeatureContent() {
        if (selectedGroup == G_ALL || selectedGroup == G_SHOP) {
            buildQuickGoldCard();
            buildPlacecountCard();
        }
        if (selectedGroup == G_ALL || selectedGroup == G_WORLD) {
            buildWorldActionsCard();
        }
        for (int idx : DISPLAY_ORDER) {
            if (selectedGroup == G_ALL || GROUPS[idx] == selectedGroup) {
                buildFeatureCard(idx);
                if (idx == 8) {
                    buildDamageMultCard();
                } else if (idx == 1) {
                    buildIntParamCard("Gold Multiplier", "Income factor (1-10000).", goldMult,
                            1, 10000, new int[]{10, 100, 1024, 5000, 10000}, "x", 1);
                } else if (idx == 9) {
                    buildIntParamCard("Player Speed Factor", "Movement speed (1x-10x).", plrSpeed,
                            1, 10, new int[]{2, 3, 5, 8, 10}, "x", 2);
                } else if (idx == 17) {
                    buildIntParamCard("Zombie Speed %", "0% = freeze, 100% = normal, 300% = turbo.", zmbSpeed,
                            0, 300, new int[]{0, 25, 50, 100, 250}, "%", 3);
                } else if (idx == 19) {
                    buildIntParamCard("Wave Size", "Extra zombies per wave (1-100).", waveSize,
                            1, 100, new int[]{1, 5, 20, 50, 100}, "", 4);
                } else if (idx == 30) {
                    buildIntParamCard("Burst Pellets", "Shotgun pellets per shot (1-30).", burstCount,
                            1, 30, new int[]{1, 5, 10, 20, 30}, "", 5);
                }
            }
        }
    }

    private void buildFeatureCard(int idx) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.HORIZONTAL);
        card.setGravity(Gravity.CENTER_VERTICAL);
        card.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH - 2), dp(cardPadV));
        card.setBackground(cardBackground(values[idx]));

        LinearLayout texts = new LinearLayout(this);
        texts.setOrientation(LinearLayout.VERTICAL);
        texts.setLayoutParams(new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        TextView t = new TextView(this);
        t.setText(TITLES[idx]);
        t.setTextColor(TEXT);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        texts.addView(t);

        TextView d = new TextView(this);
        d.setText(DESCS[idx]);
        d.setTextColor(SUBTEXT);
        d.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        d.setLineSpacing(0f, 1.05f);
        d.setVisibility(showDesc ? View.VISIBLE : View.GONE);
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        dlp.topMargin = dp(1);
        texts.addView(d, dlp);
        card.addView(texts);

        final int fidx = idx;
        Switch sw = new Switch(this);
        sw.setShowText(false);
        sw.setChecked(values[idx]);
        sw.setThumbTintList(new ColorStateList(
                new int[][]{new int[]{android.R.attr.state_checked}, new int[]{-android.R.attr.state_checked}},
                new int[]{ACCENT, 0xFF7D8896}));
        sw.setTrackTintList(new ColorStateList(
                new int[][]{new int[]{android.R.attr.state_checked}, new int[]{-android.R.attr.state_checked}},
                new int[]{0xFF1F6B55, 0xFF333D4B}));
        sw.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                try {
                    if (updating) return;
                    values[fidx] = isChecked;
                    updateCardStyle(fidx, isChecked);
                    clearUndo();
                    saveConfig();
                } catch (Throwable t) {
                    Log.e(TAG, "feature toggle failed", t);
                }
            }
        });
        switches[idx] = sw;
        cards[idx] = card;
        card.addView(sw, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(cardGapDp);
        contentBox.addView(card, clp);
    }

    private void buildPlacecountCard() {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH), dp(cardPadV));
        card.setBackground(roundedStroke(CARD, CARD_STROKE, 1, cardRadiusDp));

        LinearLayout top = new LinearLayout(this);
        top.setOrientation(LinearLayout.HORIZONTAL);
        top.setGravity(Gravity.CENTER_VERTICAL);

        LinearLayout texts = new LinearLayout(this);
        texts.setOrientation(LinearLayout.VERTICAL);
        texts.setLayoutParams(new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        TextView t = new TextView(this);
        t.setText("Items per Purchase");
        t.setTextColor(TEXT);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        texts.addView(t);

        TextView d = new TextView(this);
        d.setText("Items added per shop purchase (1-250).");
        d.setTextColor(SUBTEXT);
        d.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        d.setVisibility(showDesc ? View.VISIBLE : View.GONE);
        texts.addView(d);
        top.addView(texts);

        TextView minus = makeTextButton("-", BTN_BG, BTN_TEXT, btnSp);
        minus.setPadding(dp(11), dp(4), dp(11), dp(4));
        minus.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    int step = placecount > 20 ? 10 : 1;
                    placecount = Math.max(1, placecount - step);
                    refreshCount();
                    clearUndo();
                    saveConfig();
                } catch (Throwable t) {
                    Log.e(TAG, "placecount change failed", t);
                }
            }
        });
        top.addView(minus);

        countText = new TextView(this);
        countText.setTextColor(ACCENT);
        countText.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp + 1f);
        countText.setTypeface(Typeface.DEFAULT_BOLD);
        countText.setGravity(Gravity.CENTER);
        countText.setMinWidth(dp(38));
        countText.setPadding(dp(4), 0, dp(4), 0);
        top.addView(countText);

        TextView plus = makeTextButton("+", BTN_BG, BTN_TEXT, btnSp);
        plus.setPadding(dp(11), dp(4), dp(11), dp(4));
        plus.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    int step = placecount >= 20 ? 10 : 1;
                    placecount = Math.min(250, placecount + step);
                    refreshCount();
                    clearUndo();
                    saveConfig();
                } catch (Throwable t) {
                    Log.e(TAG, "placecount change failed", t);
                }
            }
        });
        top.addView(plus);
        card.addView(top);

        LinearLayout quick = new LinearLayout(this);
        quick.setOrientation(LinearLayout.HORIZONTAL);
        quick.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams qlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        qlp.topMargin = dp(6);
        card.addView(quick, qlp);

        TextView qLabel = new TextView(this);
        qLabel.setText("Quick set:");
        qLabel.setTextColor(SUBTEXT);
        qLabel.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        LinearLayout.LayoutParams qllp = new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        quick.addView(qLabel, qllp);

        int[] presets = {10, 25, 99, 250};
        for (int i = 0; i < presets.length; i++) {
            final int pcVal = presets[i];
            TextView chip = makeTextButton(String.valueOf(pcVal), BTN_BG, BTN_TEXT, descSp);
            chip.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
            chip.setPadding(dp(8), dp(3), dp(8), dp(3));
            chip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        placecount = pcVal;
                        refreshCount();
                        clearUndo();
                        saveConfig();
                    } catch (Throwable t) {
                        Log.e(TAG, "placecount preset failed", t);
                    }
                }
            });
            LinearLayout.LayoutParams chlp = new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
            if (i > 0) chlp.leftMargin = dp(4);
            quick.addView(chip, chlp);
        }
        refreshCount();

        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(cardGapDp + 1);
        contentBox.addView(card, clp);
    }

    private void refreshCount() {
        if (countText != null) countText.setText(String.valueOf(placecount));
    }

    private void buildDamageMultCard() {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH), dp(cardPadV));
        card.setBackground(roundedStroke(CARD, CARD_STROKE, 1, cardRadiusDp));

        LinearLayout top = new LinearLayout(this);
        top.setOrientation(LinearLayout.HORIZONTAL);
        top.setGravity(Gravity.CENTER_VERTICAL);

        LinearLayout texts = new LinearLayout(this);
        texts.setOrientation(LinearLayout.VERTICAL);
        texts.setLayoutParams(new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        TextView t = new TextView(this);
        t.setText("Damage Multiplier");
        t.setTextColor(TEXT);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        texts.addView(t);

        TextView d = new TextView(this);
        d.setText("Adjust Extra Damage factor (2x-500x).");
        d.setTextColor(SUBTEXT);
        d.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        d.setVisibility(showDesc ? View.VISIBLE : View.GONE);
        texts.addView(d);
        top.addView(texts);

        TextView minus = makeTextButton("-", BTN_BG, BTN_TEXT, btnSp);
        minus.setPadding(dp(11), dp(4), dp(11), dp(4));
        minus.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    int step = dmgMult > 50 ? 10 : (dmgMult > 10 ? 2 : 1);
                    dmgMult = Math.max(2, dmgMult - step);
                    refreshDmgMult();
                    clearUndo();
                    saveConfig();
                } catch (Throwable t) {
                    Log.e(TAG, "dmgmult change failed", t);
                }
            }
        });
        top.addView(minus);

        dmgMultText = new TextView(this);
        dmgMultText.setTextColor(ACCENT);
        dmgMultText.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp + 1f);
        dmgMultText.setTypeface(Typeface.DEFAULT_BOLD);
        dmgMultText.setGravity(Gravity.CENTER);
        dmgMultText.setMinWidth(dp(44));
        dmgMultText.setPadding(dp(4), 0, dp(4), 0);
        top.addView(dmgMultText);

        TextView plus = makeTextButton("+", BTN_BG, BTN_TEXT, btnSp);
        plus.setPadding(dp(11), dp(4), dp(11), dp(4));
        plus.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    int step = dmgMult >= 50 ? 10 : (dmgMult >= 10 ? 2 : 1);
                    dmgMult = Math.min(500, dmgMult + step);
                    refreshDmgMult();
                    clearUndo();
                    saveConfig();
                } catch (Throwable t) {
                    Log.e(TAG, "dmgmult change failed", t);
                }
            }
        });
        top.addView(plus);
        card.addView(top);

        LinearLayout quick = new LinearLayout(this);
        quick.setOrientation(LinearLayout.HORIZONTAL);
        quick.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams qlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        qlp.topMargin = dp(6);
        card.addView(quick, qlp);

        TextView qLabel = new TextView(this);
        qLabel.setText("Quick:");
        qLabel.setTextColor(SUBTEXT);
        qLabel.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        quick.addView(qLabel, new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        int[] presets = {2, 8, 16, 50, 100};
        for (int i = 0; i < presets.length; i++) {
            final int mv = presets[i];
            TextView chip = makeTextButton(mv + "x", BTN_BG, BTN_TEXT, descSp);
            chip.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
            chip.setPadding(dp(7), dp(3), dp(7), dp(3));
            chip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        dmgMult = mv;
                        refreshDmgMult();
                        clearUndo();
                        saveConfig();
                    } catch (Throwable t) {
                        Log.e(TAG, "dmgmult preset failed", t);
                    }
                }
            });
            LinearLayout.LayoutParams chlp = new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
            if (i > 0) chlp.leftMargin = dp(4);
            quick.addView(chip, chlp);
        }
        refreshDmgMult();

        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(cardGapDp + 1);
        contentBox.addView(card, clp);
    }

    private void refreshDmgMult() {
        if (dmgMultText != null) dmgMultText.setText(dmgMult + "x");
    }

    private int getParamVal(int id) {
        switch (id) {
            case 1: return goldMult;
            case 2: return plrSpeed;
            case 3: return zmbSpeed;
            case 4: return waveSize;
            case 5: return burstCount;
            case 6: return targetDay;
            default: return 1;
        }
    }

    private void setParamVal(int id, int v) {
        switch (id) {
            case 1: goldMult = v; break;
            case 2: plrSpeed = v; break;
            case 3: zmbSpeed = v; break;
            case 4: waveSize = v; break;
            case 5: burstCount = v; break;
            case 6: targetDay = v; return;
            default: return;
        }
        clearUndo();
        saveConfig();
    }

    private void buildIntParamCard(String title, String desc, int initial,
                                   final int minVal, final int maxVal,
                                   int[] presets, final String suffix, final int id) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH), dp(cardPadV));
        card.setBackground(roundedStroke(CARD, CARD_STROKE, 1, cardRadiusDp));

        LinearLayout top = new LinearLayout(this);
        top.setOrientation(LinearLayout.HORIZONTAL);
        top.setGravity(Gravity.CENTER_VERTICAL);

        LinearLayout texts = new LinearLayout(this);
        texts.setOrientation(LinearLayout.VERTICAL);
        texts.setLayoutParams(new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        TextView t = new TextView(this);
        t.setText(title);
        t.setTextColor(TEXT);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        texts.addView(t);
        TextView d = new TextView(this);
        d.setText(desc);
        d.setTextColor(SUBTEXT);
        d.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        d.setVisibility(showDesc ? View.VISIBLE : View.GONE);
        texts.addView(d);
        top.addView(texts);

        final TextView valTv = new TextView(this);
        valTv.setText(initial + suffix);
        valTv.setTextColor(ACCENT);
        valTv.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        valTv.setTypeface(Typeface.DEFAULT_BOLD);
        valTv.setGravity(Gravity.CENTER);
        valTv.setMinWidth(dp(46));
        valTv.setPadding(dp(4), 0, dp(4), 0);

        TextView minus = makeTextButton("-", BTN_BG, BTN_TEXT, btnSp);
        minus.setPadding(dp(10), dp(4), dp(10), dp(4));
        minus.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    int cur = getParamVal(id);
                    int step = (maxVal >= 1000 && cur > 100) ? 100 : (maxVal >= 100 && cur > 20 ? 5 : 1);
                    int nv = clamp(cur - step, minVal, maxVal);
                    setParamVal(id, nv);
                    valTv.setText(nv + suffix);
                } catch (Throwable t) { Log.e(TAG, "param minus failed", t); }
            }
        });
        top.addView(minus);
        top.addView(valTv);

        TextView plus = makeTextButton("+", BTN_BG, BTN_TEXT, btnSp);
        plus.setPadding(dp(10), dp(4), dp(10), dp(4));
        plus.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    int cur = getParamVal(id);
                    int step = (maxVal >= 1000 && cur >= 100) ? 100 : (maxVal >= 100 && cur >= 20 ? 5 : 1);
                    int nv = clamp(cur + step, minVal, maxVal);
                    setParamVal(id, nv);
                    valTv.setText(nv + suffix);
                } catch (Throwable t) { Log.e(TAG, "param plus failed", t); }
            }
        });
        top.addView(plus);
        card.addView(top);

        LinearLayout quick = new LinearLayout(this);
        quick.setOrientation(LinearLayout.HORIZONTAL);
        quick.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams qlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        qlp.topMargin = dp(5);
        card.addView(quick, qlp);
        for (int i = 0; i < presets.length; i++) {
            final int pv = presets[i];
            TextView chip = makeTextButton(pv + suffix, BTN_BG, BTN_TEXT, descSp);
            chip.setPadding(dp(6), dp(3), dp(6), dp(3));
            chip.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        setParamVal(id, pv);
                        valTv.setText(pv + suffix);
                    } catch (Throwable t) { Log.e(TAG, "param preset failed", t); }
                }
            });
            LinearLayout.LayoutParams chlp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            if (i > 0) chlp.leftMargin = dp(4);
            quick.addView(chip, chlp);
        }
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(cardGapDp + 1);
        contentBox.addView(card, clp);
    }

    private void buildQuickGoldCard() {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH), dp(cardPadV));
        card.setBackground(roundedStroke(CARD, CARD_STROKE, 1, cardRadiusDp));

        TextView t = new TextView(this);
        t.setText("Add In-Game Gold");
        t.setTextColor(TEXT);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        card.addView(t);

        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        rlp.topMargin = dp(6);
        card.addView(row, rlp);

        int[] amounts = {1000, 10000, 100000};
        String[] labels = {"+1k", "+10k", "+100k"};
        for (int i = 0; i < amounts.length; i++) {
            final int amt = amounts[i];
            TextView b = makeTextButton(labels[i], ACCENT_BG, ACCENT_TEXT, btnSp);
            b.setPadding(dp(6), dp(6), dp(6), dp(6));
            b.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        ModApp.nativeAddGold(amt);
                        Toast.makeText(ModOverlayService.this, "+" + amt + " gold queued", Toast.LENGTH_SHORT).show();
                    } catch (Throwable th) { Log.e(TAG, "addGold failed", th); }
                }
            });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            if (i > 0) lp.leftMargin = dp(5);
            row.addView(b, lp);
        }
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(cardGapDp + 1);
        contentBox.addView(card, clp);
    }

    private void buildWorldActionsCard() {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH), dp(cardPadV));
        card.setBackground(roundedStroke(CARD, CARD_STROKE, 1, cardRadiusDp));

        TextView t = new TextView(this);
        t.setText("Quick World Actions");
        t.setTextColor(TEXT);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        card.addView(t);

        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        rlp.topMargin = dp(6);
        card.addView(row, rlp);

        TextView skip = makeTextButton("Skip Day / Win", 0xFF203B52, 0xFF93C5FD, btnSp);
        skip.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    ModApp.nativeSkipDay();
                    Toast.makeText(ModOverlayService.this, "Skipping day...", Toast.LENGTH_SHORT).show();
                } catch (Throwable th) { Log.e(TAG, "skipDay failed", th); }
            }
        });
        LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        row.addView(skip, slp);

        TextView nuke = makeTextButton("Nuke Zombies", DANGER_BG, DANGER_TEXT, btnSp);
        nuke.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    ModApp.nativeNukeZombies();
                    Toast.makeText(ModOverlayService.this, "Nuking all zombies!", Toast.LENGTH_SHORT).show();
                } catch (Throwable th) { Log.e(TAG, "nuke failed", th); }
            }
        });
        LinearLayout.LayoutParams nlp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        nlp.leftMargin = dp(5);
        row.addView(nuke, nlp);

        LinearLayout dayRow = new LinearLayout(this);
        dayRow.setOrientation(LinearLayout.HORIZONTAL);
        dayRow.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        dlp.topMargin = dp(6);
        card.addView(dayRow, dlp);

        TextView dl = new TextView(this);
        dl.setText("Set Day:");
        dl.setTextColor(SUBTEXT);
        dl.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        dayRow.addView(dl, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        final EditText input = new EditText(this);
        input.setHint("1-9999");
        input.setText(String.valueOf(targetDay));
        input.setTextColor(TEXT);
        input.setHintTextColor(SUBTEXT);
        input.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp - 1f);
        input.setSingleLine(true);
        input.setGravity(Gravity.CENTER);
        input.setInputType(InputType.TYPE_CLASS_NUMBER);
        input.setImeOptions(EditorInfo.IME_ACTION_GO);
        input.setFilters(new InputFilter[]{new InputFilter.LengthFilter(4)});
        input.setPadding(dp(8), dp(4), dp(8), dp(4));
        input.setBackground(roundedStroke(BG_PANEL, CARD_STROKE, 1, 7));
        input.setOnTouchListener(new View.OnTouchListener() {
            @Override
            public boolean onTouch(View v, MotionEvent ev) {
                if (ev.getAction() == MotionEvent.ACTION_UP) {
                    setOverlayFocusable(true, input);
                }
                return false;
            }
        });
        input.setOnEditorActionListener(new TextView.OnEditorActionListener() {
            @Override
            public boolean onEditorAction(TextView v, int actionId, KeyEvent event) {
                if (actionId == EditorInfo.IME_ACTION_GO || actionId == EditorInfo.IME_ACTION_DONE
                        || (event != null && event.getKeyCode() == KeyEvent.KEYCODE_ENTER
                        && event.getAction() == KeyEvent.ACTION_DOWN)) {
                    submitCustomDay(input);
                    return true;
                }
                return false;
            }
        });
        dayInput = input;
        LinearLayout.LayoutParams ilp = new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        ilp.leftMargin = dp(6);
        dayRow.addView(input, ilp);

        TextView setBtn = makeTextButton("Set", ACCENT_BG, ACCENT_TEXT, btnSp);
        setBtn.setPadding(dp(12), dp(5), dp(12), dp(5));
        setBtn.setBackground(rounded(ACCENT_BG, 7));
        setBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                submitCustomDay(input);
            }
        });
        LinearLayout.LayoutParams sblp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        sblp.leftMargin = dp(5);
        dayRow.addView(setBtn, sblp);

        LinearLayout chipRow = new LinearLayout(this);
        chipRow.setOrientation(LinearLayout.HORIZONTAL);
        chipRow.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams crlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        crlp.topMargin = dp(4);
        card.addView(chipRow, crlp);

        int[] days = {1, 5, 10, 25, 50};
        for (int i = 0; i < days.length; i++) {
            final int dy = days[i];
            TextView db = makeTextButton(String.valueOf(dy), BTN_BG, BTN_TEXT, descSp);
            db.setPadding(dp(5), dp(3), dp(5), dp(3));
            db.setBackground(rounded(BTN_BG, 6));
            db.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        setOverlayFocusable(false, input);
                        targetDay = dy;
                        input.setText(String.valueOf(dy));
                        ModApp.nativeSetDay(dy);
                        Toast.makeText(ModOverlayService.this, "Day set to " + dy, Toast.LENGTH_SHORT).show();
                    } catch (Throwable th) { Log.e(TAG, "setDay failed", th); }
                }
            });
            LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            if (i > 0) blp.leftMargin = dp(4);
            chipRow.addView(db, blp);
        }

        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(cardGapDp + 1);
        contentBox.addView(card, clp);
    }

    private void submitCustomDay(EditText input) {
        try {
            String raw = input != null ? input.getText().toString().trim() : "";
            int dy = parseInt(raw, -1);
            setOverlayFocusable(false, input);
            if (dy < 1 || dy > 9999) {
                Toast.makeText(ModOverlayService.this, "Enter a day (1-9999)", Toast.LENGTH_SHORT).show();
                return;
            }
            targetDay = dy;
            if (input != null) input.setText(String.valueOf(dy));
            ModApp.nativeSetDay(dy);
            Toast.makeText(ModOverlayService.this, "Day set to " + dy, Toast.LENGTH_SHORT).show();
        } catch (Throwable th) {
            Log.e(TAG, "submitCustomDay failed", th);
        }
    }

    /* ------------------------------ settings ------------------------------ */

    private void buildSettingsContent() {
        addSectionLabel("MENU SIZE");
        LinearLayout sizeRow = new LinearLayout(this);
        sizeRow.setOrientation(LinearLayout.HORIZONTAL);
        for (int i = 0; i < SIZE_NAMES.length; i++) {
            final int sz = i;
            TextView chip = makeChoiceChip(SIZE_NAMES[i], menuSize == i,
                    new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            selectMenuSize(sz);
                        }
                    });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                    0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            if (i > 0) lp.leftMargin = dp(5);
            sizeRow.addView(chip, lp);
        }
        contentBox.addView(sizeRow, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        addCaption("Scales the panel, text, spacing and MOD bubble.");

        addSectionLabel("MENU LAYOUT");
        LinearLayout layoutRow = new LinearLayout(this);
        layoutRow.setOrientation(LinearLayout.HORIZONTAL);
        for (int i = 0; i < LAYOUT_NAMES.length; i++) {
            final int lo = i;
            TextView chip = makeChoiceChip(LAYOUT_NAMES[i], menuLayout == i,
                    new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            selectMenuLayout(lo);
                        }
                    });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                    0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            if (i > 0) lp.leftMargin = dp(5);
            layoutRow.addView(chip, lp);
        }
        contentBox.addView(layoutRow, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        addCaption("Floating opens next to the MOD bubble. Left or Right docks the panel to the screen edge.");

        addSectionLabel("OVERLAY OPACITY");
        LinearLayout opRow = new LinearLayout(this);
        opRow.setOrientation(LinearLayout.HORIZONTAL);
        for (int i = 0; i < OPACITY_PRESETS.length; i++) {
            final int op = OPACITY_PRESETS[i];
            TextView chip = makeChoiceChip(op + "%", menuOpacity == op,
                    new View.OnClickListener() {
                        @Override
                        public void onClick(View v) {
                            menuOpacity = op;
                            saveConfig();
                            updateBubbleVisual();
                            rebuildContent();
                        }
                    });
            chip.setPadding(dp(4), dp(8), dp(4), dp(8));
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            if (i > 0) lp.leftMargin = dp(4);
            opRow.addView(chip, lp);
        }
        contentBox.addView(opRow, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        addCaption("Adjusts transparency of the floating menu and bubble.");

        addSectionLabel("DISPLAY");
        LinearLayout descCard = new LinearLayout(this);
        descCard.setOrientation(LinearLayout.HORIZONTAL);
        descCard.setGravity(Gravity.CENTER_VERTICAL);
        descCard.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH - 2), dp(cardPadV));
        descCard.setBackground(cardBackground(false));

        LinearLayout descTexts = new LinearLayout(this);
        descTexts.setOrientation(LinearLayout.VERTICAL);
        descTexts.setLayoutParams(new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        TextView dt = new TextView(this);
        dt.setText("Show Descriptions");
        dt.setTextColor(TEXT);
        dt.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        dt.setTypeface(Typeface.DEFAULT_BOLD);
        descTexts.addView(dt);
        TextView dd = new TextView(this);
        dd.setText("Show a short explanation under each feature. Turn off for a compact list.");
        dd.setTextColor(SUBTEXT);
        dd.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        descTexts.addView(dd);
        descCard.addView(descTexts);

        Switch descSwitch = new Switch(this);
        descSwitch.setShowText(false);
        descSwitch.setChecked(showDesc);
        descSwitch.setThumbTintList(new ColorStateList(
                new int[][]{new int[]{android.R.attr.state_checked}, new int[]{-android.R.attr.state_checked}},
                new int[]{ACCENT, 0xFF7D8896}));
        descSwitch.setTrackTintList(new ColorStateList(
                new int[][]{new int[]{android.R.attr.state_checked}, new int[]{-android.R.attr.state_checked}},
                new int[]{0xFF1F6B55, 0xFF333D4B}));
        descSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                try {
                    showDesc = isChecked;
                    saveConfig();
                } catch (Throwable t) {
                    Log.e(TAG, "description toggle failed", t);
                }
            }
        });
        descCard.addView(descSwitch);
        LinearLayout.LayoutParams dclp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        dclp.bottomMargin = dp(cardGapDp);
        contentBox.addView(descCard, dclp);

        LinearLayout hideCard = new LinearLayout(this);
        hideCard.setOrientation(LinearLayout.HORIZONTAL);
        hideCard.setGravity(Gravity.CENTER_VERTICAL);
        hideCard.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH), dp(cardPadV));
        hideCard.setBackground(cardBackground(false));

        LinearLayout hideTexts = new LinearLayout(this);
        hideTexts.setOrientation(LinearLayout.VERTICAL);
        hideTexts.setLayoutParams(new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        TextView ht = new TextView(this);
        ht.setText("Hide MOD Bubble");
        ht.setTextColor(TEXT);
        ht.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        ht.setTypeface(Typeface.DEFAULT_BOLD);
        hideTexts.addView(ht);
        TextView hd = new TextView(this);
        hd.setText("Shrinks the bubble to a tiny dot. Tap the dot to bring the menu back.");
        hd.setTextColor(SUBTEXT);
        hd.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        hideTexts.addView(hd);
        hideCard.addView(hideTexts);

        TextView hideBtn = makeTextButton("Hide", DANGER_BG, DANGER_TEXT, btnSp);
        hideBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                hideBubble();
            }
        });
        hideCard.addView(hideBtn);
        LinearLayout.LayoutParams hclp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        hclp.bottomMargin = dp(cardGapDp);
        contentBox.addView(hideCard, hclp);

        LinearLayout introCard = new LinearLayout(this);
        introCard.setOrientation(LinearLayout.HORIZONTAL);
        introCard.setGravity(Gravity.CENTER_VERTICAL);
        introCard.setPadding(dp(cardPadH), dp(cardPadV), dp(cardPadH - 2), dp(cardPadV));
        introCard.setBackground(cardBackground(introEnabled));

        LinearLayout introTexts = new LinearLayout(this);
        introTexts.setOrientation(LinearLayout.VERTICAL);
        introTexts.setLayoutParams(new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        TextView it = new TextView(this);
        it.setText("Cinematic Intro on Launch");
        it.setTextColor(TEXT);
        it.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        it.setTypeface(Typeface.DEFAULT_BOLD);
        introTexts.addView(it);
        TextView id = new TextView(this);
        id.setText("Play the TAC pixel-art Re-TAC intro with sound when starting the game (tap to skip).");
        id.setTextColor(SUBTEXT);
        id.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        introTexts.addView(id);
        introCard.addView(introTexts);

        Switch introSwitch = new Switch(this);
        introSwitch.setShowText(false);
        introSwitch.setChecked(introEnabled);
        introSwitch.setThumbTintList(new ColorStateList(
                new int[][]{new int[]{android.R.attr.state_checked}, new int[]{-android.R.attr.state_checked}},
                new int[]{ACCENT, 0xFF7D8896}));
        introSwitch.setTrackTintList(new ColorStateList(
                new int[][]{new int[]{android.R.attr.state_checked}, new int[]{-android.R.attr.state_checked}},
                new int[]{0xFF1F6B55, 0xFF333D4B}));
        introSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                try {
                    introEnabled = isChecked;
                    introCard.setBackground(cardBackground(isChecked));
                    saveConfig();
                } catch (Throwable t) {
                    Log.e(TAG, "intro toggle failed", t);
                }
            }
        });
        introCard.addView(introSwitch);
        LinearLayout.LayoutParams iclp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        iclp.bottomMargin = dp(cardGapDp);
        contentBox.addView(introCard, iclp);

        TextView replayBtn = makeTextButton("Replay Re-TAC Intro", ACCENT_BG, ACCENT_TEXT, btnSp);
        replayBtn.setPadding(dp(10), dp(9), dp(10), dp(9));
        replayBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                replayCinematicIntro();
            }
        });
        LinearLayout.LayoutParams rplp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        rplp.topMargin = dp(4);
        contentBox.addView(replayBtn, rplp);

        TextView resetBtn = makeTextButton("Reset Menu Settings", BTN_BG, BTN_TEXT, btnSp);
        resetBtn.setPadding(dp(10), dp(9), dp(10), dp(9));
        resetBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                resetMenuSettings();
            }
        });
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        rlp.topMargin = dp(12);
        contentBox.addView(resetBtn, rlp);

        TextView footer = new TextView(this);
        footer.setText("Made by Partypixelparty\nSettings are saved automatically (250 ms poll).");
        footer.setTextColor(SUBTEXT);
        footer.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        footer.setGravity(Gravity.CENTER);
        footer.setLineSpacing(0f, 1.15f);
        LinearLayout.LayoutParams flp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        flp.topMargin = dp(14);
        flp.bottomMargin = dp(6);
        contentBox.addView(footer, flp);
    }

    private void replayCinematicIntro() {
        try {
            setExpanded(false);
            Intent i = new Intent(this, ReTaccedIntroActivity.class);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            i.putExtra(ReTaccedIntroActivity.EXTRA_REPLAY_ONLY, true);
            startActivity(i);
        } catch (Throwable t) {
            Log.e(TAG, "replayCinematicIntro failed", t);
            Toast.makeText(this, "Could not launch intro preview", Toast.LENGTH_SHORT).show();
        }
    }

    private void addCodexCard(String badge, String heading, String body, int accentColor) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(cardPadH), dp(cardPadV + 2), dp(cardPadH), dp(cardPadV + 2));
        card.setBackground(roundedStroke(CARD, CARD_STROKE, 1, cardRadiusDp));

        TextView b = new TextView(this);
        b.setText(badge);
        b.setTextColor(accentColor);
        b.setTextSize(TypedValue.COMPLEX_UNIT_SP, Math.max(8.5f, descSp - 0.5f));
        b.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        card.addView(b);

        TextView h = new TextView(this);
        h.setText(heading);
        h.setTextColor(TEXT);
        h.setTextSize(TypedValue.COMPLEX_UNIT_SP, titleSp);
        h.setTypeface(Typeface.DEFAULT_BOLD);
        LinearLayout.LayoutParams hlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        hlp.topMargin = dp(2);
        card.addView(h, hlp);

        TextView t = new TextView(this);
        t.setText(body);
        t.setTextColor(SUBTEXT);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        t.setLineSpacing(0f, 1.15f);
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        tlp.topMargin = dp(4);
        card.addView(t, tlp);

        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(cardGapDp + 2);
        contentBox.addView(card, clp);
    }

    private void buildCodexContent() {
        addSectionLabel("ORPHANAGE SUB-LEVEL // VAULT SITE-09 ARCHIVE");

        addCodexCard(
                "FILE 01 // ANOMALY-00 (ORIGIN: UNKNOWN)",
                "The Locked Orphanage Basement",
                "Neither the pathogen nor the power behind Dr. Reedham's prototypes came from Earth. Years before Day 1, a blackened, whistling meteorite—designated Anomaly-00—fell north of Sector-07. Reedham sealed it beneath the old St. Jude Orphanage (Vault Site-09). When its containment glass cracked, dormant off-world spores triggered the outbreak; meanwhile, its unstable violet-cyan charge powered Reedham's cloning lab and his 10 TAC Vault weapons.",
                0xFFC084FC
        );

        addCodexCard(
                "FILE 02 // CONVOY RE-TACCED & DROP-PODS",
                "10 Biometric Drop-Pods (Day 5–16)",
                "During Week 1, Convoy RE-TACCED tried to evacuate the 10 pods down Highway 9—until a live shard ruptured inside Commander Vance's truck, fusing him into the Overlord Dreadnought. Each day, Site-09's relay decrypts another pod:\n"
                        + "• Pod #01–03 (D5–D7): Riot-X12, Wraith-44, Spectre-9K\n"
                        + "• Pod #05/#06/#08 (D8–D9): Phantom-VSS, MK-9 Viper, Nova-12\n"
                        + "• Pod #04 (D10): Helios-50 Railgun — Anomaly-00 tungsten capacitor rifle\n"
                        + "• Pod #09 (D11): Vulcan-7 SAW — Site-09 blast-door LMG\n"
                        + "• Pod #10 (D12): Hyperion-X Pulse — raw off-world crystal pulse repeater\n"
                        + "• Pod #07 (D16): Titan-108 AMR — anti-Overlord cannon",
                0xFF60E5FF
        );

        addCodexCard(
                "FILE 03 // FIELD ARSENAL",
                "95 Hand-Crafted Weapons, Melee, Suits & Gear",
                "• VAULT SITE-09: 10 TAC prototypes, Obsidian Resonance Blade, Powered Exo Frame, Bastion EOD, Hawkeye Recon Drone & Heavy Auto-Mortar.\n"
                        + "• REAL-WORLD FIREARMS: Colt Python, Beretta M9A3, USP .45, Skorpion, MP7A1, UMP-45, PPSh-41, SKS, Lee-Enfield, Winchester 1894, G36C, FN FAL, FAMAS F1, AS VAL, M14 EBR, SPAS-12, Ithaca 37, Winchester 1887, Saiga-12K, RPD, MG3, SVD Dragunov, CheyTac M200 & M202 FLASH.\n"
                        + "• MELEE, SUITS & TOOLS: 20 hand-pixelled melee blades/tools, 12 real-world & tactical suits (Firefighter, Ghillie, Paramedic, GIGN, Altyn, EOD-9), 14 field tools & K9 Rex.",
                0xFFF0B050
        );

        addCodexCard(
                "FILE 04 // THREAT ASSESSMENT",
                "11 Outbreak Infected & Overlord Dreadnought",
                "As quarantine collapses, 11 distinct infected archetypes push the barricade: Highway Walker, Infected Paramedic (bile spitter), Quarantine Sprinter, Outbreak Biker, Foundry Fireman, Feral K9 Hound, SWAT Breacher, Perimeter Trooper, Riot Shield Officer, CBRN Spitter, and past Day 10—Commander Vance as the Overlord Dreadnought (1050 HP, $350 bounty).",
                DANGER_TEXT
        );

        TextView replayBtn = makeTextButton("Replay Re-TAC Cinematic Intro", ACCENT_BG, ACCENT_TEXT, btnSp);
        replayBtn.setPadding(dp(10), dp(9), dp(10), dp(9));
        replayBtn.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                replayCinematicIntro();
            }
        });
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        rlp.topMargin = dp(4);
        rlp.bottomMargin = dp(8);
        contentBox.addView(replayBtn, rlp);
    }

    private void addSectionLabel(String label) {
        TextView tv = new TextView(this);
        tv.setText(label);
        tv.setTextColor(SUBTEXT);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        tv.setTypeface(Typeface.DEFAULT_BOLD);
        tv.setLetterSpacing(0.08f);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(10);
        lp.bottomMargin = dp(6);
        contentBox.addView(tv, lp);
    }

    private void addCaption(String text) {
        TextView tv = new TextView(this);
        tv.setText(text);
        tv.setTextColor(SUBTEXT);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, descSp);
        tv.setLineSpacing(0f, 1.05f);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(5);
        lp.bottomMargin = dp(2);
        contentBox.addView(tv, lp);
    }

    private TextView makeChoiceChip(String label, boolean selected, View.OnClickListener click) {
        TextView chip = makeTextButton(label, selected ? ACCENT_BG : CHIP_BG,
                selected ? ACCENT_TEXT : BTN_TEXT, btnSp);
        chip.setPadding(dp(6), dp(8), dp(6), dp(8));
        chip.setBackground(rounded(selected ? ACCENT_BG : CHIP_BG, 9));
        chip.setOnClickListener(click);
        return chip;
    }

    private void selectMenuSize(int size) {
        try {
            if (menuSize == size) return;
            menuSize = size;
            saveConfig();
            hasRestore = false;
            rebuildUiKeepState();
        } catch (Throwable t) {
            Log.e(TAG, "selectMenuSize failed", t);
        }
    }

    private void selectMenuLayout(int layout) {
        try {
            if (menuLayout == layout) return;
            menuLayout = layout;
            saveConfig();
            hasRestore = false;
            rebuildUiKeepState();
        } catch (Throwable t) {
            Log.e(TAG, "selectMenuLayout failed", t);
        }
    }

    private void hideBubble() {
        try {
            hidden = true;
            currentSettings = false;
            currentCodex = false;
            applyHeaderMode();
            rebuildContent();
            saveConfig();
            setExpanded(false);
        } catch (Throwable t) {
            Log.e(TAG, "hideBubble failed", t);
        }
    }

    private void resetMenuSettings() {
        try {
            menuSize = 1;
            menuLayout = 0;
            menuOpacity = 100;
            showDesc = true;
            introEnabled = true;
            selectedGroup = G_COMBAT;
            currentCodex = false;
            hidden = false;
            hasRestore = false;
            saveConfig();
            rebuildUiKeepState();
        } catch (Throwable t) {
            Log.e(TAG, "resetMenuSettings failed", t);
        }
    }

    private void rebuildUiKeepState() {
        try {
            boolean wasAttached = attached;
            boolean wasExpanded = expanded;
            if (wasAttached) {
                detachRoot();
            }
            buildUi();
            if (ModApp.isGameInForeground()) {
                attachRoot(wasExpanded);
                if (attached) startStatusTick();
            }
        } catch (Throwable t) {
            Log.e(TAG, "rebuildUiKeepState failed", t);
        }
    }

    /* ------------------------------ presets ------------------------------ */

    private void applyPreset(boolean[] newVals) {
        try {
            if (newVals == null || newVals.length < values.length) return;
            undoValues = values.clone();
            undoPlace = placecount;
            undoAvailable = true;
            updating = true;
            try {
                for (int i = 0; i < values.length; i++) {
                    values[i] = newVals[i];
                    if (switches[i] != null) switches[i].setChecked(newVals[i]);
                }
            } finally {
                updating = false;
            }
            for (int i = 0; i < cards.length; i++) {
                if (cards[i] != null) updateCardStyle(i, values[i]);
            }
            saveConfig();
            updateUndoButton();
        } catch (Throwable t) {
            Log.e(TAG, "applyPreset failed", t);
        }
    }

    private void undoPreset() {
        try {
            if (!undoAvailable || undoValues == null) return;
            boolean[] vals = undoValues;
            int oldPlace = undoPlace;
            undoAvailable = false;
            undoValues = null;
            updating = true;
            try {
                for (int i = 0; i < values.length; i++) {
                    values[i] = vals[i];
                    if (switches[i] != null) switches[i].setChecked(vals[i]);
                }
            } finally {
                updating = false;
            }
            for (int i = 0; i < cards.length; i++) {
                if (cards[i] != null) updateCardStyle(i, values[i]);
            }
            placecount = oldPlace;
            refreshCount();
            saveConfig();
            updateUndoButton();
        } catch (Throwable t) {
            Log.e(TAG, "undoPreset failed", t);
        }
    }

    private void clearUndo() {
        if (!undoAvailable) return;
        undoAvailable = false;
        undoValues = null;
        updateUndoButton();
    }

    private void updateUndoButton() {
        if (undoBtn == null) return;
        undoBtn.setAlpha(undoAvailable ? 1f : 0.38f);
    }

    /* ------------------------------ engine status ------------------------------ */

    private void updateEngineStatus() {
        if (statusText == null) return;
        int st;
        int cnt = 0;
        try {
            st = ModApp.nativeStatus();
            if (st == 1) cnt = ModApp.nativePatchCount();
        } catch (Throwable t) {
            st = -2;
        }
        if (st == 1) {
            statusText.setText("Active " + cnt + "/" + TOTAL_PATCHES);
            statusText.setTextColor(ACCENT);
        } else if (st == 2) {
            statusText.setText("Check failed");
            statusText.setTextColor(WARN);
        } else if (st == -2) {
            statusText.setText("No native lib");
            statusText.setTextColor(WARN);
        } else {
            statusText.setText("Waiting...");
            statusText.setTextColor(SUBTEXT);
        }
    }

    /* ------------------------------ lifecycle ------------------------------ */

    private void startStatusTick() {
        if (destroyed || !attached) return;
        statusRunning = true;
        handler.removeCallbacks(statusTick);
        handler.postDelayed(statusTick, 250);
    }

    private void stopStatusTick() {
        statusRunning = false;
        handler.removeCallbacks(statusTick);
    }

    private void attachRoot(boolean open) {
        try {
            if (destroyed || attached || wm == null || root == null) return;
            if (Build.VERSION.SDK_INT >= 23 && !Settings.canDrawOverlays(this)) {
                Log.w(TAG, "overlay permission revoked; stopping service");
                stopSelf();
                return;
            }
            panel.setVisibility(View.GONE);
            expanded = false;
            hasRestore = false;
            updateBubbleVisual();
            refreshScreenMetrics();
            positionCollapsed();
            try {
                wm.addView(root, params);
                attached = true;
                if (open) {
                    setExpanded(true);
                }
            } catch (Exception e) {
                attached = false;
                Log.e(TAG, "overlay addView failed", e);
            }
        } catch (Throwable t) {
            Log.e(TAG, "attachRoot failed", t);
        }
    }

    private void detachRoot() {
        stopStatusTick();
        try {
            setOverlayFocusable(false, null);
        } catch (Throwable ignored) {
        }
        expanded = false;
        if (panel != null) {
            try {
                panel.setVisibility(View.GONE);
            } catch (Throwable ignored) {
            }
        }
        if (attached && wm != null && root != null) {
            try {
                wm.removeViewImmediate(root);
            } catch (Throwable e1) {
                try {
                    wm.removeView(root);
                } catch (Throwable ignored) {
                }
            }
        }
        attached = false;
    }

    private void handleGameForeground() {
        if (destroyed || !ModApp.isGameInForeground() || !ModApp.isOverlayEnabled()) return;
        if (Build.VERSION.SDK_INT >= 23 && !Settings.canDrawOverlays(this)) {
            detachRoot();
            stopSelf();
            return;
        }
        if (root == null) buildUi();
        if (!attached) attachRoot(false);
        if (attached) startStatusTick();
    }

    private void handleGameBackground() {
        detachRoot();
    }

    private void handleGameClosed() {
        ModApp.setOverlayEnabled(false);
        detachRoot();
        stopSelf();
    }

    @Override
    public void onCreate() {
        super.onCreate();
        try {
            ModApp.initLifecycle(this);
            if (Build.VERSION.SDK_INT >= 23 && !Settings.canDrawOverlays(this)) {
                Log.w(TAG, "overlay permission missing; service stops");
                stopSelf();
                return;
            }
            loadConfig();
            wm = (WindowManager) getSystemService(Context.WINDOW_SERVICE);
            int type = Build.VERSION.SDK_INT >= 26
                    ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
                    : WindowManager.LayoutParams.TYPE_PHONE;
            params = new WindowManager.LayoutParams(
                    WindowManager.LayoutParams.WRAP_CONTENT,
                    WindowManager.LayoutParams.WRAP_CONTENT,
                    type,
                    WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                            | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL
                            | WindowManager.LayoutParams.FLAG_WATCH_OUTSIDE_TOUCH,
                    android.graphics.PixelFormat.TRANSLUCENT);
            params.gravity = Gravity.TOP | Gravity.START;
            params.x = dp(12);
            params.y = getResources().getDisplayMetrics().heightPixels / 4;

            buildUi();
            ModApp.setLifecycleListener(lifecycleListener);
            if (ModApp.isGameInForeground() && ModApp.isOverlayEnabled()) {
                handleGameForeground();
            }
        } catch (Throwable t) {
            Log.e(TAG, "overlay service init failed", t);
            try {
                stopSelf();
            } catch (Throwable ignored) {
            }
        }
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        try {
            if (!attached || root == null) return;
            refreshScreenMetrics();
            updateBubbleVisual();
            if (expanded) {
                updatePanelMetrics();
                positionExpanded();
            } else {
                positionCollapsed();
            }
            root.requestLayout();
            updateWindow();
        } catch (Throwable t) {
            Log.e(TAG, "config change failed", t);
        }
    }

    @Override
    public void onTrimMemory(int level) {
        super.onTrimMemory(level);
        if (level >= TRIM_MEMORY_UI_HIDDEN && !ModApp.isGameInForeground()) {
            detachRoot();
        }
    }

    @Override
    public void onTaskRemoved(Intent rootIntent) {
        ModApp.setOverlayEnabled(false);
        detachRoot();
        stopSelf();
        super.onTaskRemoved(rootIntent);
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (!ModApp.isOverlayEnabled()) {
            detachRoot();
            stopSelf();
            return START_NOT_STICKY;
        }
        if (ModApp.isGameInForeground()) {
            handleGameForeground();
        } else {
            detachRoot();
        }
        return START_NOT_STICKY;
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public void onDestroy() {
        destroyed = true;
        ModApp.clearLifecycleListener(lifecycleListener);
        handler.removeCallbacksAndMessages(null);
        detachRoot();
        root = null;
        panel = null;
        bubble = null;
        super.onDestroy();
    }
}

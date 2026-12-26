package com.mod.tac;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

/**
 * Only launcher activity (single icon, original game icon and name).
 * Asks for the overlay permission first, then starts UnityPlayerActivity.
 */
public class ModMenuActivity extends Activity {
    private static final String UNITY_ACTIVITY = "com.unity3d.player.UnityPlayerActivity";
    private static final int REQ_OVERLAY = 1001;

    private boolean started = false;
    private boolean autoRequested = false;
    private TextView status;

    private int dp(int v) {
        return (int) (v * getResources().getDisplayMetrics().density + 0.5f);
    }

    private GradientDrawable rounded(int color, int radiusDp) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radiusDp));
        return g;
    }

    private boolean hasOverlayPermission() {
        return Build.VERSION.SDK_INT < 23 || Settings.canDrawOverlays(this);
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        ModApp.initLifecycle(this);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setBackgroundColor(0xFF0F1216);
        root.setPadding(dp(26), dp(26), dp(26), dp(26));

        TextView title = new TextView(this);
        title.setText("They Are Coming");
        title.setTextColor(0xFFF1F4F8);
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 28);
        title.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        title.setGravity(Gravity.CENTER);
        root.addView(title);

        TextView sub = new TextView(this);
        sub.setText("Re-TACCED Mod Menu");
        sub.setTextColor(0xFF36C98B);
        sub.setTextSize(TypedValue.COMPLEX_UNIT_SP, 18);
        sub.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        sub.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        slp.topMargin = dp(4);
        slp.bottomMargin = dp(18);
        root.addView(sub, slp);

        status = new TextView(this);
        status.setText("To show the floating MOD menu over the game, allow \"Display over other apps\". The Android settings page opens on first launch.");
        status.setTextColor(0xFF9AA6B2);
        status.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15);
        status.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams stlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        stlp.bottomMargin = dp(24);
        root.addView(status, stlp);

        Button allow = new Button(this);
        allow.setText("Allow overlay");
        allow.setTextColor(Color.WHITE);
        allow.setAllCaps(false);
        allow.setTextSize(TypedValue.COMPLEX_UNIT_SP, 17);
        allow.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        allow.setPadding(dp(18), dp(14), dp(18), dp(14));
        allow.setBackground(rounded(0xFF36C98B, 12));
        allow.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                requestOverlay();
            }
        });
        root.addView(allow, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        Button skip = new Button(this);
        skip.setText("Play without mod");
        skip.setTextColor(0xFFB8C2CC);
        skip.setAllCaps(false);
        skip.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14);
        skip.setBackground(rounded(0xFF2C333D, 12));
        LinearLayout.LayoutParams sklp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        sklp.topMargin = dp(12);
        root.addView(skip, sklp);
        skip.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                enterGame(false);
            }
        });

        TextView hint = new TextView(this);
        hint.setText("You can change this permission anytime in Android Settings under \"Display over other apps\".");
        hint.setTextColor(0xFF7D8894);
        hint.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
        hint.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams hlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        hlp.topMargin = dp(22);
        root.addView(hint, hlp);

        setContentView(root);
    }

    private void updatePermissionUi() {
        boolean ok = hasOverlayPermission();
        if (status != null) {
            status.setText(ok
                    ? "Permission granted. The floating MOD bubble will appear in the game."
                    : "Not allowed yet. Tap \"Allow overlay\" and enable \"Display over other apps\" for They Are Coming.");
            status.setTextColor(ok ? 0xFF36C98B : 0xFF9AA6B2);
        }
    }

    private void requestOverlay() {
        if (hasOverlayPermission()) {
            enterGame(true);
            return;
        }
        try {
            Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                    Uri.parse("package:" + getPackageName()));
            startActivityForResult(i, REQ_OVERLAY);
        } catch (ActivityNotFoundException e1) {
            try {
                Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION);
                startActivityForResult(i, REQ_OVERLAY);
            } catch (Throwable e2) {
                try {
                    Intent i = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                            Uri.parse("package:" + getPackageName()));
                    startActivityForResult(i, REQ_OVERLAY);
                } catch (Throwable e3) {
                    Toast.makeText(this,
                            "Please allow \"Display over other apps\" in Android Settings",
                            Toast.LENGTH_LONG).show();
                }
            }
        }
    }

    private boolean isIntroEnabled() {
        try {
            java.io.File f = new java.io.File(getFilesDir(), "mod_config.txt");
            if (!f.exists()) return true;
            try (java.io.BufferedReader br = new java.io.BufferedReader(
                    new java.io.InputStreamReader(new java.io.FileInputStream(f), java.nio.charset.StandardCharsets.UTF_8))) {
                String line;
                while ((line = br.readLine()) != null) {
                    line = line.trim();
                    if (line.startsWith("intro_enabled=")) {
                        String v = line.substring("intro_enabled=".length()).trim();
                        return "1".equals(v) || "true".equalsIgnoreCase(v);
                    }
                }
            }
        } catch (Throwable ignored) {
        }
        return true;
    }

    private void enterGame(boolean withMod) {
        if (started) return;
        started = true;
        ModApp.initLifecycle(this);
        if (isIntroEnabled()) {
            try {
                Intent intro = new Intent(this, ReTaccedIntroActivity.class);
                intro.putExtra(ReTaccedIntroActivity.EXTRA_WITH_MOD, withMod);
                intro.putExtra(ReTaccedIntroActivity.EXTRA_REPLAY_ONLY, false);
                startActivity(intro);
                overridePendingTransition(android.R.anim.fade_in, android.R.anim.fade_out);
                finish();
                return;
            } catch (Throwable t) {
                android.util.Log.w("TACMod", "intro launch fallback to game", t);
            }
        }
        if (withMod) {
            ModApp.setOverlayEnabled(true);
            if (ModApp.loadNative(this)) {
                ModApp.startOverlay(this);
            }
        } else {
            ModApp.setOverlayEnabled(false);
            ModApp.stopOverlay(this);
        }
        try {
            Intent i = new Intent();
            i.setClassName(this, UNITY_ACTIVITY);
            startActivity(i);
        } catch (Throwable t) {
            started = false;
            Toast.makeText(this, "Could not start the game: " + t.getClass().getSimpleName(),
                    Toast.LENGTH_LONG).show();
            return;
        }
        finish();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (started) return;
        updatePermissionUi();
        if (hasOverlayPermission()) {
            enterGame(true);
            return;
        }
        if (!autoRequested) {
            autoRequested = true;
            getWindow().getDecorView().post(new Runnable() {
                @Override
                public void run() {
                    if (!started && !hasOverlayPermission()) requestOverlay();
                }
            });
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_OVERLAY) {
            updatePermissionUi();
            if (hasOverlayPermission()) {
                enterGame(true);
            } else {
                Toast.makeText(this,
                        "Overlay not allowed yet - tap \"Allow overlay\" or \"Play without mod\"",
                        Toast.LENGTH_LONG).show();
            }
        }
    }
}

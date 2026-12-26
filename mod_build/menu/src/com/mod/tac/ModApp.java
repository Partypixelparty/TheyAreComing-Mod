package com.mod.tac;

import android.app.Activity;
import android.app.Application;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.util.Log;
import android.widget.Toast;

/** Helper: loads the native mod library, tracks game foreground lifecycle, and manages the overlay service. */
public final class ModApp {
    private static final String TAG = "TACMod";
    public static final String UNITY_ACTIVITY = "com.unity3d.player.UnityPlayerActivity";

    public interface GameLifecycleListener {
        void onGameForeground();
        void onGameBackground();
        void onGameClosed();
    }

    private static boolean loaded = false;
    private static boolean lifecycleRegistered = false;
    private static volatile boolean overlayEnabled = false;
    private static volatile boolean gameInForeground = false;
    private static int createdGameActivities = 0;
    private static int resumedGameActivities = 0;
    private static volatile GameLifecycleListener listener = null;

    private ModApp() {
    }

    private static boolean isGameActivity(Activity activity) {
        return activity != null && UNITY_ACTIVITY.equals(activity.getClass().getName());
    }

    public static boolean hasOverlayPermission(Context ctx) {
        return Build.VERSION.SDK_INT < 23 || Settings.canDrawOverlays(ctx);
    }

    public static synchronized void initLifecycle(Context ctx) {
        if (lifecycleRegistered || ctx == null) return;
        Context appCtx = ctx.getApplicationContext();
        if (!(appCtx instanceof Application)) return;
        final Application app = (Application) appCtx;
        app.registerActivityLifecycleCallbacks(new Application.ActivityLifecycleCallbacks() {
            @Override
            public void onActivityCreated(Activity activity, Bundle savedInstanceState) {
                if (!isGameActivity(activity)) return;
                createdGameActivities++;
            }

            @Override
            public void onActivityStarted(Activity activity) {
            }

            @Override
            public void onActivityResumed(Activity activity) {
                if (!isGameActivity(activity)) return;
                resumedGameActivities++;
                gameInForeground = true;
                GameLifecycleListener l = listener;
                if (l != null) {
                    l.onGameForeground();
                } else if (overlayEnabled && hasOverlayPermission(app)) {
                    startOverlay(app);
                }
            }

            @Override
            public void onActivityPaused(Activity activity) {
                if (!isGameActivity(activity)) return;
                if (resumedGameActivities > 0) resumedGameActivities--;
                if (resumedGameActivities == 0) {
                    gameInForeground = false;
                    GameLifecycleListener l = listener;
                    if (l != null) l.onGameBackground();
                }
            }

            @Override
            public void onActivityStopped(Activity activity) {
                if (!isGameActivity(activity)) return;
                if (resumedGameActivities == 0) {
                    gameInForeground = false;
                    GameLifecycleListener l = listener;
                    if (l != null) l.onGameBackground();
                }
            }

            @Override
            public void onActivitySaveInstanceState(Activity activity, Bundle outState) {
            }

            @Override
            public void onActivityDestroyed(Activity activity) {
                if (!isGameActivity(activity)) return;
                if (createdGameActivities > 0) createdGameActivities--;
                if (createdGameActivities == 0 && !activity.isChangingConfigurations()) {
                    resumedGameActivities = 0;
                    gameInForeground = false;
                    overlayEnabled = false;
                    GameLifecycleListener l = listener;
                    if (l != null) {
                        l.onGameClosed();
                    } else {
                        stopOverlay(app);
                    }
                }
            }
        });
        lifecycleRegistered = true;
    }

    public static void setOverlayEnabled(boolean enabled) {
        overlayEnabled = enabled;
    }

    public static boolean isOverlayEnabled() {
        return overlayEnabled;
    }

    public static boolean isGameInForeground() {
        return gameInForeground;
    }

    public static void setLifecycleListener(GameLifecycleListener l) {
        listener = l;
    }

    public static void clearLifecycleListener(GameLifecycleListener l) {
        if (listener == l) listener = null;
    }

    public static synchronized boolean loadNative(Context ctx) {
        if (loaded) return true;
        try {
            System.loadLibrary("modtac");
            loaded = true;
            Log.i(TAG, "libmodtac loaded");
            return true;
        } catch (Throwable t) {
            Log.e(TAG, "libmodtac load failed", t);
            Toast.makeText(ctx, "Could not load the mod library", Toast.LENGTH_LONG).show();
            return false;
        }
    }

    public static void startOverlay(Context ctx) {
        try {
            ctx.startService(new Intent(ctx, ModOverlayService.class));
        } catch (Throwable t) {
            Log.e(TAG, "startService failed", t);
        }
    }

    public static void stopOverlay(Context ctx) {
        try {
            ctx.stopService(new Intent(ctx, ModOverlayService.class));
        } catch (Throwable t) {
            Log.e(TAG, "stopService failed", t);
        }
    }

    /** 0 = waiting for the game, 1 = active, 2 = patch verification failed. */
    public static native int nativeStatus();

    /** Number of patches currently applied by the native engine (0..67). */
    public static native int nativePatchCount();

    /** Safe Unity main-thread one-shot actions (executed in CampaignGame::FixedUpdate). */
    public static native void nativeAddGold(int amount);
    public static native void nativeSkipDay();
    public static native void nativeNukeZombies();
    public static native void nativeSetDay(int day);
}

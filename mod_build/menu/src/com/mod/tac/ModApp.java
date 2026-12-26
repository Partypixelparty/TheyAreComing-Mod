package com.mod.tac;

import android.content.Context;
import android.content.Intent;
import android.util.Log;
import android.widget.Toast;

/** Helper: loads the native mod library and starts the overlay service. */
public final class ModApp {
    private static final String TAG = "TACMod";
    private static boolean loaded = false;

    private ModApp() {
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

package com.mod.tac;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.RadialGradient;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Log;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;

/**
 * Hardware-accelerated 60 FPS cinematic startup intro for "They Are Coming: Re-TACCED".
 * Runs cleanly before UnityPlayerActivity (zero Unity thread/surface/FMOD interference).
 * Plays custom stereo PCM soundtrack via AudioTrack and supports instant tap-to-skip.
 */
public class ReTaccedIntroActivity extends Activity {
    private static final String TAG = "ReTaccedIntro";
    public static final String EXTRA_WITH_MOD = "com.mod.tac.EXTRA_WITH_MOD";
    public static final String EXTRA_REPLAY_ONLY = "com.mod.tac.EXTRA_REPLAY_ONLY";

    private static final long DURATION_MS = 6800L;
    private static final long SKIP_GUARD_MS = 250L;
    private static final long SKIP_FADE_MS = 160L;

    private boolean withMod = true;
    private boolean replayOnly = false;
    private volatile boolean finishedHandoff = false;
    private volatile boolean audioStopped = false;

    private AudioTrack audioTrack = null;
    private Thread audioThread = null;
    private IntroView introView = null;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        try {
            requestWindowFeature(Window.FEATURE_NO_TITLE);
            getWindow().setFlags(
                    WindowManager.LayoutParams.FLAG_FULLSCREEN,
                    WindowManager.LayoutParams.FLAG_FULLSCREEN);
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            if (Build.VERSION.SDK_INT >= 28) {
                WindowManager.LayoutParams lp = getWindow().getAttributes();
                lp.layoutInDisplayCutoutMode =
                        WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
                getWindow().setAttributes(lp);
            }
            applyImmersiveUi();
        } catch (Throwable t) {
            Log.w(TAG, "window setup warning", t);
        }

        Intent intent = getIntent();
        if (intent != null) {
            withMod = intent.getBooleanExtra(EXTRA_WITH_MOD, true);
            replayOnly = intent.getBooleanExtra(EXTRA_REPLAY_ONLY, false);
        }

        ModApp.initLifecycle(this);

        try {
            introView = new IntroView(this);
            setContentView(introView);
            startIntroAudioAsync();
        } catch (Throwable t) {
            Log.e(TAG, "intro init failed, launching game directly", t);
            proceedToGame();
        }
    }

    private void applyImmersiveUi() {
        try {
            View decor = getWindow().getDecorView();
            if (decor != null) {
                decor.setSystemUiVisibility(
                        View.SYSTEM_UI_FLAG_FULLSCREEN
                                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                                | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
            }
        } catch (Throwable ignored) {
        }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) applyImmersiveUi();
    }

    private void startIntroAudioAsync() {
        audioStopped = false;
        audioThread = new Thread(new Runnable() {
            @Override
            public void run() {
                byte[] wav = null;
                try (InputStream is = getAssets().open("intro/retacced_intro.wav")) {
                    ByteArrayOutputStream bos = new ByteArrayOutputStream(655360);
                    byte[] buf = new byte[16384];
                    int n;
                    while ((n = is.read(buf)) > 0) {
                        if (audioStopped) return;
                        bos.write(buf, 0, n);
                    }
                    wav = bos.toByteArray();
                } catch (Throwable t) {
                    Log.w(TAG, "intro wav read failed", t);
                    return;
                }
                if (wav == null || wav.length <= 44 || audioStopped) return;

                // Locate PCM "data" chunk in RIFF WAV header
                int dataOff = 44;
                int dataLen = wav.length - 44;
                try {
                    int pos = 12;
                    while (pos + 8 <= wav.length) {
                        int cid = ((wav[pos] & 0xFF) << 24) | ((wav[pos + 1] & 0xFF) << 16)
                                | ((wav[pos + 2] & 0xFF) << 8) | (wav[pos + 3] & 0xFF);
                        int csz = (wav[pos + 4] & 0xFF) | ((wav[pos + 5] & 0xFF) << 8)
                                | ((wav[pos + 6] & 0xFF) << 16) | ((wav[pos + 7] & 0xFF) << 24);
                        if (cid == 0x64617461) { // "data"
                            dataOff = pos + 8;
                            dataLen = Math.min(csz, wav.length - dataOff);
                            break;
                        }
                        if (csz < 0) break;
                        pos += 8 + csz + (csz & 1);
                    }
                } catch (Throwable ignored) {
                }

                if (dataLen <= 0 || audioStopped) return;
                AudioTrack track = null;
                try {
                    int sampleRate = 22050;
                    int chMask = AudioFormat.CHANNEL_OUT_STEREO;
                    int enc = AudioFormat.ENCODING_PCM_16BIT;
                    int minBuf = AudioTrack.getMinBufferSize(sampleRate, chMask, enc);
                    int bufBytes = Math.max(minBuf * 2, 16384);

                    if (Build.VERSION.SDK_INT >= 23) {
                        track = new AudioTrack.Builder()
                                .setAudioAttributes(new AudioAttributes.Builder()
                                        .setUsage(AudioAttributes.USAGE_GAME)
                                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                                        .build())
                                .setAudioFormat(new AudioFormat.Builder()
                                        .setSampleRate(sampleRate)
                                        .setChannelMask(chMask)
                                        .setEncoding(enc)
                                        .build())
                                .setBufferSizeInBytes(bufBytes)
                                .setTransferMode(AudioTrack.MODE_STREAM)
                                .build();
                    } else {
                        track = new AudioTrack(
                                AudioManager.STREAM_MUSIC,
                                sampleRate, chMask, enc, bufBytes,
                                AudioTrack.MODE_STREAM);
                    }

                    synchronized (ReTaccedIntroActivity.this) {
                        if (audioStopped) {
                            track.release();
                            return;
                        }
                        audioTrack = track;
                    }

                    track.play();
                    int offset = dataOff;
                    int remaining = dataLen;
                    int chunk = 4096;
                    while (remaining > 0 && !audioStopped) {
                        int toWrite = Math.min(chunk, remaining);
                        int written = track.write(wav, offset, toWrite);
                        if (written <= 0) break;
                        offset += written;
                        remaining -= written;
                    }
                } catch (Throwable t) {
                    Log.w(TAG, "intro audio playback skipped", t);
                } finally {
                    stopIntroAudio();
                }
            }
        }, "ReTaccedIntroAudio");
        audioThread.setDaemon(true);
        audioThread.start();
    }

    private synchronized void stopIntroAudio() {
        audioStopped = true;
        if (audioTrack != null) {
            try {
                audioTrack.pause();
                audioTrack.flush();
                audioTrack.stop();
            } catch (Throwable ignored) {
            }
            try {
                audioTrack.release();
            } catch (Throwable ignored) {
            }
            audioTrack = null;
        }
    }

    private void proceedToGame() {
        if (finishedHandoff) return;
        finishedHandoff = true;
        stopIntroAudio();
        if (introView != null) {
            introView.releaseBitmaps();
        }

        if (replayOnly) {
            finish();
            overridePendingTransition(android.R.anim.fade_in, android.R.anim.fade_out);
            return;
        }

        try {
            ModApp.initLifecycle(this);
            if (withMod) {
                ModApp.setOverlayEnabled(true);
                if (ModApp.loadNative(this)) {
                    ModApp.startOverlay(this);
                }
            } else {
                ModApp.setOverlayEnabled(false);
                ModApp.stopOverlay(this);
            }
            Intent i = new Intent();
            i.setClassName(this, ModApp.UNITY_ACTIVITY);
            startActivity(i);
            overridePendingTransition(android.R.anim.fade_in, android.R.anim.fade_out);
        } catch (Throwable t) {
            Log.e(TAG, "failed launching UnityPlayerActivity", t);
        }
        finish();
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK || keyCode == KeyEvent.KEYCODE_SPACE
                || keyCode == KeyEvent.KEYCODE_ENTER) {
            if (introView != null) introView.requestSkip();
            else proceedToGame();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    protected void onPause() {
        stopIntroAudio();
        super.onPause();
        if (!finishedHandoff && !isChangingConfigurations()) {
            proceedToGame();
        }
    }

    @Override
    protected void onDestroy() {
        stopIntroAudio();
        if (introView != null) {
            introView.releaseBitmaps();
        }
        super.onDestroy();
    }

    /* =====================================================================
     * 60 FPS Tactical Pixel-Art & HUD Cinematic Canvas View
     * ===================================================================== */
    private final class IntroView extends View {
        private final long startTimeMs;
        private long skipStartMs = -1L;

        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint pxPaint = new Paint();
        private final Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Rect srcRect = new Rect();
        private final RectF dstRect = new RectF();

        private Bitmap bmpTitan;
        private Bitmap bmpRail;
        private Bitmap bmpViper;
        private Bitmap bmpHyperion;

        // Pre-seeded deterministic particle & horde data
        private final float[] emberX = new float[28];
        private final float[] emberY = new float[28];
        private final float[] emberSpd = new float[28];
        private final float[] emberSz = new float[28];

        private final float[] blipAng = {0.15f, -0.22f, 0.42f, -0.48f, 0.06f, 0.65f, -0.32f, 0.28f, -0.10f};
        private final float[] blipDist = {0.82f, 0.70f, 0.60f, 0.88f, 0.50f, 0.76f, 0.42f, 0.90f, 0.34f};

        private final String[] logLines = {
                "> ORPHANAGE SUB-LEVEL // VAULT SITE-09 UPLINK...",
                "> ANOMALY-00: NON-TERRESTRIAL SIGNAL ACTIVE",
                "> CONVOY RE-TACCED // 48 ELITE ASSETS DECRYPTED [OK]",
                "> BREACH ALERT: SUBJECT-00 'OVERLORD' DETECTED"
        };

        private final String[] statPills = {
                "22 GUNS", "8 MELEE", "6 SUITS", "6 TOOLS", "3 PETS", "3 ELITES"
        };
        private final int[] pillColors = {
                0xFFEC8434, 0xFFC8CED8, 0xFF6EA0F0, 0xFF36C98B, 0xFFF0D25A, 0xFFE05A5A
        };

        IntroView(Context ctx) {
            super(ctx);
            startTimeMs = SystemClock.uptimeMillis();
            pxPaint.setAntiAlias(false);
            pxPaint.setFilterBitmap(false);
            pxPaint.setDither(false);

            // Deterministic embers (no allocations in onDraw)
            long seed = 133742L;
            for (int i = 0; i < emberX.length; i++) {
                seed = (seed * 1103515245L + 12345L) & 0x7FFFFFFFL;
                emberX[i] = (seed % 1000) / 1000f;
                seed = (seed * 1103515245L + 12345L) & 0x7FFFFFFFL;
                emberY[i] = (seed % 1000) / 1000f;
                seed = (seed * 1103515245L + 12345L) & 0x7FFFFFFFL;
                emberSpd[i] = 0.04f + (seed % 100) / 900f;
                seed = (seed * 1103515245L + 12345L) & 0x7FFFFFFFL;
                emberSz[i] = 2f + (seed % 4);
            }

            bmpTitan = loadSprite("intro/titan.png");
            bmpRail = loadSprite("intro/rail.png");
            bmpViper = loadSprite("intro/viper.png");
            bmpHyperion = loadSprite("intro/hyperion.png");
        }

        private Bitmap loadSprite(String assetPath) {
            try (InputStream is = getAssets().open(assetPath)) {
                return BitmapFactory.decodeStream(is);
            } catch (Throwable t) {
                return null;
            }
        }

        void releaseBitmaps() {
            Bitmap[] all = {bmpTitan, bmpRail, bmpViper, bmpHyperion};
            bmpTitan = bmpRail = bmpViper = bmpHyperion = null;
            for (Bitmap b : all) {
                if (b != null && !b.isRecycled()) {
                    try {
                        b.recycle();
                    } catch (Throwable ignored) {
                    }
                }
            }
        }

        void requestSkip() {
            if (skipStartMs < 0L) {
                skipStartMs = SystemClock.uptimeMillis();
                stopIntroAudio();
            }
        }

        @Override
        public boolean onTouchEvent(MotionEvent event) {
            if (event.getAction() == MotionEvent.ACTION_DOWN) {
                long elapsed = SystemClock.uptimeMillis() - startTimeMs;
                if (elapsed >= SKIP_GUARD_MS) {
                    requestSkip();
                }
                return true;
            }
            return super.onTouchEvent(event);
        }

        private float clamp01(float v) {
            return v < 0f ? 0f : (v > 1f ? 1f : v);
        }

        private float smooth(float a, float b, float x) {
            float u = clamp01((x - a) / (b - a));
            return u * u * (3f - 2f * u);
        }

        @Override
        protected void onDraw(Canvas canvas) {
            if (finishedHandoff) return;
            long now = SystemClock.uptimeMillis();
            long elapsedMs = now - startTimeMs;
            float t = elapsedMs / 1000f;

            if (skipStartMs >= 0L && (now - skipStartMs) >= SKIP_FADE_MS) {
                proceedToGame();
                return;
            }
            if (elapsedMs >= DURATION_MS) {
                proceedToGame();
                return;
            }

            int w = getWidth();
            int h = getHeight();
            if (w <= 0 || h <= 0) {
                postInvalidateOnAnimation();
                return;
            }
            float minDim = Math.min(w, h);
            float cx = w * 0.5f;
            float cy = h * 0.5f;

            // Camera shake on 2.80s logo impact
            float shakeX = 0f, shakeY = 0f;
            if (t >= 2.78f && t < 3.35f) {
                float dt = t - 2.78f;
                float mag = minDim * 0.022f * (float) Math.exp(-dt * 9.5);
                shakeX = (float) Math.sin(dt * 115.0) * mag;
                shakeY = (float) Math.cos(dt * 93.0) * mag * 0.7f;
            }

            canvas.save();
            canvas.translate(shakeX, shakeY);

            // 1. Deep mil-spec bunker background
            canvas.drawColor(0xFF090C11);
            drawTacticalGrid(canvas, w, h, t);
            drawEmbers(canvas, w, h, t);

            // 2. Act 1 (0.0s .. 1.65s): Radar Sweep + Terminal Telemetry
            if (t < 1.85f) {
                float act1Alpha = smooth(0.0f, 0.25f, t) * (1f - smooth(1.40f, 1.82f, t));
                drawRadarAndTelemetry(canvas, w, h, cx, cy, minDim, t, act1Alpha);
            }

            // 3. Act 2 (1.35s .. 2.95s): Pixel-Art Arsenal Fly-By + Tracers + Railgun Beam
            if (t >= 1.32f && t < 2.96f) {
                float act2Alpha = smooth(1.32f, 1.60f, t) * (1f - smooth(2.74f, 2.94f, t));
                drawArsenalMontage(canvas, w, h, cx, cy, minDim, t, act2Alpha);
            }

            // 4. Act 3 & 4 (2.76s .. 6.80s): "Re-TACCED" Emblem Slam + Loadout Pills + Credit
            if (t >= 2.76f) {
                drawLogoSlam(canvas, w, h, cx, cy, minDim, t);
            }

            // Impact flash at 2.80s
            if (t >= 2.78f && t < 3.16f) {
                float fl = (float) Math.exp(-(t - 2.78f) * 14.0);
                int a = (int) (clamp01(fl) * 210);
                paint.setStyle(Paint.Style.FILL);
                paint.setShader(null);
                paint.setColor(Color.argb(a, 185, 255, 240));
                canvas.drawRect(-40, -40, w + 40, h + 40, paint);
            }

            canvas.restore();

            // 5. Persistent Tactical HUD Frame + CRT Scanlines + Vignette + Skip Hint
            drawHudChrome(canvas, w, h, minDim, t);

            // 6. End fade-out (5.85s..6.80s) or instant skip fade
            float fadeOut = smooth(5.85f, 6.72f, t);
            if (skipStartMs >= 0L) {
                fadeOut = Math.max(fadeOut, clamp01((now - skipStartMs) / (float) SKIP_FADE_MS));
            }
            if (fadeOut > 0.005f) {
                paint.setStyle(Paint.Style.FILL);
                paint.setShader(null);
                paint.setColor(Color.argb((int) (fadeOut * 255), 5, 7, 10));
                canvas.drawRect(0, 0, w, h, paint);
            }

            postInvalidateOnAnimation();
        }

        private void drawTacticalGrid(Canvas c, int w, int h, float t) {
            int step = Math.max(28, Math.min(w, h) / 14);
            paint.setShader(null);
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(1f);
            paint.setColor(0x1436C98B);
            float scroll = (t * 14f) % step;
            for (float x = -scroll; x < w; x += step) {
                c.drawLine(x, 0, x, h, paint);
            }
            for (float y = 0; y < h; y += step) {
                c.drawLine(0, y, w, y, paint);
            }

            // Ambient center glow
            float pulse = 0.85f + 0.15f * (float) Math.sin(t * 3.1f);
            int glowCol = t >= 2.80f ? 0x2636C98B : 0x1A22986B;
            paint.setStyle(Paint.Style.FILL);
            paint.setShader(new RadialGradient(
                    w * 0.5f, h * 0.5f, Math.max(w, h) * 0.48f * pulse,
                    glowCol, 0x00090C11, Shader.TileMode.CLAMP));
            c.drawRect(0, 0, w, h, paint);
            paint.setShader(null);
        }

        private void drawEmbers(Canvas c, int w, int h, float t) {
            paint.setStyle(Paint.Style.FILL);
            paint.setShader(null);
            for (int i = 0; i < emberX.length; i++) {
                float x = ((emberX[i] - t * emberSpd[i] * 0.45f) % 1f + 1f) % 1f * w;
                float y = ((emberY[i] - t * emberSpd[i] * 0.85f) % 1f + 1f) % 1f * h;
                float sz = emberSz[i];
                int col = (i % 3 == 0) ? 0x6636C98B : ((i % 3 == 1) ? 0x55F0B050 : 0x4468E0F0);
                paint.setColor(col);
                c.drawRect(x, y, x + sz, y + sz, paint);
            }
        }

        private void drawRadarAndTelemetry(Canvas c, int w, int h, float cx, float cy,
                                           float minDim, float t, float alpha) {
            int a = (int) (clamp01(alpha) * 255);
            if (a <= 2) return;

            float rad = minDim * 0.30f;
            float rcx = w * 0.64f;
            float rcy = h * 0.52f;

            // Concentric radar rings
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(Math.max(1.5f, minDim * 0.003f));
            paint.setColor(Color.argb((int) (a * 0.40f), 54, 201, 139));
            c.drawCircle(rcx, rcy, rad, paint);
            c.drawCircle(rcx, rcy, rad * 0.66f, paint);
            c.drawCircle(rcx, rcy, rad * 0.33f, paint);
            c.drawLine(rcx - rad * 1.12f, rcy, rcx + rad * 1.12f, rcy, paint);
            c.drawLine(rcx, rcy - rad * 1.12f, rcx, rcy + rad * 1.12f, paint);

            // Sweeping radar wedge
            float sweepDeg = (t * 250f) % 360f;
            paint.setStyle(Paint.Style.FILL);
            RectF oval = new RectF(rcx - rad, rcy - rad, rcx + rad, rcy + rad);
            paint.setColor(Color.argb((int) (a * 0.24f), 54, 201, 139));
            c.drawArc(oval, sweepDeg - 42f, 42f, true, paint);

            double swRad = Math.toRadians(sweepDeg);
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(Math.max(2f, minDim * 0.005f));
            paint.setColor(Color.argb((int) (a * 0.90f), 124, 240, 190));
            c.drawLine(rcx, rcy,
                    rcx + (float) Math.cos(swRad) * rad,
                    rcy + (float) Math.sin(swRad) * rad, paint);

            // Multiplying red zombie horde blips
            paint.setStyle(Paint.Style.FILL);
            int visibleBlips = Math.min(blipAng.length, 2 + (int) (t * 6.5f));
            for (int i = 0; i < visibleBlips; i++) {
                float d = Math.max(0.18f, blipDist[i] - t * 0.08f) * rad;
                float bx = rcx + (float) Math.cos(blipAng[i]) * d;
                float by = rcy + (float) Math.sin(blipAng[i]) * d;
                float bPulse = 0.55f + 0.45f * (float) Math.sin(t * 14f + i * 1.3f);
                paint.setColor(Color.argb((int) (a * 0.35f * bPulse), 248, 90, 90));
                c.drawCircle(bx, by, minDim * 0.022f, paint);
                paint.setColor(Color.argb((int) (a * 0.95f), 255, 110, 100));
                c.drawCircle(bx, by, minDim * 0.009f, paint);
            }

            // Left-side terminal telemetry readout
            float tx = w * 0.07f;
            float ty = h * 0.30f;
            textPaint.setTypeface(Typeface.MONOSPACE);
            textPaint.setTextAlign(Paint.Align.LEFT);
            textPaint.setTextSize(minDim * 0.044f);
            textPaint.setColor(Color.argb(a, 240, 176, 80));
            c.drawText("SITE-09 // ANOMALY-00 ARCHIVE", tx, ty, textPaint);

            // Subtle off-world violet-cyan anomalous pulse at radar center
            float anomPulse = 0.5f + 0.5f * (float) Math.sin(t * 7.5f);
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(Color.argb((int) (a * 0.32f * anomPulse), 168, 96, 255));
            c.drawCircle(rcx, rcy, minDim * 0.032f, paint);
            paint.setColor(Color.argb((int) (a * 0.90f), 110, 238, 255));
            c.drawCircle(rcx, rcy, minDim * 0.011f, paint);

            textPaint.setTextSize(minDim * 0.032f);
            float lineH = minDim * 0.056f;
            for (int i = 0; i < logLines.length; i++) {
                float lineStart = 0.12f + i * 0.27f;
                if (t < lineStart) break;
                String full = logLines[i];
                int chars = Math.min(full.length(), (int) ((t - lineStart) * 58f) + 1);
                String sub = full.substring(0, chars);
                boolean warn = (i == 3);
                textPaint.setColor(warn
                        ? Color.argb(a, 248, 113, 113)
                        : Color.argb((int) (a * 0.92f), 124, 240, 190));
                c.drawText(sub, tx, ty + lineH * (i + 1.3f), textPaint);
            }
        }

        private void drawArsenalMontage(Canvas c, int w, int h, float cx, float cy,
                                        float minDim, float t, float alpha) {
            int a = (int) (clamp01(alpha) * 255);
            if (a <= 2) return;
            float u = clamp01((t - 1.35f) / 1.45f);

            // Header tag
            textPaint.setTypeface(Typeface.MONOSPACE);
            textPaint.setTextAlign(Paint.Align.CENTER);
            textPaint.setTextSize(minDim * 0.034f);
            textPaint.setColor(Color.argb((int) (a * 0.85f), 124, 240, 190));
            c.drawText("DEPLOYING VAULT SITE-09 PROTOTYPES", cx, h * 0.17f, textPaint);

            // 4 Actual Pixel-Art Weapon Sprites sliding in parallax
            Bitmap[] bmps = {bmpTitan, bmpRail, bmpViper, bmpHyperion};
            String[] tags = {"POD #07 // TITAN-108 AMR", "POD #04 // HELIOS-50 RAILGUN",
                    "POD #06 // MK-9 VIPER", "POD #10 // HYPERION-X PULSE"};
            float[] yFrac = {0.31f, 0.45f, 0.59f, 0.73f};
            int[] dirs = {1, -1, 1, -1};

            pxPaint.setAlpha(a);
            for (int i = 0; i < bmps.length; i++) {
                Bitmap b = bmps[i];
                if (b == null || b.isRecycled()) continue;
                float scale = Math.max(2f, (minDim * 0.095f) / Math.max(b.getHeight(), 12));
                float dw = b.getWidth() * scale;
                float dh = b.getHeight() * scale;
                float slide = (1f - smooth(0f, 0.55f, u - i * 0.06f)) * w * 0.38f * dirs[i];
                float drift = (u - 0.5f) * w * 0.08f * (-dirs[i]);
                float bx = cx - dw * 0.5f + slide + drift;
                float by = h * yFrac[i] - dh * 0.5f;

                // Dark sleek backing strip
                paint.setStyle(Paint.Style.FILL);
                paint.setColor(Color.argb((int) (a * 0.45f), 20, 28, 38));
                c.drawRect(0, by - dh * 0.25f, w, by + dh * 1.25f, paint);

                srcRect.set(0, 0, b.getWidth(), b.getHeight());
                dstRect.set(bx, by, bx + dw, by + dh);
                c.drawBitmap(b, srcRect, dstRect, pxPaint);

                // Crisp label beside weapon
                textPaint.setTextAlign(dirs[i] > 0 ? Paint.Align.RIGHT : Paint.Align.LEFT);
                textPaint.setTextSize(minDim * 0.026f);
                textPaint.setColor(Color.argb((int) (a * 0.72f), 220, 232, 244));
                float lx = dirs[i] > 0 ? (w * 0.92f) : (w * 0.08f);
                c.drawText(tags[i], lx, by + dh * 0.65f, textPaint);
            }

            // Bullet tracers & Helios cyan railgun beam charge/fire!
            paint.setStyle(Paint.Style.STROKE);
            for (int k = 0; k < 5; k++) {
                float bt = ((t - 1.55f) * 2.4f + k * 0.23f) % 1f;
                float tx0 = bt * w * 1.2f - w * 0.15f;
                float ty = h * (0.24f + k * 0.13f);
                paint.setStrokeWidth(Math.max(2f, minDim * 0.005f));
                paint.setColor(Color.argb((int) (a * 0.80f), 255, 200, 90));
                c.drawLine(tx0, ty, tx0 + w * 0.16f, ty, paint);
            }

            // Rising cyan railgun energy line right before the 2.80s slam
            if (t >= 2.25f) {
                float charge = smooth(2.25f, 2.78f, t);
                float beamH = minDim * (0.006f + 0.022f * charge);
                paint.setStyle(Paint.Style.FILL);
                paint.setColor(Color.argb((int) (a * 0.38f * charge), 70, 235, 255));
                c.drawRect(0, cy - beamH * 1.8f, w, cy + beamH * 1.8f, paint);
                paint.setColor(Color.argb((int) (a * 0.95f * charge), 185, 252, 255));
                c.drawRect(0, cy - beamH * 0.45f, w, cy + beamH * 0.45f, paint);
            }
        }

        private void drawLogoSlam(Canvas c, int w, int h, float cx, float cy, float minDim, float t) {
            float dt = t - 2.78f;
            float settle = smooth(0.0f, 0.22f, dt);
            float scale = 1.48f - 0.48f * settle;
            float alpha = clamp01(dt / 0.12f);
            int a = (int) (alpha * 255);

            // Subtle featured sprites flanking behind the title
            if (bmpTitan != null && !bmpTitan.isRecycled() && bmpRail != null && !bmpRail.isRecycled()) {
                pxPaint.setAlpha((int) (a * 0.20f));
                float sc = (minDim * 0.11f) / Math.max(bmpTitan.getHeight(), 16);
                float tw = bmpTitan.getWidth() * sc, th = bmpTitan.getHeight() * sc;
                srcRect.set(0, 0, bmpTitan.getWidth(), bmpTitan.getHeight());
                dstRect.set(cx - tw * 0.5f, cy - minDim * 0.34f, cx + tw * 0.5f, cy - minDim * 0.34f + th);
                c.drawBitmap(bmpTitan, srcRect, dstRect, pxPaint);
                pxPaint.setAlpha(255);
            }

            c.save();
            c.translate(cx, cy - minDim * 0.03f);
            c.scale(scale, scale);

            // Eyebrow: THEY ARE COMING // SECTOR-07 EXPANSION
            textPaint.setTypeface(Typeface.create(Typeface.MONOSPACE, Typeface.BOLD));
            textPaint.setTextAlign(Paint.Align.CENTER);
            textPaint.setTextSize(minDim * 0.036f);
            textPaint.setColor(Color.argb((int) (a * 0.90f), 124, 240, 190));
            c.drawText("THEY ARE COMING  //  SECTOR-07 EXPANSION", 0, -minDim * 0.135f, textPaint);

            // Hero Title: Re-TACCED (with brief RGB chromatic glitch on first 0.22s!)
            String title = "Re-TACCED";
            textPaint.setTypeface(Typeface.create(Typeface.SANS_SERIF, Typeface.BOLD));
            textPaint.setTextSize(minDim * 0.165f);
            textPaint.setLetterSpacing(0.08f);

            if (dt < 0.24f) {
                float split = minDim * 0.018f * (1f - dt / 0.24f);
                textPaint.setShader(null);
                textPaint.setColor(Color.argb((int) (a * 0.65f), 255, 68, 92));
                c.drawText(title, -split, minDim * 0.035f, textPaint);
                textPaint.setColor(Color.argb((int) (a * 0.65f), 64, 238, 255));
                c.drawText(title, split, minDim * 0.035f, textPaint);
            }

            // Drop shadow
            textPaint.setShader(null);
            textPaint.setColor(Color.argb((int) (a * 0.85f), 4, 8, 12));
            c.drawText(title, 0, minDim * 0.048f, textPaint);

            // Metallic tactical gradient + animated light sheen across letters
            float sheen = ((t - 2.8f) * 0.55f) % 1.4f - 0.2f;
            float tw = textPaint.measureText(title);
            textPaint.setShader(new LinearGradient(
                    -tw * 0.5f, -minDim * 0.10f, tw * 0.5f, minDim * 0.06f,
                    new int[]{0xFFE6EDF5, 0xFF36C98B, 0xFFFFFFFF, 0xFFF0B050, 0xFFD0DCE8},
                    new float[]{0f, clamp01(sheen - 0.12f), clamp01(sheen), clamp01(sheen + 0.14f), 1f},
                    Shader.TileMode.CLAMP));
            textPaint.setAlpha(a);
            c.drawText(title, 0, minDim * 0.035f, textPaint);
            textPaint.setShader(null);
            textPaint.setLetterSpacing(0f);

            // Animated tactical brackets [   Re-TACCED   ]
            float bw = tw * 0.56f + minDim * 0.05f;
            float bh = minDim * 0.105f;
            float hook = minDim * 0.035f;
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(Math.max(2.5f, minDim * 0.006f));
            paint.setColor(Color.argb((int) (a * 0.88f), 54, 201, 139));
            // Left bracket
            c.drawLine(-bw, -bh, -bw, bh, paint);
            c.drawLine(-bw, -bh, -bw + hook, -bh, paint);
            c.drawLine(-bw, bh, -bw + hook, bh, paint);
            // Right bracket
            c.drawLine(bw, -bh, bw, bh, paint);
            c.drawLine(bw, -bh, bw - hook, -bh, paint);
            c.drawLine(bw, bh, bw - hook, bh, paint);

            // Subtitle bar
            float subA = smooth(0.22f, 0.55f, dt);
            if (subA > 0.01f) {
                textPaint.setTypeface(Typeface.MONOSPACE);
                textPaint.setTextSize(minDim * 0.030f);
                textPaint.setColor(Color.argb((int) (subA * 235), 214, 224, 236));
                c.drawText("48 ELITE ENTITIES   •   68 PATCHES   •   ORIGIN: UNKNOWN",
                        0, minDim * 0.155f, textPaint);
            }

            c.restore();

            // Act 4: 6 Tactical Stat Pills + Author Credit (3.55s .. 6.80s)
            if (t >= 3.45f) {
                float pillY = cy + minDim * 0.24f;
                float pillH = minDim * 0.058f;
                float gap = minDim * 0.016f;
                textPaint.setTypeface(Typeface.create(Typeface.MONOSPACE, Typeface.BOLD));
                textPaint.setTextSize(minDim * 0.025f);
                textPaint.setTextAlign(Paint.Align.CENTER);

                float totalW = 0f;
                float[] pws = new float[statPills.length];
                for (int i = 0; i < statPills.length; i++) {
                    pws[i] = textPaint.measureText(statPills[i]) + minDim * 0.044f;
                    totalW += pws[i] + (i > 0 ? gap : 0f);
                }
                float px = cx - totalW * 0.5f;
                for (int i = 0; i < statPills.length; i++) {
                    float pa = smooth(3.45f + i * 0.10f, 3.72f + i * 0.10f, t);
                    if (pa > 0.01f) {
                        float yOff = (1f - pa) * minDim * 0.025f;
                        RectF r = new RectF(px, pillY + yOff, px + pws[i], pillY + pillH + yOff);
                        paint.setStyle(Paint.Style.FILL);
                        paint.setColor(Color.argb((int) (pa * 185), 22, 29, 40));
                        c.drawRoundRect(r, minDim * 0.014f, minDim * 0.014f, paint);

                        int col = pillColors[i];
                        paint.setStyle(Paint.Style.STROKE);
                        paint.setStrokeWidth(Math.max(1.5f, minDim * 0.003f));
                        paint.setColor(Color.argb((int) (pa * 210), Color.red(col), Color.green(col), Color.blue(col)));
                        c.drawRoundRect(r, minDim * 0.014f, minDim * 0.014f, paint);

                        textPaint.setColor(Color.argb((int) (pa * 255), Color.red(col), Color.green(col), Color.blue(col)));
                        c.drawText(statPills[i], r.centerX(), r.centerY() + minDim * 0.009f, textPaint);
                    }
                    px += pws[i] + gap;
                }

                // Author Stamp
                float credA = smooth(4.05f, 4.50f, t);
                if (credA > 0.01f) {
                    textPaint.setTypeface(Typeface.create(Typeface.MONOSPACE, Typeface.BOLD));
                    textPaint.setTextSize(minDim * 0.029f);
                    textPaint.setTextAlign(Paint.Align.CENTER);
                    textPaint.setColor(Color.argb((int) (credA * 245), 240, 176, 80));
                    c.drawText("MOD BY PARTYPIXELPARTY  •  v1.30.1-v12", cx, h * 0.89f, textPaint);
                }
            }
        }

        private void drawHudChrome(Canvas c, int w, int h, float minDim, float t) {
            // Subtle CRT scanlines
            paint.setStyle(Paint.Style.FILL);
            paint.setShader(null);
            paint.setColor(0x0E000000);
            int step = Math.max(4, (int) (minDim / 110f));
            for (int y = 0; y < h; y += step * 2) {
                c.drawRect(0, y, w, y + Math.max(1, step / 2), paint);
            }

            // Outer tactical corner brackets
            float m = minDim * 0.042f;
            float arm = minDim * 0.045f;
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(Math.max(2f, minDim * 0.004f));
            paint.setColor(0x5536C98B);
            c.drawLine(m, m, m + arm, m, paint);
            c.drawLine(m, m, m, m + arm, paint);
            c.drawLine(w - m, m, w - m - arm, m, paint);
            c.drawLine(w - m, m, w - m, m + arm, paint);
            c.drawLine(m, h - m, m + arm, h - m, paint);
            c.drawLine(m, h - m, m, h - m - arm, paint);
            c.drawLine(w - m, h - m, w - m - arm, h - m, paint);
            c.drawLine(w - m, h - m, w - m, h - m - arm, paint);

            // Top-left live REC indicator
            float blink = (float) Math.sin(t * 6.5f) > 0f ? 1f : 0.35f;
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(Color.argb((int) (blink * 220), 248, 90, 90));
            c.drawCircle(m + minDim * 0.022f, m + minDim * 0.026f, minDim * 0.009f, paint);
            textPaint.setTypeface(Typeface.MONOSPACE);
            textPaint.setTextSize(minDim * 0.023f);
            textPaint.setTextAlign(Paint.Align.LEFT);
            textPaint.setColor(0xAA94A3B3);
            c.drawText("VAULT SITE-09  //  FEED LIVE", m + minDim * 0.042f, m + minDim * 0.034f, textPaint);

            // Bottom-left progress hairline
            float prog = clamp01(t / (DURATION_MS / 1000f));
            paint.setColor(0x3336C98B);
            c.drawRect(m, h - m + minDim * 0.012f, w - m, h - m + minDim * 0.017f, paint);
            paint.setColor(0xCC36C98B);
            c.drawRect(m, h - m + minDim * 0.012f, m + (w - 2 * m) * prog, h - m + minDim * 0.017f, paint);

            // Bottom-right pulsing TAP TO SKIP prompt
            if (t >= 0.35f && t < 6.1f) {
                float sa = (0.45f + 0.45f * (float) Math.sin(t * 4.2f)) * smooth(0.35f, 0.75f, t);
                textPaint.setTextAlign(Paint.Align.RIGHT);
                textPaint.setTextSize(minDim * 0.025f);
                textPaint.setColor(Color.argb((int) (sa * 235), 220, 232, 244));
                c.drawText("TAP ANYWHERE TO SKIP >>", w - m - minDim * 0.01f, h - m - minDim * 0.018f, textPaint);
            }
        }
    }
}

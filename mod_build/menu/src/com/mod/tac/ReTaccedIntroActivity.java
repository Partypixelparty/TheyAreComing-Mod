package com.mod.tac;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Rect;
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
import java.util.ArrayList;

/**
 * Short, pure-cinematic 5.6s They Are Coming pixel-art intro showcasing only "Re-TAC".
 * Rendered on a crisp 320x180 logical pixel framebuffer (nearest-neighbor blit) with
 * cinema letterbox bars, genuine TAC font (Graph-35-pix), distant meteorite horizon flash,
 * rifle muzzle flash + bouncing brass shell casing, billowing pixel smoke, slow-forming
 * pixel blood drips, and shambling distant zombie silhouettes.
 *
 * Runs cleanly before UnityPlayerActivity (zero Unity/FMOD interference) and skips on tap.
 */
public class ReTaccedIntroActivity extends Activity {
    private static final String TAG = "ReTacIntro";
    public static final String EXTRA_WITH_MOD = "com.mod.tac.EXTRA_WITH_MOD";
    public static final String EXTRA_REPLAY_ONLY = "com.mod.tac.EXTRA_REPLAY_ONLY";

    private static final long DURATION_MS = 5600L;
    private static final long SKIP_GUARD_MS = 280L;
    private static final long SKIP_FADE_MS = 160L;

    private boolean withMod = true;
    private boolean replayOnly = false;
    private volatile boolean finishedHandoff = false;
    private volatile boolean audioStopped = false;

    private AudioTrack audioTrack = null;
    private Thread audioThread = null;
    private ReTacCinemaView introView = null;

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
            introView = new ReTacCinemaView(this);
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
                byte[] wav;
                try (InputStream is = getAssets().open("intro/retacced_intro.wav")) {
                    ByteArrayOutputStream bos = new ByteArrayOutputStream(524288);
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

                int dataOff = 44;
                int dataLen = wav.length - 44;
                try {
                    int pos = 12;
                    while (pos + 8 <= wav.length) {
                        int cid = ((wav[pos] & 0xFF) << 24) | ((wav[pos + 1] & 0xFF) << 16)
                                | ((wav[pos + 2] & 0xFF) << 8) | (wav[pos + 3] & 0xFF);
                        int csz = (wav[pos + 4] & 0xFF) | ((wav[pos + 5] & 0xFF) << 8)
                                | ((wav[pos + 6] & 0xFF) << 16) | ((wav[pos + 7] & 0xFF) << 24);
                        if (cid == 0x64617461) {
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
                try {
                    int sr = 22050;
                    int ch = AudioFormat.CHANNEL_OUT_STEREO;
                    int enc = AudioFormat.ENCODING_PCM_16BIT;
                    int bufBytes = Math.max(AudioTrack.getMinBufferSize(sr, ch, enc) * 2, 16384);
                    AudioTrack track;
                    if (Build.VERSION.SDK_INT >= 23) {
                        track = new AudioTrack.Builder()
                                .setAudioAttributes(new AudioAttributes.Builder()
                                        .setUsage(AudioAttributes.USAGE_GAME)
                                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                                        .build())
                                .setAudioFormat(new AudioFormat.Builder()
                                        .setSampleRate(sr)
                                        .setChannelMask(ch)
                                        .setEncoding(enc)
                                        .build())
                                .setBufferSizeInBytes(bufBytes)
                                .setTransferMode(AudioTrack.MODE_STREAM)
                                .build();
                    } else {
                        track = new AudioTrack(AudioManager.STREAM_MUSIC, sr, ch, enc, bufBytes,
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
                    int off = dataOff;
                    int rem = dataLen;
                    while (rem > 0 && !audioStopped) {
                        int wr = track.write(wav, off, Math.min(4096, rem));
                        if (wr <= 0) break;
                        off += wr;
                        rem -= wr;
                    }
                } catch (Throwable t) {
                    Log.w(TAG, "intro audio playback skipped", t);
                } finally {
                    stopIntroAudio();
                }
            }
        }, "ReTacIntroAudio");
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
        if (introView != null) introView.releaseBitmaps();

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
        if (introView != null) introView.releaseBitmaps();
        super.onDestroy();
    }

    private static final class Smoke {
        float x, y, vx, vy, r, life, maxLife;
        int col;
    }

    /* =====================================================================
     * Short, Pure-Cinematic TAC 320x180 Pixel-Art Cutscene ("Re-TAC")
     * ===================================================================== */
    private final class ReTacCinemaView extends View {
        private static final int PW = 320;
        private static final int PH = 180;
        private static final int ROAD_Y = 144;
        private static final int BAR_H = 16;

        private final long startTimeMs;
        private long lastFrameMs;
        private long skipStartMs = -1L;

        private Bitmap fb;
        private Canvas fc;
        private final Paint px = new Paint();
        private final Paint blitPaint = new Paint();
        private final Rect fbSrc = new Rect(0, 0, PW, PH);
        private final Rect fbDst = new Rect();

        private Typeface tacTitleFont;

        private boolean shotFired = false;
        private boolean impactBurst = false;
        private float shellX = -10f, shellY = 86f, shellVx = 0f, shellVy = 0f;
        private boolean shellActive = false;

        private final ArrayList<Smoke> smokes = new ArrayList<>(64);
        private final float[] ashX = new float[28];
        private final float[] ashY = new float[28];
        private final float[] ashSpd = new float[28];
        private final float[] zmbX = {312f, 296f, 280f, 326f};
        private final int[] dripX = {92, 108, 179, 224, 232};
        private final float[] dripSpd = {5.2f, 3.6f, 4.4f, 6.0f, 3.2f};

        private long rng = 20261227L;

        ReTacCinemaView(Context ctx) {
            super(ctx);
            startTimeMs = SystemClock.uptimeMillis();
            lastFrameMs = startTimeMs;

            fb = Bitmap.createBitmap(PW, PH, Bitmap.Config.ARGB_8888);
            fc = new Canvas(fb);
            px.setAntiAlias(false);
            px.setDither(false);
            px.setFilterBitmap(false);
            blitPaint.setAntiAlias(false);
            blitPaint.setDither(false);
            blitPaint.setFilterBitmap(false);

            try {
                tacTitleFont = Typeface.createFromAsset(ctx.getAssets(), "intro/tac_title.ttf");
            } catch (Throwable t) {
                tacTitleFont = Typeface.create(Typeface.MONOSPACE, Typeface.BOLD);
            }

            for (int i = 0; i < ashX.length; i++) {
                ashX[i] = rand01() * PW;
                ashY[i] = BAR_H + rand01() * (ROAD_Y - BAR_H);
                ashSpd[i] = 5f + rand01() * 11f;
            }
        }

        private float rand01() {
            rng = (rng * 1103515245L + 12345L) & 0x7FFFFFFFL;
            return (rng % 10000) / 10000f;
        }

        private void spawnSmoke(float x, float y, float vx, float vy, float r, float maxLife, int col) {
            if (smokes.size() >= 60) smokes.remove(0);
            Smoke s = new Smoke();
            s.x = x; s.y = y; s.vx = vx; s.vy = vy;
            s.r = r; s.life = 0f; s.maxLife = maxLife; s.col = col;
            smokes.add(s);
        }

        void releaseBitmaps() {
            if (fb != null && !fb.isRecycled()) {
                try { fb.recycle(); } catch (Throwable ignored) {}
            }
            fb = null;
            fc = null;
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
                if (SystemClock.uptimeMillis() - startTimeMs >= SKIP_GUARD_MS) {
                    requestSkip();
                }
                return true;
            }
            return super.onTouchEvent(event);
        }

        private float clamp01(float v) { return v < 0f ? 0f : (v > 1f ? 1f : v); }
        private float smooth(float a, float b, float x) {
            float u = clamp01((x - a) / (b - a));
            return u * u * (3f - 2f * u);
        }

        private void step(float t, float dt) {
            if (!shotFired && t >= 1.35f) {
                shotFired = true;
                shellActive = true;
                shellX = 14f; shellY = 86f; shellVx = 28f; shellVy = -64f;
                for (int i = 0; i < 14; i++) {
                    spawnSmoke(4f + rand01() * 14f, 86f + (rand01() - 0.5f) * 10f,
                            20f + rand01() * 44f, -10f + (rand01() - 0.5f) * 20f,
                            3f + rand01() * 3.5f, 0.7f + rand01() * 0.6f,
                            (i < 4) ? 0xFFE8B454 : 0xFF5A5660);
                }
            }
            if (!impactBurst && t >= 1.52f) {
                impactBurst = true;
                for (int i = 0; i < 22; i++) {
                    float sx = 72f + rand01() * 176f;
                    spawnSmoke(sx, 96f + (rand01() - 0.5f) * 16f,
                            (sx - 160f) * 0.25f, -6f - rand01() * 14f,
                            3.5f + rand01() * 5f, 0.9f + rand01() * 0.9f, 0xFF4C4852);
                }
            }
            if (shellActive) {
                shellVy += 235f * dt;
                shellX += shellVx * dt;
                shellY += shellVy * dt;
                if (shellY >= ROAD_Y + 4f) {
                    shellY = ROAD_Y + 4f;
                    if (Math.abs(shellVy) > 14f) {
                        shellVy = -shellVy * 0.44f;
                        shellVx *= 0.66f;
                    } else {
                        shellVy = 0f; shellVx = 0f;
                    }
                }
            }
            for (int i = smokes.size() - 1; i >= 0; i--) {
                Smoke s = smokes.get(i);
                s.life += dt;
                if (s.life >= s.maxLife) { smokes.remove(i); continue; }
                s.x += s.vx * dt;
                s.y += s.vy * dt;
                s.vx *= (1f - 1.6f * dt);
                s.r += 2.0f * dt;
            }
            if (t >= 1.20f) {
                for (int i = 0; i < zmbX.length; i++) {
                    zmbX[i] -= (2.4f + i * 0.45f) * dt;
                }
            }
        }

        @Override
        protected void onDraw(Canvas screenCanvas) {
            if (finishedHandoff || fb == null || fc == null) return;
            long now = SystemClock.uptimeMillis();
            long elapsedMs = now - startTimeMs;
            float dt = Math.min(0.05f, Math.max(0.001f, (now - lastFrameMs) / 1000f));
            lastFrameMs = now;
            float t = elapsedMs / 1000f;

            if (skipStartMs >= 0L && (now - skipStartMs) >= SKIP_FADE_MS) { proceedToGame(); return; }
            if (elapsedMs >= DURATION_MS) { proceedToGame(); return; }

            step(t, dt);

            int shakeX = 0, shakeY = 0;
            if (t >= 1.35f && t < 1.95f) {
                float u = 1f - (t - 1.35f) / 0.60f;
                shakeX = (int) (Math.sin(t * 135f) * 3.8f * u);
                shakeY = (int) (Math.cos(t * 105f) * 2.8f * u);
            }

            fc.save();
            fc.translate(shakeX, shakeY);
            drawScene(fc, t);
            fc.restore();

            // Widescreen cinema letterbox bars
            px.setStyle(Paint.Style.FILL);
            px.setColor(0xFF060608);
            fc.drawRect(0, 0, PW, BAR_H, px);
            fc.drawRect(0, PH - BAR_H, PW, PH, px);

            // Opening fade-in & closing fade-out
            float blackout = 1f - smooth(0.0f, 0.50f, t);
            blackout = Math.max(blackout, smooth(4.78f, 5.52f, t));
            if (skipStartMs >= 0L) {
                blackout = Math.max(blackout, clamp01((now - skipStartMs) / (float) SKIP_FADE_MS));
            }
            if (blackout > 0.005f) {
                px.setColor(Color.argb((int) (blackout * 255), 6, 6, 8));
                fc.drawRect(0, 0, PW, PH, px);
            }

            int sw = getWidth(), sh = getHeight();
            screenCanvas.drawColor(0xFF060608);
            float scale = Math.max(sw / (float) PW, sh / (float) PH);
            int dw = Math.round(PW * scale), dh = Math.round(PH * scale);
            fbDst.set((sw - dw) / 2, (sh - dh) / 2, (sw + dw) / 2, (sh + dh) / 2);
            screenCanvas.drawBitmap(fb, fbSrc, fbDst, blitPaint);

            postInvalidateOnAnimation();
        }

        private void drawScene(Canvas c, float t) {
            px.setStyle(Paint.Style.FILL);
            // Banded TAC dusk sky
            int[] sky = {0xFF0E0F15, 0xFF14151E, 0xFF1C1A24, 0xFF271E26, 0xFF352228, 0xFF422628};
            for (int i = 0; i < sky.length; i++) {
                px.setColor(sky[i]);
                c.drawRect(0, BAR_H + i * 19, PW, BAR_H + (i + 1) * 19, px);
            }

            // Subtle stepped horizon glow behind the orphanage after meteorite impact (1.10s)
            if (t >= 1.08f) {
                float glow = (float) Math.exp(-(t - 1.08f) * 2.4) * 0.72f + 0.16f;
                px.setColor(Color.argb((int) (clamp01(glow) * 52), 148, 86, 224));
                c.drawRect(198, 96, 282, 130, px);
                px.setColor(Color.argb((int) (clamp01(glow) * 60), 86, 214, 236));
                c.drawRect(224, 110, 256, 130, px);
            }

            // Drifting pixel clouds
            px.setColor(0xFF201F2A);
            int drift = (int) (t * 2.5f);
            drawCloud(c, (36 - drift + 360) % 360 - 20, 26, 48, 7);
            drawCloud(c, (170 - drift / 2 + 360) % 360 - 20, 22, 56, 8);
            drawCloud(c, (274 - drift + 360) % 360 - 20, 34, 42, 6);

            // Distant meteorite streaking behind St. Jude Orphanage (0.50s..1.12s)
            if (t >= 0.50f && t <= 1.12f) {
                float u = clamp01((t - 0.50f) / 0.60f);
                float mx = 304f - u * 64f;
                float my = BAR_H - 4f + u * 96f;
                for (int k = 1; k <= 12; k++) {
                    int tx = Math.round(mx + k * 2.0f), ty = Math.round(my - k * 3.0f);
                    px.setColor(Color.argb(Math.max(0, 190 - k * 15), (k % 2 == 0) ? 168 : 96, (k % 2 == 0) ? 98 : 224, 245));
                    c.drawRect(tx, ty, tx + 2, ty + 2, px);
                }
                px.setColor(0xFFC8F6FF);
                c.drawRect(Math.round(mx) - 1, Math.round(my) - 1, Math.round(mx) + 2, Math.round(my) + 2, px);
            }

            // City & St. Jude Orphanage silhouette
            px.setColor(0xFF131218);
            c.drawRect(0, 118, PW, 134, px);
            c.drawRect(12, 94, 40, 130, px);
            c.drawRect(48, 104, 72, 130, px);
            c.drawRect(82, 98, 118, 130, px);
            c.drawRect(216, 102, 264, 130, px);
            c.drawRect(222, 96, 258, 102, px);
            c.drawRect(230, 90, 250, 96, px);
            c.drawRect(236, 80, 244, 90, px);
            c.drawRect(239, 73, 241, 80, px);
            c.drawRect(276, 98, 314, 130, px);
            // Orphanage cellar window
            px.setColor(t >= 1.12f ? 0xFF8BE8FF : 0xFF3E342A);
            c.drawRect(238, 122, 242, 126, px);

            // Wooden fence & asphalt road
            px.setColor(0xFF211C1D);
            c.drawRect(0, 130, PW, ROAD_Y, px);
            px.setColor(0xFF2B2322);
            for (int x = 8; x < PW; x += 28) c.drawRect(x, 124, x + 3, 142, px);
            px.setColor(0xFF484246);
            c.drawRect(0, ROAD_Y - 2, PW, ROAD_Y, px);
            px.setColor(0xFF27252B);
            c.drawRect(0, ROAD_Y, PW, PH - BAR_H, px);
            px.setColor(0xFF866E38);
            for (int x = 10; x < PW; x += 34) c.drawRect(x, ROAD_Y + 9, x + 16, ROAD_Y + 11, px);

            // Distant shuffling pixel zombies on right road edge (1.20s+)
            if (t >= 1.20f) {
                float za = smooth(1.20f, 1.85f, t);
                int bc = Color.argb((int) (za * 255), 16, 15, 20);
                int ec = Color.argb((int) (za * 255), 232, 34, 38);
                for (int i = 0; i < zmbX.length; i++) {
                    int zx = Math.round(zmbX[i]), zy = ROAD_Y - 12 + (i % 3);
                    int st = ((int) (t * 4.5f + i)) % 2;
                    px.setColor(bc);
                    c.drawRect(zx, zy, zx + 4, zy + 10, px);
                    c.drawRect(zx - 3, zy + 5, zx, zy + 7, px);
                    c.drawRect(zx + st, zy + 10, zx + st + 2, zy + 14, px);
                    c.drawRect(zx + 2 - st, zy + 10, zx + 4 - st, zy + 14, px);
                    px.setColor(ec);
                    c.drawRect(zx, zy + 1, zx + 1, zy + 2, px);
                }
            }

            // Muzzle flash + bullet tracer streak across dark street (1.35s..1.62s)
            if (t >= 1.35f && t < 1.54f) {
                float fl = 1f - (t - 1.35f) / 0.19f;
                int fw = (int) (54 * fl), fh = (int) (26 * fl);
                px.setColor(0xFFE86A24); c.drawRect(0, 88 - fh / 2, fw, 88 + fh / 2, px);
                px.setColor(0xFFF6C644); c.drawRect(0, 88 - fh / 3, (int) (fw * 0.72f), 88 + fh / 3, px);
                px.setColor(0xFFFFF8DC); c.drawRect(0, 88 - fh / 6, (int) (fw * 0.42f), 88 + fh / 6, px);
            }
            if (t >= 1.35f && t < 1.66f) {
                float bu = clamp01((t - 1.35f) / 0.28f);
                int bx = (int) (bu * (PW + 40));
                px.setColor(0x88FFE680);
                c.drawRect(bx - 80, 87, bx, 89, px);
            }

            // Bouncing brass shell casing
            if (shellActive) {
                int sx = Math.round(shellX), sy = Math.round(shellY);
                boolean vert = (shellVy != 0f) && (((int) (t * 28f)) % 2 == 0);
                int w = vert ? 2 : 4, h = vert ? 4 : 2;
                px.setColor(0xFF0A0A0D); c.drawRect(sx - 1, sy - 1, sx + w + 1, sy + h + 1, px);
                px.setColor(0xFFE8BE4C); c.drawRect(sx, sy, sx + w, sy + h, px);
            }

            // Smoke puffs behind logo
            for (int i = 0; i < smokes.size(); i++) {
                Smoke s = smokes.get(i);
                int a = (int) ((1f - s.life / s.maxLife) * 165);
                if (a <= 4) continue;
                int r = Math.max(1, Math.round(s.r));
                px.setColor(Color.argb(a, Color.red(s.col), Color.green(s.col), Color.blue(s.col)));
                c.drawRect(Math.round(s.x) - r, Math.round(s.y) - r, Math.round(s.x) + r, Math.round(s.y) + r, px);
            }

            // PURE CINEMATIC CENTERPIECE: ONLY "Re-TAC" (1.50s..5.60s)
            if (t >= 1.50f) {
                float u = clamp01((t - 1.50f) / 0.22f);
                float ease = 1f - (1f - u) * (1f - u);
                int baseY = 104 + Math.round((1f - ease) * -14f);
                int alpha = (int) (clamp01((t - 1.50f) / 0.14f) * 255);

                String[] letters = {"R", "e", "-", "T", "A", "C"};
                int[] lx = {78, 112, 144, 176, 210, 244};
                px.setTypeface(tacTitleFont);
                px.setTextSize(38f);
                px.setTextAlign(Paint.Align.CENTER);

                for (int i = 0; i < letters.length; i++) {
                    boolean isDash = (i == 2);
                    px.setColor(Color.argb(alpha, 8, 8, 11));
                    for (int ox = -2; ox <= 2; ox++) {
                        for (int oy = -2; oy <= 3; oy++) {
                            if (ox != 0 || oy != 0) c.drawText(letters[i], lx[i] + ox, baseY + oy, px);
                        }
                    }
                    if (isDash) {
                        float pulse = 0.5f + 0.5f * (float) Math.sin(t * 5.0f);
                        px.setColor(Color.argb(alpha, (int) (132 + 64 * pulse), (int) (212 - 90 * pulse), 252));
                    } else {
                        px.setColor(Color.argb(alpha, 224, 20, 24));
                    }
                    c.drawText(letters[i], lx[i], baseY, px);
                }

                // Slow pixel blood drips forming off bottom edge of Re-TAC (2.10s+)
                if (t >= 2.10f) {
                    float dtDrip = t - 2.10f;
                    for (int i = 0; i < dripX.length; i++) {
                        int len = Math.min(13, (int) (dtDrip * dripSpd[i]));
                        if (len <= 0) continue;
                        int x = dripX[i];
                        px.setColor(0xFF0A080A); c.drawRect(x - 1, baseY + 2, x + 3, baseY + 3 + len, px);
                        px.setColor(0xFFC41016); c.drawRect(x, baseY + 2, x + 2, baseY + 2 + len, px);
                        px.setColor(0xFFFF363C); c.drawRect(x, baseY + len, x + 1, baseY + 2 + len, px);
                    }
                }
            }

            // Drifting embers / ash
            for (int i = 0; i < ashX.length; i++) {
                int x = ((int) (ashX[i] - t * ashSpd[i]) % PW + PW) % PW;
                int y = BAR_H + (((int) (ashY[i] + t * (ashSpd[i] * 0.4f)) % (ROAD_Y - BAR_H) + (ROAD_Y - BAR_H)) % (ROAD_Y - BAR_H));
                px.setColor((i % 4 == 0) ? 0x99E06838 : 0x55A8A2A8);
                c.drawRect(x, y, x + 1, y + 1, px);
            }
        }

        private void drawCloud(Canvas c, int x, int y, int w, int h) {
            c.drawRect(x + 4, y, x + w - 4, y + h, px);
            c.drawRect(x, y + 2, x + w, y + h - 2, px);
        }
    }
}

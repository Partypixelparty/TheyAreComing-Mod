package com.mod.tac;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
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
 * Authentic They Are Coming (TAC) pixel-art startup cinematic for "Re-TAC".
 *
 * Rendered onto a crisp 320x180 logical pixel-art framebuffer (scaled nearest-neighbor
 * to fullscreen) using the game's actual pixel fonts (Graph-35-pix & DisposableDroidBB),
 * real 2D pixel physics (bullet streak, bouncing brass shell casing, smoke clouds,
 * pixel-sampled shattering letter debris bouncing on asphalt, distant Anomaly-00
 * meteorite over the St. Jude Orphanage silhouette, shambling pixel zombies, and
 * heavy blood-red black-outlined "Re-TAC" logo slam with dripping pixel blood).
 *
 * Runs cleanly before UnityPlayerActivity (zero Unity / FMOD conflict), plays custom
 * 11.20s stereo PCM soundtrack via AudioTrack, and skips cleanly on any tap.
 */
public class ReTaccedIntroActivity extends Activity {
    private static final String TAG = "ReTacIntro";
    public static final String EXTRA_WITH_MOD = "com.mod.tac.EXTRA_WITH_MOD";
    public static final String EXTRA_REPLAY_ONLY = "com.mod.tac.EXTRA_REPLAY_ONLY";

    private static final long DURATION_MS = 11200L;
    private static final long SKIP_GUARD_MS = 350L;
    private static final long SKIP_FADE_MS = 180L;

    private boolean withMod = true;
    private boolean replayOnly = false;
    private volatile boolean finishedHandoff = false;
    private volatile boolean audioStopped = false;

    private AudioTrack audioTrack = null;
    private Thread audioThread = null;
    private TacPixelIntroView introView = null;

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
            introView = new TacPixelIntroView(this);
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
                    ByteArrayOutputStream bos = new ByteArrayOutputStream(1048576);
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

    /* =====================================================================
     * Genuine TAC 320x180 Pixel-Art Engine Cutscene View
     * ===================================================================== */
    private static final class DebrisChunk {
        float x, y, vx, vy;
        int sz, color;
        boolean settled;
    }

    private static final class SmokePuff {
        float x, y, vx, vy, r, life, maxLife;
        int color;
    }

    private final class TacPixelIntroView extends View {
        private static final int PW = 320;
        private static final int PH = 180;
        private static final int ROAD_Y = 148;

        private final long startTimeMs;
        private long lastFrameMs;
        private long skipStartMs = -1L;

        // Logical 320x180 pixel framebuffer blitted nearest-neighbor to screen
        private Bitmap fb;
        private Canvas fc;
        private final Paint px = new Paint();
        private final Paint blitPaint = new Paint();
        private final Rect fbSrc = new Rect(0, 0, PW, PH);
        private final Rect fbDst = new Rect();
        private final Rect spSrc = new Rect();
        private final RectF spDst = new RectF();

        private Typeface tacTitleFont;
        private Typeface tacUiFont;

        // Pre-rendered crisp pixel text bitmaps for exact TAC lettering & real pixel shattering!
        private Bitmap bmpNamePlate; // "Made By" + "Partypixelparty"
        private Bitmap bmpTitan;
        private Bitmap bmpRail;

        // Real 2D physics simulation state
        private boolean shotTriggered = false;
        private boolean skidTriggered = false;
        private boolean shatterTriggered = false;
        private boolean meteorImpactTriggered = false;
        private int lastLetterStamped = -1;

        // Spinning ejected brass shell casing
        private float shellX = -20f, shellY = 82f, shellVx = 0f, shellVy = 0f;
        private boolean shellActive = false;

        private final ArrayList<DebrisChunk> chunks = new ArrayList<>(220);
        private final ArrayList<SmokePuff> smokes = new ArrayList<>(90);

        // Ambient drifting ash
        private final float[] ashX = new float[26];
        private final float[] ashY = new float[26];
        private final float[] ashSpd = new float[26];

        // Distant shuffling pixel zombies along right road edge
        private final float[] zmbX = {314f, 298f, 282f, 328f, 305f};
        private final float[] zmbSpd = {3.2f, 2.5f, 3.8f, 2.9f, 2.2f};

        // Drip lengths under Re-TAC blood-red logo
        private final int[] dripX = {91, 108, 179, 224, 232};
        private final float[] dripSpd = {6.5f, 4.2f, 5.4f, 7.2f, 3.8f};

        private long rngState = 987654321L;

        TacPixelIntroView(Context ctx) {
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
            try {
                tacUiFont = Typeface.createFromAsset(ctx.getAssets(), "intro/tac_ui.ttf");
            } catch (Throwable t) {
                tacUiFont = Typeface.MONOSPACE;
            }

            bmpTitan = loadSprite("intro/titan.png");
            bmpRail = loadSprite("intro/rail.png");
            bmpNamePlate = bakeNameBitmap();

            for (int i = 0; i < ashX.length; i++) {
                ashX[i] = rand01() * PW;
                ashY[i] = rand01() * ROAD_Y;
                ashSpd[i] = 4f + rand01() * 10f;
            }
        }

        private float rand01() {
            rngState = (rngState * 1103515245L + 12345L) & 0x7FFFFFFFL;
            return (rngState % 10000) / 10000f;
        }

        private Bitmap loadSprite(String assetPath) {
            try (InputStream is = getAssets().open(assetPath)) {
                return BitmapFactory.decodeStream(is);
            } catch (Throwable t) {
                return null;
            }
        }

        /** Pre-render crisp black-outlined TAC-font "Partypixelparty" so we can draw it & shatter its real pixels! */
        private Bitmap bakeNameBitmap() {
            Bitmap b = Bitmap.createBitmap(260, 40, Bitmap.Config.ARGB_8888);
            Canvas c = new Canvas(b);
            Paint tp = new Paint();
            tp.setAntiAlias(false);
            tp.setTypeface(tacTitleFont);
            tp.setTextAlign(Paint.Align.CENTER);
            tp.setTextSize(15f);
            float cx = 130f;
            float baseY = 27f;

            // Thick crisp 1px TAC black outline + drop shadow
            tp.setColor(0xFF0A0A0D);
            for (int ox = -1; ox <= 1; ox++) {
                for (int oy = -1; oy <= 2; oy++) {
                    if (ox == 0 && oy == 0) continue;
                    c.drawText("Partypixelparty", cx + ox, baseY + oy, tp);
                }
            }
            // Crisp weathered bone-white fill with subtle top gleam
            tp.setColor(0xFFF2ECE0);
            c.drawText("Partypixelparty", cx, baseY, tp);
            return b;
        }

        private void spawnSmoke(float x, float y, float vx, float vy, float r, float maxLife, int col) {
            if (smokes.size() >= 88) smokes.remove(0);
            SmokePuff s = new SmokePuff();
            s.x = x;
            s.y = y;
            s.vx = vx;
            s.vy = vy;
            s.r = r;
            s.life = 0f;
            s.maxLife = maxLife;
            s.color = col;
            smokes.add(s);
        }

        private void triggerShatter() {
            chunks.clear();
            // Sample actual non-transparent pixels from bmpNamePlate + "Made By" strip!
            int plateX0 = (PW - bmpNamePlate.getWidth()) / 2;
            int plateY0 = 67;
            int step = 2;
            for (int y = 0; y < bmpNamePlate.getHeight(); y += step) {
                for (int x = 0; x < bmpNamePlate.getWidth(); x += step) {
                    int col = bmpNamePlate.getPixel(x, y);
                    if (Color.alpha(col) < 160) continue;
                    // Skip some dark outline pixels so we get ~170 crisp visible chunks
                    if (col == 0xFF0A0A0D && rand01() < 0.55f) continue;
                    if (chunks.size() >= 195) break;
                    DebrisChunk dc = new DebrisChunk();
                    dc.x = plateX0 + x;
                    dc.y = plateY0 + y;
                    float dx = (dc.x - 160f) / 90f;
                    float dy = (dc.y - 84f) / 24f;
                    dc.vx = dx * (42f + rand01() * 58f) + (rand01() - 0.5f) * 34f;
                    dc.vy = dy * 28f - (24f + rand01() * 64f);
                    dc.sz = (rand01() < 0.35f) ? 3 : 2;
                    dc.color = col;
                    dc.settled = false;
                    chunks.add(dc);
                }
            }
            // Add warm amber chunks from "Made By" above
            for (int i = 0; i < 22; i++) {
                DebrisChunk dc = new DebrisChunk();
                dc.x = 132f + i * 2.6f;
                dc.y = 58f + (rand01() - 0.5f) * 4f;
                dc.vx = (dc.x - 160f) * 1.4f + (rand01() - 0.5f) * 30f;
                dc.vy = -(18f + rand01() * 52f);
                dc.sz = 2;
                dc.color = (i % 3 == 0) ? 0xFF141216 : 0xFFE6C88A;
                dc.settled = false;
                chunks.add(dc);
            }
            // Smoke & spark burst along shatter line
            for (int i = 0; i < 24; i++) {
                float sx = 72f + rand01() * 176f;
                float sy = 76f + (rand01() - 0.5f) * 18f;
                spawnSmoke(sx, sy, (rand01() - 0.5f) * 24f, -8f - rand01() * 18f,
                        3f + rand01() * 5f, 0.7f + rand01() * 0.8f,
                        (i % 4 == 0) ? 0xFFD99A48 : 0xFF5A5660);
            }
        }

        void releaseBitmaps() {
            Bitmap[] all = {fb, bmpNamePlate, bmpTitan, bmpRail};
            fb = bmpNamePlate = bmpTitan = bmpRail = null;
            fc = null;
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
                if (SystemClock.uptimeMillis() - startTimeMs >= SKIP_GUARD_MS) {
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

        private void stepPhysics(float t, float dt) {
            // Trigger gunshot at 1.05s
            if (!shotTriggered && t >= 1.05f) {
                shotTriggered = true;
                shellActive = true;
                shellX = 16f;
                shellY = 82f;
                shellVx = 24f;
                shellVy = -68f;
                for (int i = 0; i < 16; i++) {
                    spawnSmoke(4f + rand01() * 16f, 82f + (rand01() - 0.5f) * 10f,
                            18f + rand01() * 45f, -12f + (rand01() - 0.5f) * 24f,
                            3f + rand01() * 4f, 0.6f + rand01() * 0.7f,
                            (i < 5) ? 0xFFE8B454 : 0xFF6A6670);
                }
            }
            // Skid dust when Partypixelparty brakes into center (1.82s)
            if (!skidTriggered && t >= 1.80f) {
                skidTriggered = true;
                for (int i = 0; i < 10; i++) {
                    spawnSmoke(225f + rand01() * 24f, 84f + (rand01() - 0.5f) * 14f,
                            14f + rand01() * 28f, -10f + (rand01() - 0.5f) * 18f,
                            2f + rand01() * 3f, 0.45f + rand01() * 0.45f, 0xFF8C868E);
                }
            }
            // Trigger real pixel shatter at 5.20s
            if (!shatterTriggered && t >= 5.20f) {
                shatterTriggered = true;
                triggerShatter();
            }
            // Trigger Anomaly-00 distant meteorite impact dust at 6.90s
            if (!meteorImpactTriggered && t >= 6.90f) {
                meteorImpactTriggered = true;
                for (int i = 0; i < 14; i++) {
                    spawnSmoke(238f + (rand01() - 0.5f) * 14f, 118f,
                            (rand01() - 0.5f) * 22f, -14f - rand01() * 22f,
                            3f + rand01() * 4f, 0.9f + rand01() * 0.7f,
                            (i % 2 == 0) ? 0xFF9E6CE8 : 0xFF5CE0F0);
                }
            }
            // Letter-by-letter stamp dust for "Re-TAC" (7.45s..7.85s)
            if (t >= 7.45f && lastLetterStamped < 5) {
                int target = Math.min(5, (int) ((t - 7.45f) / 0.08f));
                while (lastLetterStamped < target) {
                    lastLetterStamped++;
                    float lx = 86f + lastLetterStamped * 29f;
                    for (int k = 0; k < 5; k++) {
                        spawnSmoke(lx + (rand01() - 0.5f) * 12f, 102f,
                                (rand01() - 0.5f) * 26f, -6f - rand01() * 14f,
                                2f + rand01() * 3f, 0.45f + rand01() * 0.4f,
                                (lastLetterStamped == 2) ? 0xFF88D8F8 : 0xFF6E6A72);
                    }
                }
            }

            // Update spinning brass shell casing
            if (shellActive) {
                shellVy += 230f * dt;
                shellX += shellVx * dt;
                shellY += shellVy * dt;
                if (shellY >= ROAD_Y + 4f) {
                    shellY = ROAD_Y + 4f;
                    if (Math.abs(shellVy) > 14f) {
                        shellVy = -shellVy * 0.44f;
                        shellVx *= 0.68f;
                    } else {
                        shellVy = 0f;
                        shellVx = 0f;
                    }
                }
            }

            // Update shattered pixel debris chunks
            for (int i = 0; i < chunks.size(); i++) {
                DebrisChunk dc = chunks.get(i);
                if (dc.settled) continue;
                dc.vy += 245f * dt;
                dc.x += dc.vx * dt;
                dc.y += dc.vy * dt;
                float floor = ROAD_Y + 2f + (i % 9);
                if (dc.y >= floor) {
                    dc.y = floor;
                    if (Math.abs(dc.vy) > 18f) {
                        dc.vy = -dc.vy * 0.38f;
                        dc.vx *= 0.62f;
                    } else {
                        dc.vy = 0f;
                        dc.vx *= 0.72f;
                        if (Math.abs(dc.vx) < 2f) {
                            dc.vx = 0f;
                            dc.settled = true;
                        }
                    }
                }
            }

            // Update smoke puffs
            for (int i = smokes.size() - 1; i >= 0; i--) {
                SmokePuff s = smokes.get(i);
                s.life += dt;
                if (s.life >= s.maxLife) {
                    smokes.remove(i);
                    continue;
                }
                s.x += s.vx * dt;
                s.y += s.vy * dt;
                s.vx *= (1f - 1.8f * dt);
                s.r += 2.2f * dt;
            }

            // Update slow zombies after meteorite impact (6.95s+)
            if (t >= 6.95f) {
                for (int i = 0; i < zmbX.length; i++) {
                    zmbX[i] -= zmbSpd[i] * dt;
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

            if (skipStartMs >= 0L && (now - skipStartMs) >= SKIP_FADE_MS) {
                proceedToGame();
                return;
            }
            if (elapsedMs >= DURATION_MS) {
                proceedToGame();
                return;
            }

            stepPhysics(t, dt);

            // Compute discrete pixel camera shake
            int shakeX = 0, shakeY = 0;
            if (t >= 1.05f && t < 1.32f) {
                float u = 1f - (t - 1.05f) / 0.27f;
                shakeX = (int) (Math.sin(t * 140f) * 4f * u);
                shakeY = (int) (Math.cos(t * 110f) * 2.5f * u);
            } else if (t >= 5.20f && t < 5.58f) {
                float u = 1f - (t - 5.20f) / 0.38f;
                shakeX = (int) (Math.sin(t * 120f) * 4.5f * u);
                shakeY = (int) (Math.cos(t * 95f) * 3.5f * u);
            } else if (t >= 6.90f && t < 7.22f) {
                float u = 1f - (t - 6.90f) / 0.32f;
                shakeY = (int) (Math.sin(t * 90f) * 3f * u);
            } else if (t >= 7.45f && t < 8.15f) {
                float u = 1f - (t - 7.45f) / 0.70f;
                shakeY = (int) (Math.sin(t * 155f) * 2.2f * u);
            }

            fc.save();
            fc.translate(shakeX, shakeY);

            // 1. Authentic TAC Dusk/Night Street Background
            drawTacWorld(fc, t);

            // 2. Act 1 & 2 (1.05s..5.20s): Gunshot Flash, Bullet Streak & "Made By / Partypixelparty"
            if (t >= 1.05f && t < 5.20f) {
                drawAct1And2(fc, t);
            }

            // 3. Persistent physical shell casing & shattered pixel letter debris
            drawShellAndDebris(fc, t);

            // 4. Act 4 (6.20s..11.20s): Anomaly-00 Meteorite + Distant Zombies + Special "Re-TAC" Reveal
            if (t >= 6.15f) {
                drawMeteoriteAndZombies(fc, t);
            }
            if (t >= 7.20f) {
                drawReTacShowcase(fc, t);
            }

            // 5. Pixel smoke puffs & drifting ash
            drawSmokeAndAsh(fc, t);

            fc.restore();

            // 6. Subtle TAC pixel "TAP TO SKIP" (tiny crisp pixel text bottom-right)
            if (t >= 0.7f && t < 10.2f) {
                px.setTypeface(tacUiFont);
                px.setTextSize(7f);
                px.setTextAlign(Paint.Align.RIGHT);
                int a = (int) ((0.42f + 0.35f * (float) Math.sin(t * 3.5f)) * 255);
                px.setColor(Color.argb(a, 10, 10, 12));
                fc.drawText("TAP TO SKIP", PW - 7, PH - 5, px);
                px.setColor(Color.argb(a, 200, 194, 184));
                fc.drawText("TAP TO SKIP", PW - 8, PH - 6, px);
            }

            // 7. Smooth Opening Fade-In (0.0..0.65s) & Closing Fade-Out (10.35..11.20s)
            float blackout = 1f - smooth(0.0f, 0.65f, t);
            blackout = Math.max(blackout, smooth(10.35f, 11.12f, t));
            if (skipStartMs >= 0L) {
                blackout = Math.max(blackout, clamp01((now - skipStartMs) / (float) SKIP_FADE_MS));
            }
            if (blackout > 0.005f) {
                px.setStyle(Paint.Style.FILL);
                px.setColor(Color.argb((int) (blackout * 255), 6, 6, 8));
                fc.drawRect(0, 0, PW, PH, px);
            }

            // Blit 320x180 pixel framebuffer to full screen with exact aspect-fill (nearest-neighbor!)
            int sw = getWidth();
            int sh = getHeight();
            screenCanvas.drawColor(0xFF060608);
            float scale = Math.max(sw / (float) PW, sh / (float) PH);
            int dw = Math.round(PW * scale);
            int dh = Math.round(PH * scale);
            int dx = (sw - dw) / 2;
            int dy = (sh - dh) / 2;
            fbDst.set(dx, dy, dx + dw, dy + dh);
            screenCanvas.drawBitmap(fb, fbSrc, fbDst, blitPaint);

            postInvalidateOnAnimation();
        }

        private void drawTacWorld(Canvas c, float t) {
            px.setStyle(Paint.Style.FILL);
            // Banded gritty TAC dusk/night sky (discrete pixel color bands — no smooth gradients!)
            int[] skyCols = {0xFF101118, 0xFF151620, 0xFF1C1B26, 0xFF251F2A, 0xFF32232B, 0xFF3E272B};
            int bandH = 22;
            for (int i = 0; i < skyCols.length; i++) {
                px.setColor(skyCols[i]);
                c.drawRect(0, i * bandH, PW, (i + 1) * bandH, px);
            }
            // Subtle stepped pixel Anomaly-00 horizon glow behind the orphanage after 6.90s impact
            if (t >= 6.88f) {
                float glow = (float) Math.exp(-(t - 6.88f) * 2.2) * 0.72f + 0.16f * smooth(6.90f, 7.60f, t);
                px.setColor(Color.argb((int) (clamp01(glow) * 62), 148, 86, 232));
                c.drawRect(196, 100, 284, 134, px);
                px.setColor(Color.argb((int) (clamp01(glow) * 78), 148, 86, 232));
                c.drawRect(212, 106, 268, 134, px);
                px.setColor(Color.argb((int) (clamp01(glow) * 72), 86, 224, 242));
                c.drawRect(226, 114, 254, 134, px);
            }

            // Slowly drifting blocky pixel clouds
            px.setColor(0xFF21202B);
            int drift = (int) (t * 2.2f);
            drawCloud(c, (34 - drift + 360) % 360 - 20, 24, 46, 8);
            drawCloud(c, (158 - drift / 2 + 360) % 360 - 20, 16, 58, 9);
            drawCloud(c, (268 - drift + 360) % 360 - 20, 32, 42, 7);

            // Distant dark ruined city & St. Jude Orphanage silhouette (y = 84..134)
            px.setColor(0xFF14131A);
            c.drawRect(0, 122, PW, 138, px);
            // Left ruined apartment blocks
            c.drawRect(10, 96, 38, 134, px);
            c.drawRect(44, 106, 68, 134, px);
            c.drawRect(78, 102, 114, 134, px);
            // Distant St. Jude Orphanage (gabled roof + tower spire on right-center x=216..264)
            c.drawRect(216, 104, 264, 134, px);
            c.drawRect(222, 98, 258, 104, px);
            c.drawRect(230, 92, 250, 98, px);
            c.drawRect(236, 82, 244, 92, px); // roof spire
            c.drawRect(239, 75, 241, 82, px);
            // Right industrial warehouse / Foundry stack
            c.drawRect(276, 100, 316, 134, px);
            c.drawRect(284, 86, 292, 100, px);

            // Faint orphanage cellar window (flickers pale violet-cyan after Anomaly-00 impact!)
            boolean anomOn = t >= 6.92f;
            px.setColor(anomOn ? 0xFF8BE8FF : 0xFF42362C);
            c.drawRect(238, 126, 242, 130, px);
            if (anomOn) {
                px.setColor(0x55B878FF);
                c.drawRect(236, 124, 244, 132, px);
            }

            // Silhouette wooden barricade posts & wire fence along sidewalk (y = 132..146)
            px.setColor(0xFF231D1E);
            c.drawRect(0, 134, PW, 148, px);
            px.setColor(0xFF2D2524);
            for (int x = 6; x < PW; x += 28) {
                c.drawRect(x, 128, x + 3, 145, px);
            }
            px.setColor(0xFF1A1618);
            c.drawRect(0, 132, PW, 134, px);
            c.drawRect(0, 138, PW, 140, px);

            // Gritty TAC Pixel Asphalt Road (y = 148..180)
            px.setColor(0xFF4A4448); // concrete curb top
            c.drawRect(0, ROAD_Y - 2, PW, ROAD_Y, px);
            px.setColor(0xFF29272D); // road base
            c.drawRect(0, ROAD_Y, PW, PH, px);
            px.setColor(0xFF222026); // road wear band
            c.drawRect(0, ROAD_Y + 14, PW, PH, px);
            // Faded weathered yellow road dashes
            px.setColor(0xFF8A723A);
            for (int x = 8; x < PW; x += 34) {
                c.drawRect(x, ROAD_Y + 12, x + 16, ROAD_Y + 14, px);
            }
            // Gritty pixel pebbles / asphalt cracks
            px.setColor(0xFF1B191E);
            for (int x = 14; x < PW; x += 23) {
                c.drawRect(x, ROAD_Y + 4 + (x % 9), x + 3, ROAD_Y + 5 + (x % 9), px);
            }
        }

        private void drawCloud(Canvas c, int x, int y, int w, int h) {
            c.drawRect(x + 4, y, x + w - 4, y + h, px);
            c.drawRect(x, y + 2, x + w, y + h - 2, px);
        }

        private void drawAct1And2(Canvas c, float t) {
            // 1. Blocky TAC muzzle flash bursting from left edge (1.05s..1.24s)
            if (t >= 1.05f && t < 1.24f) {
                float fl = 1f - (t - 1.05f) / 0.19f;
                int fw = (int) (46 * fl);
                int fh = (int) (24 * fl);
                px.setColor(0xFFE86A24);
                c.drawRect(0, 86 - fh / 2, fw, 86 + fh / 2, px);
                px.setColor(0xFFF6C644);
                c.drawRect(0, 86 - fh / 3, (int) (fw * 0.72f), 86 + fh / 3, px);
                px.setColor(0xFFFFF8DC);
                c.drawRect(0, 86 - fh / 6, (int) (fw * 0.42f), 86 + fh / 6, px);
            }

            // 2. High-velocity bullet flying left -> right dragging "Partypixelparty" in!
            if (t >= 1.05f && t < 1.92f) {
                float bu = clamp01((t - 1.05f) / 0.62f);
                float bx = -8f + bu * (PW + 64f);
                int by = 86;
                // Glowing amber-white pixel tracer wake
                int wakeLen = (int) (72f * (1f - bu * 0.45f));
                px.setColor(0x66F0A038);
                c.drawRect((int) (bx - wakeLen), by - 2, (int) bx, by + 3, px);
                px.setColor(0xFFFFE680);
                c.drawRect((int) (bx - wakeLen * 0.65f), by - 1, (int) bx, by + 2, px);
                // Crisp pixel bullet projectile
                px.setColor(0xFF0A0A0D);
                c.drawRect((int) bx - 1, by - 2, (int) bx + 9, by + 3, px);
                px.setColor(0xFFE6A844);
                c.drawRect((int) bx, by - 1, (int) bx + 6, by + 2, px);
                px.setColor(0xFFFFF4C8);
                c.drawRect((int) bx + 5, by - 1, (int) bx + 8, by + 2, px);
            }

            // 3. "Partypixelparty" flies in behind bullet with weighty overshoot brake!
            float flyU = clamp01((t - 1.12f) / 0.72f);
            // Smooth ease-out with crisp 6px kinetic overshoot settle
            float eased = 1f - (float) Math.pow(1f - flyU, 3.0);
            float overshoot = (t >= 1.72f && t < 2.05f)
                    ? (float) Math.sin(((t - 1.72f) / 0.33f) * Math.PI) * 5f
                    : 0f;
            float nameCenterX = -135f + eased * (160f + 135f) + overshoot;
            int plateX = Math.round(nameCenterX - bmpNamePlate.getWidth() / 2f);
            int plateY = 67;

            if (flyU > 0.01f && bmpNamePlate != null && !bmpNamePlate.isRecycled()) {
                // Subtle kinetic speed lines while flying in
                if (flyU < 0.92f) {
                    px.setColor(0x88E8D8B0);
                    for (int k = 0; k < 4; k++) {
                        int ly = plateY + 10 + k * 6;
                        c.drawRect(plateX - 24 - k * 6, ly, plateX + 18, ly + 1, px);
                    }
                }
                c.drawBitmap(bmpNamePlate, plateX, plateY, px);
            }

            // 4. "Made By" slightly smaller above "Partypixelparty" (1.92s..5.20s)
            if (t >= 1.92f) {
                float ma = smooth(1.92f, 2.30f, t);
                int my = 62 - Math.round((1f - ma) * 5f);
                int alpha = (int) (ma * 255);
                px.setTypeface(tacUiFont);
                px.setTextSize(10f);
                px.setTextAlign(Paint.Align.CENTER);
                px.setColor(Color.argb(alpha, 10, 10, 13));
                for (int ox = -1; ox <= 1; ox++) {
                    for (int oy = -1; oy <= 1; oy++) {
                        if (ox != 0 || oy != 0) c.drawText("Made By", 160 + ox, my + oy, px);
                    }
                }
                px.setColor(Color.argb(alpha, 232, 206, 148));
                c.drawText("Made By", 160, my, px);
            }

            // 5. Fracture cracks spiderwebbing right before 5.20s shatter (4.85s..5.20s)!
            if (t >= 4.85f) {
                float cr = clamp01((t - 4.85f) / 0.34f);
                int steps = Math.max(2, (int) (cr * 12));
                px.setColor(0xFF0A0A0D);
                int[][] cracks = {
                        {98, 76, 106, 86}, {106, 86, 102, 95}, {132, 74, 140, 84}, {140, 84, 148, 94},
                        {162, 75, 156, 87}, {156, 87, 166, 95}, {190, 76, 198, 86}, {198, 86, 193, 96},
                        {216, 75, 222, 88}, {148, 56, 156, 62}, {168, 56, 174, 62}, {122, 82, 132, 88}
                };
                for (int i = 0; i < Math.min(steps, cracks.length); i++) {
                    c.drawLine(cracks[i][0], cracks[i][1], cracks[i][2], cracks[i][3], px);
                    px.setColor(0xFFE03838);
                    c.drawRect(cracks[i][2], cracks[i][3], cracks[i][2] + 1, cracks[i][3] + 1, px);
                    px.setColor(0xFF0A0A0D);
                }
            }
        }

        private void drawShellAndDebris(Canvas c, float t) {
            px.setStyle(Paint.Style.FILL);
            // Spinning brass shell casing (1.05s+)
            if (shellActive) {
                int sx = Math.round(shellX);
                int sy = Math.round(shellY);
                boolean vertical = (shellVy != 0f) && (((int) (t * 28f)) % 2 == 0);
                int w = vertical ? 2 : 4;
                int h = vertical ? 4 : 2;
                px.setColor(0xFF0A0A0D);
                c.drawRect(sx - 1, sy - 1, sx + w + 1, sy + h + 1, px);
                px.setColor(0xFFE8BE4C);
                c.drawRect(sx, sy, sx + w, sy + h, px);
                px.setColor(0xFFFFF2B0);
                c.drawRect(sx, sy, sx + 1, sy + 1, px);
            }
            // Shattered pixel letter debris bouncing & resting on the asphalt
            for (int i = 0; i < chunks.size(); i++) {
                DebrisChunk dc = chunks.get(i);
                int x = Math.round(dc.x);
                int y = Math.round(dc.y);
                px.setColor(dc.color);
                c.drawRect(x, y, x + dc.sz, y + dc.sz, px);
            }
        }

        private void drawMeteoriteAndZombies(Canvas c, float t) {
            // 1. Off-world Anomaly-00 dark meteorite streaking diagonally toward St. Jude Orphanage (6.20s..6.92s)
            if (t >= 6.20f && t <= 6.94f) {
                float u = clamp01((t - 6.20f) / 0.70f);
                float mx = 312f - u * 72f;
                float my = -6f + u * 116f;
                // Eerie pale violet-cyan pixel contrail
                for (int k = 1; k <= 14; k++) {
                    int tx = Math.round(mx + k * 2.2f);
                    int ty = Math.round(my - k * 3.5f);
                    int a = Math.max(0, 210 - k * 14);
                    px.setColor(Color.argb(a, (k % 2 == 0) ? 168 : 96, (k % 2 == 0) ? 98 : 228, 250));
                    c.drawRect(tx, ty, tx + 2, ty + 2, px);
                }
                // Dark jagged meteorite core
                px.setColor(0xFF1A1624);
                c.drawRect(Math.round(mx) - 2, Math.round(my) - 2, Math.round(mx) + 3, Math.round(my) + 3, px);
                px.setColor(0xFFC8F6FF);
                c.drawRect(Math.round(mx) - 1, Math.round(my) - 1, Math.round(mx) + 1, Math.round(my) + 1, px);
            }

            // 2. Distant pixel zombie silhouettes shambling along the far-right street after 6.95s!
            if (t >= 6.95f) {
                float za = smooth(6.95f, 7.60f, t);
                int bodyCol = Color.argb((int) (za * 255), 18, 17, 22);
                int eyeCol = Color.argb((int) (za * 255), 232, 34, 38);
                for (int i = 0; i < zmbX.length; i++) {
                    int zx = Math.round(zmbX[i]);
                    int zy = ROAD_Y - 12 + (i % 3);
                    int step = ((int) (t * 4.5f + i)) % 2;
                    px.setColor(bodyCol);
                    c.drawRect(zx, zy, zx + 4, zy + 4, px);             // head
                    c.drawRect(zx, zy + 4, zx + 4, zy + 10, px);        // torso
                    c.drawRect(zx - 3, zy + 5, zx, zy + 7, px);         // outstretched arm
                    c.drawRect(zx + step, zy + 10, zx + step + 2, zy + 14, px); // leg 1
                    c.drawRect(zx + 2 - step, zy + 10, zx + 4 - step, zy + 14, px); // leg 2
                    px.setColor(eyeCol);
                    c.drawRect(zx, zy + 1, zx + 1, zy + 2, px);         // glowing red eye
                }
            }
        }

        private void drawReTacShowcase(Canvas c, float t) {
            // 1. Flanking real 2x pixel weapon silhouettes locking into frame behind logo (7.20s+)
            float wU = smooth(7.20f, 7.55f, t);
            if (bmpTitan != null && !bmpTitan.isRecycled()) {
                int tw = 78;
                int th = 20;
                float tx = -80f + wU * (44f + 80f);
                spSrc.set(0, 0, bmpTitan.getWidth(), bmpTitan.getHeight());
                spDst.set(Math.round(tx), 76, Math.round(tx) + tw, 76 + th);
                px.setAlpha((int) (wU * 110));
                c.drawBitmap(bmpTitan, spSrc, spDst, px);
                px.setAlpha(255);
            }
            if (bmpRail != null && !bmpRail.isRecycled()) {
                int rw = 64;
                int rh = 20;
                float rx = PW + 10f - wU * (PW + 10f - 212f);
                spSrc.set(0, 0, bmpRail.getWidth(), bmpRail.getHeight());
                spDst.set(Math.round(rx), 76, Math.round(rx) + rw, 76 + rh);
                px.setAlpha((int) (wU * 110));
                c.drawBitmap(bmpRail, spSrc, spDst, px);
                px.setAlpha(255);
            }

            // 2. Massive iconic blood-red TAC-font "Re-TAC" slamming in letter-by-letter (7.45s+)
            String[] letters = {"R", "e", "-", "T", "A", "C"};
            int[] lx = {82, 114, 144, 174, 206, 238};
            int baseY = 102;

            px.setTypeface(tacTitleFont);
            px.setTextSize(34f);
            px.setTextAlign(Paint.Align.CENTER);

            for (int i = 0; i < letters.length; i++) {
                float lt = 7.45f + i * 0.08f;
                if (t < lt) continue;
                float lu = clamp01((t - lt) / 0.14f);
                int dropY = Math.round((1f - lu) * (1f - lu) * -28f);
                int y = baseY + dropY;
                boolean isDash = (i == 2);

                // Thick 2px pure-black TAC pixel outline + drop shadow
                px.setColor(0xFF08080B);
                for (int ox = -2; ox <= 2; ox++) {
                    for (int oy = -2; oy <= 3; oy++) {
                        if (ox == 0 && oy == 0) continue;
                        c.drawText(letters[i], lx[i] + ox, y + oy, px);
                    }
                }

                // Authentic TAC Blood-Red fill (#E01418), except '-' glows subtle Anomaly-00 violet-cyan!
                if (isDash) {
                    float pulse = 0.5f + 0.5f * (float) Math.sin(t * 5.2f);
                    int r = (int) (130 + 66 * pulse);
                    int g = (int) (210 - 95 * pulse);
                    int b = 252;
                    px.setColor(Color.rgb(r, g, b));
                } else {
                    px.setColor(0xFFE01418);
                }
                c.drawText(letters[i], lx[i], y, px);

                // Subtle 1px weathered steel/crimson gleam across top of letters
                if (!isDash && lu >= 1f) {
                    px.setColor(0x55FF8478);
                    c.drawRect(lx[i] - 8, y - 24, lx[i] + 8, y - 22, px);
                }
            }

            // 3. Slow pixel blood drips forming underneath the blood-red Re-TAC letters (8.05s+)
            if (t >= 8.05f) {
                float dtDrip = t - 8.05f;
                for (int i = 0; i < dripX.length; i++) {
                    int len = Math.min(14, (int) (dtDrip * dripSpd[i]));
                    if (len <= 0) continue;
                    int x = dripX[i];
                    px.setColor(0xFF0A080A);
                    c.drawRect(x - 1, baseY + 2, x + 3, baseY + 3 + len, px);
                    px.setColor(0xFFC41016);
                    c.drawRect(x, baseY + 2, x + 2, baseY + 2 + len, px);
                    px.setColor(0xFFFF363C);
                    c.drawRect(x, baseY + len, x + 1, baseY + 2 + len, px);
                }
            }

            // 4. Clean TAC subtitle bar below "Re-TAC" (8.15s+)
            if (t >= 8.15f) {
                float sa = smooth(8.15f, 8.65f, t);
                int alpha = (int) (sa * 255);
                px.setTypeface(tacUiFont);
                px.setTextSize(10f);
                px.setTextAlign(Paint.Align.CENTER);

                String sub = "THEY ARE COMING // VAULT SITE-09";
                px.setColor(Color.argb(alpha, 8, 8, 10));
                for (int ox = -1; ox <= 1; ox++) {
                    for (int oy = -1; oy <= 1; oy++) {
                        if (ox != 0 || oy != 0) c.drawText(sub, 160 + ox, 127 + oy, px);
                    }
                }
                px.setColor(Color.argb(alpha, 232, 224, 212));
                c.drawText(sub, 160, 127, px);
            }
        }

        private void drawSmokeAndAsh(Canvas c, float t) {
            px.setStyle(Paint.Style.FILL);
            for (int i = 0; i < smokes.size(); i++) {
                SmokePuff s = smokes.get(i);
                float u = s.life / s.maxLife;
                int a = (int) ((1f - u) * 185);
                if (a <= 4) continue;
                int r = Math.max(1, Math.round(s.r));
                int x = Math.round(s.x) - r;
                int y = Math.round(s.y) - r;
                px.setColor(Color.argb(a, Color.red(s.color), Color.green(s.color), Color.blue(s.color)));
                c.drawRect(x, y, x + r * 2, y + r * 2, px);
            }
            // Subtle drifting pixel ash / embers
            for (int i = 0; i < ashX.length; i++) {
                int x = ((int) (ashX[i] - t * ashSpd[i]) % PW + PW) % PW;
                int y = ((int) (ashY[i] + t * (ashSpd[i] * 0.45f)) % ROAD_Y + ROAD_Y) % ROAD_Y;
                px.setColor((i % 5 == 0) ? 0x88E06838 : 0x55A8A2A8);
                c.drawRect(x, y, x + 1, y + 1, px);
            }
        }
    }
}

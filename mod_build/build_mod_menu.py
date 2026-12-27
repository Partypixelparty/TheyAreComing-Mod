# -*- coding: utf-8 -*-
"""Build script for They Are Coming 1.30.1 arm64-v8a MOD MENU APKM."""
import glob, json, os, re, shutil, struct, subprocess, sys, tempfile, zipfile, hashlib

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "mod_build")
ORIG = os.path.join(BUILD, "orig")
MENU = os.path.join(BUILD, "menu")
BASE_DEC = os.path.join(MENU, "base_dec")
STANDALONE_DEC = os.path.join(tempfile.gettempdir(), "tac_re_standalone_dec")
WORK = os.path.join(BUILD, "menu_work")
OUT = os.path.join(ROOT, "mod_out")
APKS_OUT = os.path.join(OUT, "apks")
INSTALL_ONLY_DIR = os.path.join(ROOT, "Install_APK")

def _latest(pattern):
    hits = sorted(glob.glob(pattern), key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r"[.\-_]", os.path.basename(os.path.dirname(p)) + os.path.basename(p))])
    return hits[-1] if hits else None


def _sdk_root():
    for var in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        if os.environ.get(var) and os.path.isdir(os.environ[var]):
            return os.environ[var]
    return os.path.join(os.path.expanduser("~"), "AppData", "Local", "Android", "Sdk")


def _javac():
    if os.environ.get("JAVA_HOME"):
        p = os.path.join(os.environ["JAVA_HOME"], "bin", "javac.exe" if os.name == "nt" else "javac")
        if os.path.exists(p):
            return p
    p = _latest(r"C:\Program Files\Eclipse Adoptium\jdk-2[01]*\bin\javac.exe") or _latest(r"C:\Program Files\Eclipse Adoptium\jdk-1[78]*\bin\javac.exe")
    if p:
        return p
    p = shutil.which("javac")
    if p:
        return p
    return (_latest(r"C:\Program Files\Eclipse Adoptium\jdk-*\bin\javac.exe")
            or _latest(r"C:\Program Files\Java\jdk-*\bin\javac.exe") or "javac")


def _clang():
    roots = [os.environ.get("ANDROID_NDK_HOME"), os.environ.get("ANDROID_NDK_ROOT")]
    for r in roots:
        if r:
            hit = _latest(os.path.join(r, "toolchains", "llvm", "prebuilt", "*", "bin", "clang*"))
            if hit:
                return hit
    return _latest(os.path.join(BUILD, "tools", "android-ndk-*", "toolchains", "llvm", "prebuilt", "*", "bin", "clang.exe")) \
        or _latest(os.path.join(BUILD, "tools", "android-ndk-*", "toolchains", "llvm", "prebuilt", "*", "bin", "clang"))


SDK_ROOT = _sdk_root()
SDK = os.path.dirname(_latest(os.path.join(SDK_ROOT, "build-tools", "*", "zipalign*")) or os.path.join(SDK_ROOT, "build-tools", "x", "zipalign"))
ZIPALIGN = os.path.join(SDK, "zipalign.exe" if os.name == "nt" else "zipalign")
APKSIGNER = os.path.join(SDK, "apksigner.bat" if os.name == "nt" else "apksigner")
APKTOOL = _latest(os.path.join(BUILD, "tools", "apktool*.jar")) or os.path.join(BUILD, "tools", "apktool.jar")
JAVAC = _javac()
D8 = os.path.join(SDK, "d8.bat" if os.name == "nt" else "d8")
ANDROID_JAR = _latest(os.path.join(SDK_ROOT, "platforms", "android-*", "android.jar"))
CLANG = _clang()

KS = os.environ.get("TAC_KEYSTORE", os.path.join(BUILD, "tac_mod.keystore"))
KS_PASS = os.environ.get("TAC_KEYSTORE_PASS", "tacmod123")
KS_ALIAS = os.environ.get("TAC_KEY_ALIAS", "tacmod")


def run(cmd):
    print("RUN:", " ".join(cmd))
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding="utf-8", errors="replace")
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        raise SystemExit(f"command failed ({r.returncode}): {cmd}")
    return r.stdout


def is_sig(name):
    up = name.upper()
    if up == "META-INF/MANIFEST.MF":
        return True
    if up.startswith("META-INF/") and up.endswith((".SF", ".RSA", ".DSA", ".EC")):
        return True
    if name == "stamp-cert-sha256":
        return True
    return False


def repack(src, dst, replacements=None, additions=None):
    replacements = replacements or {}
    additions = additions or {}
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            name = info.filename
            if is_sig(name):
                print("  drop old signature:", name)
                continue
            data = replacements.get(name, zin.read(info))
            zi = zipfile.ZipInfo(name, date_time=info.date_time)
            if name.endswith((".dex", ".so")):
                zi.compress_type = zipfile.ZIP_DEFLATED
            else:
                zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.internal_attr = info.internal_attr
            zi.create_system = info.create_system
            zi.comment = info.comment
            zout.writestr(zi, data)
        for name, (data, compress_type) in additions.items():
            if name in zin.namelist():
                print("  replace addition entry:", name)
            zi = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = compress_type
            zi.external_attr = 0o100644 << 16
            zout.writestr(zi, data)
    print(f"repacked {os.path.basename(src)} -> {os.path.basename(dst)} ({os.path.getsize(dst)} bytes)")


def prepare_standalone_dec(lib_bytes):
    """Decoded base + arm64 libs + Manifest ohne Split-Attribute -> direkt installierbare Einzel-APK."""
    if os.path.isdir(STANDALONE_DEC):
        shutil.rmtree(STANDALONE_DEC, ignore_errors=True)
    shutil.copytree(BASE_DEC, STANDALONE_DEC, dirs_exist_ok=True)

    mpath = os.path.join(STANDALONE_DEC, "AndroidManifest.xml")
    with open(mpath, encoding="utf-8") as f:
        manifest = f.read()
    for attr in [' android:requiredSplitTypes="base__abi"', ' android:splitTypes=""',
                 ' android:isSplitRequired="true"']:
        manifest = manifest.replace(attr, "")
    drop_names = ["com.android.vending.splits.required", "com.android.vending.splits",
                  "com.android.vending.derived.apk.id"]
    lines = manifest.splitlines(keepends=True)
    kept = [ln for ln in lines if not any(('android:name="%s"' % n) in ln for n in drop_names)]
    with open(mpath, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(kept))

    lib_dir = os.path.join(STANDALONE_DEC, "lib", "arm64-v8a")
    os.makedirs(lib_dir, exist_ok=True)
    with zipfile.ZipFile(os.path.join(ORIG, "split_config.arm64_v8a.apk")) as z:
        for name in z.namelist():
            if name.startswith("lib/arm64-v8a/") and name.endswith(".so"):
                with open(os.path.join(STANDALONE_DEC, name), "wb") as f:
                    f.write(z.read(name))
                print("  + lib:", name)
    with open(os.path.join(lib_dir, "libmodtac.so"), "wb") as f:
        f.write(lib_bytes)
    print("  + lib: lib/arm64-v8a/libmodtac.so")


def build_native():
    """Compile the native runtime patch engine (arm64-v8a, 16 KB page aligned)."""
    src = os.path.join(MENU, "native", "modtac.c")
    out = os.path.join(MENU, "native", "libmodtac.so")
    if os.path.exists(out):
        os.remove(out)
    run([CLANG, "--target=aarch64-linux-android23", "-shared", "-fPIC", "-O2", "-fvisibility=hidden",
         "-Wl,-z,max-page-size=16384", "-Wl,--build-id=none",
         "-o", out, src, "-llog", "-ldl"])
    print("libmodtac.so:", os.path.getsize(out), "bytes")
    return out


def build_java_and_base():
    """Java komplett (inkl. Inner Classes) -> classes.dex, danach base_dec mit apktool bauen."""
    src_dir = os.path.join(MENU, "src", "com", "mod", "tac")
    classes_dir = os.path.join(MENU, "classes")
    dex_dir = os.path.join(MENU, "dex")
    java_files = sorted(glob.glob(os.path.join(src_dir, "*.java")))
    if not java_files:
        raise SystemExit("no java sources in " + src_dir)
    if os.path.isdir(classes_dir):
        for f in glob.glob(os.path.join(classes_dir, "**", "*.class"), recursive=True):
            os.remove(f)
    os.makedirs(classes_dir, exist_ok=True)
    run([JAVAC, "-source", "8", "-target", "8", "-encoding", "UTF-8",
         "-cp", ANDROID_JAR, "-d", classes_dir] + java_files)
    class_files = sorted(glob.glob(os.path.join(classes_dir, "**", "*.class"), recursive=True))
    for c in class_files:
        print("  class:", os.path.relpath(c, classes_dir))
    if os.path.isdir(dex_dir):
        for f in glob.glob(os.path.join(dex_dir, "*")):
            os.remove(f)
    os.makedirs(dex_dir, exist_ok=True)
    run(["cmd", "/c", D8, "--min-api", "23", "--lib", ANDROID_JAR,
         "--output", dex_dir] + class_files)
    out_dex = os.path.join(dex_dir, "classes.dex")
    if not os.path.exists(out_dex):
        raise SystemExit("classes.dex missing after d8")
    print("classes.dex:", os.path.getsize(out_dex), "bytes")
    base_unsigned = os.path.join(MENU, "base_menu_unsigned.apk")
    if os.path.exists(base_unsigned):
        os.remove(base_unsigned)
    run(["java", "-jar", APKTOOL, "b", BASE_DEC, "-o", base_unsigned])
    return out_dex, base_unsigned


CUSTOM_DATA_DIR = os.path.join(BUILD, "custom_assets", "assets", "bin", "Data")
INTRO_ASSETS_DIR = os.path.join(ROOT, "intro", "assets")


def load_intro_assets():
    """Load Re-TACCED cinematic intro audio (.wav stored uncompressed) and pixel-art sprites."""
    additions = {}
    if not os.path.isdir(INTRO_ASSETS_DIR):
        print("  (no intro/assets directory; skipping intro assets)")
        return additions
    for fn in sorted(os.listdir(INTRO_ASSETS_DIR)):
        fp = os.path.join(INTRO_ASSETS_DIR, fn)
        if not os.path.isfile(fp):
            continue
        zip_name = f"assets/intro/{fn}"
        data = open(fp, "rb").read()
        ctype = zipfile.ZIP_STORED if fn.endswith((".wav", ".ogg", ".mp3")) else zipfile.ZIP_DEFLATED
        additions[zip_name] = (data, ctype)
        print(f"  + add intro asset:      {zip_name} ({len(data)} bytes, {'stored' if ctype == 0 else 'deflated'})")
    return additions


def load_custom_assets():
    """Load generated Tactical Arsenal Pack assets (globalgamemanagers replacement + new item/prefab files)."""
    replacements = {}
    additions = {}
    if not os.path.isdir(CUSTOM_DATA_DIR):
        print("  (no custom_assets directory; skipping custom items)")
        return replacements, additions
    for fn in sorted(os.listdir(CUSTOM_DATA_DIR)):
        fp = os.path.join(CUSTOM_DATA_DIR, fn)
        if not os.path.isfile(fp):
            continue
        zip_name = f"assets/bin/Data/{fn}"
        data = open(fp, "rb").read()
        if fn == "globalgamemanagers":
            replacements[zip_name] = data
            print(f"  * replace custom asset: {zip_name} ({len(data)} bytes)")
        else:
            ctype = zipfile.ZIP_STORED if fn.endswith(".resource") else zipfile.ZIP_DEFLATED
            additions[zip_name] = (data, ctype)
            print(f"  + add custom asset:     {zip_name} ({len(data)} bytes, {'stored' if ctype == 0 else 'deflated'})")
    return replacements, additions


def main():
    for d in [WORK, OUT, APKS_OUT]:
        os.makedirs(d, exist_ok=True)

    print("=== 0a. compile native mod engine ===")
    build_native()

    print("=== 0b. compile java + build base apk ===")
    build_java_and_base()

    base_unsigned = os.path.join(MENU, "base_menu_unsigned.apk")
    dex_path = os.path.join(MENU, "dex", "classes.dex")
    lib_path = os.path.join(MENU, "native", "libmodtac.so")
    for p in [base_unsigned, dex_path, lib_path]:
        if not os.path.exists(p):
            raise SystemExit(f"missing build input: {p}")

    print("=== 0c. load custom item assets (Tactical Arsenal Pack) + Re-TACCED intro ===")
    custom_repl, custom_add = load_custom_assets()
    intro_add = load_intro_assets()
    custom_add.update(intro_add)

    print("=== 1. repack base with classes3.dex + custom items ===")
    with open(dex_path, "rb") as f:
        dex_bytes = f.read()
    base_packed = os.path.join(WORK, "base_packed.apk")
    base_add = dict(custom_add)
    base_add["classes3.dex"] = (dex_bytes, zipfile.ZIP_DEFLATED)
    repack(base_unsigned, base_packed, replacements=custom_repl, additions=base_add)

    print("=== 2. repack split with libmodtac.so (libil2cpp.so bleibt ORIGINAL) ===")
    with open(lib_path, "rb") as f:
        lib_bytes = f.read()
    split_packed = os.path.join(WORK, "split_packed.apk")
    repack(
        os.path.join(ORIG, "split_config.arm64_v8a.apk"),
        split_packed,
        additions={"lib/arm64-v8a/libmodtac.so": (lib_bytes, zipfile.ZIP_DEFLATED)},
    )

    # verify split libil2cpp.so is still original
    orig_lib = open(os.path.join(ORIG, "libil2cpp.so"), "rb").read()
    with zipfile.ZipFile(split_packed) as z:
        cur_lib = z.read("lib/arm64-v8a/libil2cpp.so")
        assert cur_lib == orig_lib, "libil2cpp.so in split is not identical to original!"
    print("libil2cpp.so in split == original (unpatched)")

    print("=== 3. zipalign ===")
    base_aligned = os.path.join(WORK, "base_aligned.apk")
    split_aligned = os.path.join(WORK, "split_aligned.apk")
    run([ZIPALIGN, "-f", "-P", "16", "4", base_packed, base_aligned])
    run([ZIPALIGN, "-f", "-P", "16", "4", split_packed, split_aligned])

    print("=== 4. sign with existing keystore ===")
    if not os.path.exists(KS):
        raise SystemExit("keystore missing: " + KS)
    base_signed = os.path.join(WORK, "base_signed.apk")
    split_signed = os.path.join(WORK, "split_signed.apk")
    for inp, outp in [(base_aligned, base_signed), (split_aligned, split_signed)]:
        if os.path.exists(outp):
            os.remove(outp)
        run(["cmd", "/c", APKSIGNER, "sign",
             "--ks", KS, "--ks-key-alias", KS_ALIAS,
             "--ks-pass", f"pass:{KS_PASS}", "--key-pass", f"pass:{KS_PASS}",
             "--min-sdk-version", "23",
             "--v1-signing-enabled", "true",
             "--v2-signing-enabled", "true",
             "--v3-signing-enabled", "true",
             "--out", outp, inp])

    print("=== 5. verify ===")
    for apk in [base_signed, split_signed]:
        run([ZIPALIGN, "-c", "-P", "16", "4", apk])
        out = run(["cmd", "/c", APKSIGNER, "verify", "--verbose", "--print-certs",
                   "--min-sdk-version", "23", apk])
        if "Verified using v2 scheme (APK Signature Scheme v2): true" not in out:
            raise SystemExit("v2 verification missing for " + apk)
        if "Verified using v3 scheme (APK Signature Scheme v3): true" not in out:
            raise SystemExit("v3 verification missing for " + apk)

    print("=== 6. extra content checks ===")
    with zipfile.ZipFile(base_signed) as z:
        names = z.namelist()
        for req in ["classes.dex", "classes2.dex", "classes3.dex", "resources.arsc", "AndroidManifest.xml"]:
            assert req in names, "missing in base: " + req
        assert z.getinfo("resources.arsc").compress_type == 0, "resources.arsc not stored"
        print("base content OK (classes3.dex =", len(dex_bytes), "bytes)")
    with zipfile.ZipFile(split_signed) as z:
        names = z.namelist()
        assert "lib/arm64-v8a/libmodtac.so" in names, "libmodtac.so missing in split"
        assert "lib/arm64-v8a/libil2cpp.so" in names
        assert z.read("lib/arm64-v8a/libil2cpp.so") == orig_lib
        print("split content OK (libmodtac.so =", len(lib_bytes), "bytes)")

    print("=== 6b. standalone universal APK (direkt installierbar, arm64-v8a) ===")
    prepare_standalone_dec(lib_bytes)
    standalone_unsigned = os.path.join(MENU, "base_standalone_unsigned.apk")
    if os.path.exists(standalone_unsigned):
        os.remove(standalone_unsigned)
    run(["java", "-jar", APKTOOL, "b", STANDALONE_DEC, "-o", standalone_unsigned])

    standalone_packed = os.path.join(WORK, "standalone_packed.apk")
    sa_add = dict(custom_add)
    sa_add["classes3.dex"] = (dex_bytes, zipfile.ZIP_DEFLATED)
    repack(standalone_unsigned, standalone_packed, replacements=custom_repl, additions=sa_add)
    standalone_aligned = os.path.join(WORK, "standalone_aligned.apk")
    run([ZIPALIGN, "-f", "-P", "16", "4", standalone_packed, standalone_aligned])
    standalone_signed = os.path.join(OUT, "TheyAreComing_1.30.1_Mod.apk")
    if os.path.exists(standalone_signed):
        os.remove(standalone_signed)
    run(["cmd", "/c", APKSIGNER, "sign",
         "--ks", KS, "--ks-key-alias", KS_ALIAS,
         "--ks-pass", f"pass:{KS_PASS}", "--key-pass", f"pass:{KS_PASS}",
         "--min-sdk-version", "23",
         "--v1-signing-enabled", "true",
         "--v2-signing-enabled", "true",
         "--v3-signing-enabled", "true",
         "--out", standalone_signed, standalone_aligned])
    run([ZIPALIGN, "-c", "-P", "16", "4", standalone_signed])
    out = run(["cmd", "/c", APKSIGNER, "verify", "--verbose", "--print-certs",
               "--min-sdk-version", "23", standalone_signed])
    if "Verified using v2 scheme (APK Signature Scheme v2): true" not in out:
        raise SystemExit("v2 verification missing for standalone APK")
    with zipfile.ZipFile(standalone_signed) as z:
        names = z.namelist()
        for req in ["classes.dex", "classes2.dex", "classes3.dex", "resources.arsc", "AndroidManifest.xml",
                    "lib/arm64-v8a/libil2cpp.so", "lib/arm64-v8a/libunity.so",
                    "lib/arm64-v8a/libmain.so", "lib/arm64-v8a/lib_burst_generated.so",
                    "lib/arm64-v8a/libmodtac.so"]:
            assert req in names, "missing in standalone: " + req
        assert z.read("lib/arm64-v8a/libil2cpp.so") == orig_lib, "standalone libil2cpp not original"
        assert z.read("lib/arm64-v8a/libmodtac.so") == lib_bytes, "standalone libmodtac mismatch"
        for zname in list(custom_repl.keys()) + list(custom_add.keys()):
            assert zname in names, "missing custom asset in standalone: " + zname
        print(f"standalone content OK (libs + libmodtac.so = {len(lib_bytes)} bytes + {len(custom_add)} custom item assets)")
    print("STANDALONE APK:", standalone_signed, os.path.getsize(standalone_signed), "bytes")
    print("STANDALONE SHA256:", hashlib.sha256(open(standalone_signed, "rb").read()).hexdigest())

    # Clean dedicated folder that always holds ONLY the single installable APK.
    os.makedirs(INSTALL_ONLY_DIR, exist_ok=True)
    for entry in os.listdir(INSTALL_ONLY_DIR):
        p = os.path.join(INSTALL_ONLY_DIR, entry)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
    install_apk = os.path.join(INSTALL_ONLY_DIR, os.path.basename(standalone_signed))
    shutil.copyfile(standalone_signed, install_apk)
    print("INSTALL_APK ONLY:", install_apk)

    print("=== 7. copy outputs + APKM bundle ===")
    shutil.copyfile(base_signed, os.path.join(APKS_OUT, "base.apk"))
    shutil.copyfile(split_signed, os.path.join(APKS_OUT, "split_config.arm64_v8a.apk"))

    with open(os.path.join(ORIG, "info.json"), encoding="utf-8") as f:
        info = json.load(f)
    info["apk_title"] = "They Are Coming Zombie Defense 1.30.1 (Mod Overlay)"
    info["release_title"] = "They Are Coming Zombie Defense 1.30.1 (Mod Overlay)"
    info["variant"] = "(arm64-v8a) (nodpi) (Android 6.0+) [Mod Overlay]"
    info["arches"] = ["arm64-v8a"]
    info_bytes = json.dumps(info, indent=4, ensure_ascii=False).encode("utf-8")

    apkm_path = os.path.join(OUT, "TheyAreComing_1.30.1_modmenu_arm64.apkm")
    with zipfile.ZipFile(apkm_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("info.json", info_bytes)
        z.write(os.path.join(ORIG, "icon.png"), "icon.png")
        z.write(base_signed, "base.apk")
        z.write(split_signed, "split_config.arm64_v8a.apk")

    print("APKM:", apkm_path, os.path.getsize(apkm_path), "bytes")
    print("SHA256:", hashlib.sha256(open(apkm_path, "rb").read()).hexdigest())
    print("DONE")


if __name__ == "__main__":
    main()

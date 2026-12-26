# -*- coding: utf-8 -*-
"""Extract genuine Font assets and title/background color references from orig/base.apk."""
import io, os, zipfile, UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
OUT = os.path.join(ROOT, "workflow", "cache", "tac_fonts")
os.makedirs(OUT, exist_ok=True)

z = zipfile.ZipFile(APK)
data_files = [n for n in z.namelist() if n.startswith("assets/bin/Data/")]
print("Data files:", len(data_files))

# Combine split files
grouped = {}
for n in data_files:
    if ".split" in n:
        base = n.split(".split")[0]
        grouped.setdefault(base, []).append(n)
    else:
        grouped[n] = [n]

fonts_found = []
tex_hits = []
for base, parts in sorted(grouped.items()):
    if base.endswith((".resS", ".resource", "boot.config", "RuntimeInitializeOnLoads.json", "ScriptingAssemblies.json")):
        continue
    parts.sort(key=lambda s: int(s.split(".split")[1]) if ".split" in s else -1)
    raw = b"".join(z.read(p) for p in parts)
    try:
        env = UnityPy.load(io.BytesIO(raw))
    except Exception:
        continue
    for o in env.objects:
        if o.type.name == "Font":
            f = o.read()
            name = getattr(f, "m_Name", "unknown")
            fdata = bytes(getattr(f, "m_FontData", b"") or b"")
            ext = ".ttf"
            if fdata[:4] == b"OTTO":
                ext = ".otf"
            print(f"FONT: {name:32s} size={len(fdata):8d} from {os.path.basename(base)}")
            if len(fdata) > 100:
                outp = os.path.join(OUT, f"{name}{ext}")
                with open(outp, "wb") as fp:
                    fp.write(fdata)
                fonts_found.append(outp)
        elif o.type.name == "Texture2D":
            tt = o.read_typetree()
            nm = tt.get("m_Name", "")
            low = nm.lower()
            if any(k in low for k in ("logo", "title", "bg", "back", "sky", "road", "ground", "city", "street", "menu", "splash", "house", "orphan")):
                w, h = tt.get("m_Width", 0), tt.get("m_Height", 0)
                print(f"TEX:  {nm:36s} {w}x{h} from {os.path.basename(base)}")
                if w > 0 and h > 0 and len(tex_hits) < 12:
                    try:
                        im = o.read().image.convert("RGBA")
                        im.save(os.path.join(OUT, f"tex_{nm}.png"))
                        tex_hits.append((base, o.path_id, nm))
                    except Exception:
                        pass

print(f"\nSaved {len(fonts_found)} fonts to {OUT}")

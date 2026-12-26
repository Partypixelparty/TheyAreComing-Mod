# -*- coding: utf-8 -*-
import struct, zipfile, zlib
import UnityPy

z = zipfile.ZipFile(r"mod_build\orig\base.apk")
ggm = UnityPy.load(z.read("assets/bin/Data/globalgamemanagers"))
sf = list(ggm.files.values())[0]
rm = [o for o in ggm.objects if o.type.name == "ResourceManager"][0].read_typetree()
cmap = dict(rm["m_Container"])

atlas = UnityPy.load(z.read("assets/bin/Data/f82e09f3a5d69a74482c7ada06376c72"))
aobjs = {o.path_id: o for o in atlas.objects}

anim_raw = z.read("assets/bin/Data/e94ba2f86cb459b4c8a8e592191d86e9")
ac = [o for o in UnityPy.load(anim_raw).objects if o.type.name == "AnimatorController"][0].read_typetree()
tos = dict(ac["m_TOS"])

keys = ("items/p90", "items/mac11", "items/barrettm107", "items/vss", "items/aa12", "items/aug")
for k in keys:
    e = cmap[k]
    ipath = sf.externals[e["m_FileID"] - 1].path
    ienv = UnityPy.load(z.read(f"assets/bin/Data/{ipath}"))
    isf = list(ienv.files.values())[0]
    ppath = isf.externals[2].path
    penv = UnityPy.load(z.read(f"assets/bin/Data/{ppath}"))
    pobjs = {o.path_id: o for o in penv.objects}
    psf = list(penv.files.values())[0]
    root_name = "?"
    for o in penv.objects:
        if o.type.name == "GameObject":
            tt = o.read_typetree()
            for c in tt["m_Component"]:
                co = pobjs[c["component"]["m_PathID"]]
                if co.type.name == "Transform" and co.read_typetree()["m_Father"]["m_PathID"] == 0:
                    root_name = tt["m_Name"]
    srs = []
    for o in penv.objects:
        if o.type.name == "SpriteRenderer":
            st = o.read_typetree()
            gn = pobjs[st["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
            spid = st["m_Sprite"]["m_PathID"]
            if gn in ("Sprite", "Magazine", "Cock") and spid in aobjs:
                stt = aobjs[spid].read_typetree()
                r = stt["m_Rect"]
                srs.append((gn, spid, stt["m_Name"], int(r["width"]), int(r["height"])))
    # Check weapon MB fireAudio PPtr (0x78) and autoCocking (0x98? check offset)
    wmbs = [o for o in penv.objects if o.type.name == "MonoBehaviour" and struct.unpack_from("<q", o.get_raw_data(), 20)[0] == 1118]
    wlen = len(wmbs[0].get_raw_data()) if wmbs else -1
    # Check animator states matching root_name
    mag_s = [nm for nm in tos.values() if nm == f"Magazine{root_name}"]
    ck_s = [nm for nm in tos.values() if nm == f"Cock{root_name}"]
    auds = [(o.path_id, o.read_typetree()["m_audioClip"]) for o in penv.objects if o.type.name == "AudioSource"]
    # Check which external is GunShot* (fireAudio)
    fa_fid, fa_pid = None, None
    if wmbs:
        wrd = wmbs[0].get_raw_data()
        # In Weapon serialized MB, find AudioClip PPtrs by scanning externals
        gun_exts = []
        for idx, ext in enumerate(psf.externals, 1):
            try:
                ee = UnityPy.load(z.read(f"assets/bin/Data/{ext.path}"))
                for eo in ee.objects:
                    if eo.type.name == "AudioClip":
                        nm = eo.read_typetree()["m_Name"]
                        if "shot" in nm.lower() or "fire" in nm.lower() or "gun" in nm.lower():
                            if "mag" not in nm.lower() and "shell" not in nm.lower():
                                gun_exts.append((idx, nm, ext.path[:8]))
            except Exception:
                pass
    # Also find Animator external
    anim_ok = any(e.path == "e94ba2f86cb459b4c8a8e592191d86e9" for e in psf.externals)
    print(f"\n=== {k} root={root_name!r} wlen={wlen} anim_ok={anim_ok} mag={mag_s} cock={ck_s} ===")
    print("  sprites:", srs)
    print("  gun_audio:", gun_exts)
    print("  audio_sources:", auds)

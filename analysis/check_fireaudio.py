# -*- coding: utf-8 -*-
"""Check fireAudio (0xA4), AudioSource.m_audioClip, BulletShell sprite PathIDs, Magazine sprite PathIDs,
and all SpriteRenderer sprites on all 10 custom weapon Items and Prefabs!"""
import json, os, struct, zipfile
import UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUSTOM_DATA = os.path.join(ROOT, "mod_build", "custom_assets", "assets", "bin", "Data")
BASE_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
from gen_custom_items import ATLAS_SPRITES

z = zipfile.ZipFile(BASE_APK)
ms = json.load(open(os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json"), encoding="utf-8"))

for m in ms:
    pe = UnityPy.load(open(os.path.join(CUSTOM_DATA, m["prefab_file"]), "rb").read())
    psf = list(pe.files.values())[0]
    exts = [e.path for e in psf.externals]
    pobjs = {o.path_id: o for o in pe.objects}

    fire_ok = False
    fire_info = ""
    sr_list = []
    as_clips = []
    for o in pe.objects:
        if o.type.name == "MonoBehaviour":
            rd = o.get_raw_data()
            if struct.unpack_from("<q", rd, 20)[0] == 1118:
                fid, pid = struct.unpack_from("<iq", rd, 0xA4)
                ep = exts[fid - 1] if 1 <= fid <= len(exts) else "NONE"
                fire_ok = (ep == m["audio_file"])
                fire_info = f"fid={fid} ({ep[:10]} == {m['audio_file'][:10]}: {fire_ok})"
        elif o.type.name == "SpriteRenderer":
            tt = o.read_typetree()
            go_nm = pobjs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
            sfid = tt["m_Sprite"]["m_FileID"]
            spid = tt["m_Sprite"]["m_PathID"]
            sext = exts[sfid - 1][:8] if 1 <= sfid <= len(exts) else "0"
            in_custom = spid in ATLAS_SPRITES and sext == m["atlas_file"][:8]
            sr_list.append(f"{go_nm}:({sext},pid={spid},cust={in_custom})")
        elif o.type.name == "AudioSource":
            tt = o.read_typetree()
            go_nm = pobjs[tt["m_GameObject"]["m_PathID"]].read_typetree()["m_Name"]
            cfid = tt["m_audioClip"]["m_FileID"]
            cext = exts[cfid - 1][:8] if 1 <= cfid <= len(exts) else "0"
            as_clips.append(f"{go_nm}:{cext}")

    print(f"{m['go_name']:12s} | fireAudio: {fire_info}")
    print(f"             | SRs: {', '.join(sr_list)}")
    print(f"             | AudioSources: {', '.join(as_clips)}")

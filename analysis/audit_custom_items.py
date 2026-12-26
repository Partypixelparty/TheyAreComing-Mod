# -*- coding: utf-8 -*-
import json, os, struct, zipfile
import UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG_APK = os.path.join(ROOT, "mod_build", "orig", "base.apk")
CUSTOM_DIR = os.path.join(ROOT, "mod_build", "custom_assets", "assets", "bin", "Data")
MANIFEST = json.load(open(os.path.join(ROOT, "mod_build", "custom_assets", "manifest.json")))

z = zipfile.ZipFile(ORIG_APK)
o_ggm = UnityPy.load(z.read("assets/bin/Data/globalgamemanagers"))
n_ggm = UnityPy.load(open(os.path.join(CUSTOM_DIR, "globalgamemanagers"), "rb").read())
o_sf = list(o_ggm.files.values())[0]
n_sf = list(n_ggm.files.values())[0]

# 1. Verify ALL other objects in globalgamemanagers are byte-identical!
o_objs = {o.path_id: o for o in o_ggm.objects}
n_objs = {o.path_id: o for o in n_ggm.objects}
assert set(o_objs.keys()) == set(n_objs.keys()), "Object path_id mismatch!"
diffs = []
for pid in sorted(o_objs):
    ob, nb = o_objs[pid].get_raw_data(), n_objs[pid].get_raw_data()
    if ob != nb:
        diffs.append((pid, o_objs[pid].type.name, len(ob), len(nb)))
print("globalgamemanagers object diffs (should be ONLY ResourceManager):", diffs)

# 2. Check FileIdentifier fields
o_rm = [o for o in o_ggm.objects if o.type.name == "ResourceManager"][0].read_typetree()
scarh_fid = dict(o_rm["m_Container"])["items/scarh"]["m_FileID"]
fi0 = o_sf.externals[scarh_fid - 1]
print("orig scarh FileIdentifier:", fi0.path, fi0.type, fi0.guid.hex(), fi0.temp_empty)
for m in MANIFEST:
    fi = n_sf.externals[m["ggm_fid"] - 1]
    print(f"new  {m['res_key']:14s} fid={m['ggm_fid']} path={fi.path} type={fi.type} guid={fi.guid.hex()}")

# 3. Check if m_DependentAssets contains scarh_fid or prefab paths
dep_hits = [d for d in o_rm["m_DependentAssets"] if d["m_Object"]["m_FileID"] == scarh_fid]
print("m_DependentAssets hits for scarh item fid:", len(dep_hits), dep_hits[:2])

# Check if prefab fileIDs (like a44bc3aa...) are in globalgamemanagers.externals
ext_paths = {e.path: i+1 for i, e in enumerate(o_sf.externals)}
print("orig scarh prefab in ggm externals?:", ext_paths.get("a44bc3aaafa1fe84f826e02acc027e82"))
print("orig turret prefab in ggm externals?:", ext_paths.get("bd0de09badedf624ab8a7f6e98894720"))
print("orig roadblock2 prefab in ggm externals?:", ext_paths.get("4536ff8d2238f754b87bd32ed6f93600"))

# 4. Check item & prefab stats read back from generated files
def read_str(buf, off):
    ln = struct.unpack_from("<i", buf, off)[0]
    s = buf[off + 4 : off + 4 + ln].decode("utf-8")
    off = (off + 4 + ln + 3) & ~3
    return s, off

print("\n=== Verifying generated custom items ===")
for m in MANIFEST:
    i_env = UnityPy.load(open(os.path.join(CUSTOM_DIR, m["item_file"]), "rb").read())
    i_sf = list(i_env.files.values())[0]
    p_env = UnityPy.load(open(os.path.join(CUSTOM_DIR, m["prefab_file"]), "rb").read())
    mb = [o for o in i_env.objects if o.type.name == "MonoBehaviour"][0].get_raw_data()
    mn, pos = read_str(mb, 28)
    ti, pos = read_str(mb, pos)
    cost, ba, ua, sh = struct.unpack_from("<iiiB", mb, pos); pos += 16
    wt, tp, tu = struct.unpack_from("<fiB", mb, pos); pos += 12
    pf_fid, pf_pid, rq_fid, rq_pid = struct.unpack_from("<iqiq", mb, pos); pos += 24
    ds, pos = read_str(mb, pos)
    lim, qty, pri = struct.unpack_from("<iii", mb, pos); pos += 12
    assert pos == len(mb)
    assert i_sf.externals[pf_fid - 1].path == m["prefab_file"]
    # Check GO name matches
    go_names = [o.read_typetree()["m_Name"] for o in i_env.objects if o.type.name == "GameObject" and o.path_id == 1]
    extra = ""
    for po in p_env.objects:
        if po.type.name == "MonoBehaviour":
            prd = po.get_raw_data()
            spid = struct.unpack_from("<q", prd, 20)[0]
            if spid == 1118:
                dmg, rec, shk = struct.unpack_from("<fff", prd, 0xE4)
                cap = struct.unpack_from("<i", prd, 0xF0)[0]
                auto = prd[0xF4]
                rel, rpm, pen, stp = struct.unpack_from("<ffff", prd, 0xF8)
                brst = struct.unpack_from("<i", prd, 0x108)[0]
                rng = struct.unpack_from("<f", prd, 0x10C)[0]
                extra = f"dmg={dmg} cap={cap} auto={auto} rpm={rpm} pen={pen} brst={brst} rng={rng} rel={rel:.1f}"
            elif spid == 605:
                hp = struct.unpack_from("<f", prd, 0x20)[0]
                extra = f"hp={hp}"
    print(f"  OK {m['res_key']:14s} go={go_names[0]!r:10s} '{ti}' ${cost} day={ba} type={tp} tur={tu} qty={qty} lim={lim} req=({rq_fid},{rq_pid}) | {extra}")

# 5. Check m_Container ordering & custom key uniqueness
n_rm = [o for o in n_ggm.objects if o.type.name == "ResourceManager"][0].read_typetree()
keys = [k for k, _ in n_rm["m_Container"]]
o_keys = [k for k, _ in o_rm["m_Container"]]
for m in MANIFEST:
    assert keys.count(m["res_key"]) == 1, f"bad count for {m['res_key']}"
    assert n_sf.externals[m["ggm_prefab_fid"] - 1].path == m["prefab_file"]
    dh = [d for d in n_rm["m_DependentAssets"] if d["m_Object"]["m_FileID"] in (m["ggm_fid"], m["ggm_prefab_fid"])]
    assert len(dh) == m["deps_added"] > 0, f"dep mismatch for {m['res_key']}"
print("\norig m_Container strictly sorted?:", o_keys == sorted(o_keys))
print("new  m_Container strictly sorted?:", keys == sorted(keys))
print("ALL custom items, prefabs, externals, and ResourceManager dependency graphs VERIFIED!")

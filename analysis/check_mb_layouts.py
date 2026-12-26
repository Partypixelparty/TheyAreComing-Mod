# -*- coding: utf-8 -*-
import struct, zipfile
import UnityPy

APK = r"mod_build\orig\base.apk"
z = zipfile.ZipFile(APK)
ggm = z.read("assets/bin/Data/globalgamemanagers")
env = UnityPy.load(ggm)
f = list(env.files.values())[0]
rm = [o for o in env.objects if o.type.name == "ResourceManager"][0].read_typetree()

def dump_mb_bytes(item_key, script_pid_filter=None):
    for k, v in rm["m_Container"]:
        if k != item_key:
            continue
        ipath = f.externals[v["m_FileID"] - 1].path
        isf = list(UnityPy.load(z.read(f"assets/bin/Data/{ipath}")).files.values())[0]
        ppath = isf.externals[2].path
        psub = UnityPy.load(z.read(f"assets/bin/Data/{ppath}"))
        print(f"\n=== {item_key} prefab={ppath} ===")
        for o in psub.objects:
            if o.type.name == "MonoBehaviour":
                rd = o.get_raw_data()
                spid = struct.unpack_from("<q", rd, 20)[0]
                if script_pid_filter is None or spid in script_pid_filter:
                    print(f"  MB pid={o.path_id} script={spid} len={len(rd)}")
                    for off in range(28, min(len(rd) - 3, 290), 4):
                        fv = struct.unpack_from("<f", rd, off)[0]
                        iv = struct.unpack_from("<i", rd, off)[0]
                        if (0.01 < abs(fv) < 50000 and fv == fv) or (0 < iv < 50000):
                            print(f"    +{off:3d} (0x{off:03x}): i={iv:6d} f={fv:10.3f}")

dump_mb_bytes("items/ks23", {1118})
dump_mb_bytes("items/m249", {1118})
dump_mb_bytes("items/srsa2", {1118})
dump_mb_bytes("items/roadblock2", {605})
dump_mb_bytes("items/turret", {605, 129})

# Also check if ResourceManager m_DependentAssets references items/*
print("\n=== Checking Item GOs / Transforms for root name ===")
for item_key in ("items/scarh", "items/roadblock2", "items/turret"):
    for k, v in rm["m_Container"]:
        if k != item_key:
            continue
        ipath = f.externals[v["m_FileID"] - 1].path
        isub = UnityPy.load(z.read(f"assets/bin/Data/{ipath}"))
        isf = list(isub.files.values())[0]
        ppath = isf.externals[2].path
        psub = UnityPy.load(z.read(f"assets/bin/Data/{ppath}"))
        for o in psub.objects:
            if o.type.name == "GameObject":
                tt = o.read_typetree()
                # check if it has parent transform (root has m_Father == {0,0})
                for c in tt["m_Component"]:
                    cpid = c["component"]["m_PathID"]
                    co = [x for x in psub.objects if x.path_id == cpid][0]
                    if co.type.name in ("Transform", "RectTransform"):
                        ctt = co.read_typetree()
                        if ctt["m_Father"]["m_PathID"] == 0:
                            print(f"  {item_key} prefab ROOT GO pid={o.path_id} name={tt['m_Name']!r}")

# Check exact byte format of Item MB for roadblock2, turret, scarh
print("\n=== Checking exact Item MB layout ===")
def read_str(buf, off):
    ln = struct.unpack_from("<i", buf, off)[0]
    s = buf[off+4:off+4+ln].decode("utf-8")
    off += 4 + ln
    off = (off + 3) & ~3
    return s, off

for item_key in ("items/roadblock2", "items/scarh"):
    for k, v in rm["m_Container"]:
        if k != item_key:
            continue
        ipath = f.externals[v["m_FileID"] - 1].path
        isub = UnityPy.load(z.read(f"assets/bin/Data/{ipath}"))
        for o in isub.objects:
            if o.type.name == "MonoBehaviour":
                rd = o.get_raw_data()
                mname, pos = read_str(rd, 28)
                title, pos = read_str(rd, pos)
                cost, buy_a, unbuy_a, showable = struct.unpack_from("<iiiB", rd, pos)
                pos += 16
                weight, itype, turret_u = struct.unpack_from("<fiB", rd, pos)
                pos += 12
                pf_fid, pf_pid, req_fid, req_pid = struct.unpack_from("<iqiq", rd, pos)
                pos += 24
                desc, pos = read_str(rd, pos)
                limit, qty, prio = struct.unpack_from("<iii", rd, pos)
                pos += 12
                print(f"  {item_key}: title={title!r} cost={cost} buy={buy_a} unbuy={unbuy_a} show={showable} wt={weight:.2f} type={itype} turret={turret_u} pf=({pf_fid},{pf_pid}) req=({req_fid},{req_pid}) desc={desc[:30]!r} lim={limit} qty={qty} prio={prio} end={pos}/{len(rd)}")

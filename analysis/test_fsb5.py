# -*- coding: utf-8 -*-
import hashlib, math, struct
import fmod_toolkit

def make_fsb5_pcm16(samples_mono, sr=22050):
    freq_map = {8000: 1, 11000: 2, 11025: 3, 16000: 4, 22050: 5, 24000: 6, 32000: 7, 44100: 8, 48000: 9}
    fidx = freq_map[sr]
    n = len(samples_mono)
    pcm = struct.pack(f"<{n}h", *samples_mono)
    pad = (-len(pcm)) % 16
    pcm_pad = pcm + b"\x00" * pad
    # FSB5 header is 60 bytes: <4sIIIIII8x16s> wait! Exact layout:
    # 0x00: magic b'FSB5' (4)
    # 0x04: version uint32 = 1 (4)
    # 0x08: numSamples uint32 = 1 (4)
    # 0x0C: sampleHeadersSize uint32 = 8 (4)
    # 0x10: nameTableSize uint32 = 0 (4)
    # 0x14: dataSize uint32 = len(pcm_pad) (4)
    # 0x18: mode uint32 = 2 (PCM16) (4)
    # 0x1C: zero uint32 = 0 (4)
    # 0x20: flags uint32 = 0 (4)
    # 0x24: hash 16 bytes (16) -> total 0x34 = 52? Check original!
    meta = (0) | (fidx << 1) | (0 << 5) | (0 << 6) | (n << 34)
    hdr = struct.pack("<4sIIIIIIII", b"FSB5", 1, 1, 8, 0, len(pcm_pad), 2, 0, 0)
    # Wait: FSB5 v1 header is 60 bytes (0x3C): magic+ver+nsamp+shdr+ntbl+data+mode+zero(4)+flags(4)+hash(16)+dummy(8) = 60!
    hdr = hdr + hashlib.md5(pcm_pad).digest() + b"\x00" * 8
    assert len(hdr) == 60
    return hdr + struct.pack("<Q", meta) + pcm_pad

# Test real original FSB5 first to verify fmod_toolkit call!
import zipfile
z = zipfile.ZipFile(r"mod_build\orig\base.apk")
orig = z.read("assets/bin/Data/e00b6fa97b8597343a6a8b4788939ff9.resource")
print("orig len:", len(orig), "hdr60:", orig[:60].hex())
# Parse original FSB5 header
magic, ver, nsamp, shdr, ntbl, dsz, mode = struct.unpack_from("<4sIIIIII", orig, 0)
print(f"orig: magic={magic} ver={ver} nsamp={nsamp} shdr={shdr} ntbl={ntbl} dsz={dsz} mode={mode}")
ometa = struct.unpack_from("<Q", orig, 60)[0]
print(f"orig meta: next={ometa&1} freq={(ometa>>1)&0xf} ch={(ometa>>5)&1} off={(ometa>>6)&0xfffffff} samples={(ometa>>34)}")

# Decode original and our generated FSB5 with pyfmodex directly (exact FMOD runtime check!)
import pyfmodex
sys = pyfmodex.System()
sys.init(maxchannels=2)
s1 = sys.create_sound(orig, mode=pyfmodex.flags.MODE.OPENMEMORY | pyfmodex.flags.MODE.CREATESAMPLE, exinfo=pyfmodex.structure_declarations.CREATESOUNDEXINFO(length=len(orig)))
sub1 = s1.get_subsound(0)
print("FMOD decoded ORIG:", sub1.get_length(pyfmodex.enums.TIMEUNIT.MS), "ms,", sub1.format, sub1.default_frequency, "Hz")

sr = 22050
n = int(sr * 0.25)
samples = [int(14000 * math.sin(2 * math.pi * 220 * i / sr) * math.exp(-10 * i / n)) for i in range(n)]
mine = make_fsb5_pcm16(samples, sr)
s2 = sys.create_sound(mine, mode=pyfmodex.flags.MODE.OPENMEMORY | pyfmodex.flags.MODE.CREATESAMPLE, exinfo=pyfmodex.structure_declarations.CREATESOUNDEXINFO(length=len(mine)))
sub2 = s2.get_subsound(0)
print("FMOD decoded MINE:", sub2.get_length(pyfmodex.enums.TIMEUNIT.MS), "ms,", sub2.format, sub2.default_frequency, "Hz — SUCCESS!!")
s1.release(); s2.release(); sys.release()

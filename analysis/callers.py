# -*- coding: utf-8 -*-
import re,json,sys,struct,bisect
sys.stdout.reconfigure(encoding='utf-8')
import os, tempfile
TMP = os.path.join(tempfile.gettempdir(), "TAC_analysis")
sj=json.load(open(TMP+r'\Il2CppDumper\script.json',encoding='utf-8'))
meth={}
for m in sj['ScriptMethod']:
    meth.setdefault(m['Address'],m['Name'])
maddrs=sorted(meth)
def fn_at(a):
    i=bisect.bisect_right(maddrs,a)-1
    if i>=0 and a-maddrs[i]<0x100000: return maddrs[i],meth[maddrs[i]]
    return None,None
# parse dump for signature RVA (authoritative)
txt=open(TMP+r'\Il2CppDumper\dump.cs',encoding='utf-8-sig').read().splitlines()
idx={}; cur=None; last_rva=None
for l in txt:
    m=re.match(r'^(?:public |internal |private |protected |)?(?:static |sealed |abstract |readonly |ref |new )*(?:class|struct|enum|interface)\s+([^\s:]+)', l)
    if m and ('TypeDefIndex:' in l): cur=m.group(1)
    m2=re.search(r'RVA: 0x([0-9A-Fa-f]+) Offset: 0x([0-9A-Fa-f]+)', l)
    if m2: last_rva=int(m2.group(1),16)
    elif last_rva is not None and ('{' in l) and ('//' not in l):
        sig=l.strip(); nm=re.search(r'([A-Za-z0-9_.<>$`|]+)\s*\(', sig)
        if nm:
            idx.setdefault((cur or '')+'::'+nm.group(1),last_rva)
            idx.setdefault(nm.group(1),last_rva)
        last_rva=None
if __name__=='__main__':
    so=open(TMP+r'\arm64\lib\arm64-v8a\libil2cpp.so','rb').read()
    # text segment
    e_phoff=struct.unpack_from('<Q',so,32)[0]; e_phentsize=struct.unpack_from('<H',so,54)[0]; e_phnum=struct.unpack_from('<H',so,56)[0]
    segs=[]
    for i in range(e_phnum):
        typ,flags,off,vaddr,paddr,filesz,memsz,align=struct.unpack_from('<IIQQQQQQ',so,e_phoff+i*e_phentsize)
        if typ==1: segs.append((vaddr,vaddr+filesz,off,flags))
    tgt_arg=sys.argv[1]
    if tgt_arg.startswith('0x'): tgt=int(tgt_arg,16)
    else: tgt=idx[tgt_arg]
    print('target',hex(tgt),meth.get(tgt))
    res=[]
    for i in range(len(so)-4):
        ins=struct.unpack_from('<I',so,i)[0]
        if (ins & 0xFC000000)==0x94000000: # BL
            imm=ins & 0x03FFFFFF
            if imm & 0x02000000: imm-=0x04000000
            # need file offset -> va; iterate segs with exec flag
            pass
    for a,b,o,fl in segs:
        if not (fl & 1): continue
        for off in range(o,b-a-3,4):
            ins=struct.unpack_from('<I',so,off)[0]
            if (ins & 0xFC000000)==0x94000000:
                imm=ins & 0x03FFFFFF
                if imm & 0x02000000: imm-=0x04000000
                va=a+(off-o)
                if va+imm*4==tgt:
                    fa,fn=fn_at(va)
                    res.append((hex(va),fn))
    for r in res: print(r)
    print(len(res),'callers')

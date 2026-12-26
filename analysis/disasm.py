# -*- coding: utf-8 -*-
import re, json, struct, sys, pickle, os, bisect
from capstone import *
from capstone.arm64 import *
import os, tempfile
TMP = os.path.join(tempfile.gettempdir(), "TAC_analysis")
SO=TMP+r'\arm64\lib\arm64-v8a\libil2cpp.so'
so=open(SO,'rb').read()
segs=[]
e_phoff=struct.unpack_from('<Q',so,32)[0]; e_phentsize=struct.unpack_from('<H',so,54)[0]; e_phnum=struct.unpack_from('<H',so,56)[0]
for i in range(e_phnum):
    typ,flags,off,vaddr,paddr,filesz,memsz,align=struct.unpack_from('<IIQQQQQQ',so,e_phoff+i*e_phentsize)
    if typ==1: segs.append((vaddr,vaddr+filesz,off))
def va2off(va):
    for a,b,o in segs:
        if a<=va<b: return o+(va-a)
    return None
sl=json.load(open(TMP+r'\Il2CppDumper\stringliteral.json',encoding='utf-8'))
lit={int(x['address'],16):x['value'] for x in sl}
cache=TMP+r'\reloc_addends.pkl'
reloc=pickle.load(open(cache,'rb'))
sj=json.load(open(TMP+r'\Il2CppDumper\script.json',encoding='utf-8'))
meth={}
for m in sj['ScriptMethod']:
    meth.setdefault(m['Address'],m['Name'])
meta={}
mmeth={}
for m in sj['ScriptMetadata']:
    meta[m['Address']]=m['Name']
for m in sj['ScriptMetadataMethod']:
    mmeth[m['Address']]=m['Name']
meth_addrs=sorted(meth)
# dump.cs index
txt=open(TMP+r'\Il2CppDumper\dump.cs',encoding='utf-8-sig').read().splitlines()
idx={}; cur=None; last_rva=None
for i,l in enumerate(txt):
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
def resolve_ptr(va):
    a=reloc.get(va)
    if a is None: return None,None
    if a in lit: return 'LIT',lit[a]
    if a in mmeth: return 'METH',mmeth[a]
    if a in meta: return 'META',meta[a]
    return 'ADDR',a
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM); md.detail=True
def dis(rva, maxins=600, stop_at_next=True):
    off=va2off(rva)
    if off is None: print('bad rva',hex(rva)); return
    code=so[off:off+maxins*4]
    adrp={}
    n=0
    for ins in md.disasm(code, rva):
        ann=''
        try:
            if ins.id==ARM64_INS_ADRP:
                adrp[ins.operands[0].reg]=ins.operands[1].imm
            elif ins.id in (ARM64_INS_LDR,ARM64_INS_STR,ARM64_INS_LDRB,ARM64_INS_STRB,ARM64_INS_LDRH,ARM64_INS_STRH,ARM64_INS_LDRSW,ARM64_INS_LDRSB,ARM64_INS_LDUR,ARM64_INS_STUR) and len(ins.operands)>=2:
                mem=ins.operands[1]
                if mem.type==ARM64_OP_MEM and mem.mem.base in adrp:
                    va=adrp[mem.mem.base]+mem.mem.disp
                    kind,val=resolve_ptr(va)
                    if kind=='LIT': ann=' ; LIT '+repr(val[:220])
                    elif kind=='METH': ann=' ; '+str(val)
                    elif kind=='META': ann=' ; '+str(val)
                    elif kind=='ADDR': ann=f' ; PTR->{val:x}'
            if ins.id in (ARM64_INS_B,ARM64_INS_BL,ARM64_INS_BLRA,ARM64_INS_BRA):
                tgt=ins.operands[0].imm
                nm=meth.get(tgt)
                ann+=' ; -> %x'%tgt + ((' '+nm) if nm else '')
        except Exception as e:
            pass
        print(f'{ins.address:08x}: {ins.mnemonic:<8} {ins.op_str}{ann}')
        try:
            if ins.id!=ARM64_INS_ADRP and ins.operands and ins.operands[0].type==ARM64_OP_REG:
                adrp.pop(ins.operands[0].reg,None)
        except Exception: pass
        n+=1
        if n>=maxins: break
        if stop_at_next and ins.address+4!=rva and (ins.address+4) in meth and ins.address>rva:
            break
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a.startswith('0x'):
            rva=int(a,16); print('==',a)
        else:
            rva=idx.get(a)
            if rva is None:
                cands=[k for k in idx if a in k]
                print('??',a,cands[:10]); continue
            print('==',a,'0x%x'%rva)
        dis(rva)

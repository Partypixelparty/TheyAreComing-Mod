# -*- coding: utf-8 -*-
import sys, os, re
import os, tempfile
TMP = os.path.join(tempfile.gettempdir(), "TAC_analysis")
sys.path.insert(0, TMP)
import disasm
from capstone import *
from capstone.arm64 import *

def dump(nm, outdir=os.path.join(TMP, 'asm2'), limit=0x40000):
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    md.detail = True
    a = disasm.idx[nm]
    o = disasm.va2off(a)
    nxt = min([v for v in disasm.meth_addrs if v > a] or [a + limit])
    n = min(nxt - a, limit)
    adrp = {}
    lines = []
    for ins in md.disasm(disasm.so[o:o + n], a):
        ann = ''
        try:
            if ins.id == ARM64_INS_ADRP:
                adrp[ins.operands[0].reg] = ins.operands[1].imm
            elif ins.id in (ARM64_INS_LDR, ARM64_INS_STR, ARM64_INS_LDRB, ARM64_INS_STRB,
                            ARM64_INS_LDRH, ARM64_INS_STRH, ARM64_INS_LDRSW, ARM64_INS_LDRSB,
                            ARM64_INS_LDUR, ARM64_INS_STUR) and len(ins.operands) >= 2:
                mem = ins.operands[1]
                if mem.type == ARM64_OP_MEM and mem.mem.base in adrp:
                    va = adrp[mem.mem.base] + mem.mem.disp
                    kind, val = disasm.resolve_ptr(va)
                    if kind == 'LIT':
                        ann = ' ; LIT ' + repr(str(val)[:200])
                    elif kind:
                        ann = f' ; {kind} {val}'
            if ins.id in (ARM64_INS_B, ARM64_INS_BL, ARM64_INS_BLRA, ARM64_INS_BRA):
                tgt = ins.operands[0].imm
                m = disasm.meth.get(tgt)
                ann += ' ; -> %x' % tgt + ((' ' + m) if m else '')
        except Exception:
            pass
        lines.append(f'{ins.address:08x}: {ins.mnemonic:<8} {ins.op_str}{ann}')
        try:
            if ins.id != ARM64_INS_ADRP and ins.operands and ins.operands[0].type == ARM64_OP_REG:
                adrp.pop(ins.operands[0].reg, None)
        except Exception:
            pass
    p = os.path.join(outdir, nm.replace('::', '_') + '.asm')
    open(p, 'w', encoding='utf-8').write('\n'.join(lines))
    print(p, len(lines))

if __name__ == '__main__':
    os.makedirs(os.path.join(TMP, 'asm2'), exist_ok=True)
    for nm in sys.argv[1:]:
        try:
            dump(nm)
        except Exception as e:
            print('ERR', nm, e)

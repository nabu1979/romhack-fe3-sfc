#!/usr/bin/env python3
"""A-held acceleration only in the chapter-opening survey state."""
import argparse, hashlib, json
from pathlib import Path
import build_hair_patch as m
BASE_SHA256='ef7c7a3ed0a55050e6fea1d4d3fcf66292e95ed0ee3e5bc69bc040bf7b168be0'
HOOK_PC=0x18af8
CODE_PC=0x3f1600

def hook():
 # Called in 8-bit A mode. Preserve A/P, leave X/Y/DBR/DP unchanged.
 # Clamp an accelerated step to remaining pixels, avoiding underflow when
 # A is pressed part-way through a 16-pixel tile scroll.
 b=bytearray(); labels={}; fixes=[]
 def emit(s): b.extend(bytes.fromhex(s))
 def label(n): labels[n]=len(b)
 def branch(op,n): b.extend([op,0]);fixes.append((len(b)-1,n))
 emit('08 48 ad 25 01 29 80');branch(0xf0,'normal')
 emit('a9 08 8d ea 08 ad de 08');branch(0xf0,'done')
 emit('ad e8 08 cd ea 08');branch(0xb0,'done')
 emit('8d ea 08');branch(0x80,'done')
 label('normal');emit('a9 02 8d ea 08')
 label('done');emit('68 28 5c 64 e0 83')
 for pos,n in fixes: b[pos]=(labels[n]-pos-1)&255
 return bytes(b)

def build(base):
 if hashlib.sha256(base).hexdigest()!=BASE_SHA256: raise ValueError('Requires exact current YToggle/Capricorn base')
 code=hook()
 if base[HOOK_PC:HOOK_PC+4]!=bytes.fromhex('22 64 e0 83'): raise ValueError('Survey hook mismatch')
 if base[CODE_PC:CODE_PC+len(code)]!=b'\xff'*len(code): raise ValueError('Code area not empty')
 o=bytearray(base);o[HOOK_PC:HOOK_PC+4]=bytes([0x22])+m.bus(CODE_PC).to_bytes(3,'little');o[CODE_PC:CODE_PC+len(code)]=code;m.checksum(o)
 return bytes(o), {'base_sha256':BASE_SHA256,'sha256':hashlib.sha256(o).hexdigest(),'hook_pc':hex(HOOK_PC),'code_pc':hex(CODE_PC),'code_bytes':len(code),'normal_pixels_per_frame':2,'held_pixels_per_frame':8,'remaining_step_clamped':True,'scope':'chapter-opening survey only'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);a=p.parse_args();o,r=build(a.base.read_bytes());a.output.write_bytes(o)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))

#!/usr/bin/env python3
"""One-encounter native animation-OFF on Y at attack target confirmation.

The original per-unit option byte is never written. Original forced-animation
exceptions remain effective. This is separate from transition optimization.
"""
import argparse,hashlib,json
from pathlib import Path
import build_dismounted_patch as d
import build_hair_patch as m
BASE_SHA256='631cffc56eadfc292c68bb9e37bf99c221a8141091d4bc6e4808e60a93dc6f24'
INPUT_PC=0x1a461
OPTION_PC=0x1937e
CODE_PC=0x3f1000
OPTION_CODE_PC=0x3f1100

def input_hook():
 a=d.Asm();a.word(0xad,0x0127);a.word(0x89,0x4080);a.cond(0xf0,'other')
 a.emit(0x48);a.word(0x29,0x4000);a.cond(0xf0,'a');a.word(0xa9,0x80);a.br('store')
 a.label('a');a.word(0xa9,0);a.label('store');a.emit(0xe2,0x20);a.word(0x8d,0x1006)
 a.emit(0xc2,0x20,0x68);a.jump(0x83a48b);a.label('other');a.jump(0x83a469)
 return a.done()

def option_hook():
 a=d.Asm();a.word(0xad,0x1006);a.word(0x29,0x80);a.cond(0xd0,'y')
 a.emit(0xaf,0x12,0x44,0x7f,0x6b);a.label('y');a.emit(0xaf,0x12,0x44,0x7f)
 a.word(0x29,0xfff9);a.emit(0x6b)
 return a.done()

def build(base):
 if hashlib.sha256(base).hexdigest()!=BASE_SHA256:raise ValueError('Requires exact v11 base')
 if base[INPUT_PC:INPUT_PC+6]!=bytes.fromhex('ad2701898000'):raise ValueError('input hook mismatch')
 if base[OPTION_PC:OPTION_PC+4]!=bytes.fromhex('af12447f'):raise ValueError('option hook mismatch')
 regions=[(INPUT_PC,bytes([0x5c])+m.bus(CODE_PC).to_bytes(3,'little')+b'\xea\xea'),
          (OPTION_PC,bytes([0x22])+m.bus(OPTION_CODE_PC).to_bytes(3,'little')),
          (CODE_PC,input_hook()),(OPTION_CODE_PC,option_hook())]
 for start,code in regions[2:]:
  if base[start:start+len(code)]!=b'\xff'*len(code):raise ValueError('reserved code area not empty')
 o=bytearray(base)
 for start,code in regions:o[start:start+len(code)]=code
 m.checksum(o)
 allowed={i for start,code in regions for i in range(start,start+len(code))}|set(range(0x7fdc,0x7fe0))
 if any(a!=b and i not in allowed for i,(a,b) in enumerate(zip(base,o))):raise AssertionError('unexpected mutation')
 return bytes(o),{'base_sha256':BASE_SHA256,'sha256':hashlib.sha256(o).hexdigest(),
  'regions':[{'pc':hex(start),'bytes':len(code)} for start,code in regions],
  'input':'A original option; Y native OFF for current encounter; A+Y uses Y',
  'persistent_option_writes':False,'original_forced_animation_exceptions_preserved':True}

def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);a=p.parse_args()
 o,r=build(a.base.read_bytes());a.output.write_bytes(o)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))
if __name__=='__main__':main()

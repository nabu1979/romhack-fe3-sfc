#!/usr/bin/env python3
"""Change shipped player/enemy Y from OFF-only to an encounter-local toggle."""
import argparse, hashlib, json
from pathlib import Path
import add_enemy_y_battle_skip as previous
import build_dismounted_patch as d
import build_hair_patch as m
BASE_SHA256='21b6072d464d6d82eff471f04a5ffd22bf5d88777a7b6ba9aa369d8794698bd1'
CODE_PC=previous.CODE_PC
REAL_BITS=2

def option_hook():
 a=d.Asm()
 a.word(0xad,0x07d3);a.word(0x29,0x00ff);a.emit(0x3a);a.cond(0xd0,'player')
 a.word(0xad,0x0125);a.word(0x29,0x4000);a.cond(0xd0,'toggle');a.br('normal')
 a.label('player');a.word(0xad,0x1006);a.word(0x29,0x0080);a.cond(0xd0,'toggle')
 a.label('normal');a.emit(0xaf,0x12,0x44,0x7f,0x6b)
 # BIT preserves the complete original value and carry. Never write options.
 a.label('toggle');a.emit(0xaf,0x12,0x44,0x7f);a.word(0x89,6);a.cond(0xd0,'off')
 a.word(0x09,REAL_BITS);a.emit(0x6b)
 a.label('off');a.word(0x29,0xfff9);a.emit(0x6b)
 return a.done()

def build(base):
 if hashlib.sha256(base).hexdigest()!=BASE_SHA256:raise ValueError('Requires exact CapricornFix integrated base')
 old=previous.option_hook();code=option_hook()
 if base[CODE_PC:CODE_PC+len(old)]!=old:raise ValueError('previous option hook mismatch')
 if base[CODE_PC+len(old):CODE_PC+len(code)]!=b'\xff'*(len(code)-len(old)):raise ValueError('extension occupied')
 out=bytearray(base);out[CODE_PC:CODE_PC+len(code)]=code;m.checksum(out)
 allowed=set(range(CODE_PC,CODE_PC+len(code)))|set(range(0x7fdc,0x7fe0))
 assert all(a==b or i in allowed for i,(a,b) in enumerate(zip(base,out)))
 return bytes(out),{'base_sha256':BASE_SHA256,'sha256':hashlib.sha256(out).hexdigest(),'hook_pc':hex(CODE_PC),'hook_bytes':len(code),'real_bits':REAL_BITS,'persistent_option_writes':False,'forced_animation_exceptions_preserved':True}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);a=p.parse_args()
 out,r=build(a.base.read_bytes());a.output.write_bytes(out)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))

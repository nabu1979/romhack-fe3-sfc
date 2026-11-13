#!/usr/bin/env python3
"""Sample held Y once at the native enemy encounter animation decision.

Input is the exact v11 plus player-Y ROM. Persistent options and native forced
animation exceptions are untouched. Combat calculations and sound code are not patched.
"""
import argparse
import hashlib
import json
from pathlib import Path
import add_y_battle_skip as player
import build_dismounted_patch as d
import build_hair_patch as m
BASE_SHA256='2db24a5e08bc935ce930a414971f3f631b2e4b695df97b2095580fffbc61dbf6'
CODE_PC=player.OPTION_CODE_PC

def option_hook():
 a=d.Asm()
 # Phase 1 is enemy. Only sample held Y for that phase; do not reuse an old
 # player-confirmation marker. DEC A tests phase==1 without changing carry. Player phase retains the shipped player hook.
 a.word(0xad,0x07d3);a.word(0x29,0x00ff);a.emit(0x3a);a.cond(0xd0,'player')
 a.word(0xad,0x0125);a.word(0x29,0x4000);a.cond(0xd0,'off');a.br('normal')
 a.label('player');a.word(0xad,0x1006);a.word(0x29,0x0080);a.cond(0xd0,'off')
 a.label('normal');a.emit(0xaf,0x12,0x44,0x7f,0x6b)
 a.label('off');a.emit(0xaf,0x12,0x44,0x7f);a.word(0x29,0xfff9);a.emit(0x6b)
 return a.done()

def build(base):
 if hashlib.sha256(base).hexdigest()!=BASE_SHA256:raise ValueError('Requires exact v11 plus player-Y base')
 old=player.option_hook();code=option_hook()
 if base[CODE_PC:CODE_PC+len(old)]!=old:raise ValueError('player option hook mismatch')
 if base[CODE_PC+len(old):CODE_PC+len(code)]!=b'\xff'*(len(code)-len(old)):raise ValueError('code extension is occupied')
 out=bytearray(base);out[CODE_PC:CODE_PC+len(code)]=code;m.checksum(out)
 allowed=set(range(CODE_PC,CODE_PC+len(code)))|set(range(0x7fdc,0x7fe0))
 if any(a!=b and i not in allowed for i,(a,b) in enumerate(zip(base,out))):raise AssertionError('unexpected mutation')
 return bytes(out),{'base_sha256':BASE_SHA256,'sha256':hashlib.sha256(out).hexdigest(),'regions':[{'pc':hex(CODE_PC),'bytes':len(code)}],
 'input':'Enemy phase: held Y at encounter animation-option decision selects native OFF for that encounter only.',
 'persistent_option_writes':False,'original_forced_animation_exceptions_preserved':True,
 'player_Y_confirmation_preserved':True}

def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);a=p.parse_args()
 out,r=build(a.base.read_bytes());a.output.write_bytes(out)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))
if __name__=='__main__':main()

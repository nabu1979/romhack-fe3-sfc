#!/usr/bin/env python3
"""Map-only unit cycling. Preserve the native Y cycle and camera path."""
import argparse, hashlib, json
from pathlib import Path
import build_dismounted_patch as d
import build_hair_patch as m
INPUT_PC=0x19fb0
CODE_PC=0x3f1400
BASE_SHA256='2db24a5e08bc935ce930a414971f3f631b2e4b695df97b2095580fffbc61dbf6'

def hook():
 a=d.Asm()
 def long(op,v):a.emit(op,*v.to_bytes(3,'little'))
 a.word(0xad,0x0127);a.word(0x89,0x30);a.cond(0xd0,'cycle')
 a.word(0xad,0x0129);a.word(0x89,0x4000);a.jump(0x839fb6)
 a.label('cycle')
 a.emit(0xda,0x5a) # preserve X/Y; scratch words restored on exit
 for p in (0x15,0x17,0x19,0x1b,0x1d):a.emit(0xa5,p,0x48)
 a.word(0xa9,1);a.emit(0x85,0x17)
 a.word(0xad,0x0127);a.word(0x89,0x10);a.cond(0xf0,'direction')
 a.word(0xa9,0xffff);a.emit(0x85,0x17)
 a.label('direction');a.word(0xa9,0);a.emit(0x85,0x19)
 a.word(0xad,0x0125);a.word(0x89,0x1000);a.cond(0xf0,'group')
 a.word(0xa9,0x20);a.emit(0x85,0x19)
 a.label('group')
 # occupancy map index = cursor row*64 + column*2
 a.word(0xad,0x085f);a.word(0x29,0xff)
 a.emit(*([0x0a]*6),0x85,0x1d)
 a.word(0xad,0x085e);a.word(0x29,0xff);a.emit(0x0a,0x18,0x65,0x1d,0xaa)
 long(0xbf,0x7f2800);a.word(0x29,0xffe0);a.word(0x49,0x0400);a.emit(0xc5,0x19);a.cond(0xd0,'fallback')
 long(0xbf,0x7f2800);a.word(0x29,0x1f);a.emit(0x85,0x15);a.br('scanstart')
 a.label('fallback');a.word(0xa9,0);a.emit(0x38,0xe5,0x17);a.word(0x29,0x1f);a.emit(0x85,0x15)
 # fallback reverse should begin at31, not0: seed0 before subtract1
 a.emit(0xa5,0x17);a.word(0xc9,0xffff);a.cond(0xd0,'scanstart');a.emit(0x64,0x15)
 a.label('scanstart');a.word(0xa9,32);a.emit(0x85,0x1b)
 a.label('next');a.emit(0xa5,0x15,0x18,0x65,0x17);a.word(0x29,0x1f);a.emit(0x85,0x15,0x05,0x19,*([0x0a]*5),0xaa)
 long(0xbf,0x7f4430);a.word(0x29,0xff);a.word(0xc9,0xff);a.cond(0xf0,'reject')
 long(0xbf,0x7f4433);a.word(0x29,0xff);a.cond(0xf0,'reject')
 a.emit(0xa5,0x19);a.cond(0xd0,'coords')
 long(0xbf,0x7f4442);a.word(0x29,1);a.cond(0xd0,'reject')
 a.label('coords')
 long(0xbf,0x7f4440);a.word(0x29,0xff);a.word(0xc9,32);a.cond(0xb0,'reject')
 a.emit(*([0x0a]*6),0x85,0x1d)
 long(0xbf,0x7f4441);a.word(0x29,0xff);a.word(0xc9,32);a.cond(0xb0,'reject')
 a.emit(0x0a,0x18,0x65,0x1d,0xa8) # occupancy index Y, retain record X
 a.emit(0xda,0xbb);long(0xbf,0x7f2800);a.emit(0xfa)
 a.word(0x49,0x400);a.emit(0x45,0x19,0xc5,0x15);a.cond(0xf0,'found')
 a.label('reject');a.emit(0xc6,0x1b);a.cond(0xd0,'next');a.br('exit')
 a.label('found')
 a.emit(0xa5,0x15,0x05,0x19);long(0x22,0x83d915)
 # Native Y hides unit info before camera pan.
 long(0x22,0x80a6dd)
 a.word(0xa9,0x8300);a.emit(0x85,1);a.word(0xa9,0xf19d);a.emit(0x85,0);long(0x22,0x808ead)
 a.emit(0xe2,0x20)
 long(0xaf,0x7f4411);a.word(0x8d,0x08e6)
 long(0xaf,0x7f4410);a.word(0x8d,0x08e7)
 a.emit(0xa9,1);a.word(0x8d,0x08d4)
 a.emit(0xa9,8);a.word(0x8d,0x08d5)
 a.emit(0xa9,3);a.word(0x8d,0x08d1)
 a.emit(0xa9,0x12);a.word(0x8d,0x08df);a.word(0x9c,0x08e1)
 a.emit(0xc2,0x20)
 a.label('exit')
 for p in (0x1d,0x1b,0x19,0x17,0x15):a.emit(0x68,0x85,p)
 a.emit(0x7a,0xfa);a.jump(0x839fcd) # REP #20; RTS
 return a.done()

def build(base, expected_sha256=BASE_SHA256):
 if hashlib.sha256(base).hexdigest()!=expected_sha256:raise ValueError('Input SHA256 differs from explicitly approved base')
 if len(base)!=0x400000:raise ValueError('Expected expanded headerless 4MiB ROM')
 if base[INPUT_PC:INPUT_PC+6]!=bytes.fromhex('ad2901890040'):raise ValueError('Map hook mismatch')
 code=hook()
 if base[CODE_PC:CODE_PC+len(code)]!=b'\xff'*len(code):raise ValueError('Code area occupied')
 out=bytearray(base);out[INPUT_PC:INPUT_PC+6]=bytes([0x5c])+m.bus(CODE_PC).to_bytes(3,'little')+b'\xea\xea';out[CODE_PC:CODE_PC+len(code)]=code;m.checksum(out)
 return bytes(out), {'base_sha256':hashlib.sha256(base).hexdigest(),'sha256':hashlib.sha256(out).hexdigest(),'code_pc':hex(CODE_PC),'code_length':len(code),'input_hook_pc':hex(INPUT_PC)}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);p.add_argument('--expected-base-sha256',default=BASE_SHA256);a=p.parse_args();b,r=build(a.base.read_bytes(),a.expected_base_sha256);a.output.write_bytes(b)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))

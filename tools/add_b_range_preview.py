#!/usr/bin/env python3
"""Free-map B opens read-only native movement range. A/B close preview.
No unit-position, action-state, AI, combat or audio-driver modification.
"""
import hashlib,json,argparse
from pathlib import Path
import build_dismounted_patch as d
import build_hair_patch as m
CODE_PC=0x3f1800
DISPATCH_PC=0x19f33
INPUT_PC=0x19fc5

def code():
 a=d.Asm()
 def call(v):a.emit(0x22);a.b.extend(v.to_bytes(3,'little'))
 def long(op,v):a.emit(op);a.b.extend(v.to_bytes(3,'little'))
 def b8():a.emit(0xe2,0x20)
 def b16():a.emit(0xc2,0x20)
 def set8(addr,v):a.emit(0xa9,v);a.word(0x8d,addr)
 a.label('input');a.word(0x89,0x0080);a.cond(0xd0,'native_a');a.word(0x89,0x8000);a.cond(0xd0,'open');a.jump(0x839fcd)
 a.label('native_a');a.jump(0x83a06f)
 a.label('open');call(0x93eb9a);a.cond(0xb0,'empty');a.emit(0x48);call(0x80aa09);a.emit(0x68);b8();a.word(0x8d,0x08ed);call(0x83d915)
 # Same terrain / occupancy range calculator as native A, including the 12 cap.
 long(0xaf,0x7f4401);a.word(0x8d,0x08ff);set8(0x08fc,1)
 for src,dests in [(0x085e,[0x0900,0x08fa,0x08ee]),(0x085f,[0x0901,0x08fb,0x08ef])]:
  a.word(0xad,src)
  for dst in dests:a.word(0x8d,dst)
 b16();long(0xaf,0x7f4408);a.word(0x29,255);a.word(0xc9,13);a.cond(0x90,'movement');a.word(0xa9,12)
 a.label('movement');a.word(0x8d,0x08fd);call(0x80b10b);call(0x809374);a.emit(0x64,0x93,0x64,0x91);call(0x80a6dd)
 b8();set8(0x0c0a,1);set8(0x08df,0x12);a.word(0x9c,0x08e1)
 b16();call(0x82d291);call(0x80954e);b8();a.emit(0xa9,0);call(0x83f47f);set8(0x08eb,8)
 a.label('empty');b16();a.jump(0x839fcd)
 a.label('dispatch');a.word(0xad,0x08eb);a.word(0x29,255);a.word(0xc9,8);a.cond(0xf0,'wait');a.word(0xc9,9);a.cond(0xf0,'preview');a.word(0xad,0x08eb);a.word(0x29,255);a.jump(0x839f39)
 a.label('wait');a.word(0xad,0x0c0a);a.word(0x29,255);a.cond(0xf0,'empty');a.word(0xc9,255);a.cond(0xf0,'empty');b8();set8(0x08df,1);a.word(0xad,0x08ed);call(0x83d915);call(0x93ec47);set8(0x08eb,9);b16();a.jump(0x839fcd)
 a.label('preview');call(0x80a9fc);a.word(0xad,0x0127);a.word(0x89,0x8080);a.cond(0xf0,'empty');a.jump(0x83a1ea)
 return a.done(),a.labels

def build(base):
 if len(base)!=0x400000:raise ValueError('Requires expanded Rev1 ROM')
 if base[INPUT_PC:INPUT_PC+8]!=bytes.fromhex('898000f00382a200'):raise ValueError('free-map input mismatch')
 if base[DISPATCH_PC:DISPATCH_PC+6]!=bytes.fromhex('adeb0829ff00'):raise ValueError('map state dispatcher mismatch')
 blob,l=code()
 if base[CODE_PC:CODE_PC+len(blob)]!=b'\xff'*len(blob):raise ValueError('code region occupied')
 regions=[(INPUT_PC,m.longjump(m.bus(CODE_PC+l['input']))+b'\xea'*4),(DISPATCH_PC,m.longjump(m.bus(CODE_PC+l['dispatch']))+b'\xea'*2),(CODE_PC,blob)]
 out=bytearray(base)
 for p,c in regions:out[p:p+len(c)]=c
 m.checksum(out)
 return bytes(out),{'base_sha256':hashlib.sha256(base).hexdigest(),'sha256':hashlib.sha256(out).hexdigest(),'regions':[{'pc':hex(p),'bytes':len(c)}for p,c in regions],'preview_states':[8,9],'close':'A or B','unit_action_write':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);x=p.parse_args();out,r=build(x.base.read_bytes());x.output.write_bytes(out)
 if x.report:x.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))

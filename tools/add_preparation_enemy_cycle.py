#!/usr/bin/env python3
"""FE3 Rev1: L/R enemy cycle exclusively in preparation map view."""
import argparse,hashlib,json
from pathlib import Path
BASE_SHA256='ef7c7a3ed0a55050e6fea1d4d3fcf66292e95ed0ee3e5bc69bc040bf7b168be0'
CODE_PC=0x3f2000
DISPATCH_PC=0x3f2300

def bus(pc):return 0x800000|((pc//0x8000)<<16)|0x8000|(pc%0x8000)

class Asm:
 def __init__(self):self.b=bytearray();self.labels={};self.fix=[]
 def emit(self,*v):self.b.extend(v)
 def word(self,op,v):self.emit(op,v&255,v>>8)
 def label(self,s):self.labels[s]=len(self.b)
 def br(self,label):self.emit(0x82,0,0);self.fix.append((len(self.b)-2,label))
 def cond(self,op,label):self.emit({0xf0:0xd0,0xd0:0xf0,0xb0:0x90,0x90:0xb0}[op],3);self.br(label)
 def jump(self,v):self.b.extend(bytes([0x5c])+v.to_bytes(3,'little'))
 def done(self):
  for pos,label in self.fix:
   d=self.labels[label]-(pos+2)
   if not -32768<=d<=32767:raise ValueError('BRL range')
   self.b[pos:pos+2]=(d&65535).to_bytes(2,'little')
  return bytes(self.b)

def cycle():
 a=Asm()
 def long(op,v):a.emit(op,*v.to_bytes(3,'little'))
 a.word(0xad,0x0127);a.word(0x89,0x30);a.cond(0xd0,'cycle')
 a.word(0xad,0x0127);a.word(0x89,0x8000);a.jump(0x838c7f)
 a.label('cycle')
 a.emit(0xda,0x5a) # preserve X/Y; scratch words restored on exit
 for p in (0x15,0x17,0x19,0x1b,0x1d):a.emit(0xa5,p,0x48)
 a.word(0xa9,1);a.emit(0x85,0x17)
 a.word(0xad,0x0127);a.word(0x89,0x10);a.cond(0xf0,'direction')
 a.word(0xa9,0xffff);a.emit(0x85,0x17)
 a.label('direction');a.word(0xa9,0x20);a.emit(0x85,0x19)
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
 a.emit(0xa9,4);a.word(0x8d,0x08d4)
 a.emit(0xa9,0x12);a.word(0x8d,0x08df)
 a.emit(0xc2,0x20)
 a.label('exit')
 for p in (0x1d,0x1b,0x19,0x17,0x15):a.emit(0x68,0x85,p)
 a.emit(0x7a,0xfa);a.jump(0x838c8b) # original preparation RTS
 return a.done()

def dispatch():
 a=Asm()
 a.word(0xad,0x08d4);a.word(0x29,255);a.word(0xc9,4);a.cond(0xf0,'pan')
 a.word(0xad,0x08d4);a.word(0x29,255);a.jump(0x838c4c)
 a.label('pan')
 a.emit(0x22,0x64,0xe0,0x83,0x22,0x6d,0xe0,0x83)
 a.cond(0x90,'exit')
 a.emit(0xe2,0x20,0xa9,1);a.word(0x8d,0x08d4);a.word(0x9c,0x08df);a.emit(0xc2,0x20)
 a.label('exit');a.jump(0x838c8b)
 return a.done()

def build(base,expected_sha256=BASE_SHA256):
 if hashlib.sha256(base).hexdigest()!=expected_sha256:raise ValueError('Unapproved input SHA256')
 if len(base)!=0x400000:raise ValueError('Expected headerless 4 MiB ROM')
 patches=[(0x18c79,bytes.fromhex('ad2701890080'),CODE_PC,cycle()),(0x18c46,bytes.fromhex('add40829ff00'),DISPATCH_PC,dispatch())]
 out=bytearray(base)
 for site,old,pc,code in patches:
  if base[site:site+len(old)]!=old:raise ValueError('Hook mismatch')
  if base[pc:pc+len(code)]!=b'\xff'*len(code):raise ValueError('Code area occupied')
  out[site:site+len(old)]=bytes([0x5c])+bus(pc).to_bytes(3,'little')+b'\xea'*(len(old)-4)
  out[pc:pc+len(code)]=code
 out[0x7fdc:0x7fe0]=bytes.fromhex('ffff0000')
 s=sum(out)&65535;out[0x7fdc:0x7fe0]=(s^65535).to_bytes(2,'little')+s.to_bytes(2,'little')
 return bytes(out),{'base_sha256':hashlib.sha256(base).hexdigest(),'sha256':hashlib.sha256(out).hexdigest(),'cycle_bytes':len(cycle()),'dispatch_bytes':len(dispatch())}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);a=p.parse_args()
 out,r=build(a.base.read_bytes());a.output.write_bytes(out)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))

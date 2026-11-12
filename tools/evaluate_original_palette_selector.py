#!/usr/bin/env python3
"""Read-only execution of Rev1's original 16-bit palette-index helper.
No ROM, patch, screenshot or test-save output. Implements only encountered CPU
opcodes and stops at original RTS. It is not full-system/emulator validation.
"""
import argparse,hashlib,json
from pathlib import Path
SHA='ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18'
START=0x86e6c3;END=0x86e6e9
CANDIDATES=[('ogma',0x0d,[0x11]),('navarre',0x12,[0x11]),('caesar',0x19,[0x11]),('radd',0x1a,[0x11]),('astram',0x2b,[0x12]),('samson',0x26,[0x12]),('julian',0x0f,[0x13,0x31]),('rickard',0x07,[0x13,0x31]),('lena',0x10,[0x16]),('maria',0x1d,[0x16]),('elice',0x32,[0x16])]
def pc(a):return ((a>>16)&127)*0x8000+(a&0x7fff)
def evaluate(rom,cls,name):
 a=cls&65535;x=name&65535;ip=START;stack=[];mem={};z=False;carry=False;trace=[]
 def byte():
  nonlocal ip
  v=rom[pc(ip)];ip+=1;return v
 def word():return byte()|(byte()<<8)
 for steps in range(1000):
  if not START<=ip<END:raise ValueError('unexpected control-flow exit')
  addr=ip;op=byte();trace.append(addr)
  if op==0x48:stack.append(a)
  elif op==0x68:a=stack.pop();z=a==0
  elif op==0x8a:a=x;z=a==0
  elif op==0x29:a&=word();z=a==0
  elif op==0x85:mem[byte()]=a
  elif op==0xa2:x=word();z=x==0
  elif op==0xbf:
   p=byte()|(byte()<<8)|(byte()<<16);off=pc(p+x);a=int.from_bytes(rom[off:off+2],'little');z=a==0
  elif op in (0xc9,0xc5):
   v=word() if op==0xc9 else mem[byte()];z=a==v;carry=a>=v
  elif op in (0xf0,0x80):
   d=byte();d=d-256 if d>=128 else d
   if op==0x80 or z:ip+=d
  elif op==0xe8:x=(x+1)&65535;z=x==0
  elif op==0x18:carry=False
  elif op==0x69:
   v=word();total=a+v+int(carry);a=total&65535;carry=total>65535;z=a==0
  elif op==0x60:
   if stack:raise ValueError('unbalanced stack')
   index=a&255 # Main caller at 86E6A7 applies AND #00FF after this helper.
   p=int.from_bytes(rom[0xa87de+index*3:0xa87e1+index*3],'little')
   return {'input_a':cls,'input_x':name,'returned_a':a,'returned_x':x,'palette_index':index,'palette_pointer_bus':f'{p:06x}','palette_pc':f'{pc(p):06x}','palette256_sha256':hashlib.sha256(rom[pc(p):pc(p)+256]).hexdigest(),'steps':steps+1,'exception_match_branch_taken':0x86e6e0 in trace}
  else:raise ValueError(f'unimplemented opcode {op:02x} at {addr:06x}')
 raise ValueError('runaway')

def inspect(rom):
 if hashlib.sha256(rom).hexdigest()!=SHA:raise ValueError('unmodified Rev1 required')
 code=rom[pc(START):pc(END)];exceptions=list(rom[0xa88a4:0xa88b2]);assert rom[0xa88b2]==255
 results=[]
 for name,nid,classes in CANDIDATES:
  results.append({'name':name,'name_id':nid,'cases':[evaluate(rom,c,nid) for c in classes]})
 controls=[evaluate(rom,0x11,n) for n in exceptions]
 # Independent closed-form list lookup vs actual opcode interpreter.
 checked=0
 for c in range(256):
  for n in range(256):
   actual=evaluate(rom,c,n)['palette_index'];expected=0x34+exceptions.index(n) if n in exceptions else c
   if actual!=expected:raise AssertionError((c,n,actual,expected))
   checked+=1
 high=[evaluate(rom,0xab00|c,0xcd00|n) for _,n,classes in CANDIDATES for c in classes]
 return {'status':'read-only original-ROM function evaluation; no runtime fixture generated','rom_sha256':SHA,'function_bus_start':f'{START:06x}','function_bus_end_exclusive':f'{END:06x}','function_hex':code.hex(),'function_sha256':hashlib.sha256(code).hexdigest(),'exception_ids':exceptions,'candidates':results,'positive_exception_controls':controls,'all_low_byte_pairs_checked':checked,'high_byte_cases':high,'limitations':['Input class must already be the effective battle-graphics class. This helper does not transform thief13 into special31.','Julian/Rickard class13 and class31 were evaluated separately; live caller class requires trace evidence.','Emulates only this helper with 16-bit A/X and ordinary binary ADC. No DMA, palette half selection, battle rendering or event route is executed.','Portrait IDs are not input to this routine and are not inferred from name IDs.']}
def main():
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args()
 if Path(a.out).resolve()==Path(a.rom).resolve():raise SystemExit('refusing to overwrite ROM')
 Path(a.out).write_text(json.dumps(inspect(Path(a.rom).read_bytes()),indent=2)+'\n')
if __name__=='__main__':main()

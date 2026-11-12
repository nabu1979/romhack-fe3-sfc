#!/usr/bin/env python3
"""Top exclusion layer: Catria name1C/class09 or06 always uses original assets."""
import argparse,json,hashlib
from pathlib import Path
import build_hair_patch as m
import build_dismounted_patch as d
BASE=0x3a0000

def palette():
 a=d.Asm();a.emit(0x48);a.word(0x29,255)
 for cl in (6,9):a.word(0xc9,cl);a.cond(0xf0,'name')
 a.br('prior');a.label('name');a.emit(0x8a);a.word(0x29,255);a.word(0xc9,0x1c);a.cond(0xd0,'prior')
 a.emit(0x68,0x48,0x8a);a.word(0x29,255);a.jump(0x86e6c8)
 a.label('prior');a.emit(0x68);a.jump(m.bus(0x380000));return a.done()
def pointer(kind):
 a=d.Asm();a.emit(8,0xa3,2)
 callers={'gfx':[(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1)],'anim':[(0xf31e,0),(0xf345,1)]}[kind]
 for ret,side in callers:a.word(0xc9,ret);a.cond(0xf0,f's{side}')
 a.br('prior')
 for side in (0,1):
  a.label(f's{side}')
  if kind=='anim':a.emit(0xa5,3);a.word(0xc9,0x89fe if side else 0x7afe);a.cond(0xd0,'prior')
  a.word(0xad,0x1012+side);a.word(0x29,255)
  for cl in (6,9):a.word(0xc9,cl);a.cond(0xf0,f'n{side}')
  a.br('prior');a.label(f'n{side}');a.word(0xad,0x0763+side);a.word(0x29,255);a.word(0xc9,0x1c);a.cond(0xf0,'original');a.br('prior')
 a.label('original');a.emit(0x28);table=0x9588b3 if kind=='gfx' else 0x958ce9
 for ptr,dest in [(table+1,0x72),(table,0x71)]:a.emit(0xbf);a.b.extend(ptr.to_bytes(3,'little'));a.emit(0x85,dest)
 a.jump(0x86ea04 if kind=='gfx' else 0x86f431)
 a.label('prior');a.emit(0x28);a.jump(m.bus(0x381000 if kind=='gfx' else 0x352000));return a.done()
def build(b):
 assert len(b)==0x400000
 for off,expected in [(0x366c3,0x380000),(0x369f8,0x381000),(0x37425,0x352000)]:assert b[off:off+4]==m.longjump(m.bus(expected))
 o=bytearray(b);regions=[]
 for off,code in [(BASE,palette()),(BASE+0x1000,pointer('gfx')),(BASE+0x2000,pointer('anim'))]:
  assert len(code)<0x1000 and set(b[off:off+len(code)])=={255};o[off:off+len(code)]=code;regions.append((off,len(code)))
 for off,to,n in [(0x366c3,BASE,5),(0x369f8,BASE+0x1000,12),(0x37425,BASE+0x2000,12)]:o[off:off+n]=m.longjump(m.bus(to))+b'\xea'*(n-4)
 m.checksum(o);diff=[i for i,(x,y) in enumerate(zip(b,o)) if x!=y]
 permitted=lambda i:0x7fdc<=i<0x7fe0 or 0x366c3<=i<0x366c8 or 0x369f8<=i<0x36a04 or 0x37425<=i<0x37431 or any(p<=i<p+n for p,n in regions)
 assert all(permitted(i) for i in diff)
 return bytes(o),dict(input_sha256=hashlib.sha256(b).hexdigest(),output_sha256=hashlib.sha256(o).hexdigest(),excluded='Catria name1C class09/06, original palette/gfx/anim',changed_byte_count=len(diff),added_code=[dict(pc=f'{p:06x}',length=n) for p,n in regions],preservation='All prior asset data and code unchanged; only top hook jumps/checksum/exclusion code changed',unused_data='Old Catria palettes remain unreachable for excluded classes to preserve prior builders and component bytes',runtime='Catria and other-target dispatch regression required')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('input');a.add_argument('--out',required=True);a.add_argument('--report',required=True);v=a.parse_args();assert Path(v.input).resolve()!=Path(v.out).resolve();o,r=build(Path(v.input).read_bytes());Path(v.out).write_bytes(o);Path(v.report).write_text(json.dumps(r,indent=2)+'\n')

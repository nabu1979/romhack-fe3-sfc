#!/usr/bin/env python3
"""Development ROM only: normal layout, split-OBJ mercenary candidate."""
import argparse,json,hashlib
from pathlib import Path
import build_hair_patch as m
import build_dismounted_patch as d
import build_adopted_hair_patch as e
from build_mercenary_split_buffers import build as buffers
CODE=0x330000;GFX=0x338000;ANIMS={30:0x340000,31:0x342000};PAL=0x344000

def palette_code():
 a=d.Asm();a.emit(0x48);a.word(0x29,255);a.word(0xc9,17);a.cond(0xd0,'fallback');d.physical_battle_gate(a);a.emit(0x8a);a.word(0x29,255)
 for i,n in enumerate((13,18,25,26)):a.word(0xc9,n);a.cond(0xf0,f'yes{i}')
 a.br('fallback')
 for i in range(4):a.label(f'yes{i}');a.emit(0x68);a.word(0xa9,(73,74,78,79)[i]);a.jump(0x86e6e8)
 a.label('fallback');a.emit(0x68);a.jump(m.bus(e.BASE));return a.done()
def pointer_code(kind):
 a=d.Asm();a.emit(8,0xa3,2)
 callers={'gfx':[(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1)],'anim':[(0xf31e,0),(0xf345,1)]}[kind]
 for ret,side in callers:a.word(0xc9,ret);a.cond(0xf0,f's{side}')
 a.br('fallback')
 for side in (0,1):
  a.label(f's{side}')
  if kind=='anim':a.emit(0xa5,3);a.word(0xc9,0x89fe if side else 0x7afe);a.cond(0xd0,'fallback')
  else:a.emit(0xa5,0x17);a.word(0x29,255);a.word(0xc9,17);a.cond(0xd0,'fallback')
  a.word(0xad,0x1012+side);a.word(0x29,255);a.word(0xc9,17);a.cond(0xd0,'fallback');a.word(0xad,0x0763+side);a.word(0x29,255)
  for n in (13,18,25,26):a.word(0xc9,n);a.cond(0xf0,'selected')
  a.br('fallback')
 a.label('selected');d.physical_battle_gate(a)
 ptrs={'gfx':m.bus(GFX)} if kind=='gfx' else {i:m.bus(p) for i,p in ANIMS.items()}
 if kind=='gfx':a.br('pgfx')
 else:
  a.emit(0xa5,0x15)
  for i in ANIMS:a.word(0xc9,i);a.cond(0xf0,f'p{i}')
  a.br('fallback')
 for k,p in ptrs.items():
  a.label(f'p{k}');a.emit(0x28);a.word(0xa9,p>>8);a.emit(0x85,0x72);a.word(0xa9,p&65535);a.emit(0x85,0x71);a.jump(0x86ea04 if kind=='gfx' else 0x86f431)
 a.label('fallback');a.emit(0x28);a.jump(m.bus(d.BASE+(0x200 if kind=='gfx' else 0x400)));return a.done()
def build(rom,mc,dc,mapping,colours):
 base,prior=e.build(rom,mc,dc,mapping);out=bytearray(base);reports=[];shared=None
 for i,name in enumerate(('ogma','navarre','caesar','radd')):
  gfx,anims,pal,r=buffers(rom,colours[name]['colours']);assert shared is None or shared==(gfx,anims);shared=(gfx,anims);reports.append(dict(name=name,**r));out[PAL+i*256:PAL+(i+1)*256]=pal;off=m.TABLE_PC+(73,74,78,79)[i]*3;out[off:off+3]=m.bus(PAL+i*256).to_bytes(3,'little')
 for off,buf in [(GFX,gfx)]+[(ANIMS[k],v) for k,v in anims.items()]:
  packed=d.literal_compress(buf);assert len(packed)<0x8000 if off==GFX else len(packed)<0x2000;out[off:off+len(packed)]=packed
 for off,code in [(CODE,palette_code()),(CODE+0x1000,pointer_code('gfx')),(CODE+0x2000,pointer_code('anim'))]:assert len(code)<0x1000;out[off:off+len(code)]=code
 for off,target,n in [(0x366c3,CODE,5),(0x369f8,CODE+0x1000,12),(0x37425,CODE+0x2000,12)]:out[off:off+n]=m.longjump(m.bus(target))+b'\xea'*(n-4)
 assert CODE+0x3000<=GFX and GFX+0x8000<=min(ANIMS.values()) and max(ANIMS.values())+0x2000<=PAL
 m.checksum(out);return bytes(out),dict(status='DEVELOPMENT_NOT_FOR_DISTRIBUTION',output_sha256=hashlib.sha256(out).hexdigest(),prior=prior,static=reports,gate='Both raw weapons00..28 except09; palette/gfx/anim together. Unknown caller fallback.',limitations=['Class12 hero not implemented','Dynamic OAM limits and effects unverified'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);p.add_argument('--report',required=True);a=p.parse_args();assert Path(a.rom).resolve()!=Path(a.out).resolve();cfg=Path('config');c=json.loads((cfg/'dismounted-sisters-experimental.json').read_text());b=Path(a.rom).read_bytes();o,r=build(b,json.loads((cfg/c['mounted_config']).read_text()),c['dismounted'],json.loads(Path('docs/dismounted-remap-manifest.json').read_text()),json.loads((cfg/'mercenary-hair-proposed.json').read_text())['characters']);Path(a.out).write_bytes(o);Path(a.report).write_text(json.dumps(r,indent=2)+'\n')

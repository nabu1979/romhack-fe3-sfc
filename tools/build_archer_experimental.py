#!/usr/bin/env python3
"""Normal-layout development build with explicitly adopted archers. Not a release."""
import argparse,json,struct,hashlib,colorsys
from pathlib import Path
import build_bishop_experimental as prev
import build_hair_patch as m
import build_dismounted_patch as d
from inspect_archer_hair import derive
from inspect_pegasus_frames import pc,readptr
from inspect_rom import decompress
from reencode_original_tokens import reencode
CODE=0x380000;GFX=0x388000;PAL=0x390000
TARGETS=((0x0c,0x0b,81),(0x20,0x0c,82),(0x14,0x0e,83),(0x14,0x0b,84))
def selector():
 a=d.Asm();a.emit(0x48)
 for name,cl,index in TARGETS:
  a.emit(0x68,0x48);a.word(0x29,255);a.word(0xc9,cl);a.cond(0xd0,f'n{index}');a.emit(0x8a);a.word(0x29,255);a.word(0xc9,name);a.cond(0xd0,f'n{index}');a.emit(0x68);a.word(0xa9,index);a.jump(0x86e6e8);a.label(f'n{index}')
 a.emit(0x68);a.jump(m.bus(prev.BASE));return a.done()
def gfxselector():
 a=d.Asm();a.emit(8,0xa3,2)
 for ret,side in [(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1)]:a.word(0xc9,ret);a.cond(0xf0,f's{side}')
 a.br('fallback')
 for side in (0,1):
  a.label(f's{side}');a.emit(0xa5,0x17);a.word(0x29,255);a.word(0xc9,11);a.cond(0xd0,'fallback');a.word(0xad,0x1012+side);a.word(0x29,255);a.word(0xc9,11);a.cond(0xd0,'fallback');a.word(0xad,0x0763+side);a.word(0x29,255);a.word(0xc9,12);a.cond(0xf0,'yes');a.word(0xc9,20);a.cond(0xf0,'yes');a.br('fallback')
 a.label('yes');a.emit(0x28);p=m.bus(GFX);a.word(0xa9,p>>8);a.emit(0x85,0x72);a.word(0xa9,p&65535);a.emit(0x85,0x71);a.jump(0x86ea04)
 a.label('fallback');a.emit(0x28);a.jump(m.bus(0x350000+0x1000));return a.done()
def build(rom,mc,dc,mapping,colours):
 assert m.TABLE_PC+(max(i for _,_,i in TARGETS)+1)*3<=0x300200,'palette table overlaps mounted data'
 base,prior=prev.build(rom,mc,dc,mapping,colours);out=bytearray(base);reports=[]
 for i,(name,cl,index) in enumerate(TARGETS):
  v=derive(rom,cl,'Wolf') if name==20 and cl==11 else derive(rom,cl)
  pp=pc(readptr(rom,0xa87de,cl));pal=bytearray(rom[pp:pp+256])
  for row in v['proposed_colours']:struct.pack_into('<H',pal,row['word_index']*2,int(row['proposed'],16))
  if cl==11:
   g,_=decompress(rom,pc(readptr(rom,0xa88b3,cl)));ng=bytearray(g)
   for p in v['hair_pixels']:
    if p['index']==15:d.set_pixel(ng,p['tile'],p['x'],p['y'],4)
   assert sum(d.get_pixel(g,t,x,y)!=d.get_pixel(ng,t,x,y) for t in range(len(g)//32) for y in range(8) for x in range(8))==32
   packed,token_report=reencode(rom,pc(readptr(rom,0xa88b3,cl)),bytes(ng));v['original_token_reencoding']=token_report;assert len(packed)<0x8000;out[GFX:GFX+len(packed)]=packed
  off=PAL+i*256;out[off:off+256]=pal;tp=m.TABLE_PC+index*3;out[tp:tp+3]=m.bus(off).to_bytes(3,'little');reports.append(v)
 for off,code in [(CODE,selector()),(CODE+0x1000,gfxselector())]:assert len(code)<0x1000;out[off:off+len(code)]=code
 out[0x366c3:0x366c8]=m.longjump(m.bus(CODE))+b'\xea';out[0x369f8:0x36a04]=m.longjump(m.bus(CODE+0x1000))+b'\xea'*8;m.checksum(out)
 return bytes(out),dict(status='DEVELOPMENT_NOT_FOR_DISTRIBUTION',output_sha256=hashlib.sha256(out).hexdigest(),prior=prior,archers=reports,limitations=['Dynamic archers validation pending'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);p.add_argument('--report',required=True);a=p.parse_args();assert Path(a.rom).resolve()!=Path(a.out).resolve();cfg=Path('config');c=json.loads((cfg/'dismounted-sisters-experimental.json').read_text());b=Path(a.rom).read_bytes();o,r=build(b,json.loads((cfg/c['mounted_config']).read_text()),c['dismounted'],json.loads(Path('docs/dismounted-remap-manifest.json').read_text()),json.loads((cfg/'mercenary-hair-proposed.json').read_text())['characters']);Path(a.out).write_bytes(o);Path(a.report).write_text(json.dumps(r,indent=2)+'\n')

#!/usr/bin/env python3
"""Selected male Social Knight dismount hair, with mounted-origin exclusions.
Consumes an integrated v6-compatible build; never creates a chapter/test ROM.
Static/source validated only until separately emulator-tested.
"""
import argparse,json,hashlib,struct,colorsys
from pathlib import Path
import build_hair_patch as m
import build_dismounted_patch as d
from inspect_rom import decompress,portrait_image
from inspect_pegasus_frames import pc,readptr,frames
BASE=0x3c0000; TABLE=0x3c4000; PAL=0x3c5000
PEOPLE=[('abel',4,4),('roshea',0x16,0x16),('luke',0x62,0x76),('rody',0x63,0x77)]

def palette():
 a=d.Asm();a.emit(0x48);a.word(0x29,255);a.word(0xc9,5);a.cond(0xf0,'male');a.word(0xc9,6);a.cond(0xf0,'female');a.br('prior')
 a.label('male');a.emit(0x8a);a.word(0x29,255)
 for i,(_,nm,_) in enumerate(PEOPLE):a.word(0xc9,nm);a.cond(0xf0,f'm{i}')
 a.br('prior')
 for i in range(4):
  a.label(f'm{i}');origin_check(a,3,f'ok{i}','original')
  a.label(f'ok{i}');a.emit(0x68);a.word(0xa9,86+i);a.jump(0x86e6e8)
 a.label('female');a.emit(0x8a);a.word(0x29,255)
 for nm in (0x2f,0x2a):a.word(0xc9,nm);a.cond(0xf0,'pegasus')
 a.word(0xc9,0x61);a.cond(0xf0,'cecil');a.br('prior')
 a.label('pegasus');origin_check(a,9,'prior','original')
 a.label('cecil');origin_check(a,3,'prior','original')
 a.label('original');a.emit(0x68,0x48,0x8a);a.word(0x29,255);a.jump(0x86e6c8)
 a.label('prior');a.emit(0x68);a.jump(m.bus(0x3b0000));return a.done()

def origin_check(a,origin,yes,no):
 # PHA plus E6A4->E6C3 nested JSR frame: outer palette caller is at 5,S.
 k=len(a.b);a.emit(0xa3,5);a.word(0xc9,0xe501);a.cond(0xf0,f'r{k}');a.word(0xc9,0xe5d4);a.cond(0xf0,f'l{k}');a.br(no)
 for side,label in [(0,f'r{k}'),(1,f'l{k}')]:
  a.label(label);a.word(0xad,0x078d+side);a.word(0x29,255);a.word(0xc9,origin);a.cond(0xf0,yes);a.br(no)

def pointer(kind):
 a=d.Asm();a.emit(8,0xa3,2)
 callers={'gfx':[(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1)],'anim':[(0xf31e,0),(0xf345,1)]}[kind]
 for ret,side in callers:a.word(0xc9,ret);a.cond(0xf0,f's{side}')
 a.br('prior')
 for side in (0,1):
  a.label(f's{side}');a.word(0xad,0x1012+side);a.word(0x29,255);a.word(0xc9,6);a.cond(0xd0,'prior');a.word(0xad,0x0763+side);a.word(0x29,255)
  for nm in (0x2a,0x2f):a.word(0xc9,nm);a.cond(0xf0,f'p{side}')
  a.word(0xc9,0x61);a.cond(0xf0,f'c{side}');a.br('prior')
  for label,origin in [(f'p{side}',9),(f'c{side}',3)]:
   a.label(label);a.word(0xad,0x078d+side);a.word(0x29,255);a.word(0xc9,origin);a.cond(0xf0,'prior');a.br('original')
 a.label('original');a.emit(0x28);table=0x9588b3 if kind=='gfx' else 0x958ce9
 for ptr,dest in [(table+1,0x72),(table,0x71)]:a.emit(0xbf);a.b.extend(ptr.to_bytes(3,'little'));a.emit(0x85,dest)
 a.jump(0x86ea04 if kind=='gfx' else 0x86f431)
 a.label('prior');a.emit(0x28);a.jump(m.bus(0x3b1000 if kind=='gfx' else 0x3b2000));return a.done()

def static_audit(original,palettes):
 g,_=decompress(original,pc(readptr(original,0xa88b3,5)))
 po=pc(readptr(original,0xa87de,5));old=struct.unpack('<128H',original[po:po+256])
 checks=hair=diff=0; frame_count=0
 for an in (12,13):
  raw,_=decompress(original,pc(readptr(original,0xa8ce9,an)));_,fs=frames(raw)
  for f in fs:
   frame_count+=1
   for ob in f['objects']:
    if ob['palette']>=2:continue
    for y in range(ob['size']):
     for x in range(ob['size']):
      t=ob['tile']+y//8*16+x//8
      if t*32>=len(g):continue
      v=d.get_pixel(g,t,x%8,y%8)
      if not v:continue
      for half in (0,64):
       ix=half+ob['palette']*16+v
       for pal in palettes:
        nw=struct.unpack_from('<H',pal,ix*2)[0]
        if ob['palette']==0 and v in (8,9):hair+=1
        else:checks+=1;diff+=nw!=old[ix]
 assert diff==0
 return dict(stored_frames=frame_count,nonhair_checks=checks,hair_checks=hair,nonhair_rgb_differences=diff,external_palette_objects='unchanged and omitted from static render',review='All visible index8/9 occurrences inspected in 25 frames; no equipment or body occurrence')

def build(original,b):
 assert hashlib.sha256(original).hexdigest()==m.SHA256
 for off,to in [(0x366c3,0x3b0000),(0x369f8,0x3b1000),(0x37425,0x3b2000)]:assert b[off:off+4]==m.longjump(m.bus(to))
 p=pc(readptr(original,0xa87de,5));src=original[p:p+256];pals=[];report=[]
 for name,nm,pid in PEOPLE:
  raw,_=decompress(original,pc(readptr(original,0x40eb0,pid)));im=portrait_image(raw);ix=im.getpixel((20,8));w=struct.unpack_from('<H',original,0x2be800+pid*32+ix*2)[0];c=[w&31,(w>>5)&31,(w>>10)&31];pal=bytearray(src)
  # Literal portrait main shade, original 8:9 and front:back luminance ratios.
  old=struct.unpack('<128H',src); lum=lambda q:sum(((q&31)*.2126,((q>>5)&31)*.7152,((q>>10)&31)*.0722));base=lum(old[8]);values={}
  for index in (8,9,72,73):
   ratio=lum(old[index])/base;rgb=[min(31,round(v*ratio)) for v in c];nw=rgb[0]|rgb[1]<<5|rgb[2]<<10;struct.pack_into('<H',pal,index*2,nw);values[str(index)]=nw
  assert all(pal[i]==src[i] for i in range(256) if i//2 not in (8,9,72,73));pals.append(bytes(pal));report.append(dict(name=name,name_id=nm,portrait_id=pid,sample=[20,8],portrait_index=ix,portrait_word=w,colours=values,palette_index=86+len(pals)-1))
 o=bytearray(b);regions=[(BASE,palette()),(BASE+0x1000,pointer('gfx')),(BASE+0x2000,pointer('anim')),(TABLE,b[0x3b4000:0x3b4000+86*3]+b''.join(m.bus(PAL+i*256).to_bytes(3,'little') for i in range(4))),(PAL,b''.join(pals))]
 for off,data in regions:assert set(b[off:off+len(data)])=={255};o[off:off+len(data)]=data
 for off,to in [(0x366c3,BASE),(0x369f8,BASE+0x1000),(0x37425,BASE+0x2000)]:o[off:off+4]=m.longjump(m.bus(to))
 for off,to in [(0x366b1,m.bus(TABLE)+1),(0x366b7,m.bus(TABLE))]:o[off:off+3]=to.to_bytes(3,'little')
 m.checksum(o);allowed=lambda i:0x7fdc<=i<0x7fe0 or any(p<=i<p+n for p,n in [(p,len(d)) for p,d in regions]+[(0x366c3,4),(0x369f8,4),(0x37425,4),(0x366b1,3),(0x366b7,3)])
 assert all(allowed(i) for i,(x,y) in enumerate(zip(b,o)) if x!=y)
 return bytes(o),dict(input_sha256=hashlib.sha256(b).hexdigest(),output_sha256=hashlib.sha256(o).hexdigest(),characters=report,status='STATIC_SOURCE_ONLY_RUNTIME_PENDING',scope='Male05 names04/16/62/63 only when source mounted03. Female06 Palla/Est only mounted09, Cecil only mounted03. Paladin/Dragon/unknown source use original assets.',hair_indices=[8,9,72,73],graphics_or_animation_changes=False,static=static_audit(original,pals))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('original');ap.add_argument('base');ap.add_argument('--out',required=True);ap.add_argument('--report',required=True);a=ap.parse_args();assert Path(a.out).resolve() not in (Path(a.original).resolve(),Path(a.base).resolve());o,r=build(Path(a.original).read_bytes(),Path(a.base).read_bytes());Path(a.out).write_bytes(o);Path(a.report).write_text(json.dumps(r,indent=2)+'\n')

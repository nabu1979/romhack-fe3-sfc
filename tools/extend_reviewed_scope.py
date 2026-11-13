#!/usr/bin/env python3
"""Hash-guarded normal-layout extension of v8, no test roster modifications."""
import argparse,hashlib,json,struct,colorsys
from pathlib import Path
import build_hair_patch as m
import build_dismounted_patch as d
from add_social_dismount_hair import origin_check
from inspect_pegasus_frames import pc,readptr,frames
from inspect_rom import decompress,portrait_image
from build_hero_split_buffers import build as hero
from build_mercenary_split_buffers import build as merc
from build_dismounted_manifest import derive
from verify_dismounted_remap import verify
BASE=0x3d0000;TABLE=0x3d4000;PAL=0x3d5000
EXPECTED='6ffdec49703b528fa1d9c7c2caf7ceec55db939620e0142860add5cd9fdc4dbb'
TARGETS=((0x12,25,90,None),(0x12,26,91,None),(14,12,92,None),(6,30,93,10),(6,47,69,10),(6,42,71,10))
def palette():
 a=d.Asm();a.emit(0x48)
 for k,(cl,nm,idx,origin) in enumerate(TARGETS):
  nxt=f'n{k}';a.emit(0x68,0x48);a.word(0x29,255);a.word(0xc9,cl);a.cond(0xd0,nxt);a.emit(0x8a);a.word(0x29,255);a.word(0xc9,nm);a.cond(0xd0,nxt)
  if origin is not None:origin_check(a,origin,f'yes{k}','fallback');a.label(f'yes{k}')
  d.physical_battle_gate(a);a.emit(0x68);a.word(0xa9,idx);a.jump(0x86e6e8);a.label(nxt)
 a.label('fallback');a.emit(0x68);a.jump(m.bus(0x3c0000));return a.done()
def pointer(kind):
 a=d.Asm();a.emit(8,0xa3,2)
 callers={'gfx':[(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1)],'anim':[(0xf31e,0),(0xf345,1)]}[kind]
 for ret,side in callers:a.word(0xc9,ret);a.cond(0xf0,f's{side}')
 a.br('fallback')
 for side in (0,1):
  a.label(f's{side}')
  if kind=='anim':a.emit(0xa5,3);a.word(0xc9,0x89fe if side else 0x7afe);a.cond(0xd0,'fallback')
  for cl,names in [(18,(25,26)),(6,(30,47,42))]:
   nextcl=f'next{side}_{cl}';a.word(0xad,0x1012+side);a.word(0x29,255);a.word(0xc9,cl);a.cond(0xd0,nextcl)
   if kind=='gfx':a.emit(0xa5,0x17);a.word(0x29,255);a.word(0xc9,cl);a.cond(0xd0,'fallback')
   a.word(0xad,0x0763+side);a.word(0x29,255)
   for nm in names:a.word(0xc9,nm);a.cond(0xf0,f'sel{side}_{cl}')
   a.br('fallback');a.label(f'sel{side}_{cl}')
   if cl==6:a.word(0xad,0x078d+side);a.word(0x29,255);a.word(0xc9,10);a.cond(0xd0,'fallback')
   d.physical_battle_gate(a);a.br(f'asset{cl}');a.label(nextcl)
  a.br('fallback')
 for cl,gfx,anims in [(18,0x358000,{32:0x360000,33:0x362000}),(6,d.GFXPC,d.ANIMPCS)]:
  a.label(f'asset{cl}')
  ptrs={0:gfx} if kind=='gfx' else anims
  if kind=='anim':
   a.emit(0xa5,0x15)
   for ix in ptrs:a.word(0xc9,ix);a.cond(0xf0,f'ptr{cl}_{ix}')
   a.br('fallback')
  for ix,p in ptrs.items():
   a.label(f'ptr{cl}_{ix}');v=m.bus(p);a.emit(0x28);a.word(0xa9,v>>8);a.emit(0x85,0x72);a.word(0xa9,v&65535);a.emit(0x85,0x71);a.jump(0x86ea04 if kind=='gfx' else 0x86f431)
 a.label('fallback');a.emit(0x28);a.jump(m.bus(0x3c1000 if kind=='gfx' else 0x3c2000));return a.done()
def build(original,b,radd):
 assert hashlib.sha256(original).hexdigest()==m.SHA256 and hashlib.sha256(b).hexdigest()==EXPECTED
 def oldpal(index):
  pp=pc(readptr(b,0x3c4000,index));return bytearray(b[pp:pp+256])
 def word(p,i):return struct.unpack_from('<H',p,i*2)[0]
 def put(p,i,v):struct.pack_into('<H',p,i*2,v)
 o=bytearray(b);proofs={};pals=[]
 # Both hero hair shades match this character's mercenary shades, not equipment.
 source=oldpal(78);cols={str(h+i):word(source,h+j) for h in (0,64) for i,j in [(8,24),(9,25)]}
 _,_,p,r=hero(original,cols);pals.append(p);proofs['caesar_hero']=r
 _,_,p,r=hero(original,radd['hero_colours']);pals.append(p);proofs['radd_hero']=r
 _,_,p,r=merc(original,radd['mercenary_colours']);pp=pc(readptr(b,0x3c4000,79));o[pp:pp+256]=p;proofs['radd_mercenary']=r
 p=oldpal(83);s=oldpal(81)
 for h in (0,64):
  for src,dst in [(4,15),(9,8),(10,9)]:put(p,h+dst,word(s,h+src))
 # Check all stored Horseman frames: only reviewed palette0 hair indices differ.
 g,_=decompress(original,pc(readptr(original,0xa88b3,14)))
 checks=0
 for ai in (28,29):
  raw,_=decompress(original,pc(readptr(original,0xa8ce9,ai)))
  for f in frames(raw)[1]:
   for ob in f['objects']:
    if ob['palette']>=2:continue
    for y in range(ob['size']):
     for x in range(ob['size']):
      t=ob['tile']+y//8*16+x//8
      if t*32>=len(g):continue
      v=d.get_pixel(g,t,x%8,y%8)
      if not v or ob['palette']==0 and v in (8,9,15):continue
      for h in (0,64):
       ix=h+ob['palette']*16+v;assert word(p,ix)==word(oldpal(83),ix);checks+=1
 proofs['castor_horseman']=dict(nonhair_checks=checks,nonhair_rgb_differences=0,hair_indices=[8,9,15,72,73,79],graphics_changed=False)
 pals.append(bytes(p))
 # Minerva's face sample determines hue only. Existing class06 shading remains.
 pp=pc(readptr(original,0xa87de,6));p=bytearray(original[pp:pp+256]);p[32:64]=p[:32];p[160:192]=p[128:160]
 raw,_=decompress(original,pc(readptr(original,0x40eb0,30)));im=portrait_image(raw);ix=im.getpixel((20,8));w=struct.unpack_from('<H',original,0x2be800+30*32+ix*2)[0]
 rgb=lambda q:((q&31)/31,(q>>5&31)/31,(q>>10&31)/31)
 hue=colorsys.rgb_to_hls(*rgb(w))[0]
 for src,dst in [(1,17),(2,18),(3,31),(65,81),(66,82),(67,95)]:
  _,light,sat=colorsys.rgb_to_hls(*rgb(word(p,src)));c=[round(v*31) for v in colorsys.hls_to_rgb(hue,light,sat)];put(p,dst,c[0]|c[1]<<5|c[2]<<10)
 pals.append(bytes(p));proofs['minerva_dismount']=verify(original,derive(original),decompress(b,d.GFXPC)[0],{i:decompress(b,v)[0] for i,v in d.ANIMPCS.items()},bytes(p));proofs['minerva_sample']=dict(portrait=30,xy=[20,8],index=ix,bgr555=f'{w:04X}',method='portrait hue; original shade lightness/saturation, visual approval pending')
 regions=[(BASE,palette()),(BASE+0x1000,pointer('gfx')),(BASE+0x2000,pointer('anim')),(TABLE,b[0x3c4000:0x3c4000+90*3]+b''.join(m.bus(PAL+i*256).to_bytes(3,'little') for i in range(4))),(PAL,b''.join(pals))]
 for off,data in regions:assert set(b[off:off+len(data)])=={255};o[off:off+len(data)]=data
 for off,to in [(0x366c3,BASE),(0x369f8,BASE+0x1000),(0x37425,BASE+0x2000)]:o[off:off+4]=m.longjump(m.bus(to))
 for off,to in [(0x366b1,m.bus(TABLE)+1),(0x366b7,m.bus(TABLE))]:o[off:off+3]=to.to_bytes(3,'little')
 m.checksum(o)
 raddpc=pc(readptr(b,0x3c4000,79))
 allowed=[(p,len(v)) for p,v in regions]+[(raddpc,256),(0x366c3,4),(0x369f8,4),(0x37425,4),(0x366b1,3),(0x366b7,3),(0x7fdc,4)]
 assert all(any(p<=i<p+n for p,n in allowed) for i,(x,y) in enumerate(zip(b,o)) if x!=y)
 return bytes(o),dict(base_sha256=EXPECTED,sha256=hashlib.sha256(o).hexdigest(),status='STATIC_VERIFIED_RUNTIME_PENDING',targets=TARGETS,proofs=proofs,unchanged='Mounted dragon, all paladin, all non-target routing delegates to v8. No chapter/unit roster changes.',limitations=['physical-only gate for added routing','visual approval pending; original and split-buffer static checks are not full emulator playthrough'])
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('original');a.add_argument('base');a.add_argument('--radd',required=True);a.add_argument('--out',required=True);a.add_argument('--report',required=True);v=a.parse_args();assert Path(v.out).resolve() not in (Path(v.original).resolve(),Path(v.base).resolve());o,r=build(Path(v.original).read_bytes(),Path(v.base).read_bytes(),json.loads(Path(v.radd).read_text()));Path(v.out).write_bytes(o);Path(v.report).write_text(json.dumps(r,indent=2)+'\n')

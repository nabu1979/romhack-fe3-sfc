#!/usr/bin/env python3
"""v11: owner-approved seven additional people; normal layout, existing assets."""
import argparse,hashlib,json,struct
from pathlib import Path
import build_hair_patch as m
import build_dismounted_patch as d
from add_social_dismount_hair import origin_check
from apply_confirmed_portrait_colours import ROLES
from inspect_pegasus_frames import pc,readptr
EXPECTED='0544aa246bdeb05b4c72b6ed15018bd5fda13580e651c3edd6a9d998f0b65381'
BASE=0x3e0000;TABLE=0x3e4000;PAL=0x3e5000
# class, name ID, portrait ID, source v10 palette, new palette, origin guard.
TARGETS=((17,0x70,130,73,94,None),(18,0x70,130,75,95,None),
 (22,0x6e,128,72,96,None),(24,0x6e,128,77,97,None),
 (22,0x69,124,72,98,None),(24,0x69,124,77,99,None),
 (24,0x86,97,77,100,None),(24,0x1f,141,77,101,None),
 (11,0x65,121,81,102,None),(14,0x65,121,83,103,None),
 (5,0x13,19,86,104,3))
GATED=(17,18,11)
def palette():
 a=d.Asm();a.emit(0x48)
 for cl,nm,pid,src,idx,origin in TARGETS:
  nxt=f'n{idx}';a.emit(0x68,0x48);a.word(0x29,255);a.word(0xc9,cl);a.cond(0xd0,nxt);a.emit(0x8a);a.word(0x29,255);a.word(0xc9,nm);a.cond(0xd0,nxt)
  if origin is not None:origin_check(a,origin,f'ok{idx}','fallback');a.label(f'ok{idx}')
  if cl in GATED:d.physical_battle_gate(a)
  a.emit(0x68);a.word(0xa9,idx);a.jump(0x86e6e8);a.label(nxt)
 a.label('fallback');a.emit(0x68);a.jump(m.bus(0x3d0000));return a.done()
def pointer(kind):
 a=d.Asm();a.emit(8,0xa3,2)
 callers={'gfx':[(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1)],'anim':[(0xf31e,0),(0xf345,1)]}[kind]
 for ret,side in callers:a.word(0xc9,ret);a.cond(0xf0,f's{side}')
 a.br('fallback')
 for side in (0,1):
  a.label(f's{side}')
  if kind=='anim':a.emit(0xa5,3);a.word(0xc9,0x89fe if side else 0x7afe);a.cond(0xd0,'fallback')
  for cl,nm in ((17,0x70),(18,0x70),(11,0x65)):
   if kind=='anim' and cl==11:continue
   nxt=f'n{side}_{cl}';a.word(0xad,0x1012+side);a.word(0x29,255);a.word(0xc9,cl);a.cond(0xd0,nxt)
   if kind=='gfx':a.emit(0xa5,0x17);a.word(0x29,255);a.word(0xc9,cl);a.cond(0xd0,'fallback')
   a.word(0xad,0x0763+side);a.word(0x29,255);a.word(0xc9,nm);a.cond(0xd0,'fallback');d.physical_battle_gate(a);a.br(f'asset{cl}');a.label(nxt)
  a.br('fallback')
 assets=[(17,0x338000,{30:0x340000,31:0x342000}),(18,0x358000,{32:0x360000,33:0x362000})]+([(11,0x388000,{})] if kind=='gfx' else [])
 for cl,gfx,anims in assets:
  a.label(f'asset{cl}');ptrs={0:gfx} if kind=='gfx' else anims
  if kind=='anim':
   a.emit(0xa5,0x15)
   for ix in ptrs:a.word(0xc9,ix);a.cond(0xf0,f'p{cl}_{ix}')
   a.br('fallback')
  for ix,p in ptrs.items():
   a.label(f'p{cl}_{ix}');v=m.bus(p);a.emit(0x28);a.word(0xa9,v>>8);a.emit(0x85,0x72);a.word(0xa9,v&65535);a.emit(0x85,0x71);a.jump(0x86ea04 if kind=='gfx' else 0x86f431)
 a.label('fallback');a.emit(0x28);a.jump(m.bus(0x3d1000 if kind=='gfx' else 0x3d2000));return a.done()
def build(base,colours):
 assert hashlib.sha256(base).hexdigest()==EXPECTED,'v10 hash mismatch'
 o=bytearray(base);pals=[];records=[]
 for cl,nm,pid,src,idx,origin in TARGETS:
  off=pc(readptr(base,0x3d4000,src));old=base[off:off+256];p=bytearray(old);c=colours['characters'][str(pid)];allowed=set()
  assert c['main']==int(c['counts'][0]['bgr555'],16)
  for half in (0,64):
   for entries,key in zip(ROLES[cl],('shadow','main','highlight')):
    for i in entries:at=(half+i)*2;struct.pack_into('<H',p,at,c[key]);allowed.update((at,at+1))
  assert all(x==y or i in allowed for i,(x,y) in enumerate(zip(old,p)))
  pals.append(bytes(p));records.append(dict(name_id=nm,portrait_id=pid,class_id=cl,palette=idx,origin=origin,source_palette=src,main=c['main'],hair_word_indices=sorted(i//2 for i in allowed if i%2==0)))
 regions=[(BASE,palette()),(BASE+0x1000,pointer('gfx')),(BASE+0x2000,pointer('anim')),(TABLE,base[0x3d4000:0x3d4000+94*3]+b''.join(m.bus(PAL+i*256).to_bytes(3,'little') for i in range(len(pals)))),(PAL,b''.join(pals))]
 for off,data in regions:assert len(data)<0x1000 and set(base[off:off+len(data)])=={255};o[off:off+len(data)]=data
 for off,to in [(0x366c3,BASE),(0x369f8,BASE+0x1000),(0x37425,BASE+0x2000)]:o[off:off+4]=m.longjump(m.bus(to))
 for off,to in [(0x366b1,m.bus(TABLE)+1),(0x366b7,m.bus(TABLE))]:o[off:off+3]=to.to_bytes(3,'little')
 m.checksum(o);allowed_regions=[(p,len(v)) for p,v in regions]+[(0x366c3,4),(0x369f8,4),(0x37425,4),(0x366b1,3),(0x366b7,3),(0x7fdc,4)]
 changed=[i for i,(a,b) in enumerate(zip(base,o)) if a!=b];assert all(any(p<=i<p+n for p,n in allowed_regions) for i in changed)
 return bytes(o),dict(base_sha256=EXPECTED,sha256=hashlib.sha256(o).hexdigest(),changed_bytes=len(changed),targets=records,old_palettes_and_assets_unchanged=True,normal_roster_unchanged=True,limitations=['physical-only mercenary/hero/hunter gates','static verification is not full game validation','Linde portrait141 colours used for common name31 in both parts; mage unchanged'])
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('base');a.add_argument('--colours',default=str(Path(__file__).resolve().parents[1]/'config/additional-portrait-hair-colours.json'));a.add_argument('--out',required=True);a.add_argument('--report',required=True);v=a.parse_args();assert Path(v.out).resolve()!=Path(v.base).resolve();o,r=build(Path(v.base).read_bytes(),json.loads(Path(v.colours).read_text()));Path(v.out).write_bytes(o);Path(v.report).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')

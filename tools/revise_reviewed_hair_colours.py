#!/usr/bin/env python3
"""Review colour-only overlay on hash-guarded v6. No routing/graphics changes."""
import argparse,hashlib,json,struct
from pathlib import Path
import build_hair_patch as base
from inspect_pegasus_frames import pc,readptr
from inspect_rom import decompress
from build_mercenary_split_buffers import build as merc
from build_hero_split_buffers import build as hero
from build_dismounted_manifest import derive
from verify_dismounted_remap import verify
import build_dismounted_patch as dis
EXPECTED='87d6b3a0da2be8efe948d88491cc49b2ec923758943f8a38914d0084286d4463'
def word(b,p,i):return struct.unpack_from('<H',b,p+i*2)[0]
def rgb(w):return (w&31,w>>5&31,w>>10&31)
def pack(c):return c[0]|c[1]<<5|c[2]<<10

def build(original,previous):
 assert hashlib.sha256(original).hexdigest()==base.SHA256
 assert hashlib.sha256(previous).hexdigest()==EXPECTED
 o=bytearray(previous);table=0x3b4000;changes=[];proofs={}
 def apply(index,values):
  p=pc(readptr(o,table,index))
  for i,v in values.items():
   old=word(o,p,i);struct.pack_into('<H',o,p+2*i,v)
   changes.append(dict(palette_index=index,palette_pc=hex(p),word_index=i,old=f'{old:04X}',new=f'{v:04X}'))
  return bytes(o[p:p+256])
 hp=pc(readptr(original,0xa87de,0x12))
 # Same main/shadow as original Hero in each original palette half.
 ogmah={str(i):word(original,hp,i) for i in (8,9,72,73)}
 ogmam={str(h+i):word(original,hp,h+i) for h in (0,64) for i in (7,8,9)}
 # Navarre portrait main sample is 0x08CC=(12,6,2). Dark-brown shade, not hue-only recolouring.
 navh={str(h+i):v for h in (0,64) for i,v in [(8,0x08cc),(9,pack((8,4,1))) ]}
 navm={str(h+i):v for h in (0,64) for i,v in [(7,pack((17,10,5))),(8,0x08cc),(9,pack((8,4,1))) ]}
 for name,idx,cols,fn,mapping in [('ogma_mercenary',73,ogmam,merc,{7:23,8:24,9:25}),('navarre_mercenary',74,navm,merc,{7:23,8:24,9:25}),('ogma_hero',75,ogmah,hero,{8:26,9:30}),('navarre_hero',76,navh,hero,{8:26,9:30})]:
  values={h+dst:cols[str(h+src)] for h in (0,64) for src,dst in mapping.items()}
  pal=apply(idx,values);_,_,expected,proof=fn(original,cols)
  assert pal==expected,(name,'palette differs from independently verified split builder')
  proofs[name]={k:v for k,v in proof.items() if k not in ('frame_objs','effect_tile_clones')}
 tp=pc(readptr(original,0xa87de,0x13));thief=word(original,tp,14);assert thief==word(original,tp,78)==0x7d99
 # The source has one head colour. Use it exactly as middle shade; derive +/-4 BGR555 steps for Est's 3-shade artwork.
 shades=[pack(tuple(max(0,min(31,c+d)) for c in rgb(thief))) for d in (-4,0,4)]
 apply(68,{h+i:v for h in (0,64) for i,v in zip((1,2,3),shades)})
 pal=apply(71,{h+i:v for h in (0,64) for i,v in zip((17,18,31),shades)})
 proofs['est_dismounted']=verify(original,derive(original),decompress(o,dis.GFXPC)[0],{i:decompress(o,p)[0] for i,p in dis.ANIMPCS.items()},pal)
 # Only existing reviewed hair palette slots plus checksum may differ. No sprite/selector/animation bytes change.
 allowed={0x7fdc,0x7fdd,0x7fde,0x7fdf}
 for c in changes:allowed.update((int(c['palette_pc'],16)+2*c['word_index'],int(c['palette_pc'],16)+2*c['word_index']+1))
 base.checksum(o);actual=[i for i,(a,b) in enumerate(zip(previous,o)) if a!=b];assert all(i in allowed for i in actual)
 report=dict(status='COLOUR_OVERLAY_STATIC_VERIFIED_RUNTIME_NOT_RUN',base_sha256=EXPECTED,sha256=hashlib.sha256(o).hexdigest(),changes=changes,changed_bytes=len(actual),proofs=proofs,est_source=dict(class_id='13',not_julian_class='31',palette_pc=hex(tp),word_indices=[14,78],bgr555=f'{thief:04X}',shades=[f'{s:04X}' for s in shades],note='User-selected ordinary Thief head colour. Source has one hue; dark/light shades derived, not three colours copied from source.'),navarre=dict(main='08CC',shadow='0488',highlight='1551',note='Main matches recorded portrait sample. Shadow/highlight derived, pending visual user review.'),preservation='All v6 code, routing, graphics, animation, other characters and classes byte-identical. Existing v6 routing limitations remain; this overlay does not resolve dragon hold guards.',runtime='Not run for this overlay; do not claim runtime validation.')
 return bytes(o),report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('original');p.add_argument('base');p.add_argument('--out',required=True);p.add_argument('--report',required=True);a=p.parse_args();assert Path(a.out).resolve() not in (Path(a.original).resolve(),Path(a.base).resolve());o,r=build(Path(a.original).read_bytes(),Path(a.base).read_bytes());Path(a.out).write_bytes(o);Path(a.report).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('changes','proofs')}))

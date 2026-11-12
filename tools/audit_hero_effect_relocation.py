#!/usr/bin/env python3
"""Read-only original Hero palette1 clone/fade audit. Does not build a ROM."""
import argparse,json,hashlib,struct
from pathlib import Path
from collections import defaultdict
from inspect_rom import decompress
from inspect_pegasus_frames import pc,readptr,frames,SHA
from build_dismounted_patch import get_pixel

def audit(b):
 assert hashlib.sha256(b).hexdigest()==SHA
 g,_=decompress(b,pc(readptr(b,0xa88b3,18))); used=defaultdict(set);effects=set();n=0
 for ix in (32,33):
  d,_=decompress(b,pc(readptr(b,0xa8ce9,ix)))
  for f in frames(d)[1]:
   n+=1
   for o in f['objects']:
    for yy in range(o['size']//8):
     for xx in range(o['size']//8):
      t=o['tile']+yy*16+xx;used[t].add(o['palette'])
      if o['palette']==1:effects.add(t)
 spare=sorted(set(range(len(g)//32))-used.keys());clones=dict(zip(sorted(effects),spare))
 assert len(clones)==len(effects)
 pp=pc(readptr(b,0xa87de,18));p=struct.unpack_from('<128H',b,pp)
 assert all(p[h+16+i]==0 for h in (0,64) for i in (1,3,4,5))
 assert all(get_pixel(g,t,x,y) in (0,1,3,4,5) for t in effects for y in range(8) for x in range(8))
 lengths={w:int.from_bytes(b[0xa8b82+4*w:0xa8b84+4*w],'little') for w in range(15) if w!=9}
 assert set(lengths.values())=={512}
 assert max(clones.values())<240
 # Original verified routine: no colour-index-dependent arithmetic.
 raw=b[0x35b34:0x35ba9]
 assert raw.hex()=='8be220a97e48abc220a90000851d8517eb480a0a851b684a4a4a8519a90000851fb90000e220291f186517c91f9002a91f8515eb297c18651cc97c9002a97c8516c220b9000029e003186519c9e0039003a9e00305159d0000c8c8e8e8a51f1ac9300090ba9838e96000a8a51d1ac920009099ab60'
 return dict(rom_sha256=SHA,frames=n,gfx_bytes=len(g),source_effect_tile_palettes={t:sorted(used[t]) for t in sorted(effects)},effect_clone_tiles=clones,unused_destinations_confirmed_all_saved_frames=True,ordinary_sword_weapon_bytes=lengths,weapon_overlay_tile_interval=[240,255],fade=dict(pc='035B34',sha256=hashlib.sha256(raw).hexdigest(),colours=48,stages=32,black_words_all_equal=True,transform='componentwise saturating +stage; independent of colour index'),limitations=['Stored-frame inventory is not a whole-battle dynamic trace','Magic/special weapon and opponent-effect exclusions must be applied to the whole battle','OBJ allocation, VRAM writes and runtime effect sequences require emulator verification'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args();r=audit(Path(a.rom).read_bytes());Path(a.out).write_text(json.dumps(r,indent=2)+'\n');print(r)

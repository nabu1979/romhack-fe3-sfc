#!/usr/bin/env python3
"""Original Rev1 hero52-frame manually reviewed head boxes; no ROM writes."""
import argparse,json,hashlib,collections
from pathlib import Path
from inspect_rom import decompress,planar_tiles
from inspect_pegasus_frames import pc,readptr,frames,SHA
B0=(10,13,-15,-12);B1=(9,11,-13,-12);B4=(8,10,-13,-12);B6=(8,10,-12,-11);B7=(-1,1,-7,-6);B15=(-2,0,-9,-8)
BOX32=[B0,B1,B1,B1,B4,B4,B6]+[B7]*8+[B15]*11+[B7,B7,None,(9,11,-9,-8),(-1,1,-9,-8),(11,13,-13,-12),B0,(22,24,-13,-12)]+[(29,31,-9,-8)]*5+[B7,B7,(11,13,-13,-12)]
BOXES={32:BOX32,33:BOX32[32:]}
def derive(b):
 assert hashlib.sha256(b).hexdigest()==SHA;g,_=decompress(b,pc(readptr(b,0xa88b3,18)));at=planar_tiles(g,16);hair={};non={};occ=[];pal1=collections.Counter();tileusage=collections.defaultdict(set)
 for ix,boxes in BOXES.items():
  raw,_=decompress(b,pc(readptr(b,0xa8ce9,ix)));_,fs=frames(raw);assert len(fs)==len(boxes),(ix,len(fs),len(boxes))
  for f,box in zip(fs,boxes):
   hits=[]
   for oi,o in enumerate(f['objects']):
    if o['external_palette']:continue
    for y in range(o['size']):
     for x in range(o['size']):
      t=o['tile']+y//8*16+x//8
      if t>=len(g)//32:continue
      v=at.getpixel((t%16*8+x%8,t//16*8+y%8));key=(t,x%8,y%8);sx=o['x']+(o['size']-1-x if o['hflip'] else x);sy=o['y']+(o['size']-1-y if o['vflip'] else y)
      if v:tileusage[t].add((o['palette'],v))
      if o['palette']==1 and v:pal1[v]+=1
      if o['palette'] or v not in (8,9,15):continue
      data=dict(tile=t,x=x%8,y=y%8,index=v)
      if box and box[0]<=sx<=box[1] and box[2]<=sy<=box[3]:hair[key]=data;hits.append(dict(object_index=oi,screen_x=sx,screen_y=sy,**data))
      else:non[key]=data
   occ.append(dict(selector_index=ix,frame=f['frame'],head_box=box,hair_hits=hits))
 assert not(set(hair)&set(non)),'source hair/nonhair reuse'
 ht={k[0] for k in hair};return dict(rom_sha256=SHA,class_id=18,classification='Manual reviewed head bounding boxes, restricted to indices8/9/15; not outlines',hair_pixels=list(hair.values()),excluded_nonhair_pixels=list(non.values()),hair_counts=dict(collections.Counter(p['index'] for p in hair.values())),occurrences=occ,palette1_nonzero_occurrences=dict(pal1),hair_tile_index_usage={t:sorted(tileusage[t]) for t in sorted(ht)},limitations=['Static original frames only','No character adoption beyond Ogma/Navarre','No modified ROM generated'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args();m=derive(Path(a.rom).read_bytes());Path(a.out).write_text(json.dumps(m,indent=2)+'\n');print(len(m['hair_pixels']),m['hair_counts'],m['palette1_nonzero_occurrences'],m['hair_tile_index_usage'])

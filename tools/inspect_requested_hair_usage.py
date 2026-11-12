#!/usr/bin/env python3
"""Read-only candidate index occurrence audit. Masks are not hair classification."""
import argparse,sys,json,hashlib,collections
from pathlib import Path
from PIL import Image,ImageDraw
from inspect_rom import decompress,planar_tiles
from inspect_pegasus_frames import pc,readptr,SHA
ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--root',default='private');a=ap.parse_args();b=Path(a.rom).read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
for cl,indices in [(17,[7,8,9]),(49,[14]),(22,[10])]:
 p=Path(a.root)/f'requested-{hex(cl)}';m=json.load(open(p/'metadata.json'));g,_=decompress(b,pc(readptr(b,0xa88b3,cl)));at=planar_tiles(g,16);rows=[];source=collections.defaultdict(list)
 for an in m['animations']:
  for f in an['frames']:
   im=Image.new('RGBA',(192,192));hits=[]
   for oi,ob in reversed(list(enumerate(f['objects']))):
    if ob['external_palette']:continue
    for yy in range(ob['size']):
     for xx in range(ob['size']):
      ti=ob['tile']+yy//8*16+xx//8
      if ti>=len(g)//32:continue
      v=at.getpixel((ti%16*8+xx%8,ti//16*8+yy%8));x=ob['x']+(ob['size']-1-xx if ob['hflip'] else xx);y=ob['y']+(ob['size']-1-yy if ob['vflip'] else yy)
      if not v:continue
      hit=ob['palette']==0 and v in indices
      if 0<=x+80<192 and 0<=y+112<192:im.putpixel((x+80,y+112),((255,40,40,255) if hit else (45,45,45,255)))
      if hit:
       h=dict(object_index=oi,x=x,y=y,tile=ti,tx=xx%8,ty=yy%8,index=v);hits.append(h);source[f'{ti:03x}:{xx%8}:{yy%8}:{v}'].append([an['selector_index'],f['frame'],oi,x,y])
   im.save(p/f"hair-mask-{an['selector_index']}-{f['frame']}.png");rows.append(dict(animation=an['selector_index'],frame=f['frame'],hits=hits))
 s=Image.new('RGB',(1500,((len(rows)+9)//10)*180),'#777');d=ImageDraw.Draw(s)
 for i,r in enumerate(rows):
  im=Image.open(p/f"hair-mask-{r['animation']}-{r['frame']}.png").crop((20,20,145,145)).resize((150,150));x=i%10*150;y=i//10*180;s.paste(im,(x,y+22),im);d.text((x,y),f"{r['animation']}/{r['frame']} n={len(r['hits'])}",fill='white')
 s.save(p/'candidate-hair-all-masks.png');(p/'candidate-hair-usage.json').write_text(json.dumps(dict(class_id=cl,indices=indices,frames=rows,unique_source_pixels=len(source),source_occurrences=source,classification='candidate color indices only, not approved hair pixels'),indent=2)+'\n')
 print(hex(cl),len(rows),len(source),sum(len(r['hits']) for r in rows))

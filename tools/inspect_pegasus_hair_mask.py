#!/usr/bin/env python3
"""Read-only OAM pixel provenance for Pegasus palette0 indices1..3."""
import argparse,json,hashlib,struct
from pathlib import Path
from PIL import Image,ImageDraw
from inspect_pegasus_frames import pc,readptr,SHA
from inspect_rom import decompress,planar_tiles,snes_rgb
COLORS={1:(255,0,0,255),2:(0,255,0,255),3:(0,128,255,255)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--evidence',required=True);a=ap.parse_args();b=Path(a.rom).read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
 out=Path(a.evidence);meta=json.loads((out/'pegasus_metadata.json').read_text());gfx,_=decompress(b,pc(int(meta['gfx_bus'],16)));atlas=planar_tiles(gfx,16);rows=[]
 for anim in meta['animations']:
  sheet=Image.new('RGB',(5*400,((len(anim['frames'])+4)//5)*260),'#777');dr=ImageDraw.Draw(sheet)
  for f in anim['frames']:
   mask=Image.new('RGBA',(160,160));coords=[]
   for ob in reversed(f['objects']):
    if ob['external_palette']:continue
    s=ob['size']
    for yy in range(s):
     for xx in range(s):
      ti=ob['tile']+(yy//8)*16+xx//8;v=atlas.getpixel(((ti%16)*8+xx%8,(ti//16)*8+yy%8))
      x=ob['x']+64+(s-1-xx if ob['hflip'] else xx);y=ob['y']+96+(s-1-yy if ob['vflip'] else yy)
      if v and 0<=x<160 and 0<=y<160:
       hit=ob['palette']==0 and v in COLORS
       mask.putpixel((x,y),COLORS[v] if hit else (45,45,45,255))
       if hit:coords.append(dict(x=x-64,y=y-96,tile=ti,tx=xx%8,ty=yy%8,index=v))
   original=Image.open(out/f'pegasus-anim{anim["selector_index"]}-frame{f["frame"]:02d}.png')
   # identical fixed region around rider, with enough room for posture changes
   crop=(40,32,120,124);orig=original.crop(crop).resize((200,230),Image.Resampling.NEAREST);m=mask.crop(crop).resize((200,230),Image.Resampling.NEAREST)
   x=f['frame']%5*400;y=f['frame']//5*260;sheet.paste(orig,(x,y+25),orig);sheet.paste(m,(x+200,y+25),m);dr.text((x+3,y+4),f'{f["frame"]}: original | idx1 red/2 green/3 blue',fill='white')
   mask.save(out/f'pegasus-anim{anim["selector_index"]}-frame{f["frame"]:02d}-mask123.png');rows.append(dict(animation=anim['selector_index'],frame=f['frame'],hits=coords))
  sheet.save(out/f'pegasus-anim{anim["selector_index"]}-mask123-sheet.png')
 (out/'pegasus_mask123_metadata.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':main()

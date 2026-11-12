#!/usr/bin/env python3
"""Offline palette-only previews; never substitutes for emulator validation."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw
from inspect_rom import snes_rgb

def main():
 ap=argparse.ArgumentParser();ap.add_argument('evidence');ap.add_argument('config');ap.add_argument('--out',required=True);a=ap.parse_args()
 source=Path(a.evidence);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 config=json.loads(Path(a.config).read_text());rows=json.loads((source/'pegasus_mask123_metadata.json').read_text());report=[]
 for row in rows:
  anim,frame=row['animation'],row['frame'];original=Image.open(source/f'pegasus-anim{anim}-frame{frame:02d}.png').convert('RGBA')
  allowed={(hit['x']+64,hit['y']+96) for hit in row['hits']}
  for name,changes in config['characters'].items():
   im=original.copy()
   for hit in row['hits']:
    x,y=hit['x']+64,hit['y']+96
    if 0<=x<im.width and 0<=y<im.height:im.putpixel((x,y),(*snes_rgb(changes[str(hit['index'])]),255))
   diff={(x,y) for y in range(im.height) for x in range(im.width) if im.getpixel((x,y))!=original.getpixel((x,y))}
   assert diff<=allowed
   im.save(out/f'{name}-anim{anim}-frame{frame:02d}.png')
   report.append(dict(name=name,animation=anim,frame=frame,changed_pixels=len(diff),outside_hair_changes=len(diff-allowed)))
 # compact representative portrait / original / proposed with no filtering
 sheet=Image.new('RGB',(800,3*340+35),'#ddd');d=ImageDraw.Draw(sheet)
 d.text((8,8),'OFFLINE PROTOTYPE: portrait | original battle sprite | proposed (not emulator capture)',fill='black')
 for r,(name,pid) in enumerate([('palla',47),('catria',28),('est',42)]):
  y=r*340+35;d.text((8,y),name,fill='black')
  portrait=source.parent/'extracted'/f'portrait-{pid:02x}.png';p=Image.open(portrait).resize((144,192),Image.Resampling.NEAREST);sheet.paste(p,(20,y+24))
  original=Image.open(source/'pegasus-anim20-frame00.png');new=Image.open(out/f'{name}-anim20-frame00.png')
  for x,im in [(190,original),(485,new)]:
   im=im.crop((32,24,112,128)).resize((240,312),Image.Resampling.NEAREST);sheet.paste(im,(x,y+20),im)
 sheet.save(out/'sisters-comparison.png');(out/'static-diff-report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()

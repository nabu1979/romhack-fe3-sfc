"""Read-only representative palette-index masks after inspect_class_frames extraction."""
import argparse,sys,json,struct
sys.path.insert(0,'tools')
from inspect_rom import decompress,planar_tiles
from inspect_pegasus_frames import pc,readptr
from PIL import Image,ImageDraw
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--root',default='private');args=ap.parse_args()
b=Path(args.rom).read_bytes()
from inspect_pegasus_frames import SHA
import hashlib
assert hashlib.sha256(b).hexdigest()==SHA
for c in [17,18,19,49,22]:
 p=Path(args.root)/f'requested-{hex(c)}';m=json.load(open(p/'metadata.json'));g,_=decompress(b,pc(readptr(b,0xa88b3,c)));at=planar_tiles(g,16);f=m['animations'][0]['frames'][0];s=Image.new('RGB',(15*130,220),'#777');dr=ImageDraw.Draw(s)
 for ind in range(1,16):
  im=Image.new('RGBA',(100,100));
  for ob in reversed(f['objects']):
   if ob['external_palette']:continue
   for y in range(ob['size']):
    for x in range(ob['size']):
     t=ob['tile']+y//8*16+x//8
     if t>=len(g)//32:continue
     v=at.getpixel((t%16*8+x%8,t//16*8+y%8));xx=ob['x']+50+(ob['size']-1-x if ob['hflip'] else x);yy=ob['y']+80+(ob['size']-1-y if ob['vflip'] else y)
     if v and 0<=xx<100 and 0<=yy<100:im.putpixel((xx,yy),(255,0,0,255) if ob['palette']==0 and v==ind else (40,40,40,255))
  im=im.crop((20,35,85,95)).resize((130,120));s.paste(im,((ind-1)*130,40),im);dr.text(((ind-1)*130,10),str(ind),fill='white')
 s.save(p/'indices.png')

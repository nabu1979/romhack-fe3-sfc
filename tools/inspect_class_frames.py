#!/usr/bin/env python3
"""Read-only class frame inventory; static previews are not emulator evidence.
Uses verified FE3 Rev1 graphics, palette and animation tables. Palette>=2
objects are excluded as potentially separately-loaded weapon effects.
Reports out-of-atlas objects rather than guessing their VRAM content.
"""
import argparse,hashlib,json,struct,collections
from pathlib import Path
from PIL import Image,ImageDraw
from inspect_rom import decompress,planar_tiles,snes_rgb
from inspect_pegasus_frames import pc,readptr,frames,SHA

def main():
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--class-id',type=lambda x:int(x,0),required=True);p.add_argument('--out',required=True);a=p.parse_args();b=Path(a.rom).read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
 out=Path(a.out);out.mkdir(exist_ok=True,parents=True);cl=a.class_id
 gp=readptr(b,0xa88b3,cl);gfx,used=decompress(b,pc(gp));atlas=planar_tiles(gfx,16);pp=readptr(b,0xa87de,cl);pal=struct.unpack('<128H',b[pc(pp):pc(pp)+256]);records=[];colors={1:(255,0,0,255),2:(0,255,0,255),3:(0,128,255,255)}
 for ix in range(89):
  c,w=b[0xa8c36+ix*2:0xa8c38+ix*2]
  if c!=cl:continue
  ptr=readptr(b,0xa8ce9,ix);d,cused=decompress(b,pc(ptr));base,fs=frames(d)
  for f in fs:
   im=Image.new('RGBA',(192,192));mask=Image.new('RGBA',im.size);hits=[];outside=set()
   for ob in reversed(f['objects']):
    if ob['external_palette']:continue
    s=ob['size']
    for yy in range(s):
     for xx in range(s):
      ti=ob['tile']+(yy//8)*16+xx//8
      if ti>=len(gfx)//32:outside.add(ti);continue
      v=atlas.getpixel(((ti%16)*8+xx%8,(ti//16)*8+yy%8))
      x=ob['x']+80+(s-1-xx if ob['hflip'] else xx);y=ob['y']+112+(s-1-yy if ob['vflip'] else yy)
      if not v or not(0<=x<192 and 0<=y<192):continue
      im.putpixel((x,y),(*snes_rgb(pal[ob['palette']*16+v]),255));hit=ob['palette']==0 and v in colors;mask.putpixel((x,y),colors[v] if hit else (45,45,45,255))
      if hit:hits.append(dict(x=x-80,y=y-112,tile=ti,tx=xx%8,ty=yy%8,index=v))
   f['mask123_hits']=hits;f['out_of_atlas_tiles']=sorted(outside)
   im.save(out/f'anim{ix}-frame{f["frame"]:02d}.png');mask.save(out/f'anim{ix}-frame{f["frame"]:02d}-mask123.png')
  for kind in ['', '-mask123']:
   sheet=Image.new('RGB',(5*384,((len(fs)+4)//5)*408),'#777');dr=ImageDraw.Draw(sheet)
   for f in fs:
    im=Image.open(out/f'anim{ix}-frame{f["frame"]:02d}{kind}.png').resize((384,384),Image.Resampling.NEAREST);x=f['frame']%5*384;y=f['frame']//5*408;sheet.paste(im,(x,y+24),im);dr.text((x+5,y+3),f'class {cl:02X} anim {ix} frame {f["frame"]}',fill='white')
   sheet.save(out/f'anim{ix}{kind}-sheet.png')
  records.append(dict(selector_index=ix,selector_pair=[c,w],pointer_bus=f'{ptr:06x}',pc_offset=f'{pc(ptr):06x}',compressed_bytes=cused,decoded_bytes=len(d),oam_table_offset=base,frames=fs))
 (out/'metadata.json').write_text(json.dumps(dict(rom_sha256=SHA,class_id=cl,gfx_bus=f'{gp:06x}',gfx_pc=f'{pc(gp):06x}',gfx_compressed_bytes=used,gfx_decoded_bytes=len(gfx),palette_bus=f'{pp:06x}',animations=records,limitations=['Stored frames, no animation execution','Palette>=2 excluded','Out-of-atlas pixels not guessed','Palette0 indices1..3 not automatically hair']),indent=2)+'\n')
if __name__=='__main__':main()

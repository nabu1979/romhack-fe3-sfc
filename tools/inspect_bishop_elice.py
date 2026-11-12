#!/usr/bin/env python3
"""Read-only Elice Bishop18 main-hair proof, including separately loaded casting GFX."""
import argparse,json,struct,hashlib,colorsys
from pathlib import Path
from inspect_rom import decompress,planar_tiles,portrait_image
from inspect_pegasus_frames import pc,readptr,frames,SHA

def derive(b):
 assert hashlib.sha256(b).hexdigest()==SHA
 gp=readptr(b,0xa88b3,24);g,_=decompress(b,pc(gp));assert len(g)==8192
 ap=readptr(b,0xa8969,3);assert ap==readptr(b,0xa8969,4)
 aux,_=decompress(b,pc(ap));assert len(aux)==2048
 allgfx=g+aux;atlas=planar_tiles(allgfx,16);pp=readptr(b,0xa87de,24);pal=b[pc(pp):pc(pp)+256]
 portrait,_=decompress(b,pc(readptr(b,0x40eb0,50)));pix=portrait_image(portrait).getpixel((20,8));assert struct.unpack_from('<H',b,0x2be800+50*32+pix*2)[0]==0x6da6
 proposed=[];rgb=lambda w:((w&31)/31,((w>>5)&31)/31,((w>>10)&31)/31);hue=colorsys.rgb_to_hls(*rgb(0x6da6))[0]
 for i in (10,74):
  old=struct.unpack_from('<H',pal,i*2)[0];_,li,sa=colorsys.rgb_to_hls(*rgb(old));c=[round(v*31) for v in colorsys.hls_to_rgb(hue,li,sa)];proposed.append(dict(word_index=i,original=f'{old:04x}',proposed=f'{c[0]|c[1]<<5|c[2]<<10:04x}'))
 new=bytearray(pal)
 for c in proposed:struct.pack_into('<H',new,c['word_index']*2,int(c['proposed'],16))
 pixels=set();occ=[];checks=0;ext=0;unknown=[]
 for sel in (43,44):
  o,_=decompress(b,pc(readptr(b,0xa8ce9,sel)));_,fs=frames(o)
  for f in fs:
   hits=[]
   for oi,ob in enumerate(f['objects']):
    if ob['palette']>=2:ext+=1;continue
    for y in range(ob['size']):
     for x in range(ob['size']):
      t=ob['tile']+y//8*16+x//8
      if t>=len(allgfx)//32:unknown.append([sel,f['frame'],oi,t]);continue
      v=atlas.getpixel((t%16*8+x%8,t//16*8+y%8))
      if not v:continue
      sx=ob['x']+(ob['size']-1-x if ob['hflip'] else x);sy=ob['y']+(ob['size']-1-y if ob['vflip'] else y)
      if ob['palette']==0 and v==10:
       # Bounds independently matched to enlarged raw-pixel previews; do not classify whole rectangle as hair.
       assert -12<=sy<=-8 and 4<=sx<=15,(sel,f['frame'],sx,sy)
       pixels.add((t,x%8,y%8));hits.append(dict(object_index=oi,tile=t,x=x%8,y=y%8,screen_x=sx,screen_y=sy))
      else:
       for h in (0,64):
        ix=h+ob['palette']*16+v;assert pal[ix*2:ix*2+2]==new[ix*2:ix*2+2];checks+=1
   occ.append(dict(animation=sel,frame=f['frame'],hits=hits))
 assert not unknown,unknown[:4]
 assert all(pal[i]==new[i] for i in range(256) if i not in (20,21,148,149))
 return dict(schema=1,rom_sha256=SHA,name_id=50,class_id=24,gfx_pointer_bus=f'{gp:06x}',gfx_sha256=hashlib.sha256(g).hexdigest(),aux_pointer_bus=f'{ap:06x}',aux_sha256=hashlib.sha256(aux).hexdigest(),aux_table_indices=[3,4],aux_tile_base=256,palette_pointer_bus=f'{pp:06x}',palette_sha256=hashlib.sha256(pal).hexdigest(),proposed_colours=proposed,portrait_hue_bgr555='6da6',allowed_palette_word_indices=[10,74],hair_source_pixels=[dict(tile=t,x=x,y=y,index=10,buffer='aux' if t>=256 else 'main') for t,x,y in sorted(pixels)],frame_occurrences=occ,frames=len(occ),nonhair_rgb_checks=checks,nonhair_rgb_differences=0,external_palette_objects_unchanged=ext,scope='Main red hair index10 only. Ambiguous outlines, ornaments, all other indices unchanged. Static source proof, not runtime.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args();r=derive(Path(a.rom).read_bytes());Path(a.out).write_text(json.dumps(r,indent=2)+'\n');print({k:r[k] for k in ('frames','nonhair_rgb_checks','nonhair_rgb_differences')});print(len(r['hair_source_pixels']),r['proposed_colours'])

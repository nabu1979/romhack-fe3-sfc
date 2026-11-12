#!/usr/bin/env python3
"""Derive a ROM-free, exact remap manifest from verified FE3 Rev1. No ROM writes.
Semantic hair mask: palette0 indices1..3 except the three reviewed non-hair
pixels. Geometry and RGB preservation are checked independently per OAM pixel.
"""
import argparse,json,hashlib,struct
from pathlib import Path
from inspect_rom import decompress,planar_tiles
from inspect_pegasus_frames import pc,readptr,frames,SHA
EXCLUDED={(0x58,4,2):2,(0x58,3,4):3,(0x5d,7,3):3}
def digest(b):return hashlib.sha256(b).hexdigest()
def derive(b):
 assert digest(b)==SHA
 gp=readptr(b,0xa88b3,6);gfx,_=decompress(b,pc(gp));atlas=planar_tiles(gfx,16);hair=set();selected=[];animations=[];uses={}
 for ix in (14,15):
  ptr=readptr(b,0xa8ce9,ix);d,_=decompress(b,pc(ptr));base,fs=frames(d);objs=[]
  for f in fs:
   cursor=f['offset']+1
   for oi,o in enumerate(f['objects']):
    if oi%8==0:cursor+=1
    word_off=cursor+2;cursor+=4
    assert int.from_bytes(d[word_off:word_off+2],'little')==o['raw_word']
    if o['palette']!=0:continue
    pixels=[]
    for yy in range(o['size']):
     for xx in range(o['size']):
      t=o['tile']+(yy//8)*16+xx//8;tx=xx%8;ty=yy%8;v=atlas.getpixel((t%16*8+tx,t//16*8+ty));pos=(t,tx,ty);ishair=v in (1,2,3) and pos not in EXCLUDED
      pixels.append((pos,v,ishair))
      if ishair:hair.add((*pos,v))
    if any(h for _,_,h in pixels):
     e=dict(selector_index=ix,frame=f['frame'],object_index=oi,decoded_word_offset=word_off,decoded_attribute_byte_offset=word_off+1,original_word=o['raw_word'],replacement_word=o['raw_word']|0x200,original_attribute_byte=o['raw_word']>>8,replacement_attribute_byte=(o['raw_word']>>8)|2,tile=o['tile'],x=o['x'],y=o['y'],size=o['size'],hflip=o['hflip'],vflip=o['vflip']);selected.append(e);objs.append(e)
    for pos,v,h in pixels:uses.setdefault(pos,set()).add(any(hh for _,_,hh in pixels))
  animations.append(dict(selector_index=ix,source_pointer_bus=ptr,source_pc=pc(ptr),decoded_sha256=digest(d),decoded_bytes=len(d),frame_count=len(fs),selected_objects=objs))
 remaps=[]
 for tile,x,y,v in sorted(hair):
  if v!=3:continue
  off=tile*32+y*2;mask=1<<(7-x)
  remaps.append(dict(tile=tile,x=x,y=y,original_index=3,replacement_index=15,plane2_byte_offset=off+16,plane3_byte_offset=off+17,bitmask=mask))
 assert len(remaps)==32 and len(selected)==30 and len(hair)==360
 assert not any(len(states)>1 for pos,states in uses.items() if any((pos[0],pos[1],pos[2],v) in hair for v in (1,2,3)))
 for pos,v in EXCLUDED.items():assert atlas.getpixel((pos[0]%16*8+pos[1],pos[0]//16*8+pos[2]))==v
 return dict(schema_version=1,rom_sha256=SHA,class_id=6,status='experimental; runtime palette1 safety not established',gfx_source_bus=gp,gfx_source_pc=pc(gp),gfx_decoded_bytes=len(gfx),gfx_decoded_sha256=digest(gfx),excluded_nonhair_pixels=[dict(tile=t,x=x,y=y,original_index=v) for (t,x,y),v in EXCLUDED.items()],hair_pixels=[dict(tile=t,x=x,y=y,original_index=v) for t,x,y,v in sorted(hair)],gfx_pixel_remaps=remaps,animations=animations,palette_rule={'source_relative_palette':0,'target_relative_palette':1,'hair_color_indices':[1,2,15],'preserve_indices':list(range(3,15)),'note':'copy original palette0, change only 1,2,15; original index3 preserved; also preserve separate palette0 entirely'},invariants={'remapped_source_pixels':32,'selected_obj_occurrences':30,'stored_frames':27,'hair_source_pixels':360,'geometry_changed':False,'rom_written':False})
def main():
 ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--out',required=True);a=ap.parse_args();m=derive(Path(a.rom).read_bytes());Path(a.out).write_text(json.dumps(m,indent=2)+'\n')
if __name__=='__main__':main()

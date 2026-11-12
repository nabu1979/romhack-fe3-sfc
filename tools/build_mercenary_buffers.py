#!/usr/bin/env python3
"""Construct and verify guarded candidate buffers only; never writes ROM."""
import struct
from inspect_rom import decompress
from inspect_pegasus_frames import pc,readptr,frames
from inspect_mercenary_hair_mask import derive
from inspect_mercenary_palette_capacity import inspect
from build_dismounted_patch import get_pixel,set_pixel,object_offsets

def build(b,colours):
 m=derive(b);cap=inspect(b);assert not cap['existing_palette3_objects']
 hair={(p['tile'],p['x'],p['y']) for p in m['hair_pixels']};g,_=decompress(b,pc(readptr(b,0xa88b3,17)));ng=bytearray(g)
 for p in m['hair_pixels']:
  if p['index']==8:set_pixel(ng,p['tile'],p['x'],p['y'],12)
 assert sum(get_pixel(g,t,x,y)!=get_pixel(ng,t,x,y) for t in range(len(g)//32) for y in range(8) for x in range(8))==61
 pp=pc(readptr(b,0xa87de,17));op=b[pp:pp+256];np=bytearray(op)
 assert set(colours)=={'7','8','9','71','72','73'}
 for h in (0,64):
  np[(h+48)*2:(h+64)*2]=op[h*2:(h+16)*2]
  for old,new in ((7,7),(8,12),(9,9)):
   v=colours[str(h+old)];assert type(v)==int and 0<=v<=32767
   struct.pack_into('<H',np,(h+48+new)*2,v)
 selected={(o['animation'],o['frame'],o['object_index']) for o in cap['selected_head_objects']};anims={};checks=0;hairchecks=0;external=0
 for ix in (30,31):
  raw,_=decompress(b,pc(readptr(b,0xa8ce9,ix)));nr=bytearray(raw);offs=object_offsets(raw);_,fs=frames(raw)
  for f in fs:
   for oi,o in enumerate(f['objects']):
    yes=(ix,f['frame'],oi) in selected
    if yes:
     off=offs[(f['frame'],oi)];w=int.from_bytes(raw[off:off+2],'little');assert o['palette']==0
     nr[off:off+2]=(w|0x600).to_bytes(2,'little')
    for y in range(o['size']):
     for x in range(o['size']):
      t=o['tile']+y//8*16+x//8;pos=(t,x%8,y%8)
      if t>=len(g)//32:
       # These pixels keep exact original OAM/palette/VRAM source, independent of unknown loaded values.
       assert not yes and o['palette']!=3;external+=1;continue
      old=get_pixel(g,*pos);new=get_pixel(ng,*pos)
      if not old:assert new==0;continue
      ishair=o['palette']==0 and pos in hair
      if ishair:assert yes;hairchecks+=2;continue
      for h in (0,64):
       a=struct.unpack_from('<H',op,(h+o['palette']*16+old)*2)[0]
       c=struct.unpack_from('<H',np,(h+(3 if yes else o['palette'])*16+new)*2)[0]
       assert a==c,(ix,f['frame'],oi,pos,old,new,a,c);checks+=1
  anims[ix]=bytes(nr)
 # All original palettes0/1/2 and4/5/6 invariant, including effects.
 for h in (0,64):assert np[h*2:(h+48)*2]==op[h*2:(h+48)*2]
 return bytes(ng),anims,bytes(np),dict(frames=18,half_count=2,nonhair_rgb_checks=checks,nonhair_rgb_differences=0,hair_checks=hairchecks,external_pixels_structurally_unchanged=external,remapped_source_pixels=61,head_obj_occurrences=len(selected),status='STATIC_ONLY_RUNTIME_REQUIRED')

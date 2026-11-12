#!/usr/bin/env python3
"""Read-only capacity/conflict analysis, no palette allocation or ROM writes."""
import argparse,json,struct,collections,hashlib
from pathlib import Path
from inspect_rom import decompress,planar_tiles
from inspect_pegasus_frames import pc,readptr,frames
from inspect_mercenary_hair_mask import derive

def inspect(b):
 mask=derive(b);hair={(p['tile'],p['x'],p['y']) for p in mask['hair_pixels']};g,_=decompress(b,pc(readptr(b,0xa88b3,17)));at=planar_tiles(g,16);pp=pc(readptr(b,0xa87de,17));pal=struct.unpack('<128H',b[pp:pp+256]);selected=[];nonhair=set();usage=collections.Counter();existing1=[];existing3=[];conflicts=[]
 for ix in (30,31):
  raw,_=decompress(b,pc(readptr(b,0xa8ce9,ix)));_,fs=frames(raw)
  for f in fs:
   for oi,o in enumerate(f['objects']):
    usage[o['palette']]+=1;pixels=[];outside=[]
    for y in range(o['size']):
     for x in range(o['size']):
      t=o['tile']+y//8*16+x//8
      if t>=len(g)//32:outside.append(t);continue
      v=at.getpixel((t%16*8+x%8,t//16*8+y%8));pixels.append(((t,x%8,y%8),v))
    base=dict(animation=ix,frame=f['frame'],object_index=oi,tile=o['tile'],size=o['size'])
    if o['palette']==0 and any(pos in hair for pos,v in pixels):
     used={v for pos,v in pixels if v and pos not in hair};nonhair|=used;selected.append(dict(base,nonhair_indices=sorted(used),outside_tiles=sorted(set(outside))))
    if o['palette'] in (1,3):
     record=dict(base,opaque_pixels=[{'tile':pos[0],'x':pos[1],'y':pos[2],'index':v} for pos,v in pixels if v],outside_tiles=sorted(set(outside)))
     (existing1 if o['palette']==1 else existing3).append(record)
    if o['palette']==1:
     for pos,v in pixels:
      if not v:continue
      for half in (0,64):
       old=pal[half+16+v];copy=pal[half+v]
       if old!=copy:conflicts.append(dict(base,tile=pos[0],x=pos[1],y=pos[2],index=v,palette_half=half,original_bgr555=old,copied_palette0_bgr555=copy))
 return {'rom_sha256':mask['rom_sha256'],'class_id':17,'hair_source_counts':mask['hair_counts_by_index'],'excluded_waist_source_pixels':len(mask['excluded_waist_pixels']),'selected_head_objects':selected,'selected_nonhair_indices':sorted(nonhair),'candidate_free_indices_with_head_obj_only':sorted(set(range(1,16))-nonhair-{7,9}),'palette_object_occurrences':dict(usage),'existing_palette1_objects':existing1,'existing_palette3_objects':existing3,'palette1_clone_nonhair_colour_conflicts':conflicts,'palette1_conclusion':'Rejected: original palette1 has opaque effect pixels; copying palette0 changes them even with magic battle gate.','palette3_status':'Only a possible next investigation. Zero stored OAM palette3 objects is NOT proof no runtime use; weapon DMA and critical/magic effects need verification.','out_of_atlas_note':'Animation30/frame10 has palette0 tile316 outside this atlas. Its content is unresolved; no zero-difference claim for that external effect.'}
def main():
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args()
 if Path(a.rom).resolve()==Path(a.out).resolve():raise SystemExit('refuse ROM overwrite')
 Path(a.out).write_text(json.dumps(inspect(Path(a.rom).read_bytes()),indent=2)+'\n')
if __name__=='__main__':main()

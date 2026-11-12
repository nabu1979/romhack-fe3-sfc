#!/usr/bin/env python3
"""Read-only original-ROM Elice class16 conservative hair-body manifest.
No ROM generation; unclear dark/outline pixels and head ornament are preserved.
"""
import argparse,hashlib,json,struct,colorsys
from pathlib import Path
from inspect_rom import decompress,planar_tiles,portrait_image
from inspect_pegasus_frames import pc,readptr,frames,SHA

def derive(b):
 assert hashlib.sha256(b).hexdigest()==SHA
 gp=readptr(b,0xa88b3,22);g,_=decompress(b,pc(gp));at=planar_tiles(g,16);op=readptr(b,0xa8ce9,41);o,_=decompress(b,pc(op));_,fs=frames(o);pp=readptr(b,0xa87de,22);pal=b[pc(pp):pc(pp)+256];pixels=set();occ=[];nonhair=0
 for f in fs:
  hits=[]
  for oi,ob in enumerate(f['objects']):
   if ob['external_palette']:continue
   for y in range(ob['size']):
    for x in range(ob['size']):
     t=ob['tile']+y//8*16+x//8
     if t>=len(g)//32:continue
     v=at.getpixel((t%16*8+x%8,t//16*8+y%8))
     if not v:continue
     if ob['palette']==0 and v==10:
      pixels.add((t,x%8,y%8));hits.append(dict(object_index=oi,tile=t,x=x%8,y=y%8))
     else:nonhair+=1
  occ.append(dict(frame=f['frame'],hits=hits))
 assert len(pixels)==42 and sum(len(f['hits']) for f in occ)==84
 pid=50;portrait,_=decompress(b,pc(readptr(b,0x40eb0,pid)));im=portrait_image(portrait);pi=im.getpixel((20,8));blue=struct.unpack_from('<H',b,0x2be800+pid*32+pi*2)[0];assert blue==0x6da6
 rgb=lambda w: ((w&31)/31,((w>>5)&31)/31,((w>>10)&31)/31)
 hue=colorsys.rgb_to_hls(*rgb(blue))[0];proposed=[]
 for i in [10,74]:
  old=struct.unpack_from('<H',pal,i*2)[0];_,l,sat=colorsys.rgb_to_hls(*rgb(old));new=colorsys.hls_to_rgb(hue,l,sat);ch=[round(v*31) for v in new];proposed.append(dict(word_index=i,original=f'{old:04x}',proposed=f'{ch[0]|ch[1]<<5|ch[2]<<10:04x}',hls_lightness=l,hls_saturation=sat))
 return dict(proposed_colours=proposed,colour_method='portrait sampled hue; preserve original HLS lightness/saturation separately for each half; nearest BGR555',schema=1,rom_sha256=SHA,name_id=50,class_id=22,gfx_pointer_bus=f'{gp:06x}',gfx_decoded_sha256=hashlib.sha256(g).hexdigest(),oam_pointer_bus=f'{op:06x}',oam_decoded_sha256=hashlib.sha256(o).hexdigest(),palette_pointer_bus=f'{pp:06x}',palette_sha256=hashlib.sha256(pal).hexdigest(),allowed_palette_word_indices=[10,74],original_words=[f'{struct.unpack_from("<H",pal,i*2)[0]:04x}' for i in [10,74]],portrait_blue_bgr555=f'{blue:04x}',portrait_sample=dict(portrait_id=50,x=20,y=8,palette_index=pi),hair_body_source_pixels=[dict(tile=t,x=x,y=y,index=10) for t,x,y in sorted(pixels)],frame_occurrences=occ,nonhair_opaque_obj_occurrences=nonhair,scope='Conservative red hair body only. All other indices including ambiguous dark outline and head ornament preserved. Not a complete semantic hair mask.')

def verify_palette(b,candidate):
 m=derive(b);p=pc(int(m['palette_pointer_bus'],16));orig=b[p:p+256];assert len(candidate)==256
 assert all(candidate[i]==orig[i] for i in range(256) if i not in [20,21,148,149]),'nonpermitted palette byte changed'
 g,_=decompress(b,pc(int(m['gfx_pointer_bus'],16)));at=planar_tiles(g,16);o,_=decompress(b,pc(int(m['oam_pointer_bus'],16)));_,fs=frames(o);allowed={(p['tile'],p['x'],p['y']) for p in m['hair_body_source_pixels']};checks=0;diff=0
 for f in fs:
  for ob in f['objects']:
   if ob['external_palette']:continue
   for y in range(ob['size']):
    for x in range(ob['size']):
     t=ob['tile']+y//8*16+x//8
     if t>=len(g)//32:continue
     v=at.getpixel((t%16*8+x%8,t//16*8+y%8))
     if not v or (ob['palette']==0 and (t,x%8,y%8) in allowed):continue
     for half in [0,64]:
      ix=half+ob['palette']*16+v;checks+=1
      diff+=struct.unpack_from('<H',orig,ix*2)[0]!=struct.unpack_from('<H',candidate,ix*2)[0]
 assert diff==0
 # Exact BGR555 equality implies exact RGB equality for these pixels.
 return dict(frames=12,half_count=2,hair_body_source_pixels=42,hair_obj_occurrences=84,nonhair_rgb_differences=diff,nonhair_obj_checks=checks,scope='palette byte invariant with original graphics/OAM; not emulator execution')

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--out',required=True);ap.add_argument('--report');a=ap.parse_args();b=Path(a.rom).read_bytes();m=derive(b);Path(a.out).write_text(json.dumps(m,indent=2)+'\n')
 if a.report:
  p=pc(int(m['palette_pointer_bus'],16));c=bytearray(b[p:p+256])
  for r in m['proposed_colours']:struct.pack_into('<H',c,r['word_index']*2,int(r['proposed'],16))
  Path(a.report).write_text(json.dumps(verify_palette(b,c),indent=2)+'\n')

#!/usr/bin/env python3
"""Read-only manually reviewed class11 head-band mask and palette capacity audit.
No ROM/patch generation. Bands apply only to indices7/8/9, not whole rectangles.
"""
import argparse,hashlib,json,struct,collections
from pathlib import Path
from inspect_rom import decompress,planar_tiles
from inspect_pegasus_frames import pc,readptr,frames,SHA
BANDS={30:[(-13,-10),(-11,-8),(-16,-13),(-16,-13),(-15,-12),(-6,-3),(-6,-3),(-6,-3),(-7,-4),(-7,-4),(-6,-5),(-6,-5),(-6,-5),(-6,-5),(-6,-5),None],31:[(-13,-10),(-7,-4)]}
def derive(b):
 if hashlib.sha256(b).hexdigest()!=SHA:raise ValueError('original Rev1 required')
 gp=readptr(b,0xa88b3,17);gfx,_=decompress(b,pc(gp));at=planar_tiles(gfx,16);hair={};excluded={};allused=collections.defaultdict(set);occ=[];outside=[]
 for ix,bands in BANDS.items():
  ap=readptr(b,0xa8ce9,ix);raw,_=decompress(b,pc(ap));_,fs=frames(raw)
  if len(fs)!=len(bands):raise ValueError('unexpected frame count')
  for f,band in zip(fs,bands):
   hits=[];nonhair=[]
   for oi,o in enumerate(f['objects']):
    if o['palette']!=0:continue
    for yy in range(o['size']):
     for xx in range(o['size']):
      t=o['tile']+yy//8*16+xx//8
      if t>=len(gfx)//32:outside.append([ix,f['frame'],oi,t]);continue
      v=at.getpixel((t%16*8+xx%8,t//16*8+yy%8));key=(t,xx%8,yy%8);allused[v].add(key)
      if v not in (7,8,9):continue
      x=o['x']+(o['size']-1-xx if o['hflip'] else xx);y=o['y']+(o['size']-1-yy if o['vflip'] else yy)
      data={'tile':t,'x':xx%8,'y':yy%8,'index':v};use={'object_index':oi,'screen_x':x,'screen_y':y,**data}
      if band is not None and band[0]<=y<=band[1]:hair[key]=data;hits.append(use)
      else:excluded[key]=data;nonhair.append(use)
   occ.append({'selector_index':ix,'frame':f['frame'],'reviewed_hair_y_band':band,'hair_hits':hits,'excluded_waist_hits':nonhair})
 if set(hair)&set(excluded):raise ValueError('same source pixel classified inconsistently')
 if any(p['index']!=8 for p in excluded.values()):raise ValueError('unexpected excluded shade')
 pp=readptr(b,0xa87de,17);pal=struct.unpack('<128H',b[pc(pp):pc(pp)+256]);nonhairindices=[i for i,points in allused.items() if i and points-set(hair)]
 return {'rom_sha256':SHA,'class_id':17,'gfx_pointer_bus':f'{gp:06x}','gfx_decoded_sha256':hashlib.sha256(gfx).hexdigest(),'classification':'Manual per-frame head-band review on original 18-frame render; only original indices7/8/9 inside listed bands classify as hair','hair_pixels':[hair[k] for k in sorted(hair)],'excluded_waist_pixels':[excluded[k] for k in sorted(excluded)],'source_pixel_counts_by_index':{i:len(s) for i,s in sorted(allused.items())},'hair_counts_by_index':dict(collections.Counter(p['index'] for p in hair.values())),'nonhair_opaque_indices':sorted(nonhairindices),'unused_indices':sorted(set(range(1,16))-set(allused)),'palette_halves_words':[list(pal[:16]),list(pal[64:80])],'palette_halves_unique_word_counts':[len(set(pal[:16])),len(set(pal[64:80]))],'same_palette_exact_separation_required_slots':1+len(nonhairindices)+3,'occurrences':occ,'out_of_atlas_palette0_occurrences':sorted(set(tuple(x) for x in outside)),'conclusion':'No globally unused slot in subpalette0. Independent three-shade hair plus unchanged nonhair needs17 slots including transparency; simple same-palette remap cannot satisfy constraints.','limitations':['No alternate-palette borrowing authorized or implemented','No modified ROM generated','Magic/weapon external palettes and runtime timing are not validated by this static mask']}
def main():
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args()
 if Path(a.rom).resolve()==Path(a.out).resolve():raise SystemExit('refuse ROM overwrite')
 Path(a.out).write_text(json.dumps(derive(Path(a.rom).read_bytes()),indent=2)+'\n')
if __name__=='__main__':main()

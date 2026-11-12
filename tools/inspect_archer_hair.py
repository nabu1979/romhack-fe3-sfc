#!/usr/bin/env python3
"""Source-only original Rev1 hair masks for adopted Castor/Wolf/Jeorge."""
import argparse,json,hashlib,struct,collections,colorsys
from pathlib import Path
from inspect_rom import decompress,portrait_image
from inspect_pegasus_frames import pc,readptr,frames,SHA
from build_dismounted_patch import get_pixel,set_pixel
SPECS={11:(24,(9,10,15),'Castor'),12:(25,(8,9,15),'Jeorge'),14:(27,(8,9,15),'Wolf')}
def derive(b,cl,person=None):
 assert hashlib.sha256(b).hexdigest()==SHA
 ix,inds,name=SPECS[cl];name=person or name;g,_=decompress(b,pc(readptr(b,0xa88b3,cl)));raw,_=decompress(b,pc(readptr(b,0xa8ce9,ix)));fs=frames(raw)[1]
 hp={};np={};usage=collections.defaultdict(set);rows=[];pal0=collections.Counter()
 for f in fs:
  hits=[]
  for oi,o in enumerate(f['objects']):
   for y in range(o['size']):
    for x in range(o['size']):
     t=o['tile']+y//8*16+x//8
     if t>=len(g)//32:continue
     v=get_pixel(g,t,x%8,y%8);k=(t,x%8,y%8)
     if v:usage[k].add(o['palette'])
     if o['palette']!=0:continue
     pal0[v]+=1
     if v not in inds:continue
     sx=o['x']+(o['size']-1-x if o['hflip'] else x);sy=o['y']+(o['size']-1-y if o['vflip'] else y)
     p=dict(tile=t,x=x%8,y=y%8,index=v)
     # Every visible pose manually reviewed in original index audit sheets.
     hair=sy<0
     if hair:
      assert sy<=(-7 if cl==11 else -8),(cl,f['frame'],sx,sy)
      hp[k]=p;hits.append(dict(object_index=oi,screen_x=sx,screen_y=sy,**p))
     else:np[k]=p
  rows.append(dict(frame=f['frame'],hair_hits=hits,palettes=sorted({o['palette'] for o in f['objects']})))
 assert not(hp.keys()&np.keys())
 if cl==11:
  assert pal0[4]==0
  assert all(usage[k]=={0} for k,v in hp.items() if v['index']==15)
 else:assert not np
 # Identity changes allow independent RGB preservation check for proposed layout.
 pp=pc(readptr(b,0xa87de,cl));op=bytearray(b[pp:pp+256]);newp=bytearray(op);newg=bytearray(g)
 if cl==11:
  for h in (0,64):newp[(h+4)*2:(h+5)*2]=op[(h+15)*2:(h+16)*2]
  for k,v in hp.items():
   if v['index']==15:set_pixel(newg,*k,4)
 pid=20 if person=="Wolf" else {11:12,12:32,14:20}[cl];pd,_=decompress(b,pc(readptr(b,0x40eb0,pid)));pi=portrait_image(pd).getpixel((20,8));pw=struct.unpack_from("<H",b,0x2be800+pid*32+pi*2)[0]
 rgb=lambda w: ((w&31)/31,((w>>5)&31)/31,((w>>10)&31)/31)
 hue=colorsys.rgb_to_hls(*rgb(pw))[0];proposed=[]
 for h in (0,64):
  for src in inds:
   dst=4 if cl==11 and src==15 else src;old=struct.unpack_from("<H",op,(h+src)*2)[0];_,l,sat=colorsys.rgb_to_hls(*rgb(old));r,gc,bc=[round(c*31) for c in colorsys.hls_to_rgb(hue,l,sat)];nw=r|(gc<<5)|(bc<<10)
   proposed.append(dict(word_index=h+dst,source_word_index=h+src,original=f"{old:04x}",proposed=f"{nw:04x}"))
 for row in proposed:struct.pack_into("<H",newp,row["word_index"]*2,int(row["proposed"],16))
 checks=0
 for f in fs:
  for o in f['objects']:
   if o['palette']>=2:continue
   for y in range(o['size']):
    for x in range(o['size']):
     t=o['tile']+y//8*16+x//8
     if t>=len(g)//32:continue
     k=(t,x%8,y%8);v=get_pixel(g,*k);nv=get_pixel(newg,*k)
     if not v:assert nv==0;continue
     for h in (0,64):
      a=(h+o['palette']*16+v)*2;c=(h+o['palette']*16+nv)*2
      if not(o['palette']==0 and k in hp):
       assert op[a:a+2]==newp[c:c+2];checks+=1
 return dict(portrait_sample=dict(portrait_id=pid,x=20,y=8,index=pi,bgr555=f"{pw:04x}"),proposed_colours=proposed,colour_method="Portrait sampled hue; preserve original HLS lightness/saturation per half; nearest BGR555",rom_sha256=SHA,class_id=cl,name=name,selector_index=ix,frames=len(fs),hair_pixels=list(hp.values()),excluded_nonhair_pixels=list(np.values()),occurrences=rows,hair_counts=dict(collections.Counter(v['index'] for v in hp.values())),palette0_index_occurrences=dict(pal0),remap_15_to_4=(cl==11),nonhair_rgb_checks=checks,nonhair_rgb_differences=0,common_tail_hashes=[hashlib.sha256(raw[f['offset']:f['end']]).hexdigest() for f in fs[-10:]],limitations=['Static saved-frame inventory, not natural battle playback','Palette >=2 external objects unchanged; not reinterpreted as character hair','Hunter gfx/palette must be selected for Castor only; original class shared buffer remains intact','Wolf dismount uses class11; Castor promotion not automatically adopted'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args();b=Path(a.rom).read_bytes();r=[derive(b,c) for c in SPECS]+[derive(b,11,"Wolf")];assert len({tuple(x['common_tail_hashes']) for x in r})==1;Path(a.out).write_text(json.dumps(r,indent=2)+'\n');print([(x['name'],x['hair_counts'],x['nonhair_rgb_checks']) for x in r])

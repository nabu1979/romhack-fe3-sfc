#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',required=True);a=p.parse_args();root=Path(a.directory)
cases=[(who+'-'+side,1000 if who=='castor' and side=='right' else 180) for who in ['castor','wolf-mounted','wolf-dismounted','jeorge','warren-negative'] for side in ['right','left']]+[('wolf-mounted-left-death',1000)]
rows=[]
for case,frames in cases:
 cset=set();vframes=[];oframes=[];maxrgb=0;boxes=[]
 samples=range(10,1001,10) if frames==1000 else [180]
 for f in samples:
  ap=root/f'{case}-original-frame{f}';bp=root/f'{case}-patched-frame{f}'
  read=lambda p,k:Path(str(p)+'.'+k).read_bytes()
  aa,bb=read(ap,'cgram'),read(bp,'cgram');cset.update(i for i in range(256) if aa[i*2:i*2+2]!=bb[i*2:i*2+2])
  if read(ap,'vram')!=read(bp,'vram'):vframes.append(f)
  if read(ap,'oam')!=read(bp,'oam'):oframes.append(f)
  im1=Image.open(str(ap)+'.ppm').convert('RGB');im2=Image.open(str(bp)+'.ppm').convert('RGB');n=sum(a!=b for a,b in zip(im1.getdata(),im2.getdata()));maxrgb=max(maxrgb,n);boxes.append(dict(frame=f,rgb_changed=n,bbox=ImageChops.difference(im1,im2).getbbox()))
 flags={k:[s for s in (root/f'{case}-{k}.log').read_text().splitlines() if s.startswith('PPU_FLAGS') and s.split()[-2:]!=['0','0']] for k in ('original','patched')}
 rows.append(dict(case=case,frames=frames,cgram_changed_indices=sorted(cset),max_rgb_changed_pixels=maxrgb,vram_different_frames=vframes,oam_different_frames=oframes,ppu_nonzero_flags=flags,sampled_bboxes=boxes))
Path(a.out).write_text(json.dumps(dict(patched_sha256='b9e7fda5ddf7ae30fc2591de5bfb172193d1e92e1cd4b0276ccb38db8a30ce4a',scope='same-frame WRAM fixture, normal layout; not natural recruitment/dismount',results=rows),indent=2)+'\n')
for r in rows:print(r['case'],r['max_rgb_changed_pixels'],r['cgram_changed_indices'],'vram',len(r['vram_different_frames']),'oam',len(r['oam_different_frames']),'flags', {k:len(v) for k,v in r['ppu_nonzero_flags'].items()})

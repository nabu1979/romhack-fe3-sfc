#!/usr/bin/env python3
"""Compare private dumps; output aggregate evidence, never dump ROM/state bytes."""
import argparse,json,hashlib,struct
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',required=True);a=p.parse_args();root=Path(a.directory);rows=[]
for case in ['elice-right-staff','elice-left-staff','elice-right-magic','elice-left-magic','elice-left-death','maria-left-staff']:
 diffs=set();maxpix=0;vbad=[];obad=[];nonzero=[];pixframes=[]
 for f in range(10,1001,10):
  paths=[root/f'{case}-{kind}-frame{f}' for kind in ['original','patched']]
  read=lambda k:[Path(str(x)+'.'+k).read_bytes() for x in paths]
  va,vb=read('vram');oa,ob=read('oam');ca,cb=read('cgram');ia,ib=[Image.open(str(x)+'.ppm').convert('RGB') for x in paths]
  if va!=vb:vbad.append(f)
  if oa!=ob:obad.append(f)
  diffs|={i for i in range(256) if ca[i*2:i*2+2]!=cb[i*2:i*2+2]}
  n=sum(x!=y for x,y in zip(ia.getdata(),ib.getdata()));maxpix=max(maxpix,n)
  if n:pixframes.append(f)
 flags={}
 for kind in ['original','patched']:
  lines=(root/f'{case}-{kind}.log').read_text().splitlines();flags[kind]=[s for s in lines if s.startswith('PPU_FLAGS') and s.split()[-2:]!=['0','0']]
 rows.append(dict(case=case,frames=1000,interval=10,max_rgb_changed_pixels=maxpix,cgram_changed_indices=sorted(diffs),vram_differing_frames=vbad,oam_differing_frames=obad,ppu_nonzero_flags=flags,changed_frame_samples=pixframes))
Path(a.out).write_text(json.dumps(dict(scope='same absolute-frame fixture comparison; not campaign recruitment or full-frame trace',results=rows),indent=2)+'\n')
print(json.dumps(rows,indent=2))

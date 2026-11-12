# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image,ImageDraw
import argparse
a=argparse.ArgumentParser();a.add_argument('--private-output',required=True);args=a.parse_args();p=Path(args.private_output);results={}
for name in ['elice-left','elice-death','elice-left-death','elice-right','maria-left']:
 rows=[]
 for f in (range(10,1001,10) if name in ['elice-left','elice-death','elice-left-death'] else [None]):
  s='' if f is None else f'-frame{f}';a=p/(name+'-original'+s);b=p/(name+'-elice'+s)
  ai=np.array(Image.open(str(a)+'.ppm'));bi=np.array(Image.open(str(b)+'.ppm'));mask=np.any(ai!=bi,axis=2);ys,xs=np.where(mask);ac=Path(str(a)+'.cgram').read_bytes();bc=Path(str(b)+'.cgram').read_bytes();cg=[i for i in range(256) if ac[2*i:2*i+2]!=bc[2*i:2*i+2]]
  rows.append({'frame':f,'pixels':int(mask.sum()),'bbox':[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if xs.size else None,'vram_equal':Path(str(a)+'.vram').read_bytes()==Path(str(b)+'.vram').read_bytes(),'cgram_changed_indices':cg})
 results[name]=rows
print(json.dumps({n:{'max_pixels':max(r['pixels'] for r in rr),'all_vram_equal':all(r['vram_equal'] for r in rr),'cgram_union':sorted(set(i for r in rr for i in r['cgram_changed_indices'])),'nonzero_frames':sum(bool(r['pixels']) for r in rr)} for n,rr in results.items()},indent=2))
(p/'elice-comparison.json').write_text(json.dumps(results,indent=2)+'\n')
im=Image.new('RGB',(1024,1000),'#222');d=ImageDraw.Draw(im)
for y,name in enumerate(['elice-left','elice-death']):
 for x,v in enumerate(['original','elice']):
  f=180 if y==0 else 380;pic=Image.open(p/f'{name}-{v}-frame{f}.ppm');im.paste(pic,(x*512,y*500+20));d.text((x*512,y*500),f'{name} {v} F{f}',fill='white')
im.save(p/'elice-comparison.png')

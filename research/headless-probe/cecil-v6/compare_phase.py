from pathlib import Path
import json,argparse
import numpy as np
from PIL import Image,ImageChops
p=argparse.ArgumentParser();p.add_argument('private_output');p.add_argument('--out',required=True);a=p.parse_args();root=Path(a.private_output);cases=json.loads((root/'cases.json').read_text());results={}
for name,c in cases.items():
 if name not in ['cecil-right-normal','cecil-right-critical','cecil-right-death','cecil-left']:continue
 rows=[]
 for f in (range(10,1001,10) if c['frames']==1000 else [None]):
  suffix=f'-frame{f}' if f is not None else '';aa=root/(f'{name}-phasebase-frame{f-1}' if f is not None else f'{name}-phasebase');bb=root/f'{name}-new{suffix}';x=Image.open(str(aa)+'.ppm');y=Image.open(str(bb)+'.ppm');n=int(np.any(np.array(x)!=np.array(y),axis=2).sum());rows.append(dict(frame=f or 180,rgb_different_pixels=n,bbox=ImageChops.difference(x,y).getbbox(),**{k+'_equal':Path(str(aa)+'.'+k).read_bytes()==Path(str(bb)+'.'+k).read_bytes() for k in ['vram','cgram','oam']}))
 flags={kind:[s for s in (root/f'{name}-{kind}.log').read_text().splitlines() if s.startswith('PPU_FLAGS') and s.split()[-2:]!=['0','0']] for kind in ['phasebase','new']}
 results[name]=dict(snapshots=len(rows),max_rgb_difference=max(r['rgb_different_pixels'] for r in rows),all_vram_equal=all(r['vram_equal'] for r in rows),all_cgram_equal=all(r['cgram_equal'] for r in rows),all_oam_equal=all(r['oam_equal'] for r in rows),nonzero_ppu_flags=flags,rows=rows)
Path(a.out).write_text(json.dumps(dict(rom_hashes=json.loads((root/'rom-hashes.json').read_text()),scope='patched frame N versus original N-1; artificial WRAM renderer fixtures, not natural gameplay',results=results),indent=2)+'\n')
for n,r in results.items():print(n,r['max_rgb_difference'],r['all_vram_equal'],r['all_cgram_equal'],r['all_oam_equal'])

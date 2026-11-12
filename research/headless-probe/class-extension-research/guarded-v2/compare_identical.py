#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Compare same-absolute-frame image/VRAM/CGRAM captures without phase adjustment."""
from pathlib import Path
from PIL import Image
import numpy as np,json,argparse
p=argparse.ArgumentParser();p.add_argument('baseline');p.add_argument('candidate');p.add_argument('--frames',type=int,default=1000);p.add_argument('--output',required=True);a=p.parse_args();rows=[]
for f in range(10,a.frames+1,10):
 x=Path(a.baseline+f'-frame{f}');y=Path(a.candidate+f'-frame{f}');i=np.array(Image.open(str(x)+'.ppm'));j=np.array(Image.open(str(y)+'.ppm'));n=int((i!=j).any(2).sum());rows.append(dict(frame=f,pixel_differences=n,vram_equal=Path(str(x)+'.vram').read_bytes()==Path(str(y)+'.vram').read_bytes(),cgram_equal=Path(str(x)+'.cgram').read_bytes()==Path(str(y)+'.cgram').read_bytes()))
Path(a.output).write_text(json.dumps({'phase_shift':0,'comparisons':rows,'all_equal':all(r['pixel_differences']==0 and r['vram_equal'] and r['cgram_equal']for r in rows)},indent=2))

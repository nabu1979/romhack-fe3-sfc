#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Compare two local captures; image differences are NOT automatic hair masks."""
import json,sys
from pathlib import Path
from PIL import Image
import numpy as np
x,y=map(Path,sys.argv[1:3]);a=np.array(Image.open(str(x)+'.ppm'));b=np.array(Image.open(str(y)+'.ppm'));m=np.any(a!=b,axis=2);ys,xs=np.where(m)
c=Path(str(x)+'.cgram').read_bytes();d=Path(str(y)+'.cgram').read_bytes()
print(json.dumps(dict(changed_pixels=int(m.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)] if len(xs) else None,vram_equal=Path(str(x)+'.vram').read_bytes()==Path(str(y)+'.vram').read_bytes(),changed_cgram_indices=[i//2 for i in range(0,512,2) if c[i:i+2]!=d[i:i+2]]),indent=2))

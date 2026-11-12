#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Explicitly compare original F(n-1) against experimental Fn. Not a hair-mask proof."""
from pathlib import Path
from PIL import Image
import numpy as np,json,argparse
p=argparse.ArgumentParser();p.add_argument('original_prefix');p.add_argument('experimental_prefix');p.add_argument('--output',required=True);a=p.parse_args();rows=[]
for f in range(10,1001,10):
 pa=Path(a.original_prefix+f'-frame{f-1}.ppm');pb=Path(a.experimental_prefix+f'-frame{f}.ppm')
 if not pa.exists() or not pb.exists():raise FileNotFoundError((pa,pb))
 x=np.array(Image.open(pa));y=np.array(Image.open(pb));mask=(x!=y).any(2);ys,xs=np.where(mask)
 rows.append(dict(original_frame=f-1,experimental_frame=f,pixels=int(mask.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]if len(xs)else None))
Path(a.output).write_text(json.dumps(rows,indent=2))

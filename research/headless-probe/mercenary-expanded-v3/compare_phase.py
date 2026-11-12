# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
from PIL import Image
import json,numpy as np
import argparse
a=argparse.ArgumentParser();a.add_argument('--private-output',required=True);args=a.parse_args();p=Path(args.private_output);cases=json.load(open(p/'cases.json'));out={}
for n,c in cases.items():
 if not (p/(n+'-phasebase.log')).exists():continue
 if not 'frames ' in (p/(n+'-phasebase.log')).read_text():continue
 rows=[]
 for f in (range(10,1001,10) if c['frames']==1000 else [180]):
  sa=f'-frame{f-1}' if c['frames']==1000 else '';sb=f'-frame{f}' if c['frames']==1000 else '';af=p/(n+'-phasebase'+sa+'.ppm');bf=p/(n+'-new'+sb+'.ppm')
  if not af.exists() or not bf.exists():continue
  a=np.array(Image.open(af));b=np.array(Image.open(bf));m=np.any(a!=b,axis=2);y,x=np.where(m);rows.append({'frame':f,'base_frame':f-1,'pixels':int(m.sum()),'bbox':[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if x.size else None})
 out[n]=rows
(p/'phase-comparison.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({n:{'count':len(r),'max':max([x['pixels'] for x in r],default=0),'large':[(x['frame'],x['pixels']) for x in r if x['pixels']>500]} for n,r in out.items()},indent=2))

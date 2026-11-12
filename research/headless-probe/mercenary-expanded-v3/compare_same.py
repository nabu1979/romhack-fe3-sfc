# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
from PIL import Image
import numpy as np,json
import argparse
a=argparse.ArgumentParser();a.add_argument('--private-output',required=True);args=a.parse_args();p=Path(args.private_output);cases=json.loads((p/'cases.json').read_text());out={}
for n,c in cases.items():
 rows=[]
 if not all((p/(n+'-'+v+'.log')).exists() and 'frames '+str(c['frames'])+' PC' in (p/(n+'-'+v+'.log')).read_text() for v in ['base','new']):continue
 for f in (range(10,1001,10) if c['frames']==1000 else [180]):
  suffix=f'-frame{f}' if c['frames']==1000 else '';a=p/(n+'-base'+suffix);b=p/(n+'-new'+suffix)
  if not Path(str(a)+'.ppm').exists() or not Path(str(b)+'.ppm').exists():continue
  aa=np.array(Image.open(str(a)+'.ppm'));bb=np.array(Image.open(str(b)+'.ppm'));m=np.any(aa!=bb,axis=2);y,x=np.where(m)
  rows.append({'frame':f,'pixels':int(m.sum()),'bbox':[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if x.size else None})
 flags={}
 for v in ['base','new']:
  l=p/(n+'-'+v+'.log');lines=l.read_text().splitlines() if l.exists() else [];flags[v]={'overflow':sum(1 for x in lines if x.startswith('PPU_FLAGS') and x.split()[-2:]!=['0','0']),'completed':any('frames '+str(c['frames'])+' PC' in x for x in lines)}
 out[n]={'expect':c['expected'],'rows':rows,'flags':flags}
(p/'comparison.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({n:{'pairs':len(r['rows']),'maxpixels':max([x['pixels'] for x in r['rows']],default=0),'large_differences':[(x['frame'],x['pixels']) for x in r['rows'] if x['pixels']>500],'flags':r['flags']} for n,r in out.items() if r['rows']},indent=2))

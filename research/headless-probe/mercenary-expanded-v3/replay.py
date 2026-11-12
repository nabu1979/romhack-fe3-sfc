#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
import argparse,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--probe',required=True);p.add_argument('--base',required=True);p.add_argument('--new',required=True);p.add_argument('--manifest',required=True);p.add_argument('--state',required=True);p.add_argument('--ipl',required=True);p.add_argument('--output',required=True);p.add_argument('--case');p.add_argument('--phase-baselines',action='store_true');a=p.parse_args();root=Path(__file__).resolve().parent;out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True);cases=json.loads((root/'cases.json').read_text())
for n,c in cases.items():
 if a.case and a.case!=n:continue
 (out/(n+'.pokes')).write_text(c['pokes']);(out/(str(c['frames'])+'.input')).write_text(str(c['frames'])+' 0\n')
 if a.phase_baselines:
  if c['expected']!='hair' or n=='both-heroes' or not(c['side']=='left' or c['class']==18):continue
  frames=c['frames'];script=root/('1000.input' if frames==1000 else '179.input');variants=[('phasebase',a.base)];extra=['10','1'] if frames==1000 else []
 else:script=root/(str(c['frames'])+'.input');variants=[('base',a.base),('new',a.new)];extra=['10'] if c['frames']==1000 else []
 for v,rom in variants:
  cmd=[a.probe,rom,a.manifest,str(out/(n+'-'+v)),str(script),a.state,a.ipl,str(out/(n+'.pokes'))]+extra
  with open(out/(n+'-'+v+'.log'),'w') as log:subprocess.run(cmd,stdout=log,stderr=log,check=True)
(out/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')

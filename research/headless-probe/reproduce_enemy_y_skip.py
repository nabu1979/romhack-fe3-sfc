#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Verify supplied baseline/candidate from an independently reached enemy state.

All ROMs, states, PCM and memory outputs must remain outside GitHub.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('probe','base','candidate','state','wram','ipl','output'):p.add_argument('--'+key,type=Path,required=True)
p.add_argument('--frames',type=int,default=1200)
a=p.parse_args();root=Path(__file__).resolve().parent;out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
w=a.wram.read_bytes()
assert len(w)==0x20000 and w[0x7d3]==1 and w[0x8f0]==1 and w[0x8d4]==1
for name,mask in [('none',0),('held',64)]: (out/(name+'.input')).write_text(f'{a.frames} {mask}\n')
# Preserve movement/status bits. Only animation bits are changed for native OFF.
lines=[]
for slot in range(64):
 offset=0x14442+slot*32
 if w[offset-18]!=0xff:lines.append(f'{offset:x} {w[offset]&~6:x}')
(out/'native-off.pokes').write_text('\n'.join(lines)+'\n')
def run(name,rom,script,fixture=None):
 cmd=[str(a.probe.resolve()),str(rom.resolve()),str(root/'manifest4.bml'),str(out/name),str(out/(script+'.input')),str(a.state.resolve()),str(a.ipl.resolve())]
 if fixture:cmd.append(str(out/fixture))
 subprocess.run(cmd,check=True)
for name,rom,script,fixture in [('normal-base',a.base,'none',None),('normal-new',a.candidate,'none',None),('held-new',a.candidate,'held',None),('held-native-off',a.base,'held','native-off.pokes')]:run(name,rom,script,fixture)
report={'base_sha256':hashlib.sha256(a.base.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),'frames':a.frames,'comparisons':{}}
for left,right in [('normal-base','normal-new'),('held-new','held-native-off')]:
 result={}
 for ext in ('ppm','vram','cgram','pcm','wram'):
  x=(out/(left+'.'+ext)).read_bytes();y=(out/(right+'.'+ext)).read_bytes()
  diffs=[i for i,(v,z) in enumerate(zip(x,y)) if v!=z]
  result[ext]={'equal':x==y,'bytes_left':len(x),'bytes_right':len(y),'difference_count':len(diffs),'difference_offsets':diffs if ext=='wram' else None}
  if ext!='wram' or left=='normal-base':assert x==y,(left,right,ext)
  else:
   options={0x14412}|{0x14442+s*32 for s in range(64)}
   assert all(0x1f00<=i<0x2000 or (i in options and (x[i]^y[i])&~6==0) for i in diffs)
 report['comparisons'][left+' / '+right]=result
(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))

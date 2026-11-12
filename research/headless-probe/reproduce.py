#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Local-only replay and fixture matrix. Never commit output/state/firmware/ROM."""
import argparse,subprocess,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--probe',required=True);p.add_argument('--original',required=True);p.add_argument('--patched',required=True);p.add_argument('--ipl',required=True);p.add_argument('--output',required=True);p.add_argument('--prebattle',help='Reuse an independently obtained private state; otherwise replay inputs');a=p.parse_args();root=Path(__file__).resolve().parent;out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True)
def run(rom,manifest,name,script,state,pokes=None,interval=None):
 cmd=[a.probe,rom,str(root/manifest),str(out/name),str(root/script),str(state),a.ipl]
 if pokes:cmd.append(str(root/pokes))
 if interval:cmd.append(str(interval))
 subprocess.run(cmd,check=True)
if a.prebattle:state=a.prebattle
else:
 state='-'
 for name in 'boot title skip new chapter map map2 talk cursor select move approach approach2 approach3 approach4 attack prebattle'.split():
  run(a.original,'manifest.bml',name,name+'.input',state);state=out/(name+'.state')
for who in ['caeda','palla','catria','est','offclass','left-palla-lance','left-palla-female']:
 for label,rom,manifest in [('original',a.original,'manifest.bml'),('patched',a.patched,'manifest4.bml')]:
  run(rom,manifest,who+'-'+label,'fixture.input',state,who+'.pokes')
 comparison=subprocess.check_output(['python3',str(root/'compare_snapshots.py'),str(out/(who+'-original')),str(out/(who+'-patched'))],text=True)
 (out/(who+'-comparison.json')).write_text(comparison)
for label,rom,manifest in [('original',a.original,'manifest.bml'),('patched',a.patched,'manifest4.bml')]:
 run(rom,manifest,'palla-animation-'+label,'animation.input',state,'palla.pokes',10)
rows=[]
for f in range(10,601,10):
 result=json.loads(subprocess.check_output(['python3',str(root/'compare_snapshots.py'),str(out/f'palla-animation-original-frame{f}'),str(out/f'palla-animation-patched-frame{f}')],text=True));result['frame']=f;rows.append(result)
(out/'animation-comparison.json').write_text(json.dumps(rows,indent=2))

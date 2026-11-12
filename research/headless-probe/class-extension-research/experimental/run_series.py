#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Reproduce explicit phase-offset class06 render comparisons locally."""
import argparse,subprocess,json
from pathlib import Path
p=argparse.ArgumentParser();
for k in ['probe','original','experimental','ipl','prebattle','output']:p.add_argument('--'+k,required=True)
a=p.parse_args();here=Path(__file__).resolve().parent;research=here.parent;root=research.parent;out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True)
cases={'normal':research/'palla-dismounted.pokes',**{x:research/'events'/('dismounted-'+x+'.pokes')for x in ['critical','death','thunder']}}
for who,pokes in cases.items():
 for variant,rom,manifest,offset in [('original',a.original,'manifest.bml',1),('patched',a.experimental,'manifest4.bml',0)]:
  subprocess.run([a.probe,rom,str(root/manifest),str(out/(who+'-'+variant)),str(research/'dismounted-scan.input'),a.prebattle,a.ipl,str(pokes),'10',str(offset)],check=True)
 subprocess.run(['python3',str(here/'compare_phase.py'),str(out/(who+'-original')),str(out/(who+'-patched')),'--output',str(out/(who+'-phase-comparison.json'))],check=True)

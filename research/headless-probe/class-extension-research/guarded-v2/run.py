#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Execute guarded-v2 fallback comparisons using private inputs."""
import argparse,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
for key in ['probe','original','candidate','ipl','prebattle','output']:p.add_argument('--'+key,required=True)
a=p.parse_args();here=Path(__file__).resolve().parent;research=here.parent;root=research.parent;out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True)
for who,poke in [('right-thunder',research/'events'/'dismounted-thunder.pokes'),('left-thunder',here/'left-thunder.pokes'),('opponent-thunder',here/'opponent-thunder.pokes')]:
 for variant,rom,manifest in [('original',a.original,'manifest.bml'),('candidate',a.candidate,'manifest4.bml')]:
  subprocess.run([a.probe,rom,str(root/manifest),str(out/(who+'-'+variant)),str(research/'dismounted-scan.input'),a.prebattle,a.ipl,str(poke),'10'],check=True)
 subprocess.run(['python3',str(here/'compare_identical.py'),str(out/(who+'-original')),str(out/(who+'-candidate')),'--output',str(out/(who+'.json'))],check=True)

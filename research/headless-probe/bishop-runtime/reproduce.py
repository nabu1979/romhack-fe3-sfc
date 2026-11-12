import subprocess
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--probe-dir',required=True);p.add_argument('--original',required=True);p.add_argument('--patched',required=True);p.add_argument('--out',required=True);a=p.parse_args()
probe=Path(a.probe_dir).resolve();src=Path(__file__).resolve().parent;out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
for case in ['elice-right-staff','elice-left-staff','elice-right-magic','elice-left-magic','elice-left-death','maria-left-staff']:
 for kind,rom,manifest in [('original',Path(a.original).resolve(),'manifest.bml'),('patched',Path(a.patched).resolve(),'manifest4.bml')]:
  prefix=out/f'{case}-{kind}';cmd=[str(probe/'probe-oam'),str(rom),str(probe/manifest),str(prefix),str(src/'1000.input'),str(probe/'prebattle.state'),str(probe/'smp-ipl.bin'),str(src/f'{case}.pokes'),'10']
  with open(str(prefix)+'.log','w') as f:subprocess.run(cmd,stdout=f,stderr=f,check=True)
  print(case,kind,flush=True)

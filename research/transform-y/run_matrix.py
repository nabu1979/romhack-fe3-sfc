#!/usr/bin/env python3
"""Run transform/dance target fixtures; all binary inputs/outputs remain private."""
import argparse,subprocess,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--probe',required=True);p.add_argument('--base',required=True);p.add_argument('--candidate',required=True);p.add_argument('--manifest',required=True);p.add_argument('--ipl',required=True);p.add_argument('--state',type=Path,required=True);p.add_argument('--wram',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--frames',type=int,default=700);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);w=a.wram.read_bytes()
for mode in (0,2,4):
 for kind,rom,button in [('base-a',a.base,32),('base-y',a.base,64),('new-a',a.candidate,32),('new-y',a.candidate,64)]:
  n=a.out/f'{mode}-{kind}';inp=n.with_suffix('.input');poke=n.with_suffix('.pokes');inp.write_text(f'2 {button}\n{a.frames} 0\n');poke.write_text(''.join(f'{0x14442+s*32:x} {(w[0x14442+s*32]&~6)|mode:x}\n' for s in range(64) if w[0x14430+s*32]!=255));subprocess.run([a.probe,rom,a.manifest,str(n),str(inp),str(a.state),a.ipl,str(poke),'100'],check=True)

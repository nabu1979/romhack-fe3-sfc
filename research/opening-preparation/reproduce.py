#!/usr/bin/env python3
"""Compare a reference and combined ROM from a separately supplied private state.
Usage: reproduce.py probe manifest IPL reference_rom combined_rom state input output_dir
No ROM/state/firmware is distributed by this script. State context must be recorded.
"""
import json,subprocess,sys
from pathlib import Path
probe,manifest,ipl,reference,combined,state,inputs,out=map(lambda x:str(Path(x).resolve()),sys.argv[1:])
d=Path(out);d.mkdir(parents=True,exist_ok=True)
for name,rom in [('reference',reference),('combined',combined)]:
 subprocess.run([probe,rom,manifest,str(d/name),inputs,state,ipl],check=True)
r={ext:(d/('reference.'+ext)).read_bytes()==(d/('combined.'+ext)).read_bytes() for ext in ['ppm','wram','vram','cgram','pcm']}
(d/'comparison.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if not all(r.values()):raise SystemExit(1)

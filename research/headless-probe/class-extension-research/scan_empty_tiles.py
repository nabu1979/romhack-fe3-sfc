#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Read snapshot VRAM only. Nonzero != referenced; zero != safe in untested events."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('prefix');p.add_argument('--output',required=True);a=p.parse_args()
tiles=[0x84,0x85,0x86,0x87,0x94,0x95,0x96,0x97,0xa4,0xa5,0xa6,0xa7,0xb4,0xb5,0xb6,0xb7];rows=[]
for f in sorted(Path(a.prefix).parent.glob(Path(a.prefix).name+'-frame*.vram'),key=lambda x:int(x.stem.split('frame')[-1])):
 b=f.read_bytes();w=f.with_suffix('.wram').read_bytes();rows.append({'frame':int(f.stem.split('frame')[-1]),'selector_class_right':w[0x1012],'nonzero_tiles':[f'{t:02x}' for t in tiles if any(b[t*32:(t+1)*32])],'target_region_sha256':hashlib.sha256(b''.join(b[t*32:(t+1)*32]for t in tiles)).hexdigest()})
Path(a.output).write_text(json.dumps({'base_vram_byte':0,'tile_bytes':32,'tiles':[f'{t:02x}'for t in tiles],'snapshots':rows,'limits':['Sampling, not per-frame or bus-write trace','VRAM contents alone do not prove OAM reference','Pre-load/map-return snapshots must be separated from battle-active period','No unobserved event is certified safe']},indent=2));print('snapshots',len(rows));print('nonzero frames',[(x['frame'],x['nonzero_tiles'])for x in rows if x['nonzero_tiles']])

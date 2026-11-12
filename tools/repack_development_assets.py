#!/usr/bin/env python3
"""Re-encode only selected development clone streams; leaves code/layout unchanged."""
import argparse,json,hashlib
from pathlib import Path
from compress_fe3 import compress
from inspect_rom import decompress
from build_hair_patch import checksum

def repack(b,hero=False):
 o=bytearray(b);report=[]
 regions=[0x338000,0x340000,0x342000]+([0x358000,0x360000,0x362000] if hero else [])
 for p in regions:
  raw,n=decompress(b,p);packed=compress(raw);assert len(packed)<=n
  o[p:p+n]=packed+b'\xff'*(n-len(packed));assert decompress(o,p)[0]==raw
  report.append(dict(pc=hex(p),decoded=len(raw),before=n,after=len(packed)))
 checksum(o);return bytes(o),dict(assets=report,output_sha256=hashlib.sha256(o).hexdigest(),input_sha256=hashlib.sha256(b).hexdigest(),scope='Only clone compression and checksum changed; timing requires runtime observation')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('input');a.add_argument('--out',required=True);a.add_argument('--report',required=True);a.add_argument('--hero',action='store_true');v=a.parse_args();assert Path(v.input).resolve()!=Path(v.out).resolve();o,r=repack(Path(v.input).read_bytes(),v.hero);Path(v.out).write_bytes(o);Path(v.report).write_text(json.dumps(r,indent=2)+'\n')

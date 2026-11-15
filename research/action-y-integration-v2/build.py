#!/usr/bin/env python3
"""Compose independent transform and dragonstone changes against exact StaffYFix."""
import hashlib,importlib.util,json,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(n):
 s=importlib.util.spec_from_file_location(n,ROOT/'tools'/f'{n}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def build(base):
 out=bytearray(base);seen=set();patches={}
 for name in ['fix_transform_y_animation','fix_dragonstone_y_animation_v2']:
  patched=load(name).build(base);changes=[i for i,(a,b) in enumerate(zip(base,patched)) if a!=b and not 0x7fdc<=i<0x7fe0]
  assert not seen.intersection(changes);seen.update(changes)
  for i in changes:out[i]=patched[i]
  patches[name]=len(changes)
 out[0x7fdc:0x7fe0]=bytes.fromhex('ffff0000');s=sum(out)&65535;out[0x7fdc:0x7fe0]=(s^65535).to_bytes(2,'little')+s.to_bytes(2,'little')
 return bytes(out),{'base_sha256':hashlib.sha256(base).hexdigest(),'sha256':hashlib.sha256(out).hexdigest(),'bytes_changed_per_patch':patches,'latest_main_read':'f88cfabe173b2a4a2c8bf6b3f484b9c15e08b49f','public_or_drive_saved':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('report',type=Path);a=p.parse_args();out,report=build(a.base.read_bytes());a.output.write_bytes(out);a.report.write_text(json.dumps(report,indent=2)+'\n');print(report)

#!/usr/bin/env python3
"""Pinned combined stage after v11 / MapControls / YToggle / CapricornFix."""
import argparse, hashlib, json
from pathlib import Path
import add_opening_pan_speed as opening
import add_preparation_enemy_cycle as prep
BASE_SHA256=opening.BASE_SHA256
OPENING_SHA256='f64e8164b1c12a05a9502925e3a7ae4b9e4081e903b26339afeedf934411dfaf'
OUTPUT_SHA256='fe62d9e9d547c61b9e283d94cb0750c97904f664d3a8cb863a2b6904b3a8cf31'
def build(base):
 first,a=opening.build(base)
 if hashlib.sha256(first).hexdigest()!=OPENING_SHA256:raise ValueError('Opening stage output mismatch')
 out,b=prep.build(first,expected_sha256=OPENING_SHA256)
 if hashlib.sha256(out).hexdigest()!=OUTPUT_SHA256:raise ValueError('Combined output mismatch')
 return out,{'base_sha256':BASE_SHA256,'sha256':OUTPUT_SHA256,'opening':a,'preparation':b}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);a=p.parse_args();out,r=build(a.base.read_bytes());a.output.write_bytes(out)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))

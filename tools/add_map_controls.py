#!/usr/bin/env python3
"""Compose player-Y v11 base with enemy-Y, L/R cycle and read-only B range."""
import argparse,hashlib,json
from pathlib import Path
import add_enemy_y_battle_skip as enemy
import add_lr_unit_cycle as lr
import add_b_range_preview as preview

def build(base):
 # The enemy builder anchors the exact reviewed player-Y/v11 input.
 out,e=enemy.build(base)
 out,l=lr.build(out,expected_sha256=hashlib.sha256(out).hexdigest())
 out,b=preview.build(out)
 return out,{'base_sha256':hashlib.sha256(base).hexdigest(),'sha256':hashlib.sha256(out).hexdigest(),'steps':[e,l,b]}

def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);a=p.parse_args()
 out,r=build(a.base.read_bytes());a.output.write_bytes(out)
 if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r,indent=2))
if __name__=='__main__':main()

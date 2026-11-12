#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Replay one TEST-only ROM from empty SRAM. Output is private, not for Git."""
import argparse, subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--probe',required=True);p.add_argument('--rom',required=True);p.add_argument('--ipl',required=True);p.add_argument('--output',required=True);a=p.parse_args()
root=Path(__file__).resolve().parent;out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True)
steps=[('map','test-newgame-to-map.input',None),('select','test-select.input','map'),('approach','test-approach.input','select'),('approach2','approach4.input','approach'),('battle','test-battle.input','approach2'),('dismount-now','test-dismount.input','approach2'),('dismounted-battle','test-battle.input','dismount-now')]
for name,inp,prior in steps:
 subprocess.run([a.probe,a.rom,str(root.parent/'manifest4.bml'),str(out/name),str(root/inp),str(out/(prior+'.state')) if prior else '-',a.ipl],check=True)

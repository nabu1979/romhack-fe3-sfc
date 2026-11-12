#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Render private evidence pairs. Output contains game imagery; do not commit."""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse
p=argparse.ArgumentParser();p.add_argument('directory');a=p.parse_args();root=Path(a.directory)
for who,frames in [('normal',[150,250,300,400,500,600]),('critical',[150,250,300,400,500,600]),('death',[150,300,400,450,500,600])]:
 canvas=Image.new('RGB',(512,260*len(frames)))
 for i,f in enumerate(frames):
  for j,(variant,t)in enumerate([('original',f-1),('patched',f)]):
   im=Image.open(root/f'{who}-{variant}-frame{t}.ppm');im.thumbnail((256,240));x=j*256;y=i*260;canvas.paste(im,(x,y));ImageDraw.Draw(canvas).text((x,y+240),f'{who} {variant} F{t}',fill='white')
 canvas.save(root/f'{who}-phase-contact.png')
# The failing thunder case cannot use the successful normal phase model.
# Supply same-frame captures explicitly to avoid presenting a false aligned test.

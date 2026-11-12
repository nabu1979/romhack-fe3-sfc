# SPDX-License-Identifier: GPL-3.0-only
import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import argparse
a=argparse.ArgumentParser();a.add_argument('--rom',required=True);a.add_argument('--output',required=True);a.add_argument('--records',required=True);args=a.parse_args()
p=Path(args.output);b=Path(args.rom).read_bytes()
assert hashlib.sha256(b).hexdigest()=='ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18'
def palette(i):
 ptr=int.from_bytes(b[0xa87de+i*3:0xa87e1+i*3],'little');pc=((ptr>>16)&127)*32768+(ptr&32767);return b[pc:pc+256]
recs=json.loads(Path(args.records).read_text())['records'];rows=[]
for r in recs:
 n=r['name_id'];left=r['unit_class']==22;stem=f'name-{n:02x}'+('-left-staff' if left else '');f=p/stem
 if not f.with_suffix('.cgram').exists():continue
 cg=f.with_suffix('.cgram').read_bytes();wr=f.with_suffix('.wram').read_bytes();start=192 if left else 128;actual=cg[start*2:start*2+32];cl=wr[0x1013 if left else 0x1012]
 matches=[{'palette_index':i,'half':h} for i in range(66) for h in [0,1] if palette(i)[h*128:h*128+32]==actual]
 std=palette(cl);rows.append({'name':r['name_ja'],'name_id':n,'input_class':r['unit_class'],'runtime_palette_class':cl,'side':'left' if left else 'right','weapon':64 if left else 0,'prefix':stem,'matching_original_palette0':matches,'standard_firsthalf_differing_indices':[i for i in range(16) if actual[i*2:i*2+2]!=std[i*2:i*2+2]],'standard_secondhalf_differing_indices':[i for i in range(16) if actual[i*2:i*2+2]!=std[128+i*2:130+i*2]],'cgram_bgr555':[f'{int.from_bytes(actual[i:i+2],"little"):04x}' for i in range(0,32,2)],'cgram_sha256':hashlib.sha256(cg).hexdigest()})
(p/'result.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');print(json.dumps([{k:r[k] for k in ['name','runtime_palette_class','matching_original_palette0','standard_firsthalf_differing_indices']} for r in rows],ensure_ascii=False,indent=2))
im=Image.new('RGB',(512*3,500*4),'#222');d=ImageDraw.Draw(im)
for j,r in enumerate(rows):
 x=j%3*512;y=j//3*500;im.paste(Image.open(p/(r['prefix']+'.png')),(x,y+20));d.text((x+3,y+3),f"name {r['name_id']:02x} class {r['runtime_palette_class']:02x} {r['side']}",fill='white')
im.save(p/'contact.png')

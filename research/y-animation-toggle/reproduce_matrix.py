import subprocess,json,hashlib
from pathlib import Path
import argparse
p=argparse.ArgumentParser()
for k in ('probe','base','candidate','manifest','ipl','state','wram','output'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--side',choices=['player','enemy'],required=True)
a=p.parse_args();d=a.output.resolve();d.mkdir(parents=True,exist_ok=True)
probe=a.probe.resolve();base=a.base.resolve();new=a.candidate.resolve();manifest=a.manifest.resolve();ipl=a.ipl.resolve()
def run(n,rom,state,seq,pokes=''):
 (d/(n+'.input')).write_text(seq);(d/(n+'.pokes')).write_text(pokes)
 subprocess.run([str(probe),str(rom),str(manifest),str(d/n),str(d/(n+'.input')),str(a.state.resolve()),str(ipl),str(d/(n+'.pokes'))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def options(state,val):
 w=a.wram.read_bytes();return ''.join(f'{0x14442+s*32:x} {(w[0x14442+s*32]&~6)|val:x}\n' for s in range(64) if w[0x14430+s*32]!=255)
for val in (0,2,4):
 for kind,rom,button,opt in [('base',base,(32 if a.side=='player' else 0),val),('new',new,(32 if a.side=='player' else 0),val),('y',new,64,val),('ref',base,(32 if a.side=='player' else 0),2 if val==0 else 0)]:
  run(f'p{val}-{kind}',rom,'target',(f'2 {button}\n1800 0\n' if a.side=='player' else f'1800 {button}\n'),options('target',opt))
report={}
for val in (0,2,4):
 for left,right in [(f'p{val}-base',f'p{val}-new'),(f'p{val}-y',f'p{val}-ref')]:
  r={}
  for ext in ('ppm','vram','cgram','pcm','wram'):
   x=(d/(left+'.'+ext)).read_bytes();y=(d/(right+'.'+ext)).read_bytes();diff=[i for i,(z,q) in enumerate(zip(x,y)) if z!=q]
   r[ext]={'equal':x==y,'diff_count':len(diff),'lengths':[len(x),len(y)]}
   if ext=='wram':r[ext]['offsets']=diff
  w=(d/(left+'.wram')).read_bytes();r['ending']={'phase':w[0x7d3],'mode':w[0x1006],'action':w[0x8f0],'substep':w[0x8d4],'original_options':[w[0x14442+s*32]&6 for s in range(64) if w[0x14430+s*32]!=255]}
  report[left+' vs '+right]=r
(d/'player-matrix.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))

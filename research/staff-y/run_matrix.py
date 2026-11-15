"""Explicit fixture matrix. Requires separately generated state/ROM/firmware."""
import subprocess,json,hashlib,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--probe',required=True);p.add_argument('--root',default='fe3-staff');p.add_argument('--frames',type=int,default=1200);a=p.parse_args();root=Path(a.root).resolve();d=root/'private/matrix';d.mkdir(exist_ok=True);priv=root/'private';manifest=root/'research/headless-probe/manifest4.bml'
cases=[]
for mode in (0,2,4):
 for kind,rom,button in [('base-a','base',32),('base-y','base',64),('new-a','candidate',32),('new-y','candidate',64)]:cases.append(('heal',mode,kind,rom,button,'healtarget'))
for mode in (0,2):
 for kind,rom,button in [('base-a','base',32),('base-y','base',64),('new-a','candidate',32),('new-y','candidate',64)]:cases.append(('physic',mode,kind,rom,button,'staffready'))
for typ,mode,kind,rom,button,state in cases:
 n=f'{typ}-{mode}-{kind}';input=d/(n+'.input');poke=d/(n+'.pokes');input.write_text(f'2 {button}\n{a.frames} 0\n');w=(priv/(state+'.wram')).read_bytes();poke.write_text(''.join(f'{0x14442+s*32:x} {(w[0x14442+s*32]&~6)|mode:x}\n'for s in range(64)if w[0x14430+s*32]!=255))
 if (d/(n+'.state')).exists():continue
 subprocess.run([a.probe,str(priv/(rom+'.sfc')),str(manifest),str(d/n),str(input),str(priv/(state+'.state')),str(priv/'ipl.bin'),str(poke),'200'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 print(n,flush=True)
report={}
for typ,mode,kind,rom,button,state in cases:
 n=f'{typ}-{mode}-{kind}';w=(d/(n+'.wram')).read_bytes();log=[list(map(int,l.split(',')))for l in(d/(n+'.csv')).read_text().splitlines()];report[n]={'mode_values':sorted(set(row[5]for row in log)), 'end':{'mode':w[0x1006],'hp':w[0x14433],'uses':w[0x14c4c],'phase':w[0x7d3],'substate':w[0x8d1],'options':w[0x14462]&6},'sha256':{ext:hashlib.sha256((d/(n+'.'+ext)).read_bytes()).hexdigest()for ext in ('wram','vram','cgram','ppm','pcm')}}
(d/'results.json').write_text(json.dumps(report,indent=2)+'\n')

from pathlib import Path
import subprocess,os,json,concurrent.futures
r=Path('fe3-staff').resolve();p=r/'private/action-y-integration-v2';rom=p/'combined.sfc';cases=[]
x=r/'private/xane';d=r/'private/dragon-dance';dance=r/'private/dance'
for m in (0,2,4):
 for k in ('a','y'):
  n=f'{m}-{k}';cases.append((f'xane-{n}',x/'target.state',x/'isolated'/f'{n}.input',x/'isolated'/f'{n}.pokes',x/'isolated'/n,100))
  n=f'v2-stone-{m}-{k}';cases.append((f'dragon-{m}-{k}',d/'stone-list.state',d/f'{n}.input',d/f'{n}.pokes',d/n,200))
 cases.append((f'dance-{m}-a',dance/'target.state',dance/'base'/f'{m}-a.input',dance/'base'/f'{m}-a.pokes',dance/'isolated'/f'{m}-a',0))
for typ,state in [('stone-cancel','stone-list'),('normal-item-a','list'),('normal-item-y','list'),('normal-item-x','list'),('stone-x','stone-list'),('stone-yb','stone-list'),('stone-yx','stone-list')]:
 n=f'v2reg-{typ}-new';cases.append((f'regression-{typ}',d/f'{state}.state',d/f'{n}.input',d/f'{n}.pokes',d/n,0))
def run(c):
 name,state,inp,poke,ref,frames=c;n=p/name;env={**os.environ,'APU_LOG':str(n)+'.apu','DSP_LOG':str(n)+'.dsp'}
 subprocess.run([str(d/'audio-probe'),str(rom),str(r/'research/headless-probe/manifest4.bml'),str(n),str(inp),str(state),str(r/'private/ipl.bin'),str(poke),str(frames)],check=True,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 out={'reference':str(ref.relative_to(r)),'final_equal':{ext:Path(str(n)+'.'+ext).read_bytes()==Path(str(ref)+'.'+ext).read_bytes()for ext in ('wram','vram','cgram','ppm','pcm')}}
 if frames:
  out['snapshots_equal']={f.name[len(ref.name):]:f.read_bytes()==(p/(name+f.name[len(ref.name):])).read_bytes() for f in ref.parent.glob(ref.name+'-frame*')}
 w=Path(str(n)+'.wram').read_bytes();out['final_class']=w[0x14451];out['saved_option_bits']=w[0x14462]&6
 print(name,out['final_equal'],flush=True);return name,out
with concurrent.futures.ThreadPoolExecutor(3) as e:out=dict(e.map(run,cases))
(r/'research/action-y-integration-v2/results.json').write_text(json.dumps(out,indent=2)+'\n')

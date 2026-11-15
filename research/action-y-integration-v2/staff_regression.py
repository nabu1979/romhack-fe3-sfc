from pathlib import Path
import subprocess,concurrent.futures,json
r=Path('fe3-staff').resolve();p=r/'private/action-y-integration-v2';cases=[]
for typ,state in [('heal','healtarget'),('physic','staffready')]:
 for mode in (0,2):
  for key in ('a','y'):
   n=f'{typ}-{mode}-{key}';cases.append((n,state,r/'private/matrix'/f'{typ}-{mode}-new-{key}.input',r/'private/matrix'/f'{typ}-{mode}-new-{key}.pokes'))
cases.append(('attack-y','target',r/'private/attack-candidate.input',r/'private/attack-candidate.pokes'))
def run(c):
 n,state,inp,poke=c
 for kind,rom in [('combined',p/'combined.sfc')]:
  out=p/f'{n}-{kind}';subprocess.run([str(r/'private/game-probe'),str(rom),str(r/'research/headless-probe/manifest4.bml'),str(out),str(inp),str(r/'private'/f'{state}.state'),str(r/'private/ipl.bin'),str(poke),'0'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 result={ext:(r/'private/action-y-integration'/f'{n}-base.{ext}').read_bytes()==(p/f'{n}-combined.{ext}').read_bytes()for ext in ['wram','vram','cgram','ppm','pcm']};print(n,result,flush=True);return n,result
with concurrent.futures.ThreadPoolExecutor(3) as e:out=dict(e.map(run,cases))
(r/'research/action-y-integration-v2/staff-regression.json').write_text(json.dumps(out,indent=2)+'\n')

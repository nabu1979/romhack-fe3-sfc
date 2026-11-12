from pathlib import Path
import argparse,subprocess,concurrent.futures,json,hashlib
ap=argparse.ArgumentParser();ap.add_argument('--new-rom',required=True);args=ap.parse_args();p=Path('fe3-probe');o=p/'catria-exclusion';original='fe3-work/private/Fire Emblem - Monshou no Nazo (Japan) (Rev 1).sfc';previous='fe3-work/private/all-adopted-compressed-development.sfc';cases={}
for cl,weapon in [(9,15),(6,0)]:
 for side in ['right','left']:
  f=[(0x763,28),(0x75d,cl),(0x78b,1),(0x75f,weapon)] if side=='right' else [(0x764,28),(0x75e,cl),(0x78c,1),(0x760,weapon)]
  cases[f'catria-{cl:02x}-{side}']={'pokes':f,'frames':180,'base':original,'manifest':'manifest.bml'}
for event,weapon in [('physical',0),('thunder',9)]:cases[f'catria-06-right-{event}-1000']={'pokes':[(0x763,28),(0x75d,6),(0x78b,1),(0x75f,weapon)],'frames':1000,'base':original,'manifest':'manifest.bml'}
for who,n,cl,weapon,g in [('palla',47,9,15,1),('est',42,6,0,1),('ogma',13,17,0,0),('navarre',18,18,0,0),('elice',50,22,64,1)]:cases['regression-'+who]={'pokes':[(0x763,n),(0x75d,cl),(0x78b,g),(0x75f,weapon)],'frames':180,'base':previous,'manifest':'manifest4.bml'}
for name,c in cases.items():
 (o/(name+'.pokes')).write_text(''.join(f'{a:04x} {v:02x}\n' for a,v in c['pokes']));(o/(str(c['frames'])+'.input')).write_text(f"{c['frames']} 0\n")
(o/'cases.json').write_text(json.dumps(cases,indent=2)+'\n');(o/'rom-hashes.json').write_text(json.dumps({k:hashlib.sha256(Path(v).read_bytes()).hexdigest() for k,v in [('original',original),('previous',previous),('new',args.new_rom)]},indent=2)+'\n')
def run(t):
 n,label=t;c=cases[n];cmd=[str(p/'probe-oam'),c['base'] if label=='base' else args.new_rom,str(p/(c['manifest'] if label=='base' else 'manifest4.bml')),str(o/(n+'-'+label)),str(o/(str(c['frames'])+'.input')),str(p/'prebattle.state'),str(p/'smp-ipl.bin'),str(o/(n+'.pokes'))]+(['10'] if c['frames']==1000 else [])
 with open(o/(n+'-'+label+'.log'),'w') as log:subprocess.run(cmd,stdout=log,stderr=log,check=True)
 print(n,label,flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(run,[(n,label) for n in cases for label in ['base','new']]))

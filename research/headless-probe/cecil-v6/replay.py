from pathlib import Path
import subprocess,concurrent.futures,json,hashlib
p=Path('fe3-probe');o=p/'cecil-v6';o.mkdir(exist_ok=True);original='fe3-work/private/Fire Emblem - Monshou no Nazo (Japan) (Rev 1).sfc';previous='fe3-work/private/adopted-no-catria-v5.sfc';new='fe3-work/private/adopted-cecil-v6.sfc';cases={}
def add(name,n,cl,side='right',weapon=0,frames=180,extra='',base=original):
 txt=(f'0763 {n:02x}\n075d {cl:02x}\n078b 01\n075f {weapon:02x}\n' if side=='right' else f'0764 {n:02x}\n075e {cl:02x}\n078c 01\n0760 {weapon:02x}\n')+extra
 cases[name]=dict(pokes=txt,frames=frames,base=base,side=side)
add('cecil-right-normal',0x61,6,frames=1000)
add('cecil-right-critical',0x61,6,frames=1000,extra='07b7 06\n')
add('cecil-right-death',0x61,6,frames=1000,extra='07b9 1c\n07ba f0\n07a2 f0\n07a3 f7\n078f 01\n0790 00\n0798 00\n')
add('cecil-left',0x61,6,'left')
add('cecil-own-thunder',0x61,6,weapon=9,frames=1000)
add('cecil-opponent-thunder',0x61,6,frames=1000,extra='0760 09\n')
for name,n in [('abel',4),('roshea',0x16),('luke',0x62),('rody',0x63)]:
 add('unchanged-'+name,n,5);cases['unchanged-'+name]['pokes']=cases['unchanged-'+name]['pokes'].replace('078b 01','078b 00')
add('unchanged-mounted-cecil',0x61,3,weapon=15)
for cl,w in [(6,0),(9,15)]:add(f'unchanged-catria-{cl:02x}',0x1c,cl,weapon=w)
for name,n,cl,w in [('palla',0x2f,6,0),('est',0x2a,9,15),('ogma',13,18,0),('elice',50,24,0x2d),('wolf',20,11,0x18)]:add('retained-'+name,n,cl,weapon=w,base=previous)
for name,c in cases.items():(o/(name+'.pokes')).write_text(c['pokes']);(o/(str(c['frames'])+'.input')).write_text(f"{c['frames']} 0\n")
(o/'cases.json').write_text(json.dumps(cases,indent=2)+'\n');(o/'rom-hashes.json').write_text(json.dumps({k:hashlib.sha256(Path(v).read_bytes()).hexdigest() for k,v in [('original',original),('previous',previous),('new',new)]},indent=2)+'\n')
def run(t):
 n,label=t;c=cases[n];rom=c['base'] if label=='base' else new;manifest='manifest.bml' if rom==original else 'manifest4.bml';cmd=[str(p/'probe-oam'),rom,str(p/manifest),str(o/(n+'-'+label)),str(o/(str(c['frames'])+'.input')),str(p/'prebattle.state'),str(p/'smp-ipl.bin'),str(o/(n+'.pokes'))]+(['10'] if c['frames']==1000 else [])
 with open(o/(n+'-'+label+'.log'),'w') as f:subprocess.run(cmd,stdout=f,stderr=f,check=True)
 print(n,label,flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(run,[(n,l) for n in cases for l in ['base','new']]))

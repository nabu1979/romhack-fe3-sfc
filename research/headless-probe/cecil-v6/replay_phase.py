from pathlib import Path
import subprocess,concurrent.futures
p=Path('fe3-probe');o=p/'cecil-v6';(o/'179.input').write_text('179 0\n')
def run(n):
 long=n!='cecil-left';cmd=[str(p/'probe-oam'),'fe3-work/private/Fire Emblem - Monshou no Nazo (Japan) (Rev 1).sfc',str(p/'manifest.bml'),str(o/(n+'-phasebase')),str(o/('1000.input' if long else '179.input')),str(p/'prebattle.state'),str(p/'smp-ipl.bin'),str(o/(n+'.pokes'))]+(['10','1'] if long else [])
 with open(o/(n+'-phasebase.log'),'w') as f:subprocess.run(cmd,stdout=f,stderr=f,check=True)
 print(n,'phasebase',flush=True)
with concurrent.futures.ThreadPoolExecutor(2) as ex:list(ex.map(run,['cecil-right-normal','cecil-right-critical','cecil-right-death','cecil-left']))

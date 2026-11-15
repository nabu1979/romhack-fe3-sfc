from pathlib import Path
import json
p=Path('fe3-staff/private/matrix'); report={}
def compare(l,r,d=p):
 out={}
 for ext in ('ppm','vram','cgram','wram','pcm'):
  a=(d/(l+'.'+ext)).read_bytes();b=(d/(r+'.'+ext)).read_bytes();out[ext]={'equal':a==b,'different_bytes':sum(x!=y for x,y in zip(a,b)),'lengths':[len(a),len(b)]}
  if ext=='wram':out[ext]['offsets']=[hex(i) for i,(x,y) in enumerate(zip(a,b))if x!=y]
 return out
for typ,modes in [('heal',(0,2,4)),('physic',(0,2))]:
 for mode in modes:
  report[f'{typ}-{mode}-A-unmodified']=compare(f'{typ}-{mode}-base-a',f'{typ}-{mode}-new-a')
  refmode=2 if mode==0 else 0
  report[f'{typ}-{mode}-Y-vs-native-corresponding-mode']=compare(f'{typ}-{mode}-new-y',f'{typ}-{refmode}-base-a')
report['attack-off-Y-unmodified']=compare('attack-base','attack-candidate',p.parent)
Path('fe3-staff/research/staff-y/comparisons.json').write_text(json.dumps(report,indent=2)+'\n')
Path('fe3-staff/research/staff-y/runtime-matrix.json').write_text((p/'results.json').read_text())
for n,r in report.items():print(n,{k:v['equal']for k,v in r.items()})

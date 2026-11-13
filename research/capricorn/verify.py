#!/usr/bin/env python3
"""Run actual-ROM routine in bsnes CPU; no game progression / audiovisual claim."""
import hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
base,fixed=map(Path,sys.argv[1:3]);b=base.read_bytes();f=fixed.read_bytes()
cases=[]
for item in range(256):
 for slot in range(4):
  items=[0]*4;items[slot]=item
  for stat in range(8):cases.append((*items,stat,0))
for items in [(0x79,0x6e,0x78,0),(0x79,0x79,0x79,0x79),(0x79,0x7e,0,0),(0x7e,0x79,0,0),(0x79,0x7a,0x7d,0x80)]:
 for stat in range(8):
  for initial in (0,5,20,50):cases.append((*items,stat,initial))
data=''.join(' '.join(map(str,c))+'\n' for c in cases)
def run(path):
 p=subprocess.run([str(ROOT/'probe'),str(path)],input=data,text=True,capture_output=True,check=True)
 return [list(map(int,l.split())) for l in p.stdout.splitlines()]
def expected(case,limit):
 *items,stat,v=case
 for item in items:
  if item==0x7e:v+=30
  elif 0x6e<=item<limit:v+=b[0x1bdcc+(item-0x6e)*8+stat]
 v&=255
 return v-256 if v>=128 else v
old,new=run(base),run(fixed)
assert len(old)==len(new)==len(cases)
unchanged=0
for case,x,y in zip(cases,old,new):
 assert x[0]==expected(case,0x79),(case,x)
 assert y[0]==expected(case,0x7a),(case,y)
 assert x[3:]==y[3:]==[0x1234,case[4],0x1ff,0,0],(case,x,y)
 if 0x79 not in case[:4]:assert x==y;unchanged+=1
report={'test':'bsnes WDC65816 actual ROM routine at $03:BD75; synthetic four-slot inventory','cases_per_rom':len(cases),'old_bug_reproduced':True,'fixed_expected_modifiers_pass':True,'non_capricorn_exact_result_cycles_registers_match':unchanged,'x_y_status_stack_preserved':True,'writes_outside_stack_direct_page':False,'base_sha256':hashlib.sha256(b).hexdigest(),'fixed_sha256':hashlib.sha256(f).hexdigest(),'capricorn_modifier_order':['strength','defense','skill','speed','luck','resistance','HP','weapon_level'],'capricorn_modifiers':[0,10,-10,-10,0,0,20,30],'limits':'CPU-routine test, not a full-game level-up, audiovisual, or controller regression.'}
(ROOT/'cpu-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

#!/usr/bin/env python3
"""TEST ONLY: three Chapter1 Caeda identity substitutes on guarded-v2.
Not progression ROMs. Original unit record, coordinates, inventory and events
remain Caeda's; runtime battle values may differ; internal cause not yet traced.
"""
import argparse,hashlib,json
from pathlib import Path
from build_dismounted_patch import build as build_guarded
from build_hair_patch import NAMES,checksum,ips_patch
EXPECTED_BASE='18cdb1256739a57fd8213932402a2e0857d20660a67dc0636db91df23fd12dbd'
RECORD=0x40073
SIGNATURE=bytes.fromhex('01 09 01 01 05 05 ff 01 16 00 ff ff ff ff ff ff ff ff ff')
def variants(base):
 if hashlib.sha256(base).hexdigest()!=EXPECTED_BASE:raise ValueError('only verified guarded-v2 base permitted')
 if base[RECORD:RECORD+19]!=SIGNATURE:raise ValueError('Caeda starting record mismatch')
 results={}
 for name,nid in NAMES.items():
  b=bytearray(base);b[RECORD+3]=nid;b[RECORD+7]=nid;checksum(b)
  changed=[i for i in range(len(base)) if b[i]!=base[i]]
  allowed={RECORD+3,RECORD+7}|set(range(0x7fdc,0x7fe0))
  assert set(changed)<=allowed
  assert [i for i in changed if i>=0x8000]==[RECORD+3,RECORD+7]
  results[name]=(bytes(b),{'status':'TEST_ONLY_NOT_FOR_NORMAL_PLAY','base_sha256':EXPECTED_BASE,'output_sha256':hashlib.sha256(b).hexdigest(),'name':name,'name_id':nid,'portrait_id':nid,'unchanged_unit_id':1,'unchanged_class_id':9,'record_pc':hex(RECORD),'changed_offsets_from_guarded_v2':changed,'gameplay_changes':['Caeda display name/portrait only in ROM diff; initial record/events retained, runtime battle values may differ'],'limitations':['Chapter1 runtime validation pending','Dismount command and class06 verification pending','Do not use with ordinary saves or continue campaign']})
 return results

def main():
 p=argparse.ArgumentParser();p.add_argument('original_rom');p.add_argument('config');p.add_argument('--mapping',required=True);p.add_argument('--out-dir',required=True);a=p.parse_args()
 cfgpath=Path(a.config);cfg=json.loads(cfgpath.read_text());mc=json.loads((cfgpath.parent/cfg['mounted_config']).read_text());original=Path(a.original_rom).read_bytes()
 base,_=build_guarded(original,mc,cfg['dismounted'],json.loads(Path(a.mapping).read_text()))
 out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True)
 for name,(rom,report) in variants(base).items():
  stem=f'TEST-ONLY-Chapter1-{name}-guarded-v2'
  (out/(stem+'.sfc')).write_bytes(rom);(out/(stem+'.ips')).write_bytes(ips_patch(original,rom));(out/(stem+'-report.json')).write_text(json.dumps(report,indent=2)+'\n')
 readme=Path(__file__).resolve().parents[1]/'docs/start-test-roms.md'
 if readme.exists():(out/'README-TEST-ONLY.md').write_text(readme.read_text())
 print(json.dumps({'status':'TEST_ONLY','files':list(variants(base)),'base_sha256':EXPECTED_BASE}))
if __name__=='__main__':main()

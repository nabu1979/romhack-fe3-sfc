import sys,os,unittest,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build_start_test_roms import variants,EXPECTED_BASE,RECORD,SIGNATURE
from build_hair_patch import ips_patch
from test_hair_selector import apply_ips
class StartTestRoms(unittest.TestCase):
 def test_wrong_base_rejected(self):
  with self.assertRaises(ValueError):variants(b'not guarded v2')
 @unittest.skipUnless(os.environ.get('FE3_ROM'),'FE3_ROM required for rebuilding base')
 def test_exact_diff_and_ips(self):
  from build_dismounted_patch import build
  root=Path(__file__).resolve().parents[1];cfg=json.loads((root/'config/dismounted-sisters-experimental.json').read_text());mc=json.loads((root/'config'/cfg['mounted_config']).read_text());manifest=json.loads((root/'docs/dismounted-remap-manifest.json').read_text());original=Path(os.environ['FE3_ROM']).read_bytes()
  base,_=build(original,mc,cfg['dismounted'],manifest);self.assertEqual(hashlib.sha256(base).hexdigest(),EXPECTED_BASE)
  for name,(rom,report) in variants(base).items():
   self.assertEqual(apply_ips(original,ips_patch(original,rom)),rom)
   record=bytearray(rom[RECORD:RECORD+19]);record[3]=record[7]=1;self.assertEqual(bytes(record),SIGNATURE)
   self.assertEqual([p for p in report['changed_offsets_from_guarded_v2'] if p>=0x8000],[RECORD+3,RECORD+7])
   self.assertEqual(sum(rom)&65535,int.from_bytes(rom[0x7fde:0x7fe0],'little'))
if __name__=='__main__':unittest.main()

import os,sys,json,unittest,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from test_dismounted_builder import Machine
from test_hair_selector import apply_ips
from build_adopted_hair_patch import build,BASE
import build_dismounted_patch as d
import build_hair_patch as m
class Adopted(unittest.TestCase):
 @unittest.skipUnless(os.environ.get('FE3_ROM'),'FE3_ROM required')
 def test_elice_and_prior_preserved(self):
  root=Path(__file__).resolve().parents[1];rom=Path(os.environ['FE3_ROM']).read_bytes();dc=json.loads((root/'config/dismounted-sisters-experimental.json').read_text());mc=json.loads((root/'config'/dc['mounted_config']).read_text());mapping=json.loads((root/'docs/dismounted-remap-manifest.json').read_text())
  out,r=build(rom,mc,dc['dismounted'],mapping);prior,_=d.build(rom,mc,dc['dismounted'],mapping);code=bytes.fromhex(r['selector_hex'])
  self.assertEqual(len(out),len(prior))
  self.assertEqual(apply_ips(rom,m.ips_patch(rom,out)),out)
  from inspect_pegasus_frames import pc
  source_ptr=int.from_bytes(rom[0x0a87de+0x16*3:0x0a87de+0x16*3+3],'little')
  old=struct.unpack('<128H',rom[pc(source_ptr):pc(source_ptr)+256])
  new=struct.unpack('<128H',out[0x321000:0x321100])
  self.assertEqual([i for i,(a,b) in enumerate(zip(old,new)) if a!=b],[10,74])
  self.assertEqual(new[10],0x7d40);self.assertEqual(new[74],0x7d40)
  allowed=set(range(BASE,BASE+len(code)))|set(range(0x321000,0x321100))|set(range(m.TABLE_PC+216,m.TABLE_PC+219))|set(range(0x366c3,0x366c8))|set(range(0x7fdc,0x7fe0))
  self.assertTrue(all(a==b or i in allowed for i,(a,b) in enumerate(zip(out,prior))))
  for cls in range(256):
   for name in range(256):
    a=0x9900|cls;x=0x8800|name;t=Machine(code,a=a,x=x);target=t.run()
    yes=cls==22 and name==50
    self.assertEqual(target,0x86e6e8 if yes else m.bus(d.BASE));self.assertEqual(t.a,72 if yes else a);self.assertEqual(t.x,x);self.assertEqual(t.stack,[0x15,0xe8])

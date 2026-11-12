import sys,unittest,os,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from test_dismounted_builder import Machine
import build_hero_experimental as h
import build_mercenary_experimental as m
import build_bishop_experimental as b
import build_hair_patch as base
class PromotedScope(unittest.TestCase):
 def test_hero_all_names_classes(self):
  code=h.palette_code();targets={13:75,18:76,38:80}
  for cls in range(256):
   for name in range(256):
    t=Machine(code,a=0x9900|cls,x=0x8800|name,mem={0x75f:0,0x760:0});dest=t.run();yes=cls==0x12 and name in targets
    self.assertEqual(dest,0x86e6e8 if yes else base.bus(m.CODE));self.assertEqual(t.a,targets[name] if yes else 0x9900|cls);self.assertEqual(t.x,0x8800|name);self.assertEqual(t.stack,[0x15,0xe8])
 @unittest.skipUnless(os.environ.get('FE3_ROM'),'FE3_ROM required')
 def test_bishop_all_names_classes(self):
  root=Path(__file__).resolve().parents[1];rom=Path(os.environ['FE3_ROM']).read_bytes();dc=json.loads((root/'config/dismounted-sisters-experimental.json').read_text());mc=json.loads((root/'config'/dc['mounted_config']).read_text());mapping=json.loads((root/'docs/dismounted-remap-manifest.json').read_text());col=json.loads((root/'config/mercenary-hair-proposed.json').read_text())['characters']
  out,r=b.build(rom,mc,dc['dismounted'],mapping,col);code=bytes.fromhex(r['selector_hex'])
  for cls in range(256):
   for name in range(256):
    t=Machine(code,a=0x9900|cls,x=0x8800|name);dest=t.run();yes=cls==0x18 and name==0x32
    self.assertEqual(dest,0x86e6e8 if yes else base.bus(h.CODE));self.assertEqual(t.a,77 if yes else 0x9900|cls);self.assertEqual(t.x,0x8800|name);self.assertEqual(t.stack,[0x15,0xe8])

import hashlib,os,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import fix_capricorn_growth as m
class Capricorn(unittest.TestCase):
 def test_wrong_base_rejected(self):
  with self.assertRaises(ValueError):m.build(bytes(4194304))
 @unittest.skipUnless(os.environ.get('FE3_CAPRICORN_BASE'),'FE3_CAPRICORN_BASE required')
 def test_reviewed_base_minimal_patch_and_checksum(self):
  b=Path(os.environ['FE3_CAPRICORN_BASE']).read_bytes();o,r=m.build(b)
  self.assertEqual(o[m.OFFSET],0x7a)
  self.assertEqual(len(o),len(b))
  self.assertEqual([i for i,(a,z) in enumerate(zip(b,o)) if a!=z],[0x7fdc,0x7fde,0x1bd89])
  self.assertEqual(int.from_bytes(o[0x7fde:0x7fe0],'little'),sum(o)&65535)
  self.assertEqual(hashlib.sha256(o).hexdigest(),'21b6072d464d6d82eff471f04a5ffd22bf5d88777a7b6ba9aa369d8794698bd1')
  with self.assertRaises(ValueError):m.build(o)
if __name__=='__main__':unittest.main()

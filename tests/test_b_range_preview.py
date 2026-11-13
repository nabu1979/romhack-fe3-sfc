import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import add_b_range_preview as b
class RangePreviewTests(unittest.TestCase):
 def fixture(self):
  x=bytearray(b'\xff'*0x400000)
  x[b.INPUT_PC:b.INPUT_PC+8]=bytes.fromhex('898000f00382a200')
  x[b.DISPATCH_PC:b.DISPATCH_PC+6]=bytes.fromhex('adeb0829ff00')
  return bytes(x)
 def test_build_changes_only_declared(self):
  x=self.fixture();y,r=b.build(x)
  allowed=set(range(0x7fdc,0x7fe0))
  for p in r['regions']:allowed.update(range(int(p['pc'],16),int(p['pc'],16)+p['bytes']))
  self.assertTrue(all(i in allowed for i,(a,c) in enumerate(zip(x,y))if a!=c))
 def test_bad_input_rejected(self):
  x=bytearray(self.fixture());x[b.INPUT_PC]=0
  with self.assertRaises(ValueError):b.build(bytes(x))
 def test_bad_dispatch_rejected(self):
  x=bytearray(self.fixture());x[b.DISPATCH_PC]=0
  with self.assertRaises(ValueError):b.build(bytes(x))
 def test_occupied_rejected(self):
  x=bytearray(self.fixture());x[b.CODE_PC]=0
  with self.assertRaises(ValueError):b.build(bytes(x))
 def test_no_unit_store(self):
  code,_=b.code()
  self.assertNotIn(bytes.fromhex('2241d983'),code)
  self.assertNotIn(bytes.fromhex('226cd983'),code)
if __name__=='__main__':unittest.main()

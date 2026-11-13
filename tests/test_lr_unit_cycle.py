import sys, unittest, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import add_lr_unit_cycle as lr
class LRTests(unittest.TestCase):
 def fixture(self):
  b=bytearray(b'\xff'*0x400000);b[lr.INPUT_PC:lr.INPUT_PC+6]=bytes.fromhex('ad2901890040');return bytes(b)
 def test_code_fits_reserved_region(self): self.assertLessEqual(len(lr.hook()),0x400)
 def test_patch_restricted_to_hook_code_checksum(self):
  b=self.fixture();o,r=lr.build(b,hashlib.sha256(b).hexdigest())
  allowed=set(range(lr.INPUT_PC,lr.INPUT_PC+6))|set(range(lr.CODE_PC,lr.CODE_PC+len(lr.hook())))|set(range(0x7fdc,0x7fe0))
  self.assertTrue(all(i in allowed for i,(x,y) in enumerate(zip(b,o)) if x!=y))
  self.assertEqual(o[lr.INPUT_PC],0x5c)
 def test_unknown_base_rejected(self):
  with self.assertRaises(ValueError):lr.build(self.fixture())
 def test_occupied_code_rejected(self):
  b=bytearray(self.fixture());b[lr.CODE_PC]=0
  with self.assertRaises(ValueError):lr.build(bytes(b),hashlib.sha256(b).hexdigest())
 def test_double_patch_rejected(self):
  b=self.fixture();o,_=lr.build(b,hashlib.sha256(b).hexdigest())
  with self.assertRaises(ValueError):lr.build(o,hashlib.sha256(o).hexdigest())
if __name__=='__main__':unittest.main()

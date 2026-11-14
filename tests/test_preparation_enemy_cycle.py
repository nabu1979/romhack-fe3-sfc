import sys,hashlib,unittest,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import add_preparation_enemy_cycle as m
@unittest.skipUnless(os.environ.get('FE3_CURRENT_ROM'), 'FE3_CURRENT_ROM not provided')
class Tests(unittest.TestCase):
 def setUp(self):self.base=Path(os.environ['FE3_CURRENT_ROM']).read_bytes()
 def test_ranges(self):
  out,r=m.build(self.base)
  allowed=set(range(0x18c79,0x18c7f))|set(range(0x18c46,0x18c4c))|set(range(m.CODE_PC,m.CODE_PC+len(m.cycle())))|set(range(m.DISPATCH_PC,m.DISPATCH_PC+len(m.dispatch())))|set(range(0x7fdc,0x7fe0))
  self.assertTrue(all(i in allowed for i,(x,y) in enumerate(zip(self.base,out)) if x!=y));self.assertEqual(len(out),len(self.base));self.assertLess(len(m.cycle()),0x300)
 def test_unknown(self):
  with self.assertRaises(ValueError):m.build(bytes(len(self.base)))
 def test_twice(self):
  out,_=m.build(self.base)
  with self.assertRaises(ValueError):m.build(out)
 def test_hook_guard(self):
  out=bytearray(self.base);out[0x18c79]=0
  with self.assertRaises(ValueError):m.build(out,hashlib.sha256(out).hexdigest())
 def test_space_guard(self):
  out=bytearray(self.base);out[m.CODE_PC]=0
  with self.assertRaises(ValueError):m.build(out,hashlib.sha256(out).hexdigest())
if __name__=='__main__':unittest.main()

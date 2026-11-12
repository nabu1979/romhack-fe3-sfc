import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from exclude_catria import palette,pointer
from test_dismounted_builder import Machine,putword
class Exclusion(unittest.TestCase):
 def test_palette_all(self):
  code=palette()
  for cl in range(256):
   for name in range(256):
    a=0xab00|cl;x=0xcd00|name;v=Machine(code,a=a,x=x);target=v.run();yes=name==28 and cl in (6,9)
    self.assertEqual(target==0x86e6c8,yes);self.assertEqual(v.x,x)
    self.assertEqual(v.stack,[a&255,a>>8,0x15,0xe8] if yes else [0x15,0xe8]);self.assertEqual(v.a,name if yes else a)
 def test_pointers_and_weapons(self):
  for kind,caller in [('gfx',0xe815),('anim',0xf31e)]:
   code=pointer(kind)
   for cl in (6,9):
    for right in range(256):
     for left in range(256):
      mem={0x75f:right,0x760:left};putword(mem,0x1012,cl);putword(mem,0x763,28);putword(mem,3,0x7afe);v=Machine(code,x=cl*3,mem=mem,caller=caller);self.assertEqual(v.run(),0x86ea04 if kind=='gfx' else 0x86f431);self.assertEqual(v.stack,[caller&255,caller>>8])
 def test_other_scope(self):
  for kind,callers in [('gfx',[(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1),(0x9999,0)]),('anim',[(0xf31e,0),(0xf345,1),(0x9999,0)])]:
   for caller,side in callers:
    for name in range(256):
     for cl in (6,9,11,17,18,24):
      mem={};putword(mem,0x1012+side,cl);putword(mem,0x763+side,name);putword(mem,3,0x89fe if side else 0x7afe);v=Machine(pointer(kind),x=cl*3,mem=mem,caller=caller);yes=caller!=0x9999 and name==28 and cl in (6,9);self.assertEqual(v.run()==(0x86ea04 if kind=='gfx' else 0x86f431),yes)

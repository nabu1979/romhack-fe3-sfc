import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from add_dismounted_cecil import selector,pointer
import build_hair_patch as m
from test_dismounted_builder import Machine,putword
class CecilTests(unittest.TestCase):
 def test_all_name_class_dispatch(self):
  for cl in range(256):
   for nm in range(256):
    p=Machine(selector(),a=0x1200|cl,x=0x2300|nm);dest=p.run();ok=(cl==6 and nm==0x61)
    self.assertEqual(dest,0x86e6e8 if ok else m.bus(0x3a0000));self.assertEqual(p.a,85 if ok else 0x1200|cl)
 def test_both_sides_and_weapons(self):
  for side in (0,1):
   for r,l in [(0,0),(9,0),(0,9),(0x28,0x28),(0x29,0),(0,255)]:
    mem={0x075f:r,0x0760:l};putword(mem,0x1012+side,6);putword(mem,0x0763+side,0x61);putword(mem,0x17,6);putword(mem,0x15,14);putword(mem,3,0x89fe if side else 0x7afe)
    ok=r<=40 and r!=9 and l<=40 and l!=9
    for kind,caller,x,target,prior in [('gfx',0xe8eb if side else 0xe815,18,0x310000,0x3a1000),('anim',0xf345 if side else 0xf31e,42,0x315000,0x3a2000)]:
     p=Machine(pointer(kind),x=x,p=0x4d,caller=caller,mem=mem);dest=p.run();self.assertEqual(dest,(0x86ea04 if kind=='gfx' else 0x86f431) if ok else m.bus(prior));self.assertEqual(p.stack,[caller&255,caller>>8]);self.assertEqual(p.p&0x7d,0x4d)
     if ok:self.assertEqual(p.read(0x71)|p.mem[0x73]<<16,m.bus(target))

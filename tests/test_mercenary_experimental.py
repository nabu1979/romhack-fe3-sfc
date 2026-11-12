import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from test_dismounted_builder import Machine,putword
from build_mercenary_experimental import palette_code,pointer_code,GFX
import build_hair_patch as m
class Guard(unittest.TestCase):
 def test_all_weapon_pairs(self):
  p=palette_code();g=pointer_code('gfx');a=pointer_code('anim')
  for r in range(256):
   for l in range(256):
    mem={0x75f:r,0x760:l};putword(mem,0x1012,17);putword(mem,0x763,13);putword(mem,0x17,17);putword(mem,0x15,30);putword(mem,3,0x7afe);yes=r<=40 and l<=40 and r!=9 and l!=9
    p1=Machine(p,a=17,x=13,mem=mem);self.assertEqual(p1.run()==0x86e6e8,yes)
    g1=Machine(g,x=51,mem=mem);self.assertEqual(g1.run()==0x86ea04,yes)
    a1=Machine(a,x=90,caller=0xf31e,mem=mem);self.assertEqual(a1.run()==0x86f431,yes)
    if yes:self.assertEqual(g1.read(0x71)|(g1.mem[0x73]<<16),m.bus(GFX))

import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from add_social_dismount_hair import palette,pointer,PEOPLE
from test_dismounted_builder import Machine,putword
import build_hair_patch as m
class ScopeTests(unittest.TestCase):
 def test_palette_scope(self):
  for side in (0,1):
   for cl,nm in [(5,4),(5,22),(5,98),(5,99),(5,3),(6,47),(6,42),(6,97),(6,28),(0x2d,4),(3,4),(4,4),(9,47),(10,47)]:
    for source in range(256):
     p=Machine(palette(),a=cl,x=nm,mem={0x78d+side:source});outer=0xe501 if side==0 else 0xe5d4;p.stack=[0xa6,0xe6,outer&255,outer>>8];dest=p.run()
     male=cl==5 and nm in (4,22,98,99);female=cl==6 and nm in (47,42,97);need=3 if male or nm==97 else 9
     expected=0x86e6e8 if male and source==3 else 0x86e6c8 if (male or female) and source!=need else m.bus(0x3b0000)
     self.assertEqual(dest,expected,(side,cl,nm,source))
     if dest==0x86e6e8:self.assertEqual(p.a,86+(4,22,98,99).index(nm))
 def test_female_pointer_holds(self):
  for side in (0,1):
   for nm in (47,42,97,28):
    for source in range(256):
     mem={0x078d+side:source};putword(mem,0x1012+side,6);putword(mem,0x0763+side,nm)
     for kind,caller in [('gfx',0xe815 if side==0 else 0xe8eb),('anim',0xf31e if side==0 else 0xf345)]:
      p=Machine(pointer(kind),caller=caller,mem=mem);dest=p.run();hold=nm in (47,42,97) and source!=(3 if nm==97 else 9)
      self.assertEqual(dest,(0x86ea04 if kind=='gfx' else 0x86f431) if hold else m.bus(0x3b1000 if kind=='gfx' else 0x3b2000));self.assertEqual(p.stack,[caller&255,caller>>8])

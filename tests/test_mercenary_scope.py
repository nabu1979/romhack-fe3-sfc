import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from test_dismounted_builder import Machine,putword
from build_mercenary_experimental import palette_code,pointer_code
import build_adopted_hair_patch as e
import build_dismounted_patch as d
import build_hair_patch as m
class Scope(unittest.TestCase):
 def test_palette_all_names_classes(self):
  code=palette_code()
  for cls in range(256):
   for name in range(256):
    t=Machine(code,a=0x9900|cls,x=0x8800|name,mem={0x75f:0,0x760:0});dest=t.run();yes=cls==17 and name in (13,18,25,26)
    self.assertEqual(dest,0x86e6e8 if yes else m.bus(e.BASE))
    self.assertEqual(t.a,({13:73,18:74,25:78,26:79}.get(name)) if yes else 0x9900|cls)
    self.assertEqual(t.x,0x8800|name);self.assertEqual(t.stack,[0x15,0xe8])
 def test_pointer_scope(self):
  for kind in ('gfx','anim'):
   code=pointer_code(kind);fallback=m.bus(d.BASE+(0x200 if kind=='gfx' else 0x400));success=0x86ea04 if kind=='gfx' else 0x86f431
   callers=(0xe815,0xe85c,0xe8eb,0xe932) if kind=='gfx' else (0xf31e,0xf345)
   for caller in (*callers,0xffff):
    side=int(caller in (0xe8eb,0xe932,0xf345))
    for cls in (0,6,9,17,18,22,255):
     for name in (0,13,18,25,26,28,42,47,50,255):
      mem={0x75f:0,0x760:0};putword(mem,0x1012+side,cls);putword(mem,0x763+side,name);putword(mem,0x17,cls);putword(mem,0x15,30);putword(mem,3,0x89fe if side else 0x7afe)
      t=Machine(code,x=99,caller=caller,mem=mem);dest=t.run();yes=caller in callers and cls==17 and name in (13,18,25,26)
      self.assertEqual(dest,success if yes else fallback);self.assertEqual(t.x,99)

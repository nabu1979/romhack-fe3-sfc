import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from extend_reviewed_scope import palette,pointer,TARGETS
from test_dismounted_builder import Machine,putword
import build_hair_patch as b
class ReviewScopeTests(unittest.TestCase):
 def test_palette_targets_origins_and_fallbacks(self):
  code=palette()
  for side in (0,1):
   for cl,nm in [(cl,nm) for cl,nm,_,_ in TARGETS]+[(10,30),(4,30),(5,4),(6,28),(18,13),(18,18),(14,20)]:
    for origin in range(256):
     for weapon in (0,9,0x28,0x29,255):
      mem={0x78d+side:origin,0x75f:weapon};p=Machine(code,a=cl,x=nm,mem=mem);ret=0xe501 if side==0 else 0xe5d4;p.stack=[0xa6,0xe6,ret&255,ret>>8];saved=p.stack.copy();dest=p.run()
      candidates=[idx for c,n,idx,ori in TARGETS if (c,n)==(cl,nm) and (ori is None or ori==origin)]
      ok=bool(candidates) and weapon<0x29 and weapon!=9
      self.assertEqual(dest,0x86e6e8 if ok else b.bus(0x3c0000))
      self.assertEqual(p.a,candidates[0] if ok else cl);self.assertEqual(p.stack,saved)
 def test_pointer_scope_and_register_preservation(self):
  for side in (0,1):
   for cl,nm,origin in [(18,25,255),(18,26,255),(6,30,10),(6,47,10),(6,42,10),(6,30,4),(6,47,9),(6,28,10),(10,30,255),(18,13,255)]:
    for weapon in (0,9,255):
     for kind in ('gfx','anim'):
      mem={0x78d+side:origin,0x75f:weapon};putword(mem,0x1012+side,cl);putword(mem,0x763+side,nm);putword(mem,0x17,cl);putword(mem,3,0x89fe if side else 0x7afe);putword(mem,0x15,32 if cl==18 else 14)
      caller=(0xe8eb if side else 0xe815) if kind=='gfx' else (0xf345 if side else 0xf31e)
      p=Machine(pointer(kind),caller=caller,mem=mem,p=0x4d);dest=p.run();ok=weapon==0 and ((cl==18 and nm in (25,26)) or (cl==6 and nm in (30,47,42) and origin==10))
      self.assertEqual(dest,(0x86ea04 if kind=='gfx' else 0x86f431) if ok else b.bus(0x3c1000 if kind=='gfx' else 0x3c2000));self.assertEqual(p.stack,[caller&255,caller>>8]);self.assertEqual(p.p&0x7d,0x4d)

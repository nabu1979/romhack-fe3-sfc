import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from test_dismounted_builder import Machine,putword
from build_archer_experimental import selector,gfxselector,TARGETS,GFX
import build_hair_patch as m
class Scope(unittest.TestCase):
 def test_palette_all_pairs(self):
  code=selector();accepted={(n,c):i for n,c,i in TARGETS}
  for name in range(256):
   for cl in range(256):
    machine=Machine(code,a=0xab00|cl,x=0xcd00|name);target=machine.run();yes=(name,cl) in accepted
    self.assertEqual(target==0x86e6e8,yes);self.assertEqual(machine.a,accepted[(name,cl)] if yes else 0xab00|cl);self.assertEqual(machine.x,0xcd00|name);self.assertEqual(machine.stack,[0x15,0xe8])
 def test_gfx_scope(self):
  for ret,side in [(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1),(0x9999,0)]:
   for name in range(256):
    for cl in (11,12,14,255):
     mem={};putword(mem,0x17,cl);putword(mem,0x1012+side,cl);putword(mem,0x763+side,name);v=Machine(gfxselector(),a=123,x=cl*3,p=0x4d,caller=ret,mem=mem);target=v.run();yes=ret!=0x9999 and cl==11 and name in (12,20)
     self.assertEqual(target==0x86ea04,yes);self.assertEqual(v.stack,[ret&255,ret>>8]);self.assertEqual(v.x,cl*3)
     if yes:self.assertEqual(v.read(0x71)|v.mem[0x73]<<16,m.bus(GFX))

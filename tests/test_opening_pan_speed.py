import sys,unittest,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import add_opening_pan_speed as p
class TestPan(unittest.TestCase):
 def test_hook_model_exhaustive(self):
  # Execute emitted 8-bit accumulator instructions, including relative branches.
  for held in (0,0x80):
   for remaining in range(0,17,2):
    for active in (0,1):
     mem={0x125:held,0x8de:active,0x8e8:remaining,0x8ea:2};a=0x12;stack=[];pc=0;z=c=False;code=p.hook()
     while code[pc]!=0x5c:
      op=code[pc];pc+=1
      if op==0x08:stack.append((z,c))
      elif op==0x48:stack.append(a)
      elif op==0x68:a=stack.pop();z=a==0
      elif op==0x28:z,c=stack.pop()
      elif op in (0xad,0x8d,0xcd):
       addr=int.from_bytes(code[pc:pc+2],'little');pc+=2
       if op==0xad:a=mem[addr];z=a==0
       elif op==0x8d:mem[addr]=a
       else:c=a>=mem[addr];z=a==mem[addr]
      elif op in (0xa9,0x29):
       v=code[pc];pc+=1;a=v if op==0xa9 else a&v;z=a==0
      elif op in (0xf0,0xb0,0x80):
       v=code[pc];pc+=1
       if op==0x80 or (op==0xf0 and z) or (op==0xb0 and c):pc+=v if v<128 else v-256
      else:raise AssertionError(hex(op))
     want=min(8,remaining) if held and active else (8 if held else 2)
     self.assertEqual(mem[0x8ea],want);self.assertEqual(a,0x12);self.assertFalse(stack)
 def test_signatures_and_diff(self):
  path=Path(os.environ.get('FE3_CURRENT_ROM','/nonexistent/private-base.sfc'))
  if not path.exists():self.skipTest('private base absent')
  b=path.read_bytes();o,r=p.build(b);allowed=set(range(p.HOOK_PC,p.HOOK_PC+4))|set(range(p.CODE_PC,p.CODE_PC+len(p.hook())))|set(range(0x7fdc,0x7fe0))
  self.assertEqual(len(o),len(b));self.assertTrue(all(i in allowed for i,(a,c) in enumerate(zip(b,o)) if a!=c))
  with self.assertRaises(ValueError):p.build(o)
if __name__=='__main__':unittest.main()

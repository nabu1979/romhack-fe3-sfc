import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import toggle_y_battle_animation as t

def execute(phase,held,marker,option):
 code=t.option_hook();mem={0x7d3:phase,0x125:held,0x1006:marker,0x7f4412:option};pc=0;a=0;z=False
 for _ in range(50):
  op=code[pc];pc+=1
  if op in (0xad,0x29,0x89,0x09):
   v=int.from_bytes(code[pc:pc+2],'little');pc+=2
   if op==0xad:a=mem[v]
   elif op==0x29:a&=v
   elif op==0x09:a|=v
   z=(a&v)==0 if op==0x89 else a==0
  elif op==0x3a:a=(a-1)&65535;z=a==0
  elif op==0xaf:
   v=int.from_bytes(code[pc:pc+3],'little');pc+=3;a=mem[v];z=a==0
  elif op in (0xd0,0xf0):
   n=int.from_bytes(code[pc:pc+1],'little',signed=True);pc+=1
   if (op==0xf0)==z:pc+=n
  elif op==0x82:
   n=int.from_bytes(code[pc:pc+2],'little',signed=True);pc+=2;pc+=n
  elif op==0x6b:return a
  else:raise AssertionError(hex(op))
 raise AssertionError('no return')
class ToggleTests(unittest.TestCase):
 def test_all_option_words(self):
  for option in range(65536):
   expected=option&~6 if option&6 else option|t.REAL_BITS
   self.assertEqual(execute(0,0,128,option),expected)
   self.assertEqual(execute(1,0x4000,0,option),expected)
   self.assertEqual(execute(0,0x4000,0,option),option)
   self.assertEqual(execute(1,0,128,option),option)
 def test_repeated_calls_do_not_retain_toggle(self):
  for option in (0,2,4):
   for phase in (0,1):
    self.assertEqual(execute(phase,0,0,option),option)
    execute(phase,0x4000,128,option)
    self.assertEqual(execute(phase,0,0,option),option)
 def test_invalid_base(self):
  with self.assertRaises(ValueError):t.build(bytes(0x400000))
if __name__=='__main__':unittest.main()

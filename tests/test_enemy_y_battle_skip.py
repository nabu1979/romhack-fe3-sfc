import hashlib
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import add_enemy_y_battle_skip as e

# Deliberately small 16-bit executor for the emitted read/branch-only hook.
# This does not substitute for full-game emulator testing.
def execute(code,phase,held,marker,option):
 memory={0x7d3:phase,0x125:held,0x1006:marker,0x7f4412:option}
 pc=0;a=0;z=False
 for _ in range(50):
  op=code[pc];pc+=1
  if op in (0xad,0x29,0xc9):
   v=int.from_bytes(code[pc:pc+2],'little');pc+=2
   if op==0xad:a=memory[v];z=a==0
   elif op==0x29:a&=v;z=a==0
   else:z=a==v
  elif op==0x3a:a=(a-1)&0xffff;z=a==0
  elif op==0xaf:
   v=int.from_bytes(code[pc:pc+3],'little');pc+=3;a=memory[v];z=a==0
  elif op in (0xd0,0xf0):
   offset=int.from_bytes(code[pc:pc+1],'little',signed=True);pc+=1
   if (op==0xf0)==z:pc+=offset
  elif op==0x82:
   offset=int.from_bytes(code[pc:pc+2],'little',signed=True);pc+=2;pc+=offset
  elif op==0x6b:return a
  else:raise AssertionError(hex(op))
 raise AssertionError('hook failed to return')

class EnemyYTests(unittest.TestCase):
 def test_full_hook_matrix(self):
  for phase in (0,1,2,0xff,0x0101):
   for held in (0,0x4000,0x4080,0x8000,0x80):
    for marker in (0,1,2,0x80,0x180):
     for option in (0,2,4,0xa5f7):
      # The phase is a byte; neighboring byte must not affect it.
      off=bool(held&0x4000) if phase&0xff==1 else bool(marker&0x80)
      expected=option&0xfff9 if off else option
      self.assertEqual(execute(e.option_hook(),phase,held,marker,option),expected)
 def test_no_memory_writes_or_input_consumption(self):
  # Executor rejects all store opcodes. Every hook route terminates and returns
  # the original option except its animation bits; matrix exercises all paths.
  self.assertLessEqual(len(e.option_hook()),0x100)
 def test_wrong_base(self):
  with self.assertRaisesRegex(ValueError,'exact'):e.build(bytes(0x400000))
 def test_boundaries_and_occupied_guard(self):
  b=bytearray(b'\xff'*0x400000);old=e.player.option_hook();b[e.CODE_PC:e.CODE_PC+len(old)]=old
  sha=e.BASE_SHA256
  try:
   e.BASE_SHA256=hashlib.sha256(b).hexdigest();o,r=e.build(bytes(b))
   allowed=set(range(e.CODE_PC,e.CODE_PC+len(e.option_hook())))|set(range(0x7fdc,0x7fe0))
   self.assertEqual(len(o),len(b));self.assertTrue(all(i in allowed for i in range(len(b)) if b[i]!=o[i]))
   self.assertFalse(r['persistent_option_writes']);self.assertTrue(r['player_Y_confirmation_preserved'])
   b[e.CODE_PC+len(old)]=0;e.BASE_SHA256=hashlib.sha256(b).hexdigest()
   with self.assertRaisesRegex(ValueError,'occupied'):e.build(bytes(b))
  finally:e.BASE_SHA256=sha
if __name__=='__main__':unittest.main()

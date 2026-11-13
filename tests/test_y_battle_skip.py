import sys,hashlib,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import add_y_battle_skip as y
class YSkipTests(unittest.TestCase):
 def test_original_flags_are_returned_without_store(self):
  b=y.option_hook();self.assertIn(bytes.fromhex('af12447f'),b);self.assertIn(bytes.fromhex('29f9ff'),b)
  self.assertNotIn(bytes.fromhex('8f12447f'),b)
 def test_input_accepts_a_or_y(self):
  b=y.input_hook();self.assertIn(bytes.fromhex('898040'),b);self.assertIn(bytes.fromhex('290040'),b)
  self.assertIn(bytes.fromhex('8d0610'),b)
 def test_base_guard(self):
  with self.assertRaisesRegex(ValueError,'exact v11'):y.build(bytes(0x400000))
 def test_build_boundaries_and_reserved_area(self):
  b=bytearray(b'\xff'*0x400000);b[y.INPUT_PC:y.INPUT_PC+6]=bytes.fromhex('ad2701898000');b[y.OPTION_PC:y.OPTION_PC+4]=bytes.fromhex('af12447f')
  old=y.BASE_SHA256;y.BASE_SHA256=hashlib.sha256(b).hexdigest()
  try:
   o,r=y.build(bytes(b));allowed=set(range(y.INPUT_PC,y.INPUT_PC+6))|set(range(y.OPTION_PC,y.OPTION_PC+4))|set(range(y.CODE_PC,y.CODE_PC+len(y.input_hook())))|set(range(y.OPTION_CODE_PC,y.OPTION_CODE_PC+len(y.option_hook())))|set(range(0x7fdc,0x7fe0))
   self.assertTrue(all(i in allowed for i in range(len(b)) if b[i]!=o[i]));self.assertFalse(r['persistent_option_writes'])
   b[y.CODE_PC]=0;y.BASE_SHA256=hashlib.sha256(b).hexdigest()
   with self.assertRaisesRegex(ValueError,'not empty'):y.build(bytes(b))
  finally:y.BASE_SHA256=old
if __name__=='__main__':unittest.main()

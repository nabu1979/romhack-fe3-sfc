import hashlib,os,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import add_opening_and_preparation_controls as m
@unittest.skipUnless(os.getenv('FE3_CURRENT_ROM'),'FE3_CURRENT_ROM not provided')
class TestIntegrated(unittest.TestCase):
 def test_combined(self):
  base=Path(os.environ['FE3_CURRENT_ROM']).read_bytes();out,r=m.build(base)
  self.assertEqual(hashlib.sha256(out).hexdigest(),m.OUTPUT_SHA256)
  allowed=set(range(0x7fdc,0x7fe0))|set(range(m.opening.HOOK_PC,m.opening.HOOK_PC+4))|set(range(m.opening.CODE_PC,m.opening.CODE_PC+len(m.opening.hook())))|set(range(0x18c79,0x18c7f))|set(range(0x18c46,0x18c4c))|set(range(m.prep.CODE_PC,m.prep.CODE_PC+len(m.prep.cycle())))|set(range(m.prep.DISPATCH_PC,m.prep.DISPATCH_PC+len(m.prep.dispatch())))
  self.assertTrue(all(i in allowed for i,(a,b) in enumerate(zip(base,out)) if a!=b))
  self.assertEqual(len(out),len(base))
  self.assertEqual(int.from_bytes(out[0x7fde:0x7fe0],'little'),sum(out)&65535)
  with self.assertRaises(ValueError):m.build(out)
  invalid=bytearray(base);invalid[0]+=1
  with self.assertRaises(ValueError):m.build(invalid)

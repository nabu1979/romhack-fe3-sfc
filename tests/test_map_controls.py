import sys,unittest,hashlib
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import add_map_controls as c
class IntegrationTests(unittest.TestCase):
 def test_composed_boundaries_and_guards(self):
  b=bytearray(b'\xff'*0x400000)
  old=c.enemy.player.option_hook();p=c.enemy.CODE_PC;b[p:p+len(old)]=old
  b[c.lr.INPUT_PC:c.lr.INPUT_PC+6]=bytes.fromhex('ad2901890040')
  b[c.preview.INPUT_PC:c.preview.INPUT_PC+8]=bytes.fromhex('898000f00382a200')
  b[c.preview.DISPATCH_PC:c.preview.DISPATCH_PC+6]=bytes.fromhex('adeb0829ff00')
  with patch.object(c.enemy,'BASE_SHA256',hashlib.sha256(b).hexdigest()):
   out,r=c.build(bytes(b))
  regions=[(c.enemy.CODE_PC,len(c.enemy.option_hook())),(c.lr.INPUT_PC,6),(c.lr.CODE_PC,len(c.lr.hook())),(c.preview.INPUT_PC,8),(c.preview.DISPATCH_PC,6),(c.preview.CODE_PC,len(c.preview.code()[0])),(0x7fdc,4)]
  allowed={i for p,n in regions for i in range(p,p+n)}
  self.assertTrue(all(i in allowed for i,(x,y)in enumerate(zip(b,out))if x!=y))
  self.assertEqual(len(out),len(b));self.assertEqual(len(r['steps']),3)
  with self.assertRaises(ValueError):c.build(out)
 def test_unknown_base_rejected(self):
  with self.assertRaises(ValueError):c.build(bytes(0x400000))
if __name__=='__main__':unittest.main()

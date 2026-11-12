import os,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from reencode_original_tokens import reencode
from inspect_rom import decompress
from inspect_pegasus_frames import pc,readptr
from inspect_archer_hair import derive
from build_dismounted_patch import set_pixel
class Tokens(unittest.TestCase):
 @unittest.skipUnless(os.environ.get('FE3_ROM'),'FE3_ROM required')
 def test_hunter_original_structure(self):
  b=Path(os.environ['FE3_ROM']).read_bytes();p=pc(readptr(b,0xa88b3,11));g,n=decompress(b,p);new=bytearray(g)
  for q in derive(b,11)['hair_pixels']:
   if q['index']==15:set_pixel(new,q['tile'],q['x'],q['y'],4)
  encoded,r=reencode(b,p,new);self.assertEqual(len(encoded),n);self.assertEqual(decompress(encoded,0)[0],new);self.assertEqual(r['commands'],480)

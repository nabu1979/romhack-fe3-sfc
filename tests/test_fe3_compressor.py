import unittest,sys,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from compress_fe3 import compress
from inspect_rom import decompress
class Codec(unittest.TestCase):
 def test_roundtrip(self):
  for n in (0,1,2,31,32,33,255,1023,1024,1025,7680):
   for data in (bytes(n),bytes(i%256 for i in range(n)),random.Random(n).randbytes(n)):
    packed=compress(data);self.assertEqual(decompress(packed,0)[0],data)

import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from inspect_rom import decompress,portrait_image
class CompressionTests(unittest.TestCase):
 def test_literals(self):self.assertEqual(decompress(bytes([2,1,2,3,255]),0),(bytes([1,2,3]),5))
 def test_repeat(self):self.assertEqual(decompress(bytes([0x23,7,255]),0)[0],bytes([7]*4))
 def test_alternating(self):self.assertEqual(decompress(bytes([0x44,1,2,255]),0)[0],bytes([1,2,1,2,1]))
 def test_increment(self):self.assertEqual(decompress(bytes([0x62,254,255]),0)[0],bytes([254,255,0]))
 def test_backref_overlap(self):self.assertEqual(decompress(bytes([0,3,0x82,0,0,255]),0)[0],bytes([3]*4))
 def test_inverted(self):self.assertEqual(decompress(bytes([0,3,0xa0,0,0,255]),0)[0],bytes([3,252]))
 def test_relative(self):self.assertEqual(decompress(bytes([0,3,0xc2,1,255]),0)[0],bytes([3]*4))
 def test_long_repeat(self):self.assertEqual(len(decompress(bytes([0xe4,32,7,255]),0)[0]),33)
 def test_invalid_ref(self):
  with self.assertRaises(ValueError):decompress(bytes([0x80,0,0,255]),0)
class PortraitTests(unittest.TestCase):
 def test_original_oam_layout(self):
  data=bytearray(2048)
  for t in range(64):
   for y in range(8):
    for p in range(4):data[t*32+(p//2)*16+y*2+p%2]=255 if (t%16)>>p&1 else 0
  im=portrait_image(data)
  self.assertEqual(im.size,(48,64))
  for row,start in enumerate((0,16,32,48,6,22,38,54)):
   for col in range(6):self.assertEqual(im.getpixel((col*8,row*8)),(start+col)%16)
if __name__=='__main__':unittest.main()

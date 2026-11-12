import os,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build_hair_patch import selector,NAMES,build,checksum,bus,ips_patch

def execute(code,a,x):
 """Minimal independent 16-bit opcode evaluator, stops at a long jump."""
 p=0;stack=[];zero=False
 for step in range(100):
  op=code[p];p+=1
  if op==0x48:stack.append(a)
  elif op==0x68:a=stack.pop();zero=a==0
  elif op==0x8a:a=x;zero=a==0
  elif op in (0x29,0xc9,0xa9):
   n=int.from_bytes(code[p:p+2],'little');p+=2
   if op==0x29:a&=n;zero=a==0
   elif op==0xc9:zero=a==n
   else:a=n;zero=a==0
  elif op in (0xd0,0xf0,0x80):
   n=code[p];p+=1;n=n-256 if n>=128 else n
   if op==0x80 or (op==0xf0 and zero) or (op==0xd0 and not zero):p+=n
  elif op==0x5c:return int.from_bytes(code[p:p+3],'little'),a,x,stack
  else:raise AssertionError(f'unknown opcode {op:x}')
 raise AssertionError('no exit')

def apply_ips(source,patch):
 assert patch[:5]==b'PATCH'
 b=bytearray(source);p=5
 while patch[p:p+3]!=b'EOF':
  off=int.from_bytes(patch[p:p+3],'big');n=int.from_bytes(patch[p+3:p+5],'big');p+=5
  if n:data=patch[p:p+n];p+=n
  else:
   n=int.from_bytes(patch[p:p+2],'big');data=bytes([patch[p+2]])*n;p+=3
  if len(b)<off+n:b.extend(b'\0'*(off+n-len(b)))
  b[off:off+n]=data
 size=int.from_bytes(patch[p+3:p+6],'big')
 return bytes(b[:size])

class SelectorTests(unittest.TestCase):
 def test_ips_rle_and_literals(self):
  original=b'abcde'*10;modified=original[:20]+b'Z'+original[21:]+b'\xff'*200000+b'payload'
  self.assertEqual(apply_ips(original,ips_patch(original,modified)),modified)

 def test_all_character_class_pairs(self):
  entries=[(n,66+i) for i,n in enumerate(NAMES)];code=selector(entries)
  expected={NAMES[n]:ix for n,ix in entries}
  for cls in range(256):
   for name in range(256):
    target,a,x,stack=execute(code,cls,name)
    if cls==9 and name in expected:
     self.assertEqual((target,a,x,stack),(0x86e6e8,expected[name],name,[]))
    else:
     # At original+5, original PHA/TXA/AND have already executed.
     self.assertEqual((target,a,x,stack),(0x86e6c8,name,name,[cls]))
 def test_nonzero_high_bytes_still_select(self):
  self.assertEqual(execute(selector([('palla',66)]),0x1209,0x232f),(0x86e6e8,66,0x232f,[]))
 def test_nonzero_high_class_bits_preserved_on_fallback(self):
  self.assertEqual(execute(selector([('palla',66)]),0x1208,0x232f),(0x86e6c8,0x2f,0x232f,[0x1208]))
 def test_bus_mapping(self):
  self.assertEqual(bus(0x300000),0xe08000);self.assertEqual(bus(0x300100),0xe08100)
 def test_checksum(self):
  b=bytearray(b'\xff'*0x400000);checksum(b)
  v=int.from_bytes(b[0x7fde:0x7fe0],'little');self.assertEqual(sum(b)&65535,v)
  self.assertEqual(v^int.from_bytes(b[0x7fdc:0x7fde],'little'),65535)
 def test_wrong_rom_rejected(self):
  with self.assertRaises(ValueError):build(b'no ROM',{})
 @unittest.skipUnless(os.environ.get('FE3_ROM'),'set FE3_ROM to supplied Rev1 for binary validation')
 def test_real_rom_only_allowed_changes(self):
  b=Path(os.environ['FE3_ROM']).read_bytes()
  o,r=build(b,{'hair_indices':[1,2,3,65,66,67],'characters':{n:{'1':1234,'2':2345,'3':3456,'65':4567,'66':5678,'67':6789} for n in NAMES}})
  allowed=set(range(0x7fdc,0x7fe0))|set(range(0x366b1,0x366b4))|set(range(0x366b7,0x366ba))|set(range(0x366c3,0x366c8))
  self.assertTrue(set(r['modified_original_offsets'])<=allowed)
  self.assertEqual(len(o),0x400000)
  self.assertEqual(apply_ips(b,ips_patch(b,o)),o)
  original=b[0x214ff1:0x2150f1]
  for i in range(3):
   pal=o[0x300200+i*256:0x300300+i*256]
   self.assertEqual(pal[:2],original[:2]);self.assertEqual(pal[8:130],original[8:130]);self.assertEqual(pal[136:],original[136:])
  self.assertEqual(o[0x300100:0x3001c6],b[0xa87de:0xa88a4])
if __name__=='__main__':unittest.main()

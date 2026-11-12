import os,sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build_dismounted_patch import pointer_hook,combined_selector,literal_compress,build
from inspect_rom import decompress

class Machine:
 def __init__(self,code,a=0,x=0,p=0,caller=0xe815,mem=None):
  self.code=code;self.a=a;self.x=x;self.p=p;self.stack=[caller&255,caller>>8];self.mem=dict(mem or {});self.pc=0
 def nz(self):self.p=(self.p&~0x82)|(0x80 if self.a&0x8000 else 0)|(2 if self.a==0 else 0)
 def word(self):v=int.from_bytes(self.code[self.pc:self.pc+2],'little');self.pc+=2;return v
 def read(self,addr):return self.mem.get(addr,0)|(self.mem.get(addr+1,0)<<8)
 def run(self):
  for _ in range(300):
   op=self.code[self.pc];self.pc+=1
   if op==0x08:self.stack.insert(0,self.p)
   elif op==0x28:self.p=self.stack.pop(0)
   elif op==0x48:self.stack[:0]=[self.a&255,self.a>>8]
   elif op==0x68:self.a=self.stack.pop(0)|self.stack.pop(0)<<8;self.nz()
   elif op==0x8a:self.a=self.x;self.nz()
   elif op==0xa3:
    offset=self.code[self.pc];self.pc+=1;self.a=self.stack[offset-1]|self.stack[offset]<<8;self.nz()
   elif op in (0xa9,0x29,0xc9):
    v=self.word()
    if op==0xa9:self.a=v;self.nz()
    elif op==0x29:self.a&=v;self.nz()
    else:
     result=(self.a-v)&65535;self.p=(self.p&~0x83)|(self.a>=v)|(2 if result==0 else 0)|(0x80 if result&0x8000 else 0)
   elif op in (0xa5,0xad,0xbf):
    if op==0xa5:addr=self.code[self.pc];self.pc+=1
    elif op==0xad:addr=self.word()
    else:addr=int.from_bytes(self.code[self.pc:self.pc+3],'little')+self.x;self.pc+=3
    self.a=self.read(addr);self.nz()
   elif op==0x85:
    addr=self.code[self.pc];self.pc+=1;self.mem[addr]=self.a&255;self.mem[addr+1]=self.a>>8
   elif op in (0xd0,0xf0,0x90,0xb0):
    n=self.code[self.pc];self.pc+=1;n=n-256 if n>127 else n
    if (op==0xf0 and self.p&2) or (op==0xd0 and not self.p&2) or (op==0xb0 and self.p&1) or (op==0x90 and not self.p&1):self.pc+=n
   elif op==0x82:
    n=self.word();self.pc+=n-65536 if n>32767 else n
   elif op==0x5c:return int.from_bytes(self.code[self.pc:self.pc+3],'little')
   else:raise AssertionError(hex(op))
  raise AssertionError('runaway')

def putword(mem,addr,v):mem[addr]=v&255;mem[addr+1]=v>>8
class DismountedTests(unittest.TestCase):
 def test_all_weapon_pairs_three_hook_consistency(self):
  palette=combined_selector();gfx=pointer_hook('gfx',{'gfx':0xe28000});anim=pointer_hook('anim',{14:0xe2d000,15:0xe2f000});accepted=0
  for right in range(256):
   for left in range(256):
    mem={0x075f:right,0x0760:left};putword(mem,0x1012,0x1206);putword(mem,0x0763,0x232f);putword(mem,0x17,6);putword(mem,0x15,14);putword(mem,3,0x7afe)
    expected=right<=0x28 and right!=9 and left<=0x28 and left!=9
    m=Machine(palette,a=0x1206,x=0x232f,mem=mem);target=m.run();self.assertEqual(target==0x86e6e8,expected)
    g=Machine(gfx,x=18,caller=0xe815,mem=mem);g.run();self.assertEqual((g.read(0x71)|(g.mem[0x73]<<16))==0xe28000,expected)
    a=Machine(anim,x=42,caller=0xf31e,mem=mem);a.run();self.assertEqual((a.read(0x71)|(a.mem[0x73]<<16))==0xe2d000,expected)
    # Mounted class09 remains functional even when the class06 gate rejects.
    m=Machine(palette,a=0x1209,x=0x232f,mem=mem);self.assertEqual(m.run(),0x86e6e8);self.assertEqual(m.a,66)
    accepted+=expected
  self.assertEqual(accepted,1600)
 def test_left_target_magic_either_side_and_unknown(self):
  gcode=pointer_hook('gfx',{'gfx':0xe28000});acode=pointer_hook('anim',{14:0xe2d000,15:0xe2f000})
  for right,left in [(0,0),(9,0),(0,9),(255,0),(0,255),(0x28,0x28),(0x29,0)]:
   mem={0x075f:right,0x0760:left};putword(mem,0x1013,0x1206);putword(mem,0x0764,0x232f);putword(mem,0x17,6);putword(mem,0x15,14);putword(mem,3,0x89fe)
   ok=right<=0x28 and right!=9 and left<=0x28 and left!=9
   for code,caller,x,pointer in [(gcode,0xe8eb,18,0xe28000),(acode,0xf345,42,0xe2d000)]:
    m=Machine(code,caller=caller,x=x,p=0x4d,mem=mem);m.run()
    self.assertEqual((m.read(0x71)|(m.mem[0x73]<<16))==pointer,ok);self.assertEqual(m.stack,[caller&255,caller>>8]);self.assertEqual(m.p&0x7d,0x4d)
 def test_literal_codec(self):
  for n in [0,1,31,32,33,7680,16384]:
   data=bytes((i*17)&255 for i in range(n));self.assertEqual(decompress(literal_compress(data),0)[0],data)
 def test_gfx_all_names_sides_and_flags(self):
  code=pointer_hook('gfx',{'gfx':0xe28000})
  for ret,side in [(0xe815,0),(0xe85c,0),(0xe8eb,1),(0xe932,1),(0x9999,0)]:
   for name in range(256):
    for initialp in (0,1,0x4c,0x4d):
     mem={};putword(mem,0x17,6);putword(mem,0x15,0x4000);putword(mem,0x1012+side,0x1206);putword(mem,0x0763+side,0x2300|name)
     for i,b in enumerate(bytes.fromhex('b8 f9 c3')):mem[0x9588b3+18+i]=b
     m=Machine(code,x=18,p=initialp,caller=ret,mem=mem);target=m.run()
     expected=0xe28000 if ret!=0x9999 and name in (0x2f,0x1c,0x2a) else 0xc3f9b8
     self.assertEqual(target,0x86ea04);self.assertEqual(m.read(0x71)|(m.mem[0x73]<<16),expected)
     self.assertEqual(m.a,expected&65535);self.assertEqual(m.x,18);self.assertEqual(m.stack,[ret&255,ret>>8]);self.assertEqual(m.p&0x7d,initialp&0x7d)
     self.assertEqual(m.read(0x15),0x4000);self.assertEqual(m.read(0x17),6)
 def test_anim_context_and_index(self):
  code=pointer_hook('anim',{14:0xe2d000,15:0xe2f000})
  for ret,side in [(0xf31e,0),(0xf345,1),(0x9999,0)]:
   for index in (13,14,15,16):
    for name in (0x2f,0x1c,0x2a,1):
     for context in (0x7afe,0x89fe,0x1111):
      for cls in (6,9):
       mem={};putword(mem,0x15,index);putword(mem,3,context);putword(mem,0x1012+side,0x1200|cls);putword(mem,0x0763+side,0x2300|name)
       for i,b in enumerate(bytes.fromhex('f3 b5 c0')):mem[0x958ce9+index*3+i]=b
       m=Machine(code,x=index*3,p=0x4d,caller=ret,mem=mem);target=m.run()
       ok=ret!=0x9999 and index in (14,15) and name in (0x2f,0x1c,0x2a) and cls==6 and context==(0x7afe if side==0 else 0x89fe)
       expected={14:0xe2d000,15:0xe2f000}[index] if ok else 0xc0b5f3
       self.assertEqual(target,0x86f431);self.assertEqual(m.read(0x71)|(m.mem[0x73]<<16),expected);self.assertEqual(m.a,expected&65535)
       self.assertEqual(m.stack,[ret&255,ret>>8]);self.assertEqual(m.p&0x7d,0x4d);self.assertEqual(m.read(3),context)
 def test_combined_all_pairs(self):
  code=combined_selector()
  for cls in range(256):
   for name in range(256):
    m=Machine(code,a=0x1200|cls,x=0x2300|name);target=m.run()
    if cls in (6,9) and name in (0x2f,0x1c,0x2a):
     ix=(66 if cls==9 else 69)+(0x2f,0x1c,0x2a).index(name)
     self.assertEqual((target,m.a,m.stack),(0x86e6e8,ix,[0x15,0xe8]))
    else:self.assertEqual((target,m.a,m.stack),(0x86e6c8,name,[cls,0x12,0x15,0xe8]))
 @unittest.skipUnless(os.environ.get('FE3_ROM'),'FE3_ROM needed')
 def test_binary_build_and_static_rgb(self):
  root=Path(__file__).resolve().parents[1];cfg=json.loads((root/'config/dismounted-sisters-experimental.json').read_text());mc=json.loads((root/'config'/cfg['mounted_config']).read_text());manifest=json.loads((root/'docs/dismounted-remap-manifest.json').read_text());rom=Path(os.environ['FE3_ROM']).read_bytes();out,report=build(rom,mc,cfg['dismounted'],manifest)
  allowed=set(range(0x7fdc,0x7fe0))|set(range(0x366b1,0x366b4))|set(range(0x366b7,0x366ba))|set(range(0x366c3,0x366c8))|set(range(0x369f8,0x36a04))|set(range(0x37425,0x37431))
  self.assertTrue(set(report['modified_original_offsets'])<=allowed);self.assertEqual(len(report['hair_pixels']),32)
  for result in report['static_rgb_verification']:self.assertEqual(result['verification']['nonhair_rgb_differences'],0)
if __name__=='__main__':unittest.main()

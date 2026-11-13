import json,os,struct,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from add_additional_portrait_targets import *
from test_dismounted_builder import Machine,putword
class AdditionalPortraitTargets(unittest.TestCase):
 def test_scope(self):
  self.assertEqual({p for _,_,p,_,_,_ in TARGETS},{130,128,124,97,141,121,19})
  self.assertNotIn(4,{c for c,*_ in TARGETS});self.assertNotIn(45,{c for c,*_ in TARGETS})
  self.assertEqual([t for t in TARGETS if t[1]==31],[(24,31,141,77,101,None)])
 def test_palette_targets_and_exclusions(self):
  code=palette()
  for side in (0,1):
   for cl,nm in [(t[0],t[1]) for t in TARGETS]+[(4,19),(5,19),(3,19),(23,31),(24,28),(24,50),(17,13)]:
    for origin in (0,3,4,9,10,255):
     for weapon in (0,9,0x28,0x29,255):
      mem={0x78d+side:origin,0x75f:weapon};p=Machine(code,a=cl,x=nm,mem=mem);ret=0xe501 if side==0 else 0xe5d4;p.stack=[0xa6,0xe6,ret&255,ret>>8];saved=p.stack.copy();dest=p.run()
      matches=[idx for c,n,_,_,idx,ori in TARGETS if (c,n)==(cl,nm) and (ori is None or ori==origin)];ok=bool(matches) and (cl not in GATED or weapon<0x29 and weapon!=9)
      self.assertEqual(dest,0x86e6e8 if ok else m.bus(0x3d0000));self.assertEqual(p.a,matches[0] if ok else cl);self.assertEqual(p.stack,saved)
 def test_pointer_gates(self):
  for side in (0,1):
   for cl,nm in ((17,112),(18,112),(11,101),(14,101),(17,13),(4,19),(24,31)):
    for weapon in (0,9,255):
     for kind in ('gfx','anim'):
      mem={0x75f:weapon};putword(mem,0x1012+side,cl);putword(mem,0x763+side,nm);putword(mem,0x17,cl);putword(mem,3,0x89fe if side else 0x7afe);putword(mem,0x15,{17:30,18:32,11:24}.get(cl,0))
      caller=(0xe8eb if side else 0xe815) if kind=='gfx' else (0xf345 if side else 0xf31e);p=Machine(pointer(kind),caller=caller,mem=mem,p=0x4d);dest=p.run();ok=weapon==0 and ((cl,nm) in ((17,112),(18,112)) or kind=='gfx' and (cl,nm)==(11,101))
      self.assertEqual(dest,(0x86ea04 if kind=='gfx' else 0x86f431) if ok else m.bus(0x3d1000 if kind=='gfx' else 0x3d2000));self.assertEqual(p.stack,[caller&255,caller>>8]);self.assertEqual(p.p&0x7d,0x4d)
 @unittest.skipUnless(os.getenv('FE3_V10_ROM'),'set FE3_V10_ROM')
 def test_existing_assets_and_palette_hair_only(self):
  base=Path(os.environ['FE3_V10_ROM']).read_bytes();col=json.loads((ROOT/'config/additional-portrait-hair-colours.json').read_text());out,r=build(base,col)
  self.assertEqual(out[0x300000:0x3e0000],base[0x300000:0x3e0000]);self.assertEqual(out[0x40000:0x41000],base[0x40000:0x41000])
  for cl,nm,pid,src,idx,origin in TARGETS:
   a=pc(readptr(base,0x3d4000,src));b=pc(readptr(out,TABLE,idx));allowed={h+i for h in (0,64) for inds in ROLES[cl] for i in inds}
   for i in range(128):
    if i not in allowed:self.assertEqual(out[b+i*2:b+i*2+2],base[a+i*2:a+i*2+2])

 @unittest.skipUnless(os.getenv('FE3_ROM'),'set FE3_ROM')
 def test_verified_name_and_portrait_records(self):
  rom=Path(os.environ['FE3_ROM']).read_bytes();self.assertEqual(hashlib.sha256(rom).hexdigest(),m.SHA256)
  records=((0x40b28,0x70,130),(0x408d6,0x6e,128),(0x40a7b,0x69,124),(0x40d22,0x86,97),(0x409bb,0x65,121),(0x40658,31,31),(0x409ce,31,141),(0x403cd,19,19))
  reachable=set()
  for off in struct.unpack('<48H',rom[0x40000:0x40060]):
   pos=0x40000+off-0x8000
   while rom[pos]!=255:reachable.add(pos);pos+=19
  for pos,name,portrait in records:
   self.assertIn(pos,reachable);self.assertEqual(rom[pos+3],name);self.assertEqual(rom[pos+7],portrait)
 @unittest.skipUnless(os.getenv('FE3_ROM'),'set FE3_ROM')
 def test_saved_masks_reproduce_histograms(self):
  from collections import Counter
  from inspect_rom import decompress,portrait_image
  rom=Path(os.environ['FE3_ROM']).read_bytes();masks=json.loads((ROOT/'config/additional-portrait-hair-mask-pixels.json').read_text())['masks'];col=json.loads((ROOT/'config/additional-portrait-hair-colours.json').read_text())['characters']
  for pid,rows in masks.items():
   p=int(pid);im=portrait_image(decompress(rom,pc(readptr(rom,0x40eb0,p)))[0]);pal=struct.unpack_from('<16H',rom,0x2be800+32*p)
   hist=Counter(pal[im.getpixel((x,y))] for y,row in enumerate(rows) for x,v in enumerate(row) if v=='1')
   self.assertEqual(dict(hist),{int(c['bgr555'],16):c['pixels'] for c in col[pid]['counts']})

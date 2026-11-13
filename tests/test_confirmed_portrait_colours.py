import hashlib,json,os,struct,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from apply_confirmed_portrait_colours import build,TARGETS,ROLES,TABLE
from inspect_pegasus_frames import pc,readptr
class ConfirmedColours(unittest.TestCase):
 def test_scope_and_modes(self):
  colours=json.loads((ROOT/'config/confirmed-portrait-hair-colours.json').read_text())['characters']
  self.assertEqual(len(colours),17)
  self.assertEqual(set(p for p,_ in TARGETS.values()),set(map(int,colours)))
  self.assertNotIn(28,set(p for p,_ in TARGETS.values())) # Catria
  self.assertFalse(any(c in (3,4,10,45) for _,c in TARGETS.values()))
  for c in colours.values():
   self.assertEqual(c['main'],int(c['counts'][0]['bgr555'],16))
   self.assertGreater(c['mode_margin'],0)
 def test_wrong_base_rejected(self):
  with self.assertRaises(AssertionError):build(b'',{})
 @unittest.skipUnless(os.getenv('FE3_V9_ROM'),'set FE3_V9_ROM')
 def test_only_hair_and_checksum_change(self):
  b=Path(os.environ['FE3_V9_ROM']).read_bytes()
  data=json.loads((ROOT/'config/confirmed-portrait-hair-colours.json').read_text())
  o,r=build(b,data);allowed=set(range(0x7fdc,0x7fe0))
  for pid,(face,cl) in TARGETS.items():
   start=pc(readptr(b,TABLE,pid));vals=data['characters'][str(face)]
   for h in (0,64):
    for entries,key in zip(ROLES[cl],('shadow','main','highlight')):
     for i in entries:
      at=start+2*(h+i);allowed.update((at,at+1))
      self.assertEqual(struct.unpack_from('<H',o,at)[0],vals[key])
  self.assertEqual(len(o),len(b))
  self.assertTrue(all(i in allowed for i,(a,z) in enumerate(zip(b,o)) if a!=z))

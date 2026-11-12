import unittest,os,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from inspect_pegasus_frames import frames
from build_mercenary_split_buffers import build as merc
from build_hero_split_buffers import build as hero
class Layout(unittest.TestCase):
 @unittest.skipUnless(os.environ.get('FE3_ROM'),'FE3_ROM required')
 def test_engine_compact_layout(self):
  root=Path(__file__).resolve().parents[1];b=Path(os.environ['FE3_ROM']).read_bytes();cs=json.loads((root/'config/mercenary-hair-proposed.json').read_text())['characters']
  for fn,key in [(merc,'colours'),(hero,'hero_colours')]:
   for name in cs:
    if key not in cs[name]:continue
    _,anims,_,_=fn(b,cs[name][key])
    for raw in anims.values():
     base,fs=frames(raw);pos=base+len(fs)*2
     for f in fs:self.assertEqual(f['offset'],pos);pos=f['end']
     self.assertEqual(pos,len(raw)-1)

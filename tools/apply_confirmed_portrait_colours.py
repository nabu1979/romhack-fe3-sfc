#!/usr/bin/env python3
"""Apply the owner-approved portrait-mode gallery colours to normal-layout v9.
No selector, graphics, animation or roster changes.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from inspect_pegasus_frames import pc,readptr
import build_hair_patch as m

EXPECTED='d4339da124da93fd54e3b834f15abe37c056317b593a2464df59d461253fe0fb'
TABLE=0x3d4000
# Palette: (portrait, rendering class). IDs are decimal, not hex.
TARGETS={66:(47,9),68:(42,9),69:(47,6),71:(42,6),72:(50,22),
 73:(13,17),74:(18,17),75:(13,18),76:(18,18),77:(50,24),
 78:(25,17),79:(26,17),80:(38,18),81:(12,11),82:(32,12),
 83:(20,14),84:(20,11),85:(117,6),86:(4,5),87:(22,5),
 88:(118,5),89:(119,5),90:(25,18),91:(26,18),92:(12,14),93:(30,6)}
# Only these already-separated palette entries are hair. Keep object geometry.
ROLES={9:([1],[2],[3]),6:([17],[18],[31]),17:([25],[24],[23]),
 18:([30],[26],[]),22:([],[10],[]),24:([],[10],[]),
 11:([9],[4],[10]),14:([9],[8],[15]),12:([9],[8],[15]),5:([9],[8],[])}
def build(base,colours):
 assert hashlib.sha256(base).hexdigest()==EXPECTED,'v9 hash mismatch'
 o=bytearray(base);allowed=set();records=[]
 for palette,(portrait,cl) in TARGETS.items():
  offset=pc(readptr(base,TABLE,palette));c=colours['characters'][str(portrait)]
  assert c['main']==int(c['counts'][0]['bgr555'],16)
  indices=[]
  for half in (0,64):
   for entries,key in zip(ROLES[cl],('shadow','main','highlight')):
    for i in entries:
     at=offset+(half+i)*2;allowed.update((at,at+1))
     struct.pack_into('<H',o,at,c[key]);indices.append(half+i)
  records.append(dict(palette=palette,portrait=portrait,rendering_class=cl,main=c['main'],hair_indices=indices))
 m.checksum(o);allowed.update(range(0x7fdc,0x7fe0))
 changed=[i for i,(a,b) in enumerate(zip(base,o)) if a!=b]
 assert set(changed)<=allowed
 return bytes(o),dict(base_sha256=EXPECTED,sha256=hashlib.sha256(o).hexdigest(),
  changed_bytes=len(changed),nonhair_or_code_changed_bytes=0,palettes=records,
  approval_source='Slack 1794536177.224939: とても良くなった。確定でよい',
  limitations=['Approved static gallery colours, not a full playthrough proof.',
  'Existing physical-only selectors and load timing limitations unchanged.'])
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('base');a.add_argument('--colours',default=str(Path(__file__).resolve().parents[1]/'config/confirmed-portrait-hair-colours.json'));a.add_argument('--out',required=True);a.add_argument('--report',required=True);v=a.parse_args()
 assert Path(v.out).resolve()!=Path(v.base).resolve()
 o,r=build(Path(v.base).read_bytes(),json.loads(Path(v.colours).read_text()))
 Path(v.out).write_bytes(o);Path(v.report).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')

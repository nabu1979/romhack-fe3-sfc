#!/usr/bin/env python3
"""Read-only, unadopted candidate inventory from eight verified Rev1 records.
Table reachability is NOT proof a record executes in a particular playthrough.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from inspect_battle_palettes import SHA256
# name, Japanese name, source record, class, unit ID, name ID, portrait ID.
CANDIDATES=[
 ('gordin','ゴードン',0x400bf,0x0d,0x06,0x06,0x06),
 ('ogma','オグマ',0x401f0,0x11,0x0d,0x0d,0x0d),
 ('barst','バーツ',0x40229,0x01,0x0b,0x0b,0x0b),
 ('julian','ジュリアン',0x402e8,0x13,0x0f,0x0f,0x0f),
 ('navarre','ナバール',0x4030e,0x11,0x12,0x12,0x12),
 ('merric','マリク',0x403a7,0x19,0x11,0x11,0x11),
 ('linde','リンダ',0x40658,0x17,0x1f,0x1f,0x1f),
 ('jeorge','ジョルジュ',0x4066b,0x0c,0x20,0x20,0x20),
]
def inspect(rom):
 if hashlib.sha256(rom).hexdigest()!=SHA256:raise ValueError('verified Japanese Rev1 required')
 reachable={}
 for ix,ptr in enumerate(struct.unpack('<48H',rom[0x40000:0x40060])):
  start=0x40000+ptr-0x8000;p=start
  for _ in range(256):
   if rom[p]==255:break
   reachable.setdefault(p,[]).append({'pointer_table_index':ix,'block_start_pc':f'{start:06x}'})
   p+=19
  else:raise ValueError('unit record block has no terminator')
 out=[]
 for name,jp,off,cls,unit,nid,pid in CANDIDATES:
  r=rom[off:off+19]
  if (r[0],r[1],r[3],r[7])!=(unit,cls,nid,pid):raise ValueError(f'{name} unit record mismatch')
  if off not in reachable:raise ValueError(f'{name} record not table-reachable')
  pp=int.from_bytes(rom[0x40eb0+3*pid:0x40eb3+3*pid],'little')
  out.append({'id':name,'name_ja':jp,'class_id':cls,'unit_id':r[0],'name_id':r[3],'portrait_id':r[7],'record_pc':f'{off:06x}','record_length':19,'record_sha256':hashlib.sha256(r).hexdigest(),'references':reachable[off],'portrait_pointer_bus':f'{pp:06x}','adopted':False,'battle_hair_exposure_verified':False,'hair_only_index_verified':False})
 return {'rom_sha256':SHA256,'source_reference':'https://github.com/minirop/fe3/tree/8e2f9ad31763a1c13ddecc098fafd546cf332de4','evidence':'All 19 bytes of these source records were compared with supplied Rev1 during investigation. Tool rechecks identity fields and table reachability.','limitations':['Only these eight records inspected; not exhaustive','Unit ID, name ID and portrait ID are independently read despite equality in these records','Chapter/event execution and battle hair exposure not established from table reachability alone','No adoption or ROM change'], 'candidates':out}
def main():
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args()
 Path(a.out).write_text(json.dumps(inspect(Path(a.rom).read_bytes()),indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()

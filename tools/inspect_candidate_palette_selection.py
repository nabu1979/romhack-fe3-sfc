#!/usr/bin/env python3
"""Read-only Rev1 palette selection proof for 11 recorded character/class pairs.
Conditional half selection is reported, never claimed as emulator observation.
"""
import argparse,json,hashlib,struct
from pathlib import Path
from inspect_pegasus_frames import pc,readptr,SHA
p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',required=True);a=p.parse_args();b=Path(a.rom).read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
expected={0x364f9:'ad1210ae630720a4e6',0x365cc:'ad1310ae640720a4e6',0x366a4:'20c3e629ff0085150a6515aabfdf87958572bfde87958571a900012090f860',0x366c3:'488a29ff008515a20000bfa4889529ff00c9ff00f00ec515f003e880ed688a18693400486860',0x31b2a:'a515c913d00ba516c90fd005a931851560',0x31adf:'a515c905d00ba519c904d005a92d851560'}
for off,h in expected.items():assert b[off:off+len(bytes.fromhex(h))]==bytes.fromhex(h),hex(off)
ids=list(b[0xa88a4:0xa88b2]);assert b[0xa88b2]==255
rs=json.loads(Path('docs/candidate-portrait-samples.json').read_text())['records'];out=[]
for r in rs:
 rec=b[int(r['record_pc'],16):int(r['record_pc'],16)+19];assert hashlib.sha256(rec).hexdigest()==r['record_sha256'];cl=rec[1];name=rec[3];bc=49 if (cl,name)==(19,15) else cl;ix=52+ids.index(name) if name in ids else bc;ptr=readptr(b,0xa87de,ix);buf=b[pc(ptr):pc(ptr)+256];words=struct.unpack('<128H',buf)
 out.append(dict(name_ja=r['name_ja'],name_id=name,unit_class=cl,battle_graphics=bc,palette_index=ix,name_override=name in ids,pointer_bus=f'{ptr:06x}',palette_sha256=hashlib.sha256(buf).hexdigest(),half0_palette0_bgr555=[f'{v:04x}' for v in words[:16]],half128_palette0_bgr555=[f'{v:04x}' for v in words[64:80]],changed_palette0_indices=[i for i in range(16) if words[i]!=words[i+64]]))
Path(a.out).write_text(json.dumps(dict(rom_sha256=SHA,verified_instruction_signatures={f'{k:06x}':v for k,v in expected.items()},override_name_ids=ids,records=out,scope='Static instruction and table analysis; no emulator execution; half depends on flags and supported class/weapon selector. No ROM output.'),ensure_ascii=False,indent=2)+'\n')

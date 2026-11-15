#!/usr/bin/env python3
"""Encounter-local Y animation option for transformation only (8-bit A); dance remains unchanged."""
import argparse,hashlib,json
from pathlib import Path
BASE_SHA256='b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b'
READ_PC=0x1967e
CODE_PC=0x3f24c0
CODE=bytes.fromhex('2254af83ad061030045c829683af12447f8906f00629f95c86968309025c869683')
def build(base):
 if hashlib.sha256(base).hexdigest()!=BASE_SHA256:raise ValueError('Requires exact StaffYFix base')
 assert base[READ_PC:READ_PC+4]==bytes.fromhex('2254af83')
 assert base[CODE_PC:CODE_PC+len(CODE)]==b'\xff'*len(CODE)
 out=bytearray(base);out[READ_PC:READ_PC+4]=bytes.fromhex('5cc0a4fe');out[CODE_PC:CODE_PC+len(CODE)]=CODE
 out[0x7fdc:0x7fe0]=bytes.fromhex('ffff0000');s=sum(out)&65535;out[0x7fdc:0x7fe0]=(s^65535).to_bytes(2,'little')+s.to_bytes(2,'little')
 allowed=set(range(READ_PC,READ_PC+4))|set(range(CODE_PC,CODE_PC+len(CODE)))|set(range(0x7fdc,0x7fe0))
 assert all(a==b or i in allowed for i,(a,b) in enumerate(zip(base,out)))
 return bytes(out)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);a=p.parse_args();o=build(a.base.read_bytes());a.output.write_bytes(o);print(hashlib.sha256(o).hexdigest())

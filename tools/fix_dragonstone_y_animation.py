#!/usr/bin/env python3
"""Scope Y-as-confirm to the dragonstone selector; leaves other item menus native."""
import argparse,hashlib
from pathlib import Path
BASE_SHA256='b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b'
HOOK_PC=0xc00d
CODE_PC=0x3f2580
CODE=bytes.fromhex('08 ad d5 08 29 ff 00 c9 0d 00 d0 39 ad 14 0c 29 ff 00 c9 01 00 d0 2e ad 29 01 89 00 0f d0 26 ad 27 01 89 40 80 d0 1e 89 00 40 f0 19 a9 80 00 0c 06 10 28 a9 14 c0 85 15 a0 08 00 a9 24 c0 8d 31 0c 5c 24 c0 81 28 a9 14 c0 5c f2 d7 81')
def build(base):
 if hashlib.sha256(base).hexdigest()!=BASE_SHA256: raise ValueError('Requires exact StaffYFix base')
 assert base[HOOK_PC:HOOK_PC+6]==bytes.fromhex('a914c04cf2d7')
 assert base[CODE_PC:CODE_PC+len(CODE)]==b'\xff'*len(CODE)
 out=bytearray(base);out[HOOK_PC:HOOK_PC+6]=bytes.fromhex('5c80a5feeaea');out[CODE_PC:CODE_PC+len(CODE)]=CODE
 out[0x7fdc:0x7fe0]=bytes.fromhex('ffff0000');s=sum(out)&65535;out[0x7fdc:0x7fe0]=(s^65535).to_bytes(2,'little')+s.to_bytes(2,'little')
 allowed=set(range(HOOK_PC,HOOK_PC+6))|set(range(CODE_PC,CODE_PC+len(CODE)))|set(range(0x7fdc,0x7fe0))
 assert all(a==b or i in allowed for i,(a,b)in enumerate(zip(base,out)))
 return bytes(out)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);a=p.parse_args();o=build(a.base.read_bytes());a.output.write_bytes(o);print(hashlib.sha256(o).hexdigest())

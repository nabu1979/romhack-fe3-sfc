#!/usr/bin/env python3
"""Y-table-only alternate: scope Y-as-confirm to the dragonstone selector; leaves other item menus native."""
import argparse,hashlib
from pathlib import Path
BASE_SHA256='b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b'
HOOK_PC=0xc0d2
TABLE_PC=0xc022
CODE_PC=0x3f2580
CODE=bytes.fromhex('08c00e00d035add50829ff00c90d00d01fad140c29ff00c90100d014a980000c061028a00800a924c08d310c5c24c08128a913c08d310c5c13c08128e220ad140c5cd7c081')
def build(base):
 if hashlib.sha256(base).hexdigest()!=BASE_SHA256: raise ValueError('Requires exact StaffYFix base')
 assert base[HOOK_PC:HOOK_PC+5]==bytes.fromhex('e220ad140c')
 assert base[TABLE_PC:TABLE_PC+2]==bytes.fromhex('13c0')
 assert base[CODE_PC:CODE_PC+len(CODE)]==b'\xff'*len(CODE)
 out=bytearray(base);out[HOOK_PC:HOOK_PC+5]=bytes.fromhex('5c80a5feea');out[TABLE_PC:TABLE_PC+2]=bytes.fromhex('d2c0');out[CODE_PC:CODE_PC+len(CODE)]=CODE
 out[0x7fdc:0x7fe0]=bytes.fromhex('ffff0000');s=sum(out)&65535;out[0x7fdc:0x7fe0]=(s^65535).to_bytes(2,'little')+s.to_bytes(2,'little')
 allowed=set(range(HOOK_PC,HOOK_PC+5))|set(range(TABLE_PC,TABLE_PC+2))|set(range(CODE_PC,CODE_PC+len(CODE)))|set(range(0x7fdc,0x7fe0))
 assert all(a==b or i in allowed for i,(a,b)in enumerate(zip(base,out)))
 return bytes(out)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);a=p.parse_args();o=build(a.base.read_bytes());a.output.write_bytes(o);print(hashlib.sha256(o).hexdigest())

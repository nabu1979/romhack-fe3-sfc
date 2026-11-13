#!/usr/bin/env python3
"""Fix Capricorn's exclusive upper bound on the reviewed v11 MapControls ROM.

Only the CMP operand and SNES header checksum change. No new runtime hook,
RAM allocation, item-table edit, animation change, or audio-code modification.
"""
import argparse, hashlib, json
from pathlib import Path
BASE_SHA256='b2c557dbe060fd333357df905dcbce08eebfbc16ac495a8cb667b3c522c78d6b'
OFFSET=0x1bd89
SIGNATURE=bytes.fromhex('29 ff 00 c9 7e 00 f0 24 c9 79 00 b0 2a 38 e9 6e 00 90 24')
def build(base):
    if hashlib.sha256(base).hexdigest()!=BASE_SHA256:
        raise ValueError('Requires exact v11 MapControls EnemyY base')
    if base[0x1bd80:0x1bd80+len(SIGNATURE)]!=SIGNATURE:
        raise ValueError('growth routine signature mismatch')
    if base[0x1be24:0x1be2c]!=bytes.fromhex('00 0a f6 f6 00 00 14 1e'):
        raise ValueError('Capricorn table mismatch')
    out=bytearray(base);out[OFFSET]=0x7a
    out[0x7fdc:0x7fe0]=bytes(4)
    value=(sum(out)+510)&0xffff
    out[0x7fdc:0x7fde]=(value^0xffff).to_bytes(2,'little')
    out[0x7fde:0x7fe0]=value.to_bytes(2,'little')
    changes=[i for i,(a,b) in enumerate(zip(base,out)) if a!=b]
    assert set(changes)<= {OFFSET,*range(0x7fdc,0x7fe0)}
    return bytes(out),{'base_sha256':BASE_SHA256,'sha256':hashlib.sha256(out).hexdigest(),'changed_offsets':[hex(i) for i in changes],'fix':'CMP #$0079 -> CMP #$007A at CPU $03:BD88; operand PC 0x1BD89','checksum':hex(value)}
def main():
    p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);p.add_argument('--ips',type=Path);a=p.parse_args()
    base=a.base.read_bytes();out,r=build(base);a.output.write_bytes(out)
    if a.ips:
        patch=bytearray(b'PATCH')
        for i,(before,after) in enumerate(zip(base,out)):
            if before!=after:patch+=i.to_bytes(3,'big')+b'\x00\x01'+bytes([after])
        a.ips.write_bytes(patch+b'EOF')
    if a.report:a.report.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()

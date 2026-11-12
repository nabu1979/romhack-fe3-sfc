#!/usr/bin/env python3
"""Read-only palette inventory for verified Japanese FE3 Rev1 ROM."""
import argparse,hashlib,json
from pathlib import Path
SHA256='ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18'
def pc(bus):return ((bus>>16)&0x7f)*0x8000+(bus&0x7fff)
def inspect(b):
    if hashlib.sha256(b).hexdigest()!=SHA256:raise ValueError('ROM revision/hash mismatch')
    for off,expected in [(0x364ff,bytes.fromhex('20a4e6')),(0x365d2,bytes.fromhex('20a4e6'))]:
        if b[off:off+len(expected)]!=expected:raise ValueError('hook signature mismatch')
    ids=list(b[0xa88a4:0xa88b2]);assert b[0xa88b2]==255
    records=[]
    for index in range(66):
        ptr=int.from_bytes(b[0xa87de+3*index:0xa87e1+3*index],'little');off=pc(ptr)
        data=b[off:off+256];assert len(data)==256
        records.append(dict(index=index,pointer_bus=f'{ptr:06x}',offset=f'{off:06x}',bytes=256,sha256=hashlib.sha256(data).hexdigest(),character_id=ids[index-52] if index>=52 else None))
    return dict(rom_sha256=SHA256,original_character_overrides=ids,palettes=records)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--out',required=True);a=ap.parse_args()
    result=inspect(Path(a.rom).read_bytes());Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()

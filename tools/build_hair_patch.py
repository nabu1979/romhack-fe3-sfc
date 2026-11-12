#!/usr/bin/env python3
"""Build a hash-guarded, character/class-scoped FE3 Rev1 palette prototype.

No game data is bundled. Configuration supplies BGR555 colours and explicitly
reviewed hair-only indices. This tool does not prove a colour index is hair-only.
Only class 09 and the three named sisters may be configured. Empty/unmodified
entries deliberately remain unchanged. The input ROM is never overwritten.
"""
import argparse, hashlib, json
from pathlib import Path
SHA256='ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18'
NAMES={'palla':0x2f,'catria':0x1c,'est':0x2a}
CODE_PC=0x300000; TABLE_PC=0x300100; PALETTE_PC=0x300200

def bus(pc): return 0x800000|((pc//0x8000)<<16)|0x8000|(pc%0x8000)
def longjump(address):return bytes([0x5c])+address.to_bytes(3,'little')
def selector(entries):
    """Original helper is entered with 16-bit A/X and an existing JSR frame.
    JML adds no stack frame; all exits rejoin bank 86 before its original RTS.
    """
    code=bytearray();labels={};branches=[]
    def emit(*values):code.extend(values)
    def branch(op,label):emit(op,0);branches.append((len(code)-1,label))
    emit(0x48,0x29,0xff,0x00,0xc9,0x09,0x00) # PHA; AND #ff; CMP #09
    branch(0xd0,'fallback')
    emit(0x8a,0x29,0xff,0x00) # TXA; AND #ff (X is never modified)
    for i,(name,index) in enumerate(entries):
        emit(0xc9,NAMES[name],0x00);branch(0xf0,f'selected{i}')
    branch(0x80,'fallback')
    for i,(name,index) in enumerate(entries):
        labels[f'selected{i}']=len(code)
        emit(0x68,0xa9,index,0x00) # PLA discards saved class; LDA palette index
        code.extend(longjump(0x86e6e8)) # original RTS in original program bank
    labels['fallback']=len(code)
    emit(0x68,0x48,0x8a,0x29,0xff,0x00) # restore A, replay displaced 5 bytes
    code.extend(longjump(0x86e6c8))
    for offset,label in branches:
        delta=labels[label]-(offset+1)
        if not -128<=delta<=127:raise ValueError('branch out of range')
        code[offset]=delta&255
    return bytes(code)

def checksum(b):
    b[0x7fdc:0x7fe0]=b'\0'*4
    value=(sum(b)+510)&0xffff
    b[0x7fdc:0x7fde]=(value^0xffff).to_bytes(2,'little')
    b[0x7fde:0x7fe0]=value.to_bytes(2,'little')

def build(rom,config):
    if hashlib.sha256(rom).hexdigest()!=SHA256:raise ValueError('wrong ROM revision or modified input')
    signatures={0x366c3:bytes.fromhex('48 8a 29 ff 00'),0x366b0:bytes.fromhex('bf df 87 95'),0x366b6:bytes.fromhex('bf de 87 95'),0x366e8:b'\x60'}
    for off,expected in signatures.items():
        if rom[off:off+len(expected)]!=expected:raise ValueError(f'signature mismatch {off:x}')
    if set(config)-{'hair_indices','characters'}:raise ValueError('unknown configuration field')
    indices=config['hair_indices']; chars=config['characters']
    if not indices or len(set(indices))!=len(indices) or any(type(i)!=int or i not in (1,2,3,65,66,67) for i in indices):raise ValueError('hair_indices must select only reviewed Pegasus hair colours 1,2,3,65,66,67')
    if not chars or set(chars)-set(NAMES):raise ValueError('only palla/catria/est are permitted')
    original=rom[0x214ff1:0x2150f1];palettes=[];entries=[]
    for name in NAMES:
        if name not in chars:continue
        changes=chars[name]
        if not isinstance(changes,dict) or not changes:raise ValueError('colour mapping required')
        pal=bytearray(original)
        for key,value in changes.items():
            idx=int(key)
            if str(idx)!=str(key) or idx not in indices:raise ValueError('unreviewed colour index')
            if type(value)!=int or not 0<=value<=0x7fff:raise ValueError('colour must be BGR555 integer')
            pal[idx*2:idx*2+2]=value.to_bytes(2,'little')
        entries.append((name,66+len(entries)));palettes.append(bytes(pal))
    output=bytearray(rom);output.extend(b'\xff'*(0x400000-len(output)))
    code=selector(entries);assert len(code)<0x100
    output[CODE_PC:CODE_PC+len(code)]=code
    table=bytearray(rom[0xa87de:0xa88a4])
    for i,pal in enumerate(palettes):
        off=PALETTE_PC+i*256;table.extend(bus(off).to_bytes(3,'little'));output[off:off+256]=pal
    output[TABLE_PC:TABLE_PC+len(table)]=table
    output[0x366c3:0x366c8]=longjump(bus(CODE_PC))+b'\xea'
    output[0x366b1:0x366b4]=(bus(TABLE_PC)+1).to_bytes(3,'little')
    output[0x366b7:0x366ba]=bus(TABLE_PC).to_bytes(3,'little')
    checksum(output)
    report={'input_sha256':SHA256,'output_sha256':hashlib.sha256(output).hexdigest(),'output_bytes':len(output),'class_id':9,'characters':[{'name':n,'name_id':NAMES[n],'palette_index':i} for n,i in entries],'hair_indices':indices,'selector_hex':code.hex(),'modified_original_offsets':[i for i in range(len(rom)) if output[i]!=rom[i]],'limitations':['Prototype palette selector; hair-only mask evidence and emulator regression required','Only Pegasus Knight class 09 is changed; promoted/dismounted classes excluded']}
    return bytes(output),report

def ips_patch(original, modified):
    """IPS diff with RLE for padded expansion; no unmodified ROM payload."""
    out=bytearray(b'PATCH');i=0
    while i<len(modified):
        if i<len(original) and modified[i]==original[i]:i+=1;continue
        start=i;i+=1
        while i<len(modified) and i-start<65535 and (i>=len(original) or modified[i]!=original[i]):i+=1
        chunk=modified[start:i]
        # Long expansion runs are segmented into repeated-byte records.
        pos=0
        while pos<len(chunk):
            end=pos+1
            while end<len(chunk) and chunk[end]==chunk[pos]:end+=1
            if end-pos>=8:
                out.extend((start+pos).to_bytes(3,'big'));out.extend(b'\0\0');out.extend((end-pos).to_bytes(2,'big'));out.append(chunk[pos]);pos=end
            else:
                lit=pos;pos=end
                while pos<len(chunk):
                    nxt=pos+1
                    while nxt<len(chunk) and chunk[nxt]==chunk[pos]:nxt+=1
                    if nxt-pos>=8:break
                    pos=nxt
                out.extend((start+lit).to_bytes(3,'big'));out.extend((pos-lit).to_bytes(2,'big'));out.extend(chunk[lit:pos])
    out.extend(b'EOF');out.extend(len(modified).to_bytes(3,'big'));return bytes(out)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('config');ap.add_argument('--out',required=True);ap.add_argument('--report',required=True);ap.add_argument('--ips');a=ap.parse_args()
    if Path(a.rom).resolve()==Path(a.out).resolve():raise SystemExit('refusing to overwrite original ROM')
    original=Path(a.rom).read_bytes()
    output,report=build(original,json.loads(Path(a.config).read_text()))
    Path(a.out).write_bytes(output)
    if a.ips:Path(a.ips).write_bytes(ips_patch(original,output))
    Path(a.report).write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()

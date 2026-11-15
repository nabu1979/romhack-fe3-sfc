"""Extend existing hair gates to staff recipients only.

No game data bundled. Original effect-palette and audio code are untouched.
Caller identity is read from the original bank86 JSR frame; unknown callers
retain the old physical-only policy. Requires current, hash-pinned input.
"""
import argparse, hashlib, json, struct
from pathlib import Path

EXPECTED = 'd53e2760b7eb053841af3def7b133bdcb87112e35182bc3cb4d5f82783b38874'
BASE = 0x3f3000

def bus(p): return 0x800000 | (p//0x8000)<<16 | 0x8000 | p%0x8000

class Code:
    def __init__(self): self.b=bytearray(); self.labels={}; self.fix=[]
    def emit(self,*v): self.b.extend(v)
    def word(self,op,v): self.emit(op,v&255,v>>8)
    def label(self,n): self.labels[n]=len(self.b)
    def branch(self,op,n): self.emit(op,0); self.fix.append((len(self.b)-1,n))
    def done(self):
        for p,n in self.fix:
            d=self.labels[n]-p-1
            assert -128<=d<=127
            self.b[p]=d&255
        return bytes(self.b)

def helper(kind):
    a=Code()
    # No register pushes: JSL adds three bytes to pre-existing selector stack.
    # Palette: PHA + two original nested JSR frames => outer return at 8,S.
    # Graphics/animation: PHP + one original JSR frame => return at 5,S.
    a.emit(0xa3,8 if kind=='palette' else 5)
    callers={'palette':[(0xe501,'right'),(0xe5d4,'left')],
             'gfx':[(0xe815,'right'),(0xe85c,'right'),(0xe8eb,'left'),(0xe932,'left')],
             'anim':[(0xf31e,'right'),(0xf345,'left')]}[kind]
    for ret,side in callers:
        a.word(0xc9,ret); a.branch(0xf0,side)
    a.branch(0x80,'physical')
    for side,other,own in [('right',0x0760,0x075f),('left',0x075f,0x0760)]:
        a.label(side)
        a.word(0xad,other); a.word(0x29,255)
        a.word(0xc9,0x40); a.branch(0x90,'physical')
        a.word(0xc9,0x4f); a.branch(0xb0,'physical')
        # Never extend the staff user's own gated selector.
        a.word(0xad,own); a.word(0x29,255)
        a.word(0xc9,0x40); a.branch(0x90,'allow')
        a.word(0xc9,0x4f); a.branch(0xb0,'allow')
        a.branch(0x80,'physical')
    a.label('physical')
    for address in (0x075f,0x0760):
        a.word(0xad,address); a.word(0x29,255)
        a.word(0xc9,0x29); a.branch(0xb0,'deny')
        a.word(0xc9,9); a.branch(0xf0,'deny')
    a.label('allow');a.emit(0x38,0x6b) # SEC / RTL
    a.label('deny');a.emit(0x18,0x6b) # CLC / RTL
    return a.done()

def build(rom):
    assert hashlib.sha256(rom).hexdigest()==EXPECTED
    out=bytearray(rom); sites=[]
    pattern=bytes.fromhex('ad5f0729ff00c92900900382')
    for p in range(0x300000,len(rom)-44):
        if not rom.startswith(pattern,p):continue
        g=rom[p:p+44]
        assert g[14:22]==bytes.fromhex('c90900d00382')+g[20:22]
        assert g[22:34]==bytes.fromhex('ad600729ff00c92900900382')
        assert g[36:42]==bytes.fromhex('c90900d00382')
        fallback=p+14+struct.unpack('<h',g[12:14])[0]
        for off in (20,34,42):
            assert p+off+2+struct.unpack('<h',g[off:off+2])[0]==fallback
        # All known selectors use fixed 0x1000 layouts, except first dismount.
        if 0x304000<=p<0x305000:
            kind='palette' if p<0x304200 else ('gfx' if p<0x304400 else 'anim')
        else:
            kind={0:'palette',1:'gfx',2:'anim'}[(p%0x10000)//0x1000]
        target=BASE+{'palette':0,'gfx':0x100,'anim':0x200}[kind]
        patch=b'\x22'+bus(target).to_bytes(3,'little')+b'\xb0\x26\x82'+struct.pack('<h',fallback-(p+9))
        out[p:p+44]=patch+b'\xea'*(44-len(patch))
        sites.append({'pc':hex(p),'kind':kind,'fallback':hex(fallback)})
    assert len(sites)==39
    for i,kind in enumerate(('palette','gfx','anim')):
        h=helper(kind);p=BASE+i*0x100
        assert len(h)<=256 and set(rom[p:p+len(h)])=={255}
        out[p:p+len(h)]=h
    out[0x7fdc:0x7fe0]=b'\0'*4
    checksum=(sum(out)+510)&65535
    out[0x7fdc:0x7fe0]=struct.pack('<HH',checksum^65535,checksum)
    changed=[i for i,(x,y) in enumerate(zip(rom,out)) if x!=y]
    assert all(0x7fdc<=p<0x7fe0 or BASE<=p<BASE+0x300 or any(int(s['pc'],16)<=p<int(s['pc'],16)+44 for s in sites) for p in changed)
    return out,{'input_sha256':EXPECTED,'output_sha256':hashlib.sha256(out).hexdigest(),'changed_bytes':len(changed),'gate_sites':sites,'helpers_pc':hex(BASE),'status':'representative runtime tests completed; see docs/staff-recipient-hair.md','audio_and_effect_routines_modified':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('report');a=p.parse_args()
    assert Path(a.input).resolve()!=Path(a.output).resolve()
    out,report=build(Path(a.input).read_bytes());Path(a.output).write_bytes(out);Path(a.report).write_text(json.dumps(report,indent=2)+'\n')

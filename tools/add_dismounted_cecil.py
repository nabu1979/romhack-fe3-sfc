#!/usr/bin/env python3
"""Normal-layout v5 extension. Cecil class06 only; mounted units untouched."""
import argparse,hashlib,json,struct,colorsys
from pathlib import Path
import build_hair_patch as m
import build_dismounted_patch as d
from inspect_rom import decompress,portrait_image
from inspect_pegasus_frames import pc,readptr
from build_dismounted_manifest import derive
from verify_dismounted_remap import verify
BASE=0x3b0000;TABLE=0x3b4000;PAL=0x3b5000
EXPECTED='a635953bf411633eb6ba157d30b878b5e154f1010ae6a11d1bb99aa55fc0bac1'
def selector():
 a=d.Asm();a.emit(0x48);a.word(0x29,255);a.word(0xc9,6);a.cond(0xd0,'fallback');d.physical_battle_gate(a);a.emit(0x8a);a.word(0x29,255);a.word(0xc9,0x61);a.cond(0xd0,'fallback');a.emit(0x68);a.word(0xa9,85);a.jump(0x86e6e8)
 a.label('fallback');a.emit(0x68);a.jump(m.bus(0x3a0000));return a.done()
def pointer(kind):
 old=m.NAMES
 try:
  m.NAMES={'cecil':0x61}
  c=d.pointer_hook(kind,{'gfx':m.bus(d.GFXPC)} if kind=='gfx' else {i:m.bus(p) for i,p in d.ANIMPCS.items()})
 finally:m.NAMES=old
 # Original fallback 1-byte PLP + two 6-byte table reads + 4-byte JML.
 assert c[-17]==0x28
 return c[:-17]+bytes([0x28])+m.longjump(m.bus(0x3a1000 if kind=='gfx' else 0x3a2000))
def build(original,b):
 assert hashlib.sha256(original).hexdigest()==m.SHA256 and hashlib.sha256(b).hexdigest()==EXPECTED
 for off,to in [(0x366c3,0x3a0000),(0x369f8,0x3a1000),(0x37425,0x3a2000)]:assert b[off:off+4]==m.longjump(m.bus(to))
 p=pc(readptr(original,0xa87de,6));pal=bytearray(original[p:p+256]);pal[32:64]=pal[:32];pal[160:192]=pal[128:160]
 raw,_=decompress(original,pc(readptr(original,0x40eb0,0x75)));im=portrait_image(raw);index=im.getpixel((20,8));word=struct.unpack_from('<H',original,0x2be800+0x75*32+index*2)[0]
 rgb=lambda w:((w&31)/31,((w>>5)&31)/31,((w>>10)&31)/31)
 hue=colorsys.rgb_to_hls(*rgb(word))[0];colours={}
 for source,target in [(1,17),(2,18),(3,31),(65,81),(66,82),(67,95)]:
  w=struct.unpack_from('<H',pal,source*2)[0];_,l,s=colorsys.rgb_to_hls(*rgb(w));r,g,bl=[round(x*31) for x in colorsys.hls_to_rgb(hue,l,s)];nw=r|g<<5|bl<<10;struct.pack_into('<H',pal,target*2,nw);colours[str(target)]=nw
 gfx,_=decompress(b,d.GFXPC);anims={i:decompress(b,p)[0] for i,p in d.ANIMPCS.items()};proof=verify(original,derive(original),gfx,anims,bytes(pal))
 o=bytearray(b);regions=[]
 for pos,data in [(BASE,selector()),(BASE+0x1000,pointer('gfx')),(BASE+0x2000,pointer('anim')),(TABLE,b[0x300100:0x300100+85*3]+m.bus(PAL).to_bytes(3,'little')),(PAL,pal)]:
  assert set(b[pos:pos+len(data)])=={255};o[pos:pos+len(data)]=data;regions.append((pos,len(data)))
 for off,to in [(0x366c3,BASE),(0x369f8,BASE+0x1000),(0x37425,BASE+0x2000)]:o[off:off+4]=m.longjump(m.bus(to))
 for off,to in [(0x366b1,m.bus(TABLE)+1),(0x366b7,m.bus(TABLE))]:o[off:off+3]=to.to_bytes(3,'little')
 m.checksum(o)
 allowed=lambda i:0x7fdc<=i<0x7fe0 or any(p<=i<p+n for p,n in regions+[(0x366c3,4),(0x369f8,4),(0x37425,4),(0x366b1,3),(0x366b7,3)])
 changes=[i for i,(x,y) in enumerate(zip(b,o)) if x!=y];assert all(allowed(i) for i in changes)
 return bytes(o),dict(base_sha256=EXPECTED,sha256=hashlib.sha256(o).hexdigest(),name_id=97,portrait_id=117,class_id=6,palette_index=85,palette_pc=hex(PAL),colours=colours,portrait_sample=dict(x=20,y=8,index=index,bgr555=word),colour_method='portrait hue; original battle HLS lightness/saturation per shade',static=proof,changed_bytes=len(changes),preservation='Original asset bytes and v5 code preserved; all non-Cecil06 calls delegate to v5 Catria-exclusion layer',runtime='Pending; physical-only fail-closed gate applies to both weapons')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('original');a.add_argument('base');a.add_argument('--out',required=True);a.add_argument('--report',required=True);v=a.parse_args();assert Path(v.out).resolve() not in [Path(v.original).resolve(),Path(v.base).resolve()];o,r=build(Path(v.original).read_bytes(),Path(v.base).read_bytes());Path(v.out).write_bytes(o);Path(v.report).write_text(json.dumps(r,indent=2)+'\n')

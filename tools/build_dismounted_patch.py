#!/usr/bin/env python3
"""EXPERIMENTAL class06 hair isolation. Not a validated release.
Builds from original Rev1 and retains the separately configured class09 patch.
No ROM/graphics bytes are embedded. Requires reviewed OBJ and hair-pixel masks.
"""
import argparse,hashlib,json,struct
from pathlib import Path
import build_hair_patch as mounted
from inspect_rom import decompress
from inspect_pegasus_frames import frames,pc,readptr

BASE=0x304000; PALPC=0x305000; GFXPC=0x310000; ANIMPCS={14:0x315000,15:0x317000}
class Asm:
 def __init__(self):self.b=bytearray();self.labels={};self.fix=[]
 def emit(self,*v):self.b.extend(v)
 def word(self,op,v):self.emit(op,v&255,v>>8)
 def label(self,s):self.labels[s]=len(self.b)
 def br(self,label):self.emit(0x82,0,0);self.fix.append((len(self.b)-2,label))
 def cond(self,op,label):self.emit({0xf0:0xd0,0xd0:0xf0,0xb0:0x90,0x90:0xb0}[op],3);self.br(label)
 def jump(self,v):self.b.extend(mounted.longjump(v))
 def done(self):
  for pos,label in self.fix:
   d=self.labels[label]-(pos+2)
   if not -32768<=d<=32767:raise ValueError('BRL range')
   self.b[pos:pos+2]=(d&65535).to_bytes(2,'little')
  return bytes(self.b)

def physical_battle_gate(a):
 """Fail closed for either magic/dragon/unknown weapon on either side."""
 for address in (0x075f,0x0760):
  a.word(0xad,address);a.word(0x29,255);a.word(0xc9,0x29);a.cond(0xb0,'fallback')
  a.word(0xc9,9);a.cond(0xf0,'fallback')

def combined_selector():
 a=Asm();a.emit(0x48);a.word(0x29,255);a.word(0xc9,9);a.cond(0xf0,'mounted');a.word(0xc9,6);a.cond(0xf0,'dismounted');a.br('fallback')
 for cls,start in [('mounted',66),('dismounted',69)]:
  a.label(cls)
  if cls=='dismounted':physical_battle_gate(a)
  a.emit(0x8a);a.word(0x29,255)
  for i,n in enumerate(mounted.NAMES):a.word(0xc9,mounted.NAMES[n]);a.cond(0xf0,f'{cls}{i}')
  a.br('fallback')
  for i,n in enumerate(mounted.NAMES):
   a.label(f'{cls}{i}');a.emit(0x68);a.word(0xa9,start+i);a.jump(0x86e6e8)
 a.label('fallback');a.emit(0x68,0x48,0x8a,0x29,255,0);a.jump(0x86e6c8)
 return a.done()

def pointer_hook(kind,pointers):
 """JML entry: stack contains only original JSR frame. PHP adds one byte.
 All comparisons occur between PHP/PLP; X/Y/DBR and direct page are preserved.
 """
 a=Asm();a.emit(0x08,0xa3,2) # PHP; LDA $02,S = original caller return
 callers={'gfx':[(0xe815,'right'),(0xe85c,'right'),(0xe8eb,'left'),(0xe932,'left')], 'anim':[(0xf31e,'right'),(0xf345,'left')]}[kind]
 for ret,side in callers:a.word(0xc9,ret);a.cond(0xf0,side)
 a.br('fallback')
 for side,cl,nm,context in [('right',0x1012,0x0763,0x7afe),('left',0x1013,0x0764,0x89fe)]:
  a.label(side)
  if kind=='anim':a.emit(0xa5,3);a.word(0xc9,context);a.cond(0xd0,'fallback')
  else:a.emit(0xa5,0x17);a.word(0x29,255);a.word(0xc9,6);a.cond(0xd0,'fallback')
  a.word(0xad,cl);a.word(0x29,255);a.word(0xc9,6);a.cond(0xd0,'fallback')
  a.word(0xad,nm);a.word(0x29,255)
  for name in mounted.NAMES:a.word(0xc9,mounted.NAMES[name]);a.cond(0xf0,'selected')
  a.br('fallback')
 a.label('selected');physical_battle_gate(a)
 if kind=='anim':
  a.emit(0xa5,0x15)
  for index in [14,15]:a.word(0xc9,index);a.cond(0xf0,f'ptr{index}')
  a.br('fallback')
 else:a.br('ptrgfx')
 for key,ptr in pointers.items():
  a.label(f'ptr{key}');a.emit(0x28);a.word(0xa9,ptr>>8);a.emit(0x85,0x72);a.word(0xa9,ptr&65535);a.emit(0x85,0x71);a.jump(0x86ea04 if kind=='gfx' else 0x86f431)
 a.label('fallback');a.emit(0x28)
 table=0x9588b3 if kind=='gfx' else 0x958ce9
 for ptr,dest in [(table+1,0x72),(table,0x71)]:a.emit(0xbf);a.b.extend(ptr.to_bytes(3,'little'));a.emit(0x85,dest)
 a.jump(0x86ea04 if kind=='gfx' else 0x86f431)
 return a.done()

def literal_compress(data):
 o=bytearray()
 for pos in range(0,len(data),32):chunk=data[pos:pos+32];o.append(len(chunk)-1);o.extend(chunk)
 o.append(255);return bytes(o)
def get_pixel(g,t,x,y):return sum(((g[t*32+(p//2)*16+y*2+p%2]>>(7-x))&1)<<p for p in range(4))
def set_pixel(g,t,x,y,v):
 for p in range(4):
  off=t*32+(p//2)*16+y*2+p%2;mask=1<<(7-x);g[off]=(g[off]&~mask)|(((v>>p)&1)<<(7-x))
def object_offsets(d):
 base=int.from_bytes(d[16:18],'little');result={}
 for f in range(d[18]):
  pos=base+int.from_bytes(d[base+f*2:base+f*2+2],'little');n=d[pos];pos+=1
  for i in range(n):
   if i%8==0:pos+=1
   result[(f,i)]=pos+2;pos+=4
 return result

def build(rom,mounted_config,colours,mapping):
 base,base_report=mounted.build(rom,mounted_config);out=bytearray(base)
 if list(base_report['characters'][i]['name'] for i in range(len(base_report['characters'])))!=list(mounted.NAMES):raise ValueError('all three mounted entries required in standard order')
 if set(colours)!=set(mounted.NAMES):raise ValueError('all three dismounted colours required')
 signatures={0x369f8:bytes.fromhex('bf b4 88 95 85 72 bf b3 88 95 85 71'),0x37425:bytes.fromhex('bf ea 8c 95 85 72 bf e9 8c 95 85 71')}
 signatures.update({0x36813:bytes.fromhex('20 ed e9'),0x3685a:bytes.fromhex('20 ed e9'),0x368e9:bytes.fromhex('20 ed e9'),0x36930:bytes.fromhex('20 ed e9'),0x3731c:bytes.fromhex('20 1f f4'),0x37343:bytes.fromhex('20 1f f4'),0x36a04:bytes.fromhex('20 43 f8'),0x37431:bytes.fromhex('60')})
 for off,sig in signatures.items():
  if rom[off:off+len(sig)]!=sig:raise ValueError('pointer hook signature mismatch')
 gfx,used=decompress(rom,pc(readptr(rom,0xa88b3,6)));newgfx=bytearray(gfx)
 from build_dismounted_manifest import derive
 if mapping!=derive(rom):raise ValueError('reviewed manifest mismatch')
 pixels=[(p['tile'],p['x'],p['y']) for p in mapping['gfx_pixel_remaps']]
 if len(pixels)!=32 or len(set(pixels))!=32:raise ValueError('32 unique reviewed hair pixels required')
 for t,x,y in pixels:
  if not (0<=t<len(gfx)//32 and 0<=x<8 and 0<=y<8) or get_pixel(gfx,t,x,y)!=3:raise ValueError('hair pixel not original index3')
  set_pixel(newgfx,t,x,y,15)
 packed=literal_compress(newgfx);assert decompress(packed,0)[0]==newgfx
 if len(packed)>0x5000:raise ValueError('gfx region overflow')
 out[GFXPC:GFXPC+len(packed)]=packed
 selected=[dict(o,anim=a['selector_index']) for a in mapping['animations'] for o in a['selected_objects']]
 if len(selected)!=30 or len({(x['anim'],x['frame'],x['object_index']) for x in selected})!=30:raise ValueError('30 unique reviewed OBJ changes required')
 animreports=[];decoded_animations={}
 for ix in [14,15]:
  old,_=decompress(rom,pc(readptr(rom,0xa8ce9,ix)));new=bytearray(old);offsets=object_offsets(old);_,parsed=frames(old);changes=[]
  for ob in selected:
   if ob['anim']!=ix:continue
   pos=offsets[(ob['frame'],ob['object_index'])];o=parsed[ob['frame']]['objects'][ob['object_index']]
   if o['palette']!=0 or o['tile']!=ob['tile'] or o['size']!=ob['size']:raise ValueError('OAM review mismatch')
   word=int.from_bytes(old[pos:pos+2],'little');new[pos:pos+2]=(word|0x200).to_bytes(2,'little');changes.append(pos)
  packed=literal_compress(new);assert decompress(packed,0)[0]==new
  if len(packed)>0x2000:raise ValueError('anim region overflow')
  off=ANIMPCS[ix];out[off:off+len(packed)]=packed;decoded_animations[ix]=bytes(new)
  animreports.append({'index':ix,'changed_obj':len(changes),'word_offsets':changes,'original_decoded_sha256':hashlib.sha256(old).hexdigest(),'clone_decoded_sha256':hashlib.sha256(new).hexdigest()})
 pp=pc(readptr(rom,0xa87de,6));original_palette=rom[pp:pp+256]
 static=[]
 from verify_dismounted_remap import verify
 for i,name in enumerate(mounted.NAMES):
  c=colours[name]
  if set(c)!={'1','2','15','65','66','79'}:raise ValueError('six explicit hair shade words required')
  pal=bytearray(original_palette);pal[32:64]=pal[:32];pal[160:192]=pal[128:160]
  for key,value in c.items():
   if type(value)!=int or not 0<=value<=32767:raise ValueError('BGR555 integer required')
   off=(int(key)+16)*2;pal[off:off+2]=value.to_bytes(2,'little')
  static.append(dict(name=name,verification=verify(rom,mapping,bytes(newgfx),decoded_animations,bytes(pal))))
  off=PALPC+i*256;out[off:off+256]=pal
  tablepos=mounted.TABLE_PC+(69+i)*3;out[tablepos:tablepos+3]=mounted.bus(off).to_bytes(3,'little')
 codes=[(BASE,combined_selector()),(BASE+0x200,pointer_hook('gfx',{'gfx':mounted.bus(GFXPC)})),(BASE+0x400,pointer_hook('anim',{i:mounted.bus(p) for i,p in ANIMPCS.items()}))]
 for off,code in codes:
  if len(code)>0x200:raise ValueError('code region overflow')
  out[off:off+len(code)]=code
 out[0x366c3:0x366c8]=mounted.longjump(mounted.bus(BASE))+b'\xea'
 out[0x369f8:0x36a04]=mounted.longjump(mounted.bus(BASE+0x200))+b'\xea'*8
 out[0x37425:0x37431]=mounted.longjump(mounted.bus(BASE+0x400))+b'\xea'*8
 mounted.checksum(out)
 return bytes(out),{'status':'EXPERIMENTAL_GUARDED_V2_NOT_RELEASE','battle_gate':'class06 requires BOTH raw weapons 00..28 excluding09; otherwise original palette/gfx/anim together','input_sha256':mounted.SHA256,'output_sha256':hashlib.sha256(out).hexdigest(),'mounted_output_sha256':base_report['output_sha256'],'hair_pixels':pixels,'static_rgb_verification':static,'oam_changes':animreports,'code':[{'pc':hex(o),'bytes':len(c),'hex':c.hex()} for o,c in codes],'modified_original_offsets':[i for i in range(len(rom)) if out[i]!=rom[i]],'limitations':['Reserved subpalette1 dynamic safety incomplete','Death, critical and magic-sword effects unverified','No adoption beyond owner-authorized scope implied']}

def main():
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('config');p.add_argument('--mapping',required=True);p.add_argument('--out',required=True);p.add_argument('--report',required=True);p.add_argument('--ips');a=p.parse_args()
 original=Path(a.rom).resolve()
 for dest in [a.out,a.report,a.ips]:
  if dest and Path(dest).resolve()==original:raise SystemExit('refuse original overwrite')
 cfgpath=Path(a.config);cfg=json.loads(cfgpath.read_text());mc=json.loads((cfgpath.parent/cfg['mounted_config']).read_text())
 b=original.read_bytes();out,report=build(b,mc,cfg['dismounted'],json.loads(Path(a.mapping).read_text()))
 Path(a.out).write_bytes(out);Path(a.report).write_text(json.dumps(report,indent=2)+'\n')
 if a.ips:Path(a.ips).write_bytes(mounted.ips_patch(b,out))
if __name__=='__main__':main()

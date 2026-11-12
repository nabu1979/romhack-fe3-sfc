#!/usr/bin/env python3
"""Static, per-OBJ RGB preservation verifier. No ROM writes or emulator claim.
verify() accepts decoded experimental buffers; CLI self-test constructs these
in memory using synthetic colours, not an approved candidate colour choice.
"""
import argparse,json,hashlib,struct
from pathlib import Path
from inspect_rom import decompress,planar_tiles
from inspect_pegasus_frames import pc,readptr,frames,SHA
from build_dismounted_manifest import derive

def verify(rom,manifest,candidate_gfx,candidate_animations,candidate_palette):
 assert hashlib.sha256(rom).hexdigest()==SHA
 assert manifest==derive(rom),'manifest mismatch'
 oldgfx,_=decompress(rom,manifest['gfx_source_pc']);expected=bytearray(oldgfx)
 for p in manifest['gfx_pixel_remaps']:
  expected[p['plane2_byte_offset']]|=p['bitmask'];expected[p['plane3_byte_offset']]|=p['bitmask']
 assert candidate_gfx==expected,'unexpected graphics mutation'
 palptr=readptr(rom,0xa87de,6);oldpal=rom[pc(palptr):pc(palptr)+256];assert len(candidate_palette)==256
 op=struct.unpack('<128H',oldpal);np=struct.unpack('<128H',candidate_palette)
 for row in range(8):
  if row in (1,5):
   for i in range(16):
    if i not in (1,2,15):assert np[row*16+i]==op[(row-1)*16+i],('palette RGB mismatch',row,i)
  else:assert np[row*16:row*16+16]==op[row*16:row*16+16],('unapproved palette modification',row)
 oa=planar_tiles(oldgfx,16);na=planar_tiles(candidate_gfx,16);hair={(p['tile'],p['x'],p['y']) for p in manifest['hair_pixels']};stats=dict(frames=0,nonhair_opaque_checks=0,nonhair_rgb_differences=0,hair_opaque_checks=0,transparent_checks=0,external_palette_objects=0,palette_halves_checked=2)
 def pix(atlas,o,x,y):
  tile=o['tile']+y//8*16+x//8;return atlas.getpixel((tile%16*8+x%8,tile//16*8+y%8)),(tile,x%8,y%8)
 for a in manifest['animations']:
  old,_=decompress(rom,a['source_pc']);new=candidate_animations[a['selector_index']];e=bytearray(old)
  for o in a['selected_objects']:
   off=o['decoded_word_offset'];assert int.from_bytes(old[off:off+2],'little')==o['original_word'];e[off:off+2]=o['replacement_word'].to_bytes(2,'little')
  assert new==e,'unexpected OAM/header mutation'
  _,ofs=frames(old);_,nfs=frames(new)
  for of,nf in zip(ofs,nfs):
   stats['frames']+=1
   for oo,no in zip(of['objects'],nf['objects']):
    if oo['palette']>=2:stats['external_palette_objects']+=1;continue
    for y in range(oo['size']):
     for x in range(oo['size']):
      ov,pos=pix(oa,oo,x,y);nv,_=pix(na,no,x,y)
      if ov==0:assert nv==0;stats['transparent_checks']+=1;continue
      for half in (0,4):
       oc=op[(oo['palette']+half)*16+ov];nc=np[(no['palette']+half)*16+nv]
       if oo['palette']==0 and pos in hair:
        stats['hair_opaque_checks']+=1
       else:
        stats['nonhair_opaque_checks']+=1
        if oc!=nc:stats['nonhair_rgb_differences']+=1
 assert stats['frames']==27 and stats['nonhair_rgb_differences']==0
 return stats

def selftest(rom,m):
 gfx,_=decompress(rom,m['gfx_source_pc']);g=bytearray(gfx)
 for p in m['gfx_pixel_remaps']:
  g[p['plane2_byte_offset']]|=p['bitmask'];g[p['plane3_byte_offset']]|=p['bitmask']
 animations={}
 for a in m['animations']:
  d,_=decompress(rom,a['source_pc']);d=bytearray(d)
  for o in a['selected_objects']:d[o['decoded_word_offset']:o['decoded_word_offset']+2]=o['replacement_word'].to_bytes(2,'little')
  animations[a['selector_index']]=d
 ptr=pc(readptr(rom,0xa87de,6));pal=bytearray(rom[ptr:ptr+256])
 for target in (1,5):
  pal[target*32:(target+1)*32]=pal[(target-1)*32:target*32]
  for slot,value in zip((1,2,15),(0x1234,0x2345,0x3456)):pal[target*32+slot*2:target*32+slot*2+2]=value.to_bytes(2,'little')
 return verify(rom,m,g,animations,pal)

def main():
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--manifest',required=True);p.add_argument('--report',required=True);a=p.parse_args();rom=Path(a.rom).read_bytes();m=json.loads(Path(a.manifest).read_text());r=selftest(rom,m);r['scope']='in-memory mechanism self-test, not a ROM patch or runtime validation';Path(a.report).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Experimental 16-to-8 OBJ split buffers, no ROM writes. Runtime unverified."""
import struct
from inspect_rom import decompress
from inspect_pegasus_frames import pc,readptr,frames
from inspect_mercenary_hair_mask import derive
from build_dismounted_patch import get_pixel,set_pixel

def build(b,colours):
 m=derive(b);hair={(p['tile'],p['x'],p['y']) for p in m['hair_pixels']};ht={p[0] for p in hair};g,_=decompress(b,pc(readptr(b,0xa88b3,17)));ng=bytearray(g)
 for t in ht:
  for y in range(8):
   for x in range(8):
    v=get_pixel(g,t,x,y)
    if v in (2,3):set_pixel(ng,t,x,y,{2:10,3:12}[v])
 pp=pc(readptr(b,0xa87de,17));op=b[pp:pp+256];np=bytearray(op)
 for h in (0,64):
  np[(h+16)*2:(h+32)*2]=op[h*2:(h+16)*2]
  for i in (2,3):np[(h+16+i)*2:(h+17+i)*2]=op[(h+16+i)*2:(h+17+i)*2]
  for src,dst in ((2,10),(3,12)):np[(h+16+dst)*2:(h+17+dst)*2]=op[(h+src)*2:(h+src+1)*2]
  for i in (7,8,9):struct.pack_into('<H',np,(h+16+i)*2,colours[str(h+i)])
 anims={};stats=[];checks=0
 for ix in (30,31):
  raw,_=decompress(b,pc(readptr(b,0xa8ce9,ix)));base,fs=frames(raw);nr=bytearray(raw[:base+len(fs)*2])
  for f in fs:
   objects=[]
   for o in f['objects']:
    tiles={o['tile']+y*16+x for y in range(o['size']//8) for x in range(o['size']//8)}
    if o['palette']==0 and tiles&ht:
     for yy in range(o['size']//8):
      for xx in range(o['size']//8):
       t=o['tile']+yy*16+xx;z=dict(o,tile=t,size=8,x=o['x']+(o['size']-8-xx*8 if o['hflip'] else xx*8),y=o['y']+(o['size']-8-yy*8 if o['vflip'] else yy*8),palette=1 if t in ht else 0)
       z['raw_word']=(o['raw_word']&~0xfff)|t|(z['palette']<<9);objects.append(z)
    else:objects.append(o)
   assert len(objects)<=128
   pos=len(nr);struct.pack_into('<H',nr,base+2*f['frame'],pos-base);nr.append(len(objects))
   for j,o in enumerate(objects):
    if j%8==0:nr.append(sum((128>>k) for k,z in enumerate(objects[j:j+8]) if z['size']==16))
    nr.extend(struct.pack('<bbH',o['y'],o['x'],o['raw_word']))
   # Semantic per-pixel equality preserving draw-order. External/unknown pixels remain symbolic.
   def draw(obs,gfx,pal,modified):
    out={}
    for o in reversed(obs):
     for y in range(o['size']):
      for x in range(o['size']):
       t=o['tile']+y//8*16+x//8;p=(t,x%8,y%8)
       sx=o['x']+(o['size']-1-x if o['hflip'] else x);sy=o['y']+(o['size']-1-y if o['vflip'] else y)
       if t>=len(gfx)//32:out[(sx,sy)]=('unknown',p,o['palette']);continue
       v=get_pixel(gfx,*p)
       if not v:continue
       if p in hair and o['palette']==(1 if modified else 0):out[(sx,sy)]=('hair',p)
       else:out[(sx,sy)]=tuple(struct.unpack_from('<H',pal,(h+o['palette']*16+v)*2)[0] for h in (0,64))
    return out
   old=draw(f['objects'],g,op,False);new=draw(objects,ng,np,True)
   assert old==new,(ix,f['frame'],[(k,v,new.get(k)) for k,v in old.items() if new.get(k)!=v][:4]);checks+=sum(isinstance(v[0],int) for v in old.values())*2
   stats.append(dict(animation=ix,frame=f['frame'],original_objs=len(f['objects']),split_objs=len(objects)))
  assert max(f["end"] for f in fs)==len(raw)-1
  nr.extend(raw[-1:]);assert len(nr)<=0xF00,'side WRAM buffer overflow';anims[ix]=bytes(nr)
 return bytes(ng),anims,bytes(np),dict(status='EXPERIMENTAL_STATIC_ONLY',frames=18,nonhair_composited_rgb_checks=checks,differences=0,frame_objs=stats,limitations=['OBJ count increased; emulator OAM allocation/scanline limits unverified','Magic gate and pointer hooks not integrated'])

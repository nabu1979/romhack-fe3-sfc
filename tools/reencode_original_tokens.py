"""Preserve original codec command boundaries and references when target permits."""
from inspect_rom import decompress

def reencode(original,offset,target):
 pos=offset;out=0;encoded=bytearray();commands=0
 while original[pos]!=255:
  start=pos;op=original[pos];pos+=1;cmd=op>>5;n=op&31
  if cmd==7:cmd=(op>>2)&7;n=((op&3)<<8)|original[pos];pos+=1
  n+=1;encoded.extend(original[start:pos]);chunk=target[out:out+n];assert len(chunk)==n
  if cmd==0:encoded.extend(chunk);pos+=n
  elif cmd==1:assert len(set(chunk))==1;encoded.append(chunk[0]);pos+=1
  elif cmd==2:assert all(v==chunk[i%2] for i,v in enumerate(chunk));encoded.extend(chunk[:2]);pos+=2
  elif cmd==3:assert all(v==(chunk[0]+i)&255 for i,v in enumerate(chunk));encoded.append(chunk[0]);pos+=1
  else:
   if cmd==6:src=out-original[pos];length=1
   else:src=int.from_bytes(original[pos:pos+2],'little');length=2
   assert all(target[src+i]^(255 if cmd==5 else 0)==v for i,v in enumerate(chunk))
   encoded.extend(original[pos:pos+length]);pos+=length
  out+=n;commands+=1
 encoded.append(255);assert out==len(target) and len(encoded)==pos-offset+1;assert decompress(encoded,0)[0]==target
 return bytes(encoded),dict(commands=commands,compressed_bytes=len(encoded),decoded_bytes=len(target),same_commands_lengths_and_references=True)

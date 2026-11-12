"""Self-authored FE3 codec encoder, literals/RLE/increments/backrefs; no game bytes."""
from collections import defaultdict
from inspect_rom import decompress

def header(cmd,n):
 assert 1<=n<=1024 and cmd<=4
 n-=1
 return bytes([(cmd<<5)|n]) if n<32 else bytes([0xe0|(cmd<<2)|(n>>8),n&255])
def compress(data):
 data=bytes(data);out=bytearray();pos=0;idx=defaultdict(list);literals=bytearray()
 def flush():
  while literals:
   chunk=literals[:1024];del literals[:1024];out.extend(header(0,len(chunk)));out.extend(chunk)
 while pos<len(data):
  limit=min(1024,len(data)-pos);best=(0,0,b'')
  if limit>=3:
   for cmd in (1,2,3):
    n=1
    while n<limit and data[pos+n]==(data[pos] if cmd==1 else data[pos+n%2] if cmd==2 else (data[pos]+n)&255):n+=1
    payload=data[pos:pos+(2 if cmd==2 else 1)];saving=n-len(header(cmd,n))-len(payload)
    if saving>best[0]:best=(saving,n,header(cmd,n)+payload)
   for src in idx[data[pos:pos+3]][-128:]:
    n=3
    while n<limit and data[src+n]==data[pos+n]:n+=1
    saving=n-len(header(4,n))-2
    if saving>best[0]:best=(saving,n,header(4,n)+src.to_bytes(2,'little'))
  n=best[1] if best[0]>=2 else 1
  if n>1:flush();out.extend(best[2])
  else:literals.append(data[pos])
  for p in range(pos,pos+n):idx[data[p:p+3]].append(p)
  pos+=n
 flush();out.append(255);assert decompress(out,0)[0]==data;return bytes(out)

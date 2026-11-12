#!/usr/bin/env python3
"""Read-only FE3 Rev1 identity, decompression and portrait evidence extraction.
Algorithms checked against the ROM's 808F19 decompressor; no ROM bytes bundled.
"""
import argparse, hashlib, json, struct, zlib
from pathlib import Path

def decompress(rom, offset, limit=0x10000):
    out=bytearray(); pos=offset
    while True:
        op=rom[pos];pos+=1
        if op==255: return bytes(out),pos-offset
        cmd=op>>5;n=op&31
        if cmd==7:
            cmd=(op>>2)&7;n=((op&3)<<8)|rom[pos];pos+=1
        n+=1
        if cmd==0:out.extend(rom[pos:pos+n]);pos+=n
        elif cmd==1:out.extend([rom[pos]]*n);pos+=1
        elif cmd==2:
            a,b=rom[pos:pos+2];pos+=2;out.extend(a if i%2==0 else b for i in range(n))
        elif cmd==3:
            a=rom[pos];pos+=1;out.extend((a+i)&255 for i in range(n))
        elif cmd in (4,5,6):
            if cmd==6:src=len(out)-rom[pos];pos+=1
            else:src=int.from_bytes(rom[pos:pos+2],'little');pos+=2
            for i in range(n):
                if not 0<=src+i<len(out):raise ValueError('invalid back-reference')
                out.append(out[src+i]^(255 if cmd==5 else 0))
        else:raise ValueError('unknown opcode')
        if len(out)>limit:raise ValueError('output limit')

def snes_rgb(value):return tuple(((value>>shift)&31)*255//31 for shift in (0,5,10))
def planar_tiles(data,width_tiles=8):
    from PIL import Image
    n=len(data)//32;im=Image.new('P',(width_tiles*8,((n+width_tiles-1)//width_tiles)*8))
    for t in range(n):
        for y in range(8):
            for x in range(8):
                v=sum(((data[t*32+(p//2)*16+y*2+p%2]>>(7-x))&1)<<p for p in range(4))
                im.putpixel(((t%width_tiles)*8+x,(t//width_tiles)*8+y),v)
    return im

def portrait_image(data):
    """48x64 portrait OAM arrangement, original 16x16 object tile stride."""
    from PIL import Image
    atlas=planar_tiles(data,16);out=Image.new('P',(48,64))
    for by,row in enumerate(((0,2,4),(32,34,36),(6,8,10),(38,40,42))):
        for bx,t in enumerate(row):
            for dy in range(2):
                for dx in range(2):
                    n=t+dy*16+dx;x=n%16*8;y=n//16*8
                    out.paste(atlas.crop((x,y,x+8,y+8)),(bx*16+dx*8,by*16+dy*8))
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--out',required=True);args=ap.parse_args()
    b=Path(args.rom).read_bytes();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    sha=hashlib.sha256(b).hexdigest()
    if sha!='ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18':raise SystemExit('Only verified unheadered Japanese Rev1 accepted')
    from PIL import Image,ImageDraw
    sheet=Image.new('RGB',(8*144,14*160),'#ddd');draw=ImageDraw.Draw(sheet);records=[]
    # ROM pointer table starts at PC 0x40eb0; colours at PC 0x2be800.
    for i in range(112):
        bus=int.from_bytes(b[0x40eb0+i*3:0x40eb3+i*3],'little')
        addr=((bus>>16)&0x7f)*0x8000+(bus&0x7fff)
        data,used=decompress(b,addr);assert len(data)==2048,(i,len(data))
        pal=[snes_rgb(v) for v in struct.unpack('<16H',b[0x2be800+i*32:0x2be820+i*32])]
        im=portrait_image(data);im.putpalette([c for rgb in pal for c in rgb]);im=im.convert('RGB');im.save(out/f'portrait-{i:02x}.png')
        x=(i%8)*144;y=(i//8)*160;sheet.paste(im.resize((96,128),Image.Resampling.NEAREST),(x,y+20));draw.text((x+4,y+4),f'Portrait {i:02X}',fill='black')
        records.append({'portrait_id':i,'pointer_bus':f'{bus:06x}','pc_offset':f'{addr:06x}','compressed_bytes':used,'decoded_bytes':len(data),'palette_pc':f'{0x2be800+i*32:06x}'})
    sheet.save(out/'portraits.png');(out/'portraits.json').write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':main()

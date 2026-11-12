#!/usr/bin/env python3
"""Read-only FE3 Rev1 Pegasus graphics/OAM evidence extraction.
Does not patch ROM. Sprite previews omit weapon-palette objects (pal >= 2),
whose VRAM content is supplied separately by the game. OAM sequences are
stored-frame inventory, not an emulated action timeline.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from inspect_rom import decompress,planar_tiles,snes_rgb
SHA='ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18'
def pc(a):return ((a>>16)&127)*32768+(a&32767)
def readptr(b,base,index):return int.from_bytes(b[base+index*3:base+index*3+3],'little')
def frames(d):
    base=int.from_bytes(d[16:18],'little'); count=d[18]; result=[]
    for f in range(count):
        start=base+int.from_bytes(d[base+f*2:base+f*2+2],'little');p=start;n=d[p];p+=1;objects=[]
        for j in range(n):
            if j%8==0:mask=d[p];p+=1
            y,x,word=struct.unpack_from('<bbH',d,p);p+=4
            objects.append(dict(x=x,y=y,tile=word&511,palette=(word>>9)&7,hflip=bool(word&0x4000),vflip=bool(word&0x8000),size=16 if mask&(128>>(j%8)) else 8,raw_word=word,external_palette=(word>>9)&7>=2))
        result.append(dict(frame=f,offset=start,end=p,objects=objects))
    return base,result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('rom');ap.add_argument('--out',required=True);a=ap.parse_args();b=Path(a.rom).read_bytes()
    if hashlib.sha256(b).hexdigest()!=SHA:raise SystemExit('verified Rev1 only')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    from PIL import Image,ImageDraw
    gp=readptr(b,0xa88b3,9);gfx,used=decompress(b,pc(gp));atlas=planar_tiles(gfx,16)
    pp=readptr(b,0xa87de,9);pal=struct.unpack('<128H',b[pc(pp):pc(pp)+256]);records=[]
    for ix in [20,21]:
        ptr=readptr(b,0xa8ce9,ix);d,cused=decompress(b,pc(ptr));base,fs=frames(d)
        for f in fs:
            im=Image.new('RGBA',(160,160));draworder=list(reversed(f['objects']))
            for ob in draworder:
                if ob['external_palette']:continue
                s=ob['size'];o=Image.new('RGBA',(s,s))
                for yy in range(s):
                    for xx in range(s):
                        ti=ob['tile']+(yy//8)*16+xx//8
                        if ti>=len(gfx)//32:continue
                        v=atlas.getpixel(((ti%16)*8+xx%8,(ti//16)*8+yy%8))
                        if v:o.putpixel((xx,yy),(*snes_rgb(pal[ob['palette']*16+v]),255))
                if ob['hflip']:o=o.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                if ob['vflip']:o=o.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                im.alpha_composite(o,(ob['x']+64,ob['y']+96))
            im.save(out/f'pegasus-anim{ix}-frame{f["frame"]:02d}.png')
        sheet=Image.new('RGB',(5*320,((len(fs)+4)//5)*340),'#777');dr=ImageDraw.Draw(sheet)
        for f in fs:
            im=Image.open(out/f'pegasus-anim{ix}-frame{f["frame"]:02d}.png').resize((320,320),Image.Resampling.NEAREST);x=f['frame']%5*320;y=f['frame']//5*340;sheet.paste(im,(x,y+20),im);dr.text((x,y),str(f['frame']),fill='white')
        sheet.save(out/f'pegasus-anim{ix}-sheet.png')
        records.append(dict(selector_index=ix,selector_pair=list(b[0xa8c36+ix*2:0xa8c38+ix*2]),pointer_bus=f'{ptr:06x}',pc_offset=f'{pc(ptr):06x}',compressed_bytes=cused,decoded_bytes=len(d),oam_table_offset=base,header_hex=d[:20].hex(),frames=fs))
    (out/'pegasus_metadata.json').write_text(json.dumps(dict(rom_sha256=SHA,gfx_bus=f'{gp:06x}',gfx_pc=f'{pc(gp):06x}',gfx_compressed_bytes=used,gfx_decoded_bytes=len(gfx),palette_bus=f'{pp:06x}',animations=records,limitations=['Offline stored OAM previews, not emulator verification','External weapon-palette objects omitted','Animation timeline opcodes not decoded']),indent=2)+'\n')
if __name__=='__main__':main()

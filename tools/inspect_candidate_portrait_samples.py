#!/usr/bin/env python3
"""Read-only portrait sampling at visually checked hair points, never dominant color."""
import argparse,json,hashlib,struct
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from inspect_rom import decompress,portrait_image,snes_rgb
from inspect_pegasus_frames import pc,SHA
DATA=[('オグマ',13,17,0x401f0,'黄・金',(25,10)),('ナバール',18,17,0x4030e,'暗い茶',(20,8)),('シーザ',25,17,0x404a1,'黄土・暗い金',(20,8)),('ラディ',26,17,0x404b4,'赤',(20,8)),('アストリア',43,18,0x406df,'黄',(20,8)),('サムソン',38,18,0x40765,'青',(20,8)),('ジュリアン',15,19,0x402e8,'赤',(20,8)),('リカード',7,19,0x40440,'青',(20,8)),('レナ',16,22,0x402fb,'赤',(20,8)),('マリア',29,22,0x40631,'赤',(20,8)),('エリス',50,22,0x407ef,'青',(20,8))]
p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--out',default='private/candidate-faces');p.add_argument('--metadata',required=True);a=p.parse_args();b=Path(a.rom).read_bytes();assert hashlib.sha256(b).hexdigest()==SHA;out=Path(a.out);out.mkdir(exist_ok=True,parents=True);recs=[]
for name,pid,cl,rp,hue,xy in DATA:
 rec=b[rp:rp+19];assert rec[1]==cl and rec[7]==pid
 bus=int.from_bytes(b[0x40eb0+pid*3:0x40eb3+pid*3],'little');raw,n=decompress(b,pc(bus));im=portrait_image(raw);pal=struct.unpack('<16H',b[0x2be800+pid*32:0x2be820+pid*32]);ix=im.getpixel(xy);rgb=snes_rgb(pal[ix]);im.putpalette([v for w in pal for v in snes_rgb(w)]);im.convert('RGB').save(out/f'portrait-{pid:02x}.png')
 recs.append(dict(name_ja=name,unit_id=rec[0],name_id=rec[3],portrait_id=pid,unit_class=cl,record_pc=f'{rp:06x}',record_sha256=hashlib.sha256(rec).hexdigest(),portrait_pointer_bus=f'{bus:06x}',compressed_bytes=n,decoded_sha256=hashlib.sha256(raw).hexdigest(),observed_hue=hue,hair_sample_xy=list(xy),palette_index=ix,bgr555=f'{pal[ix]:04x}',rgb=list(rgb),adopted_at_sampling=False))
Path(a.metadata).write_text(json.dumps(dict(rom_sha256=SHA,method='Manually viewed portrait, sampled one hair point. Not dominant color, not full hair mask or proposed battle palette.',records=recs),ensure_ascii=False,indent=2)+'\n')

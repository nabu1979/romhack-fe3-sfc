from pathlib import Path
import sys,json,hashlib,struct
from PIL import Image,ImageDraw,ImageFont
W=Path(__file__).resolve().parents[1];sys.path.insert(0,str(W/'tools'))
from inspect_rom import decompress,snes_rgb
from inspect_pegasus_frames import pc,readptr,frames
from build_dismounted_patch import get_pixel
import argparse
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=W/'private/review-gallery');args=p.parse_args();OUT=args.out;OUT.mkdir(parents=True,exist_ok=True)
ORIG=W/'private/Fire Emblem - Monshou no Nazo (Japan) (Rev 1).sfc';NEW=W/'private/social-guard-v8.sfc'
b=ORIG.read_bytes();n=NEW.read_bytes()
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fonts={s:ImageFont.truetype(F,s,index=0) for s in (13,15,18,22,27)}
def text(d,xy,s,size=18,fill='#f0f2f5'):d.text(xy,s,font=fonts[size],fill=fill)
# Explicit selected implementation branches. This is a static view, not executing selector or game logic.
rows=[
 dict(title='ペガサスナイト',cl=9,anim=20,people=[('パオラ',0x2f,66),('エスト',0x2a,68)],page=1),
 dict(title='下馬ナイト（女性）',cl=6,anim=14,gfx=0x310000,an=0x315000,people=[('パオラ',0x2f,69),('エスト',0x2a,71)],page=1),
 dict(title='傭兵',cl=0x11,anim=30,gfx=0x338000,an=0x340000,people=[('オグマ',13,73),('ナバール',18,74),('シーザ',25,78),('ラディ',26,79)],page=2),
 dict(title='勇者',cl=0x12,anim=32,gfx=0x358000,an=0x360000,people=[('オグマ',13,75),('ナバール',18,76),('サムソン',38,80)],page=2),
 dict(title='シスター',cl=0x16,anim=39,people=[('エリス',50,72)],page=3),
 dict(title='司祭（女性）',cl=0x18,anim=43,people=[('エリス',50,77)],page=3),
 dict(title='ハンター／ホースメン下馬',cl=0xb,anim=24,gfx=0x388000,people=[('カシム',12,81),('ウルフ（下馬）',20,84)],page=4),
 dict(title='ホースメン',cl=0xe,anim=28,people=[('ウルフ',20,83)],page=4),
 dict(title='スナイパー',cl=0xc,anim=26,people=[('ジョルジュ',32,82)],page=4)]
# Validate animation selector class against actual ROM; infer first selector for any mistaken guessed id.
records=[]
def render(row,patched=False,index=None):
 data=n if patched else b
 gp=row.get('gfx') if patched else None
 if gp is None:gp=pc(readptr(b,0xa88b3,row['cl']))
 g,_=decompress(data,gp)
 ap=row.get('an') if patched else None
 if ap is None:ap=pc(readptr(b,0xa8ce9,row['anim']))
 a,_=decompress(data,ap);_,fs=frames(a);f=fs[0]
 pp=row.get('palette_pc',pc(readptr(n,0x3c4000,index))) if patched else pc(readptr(b,0xa87de,row['cl']))
 pal=list(struct.unpack('<128H',data[pp:pp+256]));
 if row.get('palette_override'): pal=row['palette_override']
 im=Image.new('RGBA',(256,256));unknown=set();external=0
 for ob in reversed(f['objects']):
  if ob['palette']>=2:external+=1;continue
  for y in range(ob['size']):
   for x in range(ob['size']):
    t=ob['tile']+y//8*16+x//8
    if t>=len(g)//32:unknown.add(t);continue
    v=get_pixel(g,t,x%8,y%8)
    if not v:continue
    sx=100+ob['x']+(ob['size']-1-x if ob['hflip'] else x);sy=128+ob['y']+(ob['size']-1-y if ob['vflip'] else y)
    im.putpixel((sx,sy),(*snes_rgb(pal[ob['palette']*16+v]),255))
 return im,dict(gfx_pc=hex(gp),anim_pc=hex(ap),palette_pc=hex(pp),frame=0,palette_half=0,external_objects_omitted=external,out_of_atlas_tiles=sorted(unknown))
rows.append(dict(title='ソシアルナイト下馬（男性）',cl=5,anim=12,people=[('アベル',4,86),('ロシェ',22,87),('ルーク',98,88),('ロディ',99,89)],page=5))
# Promotion entries requested for visual comparison, not silently added to selector.
rows[1]['people'].append(('セシル',97,85))
rows[3]['people'] += [('シーザ（昇格案）',25,'caesar-hero'),('ラディ（昇格案）',26,'radd-hero')]
rows[7]['people'].append(('カシム（昇格案）',12,'castor-horse'))

def getpal(index):
 pp=pc(readptr(n,0x3c4000,index));return list(struct.unpack('<128H',n[pp:pp+256]))
def proposal(row,pid):
 if pid in ('caesar-hero','radd-hero'):
  source=getpal(78 if pid=='caesar-hero' else 79);p=getpal(75)
  for h in (0,64):
   p[h+26]=source[h+24];p[h+30]=source[h+25]
  return dict(row,palette_override=p),75
 if pid=='castor-horse':
  source=getpal(81);p=getpal(83)
  for h in (0,64):
   for a,z in [(4,15),(9,8),(10,9)]:p[h+z]=source[h+a]
  return dict(row,palette_override=p),83
 return row,pid
for row in rows:
 candidates=[i for i in range(89) if b[0xa8c36+2*i]==row['cl']]
 if row['anim'] not in candidates:row['anim']=candidates[0]
 imgs=[]
 for name,nid,pid in [('デフォルト',None,None)]+row['people']:
  r,p=proposal(row,pid);im,meta=render(r,nid is not None,p)
  imgs.append(im);records.append(dict(class_id=f'{row["cl"]:02X}',title=row['title'],name=name,name_id=nid,palette_index=pid,preview_only=isinstance(pid,str),**meta))
 boxes=[x.getbbox() for x in imgs];bbox=(min(x[0] for x in boxes),min(x[1] for x in boxes),max(x[2] for x in boxes),max(x[3] for x in boxes));row['images']=[im.crop(bbox) for im in imgs]
for page in sorted({r['page'] for r in rows}):
 selected=[r for r in rows if r['page']==page];cols=max(len(r['images']) for r in selected);cw=220;width=max(760,cols*cw+32);rh=300;height=110+rh*len(selected)+100
 im=Image.new('RGB',(width,height),'#111820');d=ImageDraw.Draw(im)
 text(d,(20,12),'髪色比較・訂正版',27)
 text(d,(20,52),'各兵種の左端が原版。静的再構成であり、ゲーム実行画面ではありません。',15)
 text(d,(20,78),'昇格案は比較専用。カチュア除外／ドラゴン全員保留／パラディン原版固定。',15,'#aebdcd')
 for ri,r in enumerate(selected):
  top=110+ri*rh;text(d,(20,top),r['title'],22)
  labels=['デフォルト']+[p[0] for p in r['people']]
  for ci,(pic,label) in enumerate(zip(r['images'],labels)):
   x=16+ci*cw;d.rounded_rectangle((x,top+37,x+cw-10,top+285),radius=9,fill='#23313b',outline='#506171');text(d,(x+10,top+47),label,15)
   scale=min(4,190//max(1,pic.width),170//max(1,pic.height));pic=pic.resize((pic.width*scale,pic.height*scale),Image.Resampling.NEAREST);im.paste(pic,(x+(cw-10-pic.width)//2,top+85),pic)
   text(d,(x+10,top+259),'比較専用・未採用' if '案' in label else ('原版' if ci==0 else '改修データ'),13,'#bacbd6')
 text(d,(20,height-80),'元ROMのframe 0、palette前半。外部武器・演出OBJは省略。',15,'#bacbd6')
 text(d,(20,height-52),f'原版 {hashlib.sha256(b).hexdigest()[:12]} ／ 色訂正版 {hashlib.sha256(n).hexdigest()[:12]}',13,'#bacbd6')
 im.save(OUT/f'comparison-{page}.png')
(OUT/'manifest.json').write_text(json.dumps(dict(original_sha256=hashlib.sha256(b).hexdigest(),revised_sha256=hashlib.sha256(n).hexdigest(),rows=records),indent=2,ensure_ascii=False)+'\n')

from pathlib import Path
src=Path('fe3-work/tools/build_review_gallery.py').read_text().replace('social-guard-v8.sfc','reviewed-scope-v9.sfc').replace('0x3c4000','0x3d4000')
# Reuse only extraction functions without the old rendering/layout execution.
ns={'__file__':str(Path('fe3-work/tools/build_review_gallery.py').resolve())}
exec(src[:src.index('for row in rows:')],ns)
globals().update({k:v for k,v in ns.items() if not k.startswith('__')})
OUT=W/'private/aligned-gallery';OUT.mkdir(exist_ok=True)
# Each page has fixed column identities across every row.
def cell(row,pid): return (row,pid)
def row(cl,anim,**kw): return dict(cl=cl,anim=anim,**kw)
peg=row(9,20);fem=row(6,14,gfx=0x310000,an=0x315000)
merc=row(17,30,gfx=0x338000,an=0x340000);hero=row(18,32,gfx=0x358000,an=0x360000)
hunt=row(11,24,gfx=0x388000);horse=row(14,28);sniper=row(12,26);male=row(5,12)
rmerc=merc;rhero=hero
pages=[('傭兵・勇者',['原版','オグマ','ナバール','シーザ','ラディ','サムソン'],[
 ('傭兵',[cell(merc,None),cell(merc,73),cell(merc,74),cell(merc,78),cell(rmerc,79),None]),
 ('勇者',[cell(hero,None),cell(hero,75),cell(hero,76),cell(hero,90),cell(rhero,91),cell(hero,80)])]),
 ('飛行系',['原版','パオラ','エスト','ミネルバ'],[
 ('ペガサスナイト／騎乗',[cell(peg,None),cell(peg,66),cell(peg,68),None]),
 ('ペガサスナイト／下馬',[cell(fem,None),cell(fem,69),cell(fem,71),None]),
 ('ドラゴンナイト／下馬',[cell(fem,None),cell(fem,69),cell(fem,71),cell(fem,93)])]),
 ('シスター・女性司祭',['原版','エリス'],[
 ('シスター',[cell(row(22,39),None),cell(row(22,39),72)]),
 ('司祭（女性）',[cell(row(24,43),None),cell(row(24,43),77)])]),
 ('弓兵系',['原版','カシム','ウルフ','ジョルジュ'],[
 ('ハンター',[cell(hunt,None),cell(hunt,81),None,None]),
 ('ホースメン／騎乗',[cell(horse,None),cell(horse,92),cell(horse,83),None]),
 ('ホースメン／下馬',[cell(hunt,None),cell(hunt,81),cell(hunt,84),None]),
 ('スナイパー',[cell(sniper,None),None,None,cell(sniper,82)])]),
 ('ソシアルナイト下馬',['原版','アベル','ロシェ','ルーク','ロディ','セシル'],[
 ('下馬（男性）',[cell(male,None),cell(male,86),cell(male,87),cell(male,88),cell(male,89),None]),
 ('下馬（女性）',[cell(fem,None),None,None,None,None,cell(fem,85)])])]
manifest=[]
for pi,(title,labels,rr) in enumerate(pages,1):
 cw=205;rh=260;left=25;width=max(720,len(labels)*cw+50);height=160+len(rr)*rh+75
 im=Image.new('RGB',(width,height),'#111820');d=ImageDraw.Draw(im)
 text(d,(25,16),title+'：髪色見本',27)
 text(d,(25,57),'原版データからの静的再構成。ゲーム実行画面ではありません。',15,'#bacbd6')
 text(d,(25,82),'各列は同じ人物。空欄「—」はその組合せの変更対象外。',15,'#bacbd6')
 for ci,label in enumerate(labels):text(d,(left+ci*cw+12,119),label,18)
 for ri,(label,cells) in enumerate(rr):
  top=155+ri*rh;text(d,(25,top),label,18)
  for ci,c in enumerate(cells):
   x=left+ci*cw;yt=top+32;d.rounded_rectangle((x,yt,x+cw-12,yt+215),radius=8,fill='#23313b',outline='#506171')
   if c is None:text(d,(x+88,yt+95),'—',22,'#80909c');continue
   if c=='pending':text(d,(x+20,yt+90),'色データ確認中',15);continue
   r,pid=c;r,pid2=proposal(r,pid)
   cand=[i for i in range(89) if b[0xa8c36+2*i]==r['cl']]
   if r['anim'] not in cand:r=dict(r,anim=cand[0])
   pic,meta=render(r,pid is not None,pid2);bbox=pic.getbbox();pic=pic.crop(bbox)
   scale=min(4,175//pic.width,160//pic.height);pic=pic.resize((pic.width*scale,pic.height*scale),Image.Resampling.NEAREST)
   im.paste(pic,(x+(cw-12-pic.width)//2,yt+24+(160-pic.height)//2),pic)
   note='原版' if pid is None else '変更案'
   if pid==93:note='顔の髪色を基準にした案'
   if pi==1 and ri==1 and ci==1:note='原版の髪色を維持'
   text(d,(x+12,yt+188),note,13,'#bacbd6')
   manifest.append(dict(page=pi,row=label,name=labels[ci],palette=pid,**meta))
 text(d,(25,height-53),'髪色のみを比較。武器・演出の一部を省略／全行動での動作確認は別途。',15,'#bacbd6')
 im.save(OUT/f'{pi:02d}.png')
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(OUT)

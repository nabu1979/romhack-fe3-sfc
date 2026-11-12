# エリス / シスター16: 主髪色10のみの安全範囲

本人採用: エリス。対象はname32/class16のみ。他のシスター・昇格class18を採用しない。

原ROMの全12保存frameを再抽出。頭部拡大とpalette index格子を目視確認した結果、赤い主髪色10を変更許可範囲とする。42個のsource pixelが6framesで各14回、合計84 OBJ pixelとして使われる。frame0,1,2,3,9,10以外に色10は出現しない。

- 色9/3: 頭頂・右側の青い頭飾り。衣装にも使用するので変更しない。
- 色14(E)/13(D): 顔の陰影・輪郭、衣装や腕との境界でも使用。髪端か顔輪郭か曖昧な部分を髪と認定しない。全て元値のまま。
- 全髪の意味的maskを完成したとは主張しない。今回のmaskは**確実な主髪色10のみ**。暗部や輪郭を勝手に青へ変更しない。

顔32の実pixel `(20,8)`、index10の原BGR555 `6DA6`（青）を色相根拠にする。元戦闘色のHLS明度・彩度を各half独立に保持し、色相だけ置換してBGR555へ最近傍量子化する。

| palette word index | 元BGR555 | HLS明度/彩度 | 提案BGR555 |
|---|---|---|---|
| 10（前半） | 001F | 0.5 / 1.0 | 7D40 |
| 74（後半） | 481F | 0.5 / 1.0 | 7D40 |

両halfの元色は異なるが明度/彩度は同じなので、同じ顔色相への置換後は同値になる。元顔paletteの色そのものをコピーした値ではない。量子化後の微小な色相誤差はBGR555の制約であり、知覚輝度一定を保証する方式ではない。

## 独立検証

[manifest](elice-hair-manifest.json)に原ROM SHA、GFX/OAM/palette hash、全許可sourcepixel、全frame OBJ occurrenceを保持。[report](elice-hair-static-report.json)は原GFX/OAMに対し、全12frames・両halfの2324非髪OBJpixelで元/候補BGR555を直接比較し差0。GFX/OAMは変更不可。許可palette bytes以外の変更もassertで拒否する。別ロード効果palette2以上はこの解析外で、runtime動作確認の代替ではない。

```sh
python tools/build_elice_hair_manifest.py "$ROM" --out /tmp/elice-manifest.json --report /tmp/elice-report.json
```

私的根拠画像: `private/requested-0x16/head-index-grid.png`。各頭部pixelのindexを原色に重ねたもので、正式画像・ROMへ変更を加えていない。ツールはROMを出力せず、manifestと検証reportだけを作成する。

# 採用弓兵3名の髪mask・原ROM解析

本人採用: カシム（ハンター0B）、ウルフ（ホースメン0E、下馬ハンター0B）、ジョルジュ（スナイパー0C）。他人物、カシムの昇格先は自動採用しない。盗賊・ソシアルナイトは対象外。

`tools/inspect_archer_hair.py` / [manifest](archer-hair-manifest.json) は原Rev1を読み、各兵種の全保存frameを照合。全姿勢の頭部を私的原画像で確認し、緑色の髪本体だけをmaskとした。暗い輪郭を追加で髪認定しない。

| 兵種 | 保存frame | 髪source pixels | 方法 | 両half非髪RGB検査 |
|---|---:|---:|---|---:|
|ハンター0B|24|128（9:55、10:41、15:32）|髪15だけ未使用4へ移す、9/10/4を個人色へ|6196、差分0|
|スナイパー0C|26|136（8:72、9:32、15:32）|個人palette8/9/15|7722、差分0|
|ホースメン0E|28|115（8:61、9:26、15:28）|個人palette8/9/15|29544、差分0|

ハンターの脚にある15は保持。4は全保存frameのpalette0で未使用。髪15の32 source pixelsは他paletteでの参照もなく、髪/非髪同一pixel衝突なし。OBJ分割・移動・増加は不要。gfxとpaletteは人物×classで同時選択し、共有原gfxを変更しない。

スナイパーとホースメンは全palette0の8/9/15が頭部に限定。馬・装飾・脚に同palette同index使用はなかった。palette1の同indexは変更しない。

## 外部paletteのみの保存frame

3兵種の末尾10frameはraw OAMが完全一致しpalette3だけを使用する。従前資料の「本体が未再現」は正確には「外部palette-only frameを描かなかった」。個人palette0の変更がこれらへ直接作用することはないため、本体の未確認髪として勝手に補完しない。manifestに各frameのpalette一覧と末尾hashを残す。外部素材を再構成した、または演出全部を実行したとは主張しない。

## 顔色と候補色

顔画像の頭髪領域を目視した上で原pixel(20,8)を採取。カシムportrait0Cの6DA6（青）、ウルフ14の58B6（紫）、ジョルジュ20の0F1F（黄）の色相を使用。単純最多色選択ではない。戦闘の原HLS明度・彩度を両half別に保持し、BGR555へ丸める。具体値はmanifestの`proposed_colours`。顔色そのもののコピーや知覚明度保証ではない。

## ウルフ下馬

原Rev1 PC09D9BDのroutineは `08 E2 20 C9 0E F0 36 ...`、09D9FAは `A9 0B 28 18 6B`。class0E（ホースメン）であればclass0B（ハンター）を返しcarry clear。騎士05/06へ分ける後続経路を通らない。参照source bank019.asm L93D9BD..D9FCと一致する。したがってname14/class0B用の別色をハンター原paletteから生成する。騎乗の色値をそのまま移植しない。

## 検証範囲

検査は候補色適用とハンターindex分離をメモリ内で作り、全保存frame/両halfの非髪RGBを比較したもの。新確認ROMは作っていない。自然下馬・実戦描画・魔法等の動的上書きは別途実行検証が必要。

source: https://github.com/minirop/fe3/blob/8e2f9ad31763a1c13ddecc098fafd546cf332de4/src/bank019.asm

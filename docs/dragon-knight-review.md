# ドラゴンナイト対象追加の再確認

本人の追加指示により、従来の「髪なしとして見送り」をそのまま流用せず、原Rev1の男女variant全保存frameと下馬先を再確認した。新人物の自動採用、兜の改色、新確認ROMの生成は行っていない。

## 原版のvariant

unit class0Aの正規化処理（Rev1 PC031B01）は、入力selector fieldが0ならbattle class2Fへ置換、非0なら0Aを維持する。直前のcallerは右$078B/左$078Cをそのfieldへ渡す。女性版だけを見て判断したのではなく、今回は両方を抽出した。

| battle variant | gfx | palette | 保存frame |
|---|---|---|---:|
|0A 女性側|C4F7D9|C2D1F1|22:15、23:20、計35|
|2F 男性側|C597E8|C2D2F1|82:15、83:20、計35|

実画素の根拠は私的 `private/dragon-review/poses.png`、`private/dragon-male-review/poses.png`、双方の`rider-closeup.png`。全姿勢を静的再構成したもので、自然な戦闘の実行記録ではない。外部武器paletteは従来extractorの制約どおり除外した。

女性側は赤・桃の頭装備、男性側は橙・金の兜を確認。姿勢が変わっても、明確に露出した髪の色領域は確認できなかった。頭の際の黒・暗灰pixelを髪と断定すると、輪郭や装備を変更する可能性があるためmaskに採用しない。緑色の竜の鬣・翼を人物の髪として扱わない。

**現時点で騎乗ドラゴンナイトに安全な髪maskは確定していない。対象追加は受けているが、実装済みとはしない。** 髪以外を変えない条件を維持するなら、兜を顔由来髪色へ変更することは不可。

## 三姉妹の昇格・下馬との関係

原Rev1 PC09D9BDの下馬変換はunit class0Aを騎士の分岐へ送り、portrait表09FFE5の一致で女性下馬class06を返す。表には三姉妹のportrait1B/1C/1Eが含まれる。男性など表外は05、ホースメン0Eは別分岐で0Bになる。

したがって三姉妹は次の関係となる。
- ペガサス09騎乗：既存の人物別髪色処理。
- 昇格ドラゴン0A騎乗：頭装備のため安全な髪mask未確定。無断で兜の色を変えない。
- ペガサス・ドラゴンから下馬06：どちらも既存の三姉妹name×class06処理の適用関係に入る。元の騎乗classを条件に追加する必要はない。既存の魔法等fallback条件は維持する。

自然な昇格→下馬の通しプレイまで今回実行した意味ではない。原変換コードとpalette/gfx選択条件に基づく適用関係の確認。

機械的根拠: [dragon-knight-review.json](dragon-knight-review.json)。原ROM・抽出画像はrepoへ入れない。

参照source:
- https://github.com/minirop/fe3/blob/8e2f9ad31763a1c13ddecc098fafd546cf332de4/src/bank006.asm
- https://github.com/minirop/fe3/blob/8e2f9ad31763a1c13ddecc098fafd546cf332de4/src/bank019.asm

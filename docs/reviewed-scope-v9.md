# 通常配置 v9: 追加対象統合と限定検証

## 反映内容

- 元ドラゴン0A → 女性下馬06: パオラ2F、エスト2A、ミネルバ1E。パオラ/エストは既採用のペガサス下馬の色と同じ。ミネルバは顔portrait1Eの(20,8)、BGR555 001Fの赤い色相を基準とする比較案。騎乗ドラゴンは変更しない。
- シーザ19/ラディ1A × 勇者12を追加。傭兵の主色/影と同じ色へ。
- カシム0C × ホースメン0Eを追加。下馬ハンター0Bは既存のカシム対象に一致。
- ラディ傭兵11/勇者12を原版ソシアル男性下馬05の髪主色/影に統一。傭兵の追加ハイライトだけ派生色。`config/radd-social-dismount-colours.json`を使用。
- パラディン騎乗/下馬、カチュア、未指定キャラへは拡張しない。ゲーム内の通常配置・進行・章・ユニット定義を変更しない。

## ビルド

原Rev1 SHA256 `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18` と、v8 SHA256 `6ffdec49703b528fa1d9c7c2caf7ceec55db939620e0142860add5cd9fdc4dbb` を検査する。

```sh
python tools/extend_reviewed_scope.py original.sfc social-guard-v8.sfc \
  --radd config/radd-social-dismount-colours.json \
  --out reviewed-scope-v9.sfc --report reviewed-scope-v9.json
```

出力SHA256: `d4339da124da93fd54e3b834f15abe37c056317b593a2464df59d461253fe0fb`。
新規コードはPC3D0000/3D1000/3D2000、palette tableは3D4000、追加paletteは90〜93。既存の分離済みgraphics/animationを再利用し、非対象はv8経路へ委譲。新規経路は両武器が物理00〜28（09を除く）の条件を維持。

## 検証結果と限界

- `FE3_ROM`を指定した既存＋追加テスト48件成功。
- 追加palette/graphics/animation selectorは左右、元兵種、魔法等のfallback、スタック・フラグ保持を単体検査。
- 傭兵/勇者/女性下馬の分離bufferとホースメンの格納frameで非髪RGB差0。
- 実エミュの戦闘開始直前WRAM fixtureによる23条件の180F比較。追加8条件×左右、既存ペガサス由来下馬1条件、除外6条件。全ケース180F到達。除外6条件は原版と描画/CGRAM差0。
- 対象側の画像差には読み込み時間・UI進行差が混在する。画素差数を髪だけ変わった証明としない。髪以外の保存は別の静的検査で確認。
- 自然な昇格/下馬、連続戦闘、全攻撃/被弾/死亡/特殊効果は未完了。魔法・雷剣の既存原版fallback制約は残る。完成保証や全行動検証済みとは扱わない。

[機械検証記録](reviewed-scope-v9-verification.json)。ROM/IPSはローカル生成のみ。GitHubへROMを保存せず、新たな確認専用ROMは配布しない。比較画像は`tools/build_aligned_review_gallery.py`で生成する静的再構成であり、実エミュ画面と区別する。色の最終判断は本人の比較結果を待つ。

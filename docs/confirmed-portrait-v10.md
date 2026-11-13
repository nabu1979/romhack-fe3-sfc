# 顔の最多髪色・確定版 v10

2026-11-13、本人が「私が具体的に指定したものは忘れて先ほどの基準で再作成して」と指定。17人の顔髪領域の最多色を主色とした5枚の見本を確認し、「とても良くなった。確定でよい」と承認した（Slack message 1794536177.224939）。
旧個別色指定は撤回し、オグマ勇者を含む全対象を今回の見本へ統一する。対象者・兵種の追加や除外条件変更はしない。

## 色の正本と再現
- [確定色と集計値](../config/confirmed-portrait-hair-colours.json)
- [集計範囲仕様](../config/confirmed-portrait-hair-masks.json)
- [実際に集計した48×64マスク画素](../config/confirmed-portrait-hair-mask-pixels.json)
- [適用スクリプト](../tools/apply_confirmed_portrait_colours.py)
- [検証結果](confirmed-portrait-v10-verification.json)

髪マスクは目視した空間領域＋髪パレット色。黒輪郭、肌・装備、曖昧な境界、1〜2画素の孤立点を保守的に除く。全髪画素の完全な意味分割ではなく、開示した範囲内での集計。同色BGR555はpalette indexを超えて合算。全員の最多色は一意。オグマは191対162画素で差が比較的小さい。

主色は最多色そのもの。影/明色は同じマスク内で主色より暗い/明るい色の最多色。不在なら記録した派生式（影0.65倍、明色は白へ25%混合）を使用。戦闘側の陰影の位置・段数は変えない。各人の昇格前後・下馬で主色値を同じにする。

## 適用
通常配置v9 SHA256 `d4339da124da93fd54e3b834f15abe37c056317b593a2464df59d461253fe0fb` に対し、26の人物別paletteの髪用entryを上書きする。顔17人のpalette両半分に適用。
v10 SHA256: `0544aa246bdeb05b4c72b6ed15018bd5fda13580e651c3edd6a9d998f0b65381`。

```sh
python tools/apply_confirmed_portrait_colours.py /path/to/reviewed-scope-v9.sfc \
  --out /path/to/confirmed-portrait-v10.sfc --report /path/to/report.json
FE3_ROM=/path/to/original.sfc FE3_V9_ROM=/path/to/reviewed-scope-v9.sfc \
  python -m unittest discover -s tests
```

## 検証範囲
- 51単体テスト合格（ROM依存を含む）。
- v9との差は235 bytes。髪paletteとchecksum以外の差分0。selector、graphics、animation、人物/章配置は同一。
- 提示済みの静的見本の対象29セルをv10から再描画し、全セルの画素が完全一致。
- 対象外への分岐や元騎乗兵種guardはv9と同一。パラディン騎乗/下馬、カチュア、騎乗ドラゴン、騎乗ソシアルを新たに変更しない。
- bsnes/libretroの準備済み戦闘状態で23条件×原版/v10を各180F実行。除外6条件は画素・CGRAMとも差0。対象条件では色変化を確認したが、画面全差分にはUI/読込タイミング差も含むため「全差分が髪だけ」とは主張しない。
- この確認は全行動・自然進行による通し試験ではない。既存の魔法等で原版fallbackする制約と読込遅延は残る。
- 原ROMおよび通常配置ROMはGitHubに含めない。新しい確認専用ROMを提供しない。


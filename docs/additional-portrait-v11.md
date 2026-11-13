# 追加7名の確定見本を統合した v11

2026-11-13、本人が追加7名の顔髪最多色による4枚の見本に「これで実装して」と指示。見本をそのまま採用し、v10の17名を保持して合計24名とする。通常配置ROMのみを生成し、確認用の章・ユニット配置変更ROMは作成しない。ROM本体はGitHubに保存しない。

## 適用範囲
IDは16進。人物IDと顔IDを混同しない。

| 人物 | name ID | 顔ID | 対象class |
|---|---|---|---|
| サムトー | 70 | 82 | 傭兵11・勇者12 |
| マリーシア | 6E | 80 | シスター16・司祭女18 |
| ユミナ | 69 | 7C | シスター16・司祭女18 |
| ニーナ | 86 | 61 | 司祭女18 |
| リンダ | 1F | 8D | 昇格後司祭女18のみ |
| ウォレン | 65 | 79 | ハンター0B・ホースメン0E・下馬ハンター0B |
| ハーディン | 13 | 13 | ソシアルナイト由来の男性下馬05のみ（元兵種03） |

リンダは提示・承認した第2部の顔8Dの髪色を使用する。第1部の顔1Fとは別絵だが、両部で名前ID1Fが共通であるため、両部の司祭女に同じ承認色を適用する。魔道士17は変更しない。ハーディンはターバン下に見える茶髪だけを採取し、ターバン・髭は含めない。騎乗ソシアル、騎乗/下馬パラディンは一切変更しない。

人物対応は原Rev1の48entry配置pointer tableから到達する19byte記録のname/portrait fieldsで確認。サムトー40B28、マリーシア408D6、ユミナ40A7B、ニーナ40D22/40DCE、ウォレン409BB、リンダ40658（第1部）/409CE（第2部）、ハーディン403CD。これらはtable到達性の確認であり、その章の自然進行を実行した証明ではない。

## 色と実装
- [承認色・集計](../config/additional-portrait-hair-colours.json)
- [顔髪領域指定](../config/additional-portrait-hair-masks.json)
- [実際の集計マスク](../config/additional-portrait-hair-mask-pixels.json)
- [適用スクリプト](../tools/add_additional_portrait_targets.py)
- [単体テスト](../tests/test_additional_portrait_targets.py)
- [検証記録](additional-portrait-v11-verification.json)

最多色・影・明部の算出方法はv10と同じ。手動で指定した髪領域とpalette色の交差であり、完全な意味分割ではない。リンダは上位2色が僅差、ニーナは差15画素という感度を持つが、本人が提示見本を承認した値を変更しない。

v10をhashで固定し、新規palette94〜104と限定selectorを空き領域3E0000以降に追加する。テーブルを3E4000に複製し、既存94entryは元pointerを保持。グラフィックとアニメは既存の髪分離済みclass資産を共用し、新しい形状変更はない。人物/章配置、能力、顔グラフィック、テキストは変更しない。

傭兵・勇者・ハンターの新規分岐は双方の物理武器（00〜28、09除外）に限定し、魔法等ではv10の元経路に戻す。シスター・司祭女・ホースメンと男性下馬はpalette-onlyの既存class方式を使う。ハーディンは元兵種03のguard付き。パラディン除外を昇格指示で拡張しない。

```sh
python tools/add_additional_portrait_targets.py /path/to/confirmed-portrait-v10.sfc \
  --out /path/to/additional-portrait-v11.sfc --report /path/to/report.json
FE3_ROM=/path/to/original.sfc FE3_V9_ROM=/path/to/reviewed-scope-v9.sfc \
  FE3_V10_ROM=/path/to/confirmed-portrait-v10.sfc python -m unittest discover -s tests
```

v11 SHA256 `631cffc56eadfc292c68bb9e37bf99c221a8141091d4bc6e4808e60a93dc6f24`、4,194,304 bytes。v10との差4,669 bytesは追加palette/selector/tableとhook/checksumに限定。

## 検証
- ROM依存を含む57単体テスト合格。対象class/name、元兵種guard、魔法fallback、register/stack復元、既存領域不変を確認。
- 保存した7名の髪マスクを原ROMから再集計し、全員の色別画素数が保存値と一致。
- 承認済み4枚の見本の対象12セルを新ROMのpaletteで再描画し、全画素一致。見本は静的描画であり実行画像ではない。
- 新paletteは既存classのpaletteから複製し、髪専用entry以外は全128word一致。元17名のpalette・graphics・animation・selector領域はbyte一致。既存classの非髪分離の根拠を継承し、形状や髪maskは変更しない。
- bsnes/libretroで65条件×v10/v11各180Fを比較。追加12組合せ×左右=24条件で正しい描画classと色変化を確認。既存26palette条件・除外9条件・魔法fallback6条件の計41条件は同フレーム画素とCGRAMが一致。[実行検証の全条件](additional-portrait-v11-runtime.json)を参照。
- 初期の僧侶/女性等fixtureでは不適切な剣/gender設定により別classがロードされたため、正しい杖・gender等へ修正して再実行し、無効なfixtureを髪色確認へ算入していない。
- サムトーの傭兵/勇者は読み込み位相差があるため、同一フレームの画面差には髪以外の時刻差も含む。これを非髪描画変更と断定せず、髪以外の保持は静的分離・palette一致で別途検証する。今回の全画素動的な髪限定証明ではない。
- 自然加入、昇格操作、下馬操作を経た通しプレイ・全武器・全行動・実機は未検証。既存の読込タイミング差は解消していない。

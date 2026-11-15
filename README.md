# romhack-fe3-sfc

SFC『ファイアーエムブレム 紋章の謎』日本語Rev1を対象に、原作を尊重しながら、承認済みの**髪色変更・操作追加・不具合修正**を行うプロジェクト。現在は髪色だけの試作ではない。

## 現在の保存版（2026-11-16）

**v11 / MapControls / YToggle / CapricornFix / PanSpeed / PrepLR / StaffYFix / TransformDragonY / StaffTargetHair**

杖の対象にも既存の個別髪色を適用。原作の演出色変化・音処理は維持。チェイニー/竜石Y等の前段機能を含み、踊りは変更しない。

- [Drive保存ROM](https://drive.google.com/file/d/1n8L42NLerFcTdVP9g8cdCa4-f-CDFowo/view?usp=drivesdk)。新名保存後、再取得して全byte一致を確認。
- 統合ROM SHA256: `c31566900cb10749561e67bcb8b7a19abf1dedf5550771652878be65a2c627ca`、4,194,304 bytes。
- [杖対象の個別表示・検証と限界](docs/staff-recipient-hair.md)。ライブ/リカバー/リライブの表示・回復・通常マップ復帰・次操作を確認。音指示は一致するが追加素材ロードで0～1フレームの位相差があり、PCM完全一致は保証しない。
- ROM本体はGoogle Driveで管理し、GitHubには保存しない。旧保存版を上書きしない。

### 直前のチェイニー・竜石Y保存版

- SHA256: `d53e2760b7eb053841af3def7b133bdcb87112e35182bc3cb4d5f82783b38874`
- [Drive旧保存ROM](https://drive.google.com/file/d/1Zr2NC5glqeNLGqiEcG15RY6HJTnZY1v8/view)。杖対象の個別表示追加前。
- [前段31条件の統合検証](research/action-y-integration-v2/README.md)。今回の全機能再検証を意味しない。

### 直前の杖保存版

- SHA256: `b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b`
- [Drive杖保存ROM](https://drive.google.com/file/d/1Xyn3VHHp674RiTiPiFscFpq14DoTP20a/view)。これはTransformDragonYを含まない旧版。
- [杖Y修正と制約](docs/staff-y-animation.md)。ライブ/リブロー20条件。今回の統合はこの段階を基準にする。

## 見回し・出撃前操作（2026-11-14保存済み）

前段YToggle版を基準に、章開始見回しのA保持加速と、出撃前「マップをみる」のL/R敵巡回を追加した。統合出力SHA256は `fe62d9e9d547c61b9e283d94cb0750c97904f664d3a8cb863a2b6904b3a8cf31`。Drive上の基準ROMを取得しSHAを照合済み。[仕様・統合検証と限界](docs/opening-preparation-integration.md)。

- A保持は見回しスクロールだけを最大4倍stepにする。離すと通常速度。音声エンジンを倍速にしない。
- 出撃前マップのL/RはStart不要で敵を順/逆巡回。通常マップの味方巡回とは別の状態に限定する。

## 実装済みの内容

|機能|現在の仕様|詳細|
|---|---|---|
|戦闘の髪色|採用24名の人物×兵種・騎乗元条件に限定。顔の髪領域の最多色を主色にし、髪以外の見た目を維持|[対象一覧](docs/target-roster.md)、[v10](docs/confirmed-portrait-v10.md)、[v11](docs/additional-portrait-v11.md)|
|自軍Y決定|攻撃対象の最終決定でYを使うと、その戦闘だけ元設定のオフ→リアル、リアル/ノーマル→オフ。Aは元設定どおり|[Y切替](docs/y-animation-toggle.md)|
|杖対象の髪色|既存の人物・兵種条件のまま受け手の個別表示を許可。原作の演出色変化を維持|[仕様・検証](docs/staff-recipient-hair.md)|
|杖Y決定|ライブ/リブロー等の対象決定で同じ一回限定切替。全体杖等の対象選択なし経路は未確認|[杖Y修正](docs/staff-y-animation.md)|
|チェイニー変身Y|対象決定Yでオフ→リアル、リアル/ノーマル→オフ。Aは設定維持|[変身](docs/transform-y-animation.md)|
|竜石Y|竜石選択でY決定し一回限定切替。A/X/B・通常道具の既存操作を維持。火竜石fixtureで検証|[竜石](research/dragon-y/README.md)|
|敵フェーズY保持|敵攻撃の演出決定時にYが押されていれば、同じ一戦限定切替。次戦に持ち越さず、保存設定も変えない|[Y切替](docs/y-animation-toggle.md)|
|L/R巡回|自由マップで未行動の味方へ順送り/逆送り。Start+L/Rは敵へ。原作のY順送りを維持|[L/R](docs/lr-unit-cycle.md)|
|B移動範囲確認|自由マップのユニット上で範囲を表示し、A/Bで閉じる。移動確定・行動消費なし。空地や既存キャンセル操作と区別|[B確認](docs/b-range-preview.md)|
|星のカプコーン|所持品判定の境界誤りを直し、原作に存在する成長率補正表を有効化。他のかけら・オーブを維持|[修正と検証](docs/capricorn-growth-fix.md)|

原作の強制戦闘演出例外は維持するため、Yであらゆる戦闘を強制的にオフにする機能ではない。戦闘計算・能力・配置などの無関係な変更は行わない。音の維持を重視し、音の差が出た処理高速化の試作は配布版に採用していない。

## 検証済み範囲と残る制約

- 各版の単体テスト、静的差分、bsnesによる限定条件の実ROM検証を実施。髪色v11、マップ操作、カプコーン、Y切替の結果はそれぞれの詳細記録に分ける。
- 攻撃用Y切替は実CPU262,144ケース、自軍/敵の計24条件、敵の次戦でYを解除する条件を確認。ユーザーが比較音声を聴き、採用を承認した。
- 全章・全イベント・全武器・自然加入/昇格/下馬の通しプレイ、実機・Android全体の検証完了は主張しない。fixtureによる試験と自然操作を区別する。
- 魔法等で原版の髪色へ戻る既存fallback、髪分離処理による読み込み位相差は残る。全条件の音声PCMビット一致も保証しない。
- 最新Y切替時に既存機能の全ケースを再実行したわけではない。変更領域外のbyte一致と、各段階の検証を混同しない。

## 開発・再現

[現行要件](docs/requirements.md) / [髪色の採用対象](docs/target-roster.md) / [資料索引・履歴](docs/README.md)

ビルダーは入力SHAやhookを固定した**段階適用**であり、どのROMにも直接適用できる汎用パッチではない。最新段階は、髪色v11 → 自軍Y旧OFF → マップ操作/敵Y旧OFF → カプコーン修正 → Y切替 → 見回し/出撃前操作 → 杖Y修正 → チェイニー/竜石Y統合 → 杖対象の個別表示。Y切替が旧OFF固定仕様を置き換える。[再現手順](docs/current-build.md)を参照。

`tools/` はビルダー・解析ツール、`config/` は承認色とmask等、`tests/` は自動試験、`research/` は検証記録・再現用コード。過去の試作や未採用案は履歴として保持する。古い文書の「現在」「候補」はその文書作成時点を表し、現在の仕様は本READMEと現行要件を入口に確認する。

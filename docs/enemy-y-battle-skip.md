# 敵ターンのY保持による一戦限定の演出OFF

> 履歴資料: この文書は作成時点の版・検証結果を保存している。現在の配布版と操作仕様は[README](../README.md)、適用順は[現行ビルド手順](current-build.md)を参照。旧Yの常時OFF仕様は最新のY切替で置き換えられている。

## 操作と境界

- 敵フェーズで、敵の攻撃対象・武器が決まった後、原作が演出設定を読み取る時点にYが押されていれば、その一戦だけ原作OFF経路を選ぶ。
- 戦闘画面が開いてからの中断操作ではない。
- 自軍のA/Y対象決定は既存の実装を維持する。
- ユニットごとの永続オプションへ書き込まない。Yを放せば次の敵戦闘は元設定に従う。
- 原作の人物・武器による強制演出例外は残す。全イベントを無条件に飛ばすものではない。

## 変更箇所

`tools/add_enemy_y_battle_skip.py` は既配布v11+自軍Y版（SHA256 `2db24a5e08bc935ce930a414971f3f631b2e4b695df97b2095580fffbc61dbf6`）だけを受け付ける。既存の演出設定hookコードPC `$3F1100` を50byteに拡張する。他のROM変更はchecksum/header4byteのみ。追加RAMなし。

原作の敵ターン開始処理は `$07D3` に1を設定し、演出選択でも同じphaseを用いる。Rev1 `$83937E` の既存hookでphase byteが1の場合のみ保持入力 `$0125` bit `$4000` を見る。新規押下 `$0127` ではないので、移動中から押していても成立する。自軍phaseは既存のY確定マーカーをそのまま使う。敵phaseはそのマーカーを参照しないため、以前の自軍Y操作は敵に持ち越さない。

原作命令への復帰後、原作が `$1006` を0/1/2に設定し、その後の強制演出判定と戦闘処理をそのまま実行する。音源コード、APU/DSPデータ、戦闘計算、乱数、髪色処理は直接変更しない。ただし追加CPU命令の同期への影響は別途検証対象であり、変更箇所が音源外であるだけで音の完全一致を保証しない。

## 検証状況

bsnes `78474e5d39f58872dc21aca18cf9eb583b147fe7`、NTSC、fast hacks無効、実IPLで確認。第一部1章を自然入力で進め、シーダを移動・待機し、二度目の敵ターンで海賊（slot40）がドーガ（slot3）へ攻撃する直前の状態を取得した。座標・AI・戦闘能力を操作した状態ではない。

- **Yなし、新旧1200F**：最終画面、全VRAM、CGRAM、WRAM、取得音声PCMが完全一致。
- **新候補Y保持と原作OFF参照、各1200F**：画面、全VRAM、CGRAM、取得音声PCMが完全一致。WRAM差23byteはstack残骸1byteと、保持すべきユニット演出設定／作業コピー22byteのみ。原作OFF参照では明示的なfixtureで演出bit1/2だけをクリアし、移動済み等の他bitはその時点の値を保持した。
- **3設定×Y有無、各60F**：Yなしでは0/1/2を維持。Y保持ではいずれも0。保存設定bitは元の0/2/4を維持。
- **押し放し境界、各60F**：攻撃直前からY保持ならOFF。最初2FだけYを押して確定前に放した場合は通常。最初50Fは無操作で、その後Yを押しても開始済み戦闘は通常のまま。判定は新規押下でなく、演出設定を決める時点の保持状態。
- 追加単体テスト4件成功。生成命令の分岐matrix、入力ROM・予約領域・変更範囲guardを検査した。全suite実行時65件成功、既存ROM依存11件skip（LR等の後続追加前）。

音声結果はこの具体的経路のPCM同一性を示す。全曲・効果音、全章、全魔法・杖・イベント、実機・聴感まで網羅した意味ではない。Yを放した後の次の別敵戦闘は自然操作で未検証。永続option書込が存在しないこと、敵phaseが自軍Yマーカーを読まないことは命令とテストで確認済み。

原作の強制演出命令列は変更しておらず、人物・武器の全例外を実戦で個別に再現したわけではない。原作が強制演出を要求する場面ではYより原作を優先する。

[検証集計](enemy-y-battle-skip-verification.json)。この機能単独候補SHA256 `7f2819557a267d139bfda0e5d662122af2f6e5b898c591c54978194565d9bd82`。統合ROMは別hashとなる。

## 再現と非公開データ

```sh
python tools/add_enemy_y_battle_skip.py /private/v11-player-y.sfc /private/enemy-y.sfc --report /private/build.json
python -m unittest discover -s tests -p 'test_enemy_y_battle_skip.py'
```

`research/headless-probe/enemy_y_probe.cpp` は既存probeにPCMとpassive frame traceを加えた専用harness。既存のbuild.pyと同じbsnes coreに対し、このCPPをharnessとしてコンパイル・リンクする。`STOP_BEFORE_ENEMY=1` で自然操作中の敵攻撃直前（phase1/action1/substep1）に停止し、通常のstateとWRAMを保存できる。ROMに停止命令を挿入しない。

`research/headless-probe/reproduce_enemy_y_skip.py` にそのstate/WRAM、baseline、candidate、IPL、専用probeを渡すと1200F比較を行う。wrapperはsyntax確認済みで、今回の結果は対応する個別コマンドの実行結果。ROM・IPL・state・メモリ／音声dumpはGitHubに含めない。


# 星のカプコーン成長率補正修正 (2026-11-14 JST)

## 調査を先に実施

攻略サイトで意味・条件を確認してから、最新配布ROMと一次逆アセンブルを照合した。

- https://gcgx.games/fe3/tips.html : 星のカプコーン所持時のレベルアップ成長率補正が機能しない。
- https://gcgx.games/fe3/star.html : 第2部9章宝箱のかけら。複数所持は加算。設計値は力0、守備+10、技-10、速さ-10、幸運0、魔防0、HP+20、武器Lv+30（成長率のパーセントポイント）。修正後も必ず成長するという意味ではない。
- https://feuniverse.us/t/fe3-akaneia-refined-new-faithful-translation-with-qol-enhancements-bugfixes-and-graphical-enhancements-update-v1-2/36409 : パッチ作者も off-by-one による補正欠落を説明。
- https://github.com/minirop/fe3/blob/8e2f9ad31763a1c13ddecc098fafd546cf332de4/src/bank003.asm : 所持品成長補正ルーチン。
- https://github.com/minirop/fe3/blob/8e2f9ad31763a1c13ddecc098fafd546cf332de4/src/items.asm : カプコーンID `$79`、オームのかけら `$7A`、星のオーブ `$7E`。

## 実ROMで確認した原因

基準main SHA: `605b044ad511c6902db4df8bd79dcb5d4b6a37ec`。
入力は配布済み `FE3-HairColours-v11-MapControls-EnemyY-20261113.sfc`、SHA256:
`b2c557dbe060fd333357df905dcbce08eebfbc16ac495a8cb667b3c522c78d6b`。

CPU `$03:BD75` のルーチンは4つの所持品を走査する。星のオーブを別判定した後、`CMP #$0079 / BCS` により `$79` 以上を対象外にしていたため、最後のかけらであるカプコーンも除外される。

比較値を `$007A` にする。ヘッダなしLoROMのPC `0x1BD89` の1byte `79 → 7A`。補正表のカプコーン行は既に `00 0A F6 F6 00 00 14 1E` で正しいため変更しない。オームのかけらは引き続き対象外、星のオーブは従来の別処理。

## 実装

`tools/fix_capricorn_growth.py` は入力SHA、周辺命令、補正表を検証し、1byteとSNES checksumだけ変更する。既に修正済み・別版・違う統合版を誤って処理しない。

```sh
python tools/fix_capricorn_growth.py INPUT.sfc OUTPUT.sfc --report build-report.json --ips CapricornFix.ips
```

変更オフセットは `0x7FDC`, `0x7FDE` (checksum), `0x1BD89` の3byteだけ。既存髪色、Yスキップ、L/R、B範囲、音コード、乱数ルーチンはbyte単位で不変。新規フックやRAMは不要。

出力SHA256: `21b6072d464d6d82eff471f04a5ffd22bf5d88777a7b6ba9aa369d8794698bd1`。

## 検証結果と限界

- bsnes WDC65816コアで **実ROMの命令** を実行。ルーチンへの入力所持品・レジスタは合成fixture。修正前後それぞれ8,352ケース。
- 全256 item ID × 4所持slot × 8能力、および複数かけら・オーブ混在・初期累積値を確認。修正前はカプコーン効果0、修正後は補正表どおり。負の技/速補正も検証した。
- カプコーンなし8,160ケースは、結果・CPUサイクル数・保存レジスタ・スタックが修正前後で完全一致。
- `$7A` は除外、`$7E` は+30のまま。書込みは既存ルーチンのdirect pageとstack内のみ。
- 既存77 unit testと新規2 testを実行。77件通過、過去v9/v10専用入力に依存する2件はskip（最終ログ参照）。
- 既存 boot-to-caeda-battle.input の5,982frame（起動からシーダの通常戦闘）をフルbsnesで前後再生。音PCM 76,442,832byte、最終画面、VRAM、CGRAM、WRAM、トレースはすべて完全一致。全操作を網羅した実プレイ試験ではない。
- 音の変更はない。カプコーンが実際に補正処理を通る分だけ命令実行は増えるため、全フレーム・全音の完全一致までは主張しない。

## CPU試験再現

独立して用意したbsnesソースを `BSNES` とする。既存プロジェクトのbsnes WDC65816コアを使用し、ROM命令を独自に再実装せず実行する。

```sh
g++ -std=c++17 -O2 -Wno-multichar -I$BSNES -I$BSNES/bsnes research/capricorn/probe.cpp $BSNES/bsnes/processor/wdc65816/wdc65816.cpp -o research/capricorn/probe
python research/capricorn/verify.py INPUT.sfc OUTPUT.sfc
FE3_CAPRICORN_BASE=/absolute/INPUT.sfc python -m unittest discover -s tests
```

`research/capricorn/cpu-report.json`, `build-report.json`, `unit-tests.txt` に結果を保存。ROMとコア実行バイナリはGitHubに含めない。

### ゲーム内レベルアップの追加確認

同じ戦闘確定前state（第1部1章のシーダ）へ、テスト限定で経験値99とカプコーン所持を設定した。第2部9章での自然入手まで進行した試験ではない。配布ROMにfixtureは入れていない。

- 通常の攻撃・敵撃破・経験値40獲得・Lv1→2を、修正前後の同一入力で再生。
- 実際の成長補正ルーチンを32回確認（8能力×4slot）。
- 同じ乱数状態で、修正前の武器Lv7に対し、修正後は8。画面にも「ぶきレベル が1あがった！」を確認。
- 修正後の追加500frameでマップへの正常復帰も確認。
- そのほか今回の成長結果はHP+1、技+1、速さ+1、幸運+1、守備+1。確率補正なので、一度の成長結果のみで全補正値を証明するものではない。全補正値・所持品境界の検証はCPUケースを併用する。
- カプコーンによって追加成長が発生した場合、原作の追加成長表示・音の時間が増える。したがって所持時のPCM完全一致は主張しない。

フルゲーム再現用: `research/capricorn/build_game.py BSNES_SOURCE`、`game_probe.cpp`、`prebattle.input`、`attack-level.input`、`levelup-fixture.pokes`。通常フルコア検証は既存 `research/headless-probe/manifest4.bml` とS-SMP IPLを使用。今回IPLは snes9xgit/snes9x `apu/bapu/smp/iplrom.cpp`（git blob `a2ade89d948e91ac13ad2bce9e9c1e57ea7b0fe5`）から照合した。ROM/ステート/PCMはGitHubに含めない。

```sh
python research/capricorn/build_game.py "$BSNES"
# GAME=research/capricorn/game-probe, MANIFEST=research/headless-probe/manifest4.bml
$GAME "$BASE" "$MANIFEST" prebattle research/capricorn/prebattle.input - "$IPL"
$GAME "$BASE" "$MANIFEST" before research/capricorn/attack-level.input prebattle.state "$IPL" research/capricorn/levelup-fixture.pokes 60
$GAME "$FIXED" "$MANIFEST" after research/capricorn/attack-level.input prebattle.state "$IPL" research/capricorn/levelup-fixture.pokes 60
```

`runtime-report.json` はカプコーン非所持の音・画面回帰、`levelup-report.json` は所持・レベルアップ試験の別結果として扱う。

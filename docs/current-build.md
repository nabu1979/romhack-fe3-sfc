# 現行版の段階ビルド

対象: v11 / MapControls / YToggle / CapricornFix / PanSpeed / PrepLR / StaffYFix / TransformDragonY / StaffTargetHair（2026-11-16）。ROM本体はリポジトリに含まない。以下は**確認済み髪色v11を入力**とする後半6段の再現経路であり、原版ROMから一度で作るコマンドではない。

## 入力と適用順

|段階|ビルダー|出力SHA256|
|---|---|---|
|髪色v11（開始点）|[v11構築記録](additional-portrait-v11.md)|`631cffc56eadfc292c68bb9e37bf99c221a8141091d4bc6e4808e60a93dc6f24`|
|自軍Y旧OFF|`tools/add_y_battle_skip.py`|`2db24a5e08bc935ce930a414971f3f631b2e4b695df97b2095580fffbc61dbf6`|
|マップ操作・敵Y旧OFF|`tools/add_map_controls.py`|`b2c557dbe060fd333357df905dcbce08eebfbc16ac495a8cb667b3c522c78d6b`|
|カプコーン修正|`tools/fix_capricorn_growth.py`|`21b6072d464d6d82eff471f04a5ffd22bf5d88777a7b6ba9aa369d8794698bd1`|
|現行Y切替|`tools/toggle_y_battle_animation.py`|`ef7c7a3ed0a55050e6fea1d4d3fcf66292e95ed0ee3e5bc69bc040bf7b168be0`|

各段階は直前の入力SHAと、変更対象の命令または必要な空き領域を検査する。順序の入替、別版への適用、二重適用をしない。`add_map_controls.py` 単独では最新配布版にはならない。

リポジトリルートから、手元の正しいv11 ROMを指定する。例の中間ファイルは最新通常版を組み立てるためのローカル成果物であり、確認専用ROMの新規配布ではない。

```sh
mkdir -p build
python3 tools/add_y_battle_skip.py /path/to/hair-v11.sfc build/01-player-y.sfc --report build/01.json
python3 tools/add_map_controls.py build/01-player-y.sfc build/02-map.sfc --report build/02.json
python3 tools/fix_capricorn_growth.py build/02-map.sfc build/03-capricorn.sfc --report build/03.json
python3 tools/toggle_y_battle_animation.py build/03-capricorn.sfc build/04-current.sfc --report build/04.json
sha256sum build/04-current.sfc
```

出力は4,194,304 bytes、上表末尾SHAで照合する。既にカプコーン修正済みの正しい入力があれば最後の1段だけでよい。原版から髪色v11までの過去の組立経路は[旧統合ビルド](integrated-development-build.md)、[v9](reviewed-scope-v9.md)、[v10](confirmed-portrait-v10.md)、[v11](additional-portrait-v11.md)へ分かれている。未検証の一括再構築手順を提示したことにはしない。

## 検証を再実行する場合

```sh
python3 -m unittest discover -s tests
```

ROM依存テストには指定された基準ROMと環境変数が必要で、未提供時はskipされうる。件数だけで全機能合格と判断せず、skip理由を確認する。[カプコーン](capricorn-growth-fix.md)と[Y切替](y-animation-toggle.md)には各CPU/実ROM試験の必要入力・コア・再現スクリプトを記録している。ROM・state・IPLなどの別途入力が必要な実行を、このコマンドだけで完了したと扱わない。

今回の整理は文書のみ。実装やROMを変更せず、過去の計測結果を再実行結果として扱わない。

## 見回し・出撃前操作の統合ビルド（保存済み）

上記 `04-current.sfc` を厳密SHA付きの次段へ適用する。単体2ビルダーを任意順で連結せず、固定した組合せだけを出力する統合ビルダーを使用する。

```sh
python3 tools/add_opening_and_preparation_controls.py build/04-current.sfc build/05-opening-prep.sfc --report build/05.json
sha256sum build/05-opening-prep.sfc
```

出力SHA256: `fe62d9e9d547c61b9e283d94cb0750c97904f664d3a8cb863a2b6904b3a8cf31`。4,194,304 bytes。入力は `ef7c7a3ed0a55050e6fea1d4d3fcf66292e95ed0ee3e5bc69bc040bf7b168be0` のみ。中間の見回し加速版も既知SHAに一致することを確認してから、出撃前巡回を重ねる。[統合検証](opening-preparation-integration.md)を参照。旧配布版を上書きせず、Driveへの保存は別途管理する。

今回追加の8 testsは `FE3_CURRENT_ROM` に上記入力ROMを指定して実行する。全既存テスト・全章再実行を意味しない。

## 杖Y修正（2026-11-15）

```sh
python3 tools/fix_staff_y_animation.py build/05-opening-prep.sfc build/06-staff-y.sfc --report build/06.json
FE3_PAN_PREP_ROM="$PWD/build/05-opening-prep.sfc" python3 -m unittest discover -s tests -p test_staff_y_animation.py
```

出力 SHA256 `b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b`、4,194,304 bytes。入力は前段 `fe62d9e9…` のみ。ライブ/リブローの機能20条件確認と音声比較の残差は[杖Y記録](staff-y-animation.md)に分ける。音声比較送付後、本人から「そのまま進めて大丈夫よ」と続行許可済みで、更新・保存の許可を音声差の採用承認とは扱わない。チェイニーの変身は別件調査で、本修正の確認対象外。


## チェイニー・竜石Y統合

```sh
python3 research/action-y-integration-v2/build.py build/06-staff-y.sfc build/07-transform-dragon-y.sfc build/07.json
```

正確なb757入力のみ。出力SHA256 `d53e2760b7eb053841af3def7b133bdcb87112e35182bc3cb4d5f82783b38874`。2つの単独ビルダーを共通基準に適用して非重複差分を合成しchecksumを更新する。踊りは変更しない。[31条件の統合検証と限界](../research/action-y-integration-v2/README.md)。

## 杖対象の個別表示（2026-11-16）

```sh
python3 tools/add_staff_recipient_hair.py build/07-transform-dragon-y.sfc build/08-staff-target-hair.sfc build/08.json
python3 tools/test_staff_recipient_gate.py
```

入力は前段d53e2760…のみ。出力SHA256 `c31566900cb10749561e67bcb8b7a19abf1dedf5550771652878be65a2c627ca`、4,194,304 bytes。[適用条件・実ROM検証・音の位相差・未確認範囲](staff-recipient-hair.md)。原作演出色と音処理は変更しない。旧版を上書きせず、Driveの新名保存を読み戻し照合済み。

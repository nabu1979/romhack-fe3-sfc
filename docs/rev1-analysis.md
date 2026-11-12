# 日本語Rev1 ROM解析記録

確認日: 2026-11-12。解析結果と改修完成を区別する。ROM本体・展開済みゲーム素材・セーブステートはGitHubへ保存しない。

## 対象と到達点

提供された `Fire Emblem - Monshou no Nazo (Japan) (Rev 1).sfc` は3,145,728 bytes、copier headerなし、Fast LoROM。SHA-256: `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18`。詳細は[識別結果](rom-identity.json)。

- 実ROMの戦闘パレット参照処理と表をバイト照合した。
- 66件の256-byteパレット参照を読み取り、アドレス・ハッシュを[一覧](battle-palette-inventory.json)に記録した。色番号が髪専用かどうかは、この一覧だけでは判定できない。
- bsnesのヘッドレス検証環境で起動、入力、ステート保存/復帰、VRAM/CGRAM/WRAM取得を確認し、第1部・第2部選択画面まで到達した。実機検証ではない。
- 顔グラフィック112件を各2048 bytesへ展開できた。ただしタイル配置の再構成は検証中であり、まだ正しい顔の比較画像として扱わない。
- 展開器の合成データ単体テスト9件が通過。全ゲーム表示の正しさを意味しない。

## 戦闘パレットの選択

| SNES address | headerなしfile offset | 確認した用途 |
|---|---|---|
| `$86E4FF` | `$364FF` | 右側unitの `JSR $E6A4` |
| `$86E5D2` | `$365D2` | 左側unitの `JSR $E6A4` |
| `$86E6A4` | `$366A4` | palette選択・読み込み |
| `$86E6C3` | `$366C3` | 固有palette対象character照合 |
| `$86F890` | `$37890` | paletteデータコピー |
| `$9587DE` | `$A87DE` | 3-byte pointer × 66 |
| `$9588A4` | `$A88A4` | 固有対象14 IDs、FF終端 |
| `$9588B3` | `$A88B3` | 戦闘graphics pointer表 |

選択入力はA=class ID、X=name/character ID。原版は固有対象でなければclass index、固有対象なら `$34 + IDリスト内位置` を選択し、256 bytesを `$7E40FE` へコピーする。

したがってclass共有パレットをそのまま書き換えるのでなく、指定character×classに限定する独立selectorが実装方針となる。髪以外に同じ色番号が使われる場合はpalette単独変更不可。全関連フレームの髪pixelのみを別indexへ移す必要があり、独立できなければ対象を広げず制約を報告する。

## 参考資料とrevision差

- [Akaneia Refined公式配布](https://feuniverse.us/t/36409): v1.2 buildfilesの `palette.asm`、`palette_data.asm`、`codeDefinesv1.1.exp` を読み取り確認。Rev1 hookと提供ROM実バイトを照合した。class群と人物IDを組み合わせる先行例がある。ただし全パッチにはXane性別・固有graphics等の別変更が含まれ、今回そのまま適用しない。配布ソースにMIT文面があるが、ゲーム素材の権利許諾とは区別する。
- [minirop/fe3](https://github.com/minirop/fe3/tree/8e2f9ad31763a1c13ddecc098fafd546cf332de4): 別revision向け逆アセンブル。原版palette表は一致、routineは提供Rev1で`+$5C`差がある。ラベルアドレスを無検証で転用しない。

## 次の検証

1. 必須対象のパオラ・カチュア・エストについて、顔色の根拠と戦闘中の髪露出を実画像で照合。
2. 待機・攻撃・被弾・回避等のフレームと色番号共有を調査。
3. 髪以外の差分ゼロを確認できる試作比較を作る。
4. 未指定の候補を個別判断へ提示。三姉妹の必須指定を他キャラクターへ拡張しない。

## 再現用読み取りコマンド

Python 3とPillowを使用。出力先は公開しない作業ディレクトリを指定する。

```sh
python tools/inspect_battle_palettes.py "$ROM" --out /tmp/battle-palette-inventory.json
python tools/inspect_rom.py "$ROM" --out /tmp/fe3-portraits
python -m unittest discover -s tests -v
```

`inspect_rom.py`の現状画像はタイル一覧であり、顔の最終配置としての利用は禁止。読み取りツールはROMを書き換えない。

# 指定された追加兵種の候補調査（未採用）

2026-11-12。本人の「対象候補として剣士、勇者、盗賊、シスターを加える」に基づく**候補調査のみ**。人物の採用・ROM patch対象拡張は行っていない。

対象ROM SHA256: `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18`。
参照: [minirop/fe3](https://github.com/minirop/fe3/tree/8e2f9ad31763a1c13ddecc098fafd546cf332de4) の `src/classes.asm`, `bank008.asm`。参照ソースは別revisionであるため、抽出数値は提供Rev1から読み取った。

## 名称と範囲

本作の対象class `$11` はソースで `CLASS_MERCENARY`（傭兵）。ここではユーザーの「剣士」をこの傭兵系として仮対応し、別作品の剣士classを創作しない。勇者 `$12`、盗賊 `$13`、シスター `$16`。Julian用battle graphics `$31` は通常unit class `$13` と区別して調べた。

| 戦闘graphics | GFX pointer | selector（保存frame数） | 原絵の目視観察と制約 |
|---|---|---|---|
| 傭兵 `$11` | `$C6B815` | 30（16）,31（2） | 兜なし。短い明色の髪が露出。代表frameのpalette0 index7/8/9が頭髪候補。7は白色で、全姿勢・武器描画まで髪専用とはまだ認定しない。 |
| 勇者 `$12` | `$C6C119` | 32（42）,33（10） | 明るい金色の頭髪が露出。ただし代表frame0でindex8は頭部と盾縁を共用。単純なpalette変更は盾まで変えるため不可。髪pixel限定分離の別解析が必要。 |
| 通常盗賊 `$13` | `$C6DD13` | 34（10）,35（2） | 頭の紫色index14は帽子状に見える。髪と断定できないため、そのまま髪色として変更しない。帽子の下の露出髪の有無を実描画/拡大で追加確認する。 |
| Julian用 `$31` | `$C6D16E` | 85（30）,86（14） | 通常盗賊と異なる姿勢・graphics。赤い頭髪index14が明瞭。茶色の大きくなびく部分はマントであり髪として変更しない。全frameの髪専用性は次工程。 |
| シスター `$16` | `$C7A704` | 41（12） | 赤い頭髪index10が露出。白青の長衣とは別の色。髪の暗部と顔輪郭等の共有は未確定。赤色だけを変えて完成扱いにしない。 |

以上は全138保存frameを静的に復元した観察であり、通常戦闘の実行・全演出の安全性の検証ではない。途中部品用frame、空frameも数に含む。Julian終端の分割部品frameを「描画バグ」と判定しない。palette2以上の別ロード武器/効果OBJは抽出器で除外し、atlas外のtileも推測で埋めない。

## 人物候補とunit record

既存[追加候補資料](additional-candidates.md)のオグマ/ナバール/ジュリアンに加え、原ROMの48-entry unit pointer tableを再走査した。生の結果は [requested-class-unit-records.json](requested-class-unit-records.json)。人物名はsourceのname ID定義を参照し、unit/name/portraitを別fieldで保持した。

追加で照合できる例:
- 傭兵: シーザ `$0404A1`、ラディ `$0404B4`、サムトー `$040B28`。
- 勇者: アストリア `$0406DF`、サムソン `$040765`。傭兵の昇格後を自動採用する意味ではない。
- 盗賊: リカード `$040440`。ジュリアンは `$0402E8` がclass13で、battle31との例外選択を保持する必要がある。
- シスター: レナ `$0402FB`、マリア `$040631`、エリス `$0407EF`、マリーシア `$0408D6`、ユミナ `$040A7B`。

表から参照可能なrecordは使用確定ではない。特に `$0408FC` はname IDがCATRIAでportrait124のシスターという不一致があり、テスト/代用recordの可能性を残し人物候補へ採用しない。敵ボスや名前付き敵recordも機械一覧には含まれる。全recordを顔画像照合済み・本編登場済みと主張しない。各人物の顔色の採取、通常登場経路、昇格後class、例外palette選択は追加調査が必要。

## 私的な比較資料と再現

ROM由来画像はGitHubへ含めずprivateに保持:
- `private/requested-overview.png`: 5graphicsの原絵代表比較（ラベルはdecimal class ID）。
- `private/requested-0x11/` など各class: 全保存frame、compact sheet、metadata、palette index別代表mask。

```sh
for c in 0x11 0x12 0x13 0x31 0x16; do
  python tools/inspect_class_frames.py "$ROM" --class-id "$c" --out "private/requested-$c"
done
python tools/inspect_requested_class_indices.py "$ROM"
```

次は髪が明瞭な傭兵・Julian・シスターについて、各髪色indexの全frame使用箇所と非髪共有を特定する。勇者は共有が既に見つかっているので分離設計が必要。通常盗賊は髪か帽子かの識別を先に行う。どれも本人が人物×兵種を採用する前にpatchへ追加しない。

注意: この静的比較は各graphics番号に対応する標準palette pointerを使用する。人物固有palette上書き、左右/向きによるpalette half、武器属性による演出色の選択結果を実行した画像ではない。Julian等の本編最終色は実行時選択経路との照合が必要。

# 追加候補11名の原ROM palette選択

対象: 提供Rev1 SHA256 `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18`。命令列・ROM tableの静的解析と、後述する原ROM runtime fixtureの実行結果。自然加入からの通しプレイ確認ではない。ROM改修は行っていない。

## 結論

| 人物（unit class） | battle graphics / palette index | 名前固有palette override |
|---|---|---|
| オグマ・ナバール・シーザ・ラディ（11） | 11 / 11 | なし |
| アストリア・サムソン（12） | 12 / 12 | なし |
| ジュリアン（13） | 31 / 31 | 名前固有palette tableではなく、graphics特殊選択 |
| リカード（13） | 13 / 13 | なし |
| レナ・マリア・エリス（16） | 16 / 16 | なし |

11名の指定classでは、同じ表の人物間に顔色に応じたpalette切替はない。従って同一戦闘条件なら、ナバールとラディ、アストリアとサムソン、レナとエリス等はそれぞれ同じ戦闘paletteになる。この点は原ROMの選択命令から確認できる。

ただし前回の画像は256byte palette中のoffset0側のみを使用した。実際には戦闘状態によってoffset128側を使うため、「画像の色がどんな実戦でも同じ」という主張はできない。

## 命令・table根拠

- Rev1 PC `$0364F9` / `$0365CC`: `LDA $1012/1013; LDX $0763/0764; JSR $E6A4`。正規化済みbattle graphicsとnameを渡す。
- `$86E6A4`（PC `$0366A4`）: `JSR $E6C3`後、indexを3倍して `$9587DE` の24bit pointerを引き、256bytesをコピー。
- `$86E6C3`（PC `$0366C3`）: Aを退避、Xの下位byte(name)を `$9588A4` の終端FF付きtableで探索。一致ならAを`$34 + table位置`に置換、不一致なら元Aを返す。tableは `3B 3C 40 44 46 4A 71 7F 80 3A 3E 4B 67 4C FF`。対象11名は全員不在。
- Rev1 PC `$031B2A`: `class==13 && name==0F` の場合のみbattle graphics31へ変更する。Julianの例外を通常盗賊13と混同しない。
- Rev1 PC `$031ADF`: class05かつ追加条件04の場合に2Dへ変更。これは下馬男性騎士の経路であって、傭兵11ではない。対象の傭兵を05として扱わない。
- 標準class/武器のselector pairは11→(00,09)、12→(00,09)、13→(00,09)、31→(00,09)、16→(40)。不適合武器でselectorが見つからない場合のclass0フォールバックを、通常使用時の人物固有paletteと解釈しない。

命令列全体の照合と11名のrecord/hash・選択pointer・両half値は [candidate-palette-selection.json](candidate-palette-selection.json)。命令は提供原ROMから直接取得し、別revisionの参照逆アセンブルのlabelをそのままアドレスとしない。

## offset0 / offset128 の条件

参照ソース `bank006.asm` の `L86E49D` / `L86E570` に対応するRev1呼出し周辺の分岐。ここでflagsの意味を推定して「味方色」「敵色」と命名しない。

- `$1012`側: `$07B7 & 10 != 0` かつ `$1001 & 20 == 0` のときoffset128。それ以外offset0。64bytesをCGRAM80へ。
- `$1013`側: `$1001 & 10 != 0`、または `$1001 & 04 != 0`、または（`$07B7 & 10 == 0` かつ `$1001 & 20 != 0`）ならoffset0。それ以外offset128。64bytesをCGRAMC0へ。

髪候補色も両halfで変わる。例えばシスター色10は `001F → 481F`、Julian色14は `211F → 7D99`、傭兵色8は `37BA → 01BF`。それでも各halfの選択はこの11名の髪色を見て分岐するものではない。

通常剣の追加paletteロードは相対palette2へ入るが、武器・魔法・flash等すべての動的書換えを今回網羅したとはしない。エリスの顔の青髪に対応した人物専用補正はこのselectorにはない、と言える範囲に限定する。

再現（read-only）:
```sh
python tools/inspect_candidate_palette_selection.py "$ROM" --out /tmp/candidate-palette-selection.json
```


## 原ROM runtime fixtureによる条件限定の確認

[再現手順と結果](../research/headless-probe/candidate-runtime/README.md)、[機械結果](../research/headless-probe/candidate-runtime/results.json)を追加確認した。元ROMの既存prebattle stateから、候補ごとに独立してWRAMのname/class/gender/weaponを差し替え、無入力180frames実行。新ROMは生成していない。

- 傭兵4名・勇者2名・盗賊2名は右側、gender0、鉄の剣00。CGRAM128..143の16色が、実行時classに対応する原版標準palette前半と完全一致。
- Julianは入力class13から実行時class31へ自動変換された。helper単体の13→31変換ではなく、事前正規化という静的解析と整合。
- シスター3名は左側の被攻撃側、class16、gender1、Heal staff40。CGRAM192..207がclass16標準palette後半と完全一致。エリスもこのfixtureでは赤系の髪になる。WRAM1013は16で、同一色データを持つ他classとの一致を転職と誤認しない。

従って「この11名の条件付き描画を実行していない」という段階ではない。**指定fixtureの実行確認済み、自然加入からの通常プレイ・正規の戦闘計算・全演出は未検証**と区別する。元の能力値と結果queueはシーダ対盗賊のままなので、杖使用者の攻撃・反撃が合法とする証拠にはならない。確認範囲は人物相対palette0の16色のみ。武器/効果subpaletteや全CGRAMの同一性は検証していない。

最初のシスター右側剣装備による探索結果は不適切条件として採用せず、公開fixtureから除外されている。上記の左側杖条件だけを根拠にする。

## 次に必要な判断

1. 人物×兵種の採用は本人が決める。顔由来の差が明瞭な比較候補は、傭兵ナバール/ラディ、勇者サムソン、シスターエリス。これは採用決定ではない。
2. 傭兵は髪と腰飾り、勇者は髪と盾縁の共有を分離し、非髪差分ゼロのmaskを確定する必要がある。
3. Julianは首元の疑義1pixelの帰属、シスターは髪の暗部・輪郭と頭飾りの境界を確認する。赤色10が頭髪領域のみという結果を髪全体の完成maskと同一視しない。
4. リカード用通常盗賊は帽子状部分の判定保留。ソシアルナイトは兜着用で髪露出未確認を維持し、兜や馬を髪色へ変えない。

今回の確認から追加パッチや全人物の自動採用には進めていない。

独立した小命令評価器でも元helperの実opcodeを実行し、class/name下位byteの全65,536組と14例外IDの対照ケースを照合した。[評価結果](original-palette-selector-evaluation.json)と `tools/evaluate_original_palette_selector.py` を参照。この関数単体評価は上流のJulian正規化・palette半分選択・実描画を実行しないため、それぞれ上記ROM命令解析・runtime fixtureと組み合わせて確認する。

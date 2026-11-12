# 指定された追加兵種の候補調査

**現在の採用:** 後続の本人指示によりエリス（シスター）・オグマ/ナバール（傭兵）を採用。以下は採用前の調査根拠を保全した記録で、他人物の自動採用を意味しない。

2026-11-12。本人の追加指定と訂正に基づく**候補調査のみ**。人物の採用・ROM patch対象拡張は行っていない。

対象ROM SHA256: `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18`。
参照: [minirop/fe3](https://github.com/minirop/fe3/tree/8e2f9ad31763a1c13ddecc098fafd546cf332de4) の `src/classes.asm`, `bank008.asm`。参照ソースは別revisionであるため、抽出数値は提供Rev1から読み取った。

## 名称と範囲

本人の訂正に従い、対象名称は「傭兵」とする。傭兵 `$11` はソースの `CLASS_MERCENARY`。勇者 `$12`、盗賊 `$13`、シスター `$16` に加え、ソシアルナイト `$03` を追加候補にする。下馬女性騎士 `$06` とは別classであり混同しない。Julian用battle graphics `$31` は通常unit class `$13` と区別して調べた。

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

## 追加精査: 全保存frameの髪候補index使用（同日）

`tools/inspect_requested_hair_usage.py` により、傭兵7/8/9・Julian14・シスター10を全保存frameの各OBJで追跡した。[集計](requested-class-index-audit.json)はsource pixelとOBJ内出現回数を区別する。重なったOBJを合成する前の件数なので、最終画面の可視pixel数とは異なる。

| graphics | 全frame / 候補色あり | unique source pixel | 精査結果 |
|---|---:|---:|---|
| 傭兵 `$11` | 18 / 17 | 122（7:14,8:76,9:32） | **色8の非髪共有確定**。anim30/frame0のtile `$010` `(6,6),(7,6)` が腰飾り/ベルト上にある。画面相対 `(6,-2),(7,-2)`。頭髪とは明確に離れている。他姿勢でも腰に同色が見える。7/9には目視で明確な非髪共有を見つけなかったが、3色一括palette変更は不可。 |
| Julian `$31` | 44 / 43 | 172（色14） | 大部分は露出頭髪。**anim85/frame2のみ**tile `$006` `(7,7)`、画面 `(7,-9)` に、髪から離れて首元/マント付近にある赤1pixelが見つかった。髪の端か留め具等かを原絵だけでは確定できない。このpixelを髪に含める判断は保留する。 |
| シスター `$16` | 12 / 6 | 42（色10） | anim41/frame0,1,2,3,9,10に各14出現。すべて頭髪領域で、色10の明らかな非髪共有は全保存frameで未発見。その他frameは部品のみ/空frameで候補色なし。ただし輪郭・陰影・頭飾りを含めた髪全体のmask認定ではない。 |

Julianの疑義pixelは今回の全保存frame一覧では一度のみ現れる。これを無理に髪と断定したpalette変更、または非髪と断定して単独変更する処理は行っていない。静的に専用と見える色でも、人物固有palette、左右/向き、動的効果、別ロード素材の使用まで安全とは主張しない。

私的追加資料:
- `private/requested-class-comparison-labeled.png`: 日本語兵種名・代表pose・制約付きの原絵比較。
- 各classディレクトリの `candidate-hair-all-masks.png`, `hair-closeups.png`: 全frame候補色maskと原絵の拡大比較。
- `candidate-hair-usage.json`: 各該当pixelのtile座標、OBJ番号、画面座標、同source pixelの再使用一覧。

再現: `python tools/inspect_requested_hair_usage.py "$ROM"`（先に各classの抽出を実施）。

次判断は、傭兵の共有色分離とJulian疑義pixelの実描画照合、シスターの髪全体の濃淡/輪郭範囲確認。通常盗賊は帽子と髪の識別保留を維持。今回も人物採用・ROM patch追加はなし。

## 追加: ソシアルナイト（本人指定）

本人の呼称訂正「剣士っていなかったね。傭兵」を反映し、既存の仮対応表現を廃した。追加指定のソシアルナイトは `CLASS_CAVALIER = $03`（`src/classes.asm`）。これは騎乗graphicsであり、下馬男性 `$05`・下馬女性 `$06`・昇格後パラディン `$04` の採用を意味しない。

原ROM GFX pointer `$C3BEBD`、palette pointer `$C2C8F1`。selector8に19保存frame、selector9に11保存frame、合計30を抽出。乗員部分がない馬単独・部品frameも含む。原絵と頭部拡大を比較したところ、乗員は白/青の兜を着用し、髪として確実に区別できる露出部分は見つからなかった。白/青の明暗は兜・胴鎧・脚鎧にまたがって見える。頭部を髪と仮定して色変更すると兜改色になる恐れがあるため、髪indexの割当・専用性認定はしない。馬の金色のたてがみ・尾を人物の髪と混同しない。

代表的なunit record候補:
- カイン: `$040099`、name/portrait `$03/$03`
- アベル: `$0400AC`、`$04/$04`
- マチス: `$0403BA`、`$2C/$2C`
- ハーディン: `$0403CD`、`$13/$13`
- ロシェ: `$0403F3`、`$16/$16`
- ビラク: `$040419`、`$17/$17`
- セシル: `$040864`、ルーク: `$040877`、ロディ: `$04088A`

[機械一覧](cavalier-candidate-unit-records.json)には原ROMのpointer tableから辿れたclass03 recordのunit/name/portrait/hashを保存。敵GRUST recordも含むため、一覧全件を人物採用リストと解釈しない。各人物の顔画像との色照合・本編発生経路は未検証であり、人物固有paletteの実行時選択もここでは未検証。

`private/requested-0x3/` に全30frame、metadata、compact比較、`head-closeups.png` を保存。`private/requested-class-comparison-labeled.png` は「傭兵」に訂正しソシアルナイトを追加した。候補として維持するが、現段階では髪改色対象に採用せず、兜・鎧・馬を変更しない。

再現: `python tools/inspect_class_frames.py "$ROM" --class-id 0x03 --out private/requested-0x3`

## 追加精査: 顔画像による髪色根拠（11名・未採用）

原ROMの通常顔画像を正しい48×64 OAM配置で復元し、目視で髪を識別した。最多色を髪色と判定していない。顔内の代表1点の座標・palette index・原BGR555・RGB、顔pointer、record/hashを [candidate-portrait-samples.json](candidate-portrait-samples.json) に保存した。この1点は確認根拠であり、髪全体の濃淡paletteや採用色の提案ではない。

| 兵種候補 | 人物 / portrait ID | 顔で確認できた色相 | 比較に役立つ点・残る制約 |
|---|---|---|---|
| 傭兵 `$11` | オグマ0D / ナバール12 / シーザ19 / ラディ1A | 黄・金 / 暗い茶 / 黄土・暗い金 / 赤 | 共通の明色頭髪と顔ごとの差が明瞭。腰飾りと色8共有があるので人物別paletteだけでは成立しない。 |
| 勇者 `$12` | アストリア2B / サムソン26 | 黄 / 青 | サムソンは共通の金色頭髪との差が明瞭。ただし盾縁との共有色を保護する必要。傭兵人物の昇格後を無断で採用しない。 |
| 盗賊 `$13`（Julian戦闘 `$31`） | ジュリアン0F / リカード07 | 赤 / 青 | Julianは原戦闘も赤髪で大きな色相差はない。リカードの顔は青髪だが、通常盗賊の紫の頭部が帽子状であるため髪として改色しない。 |
| シスター `$16` | レナ10 / マリア1D / エリス32 | 赤 / 赤 / 青 | レナ・マリアは原戦闘の赤髪と同系統で、差を大きく見せる例ではない。エリスは青髪が明瞭で、顔由来の差を比較する代表候補になる。ただし本人による採用前であり改修しない。 |

`private/requested-candidate-portraits.png` は顔11名の一覧。`private/candidate-faces-versus-original-battle.png` は顔と対応する原戦闘graphicsの比較。双方とも原画素をnearest整数倍拡大し、改色していない。戦闘画像はclass標準paletteによる静的抽出で、各人物の実行時固有palette選択を確認したスクリーンショットではない。この差を本編で発生する色不一致の確定証拠として扱わない。

顔復元・採取の再現:

```sh
python tools/inspect_candidate_portrait_samples.py "$ROM" --metadata /tmp/candidate-portrait-samples.json
```

ソシアルナイトの兜から露出髪を識別できないという保留は変わらない。顔に髪があっても、兜や馬のたてがみをその色に置き換える根拠にはしない。

## 原ROMの人物固有palette経路を追跡

[選択命令の追加解析](candidate-palette-selection.md)で11名に名前固有palette overrideがないことを確認した。Julianはclass13/name0Fをbattle31へ切り替える例外、それ以外は指定classの標準paletteを選ぶ。ただし戦闘flagsによりoffset0/128の色が切り替わる。以前の静的画像はoffset0のみであり、全状態の実戦色とは扱わない。追加ROMやpatchは作成していない。


## 更新: 原版fixtureでの実行確認

[palette選択解析の実行結果節](candidate-palette-selection.md#原rom-runtime-fixtureによる条件限定の確認)へ、原版180frame fixtureの確認を統合した。右側の傭兵4・勇者2・盗賊2は実class標準前半、左側被攻撃側class16/杖40/gender1のシスター3名は標準後半と、人物palette0の16色が完全一致。Julian13→31の自動変換も確認できた。エリスはこの条件で赤系の戦闘髪となり、顔の青髪との差がある。

先述の「実行時未確認」はこのfixture範囲では解消した。自然加入からの通しプレイ、正規の戦闘結果計算、全演出・他の武器や向きは依然未検証。以前の標準前半静的画像は履歴として保持し、今回のシスター後半実行色と取り違えない。採用判断および非髪共有maskの課題は残り、ROM改修は追加していない。

採取時点の顔色メタデータ `adopted_at_sampling` は過去の状態であり、現在の採否ではない。現在の採用対象は[要件仕様](requirements.md)を正本とする。

## 追加指示

本人指定によりハンター・ホースメン・スナイパーを調査候補へ追加。人物選択は未実施。オグマ/ナバールは傭兵に加え、昇格後勇者も採用確定。先行記録の未採用/兵種限定という記述はその時点の状態であり、現在の採否は要件仕様に従う。

最新の本人判断：カシム×ハンター、ウルフ×ホースメン、ジョルジュ×スナイパーを採用。盗賊とソシアルナイトは対象外へ変更。旧候補・保留の分析は当時の記録として残す。

# TEST ONLY：第1章から三姉妹の髪色を確認するROM

**通常プレイ・育成・クリア用ではありません。試作用の独立ファイルです。**

通常の試作では三姉妹の加入まで待つ必要があるため、第1部の最初から操作できるシーダについて、表示名と顔だけをパオラ・カチュア・エストに替えた3種類を用意します。内部unit ID、性別、初期unit recordの能力・兵種、座標、所持武器、加入イベントは元のシーダのデータを保持します。ただし実行時の戦闘表示に差を観測したため、全能力値・戦闘表示がシーダと完全同一とは断定しません。差の内部機構は未解析です。三姉妹本来の能力を再現するものではありません。

- `TEST-ONLY-Chapter1-palla-guarded-v2.sfc`
- `TEST-ONLY-Chapter1-catria-guarded-v2.sfc`
- `TEST-ONLY-Chapter1-est-guarded-v2.sfc`

3種類はそれぞれ独立です。通常試作ROMを置き換えたり、通常のセーブファイルを移したりしないでください。エミュレータ固有のステート形式は不要です。

## 確認方法

1. 通常ROMと別フォルダにTEST ONLY ROMを置き、エミュレータで開きます。
2. **第1部を新しく開始**します。三姉妹の本来の加入まで進める必要はありません。導入イベントは通常どおり進めます。
3. 第1章でシーダの初期位置にいる対象を選び、表示名・顔を確認します。初期unit recordとイベント本文は元のシーダのままです。
4. 敵の隣へ移動し、行動メニューの「こうげき」で騎乗時の髪色を確認します。
5. 下馬を確認する別試行では、移動後の行動メニューで「おりる」→「こうげき」を選び、所持している鉄の剣で戦います。「おりる」後は徒歩spriteになり、メニューが「のる」へ変わります。

**通常のセーブを持ち込まず、TESTでも中断・保存後の再開は使用しないでください。** 現版は新規ゲーム中だけの確認用です。Palla TEST自身で作成した中断SRAMでも、新規powerから再開すると表示名と顔がシーダへ戻りました。中断SRAMは配布しません。エミュ固有stateは不要ですが、保存/再開互換を保証するものではありません。

下馬guarded-v2は雷剣や魔法等を含む戦闘ではpalette/graphics/animationを原版へ一括fallbackします。その場面で原作色に戻るのは既知の安全制限です。通常戦闘開始時に1frame遅延があります。全武器・全章・全演出の網羅検証は未実施です。

## 実行検証範囲

- **Palla TEST:** 完全coldboot→新規第1部→第1章到達、対象選択の「パオラ」表示と緑髪の本人顔、騎乗戦闘、通常「おりる」操作、剣による下馬戦闘まで通常入力で確認。battle name/classのWRAM置換は使用していません。
- **Catria/Est TEST:** 既存ROMを空SRAMのcoldbootから新規開始し、各本人の顔・名前、騎乗戦闘、通常「おりる」、下馬剣戦闘まで確認済み。WRAMの人物/兵種置換を使わず、ROMバイトも追加変更していません。
- **中断の失敗:** 元ROMとPalla TESTの章1中断SRAMは8192bytes完全同一。Palla TEST専用として作ったものを再開してもシーダの名前/青髪顔へ戻ることを確認。再開処理がunit IDから人物情報を再構成する可能性はあるものの、当該処理の実ROM解析は未実施です。
- **通常進行用ではない:** 初期unit record・加入イベントの主体はシーダです。必殺表示等に差を観測したため、すべての能力値がシーダと完全に同じとは断定しません。三姉妹本来の育成状態を再現していません。通常試作ROMや普段のセーブを上書きしないでください。

生成物の識別は[start-test-artifacts.json](start-test-artifacts.json)、実行記録は[early-start検証](../research/headless-probe/early-start/README.md)を参照。

## 変更の限定

baseはguarded-v2 SHA-256:

`18cdb1256739a57fd8213932402a2e0857d20660a67dc0636db91df23fd12dbd`

baseとの差分は次の2 bytesとSNES checksum/complementのみです。

- PC `$040076`: 初期シーダrecordのname ID `01` → `2F/1C/2A`
- PC `$04007A`: 同portrait ID `01` → `2F/1C/2A`
- PC `$007FDC..$007FDF`: checksum/complement再計算

unit record全文の元値とbase hashを照合し、これ以外の差分をbuilderが拒否します。通常guarded-v2や騎乗版のファイルは変更しません。

## 再現

所有する日本語Rev1原ROMを使用。IPSは**未改変の原Rev1**に適用する総差分です。guarded-v2への追加IPSではありません。

```sh
python tools/build_start_test_roms.py "$ORIGINAL_REV1_ROM" \
  config/dismounted-sisters-experimental.json \
  --mapping docs/dismounted-remap-manifest.json \
  --out-dir private/TEST-ONLY-start
```

元ROMはGitHubに含めません。各output reportには対象人物、base/output hash、正確な差分位置を保存します。



## 配布と以後の制限

2026-11-12、本人承認を受けた既存TEST ZIPをDriveプロジェクトフォルダへ新規保存し、再ダウンロードで全byte一致・8entries正常を確認。元ROMと既存成果物は変更していない。本人の「これ以上確認のためのロムを用意する必要はない」に従い、以後の確認用ROM追加生成は行わない。既存ROMの読取り検証と候補調査は別である。

配布時ZIPの説明には「能力はシーダのまま」とあるが、正確には初期unit recordを保持するという意味に限る。追加の自然起動検証でCatria/Estの戦闘CRIT表示が異なることを確認したため、全能力値・戦闘表示が同一という断定を訂正する。髪色確認専用であり、三姉妹本来の育成状態や通常進行の再現を目的にしない。ZIP内の「Catria/Est自然起動未実施」は配布準備時点の記述であり、現在は上記の範囲を追加確認済み。

# 三姉妹・ペガサスナイト髪色試作

2026-11-12。本人指定の必須キャラクター3人を最初の対象とする。これは**ペガサスナイト(class `$09`)限定の検証用試作**であり、昇格後や下馬時を含めた全対応版ではない。

## 適用と色の根拠

| 人物 | name ID | 顔portrait ID | 試作の色相 |
|---|---:|---:|---|
| パオラ | `$2F` | `$2F` | 緑、HLS hue 112° |
| カチュア | `$1C` | `$1C` | 青、220° |
| エスト | `$2A` | `$2A` | 桃色、332° |

色相は提供ROMから復元した原作顔の髪色に基づく。元戦闘髪色3段階のHLS明度・彩度を保持し、色相だけ置換してBGR555に量子化した。カチュアは元の共通青髪に近いため差は小さい。顔のパレット値を機械コピーして陰影段階を変えていない。

[配色設定](../config/pegasus-sisters-prototype.json)は前半paletteのindices1–3と後半側65–67を別々に指定する。後半の元配色は前半と異なるため、その明度・彩度も個別に保持する。髪以外の色、輪郭、tile画像、OAM、演出命令は変更しない。原版は性別条件により男性ペガサス表示class `$2E` へ変換する経路があるが、三姉妹の女性class `$09` 以外を今回のselectorへ加えない。

## 静的検証

- 女性ペガサスナイトの圧縮graphicsを512 tilesへ展開。
- 兵種/武器selector index20と21のOAMを解析、14＋20の保存フレームを再構成。
- 騎手subpalette0 indices1–3の使用箇所を全フレームで目視確認。髪だけで、馬・衣服・ブーツへの使用は見られなかった。馬は別subpalette1。
- 元画像上の該当pixelは119個（index1=62、2=48、3=9）、11 tiles。うち1保存フレームは騎手なし。
- 3人×34フレームのオフライン比較は髪マスク外の差分0。ただしこれはOAM再構成画像で、実ゲームの全行動・全時刻を証明するものではない。武器用の外部素材はこのプレビューから除外。

## 実装

`tools/build_hair_patch.py` が提供Rev1の完全hashと命令signatureを確認し、元ROMを上書きせず4MBへ拡張する。元headerのROM size宣言はすでに4MB。

- `$86E6C3` のpalette selector入口を拡張域の判定へ接続。
- name IDとclass IDの低byteが指定組合せに一致する場合だけ新palette index66–68を返す。
- 非対象は置き換えた原命令を再実行して元の処理へ戻る。元の固有キャラクター14件の特例も維持。
- 元66 pointerを拡張域へ複製し3 pointerを追加。元ROM領域の変更は入口5bytes・参照pointer計6bytes・checksum4bytesの最大15bytes。
- graphics、顔、OAM、戦闘計算、テキスト、音楽は改変しない。

[ビルド結果](prototype-build-report.json)に入出力hash・差分位置を記録。Pythonの18単体テストで65,536 character/class組合せ、高byte、stack、checksum、IPS再適用一致、元領域の許可差分を確認した。

```sh
python tools/build_hair_patch.py "$ROM" config/pegasus-sisters-prototype.json \
  --out /tmp/fe3-pegasus-sisters-prototype.sfc \
  --report /tmp/patch-report.json --ips /tmp/fe3-pegasus-sisters-prototype.ips
FE3_ROM="$ROM" python -m unittest discover -s tests -v
```

## エミュレータ検証

[ヘッドレスprobe](../research/headless-probe/README.md)を使用。未改変ROMで通常の入力のみを使い、第1部第1章シーダ対盗賊の戦闘へ到達した。三姉妹の比較には戦闘palette選択前のWRAM name IDだけを置換する**明示的テストfixture**を使う。各人を通常プレイで加入させた検証とは区別し、能力値は元シーダのまま。

三姉妹の原版/試作を同state・同入力・180framesで比較した。画像差分はパオラ138、カチュア134、エスト138 pixelsで、すべて頭髪範囲に局在。VRAM全65,536 bytes一致、CGRAM差分は髪3色（129–131）のみ。

パオラ右配置は600framesを10frame間隔で60点比較し、戦闘開始・攻撃・敵反撃による被弾まで確認。全点でVRAM一致、CGRAM差分は髪3色のみまたは差分なし。左側のnameだけをパオラへ変えclassは盗賊のままの非対象fixtureでは、画面/CGRAM/VRAMの全一致を確認した。左側女性ペガサスナイトfixture（name/class/weapon/genderを明示変更）でも髪範囲138pixelsのみ差分、VRAM一致、CGRAM193–195のみの差分を確認した。男性表示class `$2E` は非対象として不変。同class `$09` のシーダ(name `$01`)も同state・180framesで画面/CGRAM/VRAMすべて不変。

[条件別比較JSON](emulator-fixture-comparison.json)と[600frameの60観測点](../research/headless-probe/animation-comparison.json)を参照。画像の1pixelはprobeの2倍ラスタ上のpixelで、テレビの4:3補正表示ではない。

## 未完了

- 三姉妹それぞれの一連の戦闘全条件、第2部の通常プレイ、左右両配置の全組合せ。
- 昇格ドラゴンナイト、下馬時の髪露出と共有色調査。
- 第2部の実際の加入/戦闘場面と、被弾・回避・必殺・魔法武器など条件別の実動回帰。
- 実機での確認。

未完了部分を「全機能検証済み」として扱わない。三姉妹以外の採用は本人の個別判断を待つ。

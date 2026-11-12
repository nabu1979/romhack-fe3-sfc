# 下馬class06 experimental builder

**初版v1は雷剣不適合のため使用不可。現builderは適用範囲を制限したguarded-v2研究用試作。** 前提は[dismounted design](dismounted-design.md)と[reviewed remap manifest](dismounted-remap-manifest.json)。既存の騎乗版builder/生成ROMを変更せず、元Rev1から別名出力する。

```sh
python tools/build_dismounted_patch.py "$ORIGINAL_REV1_ROM" \
  config/dismounted-sisters-experimental.json \
  --mapping docs/dismounted-remap-manifest.json \
  --out private/experimental/guarded-v2.sfc \
  --report private/experimental/guarded-v2-report.json \
  --ips private/experimental/guarded-v2.ips
FE3_ROM="$ORIGINAL_REV1_ROM" python -m unittest discover -s tests -v
```

config中の`mounted_config`はconfigファイル自身のディレクトリから解決する。`dismounted`の各人物のkey `1,2,15,65,66,79`は、作成する専用subpalette内の相対番号（後半は+64）であり、実ROM palette indexはそれぞれ `17,18,31,81,82,95`。原palette0/4は保持し、専用palette1/5を原0/4から複製したうえで髪色だけを設定する。

## 配置と処理

- 騎乗版は既存builderを内部呼出しして組み込み、原ROMを再度hash検証する。
- 個人palette index 66–68（class09）に加え69–71（class06）を使用。
- combined selector: PC `$304000` / SNES `$E0C000`
- graphics pointer selector: PC `$304200` / `$E0C200`
- animation pointer selector: PC `$304400` / `$E0C400`
- 下馬専用palette 3件: PC `$305000`以降
- graphics clone: PC `$310000` / `$E28000`
- animation14 clone: PC `$315000` / `$E2D000`
- animation15 clone: PC `$317000` / `$E2F000`

圧縮は原decoderに対応する自作literal-only encoder。再展開完全一致を確認する。32髪pixelsのindex3→15と、manifestの30 OBJのpalette0→1以外は変えない。manifestを原ROMから独立deriveした結果と完全照合する。

graphics/OAMのJML hookはPHP/PLPで比較前のflagsを保ち、最後に元pointer読出しと同じA/NZを返す。元JSR caller値はPHP後の`$02,S`で読む。X/Y/DBR、既存scratch変数を保存する。未知caller・他人物・他class・他animationは元pointerへ戻す。

## 実施済み検証

全25 unit tests成功（元Rev1を指定した場合）。これは実エミュレータ検証とは別。

- combined selector全65,536 class/name low-byte組合せと非ゼロhigh byte。
- graphics左右4caller・未知caller、全256name、flags組合せ。
- animation caller/context/class/name/indexの該当/非該当組合せ。
- stack・X・元のC/V/D/I/M/X保持、最終A/pointer、対象外fallback。
- 元ROM領域の変更許可範囲とhash/signature guard。
- 実生成clone buffersと各人物paletteを独立RGB verifierへ渡し、全27保存frames・palette両半で非髪RGB差分ゼロ。

reserved palette1/5の動的用途、死亡・必殺・魔法剣等の演出は別途検証が必要。静的検証を通過しただけで正式対応と扱わない。

### 初版v1の実エミュレータ確認

同じprebattle stateからの下馬パオラfixtureで、試作F100/150/180/200は原版F99/149/179/199と対応した。各対応時刻のRGB差は92 pixels、頭髪に局在。元と同じframe番号で比較すると背景やウィンドウ展開の位相差が生じるため、これを髪以外の描画破損と混同しない。試作には**ロード時に1 frameの遅延**が観測されており、時間完全一致とは主張しない。通常・必殺・死亡・左右・対象外の限定fixture検証結果と雷剣の失敗は[実行記録](../research/headless-probe/class-extension-research/experimental/README.md)を参照。これは改造名/class fixtureであり、自然加入した三姉妹の通しプレイ検証ではない。


### 発見した不適合: 雷剣のpalette競合

雷剣fixtureのF150で、原版と試作のCGRAM144–159は同じ雷用paletteへ上書きされることを確認した。下馬試作はこのrelative subpalette1へ頭部OBJを移しているため、頭髪が紫化し、髪以外の部位にも描画差が生じる。透明tileの動的検査だけではpalette bankの競合を除外できなかった。**この試作は雷剣不適合のため使用不可。** 通常・必殺・死亡fixtureの成功を全演出の安全性に拡張しない。Drive配布済みの騎乗版とは別の実装であり、下馬試作はDriveへ配布していない。魔法剣時の完全な原版fallbackまたは競合しない設計を再検討する。


## guarded-v2：魔法等の戦闘全体fallback

class06の実行条件を、左右両方のraw weapon ID（`$075F & $FF`, `$0760 & $FF`）がともに`$00..$28`かつ`$09`以外の場合に限定する。雷剣・魔法・杖・息・未知ID・`$FF`を含む戦闘では、三姉妹も下馬palette/graphics/animationの**三つをすべて原版へ戻す**。片側のみ許可したり、graphicsだけcloneを残したりしない。騎乗class09の既存切替は維持する。

これは魔法剣対応を完了した変更ではなく、不適合条件で実験的変更を適用しない保守的制限である。攻撃中だけ途中で色を戻すのでなく、ロード時の三hookに同一の判定を使う。現在の命令評価テストでは全65,536 weapon組合せで3hook一致（許可1,600・拒否63,936）、左対象でも右/左雷剣・未知IDのfallbackを確認。実runtimeでのロード順・状態一貫性は別途再検証する。

### 実ROMから確認した衝突経路

- 右 `$86E544` は`$075F`、左 `$86E61C` は`$0760`を `$8690F7`でweapon分類する。
- normalized `$09/$2D/$40` はspecial palette loader `$86E6E9` へ進む。raw `$09`は内部`$4F`に変換され雷用paletteを読む。raw `$2D..$3B` は攻撃魔法、`$40..$4E` は杖群として同系統へ分類される。
- 右DMA descriptor `$86E78D` の実byteは `01 FE 40 7E 60 00 90`。`$7E40FE`から96 bytesをCGRAM `$90..$BF`へ書き、右のrelative palettes1–3を上書きする。
- 左descriptor `$86E7B7`: `01 FE 40 7E 60 00 D0`、左のCGRAM `$D0..$FF`を上書きする。
- 通常special loaderの初期転送はそれぞれ自側bankだが、それだけで相手側が安全とは断定できない。breath loader `$86E71B` はclass `$2A`で固定descriptor `$86E7D3`（`01 92 88 CA 60 00 D0`）を送り、callerが右でもCGRAM `$D0..$FF`へ到達し得る。

したがって最小の雷剣IDだけを除外せず、両側いずれかが非許可範囲なら下馬改修全体を無効化する。別の色slotへの移動や魔法palette変更は行わない。全演出・全章の自然な進行での安全性は引き続き未確認。

### guarded-v2の限定実行検証

[再現記録と結果](../research/headless-probe/class-extension-research/guarded-v2/README.md)。原版・v1・v2を混同しない。

- 右雷剣、左雷剣、相手だけ雷剣: 各1000 video frames、10frame間隔の100観測点で、原版と同絶対時刻の画面・VRAM・CGRAMが完全一致。これらでは下馬の髪色変更を適用しない。
- 通常・必殺・本人死亡: 各600frames・60観測点でv1の正常ケースと画面・VRAM・CGRAM一致。通常の戦闘開始時1frame遅延は残る。
- 非対象下馬シーダ・既存騎乗パオラ: 180frame代表で画面・VRAM・CGRAM一致。
- 独立IPS再適用で生成ROMと完全一致（467 records、4,194,304 bytes）。SHA-256 `18cdb1256739a57fd8213932402a2e0857d20660a67dc0636db91df23fd12dbd`。

実行は意図的なrenderer入力fixtureであり、三姉妹の自然加入・全章通しプレイ、全武器・全演出・実機を検証したものではない。10frame間隔の観測を全フレーム検査と呼ばない。厳密な非髪RGBゼロの根拠は静的27保存frames検証、runtimeは比較条件を限定したものとして区別する。元ROM・配布済み騎乗版・使用不可v1を上書きしていない。

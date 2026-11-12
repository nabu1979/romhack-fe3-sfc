# 下馬class06 experimental builder

**不適合を確認した研究用試作。配布・プレイ用には使用しない。** 前提は[dismounted design](dismounted-design.md)と[reviewed remap manifest](dismounted-remap-manifest.json)。既存の騎乗版builder/生成ROMを変更せず、元Rev1から別名出力する。

```sh
python tools/build_dismounted_patch.py "$ORIGINAL_REV1_ROM" \
  config/dismounted-sisters-experimental.json \
  --mapping docs/dismounted-remap-manifest.json \
  --out private/experimental/dismounted-experimental.sfc \
  --report private/experimental/report.json \
  --ips private/experimental/dismounted-experimental.ips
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

全23 unit tests成功（元Rev1を指定した場合）。これは実エミュレータ検証とは別。

- combined selector全65,536 class/name low-byte組合せと非ゼロhigh byte。
- graphics左右4caller・未知caller、全256name、flags組合せ。
- animation caller/context/class/name/indexの該当/非該当組合せ。
- stack・X・元のC/V/D/I/M/X保持、最終A/pointer、対象外fallback。
- 元ROM領域の変更許可範囲とhash/signature guard。
- 実生成clone buffersと各人物paletteを独立RGB verifierへ渡し、全27保存frames・palette両半で非髪RGB差分ゼロ。

reserved palette1/5の動的用途、死亡・必殺・魔法剣等の演出は別途検証が必要。静的検証を通過しただけで正式対応と扱わない。

### 実エミュレータ初期確認

同じprebattle stateからの下馬パオラfixtureで、試作F100/150/180/200は原版F99/149/179/199と対応した。各対応時刻のRGB差は92 pixels、頭髪に局在。元と同じframe番号で比較すると背景やウィンドウ展開の位相差が生じるため、これを髪以外の描画破損と混同しない。試作には**ロード時に1 frameの遅延**が観測されており、時間完全一致とは主張しない。通常・必殺・死亡・雷剣・左右・対象外の追加実行検証は継続中。これは改造名/class fixtureであり、自然加入した三姉妹の通しプレイ検証ではない。


### 発見した不適合: 雷剣のpalette競合

雷剣fixtureのF150で、原版と試作のCGRAM144–159は同じ雷用paletteへ上書きされることを確認した。下馬試作はこのrelative subpalette1へ頭部OBJを移しているため、頭髪が紫化し、髪以外の部位にも描画差が生じる。透明tileの動的検査だけではpalette bankの競合を除外できなかった。**この試作は雷剣不適合のため使用不可。** 通常・必殺・死亡fixtureの成功を全演出の安全性に拡張しない。Drive配布済みの騎乗版とは別の実装であり、下馬試作はDriveへ配布していない。魔法剣時の完全な原版fallbackまたは競合しない設計を再検討する。

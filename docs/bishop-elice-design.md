# エリス昇格後 / 司祭18の主髪色

本人の「エリスは司祭にクラスチェンジ後も」によりname32/class18が採用済。シスター16とは別paletteを持つ。髪以外・頭飾り・曖昧な暗い輪郭は変えない。

## 原版の選択と追加画像ロード

提供Rev1のclass正規化ルーチン（PC031ADF～031B5C）には05/09/0A/2B/13/17/15の例外があるが18の例外はない。genderによる09/0Aの男性表示への変更とは別で、司祭18はそのまま18として扱われる。これは原ROM命令列の確認であり、自然昇格プレイの記録ではない。

class18のbase GFXは8192 bytes、anim43（weapon40）と44（weapon2D）は各16frames。frame4～7のtile256以上は本体atlas外であり、単に空白として除外してはならない。原追加画像選択table PC0A8952には18/01、18/00があり、対応する追加GFX table PC0A8969のindex3/4は同じpointer C78CFE（2048 bytes）を参照する。元ロード経路L86ECC7/L86ECD3→L86ECDF→L86ECABを参照し、この追加画像をtile256から扱って全保存姿勢を再構成した。

## 静的検証

[manifest](bishop-elice-manifest.json) / `tools/inspect_bishop_elice.py`。

- anim43/44の全32frames。各0～9frameで赤い主髪10があり、各14 OBJ pixels。
- 主髪source112 pixels（本体と追加GFX）。20frame合計280 OBJ pixel出現。
- 拡大した実pixelとindex格子で主髪10が頭部のみであることを確認。顔の暗部4/D、白青の飾り7/3等は変更しない。
- palette word10/74を、顔50の座標(20,8)・BGR555 6DA6の色相へ変更。原HLS明度・彩度を維持してBGR555量子化すると両halfとも7D40となる。
- 非髪10352 RGB checksで差0。GFX/OAMは原版のまま。別palette6等のeffectは変更対象palette0ではなく不変。
- 私的証拠画像: `private/bishop-18/full-sheet.png`、`head-index-grid.png`。画像AIによる補完なし。

これは主髪色10の限定実装根拠で、全髪輪郭のsemantic maskが完成したという意味ではない。自然加入・昇格や実機は未検証。左右、攻撃魔法、回復杖、被弾・死亡の実行結果は統合担当のruntime記録で区別する。本調査は新しい確認用ROMを作成していない。

```sh
python tools/inspect_bishop_elice.py "$ROM" --out /tmp/bishop-elice-manifest.json
```

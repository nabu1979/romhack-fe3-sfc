# 必殺fixtureの分岐確認

原Rev1を読取り、旧fixtureで左が「受け止め」になる条件を解析した。新ROM生成なし。

- A204系はflags `$07B9` を `$101A`、damage delta `$07BA` をA434経由で `$101B` へ渡す。左右旗だけでなくdeltaも必要。
- 原PC032DC8（参照AD6C）は `LDA $101B; BNE ...`。delta00なら受け止め側へ進み、後続必殺文のbit02判定へ到達しない。
- 非零ならAD97→ADAAで `$101A & 02` を確認。ADD4でもbit02を確認し、文コード `00 22 00 A0` を組み立てる。
- animation側は原PC032A29（参照A9CD）がbit02を確認し、通常sequence番号へ06を加える。

したがって左flags16に加えdeltaF7（signed -9）を指定する検証fixtureは、この分岐を通す目的では整合する。これは戦闘計算で得た合法な結果という主張ではない。必殺の合格判定には実画像の「必殺の一撃」表示と対応動作を確認する。flagsの名称だけでは合格にしない。

source: https://github.com/minirop/fe3/blob/8e2f9ad31763a1c13ddecc098fafd546cf332de4/src/bank006.asm

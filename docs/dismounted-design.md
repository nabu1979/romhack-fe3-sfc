# 下馬女性騎士 class `$06`：個人限定graphics/OAM切替設計調査

確認日: 2026-11-12。対象は既存と同じ日本語Rev1 SHA-256 `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18`。

**設計解析記録。現在は続行指示に基づく独立experimental builderを実装済み。** [実装と検証](dismounted-builder-experimental.md)を参照。配布済み騎乗版は変更しておらず、全条件での正式対応を意味しない。

## 目的と前提

静的検証側で提示された案は、髪を含む30 OBJだけをsubpalette 0→1に切り替え、髪index 3の32 source pixelsをindex 15へ移すこと。これは本書で再計数した結果ではなく、別の静的調査から受け取った前提である。

共有graphicsや共有OAMを直接改変しない。class `$06`のパオラ（name `$2F`）、カチュア（`$1C`）、エスト（`$2A`）だけがcloneを参照する。他人物・他class・他animationは原版へ戻す。cloneの3人物共有はpixel/index再割当が同じ場合に限り、色は人物別paletteで持つ。

## 実ROMで照合したgraphics経路

| 箇所 | SNES address / PC offset | 原版命令・意味 |
|---|---|---|
| graphics helper | `$86E9ED / 0369ED` | `STX $15; AND #$00FF; STA $17; ASL; ADC $17; TAX` |
| pointer読出し開始 | `$86E9F8 / 0369F8` | `LDA.l $9588B4,X; STA $72` |
| pointer下位読出し | `$86E9FE / 0369FE` | `LDA.l $9588B3,X; STA $71` |
| 展開呼出し | `$86EA04 / 036A04` | `JSR $F843` |

helper入口はA=graphics class、X=展開長。pointer読出し時には `$17`=class low byte、`$15`=展開長、X=class×3。**この時点のXは人物IDではない。**

元pointer読出し12 bytes:

```text
BF B4 88 95 85 72 BF B3 88 95 85 71
```

原版の同helperを呼ぶ4箇所も実ROMバイト検索・前後命令で照合した。

| side | JSR位置 | JSRがstackに置く16-bit return値 | class元変数 |
|---|---|---|---|
| 右・通常 | `$86E813` | `$E815` | `$1012` |
| 右・特殊展開長 | `$86E85A` | `$E85C` | `$1012` |
| 左・通常 | `$86E8E9` | `$E8EB` | `$1013` |
| 左・特殊展開長 | `$86E930` | `$E932` | `$1013` |

4箇所とも `JSR $E9ED` (`20 ED E9`)。通常経路X=`$4000`、特殊経路X=`$2000`。class06がどの経路を使うかをdynamic traceで再確認し、未知callerを推測で対象にしない。

### 推奨hook案（まだコードを作らない）

12-byte pointer読出し区間をJML（4 bytes）＋NOP（8 bytes）で置換する設計を優先する。JMLならstackに新たなreturn frameを積まない。新helperに入った直後の`$01,S`は原JSRの16-bit return値であり、上記4値のwhitelistからsideを識別できる。**PHP/PHA等を積む前に読むか、追加分を正しく加算する必要がある。**

- `$17 & $FF == $06`、対応sideの `$1012/$1013 & $FF == $06`、対応するname `$0763/$0764 & $FF` が三姉妹、callerがwhitelist内、のすべてを満たす場合だけclone pointerを設定。
- 非該当時は失われる上記12 bytesの読出しを忠実に再現。
- 両方とも`JML $86EA04`へ戻り、原版の展開・DMA・左右処理は継続使用する。
- 左右のclassが同じことや、人物が片側にだけいるという仮定で判別しない。
- 参考としてJSL hookも可能だが、その場合は追加3-byte return frameにより原callerは入口`$04,S`になる。JML方式と混在させない。

## animation/OAM pointer経路

| 箇所 | SNES address / PC offset | 原版命令・意味 |
|---|---|---|
| animation helper | `$86F41F / 03741F` | `STA $15; ASL; ADC $15; TAX` |
| pointer読出し開始 | `$86F425 / 037425` | `LDA.l $958CEA,X; STA $72` |
| pointer下位読出し | `$86F42B / 03742B` | `LDA.l $958CE9,X; STA $71` |
| return | `$86F431 / 037431` | `RTS` |

失われる12 bytes:

```text
BF EA 8C 95 85 72 BF E9 8C 95 85 71
```

helper入口Aは**animation selector index**であってclass IDではない。pointer読出し時には `$15`=selector index、X=index×3。

- 右側call `$86F31C`（stack return `$F31E`）。直前に `$03=$7AFE` を設定し、class selector helper `$9050` を呼んでいる。
- 左側call `$86F343`（stack return `$F345`）。直前に `$03=$89FE` を設定し、class selector helper `$9067` を呼んでいる。
- `$03`はこの位置でsideを表す保存先contextとして利用できる。さらにcaller returnのwhitelistを照合して誤認を防ぐ。未知の`$03`・callerでは必ず原pointer。

Rev1 selector table `$958C36`でclass06に対応する保存animationは以下の2件を確認した。

| index（10進） | pair（class, weapon-kind） | 元compressed pointer |
|---|---|---|
| 14 | `06,00` | `$C0B5F3` |
| 15 | `06,09` | `$C0B937` |

12-byte pointer区間をJML＋NOPへ置き換える設計とし、class06＋三姉妹＋side/caller一致＋index14または15の場合だけ該当cloneへ。復帰は`JML $86F431`。同じ人物でもindexを一律に固定せず、14と15を別々に保つ。

cloneはOAM entryの必要なpalette bitsだけを変える。animation command stream、timing、OAM座標・size・flip・tile番号・優先度、frame数、offset tableを変更しない。再圧縮後には元と同じdecoderで再展開し、許可したOAM bit差分以外がないことを機械検証する。

## register・状態の契約

- この経路はA/X 16-bit。`$1012/$1013`や`$0763/$0764`を16-bitで読むと隣接値が上位byteへ入るため、比較時は必ず`AND #$00FF`。
- 元区間はX、Y、DBR、D、stackを変えない。新helperも変えない。`$15/$17/$03`を一時変数として破壊しない。
- 元区間の出力は`$71..$73`=24-bit pointer、A=pointer下位16 bit。最終N/ZはこのAに対応する。
- 元LDA/STAが変えなかったC/V/D/I等を独自CMP/算術で変えたまま戻さない。M/X widthも維持する。PHP/PLPを使う場合はstack-offset計算に反映し、最終LDAでN/Zを元の契約へ戻す。
- graphicsの展開長・展開待機・DMA、animation helper後の左右反転や攻防側分岐は元コードを維持。
- hook時はROM hashと全12-byte signature、caller bytes、復帰先命令を確認。不一致で自動継続しない。

## 実装前の停止条件・動的検証

現状は次の確認が済むまで正式拡張しない。

1. class06のreserved subpalette1が武器・攻撃特殊効果・被弾点滅・左右・palette前後半・各武器種で上書きされないこと。占有されるなら本案を棄却/再設計する。
2. 許可された30 OBJ/32 pixels以外の元graphics・OAM・画素が不変であること。
3. 両側三姉妹、片側対象外、同class別人物、別class三姉妹、上下byteに隣接値が入る場合でside/対象判別が正しいこと。
4. clone graphicsとclone OAMが必ず同じ人物側で同時に選択され、片方だけ切り替わる状態がないこと。
5. 元のclass06 character・非対象classが元pointerへ入り、改変前と描画差分ゼロであること。
6. 攻撃・回避・被弾・必殺・武器種・左右等の実描画を確認。保存OAM frameの静的比較だけで全行動検証としない。

## 根拠

原ROMの実バイトを優先。[minirop/fe3 reference](https://github.com/minirop/fe3/tree/8e2f9ad31763a1c13ddecc098fafd546cf332de4) `src/bank006.asm` の `L86E991`, `L86F3C3` 等は対応する別revisionの読解補助。Rev1は該当部分で`+$5C`だが、他の箇所へ一律加算する規則にはしない。

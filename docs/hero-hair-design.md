# オグマ・ナバール昇格後 / 勇者12の主髪解析

本人指定により、オグマ/ナバールは傭兵11だけでなく昇格後の勇者12も対象。ほかの勇者は自動採用しない。原ROM全52保存frameを静的抽出し、各frameの頭部範囲を手動照合した。

[mask](hero-hair-mask.json) / `tools/inspect_hero_hair_mask.py`:
- selector32:42frame、33:10frame。
- 頭部の色8/9が111 source pixels（8:74、9:37）。色15は頭髪に含めない。
- 同じsource pixelを髪/非髪双方へ認定する衝突なし。
- 頭髪以外の同系色は盾縁、胸/腰の装飾、足先等にある。単なるclass/人物palette交換では維持できない。
- 私的根拠: `private/requested-0x12/hero-review.png`、`selected-hair-review.png`（許可主髪だけ紫のmask表示）。これは改修画像・ROMではない。

## 8x8分割の適用条件

傭兵方式の「頭16OBJを8x8へ分割し、髪tileだけ別palette」をそのまま移植はできない。勇者の髪を含む8x8tile内には、髪と同じ色8/9の**非髪11pixel**が残る。髪pixelだけのindex再割当が必要。

その髪tile群に含まれる非髪indexは `1,2,3,4,5,6,7,8,9,11,13,15` の12種類。どれも原RGBを保持する。

さらに既存pal1にはeffectの非透明pixelがあり、使用indexは1/3/4/5（OBJ出現回数162/226/68/30）。原pal1のこれらは両halfとも黒。4slotを固定で予約したまま、非髪12色＋髪2色＋透明を追加すると16slotへ収まらない。

技術的な容量候補は、effectの同値黒4indexを1slotへ統合すれば、透明1＋非髪12＋黒effect1＋髪2=16slotでちょうど収まること。ただしこれは**容量だけの候補**であり、安全に実装可能と認定していない。effectのtileがpal0等で再利用されないか、runtimeで生成・上書きされないか、index別に演出上の意味がないかを確認する必要がある。RGBが同じでもその確認なしにeffectを変更しない。

全52frameで非髪RGB差分ゼロ、priority/flip/描画順/scanline上限、通常・critical・死亡等の実行を検証するまでは、mask完成だけでパッチ完成とはしない。髪の暗い輪郭を新たに髪へ認定していない。今回のツールはsource-only manifestを出力するだけで新ROMを作らない。

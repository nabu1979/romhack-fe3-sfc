# 採用済み傭兵2名の髪分離調査

対象: オグマ name0D / ナバール name12 × class11。採用済みだが、本書時点では新規ROMへ統合していない。既存三姉妹guarded-v2を変更しない。

## 髪mask

原ROMからselector30の16frames、31の2framesを復元して目視確認し、各姿勢の頭部にあるindex7/8/9だけを髪と分類した。矩形全体や最頻色を髪とみなしていない。姿勢別の頭部Y帯とsource座標は [manifest](mercenary-hair-mask.json) に保存。

- 髪: source107 pixels（index7:14、8:61、9:32）。
- 非髪として保護する腰飾り: index8のsource15 pixels。
- 同じsource座標の髪/非髪の分類衝突はない。
- 元形状、姿勢、OAM、座標、輪郭を変える方針ではない。

## 同一subpalette内では空き不足

palette0のindex1..15はすべて保存frameで使用されている。前後半それぞれの16 wordも全て異なる。非髪が13 opaque色（1..6,8,10..15）、髪に独立した3階調を与えると16 opaque色＋透明=17 slotsとなり、同じ16色paletteで単純に髪8を空きindexへ移す案は成立しない。色の統合や陰影削減で妥協しない。

## 頭OBJのみpalette1へ分ける案も衝突

髪を含む25 OBJ内で非髪に使われないindexは12なので、髪8→12自体は候補になる。しかし元anim30/frame10/OBJ0（tile175、8px）はpalette1のindex2/3で不透明10 pixelsを描く。palette1をpalette0のコピーにすると、前半の元6E20/7EE0が0205/0268、後半の元0000が3575/41D8となり、非髪が変わる。両半合計20 RGB差分を具体的に確認した。

このOBJを「魔法時にしか出ない」「通常時は透明」とは証明しておらず、guard条件だけで存在を無視しない。palette1借用案は現状不採用。[容量・衝突の機械結果](mercenary-palette-capacity.json) を参照。

## 次の最小調査候補

保存OAMにpalette3の使用はなかった。通常の剣は武器paletteをrelative2へ転送する一方、雷剣/魔法はrelative1–3を上書きするため、**自身の武器を剣00..0E（09除外）へ限定し、両側magic gateを維持したpalette3借用**が次の調査候補になる。ただし保存OAMの未使用はruntime未使用の証明ではない。武器・効果のDMAと実描画を確認し、非髪差分ゼロを示す前に実装・統合しない。

anim30/frame10のpalette0 tile316はこのatlas外の別ロード領域。これは推測で埋めず未確認とする。髪色変更がこの効果に影響しないこともruntime検証の対象になる。

再現（read-only）:

```sh
python tools/inspect_mercenary_hair_mask.py "$ROM" --out /tmp/mercenary-hair-mask.json
python tools/inspect_mercenary_palette_capacity.py "$ROM" --out /tmp/mercenary-palette-capacity.json
```

## pal3 静的成立とruntime不成立リスク

`build_mercenary_buffers.py` の独立展開buffer検査で、髪8の61sourcepixelsだけを12へ、25頭OBJだけをpal3へ変更し、pal3をpal0複製すると18frame・両半の既知非髪7732pixel色差0となる。pal0/1/2の全wordを保持するためatlas外のOBJも元OAM/元palette/元VRAM参照が不変（2560pixel機会）。これは実行検証ではない。

しかし独立sourceレビューにより、pal3は非weapon依存のDMA対象でもある（C2D6→C3A0/C399等）。さらに原fadeのD8CC/D935はCGRAM80/C0から0060bytes、つまりpal0..2だけを処理しpal3を含まない。髪だけfadeが異なる可能性をweapon gateでは排除できない。**この案を通常版へ有効化しない。** 同一paletteの容量不足は残っており、実行時fade/DMAを変更するなら別の影響解析が必要。

顔色根拠とHLS変換した六shadeは `../config/mercenary-hair-proposed.json` に保存。未適用。白色shadeは彩度0を保持するため白のままである。

独立エミュ実測でも原オグマclass11の死亡時F370/380/390でpal0が変化しF400で復元する一方、pal3 B0..BFは全期間同一だった（normal/critical/death各1000F採取）。原版死亡fadeのpal3不追従を観測したため、単独pal3移動案は見送る。詳細timelineは非公開 `fe3-probe/adopted-runtime/original-pal3-timeline.json`。将来の拡張fade処理やOBJ分割は別設計であり、本採用に含めない。

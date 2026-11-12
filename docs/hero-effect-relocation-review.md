# 勇者の黒effect分離・独立安全レビュー

対象は採用済みオグマ・ナバールのclass12。原Rev1 ROMを読むだけで実施。追加確認ROMは生成していない。

再実行: `python tools/audit_hero_effect_relocation.py ORIGINAL.sfc --out docs/hero-effect-relocation-audit.json`。

## 静的に確定した点

- 全52保存frame、全paletteのOBJ参照を含めて確認。effect source tiles 139,140,141,142,143,155,156,171,172,187,188 は全てpal1/pal2共有。元tileの黒index統合は不可。pal1側だけ複製を使う。
- 複製先59,66,94,101,111,118,119,120,127,169,170 は全保存frameで未参照。原gfx 7680bytes/240tilesを増やさず収容できる。pal2側の元tileはそのまま保全する。
- pal1非透明index1/3/4/5は、原paletteの両halfともBGR555=0000。複製側だけindex12黒へ統合すれば静的色は同じ。

## 色変換

原Rev1 PC035B34..035BA8（参照disassembly L86DAD8）をbyte列で照合した。48色を32stage処理し、各RGB成分へstageを加え飽和する。色indexを判定する分岐はない。原1/3/4/5の黒と置換先12の黒は全32stageで同じ値になる。pal1はこの48色範囲内なので、pal3案と違って転送範囲拡張や別fade同期は必要ない。

ただしこの解析はこの変換経路の同値性であり、全演出を実行済みという意味ではない。

## 読み取った転送範囲

参照disassembly E991はclass gfx pointer9588B3を用いる。E9ACはweapon table958B82の長さを読み、VRAM境界から長さ/2 wordsを差し引いた場所へ別weapon画像を転送する。原ROMのweapon00..0E（09除外）は全て長さ0200bytes。通常class12のこの経路でweaponはtile240..255相当、複製先は最大170なので非重複。09は0400bytesで別扱いのためこの結論へ含めない。

palette初期転送ではE542/E61A系がCGRAM90/D0から0060bytesを書き、pal1を上書きできる。通常剣の経路はA0/E0から0020bytes。魔法・特殊武器・相手側演出は全戦闘gateと実行検証が必要で、単に未使用tile/黒色だから全条件安全とはしない。

## OAM形式の別件確認

参照disassembly FEA1..FF51はcountの後にsize maskを読み、8個の(y,x,tilelow,attr)ごとに次maskへ進む。既存extractorとbuilderの8個毎mask形式は一致する。attr bit0は描画側に応じclear/setされる。増加したOBJによるruntime破損を形式推測だけで修正せず、展開buffer/参照offset/OBJ割当を調べる。

## 残る実行検証

動的に別演出が書くVRAMや生成OBJの全経路までは、この保存frame監査で証明できない。実装後は両側・通常/critical/死亡・magic fallback、全OAM属性/順序/scanline制限を確認する。静的非髪RGBゼロ検査とこの原命令解析は実行検証を代替しない。

参照source: https://github.com/minirop/fe3/blob/8e2f9ad31763a1c13ddecc098fafd546cf332de4/src/bank006.asm 。別revisionのラベルはRev1 PCと区別した。

### append OAMが壊れる原因の特定

通常class初期化F2B8/F2DF→F3C3（958CE9）→F3ED/F486は、展開済みheader/tableをそのままコピー後、tableの各pointerで読んだframeを**table直後から順番に再配置**する。コピー済みtablepointerは更新しない。したがって古frameを残して末尾へ新frameをappendしpointerだけ変える方式は不適合。新frameをtable直後へcompact配置してoffsetを再計算する必要がある。

保存先は右7AFE、左89FE、次領域98FEで各0F00bytesの枠。新展開長がこの枠内かも別途assertする。左右mirror処理はx反転とsize補正も行うため、両側の実行を検証する。

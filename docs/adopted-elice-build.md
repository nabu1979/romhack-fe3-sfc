# エリス先行統合（通常配置）

`tools/build_adopted_hair_patch.py` は原Rev1から三姉妹guarded-v2を再構築し、エリスname32/class16のpaletteだけを追加する。初期配置・イベント・成長等は変更しない。傭兵2名は採用済だがpalette安全性の検証中で、本出力では有効化しない。

エリスの元palette word10/74のみを7D40へ変更。顔sample、色変換、対象42sourcepixelsの根拠はelice-hair-manifest.json。GFX/OAM/その他paletteは原版のまま。静的全12frame/両半の非髪2324pixel色差0。selectorは全65536name×class入力で検査し、エリス以外を既存v2 selectorへ元A/X/stackのまま渡すことを確認した。[実行検証](../research/headless-probe/adopted-runtime/README.md)では左右の表示、左側被攻撃死亡、非対象マリアを確認した。原版と同一frame比較でVRAM一致、人物の主髪色CGRAM138/202以外は一致。左死亡は1000frames・10frame間隔で死亡文と消失を確認。自然加入からの通しプレイ、全行動、第2部、実機は未確認。

```
python tools/build_adopted_hair_patch.py "$ROM" --out private/adopted-elice-sisters.sfc --report private/adopted-elice-sisters-report.json --ips private/adopted-elice-sisters.ips
```

生成ROMはprivateのみ。元ROM/ゲーム画像をGitHubに保存しない。

## ビルド・独立テスト

通常配置ROM SHA256: `0e7268e40aeba46a69f2c61a2658269944af7243aecf1be90277d888ef6ef16b`。
元Rev1からのIPS適用結果は生成ROMに完全一致。既存guarded-v2と比べて新selector、独立paletteとtable参照、入口hook、checksum以外のbyteは不変。エリスpaletteの変更wordは10/74だけ。原版portrait sampleおよびエリスmanifest/reportを独立再生成して保存記録と一致確認。

`test_inspect_rom`、`test_hair_selector`、`test_dismounted_builder`、`test_adopted_hair` の26 testsを `FE3_ROM` 指定で実行し、skipなしで通過。追加確認ROM禁止を守り、章開始TEST ROMを出力するtest群は今回は実行していない。

三姉妹の通常v2を再生成し既知SHA256一致を確認したうえで、新版とのruntime回帰を実施。三姉妹各右側×騎乗/下馬の180F計6組、およびパオラ雷剣fallback1000F/10F間隔100組の合計106組で、画面・VRAM・CGRAMは完全一致した。結果・fixtureは上記実行検証に保存。

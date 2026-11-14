# 採用対象の統合開発ビルド

> 履歴資料: この文書は作成時点の版・検証結果を保存している。現在の配布版と操作仕様は[README](../README.md)、適用順は[現行ビルド手順](current-build.md)を参照。旧Yの常時OFF仕様は最新のY切替で置き換えられている。

通常初期配置を保持する。採用対象一覧はtarget-roster.mdが正本。生成や静的検証は配布許可・動的合格を意味しない。

```sh
python tools/build_archer_experimental.py "$ROM" --out private/all-adopted-development.sfc --report private/all-adopted-development.json
python tools/repack_development_assets.py private/all-adopted-development.sfc --hero --out private/all-adopted-compressed-development.sfc --report private/all-adopted-compressed-development.json
```

コード依存順はarcher→bishop→hero→mercenary→adopted(Elice)→dismounted→mounted。既存先行版を上書きせず別ファイルに出力。

弓追加: カシム name0C/class0B、ジョルジュ20/0C、ウルフ14/0Eと下馬14/0B。カシム・下馬ウルフだけ髪15→4を同pal0内で分離、OAMは原版。その他弓はpalette-only。研究manifestから実色・非髪差分ゼロ根拠を再生成する。対象外name/classへは従来hookへfallbackする。

傭兵対象: 0D/12/19/1A × class11。勇者対象: 0D/12/26 × class12。シーザ19・ラディ1Aの勇者は未指定なので含めない。エリス32は16/18。IDsは16進。

追加palette indexは72..84。table300100..3001FEと次の既存palette300200は非重複。今後85以上を追加するにはtable移設が必要。

自作codecで傭兵/勇者clone圧縮のみ最適化し展開byte完全一致を確認。原timeline/headerを維持してもロード時間は変わり得る。literal試作はロード2F遅延を観測、圧縮版の実測を別記録とし、同frame不一致を隠さない。

## 拡張領域配置（PC offset、終端はexclusive）

| 領域 | 範囲 |
|---|---|
| palette pointer table 85件 | 300100–3001FF |
| 既存騎乗palette | 300200–300500 |
| 既存下馬code / palette | 304000–304600 / 305000–305300 |
| 既存下馬gfx / anim | 310000–315000 / 315000–319000 |
| エリスシスターcode / palette | 320000–321000 / 321000–321100 |
| 傭兵code / gfx | 330000–333000 / 338000–340000 |
| 傭兵anim / palette | 340000–344000 / 344000–344400 |
| 勇者code / gfx | 350000–353000 / 358000–360000 |
| 勇者anim / palette | 360000–364000 / 364000–364300 |
| エリス司祭code / palette | 370000–371000 / 371000–371100 |
| 弓code / ハンターgfx | 380000–382000 / 388000–390000 |
| 弓palette4件 | 390000–390400 |

実際のcode/streamは各予約範囲より短い。各builderのサイズassertに加え、最上位builderでtable末尾3001FFが次領域300200以下であることをassertする。既存先行版の領域を再利用しない。

## 先行検証と最終統合版の関係

[integrated-component-preservation.json](integrated-component-preservation.json) はexpanded SHA9da05841…からall SHA b9e7fda5…への全差分を検査した証拠。先行15領域（既存対象code・gfx・anim・palette・pointer entries0..80）はbyte単位不変。差分3072bytesは弓追加、hook入口jump、checksumの許可範囲だけ。

したがって先行版の描画・fade・分離の検証は同一部品の証拠として利用できる。ただし入口wrapperが増えるので、最終版でのdispatch回帰と全体干渉が合格したことまで意味しない。先行版と最終版のSHA、実行条件、検証済範囲を分けて記録する。

## 独立ビルド検査

統合圧縮版SHA256 `b9e7fda5ddf7ae30fc2591de5bfb172193d1e92e1cd4b0276ccb38db8a30ce4a`（4,194,304bytes）。原ROMとの差は元3MiB範囲内で39bytesのみ：checksum4、palette table参照6、selector入口5、GFX hook12、anim hook12。初期ユニット配置・能力値・イベント等の原データは変更していない。追加データは拡張領域に置く。

原ROMからのIPSは27,255bytes、SHA256 `b862999778c9ce1d83040ef20f298a8d627f623005bf811a58485c177e8acff4`。独立適用結果が統合ROMにbyte単位で一致。`FE3_ROM`指定で36 testsをskipなしで通過。章開始TEST専用ROMを作るtest群は、追加確認ROM禁止に従い今回は実行していない。これは静的/selector/codec/配置の合格であり、動的な全条件合格の主張ではない。

## 最新除外: カチュア

本人の最新指示によりname1C/class09・06は改変対象から除外。既存builderと既配布ROMの再現性を維持するため、`exclude_catria.py` を最後に適用する。

```sh
python tools/exclude_catria.py private/all-adopted-hunter-tokens-v4.sfc --out private/adopted-no-catria-v5.sfc --report docs/catria-exclusion-preservation.json
```

top wrapper codeを3A0000–3A3000予約範囲へ追加し、当該人物・兵種のpalette/gfx/animを原版命令へ直接戻す。魔法条件に依存せず常に原版。旧Catria paletteデータは未参照として残存するが、適用されない。他17組の元asset/codeはbyte不変。入口wrapper増加のruntime短回帰は別途行う。

`test_catria_exclusion.py` は全65536name×class、全左右weapon組、既知左右callerと未知callerの分岐・stack保存を検査する。旧v4・b9を上書きしない。

## 最新レビュー色訂正と元騎乗兵種guard

v6（セシル下馬追加、palette tableを3B4000へ移設）に `revise_reviewed_hair_colours.py` を適用したv7は、palette/checksumの65bytesだけを変更する。code/gfx/animは不変。原版勇者へ戻したオグマと傭兵の統一、ナバールのdark brown、エストの通常盗賊基準を反映。

```sh
python tools/revise_reviewed_hair_colours.py "$ROM" private/adopted-cecil-v6.sfc --out private/color-revised-v7.sfc --report docs/color-review-overlay-verification.json
python tools/add_social_dismount_hair.py "$ROM" private/color-revised-v7.sfc --out private/social-guard-v8.sfc --report docs/social-guard-v8-build.json
```

v8は通常のゲーム配置を保持する統合開発版。章開始を改変した確認用ROMではない。SHA256 `6ffdec49703b528fa1d9c7c2caf7ceec55db939620e0142860add5cd9fdc4dbb`。

- 男性ソシアルナイト下馬のアベル/ロシェ/ルーク/ロディにpalette86〜89を追加。赤髪はindex8/9であり、旧123マスクは鎧色だった。25格納frameを再確認し、44,632非髪pixelチェックで差0。
- Palla/Est女性下馬は元騎乗09、Cecil女性下馬と男性4名は元騎乗03だけを許可。元騎乗04（パラディン）、0A（ドラゴン）と不明条件は原版へ戻す。
- palette tableは3C4000、追加codeは3C0000〜3C3000、男性paletteは3C5000〜3C5400。既存gfx/animを変えない。
- sourceの分岐テストは7,168 palette条件、4,096 pointer条件を通過。実エミュによるfixture検証と自然進行は別の検証であり、sourceの成功だけで全機能合格とはしない。

[比較画像の再生成](review-gallery.md)と[現在の対象](target-roster.md)を参照。

[元騎乗制限の実エミュ検証](social-dismount-runtime-verification.json)：男性4名左右8例は180F時点で髪74画面pixelだけ変化。Paladin騎乗・下馬、Dragon由来Palla/Est下馬、CecilのPaladin由来下馬、カチュア除外は原版画面/CGRAMと一致。Palla Pegasus由来下馬はv6とv8が一致。これは限定fixtureであり、自然な加入/昇格/下馬の通し確認ではない。

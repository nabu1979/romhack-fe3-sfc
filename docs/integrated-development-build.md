# 採用対象の統合開発ビルド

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

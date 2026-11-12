# 勇者class12: 静的分離と開発版

本人採用のオグマ0D/ナバール12の昇格後だけを対象に、通常配置の開発版へ統合。配布はruntime検証後。

- 主髪111sourcepixels（8:74、9:37）だけを10/14へ分離。同じ頭tileの非髪8/9は保持。
- pal1の元effect11tilesはpal2でも共有されるため、未参照tile11個へ複製しpal1側だけ参照を変更。原tile/pal2は保持。
- effect4色はすべて黒なのでcloneに限りindex12へ統合。fadeは48色一様変換なので黒の同値性を維持する。
- 髪を含む16px OBJとeffect16px OBJを8pxへ分割。形状・座標・flip・priorityを保持。
- gfx長7680bytes、tile240未満。通常剣weapon overlay240..255と非重複。ただし動的な他effectとの競合は別検証。
- 両側rawweapon00..28/09除外の三hook一貫fallbackを維持。

52frames・両半の非髪合成RGB33856検査は各人差分0。最大24OBJ、単体保存frameのscanline最大7sprites/8tiles。左右とUI/effectを含む総OAM/scanlineの実測を要する。

## 実engineのframe契約

F3ED/F486はtableまでをそのままcopyし、その後framebodyをtable直後へ連続copyする。tableoffsetは再計算しないため、frameを末尾appendする形式は不可。writerはtable直後からcompact順に再構築する。左右WRAM7AFE/89FEから各0F00bytesの枠なのでdecoded長をassertする。test_split_frame_layout.pyでcompact位置とfooterを検証。

`build_hero_experimental.py` はElice・三姉妹・傭兵に勇者を加える開発builder。新章開始fixtureは作らない。

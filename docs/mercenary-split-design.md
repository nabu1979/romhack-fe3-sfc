# 傭兵: pal1保持 + 頭OBJ分割の開発案

通常配置の開発実装。未配布・動的検証前。オグマ0D、ナバール12 × class11のみ。class12勇者は別調査中。

## 分離方式

16px頭OBJを8px×4へ置換し、髪を含む8px tileだけpal1へ。各tileの表示位置、元flip、priority、描画順の局所関係を保持する。髪tile内の非髪は9色まで減る。元pal1のeffect色2/3は保持し、頭tileの元2→10、3→12へ置換、専用pal1の10/12に原pal0の2/3を複製する。残る非髪色はpal0から複製し、7/8/9のみ顔hueに変更する。腰飾り8はpal0のまま。

pal3借用と異なりpal1は原版のfade対象範囲。魔法がpal1を上書きするため、両側rawweapon00..28かつ09以外でのみpalette/gfx/animをまとめて有効化し、それ以外は戦闘全体で原版へ戻す。戦闘途中にpaletteだけ切り替える方式ではない。

## 静的検証

18frame・両palette半の合成画像を、座標・flip・描画順を含め比較。髪の許可pixel以外7302 RGB検査は各人とも差分0。atlas外pixelは値を推測せず原VRAM/palette/座標を指すsymbolic値の一致を確認。既存effectも保持。frame最大OBJ数14。frameレコードをtable直後に連続して再構築し、framepointerを書き換える。元timeline/headerを維持する。初版の末尾追加方式はengine前処理によるcompact先とpointerが不一致となりruntimeで破損したため廃止。静的再描画だけではこのengine契約を検出できなかった。

全65536組の左右weaponで三hookの有効/無効が一致。未知callerは既存hookへ戻す。元三姉妹/Elice selectorへfallbackし、既存機能を維持する。

## 必須の動的検証

- 両側/通常/必殺/死亡fade/被弾/撃破・既存effect色。
- 左右同時描画とsprite数32/scanline、tile数34/scanline、総OAM128枠の余裕。
- 元の16px単位処理を仮定したエンジン機能がないこと。
- 雷剣等で三hookが原版へ戻り、戦闘中に髪色が不連続に戻らないこと。

`build_mercenary_experimental.py` は元Rev1から既存Elice/sistersを含む開発ROMを生成する。新章開始fixture/初期配置差替えはしない。ROMや画像はprivateのみ。

# 弓発射fixtureと距離metadata

隣接Caeda戦闘stateの人物・class・weaponのみ置換すると、カシムの弓が発射されない原因を原Rev1コードと既存dumpで確認した。

- `$078F` bit02はこの戦闘表示準備での遠距離条件。
- 原PC030C8A（参照L868C83のLDA）、左PC030D0D（参照L868D06）はweapon18等の弓についてbit02が立っている時に許可値0を返す。clearなら値1を返す。
- 返り値1は右の第1打なら`$07BD=1`へ入り、A434の通常攻撃生成を迂回する。
- 既存カシム右fixture F50dumpは078F=00、07BD=01。画面で弓攻撃がなく敵反撃へ進む状況と一致する。
- 最小の人工fixtureは元の078F00にbit02を立てて02とする。初期07BD/BE/BFは元の00のまま。弓18は許可され、対する剣00は遠距離で反撃不可となる。

この変更は検証用WRAMだけ。ROMを変更せず、map位置や正規射程・命中・damage計算を再実行したことにはならない。発射動作・矢・表示文を実画像で確認して初めて弓攻撃の実行検証とする。変更flagだけで成功扱いにしない。

source: https://github.com/minirop/fe3/blob/8e2f9ad31763a1c13ddecc098fafd546cf332de4/src/bank006.asm

# 髪色の訂正比較

`python tools/build_review_gallery.py --out private/review-gallery` は原ROMと `private/social-guard-v8.sfc` から5枚の比較を作る。ROMを新たに生成する処理ではない。

各兵種の原版は左端1体だけ。ペガサス/女性下馬、傭兵/勇者、シスター/女性司祭、ハンター/ホースメン/スナイパー、男性ソシアルナイト下馬を別ページに配置する。カチュア、保留したドラゴン、固定したパラディンを改変済み欄へ混ぜない。

シーザ/ラディ勇者とカシムホースメンはユーザー要求の比較専用案。selectorに登録していない。前者は傭兵の主色/影色を勇者へ、後者はハンターの3段階をホースメンの髪3段階へ割り当て、既存の分離済み素材または髪専用paletteを描画に使う。

これは元データframe 0の静的再構成。palette前半を使い、外部武器/演出OBJを省略する。自然な戦闘、ロード、fade、相手側palette選択の証拠ではない。生成manifestにROM SHAとpalette/graphics/animationの参照元を残す。

# romhack-fe3-sfc

SFC『ファイアーエムブレム 紋章の謎』の原作のゲーム内容と戦闘グラフィックを尊重し、**選定したキャラクターと兵種の組み合わせに限り、戦闘シーンで見える髪の色だけを変更する**ROM改造プロジェクト。

原作の顔グラフィックにある髪色を基準に、戦闘ドット絵の陰影を維持したまま反映する。髪型、鎧・衣服、ドット絵の輪郭、戦闘アニメーション、ゲームシステムなどは変更しない。

対象候補には第1部・第2部の味方だけでなく、顔グラフィックのある敵将・NPCも含める。具体的な「キャラクター × 兵種」の採否は、候補一覧と比較画像を確認して個別に決定する。

- [要件仕様](docs/requirements.md)
- [現在の採用対象一覧](docs/target-roster.md)
- [Rev1解析記録](docs/rev1-analysis.md)
- [三姉妹ペガサスナイト試作・検証](docs/pegasus-prototype.md)
- [昇格・下馬の追加調査](docs/class-extension-research.md)
- [下馬版の独立試作](docs/dismounted-builder-experimental.md)
- [第1章から試せるTEST専用版](docs/start-test-roms.md)
- [三姉妹以外の未採用候補](docs/additional-candidates.md)
- [追加指定兵種の候補調査](docs/requested-class-candidates.md)
- [候補11名の原版palette選択と実行確認](docs/candidate-palette-selection.md)
- [エリス先行統合・通常配置](docs/adopted-elice-build.md)
- [傭兵の分離調査と制約の履歴](docs/mercenary-hair-separation.md)
- [採用対象の統合開発ビルド](docs/integrated-development-build.md)

**現在の状態:** 採否の正本は[現在の採用対象一覧](docs/target-roster.md)と[要件仕様](docs/requirements.md)。カチュアは除外、騎乗ドラゴンナイトは保留、下馬はパオラ・エスト・ミネルバをv9で実装（限定検証）、パラディンは騎乗・下馬とも原版固定。セシル下馬を含む通常配置v6から、オグマ（勇者原版・傭兵同色）、ナバール（ダークブラウン）、エスト（通常盗賊基準）の色訂正版v7を作成し静的検証。男性ソシアルナイト4名の髪8/9と元騎乗兵種guardをv8に追加、静的/source検証と15条件の180F実行比較を実施。シーザ・ラディ勇者とカシムホースメン（下馬含む）は最新指示で正式対象へ追加。v9でselectorへ反映、ラディ傭兵/勇者の色も原版ソシアル下馬を基準に統一。48テストと23条件180F比較を実施。全行動完了や配布承認とは区別する。既存の傭兵・勇者・下馬の分離処理は限定実行検証済みだが、魔法等で原版fallback、読み込み遅延等の制約がある。男性4名左右とPaladin/Dragon由来下馬の限定回帰は合格。全行動・自然進行からの全体検証は未完了。ROM本体はGitHubへ保存しない。

- [v9追加対象・限定検証](docs/reviewed-scope-v9.md)

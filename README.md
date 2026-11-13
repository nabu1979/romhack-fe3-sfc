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

**現在の状態:** 対象者・兵種は[現在の採用対象一覧](docs/target-roster.md)。2026-11-13に本人が顔の髪領域の最多色による比較見本を確定。全17人の色を[確定色v10](docs/confirmed-portrait-v10.md)へ統一し、従来の個別色指定を撤回した。対象判定はv9から変更せず、カチュア、騎乗ドラゴン、騎乗ソシアル、全パラディンは原版固定。髪以外の色・コード・graphics・配置の変更はない。自然進行・全行動の通し検証は未完了であり、魔法等で原版fallbackする既存制約は残る。ROM本体はGitHubへ保存しない。

- [v9追加対象・限定検証](docs/reviewed-scope-v9.md)
- [確定した顔最多色とv10検証](docs/confirmed-portrait-v10.md)

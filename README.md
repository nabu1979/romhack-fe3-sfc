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

**現在の状態:** 対象者・兵種は[現在の採用対象一覧](docs/target-roster.md)。本人承認の顔髪最多色による17名のv10を保持し、[追加7名のv11](docs/additional-portrait-v11.md)を統合した（合計24名）。髪以外のpalette entry、既存graphics/animationと人物配置は維持。追加対象判定とpaletteを実装し、パラディン全除外、カチュア除外、騎乗ドラゴン/ソシアル除外は維持する。自然進行・全行動の通し検証は未完了であり、魔法等で原版fallbackする既存制約は残る。ROM本体はGitHubへ保存しない。

- [v9追加対象・限定検証](docs/reviewed-scope-v9.md)
- [確定した顔最多色とv10検証](docs/confirmed-portrait-v10.md)

- [追加7名の承認色とv11検証](docs/additional-portrait-v11.md)

## 一戦だけ演出OFFにする追加操作（2026-11-13）

本人の実装指示に基づき、[攻撃対象の最終決定でYを使う追加機能](docs/y-battle-skip.md)をv11へ適用する独立ビルダーを追加した。Aは従来の3設定に従い、Yは当該戦闘だけ原作のOFF経路へ進む。原作の強制演出例外は保持する。保存設定・髪色・戦闘計算は変更しない。これは髪色改修とは別の明示承認された操作追加であり、他のゲームシステム変更へ拡張しない。

Yの3設定はnative OFFと音声PCMまで一致。AのON2設定は画面/ゲーム状態と全APU/DSP書込列が一致したが、PCMのビット一致は満たしていない。実機聴感・全イベントは未検証。音の差と検証限界は上記記録を参照。読み込み最適化の試作は本変更に含めない。ROM本体・音声dump・ステートはGitHubに保存しない。


## マップ操作の追加候補（2026-11-13）

本人指示に基づき、[L/Rによる未行動味方・Start+L/Rによる敵の巡回](docs/lr-unit-cycle.md)、[Bによる読み取り専用の移動範囲確認](docs/b-range-preview.md)、[敵攻撃確定時のY保持による一戦の演出OFF](docs/enemy-y-battle-skip.md)を追加した。既存Y順送りと自軍Y戦闘スキップは維持し、操作は適用状態を限定する。B確認はA/Bで閉じ、移動や行動消費はしない。既存機能と衝突する変更を採用しない方針で検証した。原作強制演出例外は維持する。

統合ビルダーは `tools/add_map_controls.py`。[統合検証と限界](docs/map-controls-integration.md)を参照。自然プレイの全章や実機を検証済みとはしていない。音声を変えた処理高速化の試作は含まない。


## 星のカプコーン成長率補正修正

`tools/fix_capricorn_growth.py` で配布済み v11 MapControls/EnemyY 統合版に最小修正を適用できる。所持品IDの上限判定を1byte修正し、既存のカプコーン補正表を有効化する。実ROMをbsnes CPUコアで修正前後各8,352ケース検証。起動から通常戦闘の5,982frameでは音PCM・画面・メモリが修正前後で完全一致。経験値・所持品fixtureを用いたゲーム内レベルアップとマップ復帰も確認。[原因・ビルド手順・検証範囲](docs/capricorn-growth-fix.md)を参照。


## Yによる一戦限定の演出切替（2026-11-14）

Y決定・敵攻撃確定時Y保持で、元設定がオフならリアル、リアル/ノーマルならオフに切り替える。Yなしは元設定のまま。保存設定と原作強制演出例外を維持する。`tools/toggle_y_battle_animation.py` をカプコーン修正版へ適用する。[実装・24条件の実ROM検証・音の比較と採用判断](docs/y-animation-toggle.md)。ユーザーによる音声比較確認後に採用。既存の髪色、L/R、B範囲確認、カプコーン補正を保持する。

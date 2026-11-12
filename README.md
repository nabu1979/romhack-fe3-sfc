# romhack-fe3-sfc

SFC『ファイアーエムブレム 紋章の謎』の原作のゲーム内容と戦闘グラフィックを尊重し、**選定したキャラクターと兵種の組み合わせに限り、戦闘シーンで見える髪の色だけを変更する**ROM改造プロジェクト。

原作の顔グラフィックにある髪色を基準に、戦闘ドット絵の陰影を維持したまま反映する。髪型、鎧・衣服、ドット絵の輪郭、戦闘アニメーション、ゲームシステムなどは変更しない。

対象候補には第1部・第2部の味方だけでなく、顔グラフィックのある敵将・NPCも含める。具体的な「キャラクター × 兵種」の採否は、候補一覧と比較画像を確認して個別に決定する。

- [要件仕様](docs/requirements.md)
- [Rev1解析記録](docs/rev1-analysis.md)
- [三姉妹ペガサスナイト試作・検証](docs/pegasus-prototype.md)
- [昇格・下馬の追加調査](docs/class-extension-research.md)
- [下馬版の独立試作](docs/dismounted-builder-experimental.md)
- [第1章から試せるTEST専用版](docs/start-test-roms.md)
- [三姉妹以外の未採用候補](docs/additional-candidates.md)
- [追加指定兵種の候補調査](docs/requested-class-candidates.md)
- [候補11名の原版palette選択と実行確認](docs/candidate-palette-selection.md)

**現在の状態:** パオラ・カチュア・エストを必須対象に確定。ペガサスナイト限定の髪色試作を実装し、静的34フレームの髪マスクと実エミュの三姉妹比較を確認。髪以外の描画を維持。下馬初版は雷剣のpalette競合で使用不可。改訂guarded-v2は、両者とも通常武器の戦闘に限定し、雷剣・魔法・ブレス・杖・未知の武器が関与する場合は下馬改修を原版へ戻す。限定fixture検証を実施し、通常戦闘開始時の1frame遅延を記録。昇格後は兜で髪が見えないため兜を変更しない。第2部や全行動条件の実動確認は未完了で、全対応版ではない。


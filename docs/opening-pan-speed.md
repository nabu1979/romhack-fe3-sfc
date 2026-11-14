# 章開始の見回し：A保持による加速

2026-11-14。配布前の単独検証。入力は現行v11/MapControls/YToggle/CapricornFix。

## 仕様と範囲

章開始時、マップ外周を自動で見回す処理だけ、Aを押している間はスクロールを2 pixels/frameから最大8 pixels/frameへ変更する。離せば2へ戻る。各16-pixel移動の残量を上限にするため、途中押下でも境界を飛び越さない。全体が正確に4倍になるわけではなく、方向切替や前後の処理時間は残る。

- Rev1 `$838AF1` の見回し専用ハンドラ（`$08D0=3`）内、file `$18AF8` の `JSL $83E064` だけをフック。
- コードはfile `$3F1600` から43 bytes。元のスクロール更新へtail jumpし、音更新・NMI・フレーム待ちを増減しない。
- 元のA/Pを保存、X/Y/DBR/DPに触れない。A heldは `$0125` のbit `$0080`、スクロールstepは `$08EA`、残量は `$08E8`。
- 自由マップ、出撃前マップ、イベントカメラ移動、戦闘速度には適用しない。見回し終了時は原作が通常スクロール速度を再設定する。
- 原作の見回し終了入力は維持する。

## 検証

`tools/add_opening_pan_speed.py` は入力SHA・フック命令・空き領域を検査する。単独出力SHA256は `f64e8164b1c12a05a9502925e3a7ae4b9e4081e903b26339afeedf934411dfaf`。

`tests/test_opening_pan_speed.py`：2 tests通過。生成命令を限定interpreterで72組（A on/off、残量0〜16の偶数、スクロール中/停止）実行しstep、stack、Aの保持を確認。これは実CPU総当たりではない。実ROM差分が指定hook・43-byteコード・checksumのみであること、二重適用拒否も確認。

bsnes pinned sourceと通常IPLで、第1部1章へ自然入力で進み、見回し開始位置0,0の同一stateから350 framesを比較。WRAM fixture変更なし。

|入力|見回しを抜けるframe|
|---|---:|
|変更前・Aなし|293|
|変更後・Aなし|293|
|変更後・A保持|89|
|変更後・途中で押下/解除/再押下|98|

未押下回帰では最終画面/WRAM/VRAM/CGRAMと350 framesのPCMがすべて一致。A保持も通常マップへ遷移し、座標0,0、scroll残量0、速度2へ復帰。実画面を目視した。別途、見回し途中（残量10）からの比較も通常47→保持14 frames、押下/解除25 framesで終了し、残量を跨いだ停止や暴走なし。

加速時は画面遷移時刻が変わるため、その後のPCM全一致はしない。全見回し試験では音声差の最初は保持155,565 stereo samples、途中切替163,678 samples。早送り中に音声エンジンを倍速にしていないことと、後続遷移の音声が同じ絶対時刻で鳴ることは別である。聴感評価・全章・実機検証は未実施。

再現用harnessは `research/opening-pan/pan_probe.cpp`（既存probeにframe CSV/PCM出力を追加）、機械可読結果は同ディレクトリの `runtime-results.json`。ROM/state/firmwareは含めない。

# 変身・竜石Y v2統合検証（2026-11-15）

**採用・保存済み。** 最新main `f88cfabe173b2a4a2c8bf6b3f484b9c15e08b49f` のREADMEの保存ROMと基準hash一致を確認。公開本文に変更していない。

- 基準: 杖保存版 `b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b`
- 統合SHA256: `d53e2760b7eb053841af3def7b133bdcb87112e35182bc3cb4d5f82783b38874`
- チェイニー専用 `fix_transform_y_animation.py` と竜石 `fix_dragonstone_y_animation_v2.py` の各差分を基準へ合成。checksum以外の変更領域が非重複であることをassert。
- 竜石v1(C00Dフック)は含めない。v2の入力表C022/XハンドラC0D2/helper3F2580と変身1967E/helper3F24C0のみ追加。踊りYは未対応。

## 統合再実行

`run.py` / `results.json`：変身6条件(各702frame)、火竜石6条件(各902frame)、踊りA3条件(各502frame)、竜石B/X/Y+B/Y+X、通常道具A/X/Yの7回帰(各302frame)、計22条件。各単独候補と統合ROMを照合し、最終WRAM/VRAM/CGRAM/画面/PCMすべて一致。変身・竜石途中スナップショットも一致。

`dragon-vs-staff-a.json`：竜石のA通常3モードは基準b757と最終WRAM/VRAM/CGRAM/画面/PCMすべて一致。

## 音の比較基準を区別

`dragon-vs-pre-staff-audio.json` は**杖修正前fe62d9e9版**との比較であり、b757との比較ではない。竜石Aのリアル/通常ではPCM差があり、APU/DSP値列と画面は一致。これはv2統合で増えた差ではなく、杖版b757の時点にある差。Y3条件とOFF+Aはfe62の期待モードAとPCMまで一致。

したがって「基準b757の通常Aを維持」「統合で新たな差がない」という限定結論にとどめる。原作全体と音が完全不変、聴感に差がない、実機で正常という主張はしない。

## 再現・限界

`build.py <StaffYFix ROM> <combined ROM> <build-report.json>`。`staff-to-transform-dragon-v2.ips` はこの正確なb757入力用。状態・ROM・firmwareはprivate管理しGitHubに含めない。実行スクリプトは各担当の明示WRAM fixture/stateを前提とする。自然加入や全章・全変身先・全竜石・実機/Androidを通し検証したものではない。

## 追加回帰完了

`staff_regression.py` / `staff-regression.json`：ライブ/リブローのオフ・リアル×A/Yで8条件(各1202frame)と攻撃Y1条件(702frame)を再実行。保存基準b757と最終WRAM/VRAM/CGRAM/画面/PCMすべて一致。計31条件の統合限定チェック。

## 最新決定: 不採用

2026-11-15、ユーザーが踊りと竜石を変更しないと決定したため、本統合候補は採用しない。チェイニー単独候補 `2c4eb5183348d805b221c6d5bc6364e6041343d75394db8e7786baae9b118f55` だけを保持。統合試験結果は研究履歴であり、公開候補の証拠として転用しない。repo/Drive保存なし。

## 後続の採用指示

2026-11-15 13:32 JST、本人の「いや、試作済みなら入れてね。音聞かせて」により、先行する竜石除外を撤回し、このv2統合を採用。踊りは変更しない。上の不採用記録は途中の判断であり、この指示が現在の優先決定。比較音声は本人へ送付済みだが、聴感の検証完了とは扱わない。

## 保存結果

本人が具体的な保存先と内容の確認に「保存してね」と承認。[Drive新名ROM](https://drive.google.com/file/d/1Zr2NC5glqeNLGqiEcG15RY6HJTnZY1v8/view)。4,194,304 bytes、再ダウンロード全byte一致とSHA256を確認。repoにはROMを含めない。

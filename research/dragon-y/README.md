# Dragonstone Y selector investigation (2026-11-15)

## Scope and result

The **dragonstone command's item-selection confirmation** did not accept Y. This is not an attack-confirmation test and is not evidence for all dragon types or enemy automatic transformations.

The supplied ROM was used with explicit WRAM fixtures. From the existing free-map state, slot 1 is changed to male manakete/name+portrait Bantu, with Firestone (actual item ID `$4F`, 10 uses). The roster slot/unit ID remains 1 so its inventory is read from the proper slot. This is not natural recruitment or an organic chapter state.

The original PanSpeed/PrepLR ROM (`fe62d9e9...`) and staff-fixed ROM (`b757db61...`) both show:
- OFF / REAL / NORMAL + A: transform to fire dragon; 10→9 uses; original setting bits preserved.
- OFF / REAL / NORMAL + Y: no confirmation, remains in the item selector; no transformation or use consumed.

The candidate `b4b5fe88ef9519c049d223a1cfb78ccee1f0ecec12b6b9feb525ba4aaf941028` fixes only this input entry.
- OFF + Y: real animation and correct transform effect.
- REAL / NORMAL + Y: map animation and correct transform effect.
- A retains the selected option.
- All six cases preserve stored option bits and return to map.

## Code

- PC `$C00D` originally sets the item-menu dispatch table pointer and enters `$81:D7F2`.
- The dispatch table's Y entry is a return/no-action path, explaining the observed non-confirmation.
- New helper PC `$3F2580` is scoped to command `$08D5=$0D` (dragonstone) and item selector `$0C14=1`.
- Native direction, X and B priorities are retained. The helper sets the existing transient Y marker only on the scoped Y-confirmation path.
- Native fallback restores entry P before executing the original setup; the Y branch reproduces original A-dispatch side effects (DP `$15=$C014`, Y=`$0008`, A=`$C024`, `$0C31=$C024`) before entering `$81:C024`.
- Display selection uses the existing staff/item option hook. The dragonstone effect, transformation timer, stats, sound functions and stored settings are not rewritten.

An early diagnostic hypothesis misidentified `$50` as Firestone. Actual ROM data and displayed item name show `$50` is Aum; this hypothesis was discarded. Firestone is `$4F` and follows the option-dependent display path, not Aum's forced-animation entry.

## Runtime and audio checks

All main cases ran 902 frames (2 button frames + 900 idle). Final candidate output was rebuilt byte-identically from `tools/fix_dragonstone_y_animation.py`.

- `runtime-results.json`: candidate six-case result.
- `original-results.json`: pre-staff-fix base six-case result.
- `staff-fixed-base-results.json`: staff-fixed base six-case result.
- `regression.json`: 302-frame B-cancel from stone selector, ordinary item A-use (Vulnerary 5→15 HP, 10→9 uses), and ordinary item Y-no-op. New versus staff-fixed base: final WRAM, VRAM, CGRAM, screen and PCM all byte-identical.
- `audio-comparison.json`: original corresponding-mode A versus candidate A/Y. APU and DSP address/value sequences match in all six comparisons. OFF rendering, including REAL/NORMAL+Y, is PCM-identical. REAL rendering (A as well as OFF+Y) has non-identical PCM despite matching APU/DSP sequences. Cause and audibility are unverified. No claim of bit-identical audio for REAL rendering or real-hardware verification.

All bsnes Fast options remain disabled. Audio logging observes register address/value order, not cycle timestamps. ROM, firmware, state, raw images, raw memory and audio files remain private. No public ROM or extra user test ROM is produced by this research record.

## Reproduction

Use existing `research/staff-y/game_probe.cpp` built against the pinned bsnes source, or the passive audio-observer build used by the staff work.
1. From `map.state`, replay existing `staff-y/fixtures/selectstaff.input` with `fixtures/bantu.pokes` to open the action menu.
2. Replay `fixtures/stone.input` to open Firestone selection.
3. Before confirmation, set bits 1/2 of all occupied slots' HasMoved/options bytes to 0, 2, or 4; preserve other bits. A=32, Y=64 in the harness.
4. Replay two button frames then 900 idle frames.

## Independent CPU review

`../staff-y/dragon-menu-cpu-probe.cpp` executes final candidate instruction bytes. 1,376,256 cases passed for M=X=16, E=0, DB=D=0. Coverage includes all button words across selected command/submenu/direction guards, all direction words, and all 16-bit marker values. It compares native fallback P, native-A-equivalent Y-path A/X/Y/P/SP and dispatcher scratch writes, marker unrelated bits and adjacent bytes, and write sets. The original review found two real candidate issues (carry perturbation on native fallback and skipped A-dispatch scratch writes); both were corrected before this final runtime matrix. This CPU test is not an audio or full-game verification.

## Follow-up: separating PCM timing contributions (local research)

A passive observer counted host audio output frames and stamped APU/DSP writes at that resolution. `audio-write-timing.json` compares pre-staff base (`old`), staff-fixed b757 base (`staff`), and initial dragonstone b4b5fe candidate (`new`, `newy`). This is output-sample-resolution timing, not CPU-cycle timing.

- `old → staff` REAL+A already changes PCM and DSP write timing: 4,200 of 76,772 DSP writes differ by ±1 or ±2 output samples; all values and order match.
- `staff → new` REAL+A adds timing differences: 4,738 DSP writes differ by ±1 or ±2 output samples. All 45,704 APU and 76,772 DSP address/value entries still match in order. APU zero clears include a 272-sample and 483-sample change; remaining differences are within ±3 samples.
- `new` REAL+A and `newy` OFF+Y are identical in PCM and timestamped APU/DSP streams. The observed difference is not exclusive to Y confirmation.

This isolates changes in scheduling/phase but does not establish inaudibility or bit-identical preservation of the original sound. An alternate Y-table-only entry candidate is being evaluated privately to remove the added cost from ordinary A paths; it is not the published candidate described above.

## Alternate v2 (local, awaiting integration)

`tools/fix_dragonstone_y_animation_v2.py` builds SHA256 `4f0596888ea05df86cc66f04abb9c89d4f5b8863b33d8949ae87e95af1f3f838` from the same b757 base. It leaves PC C00D and ordinary A dispatch untouched. The Y table pointer at C022 instead uses the existing X-handler entry C0D2, which jumps to a 69-byte helper at 3F2580. Y=$0E distinguishes the new Y branch from native X. The native X path restores the displaced SEP/LDA then continues at C0D7; rejected Y restores original no-op A/C31 values and returns through C013. Accepted Y sets the transient bit and reproduces A-dispatch state before C024. The original dispatcher retains button priority.

- `v2-results.json`: six 902-frame cases succeed.
- `v2-a-preservation.json`: A in all three modes has byte-identical final WRAM/VRAM/CGRAM/screen/PCM against staff-fixed b757. This removes the extra ordinary-A audio contribution introduced by v1.
- `v2-regression.json`: seven 302-frame controls (stone X, ordinary item X, stone Y+B, stone Y+X, B cancel, ordinary item A, ordinary item Y) are identical in the same five outputs against b757.
- `../staff-y/dragon-menu-v2-cpu-probe.cpp`: independent 606,208 CPU cases pass, checking all command/submenu bytes, all 16-bit Y and marker values, native X flags/submenu combinations, original dispatcher state, preserved bits, and write boundaries.
- OFF+Y REAL rendering still has PCM differences from b757 REAL+A. The candidate does not establish original-PCM identity or subjective inaudibility. The v2 result is an ordinary-path preservation improvement, not proof of all-audio equivalence.

No v2 ROM has been published by this research worker. Integration with the Xane change requires a rebuild from b757 and repeat verification; do not overlay v2 onto a ROM still containing the v1 C00D hook.

## 保存状態（後続更新）

最終採用はチェイニー専用＋竜石v2、踊りは無変更。基準b757との統合31条件検証後、本人の保存承認に基づき新名保存した。途中段階の「未公開」「除外」は履歴で、現在の採用内容はREADMEと統合記録を正本とする。

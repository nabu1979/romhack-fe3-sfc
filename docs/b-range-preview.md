# Map B movement-range preview (2026-11-13)

## Scope

In the free map-cursor state only, B over a unit displays the original movement-range overlay. It does not select a destination or consume the unit's action. A or B closes the overlay. Other input is ignored while this read-only overlay is open; the cursor stays at the original unit. B over an empty tile does nothing. Normal B cancellation in existing menus / movement selection is not patched.

The preview includes allied, enemy, and already-acted units. For an already-acted unit it shows its movement capability, not a claim that it may act again this turn. Uses the original terrain / occupancy calculator and its original movement cap of 12. No attack-range calculation is added.

## Implementation

`tools/add_b_range_preview.py` is a composable overlay on the expanded Rev1 ROM. It validates the original free-map A-dispatch bytes and map-state dispatcher bytes before modification, and rejects occupied extra-code space. Free-map Y, X, Select and LR dispatch remain earlier than the B hook.

- PC `$019FC5`: A/B free-map dispatch (8 bytes).
- PC `$019F33`: dispatch extension for preview states 8 and 9 (6 bytes).
- PC `$3F1800`: new code (size in build report).
- Existing map states 0–7 retain their original dispatch.
- State 8 draws the overlay; state 9 waits for A/B and follows the native cancellation cleanup.
- Calls the existing unit lookup / terrain calculation / range rendering routines; never calls the unit-record writeback routine.
- No audio-driver, combat, AI, persistent-option or unit-record patch.

## Verified locally

Headless pinned bsnes, 4 MiB v11 plus player-Y base, original Book 1 chapter 1 cursor state. Enemy-position and already-acted tests are explicit WRAM fixtures, not claims of organic playthrough.

- Allied Caeda, enemy thief, and acted Caeda display range and close back to free cursor.
- Main unit records `$7F4430..$7F4C2F` identical before / during / after each preview.
- Empty tile B stays in free-cursor state.
- D-pad then A while previewing closes without changing cursor or unit records.
- Ally and enemy range buffers `$7F3800..$7F3BFF` match their native selection-path calculation.
- Normal A, Y and idle: framebuffer, VRAM, CGRAM and full WRAM identical before/after patch for the tested 62-frame scripts.
- Normal X: framebuffer, VRAM and CGRAM identical; only five stale CPU-stack bytes differ, not unit/game data.
- Holding B for 180 frames does not immediately dismiss the overlay (state remains 9).
- Normal A, X, Y and idle: all 789,968 captured PCM bytes match for each tested 62-frame script.
- Five focused builder tests pass (declared modification boundary, bad hook bytes, occupied space, no unit writeback call).

No physical-console, all chapters / terrain / status effects, or exhaustive sound proof is claimed. Follow-up audio and integrated-patch results are recorded separately by the coordinating task.

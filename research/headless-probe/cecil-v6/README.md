# Cecil dismounted extension v6: runtime scope and limitations

## Inputs and reproducibility

`rom-hashes.json` identifies original, v5 Catria-excluded baseline, and v6 developer ROM. v6 SHA256: `87d6b3a0da2be8efe948d88491cc49b2ec923758943f8a38914d0084286d4463`.

Run `replay.py` from workspace root with the private ROMs, `fe3-probe/probe-oam`, manifests, `prebattle.state` (SHA256 `1b2b4501c3aca99e0e86999ddbb735ce28398cf29624d82b344b73bb7643eebb`), and SMP IPL present. `cases.json` and individual pokes describe every fixture. Run `compare.py fe3-probe/cecil-v6 --out comparison.json`. `replay_phase.py` collects separate original N-1 baselines; `compare_phase.py` compares those, preserving same-frame results separately.

These are artificial WRAM renderer fixtures loaded from an existing state, not natural campaign progression or freshly calculated combat. No additional chapter-start confirmation ROM was created. Binary inputs, generated ROMs, captured images and states remain private.

## Observed results

- Cecil right normal, critical-flag, death: each 1000 frames with 10-frame snapshots. Cecil left: 180 frames. Together 301 positive comparisons.
- Same absolute frames do **not** match except for recoloring: the new renderer loads one frame later. Same-frame comparisons remain in `comparison.json` and are not reported as passes.
- Comparing new frame N with original N-1, normal and critical have at most 128 changed pixels for all snapshots F20–F1000. Left F180 versus original F179 differs by 72 pixels. The initial F10 comparison crosses the screen-loading boundary and is excluded from a hair-only timing claim.
- Death similarly has at most 128 changed pixels F20–F870. At F880, F920 and F1000 the N-1 alignment no longer aligns the returned map; these have 2390, 1664 and 1820 changed pixels respectively. This is not evidence of map recoloring. Whole-transition timing equality is **not** claimed.
- Visual review of the critical sequence confirms actual `必殺の一撃!!!` at F310 and the later damage display. Death review confirms `セシルは たおれた` with Cecil absent at F600/F650, and later return to map. Successful emulator advancement through F1000 is not a proof of every possible battle sequence.
- Own Thunder Sword and opponent Thunder Sword fallback: 1000 frames each, all 200 same-frame images, VRAM, CGRAM and OAM exactly identical to original.
- Abel, Roshea, Luke and Rody male class05; mounted Cecil class03; excluded Catria classes06/09: each 180-frame snapshot exactly identical to original, in all four compared outputs. This proves these fixtures remained unchanged, **not** implementation of hair recoloring for the four men.
- Retained Palla06, Est09, Ogma12, Elice18/Fire and Wolf0B/bow: each 180-frame snapshot exactly identical to v5. Exact fixture bytes, including gender flags, are preserved; no broader naturally legal scenario is inferred.
- Thus 212 negative/retained snapshots are completely identical. No rangeOver/timeOver flag was reported at any videoFrame in any collected run.

## Interpretation

Cecil reuses the earlier female dismount split graphics and separate OBJ palette, so CGRAM and OAM intentionally change beyond a single original palette word. The source-level non-hair RGB proof is `docs/dismounted-cecil-extension-verification.json` (27 frames, 9180 non-hair pixels unchanged). This independent static proof and bounded phase-aligned runtime differences are distinct evidence; the runtime comparison does not itself classify each pixel semantically.

Left-side attacks, left-side critical/death, all physical weapons, every campaign encounter, and natural class-change/dismount UI progression remain unverified in this v6 pass. Thunder Sword fallback is complete original behavior in the tested scope, intentionally without Cecil recoloring.

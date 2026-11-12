# Adopted archer runtime fixtures

Reference: original supplied Rev1. Baseline state is the same regenerated prebattle state documented in ../recovery/. Name/class/gender/weapon WRAM changes are explicit in `.pokes`; no new initial-placement TEST ROM is created. These are artificial renderer fixtures, not natural recruitment, dismount, range legality or recalculated combat.

Targets: Castor/name0C class0B; Wolf/name14 class0E and dismounted class0B; Jeorge/name20 class0C. Weapon18 is displayed as iron bow. Warren/name65 class0B is an unselected negative control. Both sides are checked atF180. Castor-right and Wolf-mounted-left-death run1000F/10F; the other9 pairs compareF180. Total209 snapshot pairs across11 conditions. PPU flags are logged each videoFrame.

## Initial integrated build b9

SHA256 `b9e7fda5ddf7ae30fc2591de5bfb172193d1e92e1cd4b0276ccb38db8a30ce4a`; aggregate `comparison.json`.

- Wolf mounted and Jeorge, both sides: same-frame VRAM/OAM identical; differences only intended hair CGRAM entries, at most78 RGB pixels.
- Warren both sides: image, VRAM, OAM and CGRAM identical.
- Wolf mounted left death: death text and disappearance observed byF600; all100 samples maintain identical VRAM/OAM and only hair color differences, max78 pixels.
- Hunter LEFT Castor/Wolf: same-frame OAM identical, intended32-source-pixel GFX remapping and hair colors; visible74-pixel head difference atF180, no leg-color difference.
- Hunter RIGHT is **not a same-frame pass**: Castor1000F max214362 RGB differences and14 OAM-differing samples; Wolf-dismounted F180 has8280 RGB differences. PPU range/time overflow remains0/0 throughout original and patched runs. The UI/background difference is not counted as hair-only.
- Bounded phase experiment: original CastorF180 versus patchedF175..185. Only patchedF181 reduces the difference to74 head pixels with identical OAM. This demonstrates a one-frame lag at that checkpoint, **not a global phase-corrected validation**. See `phase-review.json`.

## Event interpretation

The Castor1000F fixture was intended to exercise normal bow attack, but reviewed frames show the precomputed enemy counterattack without a visually confirmed arrow-release event. Therefore it is a long rendering/counterattack observation, **not proof that the bow's normal attack animation was exercised**. Wolf's lethal-result fixture does visibly produce death text and sprite disappearance. Do not infer event coverage from filenames or successful process exit.

Private figures under `fe3-probe/archer-runtime/`: `archer-before-after-F180.png`, `archer-events.png`, `castor-attack-attempt.png`, and the phase-review dumps. Images and state files are not committed.

Natural campaign play, actual hardware, all bow weapons/actions, and natural dismount remain unverified.

## Original-token v4 confirmation

v4 SHA256 `6f7922da0b0acde01fb68e8d7081861917443261b37a8e3d3b90fcdc2a6f9c62` preserves the original Hunter codec command lengths/references. `comparison-v4.json` records seven conditions /106 same-frame pairs: Castor-right1000F and Castor-left, Wolf-dismounted both sides, Wolf-mounted-right, Jeorge-right, Warren-right atF180. All OAM snapshots match; intended hair colors are the only CGRAM changes, maximum74 Hunter /78 mounted-or-Sniper pixels, Warren zero. All videoFrame overflow flags are zero. Hunter VRAM differs only by the reviewed32 source hair pixels, as recorded in `hunter-vram-proof-v4.json`. Thus the prior right-Hunter one-frame phase discrepancy is not present in these v4 measurements.

## Actual ranged attack

The initial near-range fixture could not establish bow firing. Source analysis in [the range-fixture review](../../../docs/archer-range-fixture-review.md) identified `$078F` bit02 as ranged-distance metadata. `castor-right-ranged.pokes` sets078F=02. Actual captured F210–270 show the bow drawn, an arrow released, and a hit; F300 displays damage. This is still an artificial renderer fixture with inherited results, not recalculated legal combat.

The interrupted v4 patched run stopped atF488 and was not counted as complete. Its partial dumps were retained. Only that patched run was repeated under `patched-completed`; the completed original1000F run was reused. `ranged-v4.json` records100 same-frame pairs, max74 changed head pixels, only CGRAM132/137/138, OAM identical and no overflow. VRAM differences are the reviewed Hunter hair remapping. `compare_ranged_v4.py` documents the separate completed prefix. No duplicate original run or extra TEST ROM was generated.

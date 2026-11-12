# Adopted-candidate runtime tests

Uses the regenerated baseline in ../recovery/ with original Rev1 ROM. This is a test-only WRAM fixture based on Caeda/thief, not naturally recruited Ogma or a recalculated legal battle. No new TEST-start ROM is generated.

## Original mercenary palette3 risk

Ogma/name0D, class11, gender0, iron sword00. Normal/critical/death variants ran 1000 frames each, snapshot interval10. Critical/death pokes alter the precomputed outcome queue; this checks rendering only, not combat calculations.

Original death snapshots show palette0 changes at F370/F380/F390 and restoration at F400; right relative palette3 (CGRAM176..191) remains unchanged throughout. This supports the static finding that the current death fade does not cover palette3. Moving hair there without extending effect/fade coverage would not preserve original rendering behavior. No such modification is approved by this measurement.

original-pal3-timeline.json records changed snapshots for right palette0/right palette3/left palette3. These are snapshots, not a CGRAM write trace: short-lived writes between sample frames can be missed. Unchanging samples do not prove unused palette space. Normal and critical samples also do not establish safety for all weapons/events.

## Elice integrated normal-ROM verification

Tested ROM SHA256 `0e7268e40aeba46a69f2c61a2658269944af7243aecf1be90277d888ef6ef16b`. Original and patched runs start from the SAME regenerated prebattle state and identical pokes/input. Comparisons are SAME absolute frame, no phase adjustment.

- Elice left, Heal40: 1000 frames / 10-frame snapshots. Maximum76 changed pixels; every VRAM snapshot identical. CGRAM differences exclusively index202 (left relative color10).
- Elice right, Heal40: 180-frame snapshot;76 changed pixels, identical VRAM, only CGRAM138 differs.
- Non-target Maria left, Heal40: 180-frame screenshot/VRAM/CGRAM all identical.
- Elice LEFT death fixture: first precomputed hit flags0C, damageF0, left HP01. 1000 frames /10-frame snapshots; observed damage16, death text atF600 and sprite absent byF650. Maximum76 changed pixels; every VRAM snapshot identical; only CGRAM202 differs. Death fade/disappearance retains rendering progression; no new stranded hair/sprite was seen.
- The file named `elice-death.pokes` is a FAILED attempt to trigger right-side death with the prior outcome recipe and staff40. It instead runs a staff-use scene and returns to map. Kept for provenance, NOT counted as death coverage. Its1000F comparison has identical VRAM and only CGRAM138 differences (max88 pixels). No claim that this artificial attacker/target combination is naturally legal.

All measured differences are the intended hair palette entry with the same graphics data; static hair-only pixel proof is supplied separately by the Elice 12-frame verifier. Snapshot comparisons alone do not prove every intervening frame or all combat situations. Real campaign recruitment and actual hardware are not tested here.

Private figure `fe3-probe/adopted-runtime/elice-before-after-F180.png` shows original/patched and highlighted RGB difference atF180. Private `elice-left-death-end.png` shows death text and disappearance. No screenshots are committed.

## Existing sisters regression after Elice integration

Rebuilt the existing normal guarded-v2 ROM using its normal builder (no early-placement TEST ROM). Output hash exactly reproduced `18cdb1256739a57fd8213932402a2e0857d20660a67dc0636db91df23fd12dbd`. Compared that baseline to integrated Elice+sisters using the same regenerated state:

- Right Palla/Catria/Est, mounted09 and dismounted06: six180-frame pairs; screenshots, VRAM and CGRAM identical.
- Right Palla dismounted06 with thunder sword09: 1000frames/10-frame snapshots,100pairs; screenshots, VRAM and CGRAM identical. This checks preservation of existing magic fallback rather than claiming personalized hair during magic.

All106 compared pairs were identical in these three outputs. This is bounded runtime regression, not every-frame/all-events proof. Results: sisters-regression.json; fixture inputs included.

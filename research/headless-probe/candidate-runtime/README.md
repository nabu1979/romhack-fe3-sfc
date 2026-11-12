# Original-ROM candidate runtime palette check

2026-11-12, source-only report. No new ROM was generated or altered. Exact original Rev1 SHA256 is in results.json. Core/config/IPL requirements are inherited from ../README.md. All screenshots, ROM, VRAM/CGRAM/WRAM dumps and states stay private.

## Method and result

Starting from the existing original gameplay-derived prebattle.state, apply the listed WRAM substitutions for name/class/gender/weapon, then run 180 frames without input. This is an artificial rendering fixture, NOT each character's natural recruitment or an ordinary legal battle simulation. Base stats/outcome queue remain from Caeda versus the thief and are not recalculated or validated here.

Eight sword-class candidates were placed on the right, gender0, iron sword00. Ogma/Navarre/Caesar/Radd selected runtime class11, Astram/Samson class12, Rickard class13. Julian input class13 automatically selected battle class31. For all eight, CGRAM128..143 exactly matched the original class standard palette's first half (relative palette0).

Lena/Maria/Elice were placed on the LEFT, class16, gender1, Heal staff40. Their CGRAM192..207 exactly matched class16 standard palette's second half (relative palette0). All three display red hair in this fixture, including Elice. This does not assert staff attacks or counterattacks are legal: only the initial defender rendering/palette is evaluated. The fixture outcome queue is not a real staff-user combat calculation.

No character-specific palette0 override was observed for these 11 names under these conditions. This does not exhaust other sides, event types, promotions, weapons or full animations. A match to multiple palette table entries (palette table indices $16 and $1B second halves) is byte equality, not proof of selecting another class. Runtime WRAM1013 stays16.

The initial discarded exploratory sister trials wrongly placed a sword on the right-side sister. Those private files are retained for provenance but excluded from results and published fixtures. Only left-staff sister results support this report.

## Reproduction

Use original prebattle state created by ../reproduce.py (no state included). Each published .pokes file is a separate run; never chain modified states between candidates:

```
probe-fixture ORIGINAL.sfc ../manifest.bml PRIVATE_PREFIX 180.input ORIGINAL-prebattle.state EXTERNAL-IPL.bin name-32-left-staff.pokes
```

For right cases read CGRAM bytes256..287; left cases384..415. Read runtime class from WRAM1012/right or1013/left. Compare the relevant 32 bytes against the original palette table at PC0A87DE, pointer indexed by runtime class. Convert LoROM pointer to PC; right uses palette offset0, left offset128. This tests 16 palette0 colors, not the full CGRAM or weapon/effect palettes. See analyze.py for exact comparison and hashes. Private overview: fe3-probe/candidate-runtime/contact.png.

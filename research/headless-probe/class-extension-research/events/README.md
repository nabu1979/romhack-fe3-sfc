# Additional original-ROM class06 render fixtures

These continue the previously documented private prebattle state. All1000F,no input,sample every10F. Each file lists ALL test-only WRAM changes, not organic game combat. Stats stay Caeda-derived; explicitly edited event results are not combat-balance validation.

## Event interpretation

Reference disassembly minirop/fe3 bank006 (different ROM revision; label offsets are NOT patch addresses) describes $07B7/$07B9/$07BB as sequential attack flags and $07B8/$07BA/$07BC as signed HP deltas. Renderer dispatcher copies these to $101A/B. In L86A9AA/AD32 bit02 selects critical animation and critical text; bit10 chooses attacker side; bit08 terminates the sequence. These semantics were verified by resulting imagery below, not source labels alone.

- Critical: normal fixture plus07b7=06 (was04). Original-9 damage remains intentional. F300 screenshot visibly says 必殺の一撃!!!. Tests the critical rendering path without claiming correct computed critical damage.
- Own death: enemy counterattack flags07b9=1c, damage07ba=f0(-16), aggregate deltas07a2=f0 and07a3=f7, right-death flag078f=01,left-death0790=00,EXP0798=00. F600 shows パオラは たおれた and right sprite removed. This changes precomputed combat result deliberately. No natural battle or save-file effect asserted.
- Thunder sword: weapon075f=09 (ITEM_THUNDER_SWORD); original renderer has dedicated weapon09 branch. F230–250 shows lightning above raised sword and screen flash; F310–350 lightning strikes enemy with screen flash. Thus this is actual magic animation, not merely a weapon-name label. Original precomputed damage is retained, not recomputed as magic damage.

## Empty-tile observations

Critical and thunder: all16 investigated tiles stay zero in96 samples F50..1000. Death: zero in72 samples F50..760 including own death; F770..1000 is black transition/map reload with nonzero replaced VRAM, not reuse while the class06 sprite is active. F10..40 contains prebattle map data in all runs. The JSON files preserve all samples including excluded transition ranges.

Limits:10F sampling, emulator only; not all-frame/all-action safety. Does not test every critical pattern, magic sword distance, left-side variant, other terrain/weather/lighting, or full campaign.

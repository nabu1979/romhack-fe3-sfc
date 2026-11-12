# Male Social Knight dismount hair revision

## Source and corrected identification

Japanese Rev1 source SHA256 `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18`.

The earlier class05 review inspected indices1/2/3, which are blue armour shades. The user identified the red head region as hair. The actual red hair uses indices8/9 (and72/73 in the other palette half). A fresh render inspected every occurrence in animations12/13, 25 stored frames: 358 visible hair pixels, no body/equipment occurrence. Consequently the earlier “no safe exposed-hair mask” limitation is withdrawn for this exact red region. Palette-only replacement suffices; graphics/OAM/animation bytes stay original.

## Added scope

`tools/add_social_dismount_hair.py` consumes the v6-compatible integrated build. It selects palettes86–89 for class05 and name04/16/62/63 (Abel/Roshea/Luke/Rody), only with mounted-origin03 (Social Knight). Each main shade is sampled at portrait pixel20,8; contrast between the two original hair shades and palette halves follows the original luminance ratios. This is a colour proposal based on the portrait, not a claim that both battle shades are literal portrait entries.

The top palette hook reads the nested outer JSR return (`E501` right, `E5D4` left) before consulting the matching mounted-origin byte078D/078E. Unknown callers fail closed. The underlying palette function atE6A4 callsE6C3, so after saving A the outer return is at5,S, not3,S.

## Exclusions and existing female dispatch

Paladin normalizer maps logical05 plus mounted-origin04 to drawing2D. The new male hook only changes05/origin03. Neither riding nor dismounted Paladin art is modified.

Female06 Palla/Est is permitted only with mounted-origin09 (Pegasus); Cecil only with03. Dragon-origin0A, Paladin04 and unknown origin use original palette/graphics/animation rather than leaking a Pegasus-derived recolour into held classes. This adds the same exclusion to both pointer hooks. Catria continues to the existing exclusion layer unchanged. Other characters/classes delegate without expansion.

## Validation level

- Source-dispatch tests: 7,168 palette combinations and4,096 pointer combinations, including both sides and all256 mounted-origin values.
- Static comparison:25 frames × both palette halves × four proposed palettes;44,632 nonhair checks,2,864 hair checks, zero nonhair colour differences.
- Build checks constrain changes to new code/table/palette space, hook destinations/table operands and checksum. Existing palette pointers and payloads are preserved when relocating the table.
- These checks are **not emulator validation**. Natural dismount, critical/death, magic, loading behaviour and unknown call paths still require runtime regression. No new test/chapter-start ROM or distribution artifact was created by this step.

## Limited runtime verification of integrated v8

The completed integrated ROM SHA256 `6ffdec49703b528fa1d9c7c2caf7ceec55db939620e0142860add5cd9fdc4dbb` was exercised with bsnes headless, 4 MiB manifest, at 180 frames from the existing prebattle state with explicit unit/class/mounted-origin fixtures.

- All four men, both battle sides: correct class05 rendering;74 changed screen pixels confined to the head. Right bounding box(365,140)–(376,150), left(135,140)–(146,150), at512×480 output.
- Abel Paladin mounted04 with a valid lance and dismounted logical05/origin04→drawing2D: original screenshot and CGRAM exact.
- Palla/Est Dragon-origin0A dismount, Cecil Paladin-origin04 dismount, Catria Pegasus-origin09 dismount: original screenshot and CGRAM exact.
- Palla Pegasus-origin09 dismount: screenshot exactly matches prior v6 at the same timestamp. Original comparison retains the previously documented loading timing difference and is not claimed zero-diff.

[Machine-readable results](social-dismount-runtime-verification.json). These are limited memory fixtures, not naturally progressed campaign or full action regressions. The first harness pass accidentally used the 3 MiB manifest for the expanded build, producing a black screen; all reported results above are the corrected4 MiB rerun, not that invalid pass.

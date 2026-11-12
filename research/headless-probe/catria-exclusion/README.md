# Catria exclusion v5 runtime verification

Normal-layout v5 SHA256 `a635953bf411633eb6ba157d30b878b5e154f1010ae6a11d1bb99aa55fc0bac1`. No new chapter-start TEST ROM. Reference for Catria is supplied original Rev1; reference for retained characters is the earlier integrated b9 ROM. Exact hashes and artificial WRAM fixtures are included. The same regenerated prebattle state, core, manifest and IPL from ../recovery are used.

## Completed comparison

All 209 sampled pairs have **identical screenshots, VRAM, CGRAM and OAM at the same absolute frame**. All per-videoFrame range/time overflow flags are zero.

- Catria name1C: classes09/06, left/right, F180 (4 pairs).
- Catria class06 right physical and Thunder Sword: each1000F /10F snapshots (200 pairs).
- Palla, Est, Ogma, Navarre and Elice retained representatives: eachF180 versus earlier integrated b9 (5 pairs).

The exclusion therefore restores original rendering in these measured Catria conditions without changing the retained representatives. This is not proof of all gameplay states, natural dismount or all event combinations. Old Catria-bearing ROMs remain historical versions; v5 exclusion does not overwrite them. Unused old Catria palette data remains in the expanded ROM but is unreachable through the tested exclusion selectors.

`replay.py --new-rom <path>` is run from the workspace containing `fe3-probe` and `fe3-work`. `compare.py <private-output> --out comparison.json` summarizes the dumps. Only scripts, fixtures and reports are stored in the repository; ROMs, state, IPL and images are private.

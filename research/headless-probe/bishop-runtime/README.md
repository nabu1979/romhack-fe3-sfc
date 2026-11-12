# Elice / Bishop18 runtime verification

ROM: `adopted-expanded-compressed-v3.sfc`, SHA256 `9da05841e94c1966ec868df47efb85ab1990b1e6130cf7eec18f14492898f3b6`.
Reference: original supplied Rev1 SHA256 `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18`.
Both runs use the same regenerated `prebattle.state` described in ../recovery/. Current `probe-oam` only observes OAM/PPU flags; core rendering is not changed. No extra chapter-start TEST ROM is generated.

## Method and limits

Name32 / source class18 / gender01, weapon40=Heal or2D=Fire. These are WRAM renderer fixtures based on the existing Caeda/thief battle state, not natural Elice promotion or legal recalculated battle results. `.pokes` files explicitly preserve the fixture provenance. Compare the SAME absolute frame, no phase correction. Each of six pairs runs1000frames, snapshots every10frames. `compare.py` reads private dumps and writes source-only aggregate `comparison.json`.

## Results

All600 snapshot pairs have identical VRAM and OAM. In five Elice conditions, CGRAM differs only at right138 or left202, i.e. main hair color10. Maximum76 RGB pixels differ. Non-target Maria/name1D class18 remains pixel/VRAM/OAM/CGRAM identical. Every logged per-videoFrame PPU range/time overflow pair is0/0 in original and patched runs.

Actual visible events were checked, not inferred from filenames:
- **Right Heal:** spell-use text and healing effect, recipient recovery text, then return to map. Both versions progress identically. The original right-hand character has been replaced only as a fixture, so healing the former opponent is not claimed as ordinary gameplay.
- **Right Fire:** F210–260 casting text, arm pose, fireball emergence and travel; damage and counterattack occur afterward. Main blue hair is maintained.
- **Left Fire:** counterattack casting and fireball observed around F600; same progression as original.
- **Left death:** artificial lethal-result queue produces death text atF600, sprite absent byF650. Both versions preserve fade/disappearance progression, no stranded hair.
- **Left Heal / non-target Maria left Heal:** valid for left-side appearance and negative-control comparison only. The artificial counterattack remains at the raised-arm/“counterattack” scene throughF1000 in BOTH original and patched ROMs. **Do not count this as successful left healing or a complete normal battle.** It is an invalid/unsupported fixture combination, not a new patch regression.

The measurement is sampled, not proof of every intervening RGB pixel. PPU flag logging is per videoFrame; it does not replace a scanline trace. Actual hardware, naturally recruited/promoted characters and campaign saves are not tested.

## Superseded build kept separate

The earlier `f74a9aa7d7f4d7281a2f80b3c7dac03431a44a023ad6aac3aa423a3fe2d3d67d` build completed right-Heal1000F before the parent requested the latest build. Its aggregate is `superseded-f74a-right-staff.json`; a partially started old left-Heal original run was not counted. The design author directly verified the Bishop code/palette range PC370000..3710FF unchanged between builds, but the latest right-Heal was nevertheless rerun. No old patched result is mixed into `comparison.json`.

Private figures (not committed): `fe3-probe/bishop-runtime/elice-bishop-before-after-F180.png`, `right-magic-action.png`, `left-actions.png`, `left-staff.png`.

```sh
python reproduce.py --probe-dir /path/to/fe3-probe --original /path/to/original.sfc --patched /path/to/9da05841.sfc --out /private/bishop-runtime
python compare.py /private/bishop-runtime --out comparison.json
```

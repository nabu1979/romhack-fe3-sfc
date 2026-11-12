# Class06 experimental runtime validation: BLOCKED

2026-11-12. This experimental class06 palette1 clone/remap is **not acceptable for release**: Thunder Sword overwrites that palette bank, corrupting the recolored head/upper-body object's appearance. Ordinary/critical/death successes must not obscure this failure.

## Explicit timing

Same absolute-frame comparison initially showed broad background/menu differences. Detailed every-frame original captures proved the normal experimental battle load delays rendering by exactly1 video frame at sampled F100/150/180/200: experimentalFn matches originalF(n-1) except92 head-area pixels. The literal-packed replacement graphics/animations may explain the different decompression cost, but the measured1F delay is fact and the cause remains a hypothesis.

Snapshot interval10/offset1 obtains originalF9,19,...999; interval10/offset0 obtains experimentalF10,20,...1000. Do not apply this shift to pre-load map frames. Death returns to map with absolute timing resynchronized: corrected-phase comparison has map animation differences at880/920/1000, while same-absolute-frame comparisons at all three are pixel-identical. Timing adjustment applies only to the demonstrated battle interval.

## Positive results and limits

- Normal and critical:96 paired battle samples experimentalF50..1000,0–128 pixel differences, localized to right head region.
- Own death:72 paired samples experimentalF50..760,0–128 head-localized differences before sprite disappearance.
- Static cases: Palla92,Catria90,Est92 changed pixels at original179 vs experimental180; left female Palla92 pixels at the left head.
- Non-target dismounted Caeda: same absolute180F framebuffer unchanged, no1F delay.
- Existing mounted Palla prototype vs new combined experimental: same absolute180F framebuffer unchanged.

Runtime bounding boxes and visual inspection are NOT a mathematically exact hair mask. Strict zero nonhair-RGB change is supported only by the separate static27-frame verifier, not claimed from these runtime comparisons. Screen flash/color math complicates direct palette-to-RGB mapping.

## Thunder Sword failure

Actual original-ROM thunder animation was confirmed, not merely item-name replacement. In experimentalF150 the head becomes purple and parts of the head/upper-body OAM region go dark. CGRAM144–159 in BOTH original and experimental thunder fixture equals the spell palette:

`3800 5c06 6408 74ab 7d6d 7e0f 6f14 7f9f 63ff 0000 0000 0000 0000 0000 0000 0000`

Normal experimental uses clone bank there:

`3800 1768 2bed 7eaf 2d8e 3219 4edf 7fff 206a 7dbf 001f 5508 0000 24e6 2d8e 3ff1`

The magic renderer overwrites relative object palette1. Blank tiles remaining zero was insufficient evidence for palette-bank availability. The experimental's relocated head objects then consume spell colors. The thunder1F-phase-comparison JSON is retained as a failed comparison; no successful phase alignment or nonhair preservation is claimed for that case.

## Reproduce and provenance

run_series.py uses the documented prebattle state and full explicit fixture files in ../events. Rebuild probe.cpp with snapshot phase-offset support. Supply original ROM, experimental ROM, IPL and private state externally. No ROM/state/firmware/screenshots are included in these source-only files. Each condition changes renderer inputs/precomputed attack flags deliberately and retains base Caeda stats; it does not validate battle calculations or natural campaign reachability. Scripts were syntax-checked; constituent commands were executed separately in this run.

## Spell loader explanation

Reference bank006 L86E4E8(right)/L86E5C0(left) dispatches weapon075f/0760 through L8690B9. Categories09/2d/40 select L86E68D, which loads0x60 palette bytes. Item09 is translated to4f before indexing pointer table9589f0. DMA descriptors L86E731(right)/L86E75B(left) target CGRAM90/d0 respectively, occupying relative palettes1–3. This explains observed palette1 corruption. Reference labels are for another revision and must be ROM-byte-verified before any hook; this analysis is not an implementation.

Safe fallback must consistently avoid the class06 remap in palette, graphics and animation hooks for affected weapons on the correct side. Changing only palette selection would leave index15/palette1 head remaps active. A physical-weapon allowlist is safer than treating all non09 items as proven safe; other magic categories exist.

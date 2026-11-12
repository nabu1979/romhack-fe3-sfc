# Guarded-v2 runtime validation

Separate from unsafe palette1 experimental-v1; old failure records remain unchanged.

## Intended guard

The implementation permits the dismounted clone/remap only when BOTH raw weapon IDs075f/0760 are in00..28 and neither is09(Thunder Sword). Otherwise palette, graphics and animation selectors all use original behavior for dismounted characters. Thus magic-weapon battles preserve original blue hair instead of promising unsupported recoloring. Mounted behavior is retained. Unit verification of all65536 raw weapon pairs is documented by the builder owner separately.

## Runtime comparison method

- Right Thunder Sword: documented rightPalla/dismounted/thunder fixture,1000 frames sampled every10. Compare original and v2 at the SAME absolute frame, no timing adjustment.
- Left Thunder Sword: leftPalla female(class06,weapon09,gender1), right originalCaeda. Original/v2 paired1000frames,10F samples.
- Opponent-only Thunder Sword: rightPalla class06 physical sword; opponent weapon09. Tests the conservative BOTH-side guard. Original/v2 paired1000frames,10F samples.
- Normal/critical/own-death:600frames sampled every10. Compare v2 directly against previously tested v1 successful case at identical absolute frame. The prior original-v1 battle1F timing shift remains, not hidden or reclassified as zero cost.
- Non-target dismountedCaeda: original/v2 same180F.
- MountedPalla: prior mounted prototype/v2 same180F.

`compare_identical.py` checks every sampled framebuffer pixel and every VRAM/CGRAM byte. These comparisons prove equivalence for the recorded snapshots, not unobserved frames or all game conditions. Exact hair/nonhair masking is not claimed by this script; previous static27frame verifier remains separate.

All inputs are test-only renderer fixtures with Caeda-derived stats/precomputed results. Own-death and critical modify event flags explicitly as documented in ../events. They are not natural campaign playback or balance tests. Source ROM, IPL and states must be supplied privately. No game assets or executable are included here.

See individual JSON comparisons and summary.json for final pass/fail status. Full fallback equality does NOT mean the target's requested custom hair color is active in magic battles: it deliberately is not.

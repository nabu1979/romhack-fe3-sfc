# Mercenary/Hero expanded compressed-v3 runtime

## ROMs and shared baseline

Reference: Elice+sisters normal ROM `0e7268e40aeba46a69f2c61a2658269944af7243aecf1be90277d888ef6ef16b`.
Tested expanded compressed-v3: `9da05841e94c1966ec868df47efb85ab1990b1e6130cf7eec18f14492898f3b6`.
Final wrapper checked separately: `b9e7fda5ddf7ae30fc2591de5bfb172193d1e92e1cd4b0276ccb38db8a30ce4a`.

All runs share regenerated prebattle state `1b2b4501c3aca99e0e86999ddbb735ce28398cf29624d82b344b73bb7643eebb`, the pinned core/config/external IPL in ../recovery. Test-only WRAM substitutions, inherited Caeda/thief stats and outcome queue. These are NOT natural recruitment or combat-calculation tests. No early-placement TEST ROM was generated.

## Coverage and measured results

- Ogma, classes11 and12, both sides, normal/critical-flag/death: twelve1000-frame cases,10-frame snapshots. Each videoFrame also reads the core's rangeOver/timeOver flags; no overflow flagged in either ROM across these cases.
- First right attack with flag06 shows actual `必殺の一撃!!!` at F260/F270 (mercenary representative). The initial left critical16 recipe retained damage00 and displayed a blocked attack, so it is NOT claimed as a visible critical-hit test. A separate left Hero critical-hit recipe adds damageF7; F550/F570 visibly show `必殺の一撃!!!`. This extra1000-frame case passed aligned comparison (max60 changed pixels afterF50, no overflow). Static source analysis independently explains zero damage bypassing critical text.
- Death text was observed for Ogma on both sides/classes. Mercenary disappearance and Hero death pose/fade are retained relative to baseline; do not assume every class uses identical disappearance behavior.
- Right mercenary has no observed loading phase shift. Left mercenary and either-side Hero load one video frame later in these fixtures. Same-frame results are preserved in comparison.json, not silently discarded. Separate phasebase runs compare patchedFn to baselineF(n-1). In F50..700 every representative case has at most60 changed screen pixels (right mercenary52), localized to the character head. Strict hair-only/nonhair preservation comes from separate static frame/mask proofs, not an unimplemented live per-pixel semantic mask.
- Initial F10 transition still differs under phase-aligned comparison. In right-Hero death, returning to the map resets alignment: phase comparison differs atF850/F930, while same-frame comparison there is exactly equal. FromF830..1000 same-frame outputs are identical; the F820 transition remains a timing difference. This is not zero-delay behavior.
- Both raw-weapon magic-fallback directions, classes11/12: four1000-frame cases, all100 sampled frames have exactly identical screenshots. Overflow0. These test existing fallback, not custom hair during magic.
- Navarre classes11/12 both sides, Caesar/Radd class11 both sides, Samson class12 both sides:180-frame scope checks, aligned where required. These are not all-person all-event matrices. Their individual color correctness is separately covered by static proof.
- Negative scope: Caesar/Radd class12, Caeda class11 and retained Palla/Catria/Est/Elice representatives are screenshot-identical at180F.
- Both Hero actors targeted (Ogma right/Navarre left):1000frames, no range/time overflow at any videoFrame. This double-target fixture loads four frames later; patchedF180 matches baselineF176 apart from120 changed head pixels. Full double-target RGB phase-series was not collected. Do NOT claim zero-delay or fully exhaustive double-target effect coverage.
- Final wrapper: four representative180F cases (right mercenary, right Hero, left Hero, both Heroes) exactly match expanded-v3 screenshot/VRAM/CGRAM/OAM. This verifies preservation at those points, not all newly added bow/Bishop cases, which have separate validation owners.

## Earlier failures and incomplete runs

Initial split-v1 malformed runtime OAM and was stopped; preserved separately in ../mercenary-split-runtime. Packed-v2 fixed parsing but had loading delay. Its larger matrix was stopped after selecting compressed-v3; partial v2 results are private and are NOT treated as completed coverage. Initial longer Navarre runs were also reduced to scope checks to avoid redundant same-graphics work; partial files remain private, outside this report's declared coverage.

## Reproduction and artifacts

cases.json contains exact fixtures and frame counts. Use replay.py with supplied ROMs, probe-oam, manifest4, baseline state and IPL. Phase baselines are independent runs, not chained from modified states. Use compare_same.py / compare_phase.py for global image differences. Logs preserve per-videoFrame PPU flags; snapshots include OAM, WRAM, VRAM and CGRAM. No live PPU write tracer was installed, and10-frame snapshots cannot exclude transient differences between captures.

All ROM, state, firmware, screenshots and binaries remain private. Source-only JSON/input/code is stored here. Private images: fe3-probe/expanded-v3/critical-short-text.png, left-critical-hit-text.png, death-contact.png; initial failure comparison under fe3-probe/split-runtime/.

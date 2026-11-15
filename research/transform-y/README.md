# Transformation / dance Y animation investigation (2026-11-15)

**Selected candidate: transformation-only, dance unchanged.** See `../../docs/transform-y-animation.md`. The common-helper design below is rejected because it changed dance A PCM.

Base: StaffYFix ROM SHA256 `b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b`.
Rejected common candidate SHA256: `b0f02ab87ec831135aac8c575b5a5c100f1a19a17a7c67bfa163b4ca0176ea92`.

## Confirmed cause and patch

Transformation and dance share the 8-bit animation-setting read at actual Rev1 PC `0x19682`. Original bytes `AF 12 44 7F` read option bits directly, without the transient Y marker. Target selection already accepts A/Y through PC `0x1A461`. In the base, all three option modes give the same transformation image/audio for A and Y.

Candidate replaces only that setting read with JSL `FE:A4C0`, a 26-byte read-only helper. With marker bit `$1006 & $80`, OFF -> REAL and other modes -> OFF; without it, the option value is returned unchanged. Saved settings, target data copying, transformation duration calculation, dance effect, audio routines, and the original rendering branches are not edited. SNES checksum updated.

The actual 65816 core tested all 256 option bytes × 256 marker bytes × 2 carry states: 131,072 cases. Return A, high accumulator byte, X/Y/SP, carry/M/N/Z and no writes passed. Call context is native 8-bit A, DB=00 as the original path. This is not an arbitrary-register entry-point claim.

## Runtime scope

Pinned bsnes and original bootstrap described in `../staff-y/README.md`. Explicit fixture from free-map state replaces slot 1 with Xane/freelancer (`xane.pokes`) or dancer (`dancer.pokes`). The dancer fixture marks adjacent Marth acted. These are not organically reached recruited-character scenarios. After entering the action menu with staff-y/selectstaff.input, `select.input` chooses transformation/dance and enters the adjacent Marth target list. All option bytes are set before final A/Y, preserving other bits. Same target state is used in base/candidate comparisons.

Transformation: 6 base + 6 candidate runs, 702 frames each. Dance: 6 base + 6 candidate runs, 502 frames each. Final images, VRAM/CGRAM, PCM and 100-frame screenshots captured privately. Mode pairs in comparison JSON are candidate vs base A with the expected resulting mode.

Transformation all six cases: final image/VRAM/CGRAM/PCM equal. Dance Y cases and OFF+A: all equal. Dance REAL+A and normal+A: image/VRAM/CGRAM equal, PCM differs. Audio command investigation follows; no claim of inaudible difference or whole-game/hardware pass.

No ROM, state, firmware, screenshot, audio, or executable is included in repository assets. Historical common build script is `rejected-common-helper.py`; it enforces exact source hash and original hook/free-space bytes.

## Audio follow-up

For dance REAL+A, repeated runs reproduce each side's PCM exactly. With passive APU/DSP observation (same patch as staff-y/audio-command-observer.patch; independent copies of CPU/SMP source), 27,802 APU and 42,483 DSP writes match in order and value. PCM length is identical (802,440 interleaved int16 samples), with the first difference at sample 179,154. 158,654 samples differ; max absolute difference 3,462, RMS 107.687. This excludes a differing startup silent duration as the observed explanation. No changed pitch commands or missing commands were observed. Event timestamps and the root cause are not established; equal ordered commands are not proof of equal timing or inaudible sound. See dance-audio.json. Do not label audio fidelity fully passed.


### Timestamp follow-up on rejected common candidate

Monotonic SMP tick observation (`timing-observer.patch`) found identical DSP register/value sequences but differing event times: first 6,040 events match; 4,722 events occur 14 SMP ticks earlier; 31,721 occur 2 ticks later. See `rejected-dance-dsp-timing.json`. This is observed timing-phase change, not proof of inaudibility. The selected transformation-only patch leaves dance unchanged and reproduces baseline PCM for all three A modes.

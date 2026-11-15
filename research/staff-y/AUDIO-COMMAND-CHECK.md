> Historical superseded long-hook candidate fffd3eea5d4c8c667f0da2da901608ee59daf4ff98d271f109876b3b194ea5e5. Not the final short-hook candidate. See short-hook-audio-results.md for current results.

# Staff Y audio command observation (2026-11-15)

Passive test-only logging against the independently supplied pinned bsnes source.
Patch: audio-command-observer.patch. ROMs, firmware, states, binary, logs and PCM remain private.
All fast CPU/PPU/DSP hacks and delayed synchronization remain disabled. Core compiled with O2, no fast-math.

CPU::writeAPU logs (port & 3, value) after synchronizeSMP and before portWrite.
SMP DSPDATA logs (DSP address & 0x7f, value) immediately before dsp.write.
These are address/value order observations, not cycle-stamped timing measurements.

Four cases replayed from the same healtarget.state, using existing matrix input and WRAM fixtures:
heal-0-base-a, heal-0-new-a, heal-0-new-y, heal-2-base-a.
Each runs 2 frames of A or Y followed by 1200 idle frames.
This state uses an explicitly modified unit/inventory fixture, not an organically obtained sister save.

Results in audio-command-results.json:
- A/off regression: all 40,900 CPU-to-APU writes identical. DSP total 101,565 writes each. Combined register order differs, but EACH register's complete value sequence is identical. Final WRAM/VRAM/CGRAM identical.
- Y/off (temporary real) versus original A/real: all 82,702 CPU-to-APU writes identical. Nonzero key-on/key-off value sequences identical. DSP totals 101,382 versus 101,392, so full DSP identity is NOT established. Most differing register sequences differ only in repeat count. Voice 1 pitch-low register $12 has 18 differing values among 71 writes, starting at index 52.
- No claim of sample-identical audio, cycle-identical audio, or perceptual listening validation follows from this test. The cause of the $12 variation is not resolved by address/value logging. Timing-dependent modulation is only a possible explanation.

SHA256:
- Base ROM: fe62d9e9d547c61b9e283d94cb0750c97904f664d3a8cb863a2b6904b3a8cf31
- Candidate ROM: fffd3eea5d4c8c667f0da2da901608ee59daf4ff98d271f109876b3b194ea5e5
- Fixture state: 2daa599f7fbb723296dec8536224ec35333dab5b55b137300a2702cceab98574

## Same-input control

An additional base real+Y case used existing heal-2-base-y.input/pokes for 1202 frames. It has the same APU, DSP and PCM hashes as base real+A. Comparing base real+Y with candidate off+Y does NOT remove the DSP/PCM differences: APU 82,702 writes remain identical, DSP 101,392 vs 101,382 differs, PCM both 3,839,296 bytes but different hashes. Therefore this observation does not support attributing the difference merely to A versus Y input. Cause remains unresolved.

## Pitch detail and listening files

Voice 1 pitch-low ($12) differs in 18 of 71 writes; largest absolute low-byte delta is 72 (0x48). Voice 1 pitch-high ($13) complete value sequence is identical. Nonzero KON and KOFF value sequences are identical. These counts do not establish a perceptually negligible difference.

Zero-based register-local index: base to candidate (decimal):
- 52: 48 to 68 (+20)
- 53: 100 to 92 (-8)
- 54: 84 to 44 (-40)
- 55: 68 to 80 (+12)
- 56: 80 to 36 (-44)
- 57: 104 to 124 (+20)
- 58: 36 to 44 (+8)
- 59: 136 to 124 (-12)
- 60: 44 to 72 (+28)
- 61: 108 to 52 (-56)
- 62: 72 to 40 (-32)
- 63: 56 to 40 (-16)
- 64: 36 to 32 (-4)
- 65: 40 to 112 (+72)
- 66: 48 to 28 (-20)
- 67: 72 to 44 (-28)
- 68: 64 to 44 (-20)
- 70: 32 to 72 (+40)

Private listening files: audio-command-check/heal-2-base-y.wav and heal-0-new-y.wav. Format: 48000 Hz, stereo, signed 16-bit PCM, 19.996333 seconds. No normalization or sample edits. Rate is confirmed from Audio::_frequency=48000.0 in bsnes/emulator/audio/audio.hpp; createStream passes that output frequency into the resampler. No sfc core/harness audio.setFrequency override exists. DSP creates a 2-channel stream; harness records both channels as int16. Native APU input rate is not substituted for resampled platform output rate.

## New hook without toggle control

Candidate real+A (same candidate hash above), 1202 frames, compared with base real+A: APU 82,702 writes and DSP 101,392 writes are both byte-for-byte identical; PCM is same length but not identical. Candidate real+A versus candidate off+Y: APU identical, DSP differs (101,392 versus 101,382), PCM differs. Thus the combined-register DSP difference does not appear in this real+A control, but sample identity is still not established even there. No inference about audibility or root cause is made.

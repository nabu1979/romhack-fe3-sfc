# Short staff hook: audio observations

Current candidate SHA256: b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b.
Base SHA256: fe62d9e9d547c61b9e283d94cb0750c97904f664d3a8cb863a2b6904b3a8cf31.
The prior audio-command-results.json and AUDIO-COMMAND-CHECK.md describe the superseded long-hook candidate, NOT this result.

Same passive observer and natural-state-derived explicit sister/Live fixture, 1202 frames each. No subjective listening validation or physical-console verification is claimed.

| Original behavior | Current candidate | CPU→APU order | DSP order | PCM |
|---|---|---|---|---|
| Real + Y | Off + Y (temporary Real) | identical | identical | identical |
| Off + A | Real + Y (temporary Off) | identical | identical | differs |
| Off + A | Off + A | identical | differs | differs |
| Real + A | Real + A | identical | identical | differs |

For Off+A regression, every DSP register's complete value sequence is identical even though the combined cross-register ordering differs. Thus the earlier pitch-value mismatch in Off+Y→Real no longer appears in this fixture: that case is now PCM byte-identical. Other cases do not establish sample-identical audio. Do not equate matching command sequences with perceptual proof, or describe remaining PCM differences as negligible without evidence.

Detailed counts and hashes are in short-hook-audio-results.json. Binary logs, ROMs, states and listening files remain private.

## Listening pairs

Directory: private/short-check/

1. base-heal-2-base-y.wav vs candidate-heal-0-new-y.wav (Off→Real; byte-identical PCM).
2. base-heal-0-base-a.wav vs candidate-heal-2-new-y.wav (Real→Off; PCM differs).

WAV wrapping only; no normalization, trimming or resampling. 48,000 Hz stereo signed 16-bit PCM, 19.996333 seconds each. Output sample rate verified from bsnes Audio::_frequency=48000.0 and stream resampler destination; no harness/core override. Not inferred from the native APU sample rate.

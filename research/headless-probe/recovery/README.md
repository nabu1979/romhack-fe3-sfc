# Emulator environment restoration

The ephemeral probe directory was unavailable after an environment reconnection. The original Rev1 ROM and repository sources were restored separately. This step rebuilt only the harness and regenerated private gameplay states; no new ROM or early-placement TEST ROM was generated.

## Source/build checks

Pinned bsnes commit: `78474e5d39f58872dc21aca18cf9eb583b147fe7`. All existing source files were checked against `verified-upstream.json`. Exactly four files differed, all belonging to the previously documented passive-timing patch (CPU header plus three SA1 files). Reversing that patch in a separate scratch copy recovered the exact original ledger hashes for all four. The source tree itself was not altered by this check.

Existing core objects 0.o through 32.o were reused, with a freshly compiled repository `probe.cpp`. The old synthetic-harness object33.o was excluded. Object hashes are in report.json; source consistency was checked as described above, but this was not a clean rebuild of every core object.

Compile harness with C++17, `-O0 -fno-strict-aliasing -fwrapv`, the include paths and definitions documented in ../build.py, then link core objects0..32 and the new harness object with `-ldl -lm -pthread`. Alternatively ../build.py performs a clean build from supplied upstream sources.

The external 64-byte SMP IPL was not found in the available workspace. It was re-extracted from official Snes9x `apu/bapu/smp/iplrom.cpp`. The retrieved source Git blob was `a2ade89d948e91ac13ad2bce9e9c1e57ea7b0fe5`; the extracted firmware SHA256 was `c95f88b299030d5afa55b1031e2b5ef2dff650c4b4e6bb6f8b1359436521278f`, identical to the previous validated IPL. Neither firmware nor source containing its byte array is included here.

## Natural state recreation and comparison baseline

Use the original verified Rev1 ROM and supplied IPL with the published .input files in this order:

`boot title skip new chapter map map2 talk cursor select move approach approach2 approach3 approach4 attack prebattle`

First run uses state `-`; each following run loads the preceding output state. No WRAM pokes are applied during this sequence. Run 180 idle frames from the resulting prebattle state: observed screenshot shows Caeda on her Pegasus versus the thief, with intact battle UI.

Regenerated prebattle SHA256: `1b2b4501c3aca99e0e86999ddbb735ce28398cf29624d82b344b73bb7643eebb`.
Earlier private-state SHA256: `1cc406cdc8c4633fa852022daa8e212cb026cdbac75e1562f0195d6f9cc6c638`.

The hashes differ. The old state itself was unavailable for bytewise diagnosis, so the cause is not established and exact earlier-state reproduction is NOT claimed. New original/patched comparisons must both start from this same regenerated state and identical test-only pokes/input/config. Do not compare new results to old screenshots as though phase/state identity were proven. Retain any observed timing displacement and distinguish same-frame from phase-aligned comparisons.

All ROM, IPL, binaries, emulator states, SRAM and screenshots remain private. report.json contains hashes and observed outcomes only.

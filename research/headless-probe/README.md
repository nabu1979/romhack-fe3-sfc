# FE3 headless real-ROM probe

Self-authored GPL-3.0-only probe. No game ROM, firmware, state, memory dump or executable should be committed.

## Source

bsnes pinned revision: https://github.com/bsnes-emu/bsnes/tree/78474e5d39f58872dc21aca18cf9eb583b147fe7

This run linked the previously verified source/build in `sfc-bsnes-20261009`, objects 0–32 (NOT old synthetic harness object 33). Its source ledger and four passive observation hooks are `verified-upstream.json` and `research/passive-timing.patch`. These hooks do not modify FE3 LoROM execution. The new harness supplies the actual external 64-byte S-SMP IPL, never the synthetic idle program. Official IPL source cross-check: https://github.com/snes9xgit/snes9x/blob/master/apu/bapu/smp/iplrom.cpp (Git blob a2ade89d948e91ac13ad2bce9e9c1e57ea7b0fe5). Local firmware SHA256 c95f88b299030d5afa55b1031e2b5ef2dff650c4b4e6bb6f8b1359436521278f. Firmware is not included.

## Build and run

Requires Python3, GCC/G++, independently supplied pinned bsnes source, legally supplied headerless ROM and IPL. Preserve upstream GPL and bundled component notices.

```
python3 build.py /path/to/bsnes
build/probe /private/fe3.sfc manifest.bml /private/result input.txt - /private/smp-ipl.bin
# Continue a local state (do not commit states):
build/probe /private/fe3.sfc manifest.bml /private/result input.txt /private/prior.state /private/smp-ipl.bin
```

Each input row is `frames decimal_mask`. Buttons: Up=1 Down=2 Left=4 Right=8 B=16 A=32 Y=64 X=128 L=256 R=512 Select=1024 Start=2048. Use 0 to release. Input timing matters: short presses during cursor animation may be ignored by the game.

Outputs: .ppm framebuffer (512x480, RGB555 decoded R high bits), .wram (128KiB), .vram (64KiB), .cgram (512 bytes native little-endian SNES BGR555), .state (bsnes serialized state). `core.run()` advances one video frame. PPM is doubled SNES raster, not an aspect-ratio-corrected television image. These dumps are private analysis artifacts, not distributable ROM patches.

## Validation on 2026-11-12

Supplied Japanese Rev1 ROM SHA256 ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18, 3145728 bytes. Correct IPL booted title, save slot selection, Book1 chapter1 intro and playable map. Normal gamepad inputs selected Caeda/シーダ, moved her next to the thief at the southern village, selected iron lance and initiated battle. No WRAM/ROM modifications or cheats were used. Battle capture shows right-side blue-haired Pegasus Knight/white Pegasus and left-side thief, with correctly rendered stats/menu/background. This proves a usable unmodified battle baseline, not a hair-color patch or three-sister validation.

Recorded capture chain (local state names): boot -> title -> skip -> new -> chapter -> map -> map2 -> talk -> cursor -> select -> move -> approach -> approach2 -> approach3 -> approach4 -> attack -> fight -> battle. The .input files preserve each step. `battle.input` is 70 idle frames from fight.state. Early boot/title/skip/new/chapter/map/talk raw PPM output predates the RGB channel fix; their corrected PNGs were inspected, but use current harness for any new capture. battle and later captures use correct output.

Serialization/unserialization tested across map and battle; external-IPL rebuilt harness resumed fight.state and produced battle. All fast CPU/PPU/DSP hacks and delayed sync disabled; entropy None. No audio output frontend or physical-console validation. New clean full build script supplied, but this run reused verified core objects and rebuilt/linked the replacement harness. Object-memory layout is tied to the pinned bsnes version.

## Explicit test fixtures (not normal gameplay)

An optional final argument supplies a text file of hexadecimal WRAM offsets and byte values. These writes happen immediately after loading the state and are printed to stderr as `TEST FIXTURE WRAM`. This exists only to test renderer/selector branches; such results must never be described as organically reaching those characters in-game.

Local `prebattle.state` is generated from attack.state using prebattle.input (weapon confirm, target confirm, 12 transition frames). Name fields are set but battle palette loading has not yet occurred. Right character is WRAM offset0763, left0764; source classes075d/075e subsequently populate1012/1013. In the actual Caeda baseline: right name01/class09; left name38/class13. A hypothetical name-only fixture row is `0763 XX`, with XX independently verified for the desired character. Do not change class/stats silently.

Confirmed name fixtures: Palla=2f, Catria=1c, Est=2a. Supplied *.pokes modify only right-side name, retaining Caeda's actual class/stats and enemy. For a 4MiB expanded test ROM use manifest4.bml. Existing prebattle state loads with both sizes (cartridge serialization stores RAM, not ROM bytes). Optional argument after poke filename is a positive decimal snapshot interval in frames; e.g. `... palla.pokes 10` dumps PPM and three memories every10 frames. No intermediate serialized states are generated. Empty poke file permits sampling without writes.

## First prototype comparisons

Using the parent-generated 4MiB three-sister palette prototype and identical prebattle state/name fixture: right Palla/Catria/Est at180 frames differed by138/134/138 rendered pixels, all in head bounding box x381..399,y102..117. VRAM was byte-identical, CGRAM changed indices129–131 only. Palla right-side600 frames sampled every10 frames covers entrance, lance attack and thief's counterattack/hit. All60 sampled VRAM dumps match, palette differences remain indices129–131 only (or none during blank transition). `animation-comparison.json` contains measurements. These are sampled emulator validations, NOT every-frame hardware proof or organic three-sister gameplay.

Off-class regression: left-side name2f with original thief class13 yields exactly identical framebuffer/VRAM/CGRAM before/after prototype at180 frames. Changing class alone to09 while retaining thief's axe is NOT a valid Pegasus fixture: the game falls back to class00. Report invalid fixture explicitly, not as a patch failure or Pegasus coverage.

`reproduce.py --probe ... --original ... --patched ... --ipl ... --output /private/output [--prebattle /private/prebattle.state]` replays the saved input stages (or reuses the independently obtained state), runs three-sister180F, off-class and left-lance fixtures, then the60-sample Palla animation comparison. Requires Pillow/NumPy for comparison. This driver was syntax-checked, while the individual commands forming its matrix were executed in the recorded run; a fresh uninterrupted full driver invocation has not yet been run.

Left male-variant regression: left name2f/class09/weapon16 while retaining original enemy gender0 transforms internal palette class1013 to2e (male Pegasus). The class09-only prototype correctly leaves this unchanged: framebuffer/CGRAM/VRAM differences zero. A female Pegasus fixture additionally sets078c=01. Such an altered enemy fixture is NOT proof of organic left-side sister placement in the campaign. Enemy stats are retained. The60-sample test above concerns right-side Pegasus09 only.

Left female Palla fixture (0764=2f,075e=09,0760=16,078c=01) confirmed class1013=09. At180 frames:138 changed pixels, bbox x111..129,y102..117 (left rider's hair), VRAM byte-identical, CGRAM193–195 only. Right-side Caeda remains unchanged. `runtime-comparisons.json` records all static fixture results and ROM hashes. This validates the left selector path under the stated hypothetical fixture, not all left-side battle actions.

Same-class non-target regression: unmodified Caeda name01/class09, no WRAM pokes,180 frames from identical prebattle state: framebuffer/VRAM/CGRAM all exactly equal before/after prototype. This is included as the empty caeda.pokes case.

# Dance Y-only route follow-up (not implemented)

## Scope and base

Read-only follow-up on staff base SHA256
`b757db616c70e137dc97a6343b1439c0515e362d7927aeed97eca1f59a66312b`.
No change to selected transformation/dragonstone integration candidates.
All offsets below are headerless actual-ROM PC offsets, not the different-revision
reference assembly labels.

## Confirmed routing

- Main action dispatcher at PC `0x19295` loads `$08F0`, masks to one byte,
  doubles it, and calls `JSR ($92A1,X)`. Its 29-entry near-pointer table starts
  at PC `0x192A1`; action 15 points at `$972F` (dance dispatcher).
- Dance dispatcher PC `0x1972F` loads `$08D4`, masks/doubles it and calls
  `JSR ($973B,X)`. Four entries are `$9743`, `$96CC`, `$96F4`, `$9703`.
- Dance first-state tail calls `$83D96C` at PC `0x1979D`, then BRL from
  PC `0x197A1` to common original option read `$839682`.
- Target confirmation uses the existing Y-aware input hook PC `0x1A461`.
  Its A arm can be left byte-identical while extending only the Y arm.
- Confirmation completion copies command `$08D5` into action `$08F0` and
  clears `$08D4`. Thus merely setting an alternative dance substate at input
  is not sufficient: completion overwrites it. Changing `$08D5` would also
  change the actual command identifier and requires auditing its other users.

## Candidate architecture considered

Move the 29-entry action pointer table within the same ROM bank and add a
30th Y-dance entry; change only the original JSR operand. Original A dispatch
would execute the same instructions/cycles against same-speed ROM. Extend only
Y input, complete original target confirmation, then replace `$08F0` with the
new state (not `$08D5`). New handler can run the original dance effect and a
private toggle read, restoring ordinary dance action/substate before subsequent
frames. Existing A action 15 would continue using original code.

This is a design sketch, NOT a validated implementation. Required audits:
confirmation return/cancel handling, command-specific bounds checks, interrupt
visibility of the alternate action state, continuation/state reset, original
dance effect/experience/RNG, and audio timing on the new Y path.

## Why not currently implemented

The 65816 `JSR (abs,X)` fetches a near target in the current program bank, so
placing an expanded near-pointer table in the existing free bank FE is not a
drop-in replacement. Bank83 requires at least 60 bytes for the expanded table,
plus a bank-local trampoline. Actual scan of PC `0x18000..0x1FFFF` found no FF
run of 8 bytes or longer. Zero runs of at least 8 bytes were only:
`0x18424` (8), `0x18453` (10), `0x18473` (11). Zero values in structured data
are not free space and were not reused.

Relocating an existing bank83 routine into bankFE could supply space, but its
entry/return addressing and cycle counts would change another original path.
That expands the regression scope beyond a dance-Y-only correction. Reusing
one of the duplicated main-table pointers is likewise not evidence of an unused
action: no slot has been demonstrated unreachable. Neither shortcut was taken.

The previous common-getter prototypes already demonstrated that very small
added CPU overhead on dance A can change DSP write timestamps and PCM. Therefore
there is no claim that a simple new conditional hook preserves original sound.
No NOP timing fit, live-ROM mutation, executable WRAM scratch, persistent option
rewrite/restore, or guessed unused-state reuse was adopted.

## Outcome

Dance Y remains unimplemented. The selected transformation-only candidate keeps
dance A unchanged (previous 3-mode WRAM/image/VRAM/CGRAM/PCM comparisons).
This follow-up produced no new ROM or patch, only the route/space analysis above.
A broader bank83 relocation and lifecycle audit would be needed before the
outlined additional-state architecture can be accepted.

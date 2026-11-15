# Staff Y toggle investigation (2026-11-15)

Base main: `43f738c84354c7202815b5e3d24c2d0f77622435`.
Base ROM SHA256: `fe62d9e9d547c61b9e283d94cb0750c97904f664d3a8cb863a2b6904b3a8cf31`.

## Confirmed code paths

- Attack option read PC `0x1937e` already calls the transient Y option hook at `FE:9100`. The final candidate adds a semantically equivalent short-branch staff helper at `FE:A480`, leaving the attack helper unchanged.
- Staff option read PC `0x1c1ce` still used `AF 12 44 7F`, ignoring that hook. The immediately following original AND/LSR and forced-effect table remain unchanged.
- List-based staff targets share the original attack-input hook at PC `0x1a461`.
- Free-cursor staff targets use a separate A-only input test at PC `0x1a613`. Candidate handles A/Y there and returns to the original decision/B paths.
- Candidate resets only marker bit `$0080` in `$1006` at weapon/item menu entry. This prevents a canceled target confirmation leaking into a later targetless item. It does not modify saved option bits.

Primary code reference: https://github.com/minirop/fe3/blob/main/src/bank003.asm . This is a different ROM revision: symbolic labels are not blindly applied. All patch positions above were checked against actual supplied Rev1 bytes.

## Fixtures and source limitations

The existing `research/y-animation-toggle/boot-to-target.input` is replayed from reset with the actual base ROM, producing the 5,790-frame Caeda attack-target state. Three B presses return to the free map. At that state, explicit WRAM fixture writes change slot 1 from Caeda to class16 sister/name10 Lena with a staff, and lower Marth HP to5. These are test fixtures, not natural recruitment or organic sister gameplay.

Live and Physic fixtures are constructed independently **before entering the unit menu**. An abandoned exploratory attempt replaced Physic with Heal after the menu was already built; it produced an invalid cached-menu state and is not counted as a valid game/patch test. Rebuilding from the free-map state resolves this fixture error.

ROM, IPL, states, raw screenshots/memories/audio and executables stay private and are not repository assets. `run_matrix.py` requires those independently obtained inputs.

Scope: target-selection staff paths. Targetless staves and original forced-animation exceptions are not generalized to Y toggles by this patch.

Targeted runtime matrix is complete; see ../../docs/staff-y-animation.md and runtime-matrix.json. Audio commands match, but DSP/PCM differences remain. This is not a claim of whole-game or real-hardware verification.


## Reproduction chain

Use the supplied headless probe with the pinned bsnes source described in `../headless-probe/README.md`. Compile `game_probe.cpp` as its harness for this investigation. Disable all emulator Fast options. Host compilation with `-O2` is not an emulator speed hack.

1. Base ROM + `../y-animation-toggle/boot-to-target.input` from reset produces `target.state`.
2. `fixtures/back.input` from target produces `map.state`.
3. From map, `fixtures/selectstaff.input` with `sister.pokes` produces `sistermenu.state` (Physic); with `sister-heal.pokes` produces `healmenu.state` (Heal). These are explicit WRAM fixtures.
4. Physic: `stafftarget.input` from sistermenu produces stafftarget; `left.input` from that produces `staffready.state`.
5. Heal: `staffitem.input` from healmenu produces healitems2; `confirmitem.input` from that produces `healtarget.state`.
6. Place matching `.wram` files alongside these states. `run_matrix.py --probe /path/to/probe --root /path/to/local-root --frames 1200` expects the states, base.sfc, candidate.sfc and independently supplied ipl.bin in `private/` under local-root. It writes local-only raw output into `private/matrix`.

State generation inputs are different between Heal and Physic. Do not replace a cached menu's item ID mid-menu. No state or ROM bytes are included here.

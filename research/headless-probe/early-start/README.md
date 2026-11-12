# TEST-only Chapter1 quick-check validation

2026-11-12. Local-only validation; no ROM/state/SRAM/firmware included in this folder.

## Proven natural path (all three existing TEST variants)

No WRAM pokes and no injected battle outcome. Cold power with empty SRAM -> New Game -> Book1 -> Chapter1 -> normal dialog/menu inputs. The altered starting unit at Caeda's location shows Palla's name and green-haired portrait. Moving next to the village thief and attacking displays green-haired mounted Palla. From the same pre-action branch, normal `おりる` changes the map unit to foot form and the action menu to `のる`; attacking immediately remains possible. Dismounted battle shows green-haired female Knight, class06, iron sword00, name2f. UnitID01 and the initial-record fields other than name/portrait remain unchanged by this TEST ROM; this does not prove that all computed battle values remain identical; this is not a normal campaign save or a real Palla recruitment.

Natural cold-to-map input sequence is4254 video frames. The exact subsequent .input files preserve both mounted and dismounted branches. Original ROMs and original snapshots were retained. An additional pass independently cold-started the existing Catria and Est TEST ROMs using exactly the same input sequence. Both displayed the correct portrait/name, mounted hair color, ordinary menu dismount and dismounted sword battle (name1c/2a, class09 ->06, sword00). No WRAM pokes, ROM modifications or new ROM generation were used in this follow-up. Private contact image: test-catria-est-validation-contact.png. The earlier Palla results and failed SRAM result remain unchanged.

## Short user procedure

Use a separate TEST-only ROM file, separate from ordinary trial/campaign files. Start a NEW game in Book1. In Chapter1 select the Pegasus unit where Caeda normally begins. Palla edition should display パオラ and her green-haired portrait. Move next to an enemy; choose `こうげき` to inspect mounted hair. In another attempt choose `おりる` then `こうげき` to inspect dismounted hair; the unit owns an iron sword for this. Do not use an old saved game or suspend file to skip new-game initialization.

## Native SRAM investigation: NOT a valid quick-start deliverable

The separate probe-sram.cpp exports raw cartridgeRAM as .srm (8192bytes) and imports an external SRAM via FE3_SRAM_INPUT before power. The original-ROM Chapter1 menu `中断` -> `はい` creates a valid SRAM and a cold boot successfully resumes it. Export/import mechanism works.

However BOTH the original Chapter1 SRAM and the dedicated Palla-TEST Chapter1 SRAM are byte-identical. A completely new power using TEST ROM plus its own test-palla-save.srm resumes as シーダ with her original blue-haired portrait. This was verified in target-selection UI, not just a unit-list label. The test modifies new-game initial name/portrait fields only; suspend reload apparently reconstructs these from retained unitID01. Thus even a separately generated dedicated SRAM fails to preserve the test persona. It must NOT be offered as a successful Palla quick-start save.

Distinct private prefixes: original export=save-confirm; originalSRAM loaded into TEST=load-native-palla (known failure); dedicatedTEST export=test-palla-save; dedicatedTEST cold import=test-palla-resume, then resume-list/resume-target (also failure). No input file or result was overwritten between these branches.

## Existing emulator-state compatibility

prebattle.state is raw BST1 with serializerVersion115.1 and size295804bytes. Verified only with the custom harness built from bsnes revision78474e5d39f58872dc21aca18cf9eb583b147fe7, accuratePPU(FastPPU=false), stated configuration and supplied matching ROM. Core checks signature,size,version andFastPPU; generic Snes9x/other emulators are NOT compatible. Stockbsnes frontend import and file-wrapper convention were NOT verified, so do not promise drop-in user-facing state compatibility.

SRAM and emulator-state are different formats. No new files were uploaded during this work. Any later external delivery must clearly separate TEST-only files, normal ROMs and incompatibility limitations.

## Reproduction of natural path

Run `python reproduce.py --probe /path/to/probe-fixture --rom /path/to/existing-TEST-ROM.sfc --ipl /path/to/ipl.bin --output /private/output`. Use a different output folder for each variant. This exports private emulator states/screenshots/data; none should be committed. The selected unit deliberately retains Caeda unitID01 and unchanged initial-record fields. Observed mounted battle CRIT display differs (Catria 41, Est 21). The cause and any name-dependent mechanism have NOT been analyzed in actual ROM code; RNG or timing effects have not been isolated. Do not infer causation from the name/portrait-only patch or claim identical computed combat stats. This is not a claim of full-campaign recruitment or save compatibility. ROM and previously approved ZIP bytes were left unchanged by these checks.

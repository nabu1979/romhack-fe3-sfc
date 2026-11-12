# Selected dismounted Social Knights: source check and implementation

## Scope

Owner-selected: Abel, Roshea, Luke, Rody and Cecil, **dismounted only**. Mounted Social Knights remain excluded. Catria remains excluded. No new chapter-start/test ROM was made; the implementation uses normal campaign placement.

Verified source: Japanese Rev1 SHA256 `ccd5d8e3415d08ee949297d78adc05d68ec945c6cc1ff195f1975a47095a3f18`.

| Name | Initial record PC | name ID | portrait ID | dismounted class | Current treatment |
|---|---:|---:|---:|---:|---|
| Abel | 0400AC | 04 | 04 | 05 | original retained; no safe exposed-hair mask established |
| Roshea | 0403F3 | 16 | 16 | 05 | original retained; no safe exposed-hair mask established |
| Luke | 040877 | 62 | 76 | 05 | original retained; no safe exposed-hair mask established |
| Rody | 04088A | 63 | 77 | 05 | original retained; no safe exposed-hair mask established |
| Cecil | 040864 | 61 | 75 | 06 | dedicated portrait-hue palette implemented |

The dismount portrait whitelist at PC09FFE5 includes 75; male portraits above are absent. Raw records and this whitelist, not localized name assumptions, determine dispatch. In particular Cecil's portrait75 is **not** her battle name61.

## Male class05: limitation, not completed recoloring

Original graphics pointer C3EE07, palette C2CAF1, selectors12/13. All 25 stored frames were statically reconstructed. The head appears as red headgear with a light highlight and dark face/neck boundary. No region could be established as exposed hair independently of headgear/shadow. Treating the red region or dark outline as hair would risk changing equipment/nonhair. The four adopted men therefore remain requested but **not implemented**, with original graphics and colors preserved. This is not evidence that a different undiscovered animation cannot expose hair. External palette objects are not fully rendered by the static extractor.

## Cecil class06

Existing reviewed female-dismount hair separation is reused unchanged: 360 hair source pixels, 32 index3→15 remaps, 30 head OBJ palette changes across 27 stored frames. Portrait75 sample (20,8), palette index8, BGR555 6518 supplies hue; each original battle shade retains its HLS lightness and saturation (nearest BGR555). This is hue matching, not literal face RGB copying.

Only name61/class06 and a physical battle on **both** sides (raw weapons00..28 excluding09) selects the new palette and clones. Magic, Thunder Sword, unsupported weapons and every other name/class delegate to the previous v5 exclusion layers. Mounted Cecil is untouched. Catria's original-art dispatch remains below the wrapper.

Builder: `tools/add_dismounted_cecil.py` requires exact v5 SHA256 `a635953bf411633eb6ba157d30b878b5e154f1010ae6a11d1bb99aa55fc0bac1`. New palette index85 required relocating the 85-entry existing pointer table from PC300100 to PC3B4000 (86 entries now). All old pointer entries and asset/code bytes are unchanged. Cecil palette PC3B5000; wrappers3B0000/3B1000/3B2000. Existing graphics310000 and animation315000/317000 are reused.

Output normal-layout development ROM SHA256 `87d6b3a0da2be8efe948d88491cc49b2ec923758943f8a38914d0084286d4463`. ROM is private, not repository content.

## Checks and remaining validation

- Static independent comparison: 27 frames, 9,180 nonhair opaque checks, zero nonhair RGB differences; 1,120 hair checks and 9,826 transparent checks across two palette halves.
- Source test: all65,536 name/class combinations; only Cecil06 selects index85. Others preserve original input A and delegate to v5.
- Source test: left/right pointer hooks, physical/magic/unsupported weapon examples, stack/flags preserved, pointer destinations matched.
- Byte whitelist: only checksum, three hook jumps, palette-table operand addresses and new free-space code/table/palette changed from v5 (979 bytes).
- Runtime verification delegated separately. At this checkpoint runtime effects, death, critical, loading timing and broad campaign behavior are **not newly verified**. Static tests do not establish these.

Machine-readable result: [dismounted-cecil-extension-verification.json](dismounted-cecil-extension-verification.json).

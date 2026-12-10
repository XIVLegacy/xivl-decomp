# Leve detail description cells and formatter buffers

Row 4192 of `xtx/_text_ui` is the description row of the regional leve
Journal detail. It reads one cell of `xtx/guildleveText`. In `ja`, `en`, `de`
and `fr`, 250, 252, 250 and 253 of the 623 leve keys read a cell whose stored
bytes pass 256. The retail formatter and the string wrappers it fills grow
with the text and compare no length with 256. Their only size check is the
standard vector length limit near 2^32 bytes.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| PE image base | `0x00400000` |
| Tool | Ghidra through `ghidra-cli 0.2.2`, disassembly read at each address below |

Addresses are VA. STATIC labels instruction and data observations. INFERRED
labels an interpretation. MEASURED labels a size read from the installed
sheets. UNKNOWN labels an unresolved boundary. Decompilation supplied leads
only. No runtime outcome is recorded here.

The MEASURED sizes come from one reader of the installed sheets, a Rust
program that walks each `ja`, `en`, `de` and `fr` sheet through its definition
and data resources. It counts each `str` cell at its stored body length, with
tokens counted at their stored bytes and not evaluated, the measure of
[Journal text cell sizes](https://github.com/XIVLegacy/xivl-client-data/blob/main/docs/journal-sheet-cell-sizes.md#sheet-sources-and-measure).
No second reader, such as `xivl extract`, confirmed them. UNKNOWN.

## Row 4192

The installed `xtx/_text_ui` row 4192 holds one sheet token, handler `0x28`
([RT-03](rich-text-sheet-and-case-handlers.md#rt-03-handler-0x28-named-sheet-text)),
and no other segment, in each of the four languages. STATIC for the bytes, with
the decode INFERRED from the grammar RT-03 gives the three leading operands.

| Operand | Content |
|---|---|
| Sheet name | The literal `xtx/guildleveText` |
| Row | A nested `0x28` token that reads sheet `guildleve` with supplied argument 1 as its row and field 17, the literal operand `0x12` less one |
| Field | The literal operand `0x05` for `ja`, `0x06` for `en`, `0x07` for `de` and `0x08` for `fr`, so field 4, 5, 6 and 7 |
| Extra argument | Supplied argument 1, which the cell sees as its own argument 1 |

Row 4103, the request text, has the same shape over sheet `xtx/guildleve` with
the field operands `0x0E` for `ja` and `0x0F` for `en`. The `guildleve` sheet
holds an integer at field 17, which the nested token returns as the row of
`xtx/guildleveText`. INFERRED from the cell reaching the formatter as an
integer token result.

The Journal detail script writes the row through its `setInfoData` helper as
the text of `Item_DetailText`, with the leve key from `work.journalID` as the
only argument. The script chunk is the one
[Journal detail window](sqwt-add-item-container-dispatch.md#journal-detail-window)
names, and the helper reaches the native `_setTextProperty` through `setTextProperty`,
which takes that branch for a number row. STATIC from the decoded chunks
(`widgetbaseclass_common` and the Journal detail chunk).

## Stored cell sizes

MEASURED, `xtx/guildleveText`, the cells that rows 4192 of the four languages
read for the 623 installed leve keys of `xtx/guildleve`. A key whose
`guildleve` field 17 names no row reads no cell and is not counted.

| Language | Keys whose cell passes 256 bytes | Smallest such cell | Largest cell read |
|---|---:|---:|---:|
| `ja` | 250 | 431 | 439 |
| `en` | 252 | 262 | 566 |
| `de` | 250 | 452 | 555 |
| `fr` | 253 | 257 | 569 |

The largest cell that does not pass 256 bytes is 227 for `ja`, 251 for `en`, 256
for `de` and 160 for `fr`. The cells are token-laden rows. Their stored length
counts the conditional and sheet tokens inside them, so it is not the length
of the formatted text. No formatted output size is measured here.

## Formatter and string buffers

A leve text write leaves the script as the string `@4192/i<key>`. The native
`_setTextProperty` builds that spelling
([widget native call contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/widget-native-call-contract.md#property-access)).
The pending record carries its row and its argument vector to the formatter
([SQTP-02](sqwt-plain-text-reference-lookup.md#sqtp-02-pending-node-argument-identity)),
and the `0x28` handler formats the named cell through `FUN_00CB2760`
(RT-03). Every buffer on that path grows with the text. STATIC.

| Buffer | Locator | Observation |
|---|---|---|
| Formatter output vector | `0x00CB29B7..0x00CB2A12`, `0x00CB29F7` | The plain copy runs to a NUL or a `0x02` byte. It stores the byte when the vector size is below its capacity (`0x00CB29C9..0x00CB29D8`) and otherwise calls `0x008CFB00` |
| Vector insert | `0x008CFB4A` calls `0x00444E80` | The routine refuses only when the vector size plus the insert count would pass `0xFFFFFFFF` (`0x00444EB8..0x00444EC1`, call `0x00CB0E40`). Otherwise it grows the capacity by half (`0x00444EDE..0x00444EEF`), to the needed size when that is larger (`0x00444EFE..0x00444F11`), and allocates through `0x00401090` (`0x00444F16`) |
| Append to the output wrapper | `0x00CB2A72` calls `0x00447CF0` | The helper measures the NUL-terminated bytes and calls the string resize `0x00447010` at `0x00447D19` before the copy at `0x00447D27` |
| String resize | `0x00447010` | A request above the wrapper capacity rounds up to a multiple of 32 (`0x00447038..0x0044703D`) and allocates through `0x0044D500` (`0x00447050`), then copies the old bytes |
| Handler output append | `0x00CA0F5F` | The `0x28` handler appends its local output to its own through `0x00447C80`, which resizes through `0x00447010` |

The cell is read by a loop to its NUL and the token walk has no end pointer
([SQTP-05](sqwt-plain-text-reference-lookup.md#sqtp-05-bounded-framing-and-reference-encoding)).
No source or output length is compared with 256, 1024 or 4096 on this path.
Allocation success is a condition.

## Property store and layout

`FUN_00983FE0` replaces the TextBlock property after the wrapper compare
`FUN_00445DB0`, which tests lengths first and then bytes. The store runs
`FUN_0099A740`, which looks the wrapper up in a global table under a critical
section (`DAT_012E78A0`) and, when no entry matches, builds a `0x54` byte node
whose string copy `FUN_00447200` starts from an inline capacity of `0x40` and
resizes to the source length through `0x00447010` before copying. The measure
`FUN_00955EF0` builds a `FormattedText2` object through `FUN_00936B10`, whose
text copy is the same `FUN_00447200`. Both copy the wrapper whole. The measure
sums line records of `0x1C` bytes held in a heap vector. STATIC. The table
lookup is INFERRED to be a shared string table, since its key compare was not
traced.

The line breaking of `FormattedText2` was not traced. Whether it refuses, clips
or breaks a long text is UNKNOWN. This page does not bound the draw of any text.

## Open

- The line breaking and glyph vertex capacity of `FormattedText2` for a text
  of any length.
- The `Help.Value0` to `Help.Value3` writes of `setItemHelpParameter`, which
  were not read for a size.
- The `Noun` grammar the `de` cells use, which is a separate refusal of the
  repository formatter and not a size.
- The rows of the local leve branch, 4219 to 4231, which read other sheets.
- Whether a second reader reproduces the MEASURED sizes.
- Nothing here establishes a drawn pixel or a runtime run.

## Reproduction

Authenticate the program with the
[program authentication route](https://github.com/XIVLegacy/xivl-client-structs/blob/main/ghidra/README.md#verifyprogramfilebytesjava).
List each address above with the read-only disassembly route of the
[registration record](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/fade-actor-group-native-contract.md#reproduction)
and compare the compares, the calls and the rounding constants named in the
table. Decode `xtx/_text_ui` row 4192 and the sheet token with the
[sheet grammar](rich-text-sheet-and-case-handlers.md#rt-03-handler-0x28-named-sheet-text),
and walk the `xtx/guildleveText` cells of the keys of `xtx/guildleve` with the
method above.

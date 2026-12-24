# Text processor tokens and line breaks

The formatter copies some tokens into its output
([RT-01](rich-text-sheet-and-case-handlers.md#rt-01-handler-vector)) and the
text processor acts on them while it measures, fits and draws. This page
records the icon tokens `0x12` and `0x1E`, the tokens `0x15` and `0x17`,
the two substitute characters `0x1D` and `0x1F` and the line-break
delimiters. The soft hyphen `0x16` is in
[Rich-text soft hyphen](rich-text-soft-hyphen.md), the wait token `0x11` in
[LogControl key wait](logcontrol-key-wait.md) and the colour tokens in
[Rich-text colour tokens](rich-text-colour-tokens.md).

This page does not establish any rendered line. Nothing here was executed.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | `objdump` disassembly, vtable and literal reads and a byte scan of the decoded CSV corpus |

All addresses are VA. STATIC marks instruction and data reads and INFERRED
marks a join. `D` is the processor receiver. The pass value at `D+0x5C` is 0
for measure, 1 for fit and 2 for draw
([processor passes](rich-text-soft-hyphen.md#sh-02-processor-passes)).

| Field | Use here |
| --- | --- |
| `D+0x68`, `D+0x6C` | Line advance and font height |
| `D+0x70`, `D+0x74` | Pen |
| `D+0x9C` | Width cap in fit and draw, accumulated width in measure |
| `D+0xA0` | Height cap in fit and draw |
| `D+0xA4`, `D+0xA8` | Largest x and extent |
| `D+0xB0`, `D+0xB4` | Page count and character count |

## TP-01: Icon token 0x12

The cell at byte offset `0x18` of the four processor tables is `0x00CC1030`.
It decodes one integer, the icon id, and takes a square of side `h`, the font
height. STATIC.

| Pass | Effect |
| --- | --- |
| Measure | `x += h` |
| Fit | When `x + h >= cap` (signed, so an exact fit wraps), `x = 0` and `y` advances one line, returning -12 if a nonzero height cap is reached. Then `x += h` |
| Draw | Draws an `h` by `h` quad at the pen with white colour and the alpha at `D+0x84`, then `x += h`. A null texture returns -11. A null texture manager draws nothing and does not advance |

Each completed pass raises the character count by 1. STATIC.

The draw pass has no width test (`0x00CC107C..0x00CC1128`). INFERRED: a string
of several rows drawn in one call can place an icon past the right edge where
the fit pass wrapped it. The measure pass exports the width at `D+0x9C`, which
only the text callback raises, while the icon updates `D+0xA4`. INFERRED: a
trailing icon is left out of the measured width. The wrap does not update
`D+0xA8`.

The icon id resolves through `0x004B6670` to the resource
`((0x1C59 + id / 10000) << 16) | (id % 10000)`. It indexes a ten entry table
without a range check, so it holds for ids from 0 to 99999. The textures are
described in [Sqwt IconControl textures](sqwt-icon-control-textures.md).
Installed data observation: each literal id in the installed `0x12` tokens
resolves to an installed resource. Most are 32 by 32, and the sizes range from
16 by 16 to 128 by 128.

## TP-02: Icon token 0x1E

The cell at byte offset `0x1C` is `0x00CC11B0`. It decodes an id and a width
in percent. The width is `h * percent * 0.01 + 0.5`, where `0.01` is the
single precision value of 0.01 stored as a double (`0x00FBF9D0`). The pen
advances by its truncation and the height is `h`. The fit and draw rules match
`0x12`, and the draw pass draws the untruncated width
(`0x00CC1319..0x00CC13B6`). STATIC. No installed sheet holds `0x1E`. The marker
use of the token is in [LogControl line format](logcontrol-line-format.md).

### Formatter re-emit of 0x1E

The formatter handler `0x00C9F200` passes both operands to `0x00CB26A0`.
That routine calls the integer encoder `0x00CB2210` twice into the same stack
buffer (`0x00CB26D4`, `0x00CB26E5`) and then writes the first and second
lengths from that buffer (`0x00CB2703`, `0x00CB2720`). STATIC. INFERRED: the
second value overwrites the first, so the emitted token does not keep the first
operand. The operands 450 and 50 would give `02 1E 05 33 01 C2 33 03`. The
re-emit of `0x11`, `0x12`, `0x15` and `0x18` goes through `0x00CB2610`
with one operand.

## TP-03: Tokens 0x15 and 0x17

The cell for `0x15` is at byte offset `0x28`, `0x00C9A450`, which returns 0
and changes nothing. STATIC. The formatter handler re-emits `0x15` with an
operand (`0x00C9F310`).

The cell for `0x17` is at byte offset `0x30`, `0x00CC0DB0`. It reads no
operand, advances `y` one line and sets `x` to 0. The measure and fit passes
raise the page count. The draw pass lowers it and returns -1 when it turns
negative. STATIC. INFERRED: this is the same page break as a wait of 0. Neither
token occurs in installed sheets.

## TP-04: Substitute characters 0x1D and 0x1F

The unit classifier turns `02 1D` into the byte `0x1D` and `02 1F` into
`0x1E`, four bytes consumed
([run scan](rich-text-soft-hyphen.md#sh-04-run-scan)). Measure and fit use the
glyphs of `0x20` and `0x2D` for them (`0x00CC003C`, `0x00CC005A`,
`0x00CC031B`, `0x00CC033D`), and the stored code point stays `0x1D` or
`0x1E`. STATIC.

INFERRED: with a non-empty delimiter string the search never breaks at either
one, and the test at `0x00CC039B` that swallows a space at an overflow does not
apply because it compares with `0x20`. So `0x1D` behaves as a non-breaking
space and `0x1E` as a non-breaking hyphen. The empty string path does not give
them a special case. Both tokens are common in installed rows.

## TP-05: Line-break delimiters

`0x00D34DC0` picks the delimiter string by the language index
([language index](sqwt-form-locale-resolution.md)). STATIC.

| Index | Pointer cell | String |
| --- | --- | --- |
| 1, 2 | `0x0130E7A4` | Space and hyphen |
| 3 | `0x0130E7A0` | Space |
| Other | `0x0130E7A8` | Empty |

A non-empty string selects the backward search `0x00CC0080`. It breaks at a
delimiter or at a code point above `0xFF` and returns -1 when it finds
neither. An empty string selects the word list rules at `0x00CC0100`
(`0x00CC0396`). STATIC. How the pointer reaches the processor, and the English
case in a widget, are in
[default English bitmap fit](sqwt-tab-scroll-text-parts.md#default-english-bitmap-fit).

## Reproduction bounds

| Purpose | Ranges and data |
| --- | --- |
| Icons | `0x00CC1030..0x00CC11A6`, `0x00CC11B0..0x00CC13DA`, `0x004B6670`, `0x00CA2170` |
| Re-emit | `0x00C9F200`, `0x00CB26A0..0x00CB2736`, `0x00CB2210`, `0x00CB2610` |
| Page break | `0x00CC0DB0..0x00CC0DE5`, `0x00C9A450` |
| Substitutes | `0x00CB2407..0x00CB2438`, `0x00CC003C..0x00CC005A`, `0x00CC031B..0x00CC039B` |
| Delimiters | `0x00D34DC0..0x00D34DE1`, `0x0130E7A0..0x0130E7AB`, `0x0111066C`, `0x01110670`, `0x00CC0080..0x00CC00F4` |

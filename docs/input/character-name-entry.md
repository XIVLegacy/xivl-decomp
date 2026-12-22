# Character and retainer name entry

This page records what the bootup name text boxes let a player type, what the
client checks before it queues a name request, and the name change dialogs.
Server-side name rules are not observable here. The request route from name
confirmation is under
[draft world and registration requests](sqwt-creation-menu-pointer.md#draft-world-and-registration-requests),
and error replies are under
[lobby reply errors](../net/lobby-reply-error-classification.md).

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The `ghidra` CLI supplied decompilation,
disassembly and cross references, and `config/ffxivgame.vtable_slots.jsonl`
supplied class slots. String rows were decoded from an installed
`xtx/_text_ui` English sheet. No client ran.

Tiers are STATIC (read from instructions or data), INFERRED (a stated join)
and UNKNOWN.

`0x004B68B0` returns true when the language id at `+0x20` is 4 or 5. Those ids
are `chs` and `cht` in the
[text command parser](text-command-parser.md). The rules below split on it.

## Text box filter

STATIC. `0x00860280(text, max, chinese)` rewrites a name box after a text
change. When `chinese` is zero it works byte by byte over the first `max`
bytes of the text:

- byte 0 is uppercased when it is `a` to `z`,
- every later byte is lowercased when it is `A` to `Z`,
- a byte that is then outside `A` to `Z` and `a` to `z` becomes NUL,
- byte `max` becomes NUL.

The first NUL ends the string. A space, digit, apostrophe, hyphen or any
non-ASCII character therefore cuts the name at that point.

| Box | Change handler | `max` | `chinese` zero rule |
| --- | --- | ---: | --- |
| `TextBox_CharaMake_1` (forename) and `_2` (surname), bound by `NamePhase` `0x0086BE80` | `0x00866360` | 15 | As above |
| `TextBox_Input_Name` and `TextBox_Input_FamilyName`, bound by `NameChangeInputLoader` `0x008DA6A0` | `0x008DA520` | 15 | As above |
| `TextBox_Input_Name`, bound by `Retainer::RetainerNameChangeInputLoader` `0x0088A750` | `0x00889C30` | 24 | As above |

With `chinese` nonzero the two creation and rename handlers pass `max` 31, the
retainer handler still passes 24, and `0x00860280` ignores `max`. It calls
`0x00860220` instead. That routine counts display width, where a code point
above `0xFF` counts 2 and any other counts 1, and truncates the text before the
code point that takes the width past 16. It does not change case.

STATIC. `0x00860350` also sets the box properties
`InputMethod.SqwtInputAllowedChars` to `Alphabet` and `InputMethod.AcceptChars`
to a range list. The list begins `A-Z a-z 0-9 0x2d 0x3f 0x5f`, continues with
kana, fullwidth Latin and digits, Greek and Roman numeral ranges, and then CJK
ranges. `NamePhase` calls it for the forename box and `NameChangeInputLoader`
for `TextBox_Input_Name`, in both cases only for `chs` and `cht`. Those are its
only two callers.

Other limits that a form or template property could put on these boxes were not
checked.

## Creation confirmation

STATIC. `0x00868DD0` (`NamePhase` slot 20) passes the forename and surname
lengths to `0x00866500`. `0x00445E50` supplies each length as a count of UTF-8
code points.

| Case | Row | English text |
| --- | ---: | --- |
| Both lengths zero | 100465 | Please input both a given name and surname containing 3-15 characters. |
| Forename under the minimum, or surname under 3 | 100466 | Same text |

The forename minimum is 3, or 2 for `chs` and `cht`. The validator sets the
surname length to 3 for `chs` and `cht` before testing it. It has no upper bound
test. The upper bound comes from the filter.

For `chs` and `cht` only, `0x00868DD0` first calls `0x008601B0` on the
forename. It fails, with row 100465, unless the display width is 3 to 16
inclusive and the first code point is not `-`, `?` or `_`. A two code point
forename of two wide characters passes both tests.

STATIC. The submitted name is the forename, one ASCII space and the surname
(`0x00862080`, fields `+0x84` and `+0xD8` of the draft, separator at
`0x0104B988`).

### Placeholder surname

STATIC. For `chs` and `cht`, `0x00866100` (`NamePhase` slot 6) and
`0x008D9F10` (`NameChangeInputLoader` slot 6) set the surname to the string
`!!!` at `0x0104B208`. The name sent therefore ends in ` !!!`. Character select
(`0x00884CB0`), the creation decision summary (`0x008689D0`) and the delete
confirmation (`0x00889070`) pass that placeholder to the replace routine
`0x0067AC00` with an empty or constant replacement, which removes it from the
displayed name (INFERRED for the replacement value).

### Name list confirmation

STATIC. `0x0086A220` takes the `TextBlock_List_Name` text of a list item,
splits it on space, CR, LF and TAB, and passes the first two parts to
`0x00866500`. It does not call the letter filter. `NameSelectionLoader` builds
that list (`0x0086C200`).

INFERRED: this is the FINAL FANTASY XI name import, which rows 100276 to 100282
describe. Row 100276 says an imported name takes the old world name as its
surname.

## Character rename dialog

STATIC. `NameChangeInputLoader` confirms through `0x008DA290`.

1. It applies the two length rows above, with the same minimums. It does not
   call the `chs` width and first character test.
2. It asks Yes or No with row 100287, `Change character name to X?`.
3. Yes (`0x008DA1E0`) queues bootup command 10 with mode bytes `+0x68` 1 and
   `+0x69` 0. That arm (`0x006B0CB2..0x006B0D74`) calls `0x004DFDF0`, which
   sets character-modify action 3.
4. The completion callback `0x008DA0F0` treats a negative result as failure.
   When the low 31 bits are nonzero it shows row 100275, `That name is not
   available.` with `Error Code:` and those bits, and returns to input. A
   negative result with zero low bits shows nothing.
5. A nonnegative result closes the dialog and calls `0x0088BB00`, the routine
   that character selection uses to log a character in.

INFERRED: a successful rename continues into login without another pick.

What opens this dialog is on the
[character select restrictions](../resource/character-select-restrictions.md)
page.

## Retainer name dialog

STATIC. The confirm handler `0x0088A320` needs at least 3 code points, or 2 for
`chs` and `cht`. A shorter name shows row 6611, `Names must be between 3-24
characters.` Otherwise it asks row 100194, `Change your retainer's name to X?`.
The answer callback `0x00889D00` queues bootup command 10 with `+0x68` and
`+0x69` both 1. That arm calls `0x004DFF10` at `0x006B0CF9`, which sets action
6.

## Open items

- What a server accepts or rejects, including reserved words.
- Whether any form property limits input length further.
- The `chs` text of the rows above.

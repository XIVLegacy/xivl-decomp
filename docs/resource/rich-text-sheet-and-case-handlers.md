# Rich-text sheet and case handlers

The rich-string formatter `FUN_00CB2760` expands the `0x02` tokens of a text
row through a handler vector. This page records which token ids have a
handler, how the six integer comparison leads order their operands, and what
five handlers do: `0x24` prints an integer as two decimal digits, `0x25`
prints an integer as base 60 groups, `0x28` reads a cell of a named sheet,
`0x2B` capitalizes the first letter of a string and `0x2D` capitalizes every
word. It records the number handlers `0x21`, `0x23` and `0x26`, the string
handlers `0x2A`, `0x2C` and `0x2F`, the return contract of `0x2E`, the operand
rules of the expression decoder and its text to integer conversion. It also records the time operand leads, the handler `0x07` that sets
their value and the Rapture update that refreshes them. The handlers
`0x08`, `0x09`, `0x20` and `0x29` stay with
[Sqwt plain text reference lookup](sqwt-plain-text-reference-lookup.md),
SQTP-04 and SQTP-06, and
[Rich-string entry count controls](rich-string-entry-counts.md). The colour
handlers are in [Rich-text colour tokens](rich-text-colour-tokens.md).

This page does not establish a sheet other than the ones named below or any
rendered text. Nothing here was executed. The processor side of the tokens is
in [Text processor tokens and line breaks](text-processor-tokens.md), and the
noun handlers `0x30` to `0x34` are in
[Noun processors](noun-processors.md).

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | `ghidra-cli 0.2.2` disassembly, decompilation as a lead and memory reads of vtables and literals |

All addresses are VA. Subtract `0x00400000` for RVA. Executable size and
SHA-256 were checked first. Every instruction-level claim was read from the
disassembly and every table cell from the executable's data. This was static
analysis, without client execution.

Evidence labels:

- STATIC: read directly from instructions or data at the cited address.
- INFERRED: a reading that joins static facts with a convention. The join is
  stated.
- UNKNOWN: not established.

Installed-data observations are marked as such. They give token ids, operand
kinds and counts from the installed `xtx` sheets and carry no row text.

## RT-01: Handler vector

The TextModule constructor `FUN_00CA0390` (`0x00CA0390..0x00CA0898`) stores
thirty handler thunks into the vector at decoder `+8`, each after a bounds
guard against the vector size. Each thunk is two instructions,
`MOV EAX,[ECX]` and `JMP [EAX+offset]`. The decoder vtable is `0x01108ECC`
(SQTP-04), so the handler is the dword at `0x01108ECC` plus the offset.
STATIC.

| Code | Thunk | Offset | Handler |
|---|---|---|---|
| `0x07` | `0x00B24200` | `+0x04` | `0x00C9EFC0` |
| `0x08` | `0x00A53E30` | `+0x08` | `0x00C9F000` |
| `0x09` | `0x00B24230` | `+0x0C` | `0x00C9F140` |
| `0x11` | `0x00A53E20` | `+0x14` | `0x00C9F1C0` |
| `0x12` | `0x00CA1600` | `+0x18` | `0x00C9F1E0` |
| `0x13` | `0x00B241D0` | `+0x20` | `0x00C9F270` |
| `0x14` | `0x00B24210` | `+0x24` | `0x00C9F2C0` |
| `0x15` | `0x0059BD10` | `+0x28` | `0x00C9F310` |
| `0x18` | `0x00B24220` | `+0x34` | `0x00C9F330` |
| `0x1E` | `0x00B24240` | `+0x1C` | `0x00C9F200` |
| `0x20` | `0x00A4B0F0` | `+0x50` | `0x00C9F350` |
| `0x21` | `0x008F70A0` | `+0x54` | `0x00C9F440` |
| `0x22` | `0x008F70C0` | `+0x58` | `0x00C9F530` |
| `0x23` | `0x008F7080` | `+0x5C` | `0x00C9F670` |
| `0x24` | `0x00A4B100` | `+0x60` | `0x00C9F760` |
| `0x25` | `0x008E6320` | `+0x64` | `0x00C9F850` |
| `0x26` | `0x008F70D0` | `+0x68` | `0x00C9F990` |
| `0x28` | `0x00CA1590` | `+0x6C` | `0x00CA0E20` |
| `0x29` | `0x00CA15B0` | `+0x70` | `0x00C9FAB0` |
| `0x2A` | `0x00CA15D0` | `+0x74` | `0x00C9FB60` |
| `0x2B` | `0x00A4B120` | `+0x78` | `0x00C9FC20` |
| `0x2C` | `0x00A4B0D0` | `+0x7C` | `0x00CA01C0` |
| `0x2D` | `0x00A4B110` | `+0x80` | `0x00C9FD50` |
| `0x2E` | `0x00CA15E0` | `+0x84` | `0x00C9FEF0` |
| `0x2F` | `0x00A4B130` | `+0x88` | `0x00C9FE30` |
| `0x30` | `0x00A4B0E0` | `+0x8C` | `0x00CA1340` |
| `0x31` | `0x00CA15C0` | `+0x90` | `0x00CA1370` |
| `0x32` | `0x00CA15F0` | `+0x94` | `0x00CA13A0` |
| `0x33` | `0x00CA1610` | `+0x98` | `0x00CA13D0` |
| `0x34` | `0x00CA15A0` | `+0x9C` | `0x00CA1400` |

The operands and output of handler `0x25` are in RT-05. Handlers `0x21`,
`0x23` and `0x26` are in RT-11, `0x2A`, `0x2C` and `0x2F` in RT-12 and `0x2E` in
RT-13.

The vector holds `0x37` zero-initialized entries (the entry count page), so
every other code below `0x37` has a null entry. The ids `0x10`, `0x16`, `0x19`,
`0x1A` and `0x1D` occur in installed rows and are among them.

For a null entry, `FUN_00CB2760` at `0x00CB27FD..0x00CB2813` decodes the
length expression with `FUN_00CB2D50` and copies the token whole to the output.
The copied length is the length width plus the declared payload length plus 3
(`0x00CB281C`), counted from the `0x02` byte. The output therefore carries
`0x02`, the code, the length, the payload and `0x03` unchanged. STATIC.

INFERRED. A later consumer of the formatted bytes interprets such a token. A
text row that holds one of those ids is not plain text after formatting.
[Rich-text colour tokens](rich-text-colour-tokens.md) records one such consumer.

## RT-02: Integer comparison leads

`FUN_00CB2D50` takes a lead from `0xE0` to `0xE5` at `0x00CB2E86` (`CMP AL,0xE0`)
and decodes two operands after it. `FUN_00CB2560` gives the string kind to the
leads `0xEA`, `0xEB` and `0xFF` and the integer kind to every other lead, and
the operand is then read by `FUN_00CB2AE0` or `FUN_00CB2D50`. The first
operand is stored at stack offset `+0x1C` and the second at `+0x20` of the
frame base at the join `0x00CB2F73..0x00CB2F7B`. The jump at `0x00CB2F8E`
indexes the dword table `0x00CB3218` by the lead minus `0xE0`.
STATIC.

When both operands are integers, `CMP EAX,ECX` compares the first operand
(`EAX`) with the second (`ECX`), and the flag byte is written to the output
dword at `0x00CB3071`.

| Lead | Table cell | Target | Condition | Result is 1 when |
|---|---|---|---|---|
| `0xE0` | `0x00CB3218` | `0x00CB2F95` | `SETGE` at `0x00CB2F9D` | first >= second |
| `0xE1` | `0x00CB321C` | `0x00CB2FBD` | `SETG` at `0x00CB2FC5` | first > second |
| `0xE2` | `0x00CB3220` | `0x00CB2FE5` | `SETLE` at `0x00CB2FED` | first <= second |
| `0xE3` | `0x00CB3224` | `0x00CB3007` | `SETL` at `0x00CB300F` | first < second |
| `0xE4` | `0x00CB3228` | `0x00CB3029` | `SETZ` at `0x00CB3031` | first == second |
| `0xE5` | `0x00CB322C` | `0x00CB304B` | `SETNZ` at `0x00CB3053` | first != second |

The comparisons are signed. Operand kinds that differ are converted before the
compare (`0x00CB2F3B..0x00CB2F6D`). When the first operand has kind value 1,
`0x00CB2F42..0x00CB2F56` passes its string and a second argument of 0 to
`0x004555A0`, stores the result in the first integer slot and sets the kind to
0. Otherwise `0x00CB2F5A..0x00CB2F6D` passes the second operand's string with
the same 0 and stores the result in the second integer slot. Either way the
integer table above then runs, so the string operand is compared as an integer.
Reading kind value 1 as the string kind is INFERRED from that use. The
conversion and the radix that the argument 0 selects are in RT-10.

Two string operands go to `0x00446EC0` (`0xE0`), `0x00446F20` (`0xE1`),
`0x00446E90` (`0xE2`), `0x00446EF0` (`0xE3`), `0x00445D20` (`0xE4`) and
`0x00445DB0` (`0xE5`). Ordering rests on `0x00445B70`, which compares byte by
byte with both bytes sign-extended (`0x00445B86..0x00445B8E`). A byte from
`0x80` up therefore orders before every ASCII byte. STATIC.

The leads `0xE6` and `0xE7` also pass the `0xE0` test and consume two operands.
The jump is taken only for the lead minus `0xE0` up to 5, so neither writes the
output dword. STATIC.

The supplied-argument lead `0xE8` and the one-based index rule are SQTP-04. An
`0xE8` over a literal is a legal operand of every lead in the table.

## RT-03: Handler 0x28, named-sheet text

Handler `FUN_00CA0E20` (`0x00CA0E20..0x00CA0FF3`) decodes, in payload order:

1. A string expression with `FUN_00CB2AE0` in mode 1 at `0x00CA0E95`. It is the
   sheet name.
2. An integer expression with `FUN_00CB2D50` at `0x00CA0EB1`. It is the row.
3. An integer expression with `FUN_00CB2D50` at `0x00CA0ECE`. It is the field.
4. Every remaining payload byte through `FUN_00CB3480` at `0x00CA0F0C`. That
   routine loops while the cursor is below the payload end. It decodes each
   expression as an integer with mode 0 and, when that consumes nothing, as a
   string with `FUN_00CB2AE0` mode 0. It appends one tag 0 or tag 1 variant per
   expression to a local container. An empty remainder appends nothing.

It then calls virtual `+0x0C` of the outer TextModule (`[EBP-4]`, the table
`0x01108F70`) at `0x00CA0F4C` with the name, row, field, that container and a
local output string. The target is `FUN_00CA0930`. On a return of 1
(`0x00CA0F4E`) it appends the local output to its own output with
`FUN_00447C80` at `0x00CA0F5F` and returns the accumulated expression width at
`0x00CA0F9D`. STATIC.

`FUN_00CA0930` is the lookup SQTP, Concrete lookup and loaded-schema condition,
describes. The table is the sheet found by name through TextModule `+0x30`
virtual `+4`, the row is read through virtual `+0x18`, and the supplied field is
a logical field that `FUN_00CAF330` maps to a physical column. A field whose
mapped type is `str` (type code `10`) goes to TextModule virtual `+8`, which
formats the cell with the container above as its argument vector. The cell does
not see the argument vector of the row that holds the `0x28` token. STATIC for
the call and INFERRED for the cell formatting, which SQTP-04 already carries.

The stack arguments of `FUN_00CA0930` are the name at `[ESP+0x418]`, the row at
`[ESP+0x41C]` and the field at `[ESP+0x420]` (`0x00CA0966..0x00CA099B`). A
negative field calls virtual `+0x20` of the sheet with the field complemented,
and a field of exactly `0xFF` calls virtual `+0x1C` (`0x00CA09A5..0x00CA09CC`).
Any other field goes to the type query directly. The `+0x1C` branch reads the
sheet's default column
([LogControl ordinary text lookup](logcontrol-text-lookup.md#default-column-configuration)).
The `+0x20` branch indexes the column list that the sheet's `TABLE` parameter
builds ([Text command parser](../input/text-command-parser.md)).

The lookup keeps its result in `EDI`, which is zero from `0x00CA0971`. A null
sheet (`0x00CA0979`) or a null row (`0x00CA0995`) jumps to the return at
`0x00CA0DD8` with that zero. A type code of 0 or above 10 (the result minus 1 is
above 9, `0x00CA09D9..0x00CA09DF`) returns `-1` from `EBX` (`0x00CA0DCD`). The
handler `0x28` appends nothing for any return other than 1 (`0x00CA0F4E`) and
returns zero from the no-append exit (`0x00CA0FA1..0x00CA0FF1`). The formatter
treats a zero from any handler as failure. It frees its output buffer and
returns false (`0x00CB2940..0x00CB2942`, `0x00CB2AB4..0x00CB2AC5`), so a
missing sheet, a missing row or an unmapped type fails the whole row. STATIC.
The type query has no guard for an undeclared logical field.
[Default column configuration](logcontrol-text-lookup.md#default-column-configuration).

### Failure of a pending SQWT text reference

On the selected string field path, the call through TextModule `+8`
at `0x00CA0A1C` returns the formatter result. The adapter at
`0x00CA1D52..0x00CA1D5D` normalizes the result's low byte to Boolean.
The lookup copies it to `EDI` at `0x00CA0A1E` and returns it in `EAX`
at `0x00CA0DD8`. The pending SQWT consumer's lookup call at
`0x004CEEBE` therefore returns zero after a nested string formatter
failure, just as it does after a missing top-level row. STATIC, on the
selected TextModule route in
[Sqwt plain text reference lookup](sqwt-plain-text-reference-lookup.md#concrete-lookup-and-loaded-schema-condition).

The consumer records the nonzero comparison at `0x004CEEC0..0x004CEEC2`.
At `0x004CEF48..0x004CEF4D`, zero branches to the iterator advance at
`0x004CEDC7`. This branch leaves the pending record queued and skips its
property assignment and node erasure. The existing property retains its
value. STATIC, conditional on the selected text property path.

### Installed sheet observation

The installed `xtx/text_jobName` definition (resource `0x0B450269`,
`xivl-client-data:manifests/sheet_inventory.csv`) has one definition per
language, and each lists its own logical fields in physical order:

| Language | Logical fields | Types |
|---|---|---|
| `ja` | `0` | `str` |
| `en` | `1` to `5` | `str`, `str`, `s8`, `s8`, `str` |
| `de` | `6` to `11` | six `str` |
| `fr` | `12` to `20` | nine `str` |
| `chs` | `21` | `str` |

The field literal of each `0x28` token in `xtx/_text_ui` row 231 names a field
of the definition for the language of that row's column: `0`, `1`, `6` and `16`
for `ja`, `en`, `de` and `fr`. Installed data observation, STATIC for the
schema.

Across the whole installed `en` table the two most frequent `0x28` operand
shapes are a literal sheet name, the supplied integer 1 and a literal field (63
of 164 tokens, for the fields 1 and 2), and a literal name, a nested `0x28`
token as the row and a literal field (21 tokens). The second shape puts a string
expression where the row decoder expects an integer. `FUN_00CB2D50` mode 1 then
decodes it as a string and converts it with `FUN_004555A0` (`0x00CB315A..0x00CB31B0`),
by the rules in RT-10.

## RT-04: Handlers 0x2B and 0x2D, capitalization

Both handlers decode one string expression with `FUN_00CB2AE0` mode 1
(`0x00C9FC8C` and `0x00C9FDB5`), call `FUN_00445220` on the decoded string, and
append the string with `FUN_00447C80`. A zero decode width appends nothing.

Handler `0x2B` first skips tokens at the head of the decoded string. While the
byte is `0x02` it decodes the length with `FUN_00CB2D50` and steps over
`0x02`, the code, the length bytes, the payload of the decoded length and `0x03`
(`0x00C9FCA6..0x00C9FCD2`). The payload is skipped by adding the decoded length
value, and the `0x03` by the added 1. The count of skipped bytes is the start
index. STATIC.

Both handlers read the language through TextModule decoder `+0x2C`, virtual
`+0x18` (`0x00C9FCD4..0x00C9FCDC`, `0x00C9FDC0..0x00C9FDC8`). That target is
`FUN_00C98150`, which returns ExcelModule `+0x14`, the language number of SQTP,
Default table and named language fields. STATIC.

| Handler | Pushes before the call | Meaning |
|---|---|---|
| `0x2B` | `0x00C9FCEE..0x00C9FCF4` | word-start gating 1, all words 0, French flag set when the language is 3, exception list null, start index as computed |
| `0x2D` | `0x00C9FDE3..0x00C9FDEB` | word-start gating 1, all words 1, French flag set when the language is 3, exception list `0x01108EA4` when the language is 1 and null otherwise, start index 0 |

The pushes are in right-to-left order, so the first push is the last
parameter. The exception pointer follows from `0x00C9FDCC..0x00C9FDD7`
(`SUB`, `NEG`, `SBB`, `NOT`, `AND 0x01108EA4`), which gives the pointer for a
language of exactly 1. STATIC.

`FUN_00445220` (`0x00445220..0x004453A5`) walks the string in place. It reads
one byte per step and keeps a word-start flag that is true at the start
(`0x0044522D`) and after a space (`0x0044537C..0x0044537E`). Its first
parameter is the word-start gating and both handlers pass 1:

- The end bound is the start index plus 1 unless the all-words parameter is
  set, in which case it is the string size (`0x00445231..0x0044523B`).
- With the gating set, only a word start changes a byte
  (`0x00445250..0x00445265`).
- A byte from `a` to `z` becomes the byte minus `0x20` (`0x0044526B..0x00445271`
  and `0x004452C5..0x004452CA`). With an exception list, the byte is left alone
  when any entry matches by prefix. An entry is a pointer and a length, the list
  ends at a zero length, and the compare is `_strncmp` over the entry length
  (`0x00445273..0x004452B4`).
- A UTF-8 lead `0xC3` whose next byte is `0xA0` to `0xB6` or `0xB8` to `0xBE`
  has that next byte lowered by `0x20` (`0x004452D1..0x004452E9`,
  `0x00445396..0x0044539B`). When the French flag is set and the position is a
  word start, a next byte `0xA0` to `0xA5` replaces the lead with `A`, `0xA8`
  to `0xAB` with `E`, `0xAC` to `0xAF` with `I`, `0xB2` to `0xB6` with `O` and
  `0xB9` to `0xBC` with `U`, and the second byte is removed by shifting the tail
  left and lowering the size by 1 (`0x004452F3..0x0044536F`). Other accented
  bytes are left alone in that case.
- The lead `0xC5` followed by `0x93` becomes `0xC5 0x92` (`0x0044539D` onward).

The exception list at `0x01108EA4` holds the entries (`0x01108E78`, 3) and
(`0x01108E70`, 4), then a zero length. The strings are `of ` and `the `, each
with a trailing space (data reads at those addresses). STATIC.

The end bound of an all-words walk is read once, before the loop. After a
French accent removal the size shrinks and the bound does not, so the walk
reads past the new end. What it reads there is UNKNOWN. A single-position walk
ends at the first step and is unaffected.

Installed data observation. Across the `en` table the first operand of `0x2B`
is a nested `0x28` token in 13 of 14 tokens, and of `0x2D` in 6 of 9. Row 231
uses `0x2B` for the class name and `0x2D` for a second class name in `en`, and
`0x2B` alone in `fr`. The `de` and `ja` rows use neither.

## RT-05: Handler 0x25, base 60 groups

Handler `FUN_00C9F850` (`0x00C9F850..0x00C9F988`) decodes, in payload order:

1. An integer expression with `FUN_00CB2D50` in mode 1 at `0x00C9F8B1`. It is
   the value.
2. A string expression with `FUN_00CB2AE0` in mode 1 at `0x00C9F8E1`, from the
   cursor advanced by the first width (`0x00C9F8D1`). It is the separator.

A zero width from either decode returns zero with nothing appended
(`0x00C9F8BA`, `0x00C9F8EA`, `0x00C9F95F`). RT-03 records that the formatter
treats a zero from a handler as failure. Otherwise the handler calls
`FUN_00454ED0` at `0x00C9F902` with a local output string, the value, the
constant 10, mode 4 and the separator, in parameter order. It appends the local
output with `FUN_00447C80` at `0x00C9F91B` and returns the sum of the two widths
(`0x00C9F924`). STATIC.

`FUN_00454ED0` takes the mode dispatch when its third argument is a multiple of
10 (`0x00454EF6..0x00454F1A`). It reads the separator characters through
`FUN_00445210` at `0x00454F20` and indexes the table `0x00455380` by the mode
minus 1 (`0x00454F2A..0x00454F3E`). The cell for mode 4 is `0x00455151`, which
does not read the third argument again and behaves as follows:

- A negative value sets a sign flag and is negated (`0x00455154..0x0045515D`).
- A result that is not above zero prints `0%s00` (`0x00F677A8`) with the
  separator and no sign (`0x0045515F..0x00455161`, `0x0045519A..0x004551AD`).
  This covers zero and `0x80000000`, which stays negative after `NEG`.
- Any other magnitude is split by repeated division by 60 into 16-bit groups,
  least significant first, with a loop bound of 8 groups
  (`0x00455163..0x00455194`).
- Exactly one group prints `%s0%s%02d` (`0x00F677B4`) with the sign, the
  separator and the group (`0x004551B2..0x004551DA`).
- Two or more groups print `%s%d` (`0x00F677C4`) with the sign and the top group
  (`0x004551DF..0x00455209`). Each lower group, in descending order, is then
  printed with `%s%02d` (`0x00F677CC`) and the separator, and appended
  (`0x0045520C..0x00455270`).
- The sign is `-` when the flag is set (`0x00F677B0`, `0x00F677C0`) and an empty
  string otherwise (`0x00F6776F`, `0x00F67775`).

Each print goes through `0x009D4F08`, the one-group print at the shared call
`0x00455347`. The common exit passes the text buffer and the length word at
`0x00F67298` to `0x00447260` with the output string as `this`
(`0x0045534F..0x00455361`). STATIC.

INFERRED. Base 60 groups joined by a separator have the shape of a duration
display. The join rests on the divisor 60 alone. The unit of the value and the
separators that installed rows supply are not traced. UNKNOWN.

## RT-06: Time operands and handler 0x07

The integer decoder `FUN_00CB2D50` answers the operand leads `0xD8` to `0xDF`
as follows through the jump table at `0x00CB3230` (`0x00CB30A4..0x00CB3141`). STATIC.

| Lead | Value |
| --- | --- |
| `0xD8` | The result of `0x004E36A0` modulo 1000, the millisecond of the current UTC second |
| `0xD9` to `0xDC` | The dwords at `0x01378630`, `0x01378634`, `0x01378638` and `0x0137863C` |
| `0xDD` | The dword at `0x01378648` plus 1 |
| `0xDE` | The dword at `0x01378640` plus 1 |
| `0xDF` | The dword at `0x01378644` plus 1900 |

`0x004E36A0` calls `GetSystemTime`, converts the result and 1970-01-01 with
`SystemTimeToFileTime` and divides the difference down to Unix milliseconds.
STATIC. `0xD8` does not read the snapshot below.

`FUN_00D35460` takes a time value, uses the current time when the value is 0,
converts it with the C library local time routine and stores the fields from
`0x01378630` on in `struct tm` order. The leads `0xD9` to `0xDF` are therefore
the second, minute, hour, day of month, weekday from 1, month from 1 and year
of that local time. Its two callers are the handler `0x07` (`0x00C9EFC0`), which
passes its decoded integer operand, and `0x004B3C50`, which passes 0 at
`0x004B3C94` and is reached through the table cell `0x00F8CC20`. STATIC.

### Time snapshot refresh

`0x004B3C50` is slot 1 of the `Application::Rapture` secondary vtable `0x00F8CC1C`,
the Rapture update (see [Application hierarchy](application-hierarchy.md)). The call
at `0x004B3C94` is its first call, ahead of the network call at `0x004B3CCC`
and of the call at `0x004B3DD4` that enters `0x004DAA10`, from which the
[Lua tick](https://github.com/XIVLegacy/xivl-client-structs/blob/5213a74289d964c60aea1856b3a7082059f99a7b/manifests/scene_tick_chain.json)
`0x004DA680 -> 0x00578970` runs. STATIC. So the snapshot a Lua call reads
through the leads `0xD9` to `0xDF` was taken at the start of the same update
call. STATIC for that route into the VM. Any other route into the VM is not
enumerated. UNKNOWN.

The routine `0x00D35460` reads the clock with `0x009D5725`, a `_time64` body that
calls `GetSystemTimeAsFileTime`, when its argument is 0. It converts the
value with `0x009D9941`, whose body `0x009D967C` calls `___tzset`, reads
`__get_timezone` and `__get_dstbias`, subtracts the zone and tests
`__isindst`. That is the C library local time conversion, not a UTC one. STATIC.
It copies the nine dwords of the result to `0x01378630` through `0x01378650`
(`0x00D35493`, `0x00D354A0`, `0x00D354AD`, `0x00D354BA`, `0x00D354C5`) and
leaves them as they were when the conversion returns null
(`0x00D3548D`). STATIC. The x-refs of `0x01378630`, `0x01378638`, `0x01378640`
and `0x01378648` list no store outside `0x00D35460`, and the callers above are
its only callers.

The update is not tied to a frame rate. The loop at `0x00403930` calls
`0x004014B0` while it returns nonzero (`0x00403932`, `0x00403937`). That
routine takes one window message when one is pending. Otherwise, or after
eight messages in a row, it calls the Rapture update through the object's `+0x34`
vtable slot 1 (`0x004015A2`, see
[Timer and icon recast inputs](sqwt-timer-icon-recast-inputs.md)). STATIC. The
leads therefore hold the local time of the latest update call. The update rate
against rendered frames stays UNKNOWN, as the
[command parameter consumer](sqwt-command-parameter-consumer.md) page records.

Installed-data observation: `worldMaster` row 25304, the text of the `/clock`
command, reads these leads in its `ja`, `en`, `de`, `fr` and `chs` cells. The
`en`, `de` and `fr` cells hold no `0x07` token, nested payloads included. The
`ja` cell holds two, with the operand bytes `E8 04` and `E8 06`. The `chs` cell
holds three, with `E8 04`, `E8 06` and `E8 08`. Read with
[SQTP-04](sqwt-plain-text-reference-lookup.md#sqtp-04-supplied-argument-selectors-and-output-handlers)
and the literal rule of
[SQTP-05](sqwt-plain-text-reference-lookup.md#sqtp-05-bounded-framing-and-reference-encoding),
these operands select supplied arguments 3 and 5 in `ja`, and 3, 5 and 7 in
`chs`, counted from one. In those two cells the leads after a `0x07` token
follow the value that token set, and the leads before the first one follow an
earlier write.

Installed-data observation, no row text: the `en` cell holds 4 `0x08`, 2
`0x09`, 3 `0x10`, 7 `0x20` and 2 `0x24` tokens, nested payloads included. It
reads the leads `0xD9`, `0xDA`, `0xDB` (three
times), `0xDC`, `0xDD`, `0xDE` and `0xDF` once each, the comparison lead `0xE3`
three times and `0xE8` over the supplied arguments 2, 4 and 6. The `de` and `fr`
cells read the same arguments, and the `fr` cell compares with `0xE4` where the
others use `0xE3`. The `/clock` clause supplies six values
(`xivl-client-scripts:docs/text-command-clause-census.md`, "Chat, help, clock and log").
The `en` cell therefore prints the local time and date from the leads, then two
`hours:minutes` pairs from the clause's fourth and second and its sixth and
second values, and reads neither the first nor the third nor the fifth.
Installed-data observation, no row text: in the installed `worldMaster` sheet,
scanning row ids 0 to 69999 of the `en`, `ja`, `de` and `fr` cells for the
leads `0xD9` to `0xDF` finds row 25304 alone. The scan covers no other sheet
and no `chs` cell.
The cell turns the hour lead `0xDB` into a 12 hour clock with a `0x08` token
whose then branch is a `0x09` switch of 23 integer operands, 1 to 12 and then 1
to 11, and whose else branch is the literal 12. It compares the same lead with
12 for the morning and afternoon marks. The weekday lead `0xDD` selects one of
the seven string operands of a `0x09` token.

## RT-07: Handler 0x24, two digits of a remainder

Handler `FUN_00C9F760` (`0x00C9F760..0x00C9F845`), the cell of thunk `0x00A4B100`
at decoder `+0x60`, decodes an integer expression with `FUN_00CB2D50` in mode 1
at `0x00C9F7B7`. A zero width returns zero with nothing appended
(`0x00C9F7BE..0x00C9F7C0`). Otherwise it builds an empty string with
`0x00445CF0` and calls `FUN_00454ED0` at `0x00C9F7E5` with the local output
string, the value, the constant 10, mode 3 and that string, in parameter order
(`0x00C9F7CB..0x00C9F7D4`). It appends the output with `FUN_00447C80` at
`0x00C9F805` and returns the operand width in `EAX` (`0x00C9F81E`). STATIC.

The mode dispatch of `FUN_00454ED0` and its table `0x00455380` are in RT-05. The
cell for mode 3 is `0x00455120`, the third entry of the table. It reads the
value, divides it by 100 with the signed magic multiply `0x51EB851F` and an
arithmetic shift of 5, adds the sign bit to truncate toward zero, multiplies by
`0x64` and subtracts from the value (`0x00455120..0x00455137`). It prints the
remainder with the format `%02d` at `0x00F677A0` through `0x009D4F08`
(`0x00455139..0x00455144`) and jumps to the common exit `0x0045534F`. It does
not read the separator string. STATIC. So the handler prints the C remainder of
the value by 100, with at least two digits, and a negative value prints a sign
and its digit. The `en` cell of `worldMaster` row 25304 passes the minute and
second leads, which hold 0 to 59, so it prints two digits for each.

## RT-08: Integer operand of a string decode

`FUN_00CB2AE0` takes a flag as its fourth stack argument, pushed as 1 by the `0x09` handler `FUN_00C9F140`
at its call `0x00C9F1AC` (`0x00C9F1A3`). A string operand `0xFF`, a supplied
string `0xEA` and a global string `0xEB` are decoded as strings. When the flag
is set and none of them consumed the operand (the cursor test at `0x00CB2C99`),
the routine decodes the operand as an integer with `FUN_00CB2D50` in mode 0
(`0x00CB2CA8..0x00CB2CB3`) and prints it with `FUN_00454ED0` with the constants
10 and 0 at `0x00CB2CCF..0x00CB2CE8`. Those are the constants of the decimal
conversion that [SQTP-06](sqwt-plain-text-reference-lookup.md#sqtp-06-selected-signed-decimal-conversion)
records for handler `0x20`. STATIC for the call and its constants. The
conversion itself is read there. So an integer literal that stands as a choice
of a `0x09` switch prints as the decimal digits of its value, which is what the
`en` cell of `worldMaster` row 25304 relies on for the 12 hour clock of RT-06.

## RT-09: Expression operand rules

These rules apply to every operand that `FUN_00CB2D50` and `FUN_00CB2AE0`
decode. STATIC.
[SQTP-04](sqwt-plain-text-reference-lookup.md#sqtp-04-supplied-argument-selectors-and-output-handlers)
covers the supplied-vector leads `0xE8` and `0xEA`, their typed accessors and
the decoder vector that `0xE9` and `0xEB` read
([Rich-text global parameter vector](rich-text-global-parameters.md)).
[SQTP-05](sqwt-plain-text-reference-lookup.md#sqtp-05-bounded-framing-and-reference-encoding)
covers the literal and packed integers, the declared token length and the
unchecked closing byte. Two further rules apply:

- Out of range, `0xE9` gives 0 as `0xE8` does (`0x00CB2E0F..0x00CB2E81`) and
  `0xEB` gives an empty string as `0xEA` does (`0x00CB2BCE..0x00CB2C00`,
  `0x00CB2C2F..0x00CB2C72`).
- The integer lead `0xEC` gives 0 and is one byte wide
  (`0x00CB2DF0..0x00CB2DF8`).

### Expression skipper

`0x00CB3290` measures an operand without evaluating it. The handlers `0x08` and
`0x09` use it
([Rich-string entry count controls](rich-string-entry-counts.md)). It does not
agree with the decoder in two cases.

- A packed integer `0xF0` to `0xFE` is measured one byte short. The case bytes
  at `0x00CB338C` and the targets at `0x00CB3378` give widths 1 to 4 where the
  decoder consumes 2 to 5.
- For a comparison `0xE0` to `0xE7`, the second operand is measured from one
  byte after its start (`0x00CB3347`). The total depends on the bytes found
  there and can still be correct.

A wrong skip can select the wrong bytes of a `0x09` switch. In a `0x08` token it
can also fail the width check at `0x00C9F10F`, which fails the row. INFERRED.

### Selector outside the case list

The `0x09` handler subtracts 1 from the selector and skips that many operands
only while the result is positive in a signed test (`0x00C9F179`). A selector of
1 or less, 0 and negative values included, takes the first case. The minimum
signed value wraps and is the exception. STATIC. There is no upper bound. One
past the last case lands on the token's `0x03`, which the string decode reads as
the literal 2 and prints. Further out reads following bytes of the row, and
landing on NUL returns 0. INFERRED from the instructions.

## RT-10: Text to integer conversion

`0x004555A0` converts a string to an integer. With radix argument 0 it takes the
radix from the start of the string (`0x0045560A..0x0045569A`): `0x` or `0X`
gives 16, `0b` or `0B` gives 2, any other leading `0` gives 8 and anything else
gives 10. STATIC.

It then reads digits from the last character toward the first and stops at the
first character that is not a digit of the radix. If that character is `-`, the
result is negated (`0x004556C9..0x0045574D`). There is no overflow check.
STATIC.

INFERRED from that loop: a string that ends in a non-digit gives 0, text before
a trailing run of digits is ignored, a `+` sign has no effect and a thousands
comma keeps only the digits after it.

A mode 1 integer decode calls this routine when the integer width is 0 and the
string decode of the same operand succeeds (`0x00CB315A..0x00CB31CD`). That
covers the string leads `0xEA`, `0xEB` and `0xFF`. The mixed comparisons of
RT-02 use it too.

## RT-11: Number handlers 0x21, 0x23 and 0x26

Each handler decodes integer operands in mode 1 and calls `0x00454ED0`.
STATIC.

| Code | Operands | Base and mode | Output |
| --- | --- | --- | --- |
| `0x21` | value | 16, mode 0 (`0x00C9F4B0..0x00C9F4C5`) | `0x%08X` (`0x00F677F0`), so a negative value prints in two's complement |
| `0x23` | value | 10, mode 2 (`0x00C9F6E0..0x00C9F6F5`) | Binary scale with a letter suffix |
| `0x26` | value, divisor | the divisor, mode 5 with an empty separator (`0x00C9FA2D..0x00C9FA44`) | Truncated quotient |

Mode 2 (`0x00455037`) splits the magnitude into groups of 10 bits, least
significant first. No group prints `0`. One group prints the sign and the
value. Otherwise it prints `%s%d.%d%c` with the sign, the top group, the next
group plus 51 divided by 102, and a suffix `K`, `M` or `G` read by group count
from `0x00F6784E`. Lower groups are ignored. INFERRED from those operations:
the printed fraction can be 10, so 2017 prints as `1.10K`, and the minimum
signed value prints `0`.

`0x26` decodes two operands only. A third expression in the payload is never
read. A divisor that is a multiple of 10 takes the mode dispatch and the mode 5
arm at `0x00455277`, which uses `IDIV`, so a divisor of 0 faults. Another
divisor takes `0x004552DF`, which rounds both integers to single precision,
divides, rounds the quotient to single precision and truncates. With the empty
separator no remainder is printed.

Installed data observation: the installed `worldMaster` sheet uses `0x26` with
the literal divisor 2.

## RT-12: String handlers 0x2A, 0x2C and 0x2F

### 0x2A, upper case

`0x00C9FB60` decodes one string and calls `0x00445220` (RT-04) with all five
parameters zero (`0x00C9FBD0..0x00C9FBDE`). STATIC. With no word-start gating
every byte is visited, so `a` to `z`, the `0xC3` letters that RT-04 lists and
`0xC5 0x93` are raised. No accent is stripped and no exception list applies.
INFERRED from the RT-04 contract.

### 0x2C, split

`0x00CA01C0` decodes a string, a separator string and a one based integer
index. A zero width from any of them returns zero. It splits with `0x0044F770`
and appends the selected part. The index minus 1 is compared unsigned with the
part count (`0x00CA0312`), so index 0 or past the end appends nothing and the
handler still succeeds. STATIC.

The separator is a set of UTF-8 characters and not a substring. `0x00446FB0`
finds the next character outside the set and `0x00446F90` the next one inside
it, so leading, repeated and trailing separators give no empty parts. An empty
subject gives no parts. STATIC for the calls.

INFERRED: with an empty separator and a non-empty subject the loop does not
advance. The find for a character outside the set returns 0 for any start
(`0x00446B38..0x00446B49`), so the loop keeps appending the subject.

### 0x2F, lower case

`0x00C9FE30` decodes one string and calls `0x00445EE0`. STATIC.

- `A` to `Z` become `a` to `z` (`0x00445EF9..0x00445F08`).
- `0xC5 0x92` becomes `0xC5 0x93` (`0x00445F45..0x00445F4B`).
- For `0xC3` followed by `0x80` to `0x96` or `0x98` to `0x9E`, the second byte
  is overwritten with `0xE3` (`0x00445F35`). The result `0xC3 0xE3` is not
  valid UTF-8.
- A continuation byte `0x80` to `0xBF` in lead position advances by 0
  (`0x00445F0F..0x00445F16`), so the loop does not end. INFERRED.
- Other bytes are unchanged.

## RT-13: Handler 0x2E return contract

The lookup, the prefix and suffix markers, the capitalizer and the leading `.`
bypass of handler `0x2E` (`0x00C9FEF0`) are in the
[autotranslate selection contract](https://github.com/XIVLegacy/xivl-client-structs/blob/6d8200b91e79f5486dfe979dfeb4ac7043598724/docs/autotranslate-selection-contract.md).
This section records only what the handler returns. STATIC.

| Condition | Return |
| --- | --- |
| Null provider at decoder `+0x104` | Payload length, no output |
| A zero operand width | 0, which fails the row |
| Null result from the category lookup | Payload length, no output |
| Text lookup returns 1 | Operand widths, output appended |
| Text lookup returns -1 | Payload length, no output |
| Text lookup returns anything else | 0, which fails the row |

The alternate noun path through `0x00CA00C0` maps its own failure to 0, so there
a failed lookup fails the row instead of skipping the token.

## Reproduction bounds

Verify the executable identity and PE32 base. Read the vtable `0x01108ECC`
and the table `0x00CB3218` as little-endian dwords. Read the two exception
entries at `0x01108EA4` and the strings they point to. Track each push and
callee cleanup, because the decompiler lists the handler parameters
incorrectly. Keep executable bytes, generated listings and function bodies
outside published artifacts.

| Purpose | Ranges and data |
|---|---|
| Handler registration | `0x00CA0390..0x00CA0898`, thunk bytes at each thunk address above, vtable `0x01108ECC` plus `0xA0` bytes |
| Null handler copy | `0x00CB27CC..0x00CB2813`, `0x00CB2818..0x00CB28D5` |
| Comparison leads | `0x00CB2E86..0x00CB3073`, table `0x00CB3218` plus 24 bytes |
| Sheet handler | `0x00CA0E20..0x00CA0FF3`, `0x00CB3480..0x00CB36EB`, `0x00CA0930..0x00CA0A25`, `0x00CA0DCD..0x00CA0DD8`, `0x00CA0F4C..0x00CA0FF1` |
| Handler failure | `0x00CB2938..0x00CB2948`, `0x00CB2AB4..0x00CB2AC5` |
| Case handlers | `0x00C9FC20..0x00C9FD3F`, `0x00C9FD50..0x00C9FE0F`, `0x00445220..0x004453A5` |
| Base 60 handler | `0x00C9F850..0x00C9F988`, `0x00454ED0..0x00454F3E`, table `0x00455380` plus 20 bytes, `0x00455151..0x00455272`, `0x00455347..0x00455361`, literals at `0x00F6776F`, `0x00F67775`, `0x00F677A8`, `0x00F677B0`, `0x00F677B4`, `0x00F677C0`, `0x00F677C4`, `0x00F677CC` |
| Time operands | `0x00CB30A4..0x00CB3141`, table `0x00CB3230` plus 32 bytes, `0x00C9EFC0..0x00C9EFF3`, `0x00D35460..0x00D354CF`, `0x004B3C90..0x004B3C94`, `worldMaster` row 25304 |
| String decode integer fallback | `0x00C9F1A3..0x00C9F1AC`, `0x00CB2C8B..0x00CB2CE8` |
| Time snapshot refresh | `0x004B3C90..0x004B3CCC`, `0x00D35460..0x00D354CE`, `0x009D9941`, `0x009D967C`, `0x009D5725`, loop `0x00403930..0x00403939`, `0x004014B0` |
| Handler `0x24` | `0x00C9F760..0x00C9F845`, `0x00454ED0..0x00454F3E`, `0x00455120..0x0045514C`, literal `0x00F677A0` |
| Language and exceptions | `0x00C98150..0x00C98154`, `0x01108EA4` plus 24 bytes, `0x01108E70` plus 4 bytes, `0x01108E78` plus 3 bytes |
| Operands and skipper | `0x00CB2DF0..0x00CB2E86`, `0x00CB2AE0..0x00CB2D50`, `0x00CB3290..0x00CB3376`, `0x00CB3378` plus 20 bytes, `0x00CB338C` plus 16 bytes, `0x00C9F16D..0x00C9F1AC`, `0x004E36A0` |
| Comparisons and conversion | `0x00445B70..0x00445BA9`, `0x004555A0..0x00455753` |
| Number handlers | `0x00C9F440`, `0x00C9F670`, `0x00C9F990`, `0x00455037..0x00455113`, `0x00455277..0x00455347`, literals at `0x00F677F0`, `0x00F67780..0x00F677E8`, `0x00F6784E` |
| String handlers | `0x00C9FB60`, `0x00CA01C0..0x00CA0363`, `0x0044F770`, `0x00446B10..0x00446B49`, `0x00446F90`, `0x00446FB0`, `0x00445EE0..0x00445FA7` |
| Handler `0x2E` | `0x00C9FEF0..0x00CA0093`, `0x00CA00C0` |
| Installed sheet | Definition resource `0x0B450269` and the `xtx/_text_ui` definition `0x0B450082` for the per-language fields and the row 231 operands |

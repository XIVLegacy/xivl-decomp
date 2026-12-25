# CharaBase stat codec natives

Five Lua natives registered by `Control::CharaBase` are covered here.
`_encodeBonusPoint` and `_decodeBonusPoint` are a positional bit repacker
between 14-bit fields and 32-bit words. They read no actor state.
`_containsDamageAttribute` is a bit test on its own arguments.
`_getActorExtraStat` and `_setActorExtraStat` read and replace the low byte
of the net status word in the CharaBase status record.

## Input and method

Input: retail Windows 1.23b `ffxivgame.exe`, build `2012.09.19.0001`, PE32
x86, preferred image base `0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are preferred VAs. No client code ran.

Instructions were read with `llvm-objdump` 21.0.0 (`-d`, Intel syntax) over
the original file. Name literals and the constant at `0x0130CED8` were read
from the file bytes through the PE section table with Python. Caller and
callback reference lists are a Python byte scan of `.text` for `E8 rel32`
calls and of the whole file for the 4-byte address, so they cover direct
calls and immediate operands only. Class and vtable names come from
`config/ffxivgame.rtti.json` and `config/ffxivgame.vtable_slots.jsonl`.
Claims about code were read from the instruction listing. Claims that
rest on another page or on a repository catalog name that source.

Tiers: STATIC is read from instructions or data at the cited address, or from the
named catalog file where a row says so.
INFERRED is a join across cited facts that no single instruction states.
UNPROVED has a lead and no closing evidence.

Facts this page relies on and does not restate:

- Registrar shape, the type registry order and the `IntegerArray` return
  push: `xivl-client-structs:docs/widget-native-call-contract.md`, sections
  Registration and Argument marshalling, and
  `xivl-client-structs:docs/spreadsheet-native-contract.md`, section Key
  ranges.
- Typed cell readers and their failure outcomes:
  [Native argument failure routes](native-argument-failure-routes.md).
- Number conversion at `int` formals and `int` returns:
  [Script number conversion and arithmetic](number-conversion-semantics.md).
- The status record, the net status word at record `+0x10` and the writer
  `0x006FA980`: [Status record slot and system flag reads](../actor/status-record-slot-reads.md)
  and [Player nameplate icons](../actor/player-nameplate-icons.md), sections
  Packed status and the GM boundary and Net status change callbacks.

## Verdict

| Claim | Tier |
| --- | --- |
| All five registrars are called from `0x007574A0`, slot 2 of the `Application::Lua::Script::Client::Control::CharaBase` vtable at `0x00FD5CAC` | STATIC |
| Each registrar loads exactly one callback address and one name literal, as paired in the Registration table | STATIC |
| In these registrars the list built by the second builder call is stored at functor `+0x14` and the list built by the first at `+0x24` | STATIC |
| Each list builder appends the registry entries in the Builder table, and each registrar calls the two builders in the order of the pairing table | STATIC |
| The `+0x14` list is the argument list and the `+0x24` list is the return list for the two constructors used here | INFERRED |
| `_encodeBonusPoint` declares one `IntegerArray` argument and seven `int` returns | INFERRED |
| `_decodeBonusPoint` declares seven `int` arguments and one `IntegerArray` return | INFERRED |
| `_containsDamageAttribute` declares three `int` arguments and one `bool` return | INFERRED |
| `_getActorExtraStat` declares no argument and one `int` return. `_setActorExtraStat` declares one `int` argument and no return | INFERRED |
| The codec packs field `i` bit `b` at stream bit `14*i + b`, and word `w` bit `k` is stream bit `32*w + k`. Field 0 and word 0 come first, low bit first | STATIC |
| `_encodeBonusPoint` uses the low 14 bits of every table element and pushes one word per completed 32 bits. It does not push a trailing partial word | STATIC |
| `_decodeBonusPoint` pushes the literal 16 and then 16 fields, each 0..16383 | STATIC |
| Sixteen fields and seven words are the only sizes at which the two natives are inverse, since 16 * 14 = 7 * 32 = 224 | INFERRED |
| Neither codec callback reads its receiver or any actor, work or sheet state | STATIC |
| The two codec natives carry no attribute identity. Which bonus point attribute a caller places in which field | UNPROVED |
| `_containsDamageAttribute(a, n, c)` returns whether bit `(n - 1) & 31` of `a` is set. `c` is read as an `int` and its value is not used. The receiver is not used | STATIC |
| `_getActorExtraStat` returns the byte at status record `+0x10`, zero extended, 0..255 | STATIC |
| `_setActorExtraStat(v)` computes a word whose low byte is the low byte of `v` and whose upper 24 bits are the stored word's, and passes it to `0x006FA980` | STATIC |
| `_setActorExtraStat` passes notify 0 to `0x006FA980` only when the value returned by `0x00CD2820` equals the receiver and the word copied by `0x00CD2660` equals the word at `0x0130CED8`, file value `0xFFFE`. Otherwise it passes 1 | STATIC |
| A `_setActorExtraStat` call raises no `_onChangeNetStatUser` or `_onChangeNetStatSystem` for either notify value, because it cannot change bits 8..18 | INFERRED |
| The traced effect of the setter ends at the store `0x006FA9DA`. No send routine was identified in either extra stat callback. Their shared helpers were not followed to depth | INFERRED |
| `xivl-client-scripts:lua/napi_index.json` has no entry for any of the five names. This is a catalog reading, not a binary one | STATIC |
| The meaning of the low byte, and whether any shipped script calls the five natives | UNPROVED |

## Registration

STATIC. `0x007574A0` is slot 2 of the `Control::CharaBase` vtable (vtable RVA
`0xBD5CAC` in `config/ffxivgame.vtable_slots.jsonl`). The byte scan found one
direct call to each registrar, all inside that routine, and one immediate
reference to each callback, inside its registrar. Each of the five call
sites follows a test of the byte at `[ESI+0x0E]` and is skipped when that
byte is nonzero, in which case the word at `[ESI+0x0C]` is advanced instead
(`0x007575E7..0x007575F7` for the first row). The object in `ESI` was not
identified here.

| Native | Name literal | Registrar | Call from `0x007574A0` | Callback load | Callback |
| --- | --- | --- | --- | --- | --- |
| `_getActorExtraStat` | `0x00FD7C04` | `0x0074B480` | `0x007575F7` | `0x0074B4B7` | `0x006FA1F0` |
| `_setActorExtraStat` | `0x00FD8394` | `0x00754FE0` | `0x0075760C` | `0x00755017` | `0x007080F0` |
| `_containsDamageAttribute` | `0x00FD7D2C` | `0x0074C6E0` | `0x00757B0D` | `0x0074C717` | `0x006FB580` |
| `_encodeBonusPoint` | `0x00FD7D48` | `0x0074C830` | `0x00757B22` | `0x0074C867` | `0x006FB660` |
| `_decodeBonusPoint` | `0x00FD7D5C` | `0x0074C980` | `0x00757B37` | `0x0074C9B7` | `0x006FB750` |

Each registrar pushes its name literal for the name builder `0x00447260`
and then calls the install routine `0x00CCCAD0`: pushes at `0x0074B569`, `0x007550C9`, `0x0074C7C9`,
`0x0074C919` and `0x0074CA69`, installs at `0x0074B599`, `0x007550F9`,
`0x0074C7F9`, `0x0074C949` and `0x0074CA99`, in table order. The five
literals were read as the exact NUL-terminated names above.

STATIC. Each registrar calls two list builders and then a wrapper
(`0x00726460` for the two codec natives and `_containsDamageAttribute`,
`0x00726510` for the two extra stat natives). The registrar pushes the first
built list first and the second built list next, so the first list is the
wrapper's stack argument 5 and the second is argument 4
(`0x0074C89B..0x0074C8AA`).
Both wrappers forward the five arguments unchanged to a functor constructor
(`0x007244C0`, `0x00724590`). The constructor copies argument 4 to functor
`+0x14` (`0x007244E8..0x007244F7`, `0x007245B8..0x007245C7`) and argument 5
to `+0x24` (`0x00724504..0x0072450C`, `0x007245D4..0x007245DC`).

INFERRED. `xivl-client-structs:docs/widget-native-call-contract.md` records
the `+0x14` argument list and `+0x24` return list roles for the constructor
`0x00724C10`, which is not one of the two constructors used here. Applying
the same roles, the first builder call in these registrars makes the return
list and the second makes the argument list. The callbacks agree:
`_decodeBonusPoint` reads seven argument cells and `_encodeBonusPoint` reads
one array. The declared lists in the Verdict table carry this tier.

| Builder | Entries | Evidence |
| --- | --- | --- |
| `0x00742A00` | seven `int` | Loop bound 7 at `0x00742AB8`. Positions 0..2 load registry entry 0 at `0x00742A8B..0x00742A8E`. Positions 3, 4, 5 and 6 load entry 0 in `0x0072C780`, `0x007286E0` and `0x007274D0` (two arms) |
| `0x0072BBF0` | one `IntegerArray` | Loads registry offset `+0x30`, entry 12, at `0x0072BC69`. Reserve count 1 at `0x0072BC35` |
| `0x0072B660` | three `int` | Loop bound 3 at `0x0072B70E`. Position 0 loads entry 0 at `0x0072B6E1..0x0072B6E4`. Positions 1 and 2 load entry 0 in `0x007270B0` |
| `0x00728B70` | one `bool` | Loads registry offset `+0x08`, entry 2, at `0x00728BE9` |
| `0x00728C20` | one `int` | Loads entry 0 at `0x00728C93..0x00728C96` |
| `0x0072B440` | none | Reserves and appends nothing (`0x0072B48F..0x0072B499`) |

| Native | First builder (`+0x24`, returns) | Second builder (`+0x14`, arguments) |
| --- | --- | --- |
| `_encodeBonusPoint` | `0x00742A00` at `0x0074C870` | `0x0072BBF0` at `0x0074C887` |
| `_decodeBonusPoint` | `0x0072BBF0` at `0x0074C9C0` | `0x00742A00` at `0x0074C9D7` |
| `_containsDamageAttribute` | `0x00728B70` at `0x0074C720` | `0x0072B660` at `0x0074C737` |
| `_getActorExtraStat` | `0x00728C20` at `0x0074B4C0` | `0x0072B440` at `0x0074B4D7` |
| `_setActorExtraStat` | `0x0072B440` at `0x00755020` | `0x00728C20` at `0x00755037` |

## Bonus point codec

### Packed layout

STATIC. Both callbacks move one bit at a time, low bit first, between a
sequence of 14-bit fields and a sequence of 32-bit words. Field and word
counters start at zero and only reset when a unit completes, so the two
sequences are one continuous bit stream.

| Field (0-based) | First bits | Remaining bits |
| ---: | --- | --- |
| 0 | word 0 bits 0..13 | |
| 1 | word 0 bits 14..27 | |
| 2 | word 0 bits 28..31 (field bits 0..3) | word 1 bits 0..9 (field bits 4..13) |
| 3 | word 1 bits 10..23 | |
| 4 | word 1 bits 24..31 (field bits 0..7) | word 2 bits 0..5 (field bits 8..13) |
| 5 | word 2 bits 6..19 | |
| 6 | word 2 bits 20..31 (field bits 0..11) | word 3 bits 0..1 (field bits 12..13) |
| 7 | word 3 bits 2..15 | |
| 8 | word 3 bits 16..29 | |
| 9 | word 3 bits 30..31 (field bits 0..1) | word 4 bits 0..11 (field bits 2..13) |
| 10 | word 4 bits 12..25 | |
| 11 | word 4 bits 26..31 (field bits 0..5) | word 5 bits 0..7 (field bits 6..13) |
| 12 | word 5 bits 8..21 | |
| 13 | word 5 bits 22..31 (field bits 0..9) | word 6 bits 0..3 (field bits 10..13) |
| 14 | word 6 bits 4..17 | |
| 15 | word 6 bits 18..31 | |

The table is the arithmetic of the two loops below, with no spare bit. A
field holds 0..16383. Lua sees fields under table keys 1..16, so field `i`
above is key `i + 1`.

### `_encodeBonusPoint`

Call shape: `chara:_encodeBonusPoint(fields)` with one table and seven
declared `int` returns. The pushed count depends on the table length, as
below.

STATIC, callback `0x006FB660`:

- It builds an array view through `0x00718000` (`0x006FB696`) from the
  accessor at `ExecuteParameters +0x14` and position 0. That helper calls
  `0x00CD0B80` with the accessor's `+4` member, its `+8` member plus the
  position, and the position plus 1 (`0x00718026..0x00718042`).
  `0x00CD0B80` passes the second of those to `0x00CF34A0` (`0x00CD0BFC`),
  which forwards to `0x00DCDFF0` (`0x00CF34A8`), and sizes a cache of 8-byte
  entries at view `+0x14` from the result through `0x00CD18A0`
  (`0x00CD0C09`).
- The element count is the cache size, `(end - begin) >> 3`
  (`0x006FB6AD..0x006FB6B6`). A zero count skips the loop.
- Each element is fetched through `0x00CD0CF0` (`0x006FB6C5`). When the
  cache byte for index `i` is zero (`0x00CD0D3A`), that routine pushes the
  number `i + 1` through `0x00CF3300` (`0x00CD0D8C`), calls `0x00CF3460`
  with the stored stack index (`0x00CD0D97`), and builds a cell through
  `0x00CFAA10` on the `+4` member of registry entry 0 (`0x00CD0DD9`). It
  throws the literal `bad cast` (`0x00F91C08`, throw at `0x00CD0E20`) when
  the tag byte at `+0x0C` of that cell is not 0. That `0x00CF3460` is the
  table read for the pushed key is INFERRED from the use pattern.
- For each element, bits 0..13 are taken with an arithmetic shift and a mask
  of 1 (`0x006FB6D0..0x006FB6DB`, bound `0xE` at `0x006FB708`). Higher bits
  of the element are discarded, so a negative or oversized element
  contributes its value modulo 16384.
- Each bit is placed at the current word bit position. When the position
  reaches `0x20` (`0x006FB6E2`) the word is pushed through the integer
  return wrapper `0x00584F70` (`0x006FB6FC`) and both the position and the
  accumulator are cleared.
- After the last element the routine destroys the view (`0x006FB72A`) and
  returns. No instruction pushes an incomplete word.

INFERRED. The number of pushed words is `floor(14 * n / 32)` for `n`
elements: 7 for 16, and for example 6 for 15, where the last 18 bits are
lost. Each word is pushed as a signed `int` cell, so a word with bit 31 set
reaches Lua as a negative number (see the Returns section of
[Script number conversion and arithmetic](number-conversion-semantics.md)).

INFERRED. `0x00DCDFF0` is the Lua length query for the table at the given
stack index, from its use as the element count. STATIC for its shape only:
it reads the dword at `+8` of the value returned by `0x00DCD900`, subtracts
3 and dispatches through the five-entry table at `0x00DCE048`
(`0x00DCE003..0x00DCE00E`). A value outside 3..7, and the entry for 6,
return 0 (`0x00DCE041`). The entry for 5 calls `0x00DD4A60` (`0x00DCE028`).
The meaning of those numbers was not established here.

### `_decodeBonusPoint`

Call shape: `chara:_decodeBonusPoint(w0, w1, w2, w3, w4, w5, w6)` with seven
integers, returning one table of 16 integers.

STATIC, callback `0x006FB750`:

- It first pushes the literal `0x10` through `0x00584F70` (literal stored at
  `0x006FB768`, call at `0x006FB770`).
- It then reads argument cells 0..6. The cell offset advances by `0x10` and
  the loop ends at `0x70` (`0x006FB808..0x006FB812`). Each cell is read
  through the `int` reader `0x005819A0` (`0x006FB7B9`). An index at or past
  the cell vector size reaches `0x009D22B4` (`0x006FB7A0`).
- For each word, bits 0..31 are taken low bit first (`0x006FB7C2..0x006FB7CD`,
  bound `0x20` at `0x006FB7FA`) and placed at the current field bit
  position. When the position reaches `0xE` (`0x006FB7D4`) the field is
  pushed through `0x00584F70` (`0x006FB7EE`) and the position and
  accumulator are cleared.
- The field position and accumulator are initialized once before the word
  loop (`0x006FB775..0x006FB777`), so fields straddle word boundaries as in
  the layout table.

INFERRED. The callback pushes 17 `int` cells: the count 16 and 16 fields. The
declared `IntegerArray` return operator consumes a count cell followed by
that many `int` cells and gives Lua one table keyed from 1
(`xivl-client-structs:docs/spreadsheet-native-contract.md`, section Key
ranges). Lua therefore receives one table with keys 1..16.

A nil or omitted word argument is a tag 6 cell and fails in `0x005819A0`
with the `invalid argument` route in
[Native argument failure routes](native-argument-failure-routes.md). A
non-number at an `int` formal becomes 0 as described there.

### State

STATIC. Neither callback reads `ECX` before overwriting it (`0x006FB687`,
`0x006FB765`) or calls `0x006EEC00`. Apart from the stack cookie at
`0x012EA8B0` and the exception frame in the encoder, neither reads memory
that is not reached from its `ExecuteParameters` argument or its own frame.
The helpers named above were read only as far as cited.

INFERRED. The codec result depends only on the arguments.

## `_containsDamageAttribute`

Call shape: `chara:_containsDamageAttribute(a, n, c)` returning one boolean.

STATIC, callback `0x006FB580`:

- Cell 0 is read through `0x005819A0` (`0x006FB5B1`) and kept as `a`
  (`0x006FB5BE`).
- Cell 1 is read (`0x006FB5EB`) and decremented by one (`0x006FB5FB`).
- Cell 2 is read (`0x006FB624`). Its returned pointer is not dereferenced.
  The read still applies the `int` cell tag test.
- The result is `((a >> cl) & 1) == 1` with a logical shift whose count
  register holds `n - 1` (`0x006FB629..0x006FB643`). The x86 shift uses the
  low 5 bits of the count, so `n = 1` tests bit 0, `n = 32` tests bit 31 and
  `n = 0` tests bit 31.
- The boolean is pushed through `0x00748870` (`0x006FB64B`).
- The receiver in `ECX` is not read. Each cell access is preceded by a vector size test that
  reaches `0x009D22B4` on failure (`0x006FB59F`, `0x006FB5D6`, `0x006FB60F`).

The callback does not name the mask or its bit numbering beyond the
1-based index. The role of the unused third argument is not established.

## Extra stat

### `_getActorExtraStat`

Call shape: `chara:_getActorExtraStat()` returning one integer.

STATIC, callback `0x006FA1F0`: it calls `0x006EEC00` on the receiver
(`0x006FA1F1`), zero extends the byte at the returned record `+0x10`
(`0x006FA1F6`) and pushes it through `0x00584F70` (`0x006FA20E`). The result
is 0..255. It reads no argument cell.

The record and its `+0x10` word are the net status word documented in
[Status record slot and system flag reads](../actor/status-record-slot-reads.md).
The neighbouring callbacks `0x006FA250` and `0x006FA2C0` read bits 8 and up of
the same dword
([Player nameplate icons](../actor/player-nameplate-icons.md)). This native
reads the remaining low byte, bits 0..7.

### `_setActorExtraStat`

Call shape: `chara:_setActorExtraStat(v)` with no return value.

STATIC, callback `0x007080F0`:

- Cell 0 is read through `0x005819A0` (`0x0070814E`) as `v`.
- With `old` the dword at record `+0x10` from `0x006EEC00` (`0x00708157`),
  the new word is `((old ^ v) & 0xFF) ^ old` (`0x0070815C..0x0070816A`).
  That is `old` with its low byte replaced by the low byte of `v`. Bits 8..31
  of `v` are discarded.
- A notify byte starts at 1 (`0x0070816D`). `0x00CD2820` is called on the
  object at `ExecuteParameters +0x08` (`0x00708172`). When its result equals
  the receiver (`0x00708177`), a word is copied through `0x00CD2660`
  (`0x00708183`) and compared with the word at `0x0130CED8` (`0x00708193`),
  a `.data` word whose file value is `0xFFFE`. On equality the notify byte
  becomes 0 (`0x007081D2`). The two accessors are described in
  [NpcBase break natives](../event/npc-break-natives.md), section What the
  natives do, which reads their results as the calling thread's owner and
  its thread word (INFERRED there).
- It calls `0x006FA980` on the receiver with the dword at
  `ExecuteParameters +0x04`, the new word and the notify byte
  (`0x007081D7..0x007081E3`).
- It pushes no return cell.

STATIC. `0x006FA980` returns without a store when the new word equals the
stored one (`0x006FA9BE..0x006FA9C4`), stores it at `0x006FA9DA`, and returns
immediately when the notify byte is 0 (`0x006FA9D3..0x006FA9DD`). Its
remaining body compares bits 8..15 (`0x006FA9E3..0x006FAB0B`) and bits 16,
17 and 18 (`0x006FAB1C`, `0x006FAC3A`, `0x006FAD48`) of the old and new
words, then returns (`0x006FAE4B..0x006FAE64`). Every call in that body
sits behind the unequal arm of one of those comparisons (`0x006FAA10`,
`0x006FAB31`, `0x006FAC4F`, `0x006FAD5D`).

INFERRED. The setter keeps bits 8..31 of the stored word, so every one of
those comparisons finds equal bits and no change callback is raised. The
notify byte therefore has no visible effect on this path. The traced effect
of the native is the local store alone.

INFERRED. The low byte shares its dword with the user and system bits, and
the receiver path through `0x0089C990` replaces the complete dword
([Player nameplate icons](../actor/player-nameplate-icons.md), section
Packed status and the GM boundary). A received word therefore also replaces
the byte this pair reads and writes, and a script write is lost at the next
received word that differs from the stored one.

## Script side

Catalog reading. `xivl-client-scripts:lua/napi_index.json` has no entry for
`_encodeBonusPoint`, `_decodeBonusPoint`, `_containsDamageAttribute`,
`_getActorExtraStat` or `_setActorExtraStat`, so that index records no call
site for them. `xivl-client-scripts:lua/registry.json` lists the method
names `_encodeBonusPoint_inl` and `_decodeBonusPoint_inl` under
`chara/charabaseclass_u`. Those script bodies were not read for this page.

## Open

- Which bonus point attribute occupies which of the 16 fields. The natives
  are positional. The order is set by a caller that this page did not trace.
- Whether the seven words map to a work member, a packet field or a command
  argument. No such read or write exists inside the two callbacks.
- What Lua receives when `_encodeBonusPoint` pushes fewer or more than the
  seven declared `int` returns. The return marshalling for a cell count that
  differs from the declared list was not traced.
- The behaviour of `0x00CD0B80` and `0x00DCDFF0` when the first argument is
  not a table. The `IntegerArray` read slot `0x00CFC130` appends one cell on
  either of its arms and advances the cursor by 1 (`0x00CFC19A`,
  `0x00CFC1D7`, `0x00CFC1ED`). The callback reaches the Lua stack through
  the view helpers.
- The identity of `0x00DCDFF0`, `0x00DCD900` and the value numbers 3..7
  beyond the use of the result as an element count.
- Whether the `+0x14` and `+0x24` list roles recorded for constructor
  `0x00724C10` hold for `0x007244C0` and `0x00724590`. The agreement of the
  callbacks is the only evidence here.
- The object in `ESI` whose byte at `+0x0E` skips each registrar call in
  `0x007574A0`.
- What `0x00CD0CF0` does with a table entry that is nil. Only the tag test
  at `0x00CD0E03` was read.
- The meaning of the mask and of the unused third argument of
  `_containsDamageAttribute`, and any caller.
- The meaning of the low byte of the net status word, and which value range
  a script or a sender uses. Only the 8-bit width is established.
- The role of the `0x0130CED8` word test in `_setActorExtraStat`. It
  selects the notify byte, and the notify byte has no traced effect. No
  writer of that word was looked for beyond a byte scan for its address,
  which found only compare and load operands.
- Whether any shipped script calls the five natives through a route the
  script index does not record, including the two `_inl` methods.
- No run-time behaviour was observed. Every row above is a static reading.

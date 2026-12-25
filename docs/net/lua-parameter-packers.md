# Lua parameter and item list packers

This page records the two `Application::Lua::Script::Common` classes that RTTI
names around the tagged parameter stream decoder `0x007906C0`, the writer
object that fills the c2s stream, its buffer sizes and what happens when the
records do not fit.

`NetworkItemListPackFunctor` is not an inventory packet builder. It is a
decoder visitor that the writer runs over its own output to decide whether the
next item argument extends the previous item record.

Facts owned elsewhere are linked and not repeated:

- Tag widths and the decoder loop:
  [tagged parameter stream](tagged-parameter-stream.md).
- Value variant to tag mapping, the string cut and the item run bytes:
  [completion reply serializer](../script/delegate-command-producer.md#completion-reply-serializer)
  and [item control runs](../script/delegate-command-producer.md#item-control-runs).
- The c2s `0x012D` and `0x012E` application layouts:
  `xivl-client-structs:docs/command-talk-native-contract.md`, sections "Server
  request natives" and "NPC event requests", and
  `xivl-client-structs:structs/network/event-update.md`.
- Which paths send `0x012E`:
  [EventUpdate producers](../event/event-update-producers.md#send-sites).

## Artifact and method

Retail Windows 1.23b `ffxivgame.exe`, size `15996808`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. The observations come from
`llvm-objdump` disassembly of the listed ranges and a Python PE section reader
used for vtable words, RTTI records, import name entries, a `rel32` call scan
of `.text` and a whole-file scan for four-byte copies of an address. The call
scan matches the bytes `E8` and `E9` at every offset, so "no direct caller"
means no such match and no four-byte copy. No client ran.

- STATIC: instructions or data of this image.
- INFERRED: a conclusion named in the text.
- UNPROVED: not established.

## Verdict

| Claim | Tier |
| --- | --- |
| `0x00FE10C0` is the abstract visitor table of the decoder `0x007906C0`, which calls slots 1 to 12, one per record kind | STATIC |
| `0x00FE10F8` records only the kind of the last record it visits and the first dword of an item record | STATIC |
| The only constructor call of that functor is in the item writer `0x00790BA0` | STATIC |
| The writer has no argument count limit and its scalar methods never test the window end | STATIC |
| The `0x80` and `0x40` stream buffers of `0x006E2FB0` and `0x00894AB0` end at the stack cookie of their frame | STATIC |
| A stream that does not fit ends the process through the cookie check | INFERRED |
| The writer methods for tags `0x0A`, `0x0B`, `0x0C` and `0x0D` have no caller in this image | STATIC for direct calls and stored addresses, UNPROVED for computed calls and for inlined copies |
| The decoder class is named `NetworkParameterUnpacker` | INFERRED from the nested RTTI name |
| The name of the writer class | UNPROVED |

## Visitor interface

RTTI record `0x01160950` names vtable `0x00FE10C0`
`.?AVFunctorInterface@NetworkParameterUnpacker@Common@Script@Lua@Application@@`
with base `.?AVLuaAppBase@Lua@Application@@`. The table has 13 slots. Slot 0 is
the deleting destructor `0x007915C0`. Slots 1 to 12 hold `0x009D364D`, the pure
call stub. STATIC.

The decoder `0x007906C0` calls one slot per record. The slot offsets are read
from its arms, which the jump table `0x007909E0` selects by tag plus one.

| Slot | Tag | Argument the decoder passes | Call site |
| --- | --- | --- | --- |
| 1 | `0x03`, `0x04` | byte, 1 for tag `0x03` | `0x00790753` |
| 2 | `0x00` | i32 by value | `0x00790775` |
| 3 | `0x01` | f32 by value | `0x0079079A` |
| 4 | `0x02` | pointer to a native string | `0x00790803` |
| 5 | `0x06` | pointer to the u32 key | `0x00790869` |
| 6 | `0x07` | pointer to a record: R at `+0`, P at `+4`, S at `+8`, as dwords | `0x007908A2` |
| 7 | `0x09` | pointer to 16 bytes | `0x007908D7` |
| 8 | `0x08` | pointer to a run object whose first dword is R | `0x00790914` |
| 9 | `0x0A` | pointer to u32, u32, u8 | `0x0079095A` |
| 10 | `0x0B` | pointer to 8 bytes | `0x00790987` |
| 11 | `0x05` | none | `0x00790844` |
| 12 | `0x0C` | byte | `0x007909AF` |

R, S and P are the item fields named on the
[tagged parameter stream](tagged-parameter-stream.md#tag-table) page. The
single item reader `0x00791D60` stores R at record `+0`, the zero-extended
byte P at `+4` and the zero-extended word S at `+8` (`0x00791DDC` to
`0x00791DE4`). The run reader `0x00793290` stores R at object `+0`
(`0x007932FE`). STATIC.

Seven concrete tables list this interface as a base in their RTTI hierarchy.
The uses in the last column are owned by the
[tagged parameter stream](tagged-parameter-stream.md#visitor-effects-by-carrier)
page, except for the first, fourth and last rows.

| Vtable | RTTI name | Use |
| --- | --- | --- |
| `0x00FE10F8` | `NetworkItemListPackFunctor@Common@Script@Lua@Application` | this page |
| `0x00FE1140` | `Functor<Component::Lua::GameEngine::FunctionCallValueList>` in an anonymous namespace | `0x0133`, see the stream page |
| `0x00FE1178` | `Functor<Component::Lua::GameEngine::FunctionKickValueList>` in the same namespace | `0x012F`, `0x0130`, `0x00CC`, see the stream page |
| `0x00FE11B0` | `Functor<Component::Lua::GameEngine::ReturnValueList>` in the same namespace | built by `0x00793210` for `0x00790B20`, which has no direct caller |
| `0x010574EC` | `s_SendLogParameterUnpackFunctor` in an anonymous namespace | SendLog |
| `0x01057438` | `UnpackerFunctor@StartServerOrderEventFunctionChecker@Network@Command@Client@Script@Lua@Application` | `0x0130` dependency collector |
| `0x01057400` | `s_CommandRelationActorPickupFunctor` in the same anonymous namespace as the SendLog functor | not traced here |

## NetworkItemListPackFunctor

RTTI record `0x0116099C` names vtable `0x00FE10F8`. The constructor
`0x0078F5E0` stores the vtable, the byte `0xFF` at `+4` and the dword
`0xE0000000` at `+8` (`0x0078F615` to `0x0078F61F`). The object has no other
field that a slot touches. STATIC.

Every slot is a store of a kind byte at `+4`. Slots 6 and 8 also copy the first
dword of their argument to `+8`. No slot calls anything.

| Slot | Target | Byte stored at `+4` | Other effect |
| --- | --- | --- | --- |
| 0 | `0x007921E0` | none | deleting destructor |
| 1 | `0x0078F690` | `0x03` | none, for true and for false |
| 2 | `0x0078F6A0` | `0x00` | none |
| 3 | `0x0078F6B0` | `0x01` | none |
| 4 | `0x0078F6C0` | `0x02` | none |
| 5 | `0x0078F6D0` | `0x06` | none |
| 6 | `0x0078F6E0` | `0x07` | `+8` = R of the item record |
| 7 | `0x0078F6F0` | `0x09` | none |
| 8 | `0x0078F700` | `0x08` | `+8` = R of the run |
| 9 | `0x0078F710` | `0x0A` | none |
| 10 | `0x0078F720` | `0x0B` | none |
| 11 | `0x0078F730` | `0x05` | none |
| 12 | `0x0078F740` | `0x0C` | none |

The stored byte equals the wire tag of the record, except that tag `0x04` is
stored as `0x03`. After a decode the object therefore holds the tag of the last
record of the stream and, when that record is an item or an item run, its R.
STATIC.

Two predicates follow the slots in the image. `0x0078F750` returns 1 when the
kind is `0x07` and the dword at `+8` equals the dword its argument points at.
`0x0078F770` is the same test for kind `0x08`. Neither has a direct caller or a
stored address. The same two comparisons are inline in the item writer
(`0x00790C45` to `0x00790C6D`). STATIC.

The address `0x00FE10F8` occurs four times in the file: the constructor
(`0x0078F617`), a destructor body at `0x0078F640` (`0x0078F667`) whose only
direct reference is a jump at `0x00EA7760`, the inline destructor of the item
writer (`0x00790CB2`) and the deleting destructor (`0x0079220A`). The
constructor has one caller, `0x00790C26`. STATIC. No other routine references
the table.

## Stream writer

The writer is a plain object with no vtable and no RTTI name. Its constructor
is `0x0078F790(begin, length, byte)`.

| Offset | Content | Anchor |
| --- | --- | --- |
| `+0x00` | buffer begin | `0x0078F7A9` |
| `+0x04` | cursor, one past the terminator | `0x0078F7E4` |
| `+0x08` | remaining byte count after the terminator | `0x0078F7E2` |
| `+0x0C` | buffer length as passed | `0x0078F7B0` |
| `+0x10` | first item qword, zero at construction | `0x0078F7B3` |
| `+0x18` | second item qword, zero at construction | `0x0078F7B9` |
| `+0x20` | trailer flag, zero at construction | `0x0078F7BF` |
| `+0x21` | the constructor byte argument | `0x0078F7C2` |
| `+0x22` | closed flag, zero at construction | `0x0078F7C5` |

The constructor clears the range through `0x009D2110` (`0x0078F7C8`) and
stores the `0x0F` terminator at the first byte, as recorded under
[refusal reply](../script/delegate-command-producer.md#refusal-reply). All
nine constructor calls pass zero for the byte at `+0x21`. No method listed
below reads it. The destructor `0x0078F7F0` is a bare return. STATIC.

Every append method has the same shape. It returns at once when `+0x22` is
nonzero. Otherwise it steps the cursor back by one and the count up by one,
writes its record over the old terminator, writes a new `0x0F` and steps past
it. The step back is also a standalone routine at `0x0078F800`, which has no
direct caller.

| Method | Record | Leaf writer | Direct callers |
| --- | --- | --- | --- |
| `0x007900B0` | `03` or `04` | inline | `0x0075E436`, `0x00792B89` |
| `0x00790100` | `00` i32 | `0x007915E0` | none, the same body is inline at `0x00790DC1` and in `0x007923C0` |
| `0x00790150` | `01` f32 | `0x00791640` | none, inline at `0x00790E59` and in `0x00792410` |
| `0x007901A0` | `02` text `00` | `0x007916A0` | none, the same body is `0x007924C0` |
| `0x007901F0` | `06` u32 key | `0x00791800` | `0x0075B026` |
| `0x00790240` | `0A` u32 u32 u8 | `0x00791B30` | none |
| `0x00790290` | `0B` 8 bytes | `0x00791BF0` | none |
| `0x007902E0` | `05` | inline | none, the same body is `0x00792470` |
| `0x00790330` | `0C` u8 | inline | none |
| `0x00790380` | `0D` u8 u8 and a byte block with no length field | inline, copy through `0x009D4600` | none |
| `0x00790BA0` | item, see below | `0x00791870`, `0x00791A30`, `0x00791AA0` | `0x006F5307` |
| `0x00790400` | `09` and two qwords | `0x00791910` | `0x006E3062` |

Multi-byte fields follow the byte order cell `0x0134B368`, as on the stream
page. Each leaf writer stores `remaining` less its own record size through its
last argument: 5 for tags `00`, `01` and `06`, 8 for `07`, 5 and 3 for the two
run rewrites, 10 for `0A`, 9 for `0B` and 17 for `09`. STATIC.

`0x00790380` is the only method that sets the closed flag (`0x007903F2`). It
writes tag `0D`, two bytes taken from its first two arguments and then a block
whose pointer and length are its third and fourth arguments. The length is not
written. A reader of the same layout exists at `0x00792150`, behind the
wrapper `0x00790470`. It reads the two bytes after the tag and copies as many
bytes as its destination vector already holds. Neither the method nor the
wrapper has a direct caller or a stored address in the file. STATIC.

INFERRED: this image never sends tags `0A`, `0B`, `0C` or `0D` c2s through the
writer. The basis is the empty caller sets above and the records that the
constructing routines append, listed under
[Callers and buffers](#callers-and-buffers). A computed call and an inlined
copy of a method in another routine were not ruled out.

### Item records

`0x00790BA0` takes a pointer to a record with R at `+0`, P at `+4`, S at `+8`
and a qword at `+0x10`. Its one caller `0x006F5260` fills that record from an
item object:

| Record field | Source in `0x006F5260` | Wire width |
| --- | --- | --- |
| R, `+0` | first dword of the object that `0x00CC73B0` returns for item `+0x64` (`0x006F52BE`, `0x006F52CE`, `0x006F52D9`) | u32 |
| P, `+4` | dword at item `+0x68` (`0x006F52D6`, `0x006F52DD`) | u8, the low byte (`0x00791875`) |
| S, `+8` | dword at item `+0x6C` (`0x006F52D3`, `0x006F52E1`) | u16, the low word (`0x00791878`) |
| qword, `+0x10` | dwords at `+0x10` and `+0x14` of the entry returned by `0x006EE480` when item byte `+0x70` is 1, by `0x006EE3E0` otherwise (`0x006F529A` to `0x006F52E9`) | 8 bytes, only in the tag `09` trailer |

The order on the wire is tag, R, S, P (`0x00791870`). The roles of P and S as
package and slot are owned by the
[retainer page](retainer-item-storage.md#transfer-result-values-and-widths).
What the qword identifies is UNPROVED here.

The method then chooses one of three leaf writers. The choice and the run
bytes are recorded under
[item control runs](../script/delegate-command-producer.md#item-control-runs).
This page adds:

- The scan object is a `NetworkItemListPackFunctor` built on the stack. The
  decoder runs over the writer's own buffer from the begin pointer with the
  full buffer length (`0x00790C15` to `0x00790C3C`). The terminator that the
  previous append left is still in place and ends the decode.
- `0x00791A30` turns the previous record into a run by storing `0x08` eight
  bytes before the cursor (`0x00791A40`).
- No instruction in `0x00791AA0` compares the count or the length byte with a
  limit. Both are single bytes that the routine increases.

STATIC.

Before the scan the method fills the trailer state (`0x00790BD2` to
`0x00790C11`). It sets the flag at `+0x20` to 1. When the qword at writer
`+0x10` is zero that qword takes the item qword. Otherwise, when the qword at
`+0x18` is zero, that one takes it. Otherwise the flag is cleared.
`0x00790400` writes the `09` record only when the flag is set and the closed
flag is clear. STATIC. The consequences for three or more items are recorded
in `xivl-client-structs:docs/command-talk-native-contract.md`, section
"Command requests".

Because the scan reports only the last record, two items merge only when no
other record was written between them. A value kind that writes nothing does
not separate them, as the
[item control runs](../script/delegate-command-producer.md#item-control-runs)
section records.

### Value list packers

Two routines walk a list of 16-byte value variants and call the methods above.

| Routine | List | Start index | Caller |
| --- | --- | --- | --- |
| `0x00790CE0` | vector at argument `+4` and `+8` | argument, zero at the call | `0x00894B44` |
| `0x00790ED0` | vector at `+4` and `+8` of the object whose pointer is at argument `+4` | argument, 2 at the call | `0x006E3059` |

Both read the variant index from the signed byte at element `+0x0C` and the
value pointer from element `+8`. `0x00790ED0` hands each element to
`0x007933A0`, which calls `0x007923C0` for index 0, `0x00792410` for index 1
and the dispatcher `0x00792B70` for the rest. That is the mapping of the
[completion reply serializer](../script/delegate-command-producer.md#completion-reply-serializer)
table, so the command request and the function completion use one value
encoding. STATIC.

A third routine, `0x00790F70`, runs the same loop over a vector at argument
`+0x34` and `+0x38`. It has no direct caller and no stored address.

## Callers and buffers

Every writer is built over a zero-filled buffer, so the unused tail of the
block is zero. The buffer is a local array that the routine also clears itself
before the constructor call, except in `0x00896F70`, where it is
the `0x40`-byte vector recorded under
[refusal reply](../script/delegate-command-producer.md#refusal-reply).

| Constructor call | Routine | Buffer | Records appended | Sent as |
| --- | --- | --- | --- | --- |
| `0x006E2EB6` | `0x006E2E40` | `0x80` | none | `0x012D` through `0x0075E1C0` |
| `0x006E303F` | `0x006E2FB0` | `0x80` | argument cells from index 2, then the `09` trailer | `0x012D` through `0x0075E1C0` |
| `0x0075E2A3` | `0x0075E230` | `0x80` | none | `0x012D` through `0x00776760` |
| `0x0075E416` | `0x0075E3A0` | `0x80` | one boolean, the fifth stack argument (`0x0075E426` to `0x0075E436`) | `0x012D` through `0x00776760` |
| `0x0075E582` | `0x0075E510` | `0x80` | none | `0x012D` through `0x00776760` |
| `0x00894B13` | `0x00894AB0` | `0x40` | result values from index 0 | `0x012E` through `0x00894090` |
| `0x00894C4D` | `0x00894BC0` | `0x40` | none | `0x012E` through `0x00894090` |
| `0x008970B8`, `0x008971F1` | `0x00896F70` | `0x40` | none | `0x012E` through `0x00894090` |

This is the complete set of direct calls to `0x0078F790`. STATIC.

- `0x006E2E40` is the NPC talk, emote and push request and `0x006E2FB0` the
  command request. Both are recorded in
  `xivl-client-structs:docs/command-talk-native-contract.md`.
- `0x0075E3A0`, `0x0075E230` and `0x0075E510` are the other `0x012D` builders.
  Their conditions are on the
  [type-0 kick roles](../event/event-base-callback-arguments.md#type-0-kick-field-roles-and-outgoing-records),
  [command admission](../script/command-admission-state.md) and
  [emote condition](../event/npc-emote-condition-wire.md) pages.
- The three `0x012E` routines are the rows of
  [EventUpdate producers](../event/event-update-producers.md#send-sites).

STATIC: only two of the eight constructing routines append a value list. They
are `0x006E2FB0`, over `0x80` stream bytes, and `0x00894AB0`, over `0x40`.
Every other one appends nothing or one boolean. INFERRED: the command request
and the function completion are the only c2s messages whose stream carries
values chosen by a script.

## Limits and overflow

STATIC:

- Neither list packer compares the element count with a limit. The loop bounds
  are the list size alone (`0x00790D4A`, `0x00790F30`).
- The boolean, integer, float, key, nil, item and trailer paths test only the
  closed flag. None compares the cursor or the count at `+0x08` with the window.
  The count is a signed dword that each append decreases. The
  [completion reply serializer](../script/delegate-command-producer.md#completion-reply-serializer)
  page records the same for the scalar writers. The item leaf writers
  `0x00791870`, `0x00791A30` and `0x00791AA0` and the trailer leaf
  `0x00791910` are covered here.
- The text writer `0x007916A0` is the only leaf that compares the count. It
  takes the uncut path when the text length is below the count
  (`0x00791725` to `0x00791736`, signed compare) and otherwise runs the cut
  at `0x00791738` to `0x0079176E`. INFERRED, as on the serializer page: the
  cut leaves exactly count bytes of text. The helper roles in the cut were not
  traced. The record it writes is the tag, the text and a zero byte
  (`0x00791708`, `0x007917AA`). With the terminator that is the text length
  plus 3.
- In `0x006E2FB0` the buffer occupies frame offsets `+0x68` to `+0xE7` after the
  prologue (`0x006E300C`, `0x006E3036`) and the stack cookie sits at `+0xE8`
  (`0x006E2FCB`, five pushes later). In `0x00894AB0` the buffer occupies `+0x40`
  to `+0x7F` (`0x00894AF5`, `0x00894B0A`) and the cookie sits at `+0x80`
  (`0x00894AC8`). Both exits pass the cookie to `0x009D20F4`
  (`0x006E314B`, `0x00894BB2`), which compares it with `0x012EA8B0` and jumps
  to `0x009DF74C` on a mismatch. That routine pushes `0xC0000409`
  (`0x009DF83C`), calls import slot `0x00F3E1CC` (`0x009DF841`) and passes
  the result and the pushed value to import slot `0x00F3E2F8` (`0x009DF848`).
  The import name entries of the two slots read `GetCurrentProcess` and
  `TerminateProcess`.

Derived bounds, counting the terminator:

| Window | Record bytes that fit | Longest text as the only record | Integers that fit |
| --- | --- | --- | --- |
| `0x80` | `0x7F` | 125 bytes | 25 |
| `0x40` | `0x3F` | 61 bytes | 12 |

INFERRED: a stream one byte longer than the window overwrites the low byte of
the stack cookie. Unless the byte written equals the byte it replaces, the
check at the routine's exit fails and the process is terminated. A text
argument overruns by one to three bytes whenever fewer than its length plus 3
bytes are left, which includes every cut text under the cut inference above.
The block has already been handed to the builder before the exit check
(`0x006E30D3`, `0x00894B65`), so whether the message leaves the client first
is UNPROVED.

## Reproduction

Read the 13 dwords at file offsets of `0x00FE10C0` and `0x00FE10F8` and the
RTTI records at the dword before each table. Scan `.rdata` for RTTI records
whose base class array holds the type descriptor `0x012C3F90`. Disassemble
`0x0078F5E0` to
`0x0078F7F0`, `0x007900B0` to `0x00790470`, `0x007906C0` to `0x00791030`,
`0x007915E0` to `0x00791CA0`, `0x00792390` to `0x00792510`, `0x00792B70`,
`0x007933A0`, `0x006E2E40` to `0x006E3160`, `0x006F5260`, `0x0075E230` to
`0x0075E670`, `0x00894AB0` to `0x00894CA0`, `0x009D20F4` and `0x009DF74C` to
`0x009DF850`. Scan `.text` for `E8` and `E9` `rel32` targets
equal to each routine and the whole file for its four-byte address.

## Open

- The source name of the writer class and of its methods.
- Any computed call to the methods and routines listed with no direct caller:
  `0x00790100`, `0x00790150`, `0x007901A0`, `0x00790240`, `0x00790290`,
  `0x007902E0`, `0x00790330`, `0x00790380`, `0x00790470`, `0x00790B20`,
  `0x00790F70`, `0x0078F750`, `0x0078F770`, `0x0078F800`.
- Whether any routine outside the eight constructing ones holds an inlined
  copy of a writer method, in particular of the tag `0C` and `0D` bodies,
  which have no separate leaf.
- The use of table `0x01057400`.
- The exact length that the text cut at `0x00791738` leaves. The helpers
  `0x00447260`, `0x00445E50` and `0x00448B70` were not traced.
- What the constructor byte at writer `+0x21` was for.
- What the item qword identifies, and the layout of the entry that
  `0x006EE480` and `0x006EE3E0` return.
- Whether any caller bounds the argument or result list before the packers
  run, and whether any shipped script can pass or return enough values to
  exceed a window.
- Whether an overrunning message is transmitted before the cookie check ends
  the process.
- The two calls between the writer and the record constructor in
  `0x0075E230`, `0x0075E3A0` and `0x0075E510`, to `0x00D3AB60` and
  `0x00D3AAE0`, were not traced.
- No runtime execution or live wire behaviour was observed.

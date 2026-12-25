# Tagged parameter stream tags 0x07 to 0x0C

This page closes part of the "Not established" list of the
[tagged parameter stream](tagged-parameter-stream.md) page for tags `0x07` to
`0x0C` and for the text of tag `0x02`. It records the reader output layout of
each tag, the visitor slot each tag calls in every visitor class of the image,
the writer routines the image holds for the same tags, and which of those
writers are referenced.

It does not restate what is already tracked:

- The decoder loop, the widths, the exit on tags `0x0D` and above and the
  carrier bounds are on the [stream page](tagged-parameter-stream.md#decoder-loop).
- The SendLog visitor effects are in
  [SL-06](../script/sendlog-sink-chain.md#sl-06-parameters).
- The c2s item writer, the counted form and the tag `0x09` trailer are owned by
  `xivl-client-structs:manifests/player_command_wire_contract.json`
  (`serializer.item`, `serializer.finalizer`) and
  `xivl-client-structs:docs/command-talk-native-contract.md`, with the
  completion route on the
  [producer page](../script/delegate-command-producer.md#item-control-runs).

## Artifact and method

Retail Windows 1.23b `ffxivgame.exe`, size `15996808`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. Static analysis only.

Tools: `llvm-objdump -d` over the cited ranges for every instruction claim, a
PE section reader in Python for vtable words and for the call and data
reference scans, and the tracked RTTI catalog `config/ffxivgame.rtti.json` for
class names.

The reference scans are byte scans. The call scan matches every `E8` and `E9`
rel32 in `.text` whose target equals the routine. The data scan matches the
routine address as a little-endian dword in every section. Neither sees a
computed target. For the four writer methods of tags `0x0A` to `0x0D` the call
scan was also run over `0F 80..8F` rel32 targets and found none.

Tiers: STATIC is an instruction or data cell of this image. INFERRED is a
conclusion named in the text. UNPROVED is a claim the evidence does not settle.

## Verdict

| Claim | Tier |
| --- | --- |
| Tags `0x07`, `0x09`, `0x0A`, `0x0B` and `0x0C` have fixed widths of 8, 17, 10, 9 and 2 bytes with the tag byte | STATIC |
| Tag `0x08` has a width of `3*N + 7` taken from its own count byte | STATIC |
| Every multibyte field of these tags is big-endian on the branch the image selects | STATIC |
| Tag `0x0C` calls visitor slot `+0x30`, and that slot is an empty `RET 4` in every decoding visitor class | STATIC |
| The image holds writer routines for tags `0x0A`, `0x0B`, `0x0C` and `0x0D` | STATIC |
| No call or data reference to those four writer routines exists in the image | STATIC, by byte scan |
| The client does not emit tags `0x0A`, `0x0B`, `0x0C` or `0x0D` | INFERRED |
| The client emits tags `0x07`, `0x08` and `0x09` only from the item path | STATIC for the references, INFERRED for "only" |
| R, S and P of an incoming `0x07` or `0x08` are the binding reference, slot and package the writer puts there | INFERRED |
| The tag `0x09` visitor passes the first value with the first saved entry and the second value with the second | STATIC |
| The tag `0x0B` value is a 64-bit group handle id | INFERRED |
| The tag `0x02` text is a byte string ended by one zero byte, copied unchanged | STATIC |
| The tag `0x02` bytes are UTF-8 | INFERRED |
| The meaning of the tag `0x0C` byte | UNPROVED |

## Visitor classes

The decoder `0x007906C0` calls one slot per tag on the object its argument
points to (`0x0079074B..0x007909AF`). The catalog lists seven tables with a
slot count of 13: a base and the six below. The base is
`Application::Lua::Script::Common::NetworkParameterUnpacker::FunctorInterface`
at `0x00FE10C0`. Its slots `+0x04..+0x30` all hold `0x009D364D`. The
constructors `0x0078F5E0` and `0x00793210` store the base table and then
`0x00FE10F8` and `0x00FE11B0` (`0x0078F607..0x0078F615`,
`0x00793237..0x00793247`).

| Table | Catalog class | Use |
| --- | --- | --- |
| `0x00FE1178` | `Functor<Component::Lua::GameEngine::FunctionKickValueList>` | `0x012F`, `0x0130`, `0x00CC` |
| `0x00FE1140` | `Functor<Component::Lua::GameEngine::FunctionCallValueList>` | `0x0133` |
| `0x00FE11B0` | `Functor<Component::Lua::GameEngine::ReturnValueList>` | `0x00790B20`, no reference found |
| `0x010574EC` | `s_SendLogParameterUnpackFunctor` | SendLog |
| `0x01057438` | `StartServerOrderEventFunctionChecker::UnpackerFunctor` | `0x0130` dependency collector |
| `0x00FE10F8` | `Application::Lua::Script::Common::NetworkItemListPackFunctor` | the c2s item writer, see below |

The Use column repeats the
[stream page](tagged-parameter-stream.md#visitor-effects-by-carrier) for the
first five rows. The class names are the catalog's rendering of the RTTI
records, without the anonymous namespace prefix the catalog gives three of
them.

Slot called by each tag, read from the decoder and its jump table
`0x007909E0` (STATIC). The site is the load of the slot:

| Tag | Slot | Site |
| --- | --- | --- |
| `0x03`, `0x04` | `+0x04` | `0x0079074D` |
| `0x00` | `+0x08` | `0x0079076C` |
| `0x01` | `+0x0C` | `0x00790792` |
| `0x02` | `+0x10` | `0x007907F9` |
| `0x06` | `+0x14` | `0x0079085C` |
| `0x07` | `+0x18` | `0x00790895` |
| `0x09` | `+0x1C` | `0x007908CA` |
| `0x08` | `+0x20` | `0x0079090A` |
| `0x0A` | `+0x24` | `0x0079094D` |
| `0x0B` | `+0x28` | `0x0079097A` |
| `0x05` | `+0x2C` | `0x0079083F` |
| `0x0C` | `+0x30` | `0x007909A9` |

Slot order is not tag order: tag `0x09` uses the slot before tag `0x08`, and
tag `0x05` uses the slot after tag `0x0B`.

Slot contents for the tags of this page, read as dwords from each table
(STATIC):

| Slot | `0x00FE1178` | `0x00FE1140` | `0x00FE11B0` | `0x010574EC` | `0x01057438` | `0x00FE10F8` |
| --- | --- | --- | --- | --- | --- | --- |
| `+0x18`, tag `0x07` | `0x00793DB0` | `0x00793A40` | `0x00793550` | `0x00776340` | `0x00776340` | `0x0078F6E0` |
| `+0x1C`, tag `0x09` | `0x00792610` | `0x00792610` | `0x00792610` | `0x00776340` | `0x00776340` | `0x0078F6F0` |
| `+0x20`, tag `0x08` | `0x00793ED0` | `0x00793B60` | `0x00793680` | `0x00776340` | `0x00776340` | `0x0078F700` |
| `+0x24`, tag `0x0A` | `0x00776340` | `0x00776340` | `0x00776340` | `0x008A2BE0` | `0x00776340` | `0x0078F710` |
| `+0x28`, tag `0x0B` | `0x00776340` | `0x00776340` | `0x00776340` | `0x008A2C00` | `0x00776340` | `0x0078F720` |
| `+0x30`, tag `0x0C` | `0x00776340` | `0x00776340` | `0x00776340` | `0x00776340` | `0x00776340` | `0x0078F740` |

`0x00776340` is `RET 4` (SL-06). So tags `0x0A` and `0x0B` have an effect only
in SendLog, and tag `0x0C` has none in any carrier. The `ReturnValueList`
slots `0x00793550` and `0x00793680` were not traced.

`NetworkItemListPackFunctor` does not consume values. Its constructor
`0x0078F5E0` sets byte `+4` to `0xFF` and dword `+8` to `0xE0000000`. Each slot
stores a constant at byte `+4`: the tag number for every tag except the
booleans, which both store 3 (`0x0078F690..0x0078F744`). Slots `+0x18` and
`+0x20` also copy the first dword of their argument to `+8`
(`0x0078F6E0..0x0078F6ED`, `0x0078F700..0x0078F70D`). The item writer
`0x00790BA0` runs the decoder over its own buffer with this object and then
compares byte `+4` with 7 and 8 and dword `+8` with the new reference
(`0x00790C26..0x00790C6D`). STATIC. INFERRED: the object reports the kind and
reference of the last record in the buffer, which is how the writer finds a
run to extend.

## Reader output by tag

All readers take the cursor, the remaining length, an output pointer and the
address of the remaining length. They skip the tag byte and return the advanced
cursor. The byte order test on `0x0134B368` is the one the
[stream page](tagged-parameter-stream.md#tag-table) describes.

### Tag 0x07

`0x00791D60` reads tag offsets 1 to 4 as a reversed dword, offsets 5 and 6 as a
reversed word and offset 7 as a byte (`0x00791D92..0x00791DD2`). It writes the
dword to output `+0`, the byte zero-extended to output `+4` and the word
zero-extended to output `+8` (`0x00791DDC..0x00791DE4`). It subtracts 8 from
the remaining length and advances the cursor to tag offset 8
(`0x00791DF5..0x00791DFA`). STATIC.

So the 12-byte output is R, P, S in that order, while the wire order is R, S,
P.

The function visitors pass these to the resolver `0x0075B120` as the address of
R, the address of P and the value of S, after the visitor context at `+4` and a
result pointer (`0x00793DE8..0x00793E02`). The resolver is a stub, as the
[stream page](tagged-parameter-stream.md#item-tags-do-not-decode-in-this-image)
records.

The writer `0x00791870` emits the same three fields from the item path. The
tracked contract names them the resolved binding-reference dword, the slot low
word and the package low byte (`player_command_wire_contract.json`,
`serializer.item`).
INFERRED: an incoming R, S and P would carry the same three roles, since one
codec class pair reads and writes them. No reader in this image uses the values,
so the image cannot confirm it.

### Tag 0x08

`0x00793290` reads N at tag offset 8 before anything else and computes the
advance `3*N + 6` past the tag byte (`0x00793299..0x0079329D`). It stores R at
output `+0` and appends N pairs to the vector at output `+4` through
`0x00793080`. Each pair is a word read reversed and the byte after it. The
append argument holds the byte first and the word second
(`0x00793356..0x0079336F`), the same P then S order as tag `0x07`. After the
first pair the cursor skips one more byte, which is the count byte
(`0x0079334F..0x00793353`). STATIC. The stream page has the consequences of
N equal to 0 and of the unread trailer.

### Tag 0x09

`0x00791E00` reads tag offsets 1 to 8 reversed into output `+0..+7` and tag
offsets 9 to 16 reversed into output `+8..+0xF` (`0x00791E37..0x00791EB1`). It
subtracts `0x11` from the remaining length and advances to tag offset 17
(`0x00791EF8..0x00791EFD`). So the payload is two 64-bit big-endian integers,
M1 then M2, each stored as a low dword followed by a high dword. STATIC.

Visitor slot `+0x1C` is `0x00792610` in the three function visitors. It reads
the vector of saved entries at visitor `+0x10` and `+0x14`, whose elements are
four bytes each (`0x00792648..0x00792657`):

- With one saved entry it calls `0x0075B180` with the visitor context, that
  entry, the two dwords of M1 and three zero dwords
  (`0x00792671..0x00792688`).
- With more than one it passes the first entry with M1 and the second entry
  with M2 (`0x007926A0..0x007926E0`).
- With a null or empty vector it calls `0x009D22B4` (`0x0079264D`,
  `0x0079269B`).

STATIC. `0x0075B180` is `RET 0x1C`, so nothing is attached, as the stream page
records. The tag `0x07` slot appends one entry on its failure arm when the
vector holds fewer than two (`0x00793E5D..0x00793E84`), so a `0x09` that
follows a `0x07` finds an entry. M2 is ignored when only one entry is saved.

On the writer side the item writer `0x00790BA0` sets writer byte `+0x20` on
every item. It copies the item argument's dwords `+0x10` and `+0x14` to writer
`+0x10` when that pair is zero, else to writer `+0x18` when that pair is zero,
and clears byte `+0x20` when both pairs are already nonzero
(`0x00790BD2..0x00790C11`). The finalizer `0x00790400` emits tag `0x09` from
those two pairs when byte `+0x20` is set and the closed flag is clear
(`0x00790406..0x00790448`). STATIC. The tracked contract identifies the copied
value as the first eight-byte field of the item record
(`player_command_wire_contract.json`, `serializer.finalizer`). So M1 is the
first nonzero field written and M2 the second, and an item written after both
are filled suppresses the tag. INFERRED: tag `0x09` is the per-item record
field for the one or two preceding item entries. The meaning of that field to a
server is not established there or here.

### Tag 0x0A

`0x00791F10` reads two reversed dwords at tag offsets 1 to 4 and 5 to 8 and a
byte at offset 9, into output `+0`, `+4` and `+8`
(`0x00791F42..0x00791F9C`). It subtracts `0x0A` and advances to tag offset 10
(`0x00791FAD..0x00791FB2`). STATIC.

Only the SendLog visitor keeps it. `0x008A2BE0` copies the three fields to
visitor `+0x28`, `+0x2C` and `+0x30`. SL-06 follows them to global elements 45,
46 and 47. `0x00785120` passes the address of record `+0x20`, the dword at
`+0x24` and the zero-extended byte at `+0x28` to `0x00769C40`
(`0x00785141..0x00785150`), which writes elements `0x2D`, `0x2E` and `0x2F`
through `0x004D3390`, the routine SL-06 records as the integer variant append
(`0x00769C40..0x00769C96`). STATIC. So the three fields reach the formatter as
three integers. Their meaning depends on the text row that reads those elements, which is not
established.

### Tag 0x0B

`0x00791FC0` reads tag offsets 1 to 8 reversed into output `+0..+7`, subtracts
9 and advances to tag offset 9 (`0x00791FEB..0x00792058`). STATIC. The payload
is one 64-bit big-endian integer.

Only the SendLog visitor keeps it. `0x008A2C00` copies the two dwords to
visitor `+0x20` and `+0x24`. SL-06 follows them to parameter record `+0x18` and
`+0x1C`, and from there through `0x007898E0` to element 48.
[Group name in text row 33626](../script/work-nesting-arrays.md#group-name-in-text-row-33626)
records that the same two record dwords hold a group handle id when a group
control is the operand, and that `0x007898E0` resolves a nonzero pair to the
group name. INFERRED: the tag `0x0B` value is a 64-bit group handle id and
element 48 receives that group's name. This answers the SL-04 item on the tag
11 value by joining two tracked pages. No instruction was added to that chain
here.

### Tag 0x0C

The decoder reads the byte at tag offset 1 inline, subtracts 2 from the
remaining length, advances to tag offset 2 and calls slot `+0x30` with the byte
(`0x0079098E..0x007909AF`). STATIC. Every decoding visitor has `RET 4` there,
so the byte is dropped in every carrier. `NetworkItemListPackFunctor` records
only the kind `0x0C` (`0x0078F740`). The image therefore gives the byte no
reader-side meaning.

## Tag 0x02 text

The decoder constructs a string object with `0x00445CF0`, assigns from the
address after the tag byte with `0x004489C0`, then scans for the zero byte
itself to advance the cursor and the remaining length
(`0x007907A1..0x007907F5`). `0x004489C0` measures to the first zero byte,
reserves, copies that many bytes and stores a terminator. It has no test of any
byte other than the comparison with zero (`0x004489C0..0x00448A00`). Its
callees `0x00447010` and `0x009D5110` were not opened. STATIC.

So:

- The text ends at the first zero byte. There is no length prefix, no padding
  rule and no maximum.
- An empty string is the two bytes `02 00`.
- Bytes `0x01..0xFF` are copied unchanged. The decoder does not validate,
  convert or unescape them, and a byte that equals a tag number is not treated
  as a tag inside the text.
- The decoder applies no encoding. The `Utf8String` name of the cell type in
  `xivl-client-structs:docs/command-talk-native-contract.md` is the basis for
  reading the bytes as UTF-8. INFERRED.

The c2s string writer `0x007916A0` writes the tag, the bytes and one zero byte,
as the
[completion serializer](../script/delegate-command-producer.md#completion-reply-serializer)
records.

## Writer routines in the image

The parameter writer keeps its cursor at `+4`, its remaining count at `+8` and
a closed flag at `+0x22`. Besides the writers the tracked contracts cover, the
image holds these (STATIC):

| Tag | Writer method | Encoder | Bytes written |
| --- | --- | --- | --- |
| `0x0A` | `0x00790240` | `0x00791B30` | tag, two reversed dwords from argument `+0` and `+4`, the byte at argument `+8` |
| `0x0B` | `0x00790290` | `0x00791BF0` | tag, eight bytes reversed from the argument |
| `0x0C` | `0x00790330` | inline `0x0079034E` | tag, one byte argument |
| `0x0D` | `0x00790380` | inline `0x007903A9` | tag, two byte arguments, then a block copied with `0x009D4600` whose length is an argument |

Each steps the cursor back over the `0x0F` terminator, writes its record and
writes a new `0x0F` (`0x0079026D`, `0x007902BD`, `0x00790367`, `0x007903DE`).
The tag `0x0D` writer also sets the closed flag, so no later record can be
added (`0x007903F2`). The `0x0A` and `0x0B` layouts mirror the readers
`0x00791F10` and `0x00791FC0`.

References, by the byte scans of the method section:

| Routine | Call references | Data references |
| --- | --- | --- |
| `0x00790240`, tag `0x0A` method | none | none |
| `0x00790290`, tag `0x0B` method | none | none |
| `0x00790330`, tag `0x0C` method | none | none |
| `0x00790380`, tag `0x0D` method | none | none |
| `0x00791B30`, tag `0x0A` encoder | `0x00790263` only | none |
| `0x00791BF0`, tag `0x0B` encoder | `0x007902B3` only | none |
| `0x00791870`, tag `0x07` encoder | `0x00790C88` only | none |
| `0x00791A30`, `0x00791AA0`, tag `0x08` encoders | `0x00790C5B`, `0x00790C78` | none |
| `0x00791910`, tag `0x09` encoder | `0x00790448` only | none |
| `0x00790BA0`, item writer | `0x006F5307` only | none |
| `0x00790400`, tag `0x09` finalizer | `0x006E3062` only | none |

A linear `llvm-objdump` listing of `0x0078F700..0x00794200` holds seven byte
stores of an immediate `0x0A`, `0x0B` or `0x0C`. Three write at a register
pointer with no displacement: `0x00791B34`, `0x00791BF4` and `0x0079034E`.
Three are the `NetworkItemListPackFunctor` kind stores at object `+4`
(`0x0078F710`, `0x0078F720`, `0x0078F740`). One writes `0x0B` to a stack slot
(`0x0078FF23`) and was not traced. The listing does not show a tag stored from
a register.

INFERRED from the two tables:

| Tag | Does the client emit it |
| --- | --- |
| `0x07`, `0x08` | Yes, from the item writer `0x00790BA0`, reached from `0x006F5260` |
| `0x09` | Yes, from the finalizer on the route through `0x006E3062`. The completion route does not call it, as the producer page records |
| `0x0A`, `0x0B`, `0x0C` | No reference reaches a writer. The client reads these tags and never writes them |
| `0x0D` | No reference reaches the writer |

The limits of this inference are in Open.

## Skipping a tag without knowing its meaning

A reader that only needs to step over a record can do so for every tag of this
page, because no width depends on anything outside the record:

| Tag | Step, with the tag byte | Needs |
| --- | --- | --- |
| `0x07` | 8 | nothing |
| `0x08` | `3*N + 7` | the count byte N at tag offset 8 |
| `0x09` | 17 | nothing |
| `0x0A` | 10 | nothing |
| `0x0B` | 9 | nothing |
| `0x0C` | 2 | nothing |

Tag `0x02` needs a scan for the zero byte. Tag `0x0D` cannot be stepped over
from the reader side: the decoder stops at it and reads no length. The writer
`0x00790380` takes the block length as its fourth argument and stores only its
first two byte arguments and the block (`0x007903A9..0x007903CC`). Whether
either byte carries the length is not established.

On a tag byte above `0x0F` the client stops decoding with no error and keeps
the values decoded so far, as the
[decoder loop](tagged-parameter-stream.md#decoder-loop) section records. A
reader that mirrors the client should treat tags `0x0D`, `0x0E`, `0x0F` and any
higher byte as the end of the list.

## Leads for a sender

These follow from the tables above and are stated as leads, not as observed
retail behaviour.

- Tags `0x0A`, `0x0B` and `0x0C` sent in `0x012F`, `0x0130`, `0x0133` or
  `0x00CC` are consumed with no argument and no error flag. Later arguments do
  not shift, and the value is lost.
- In SendLog, tags `0x0A` and `0x0B` fill fixed fields, so a second record of
  the same tag replaces the first (SL-06).
- Tag `0x0C` has no effect in any carrier.
- A `0x08` record is stepped by its own count byte with no check against the
  carrier length.
- The fields the client writes for an item (`0x07`, `0x08`, `0x09`) are not
  usable in the other direction, since the resolver and attach routines are
  stubs.

## Open

- The meaning of the tag `0x0C` byte. No reader uses it and no reference
  reaches its writer.
- The meaning of the tag `0x0A` fields beyond "three integers in global
  elements 45, 46 and 47". The text rows that read those elements were not
  identified.
- The server meaning of M1 and M2 of tag `0x09`, and whether R of an incoming
  item record is an actor id.
- Whether a writer for tags `0x0A` to `0x0D` is reached through a computed
  call, or whether another routine outside `0x0078F700..0x00794200` builds
  these tags by hand. The scans cover direct `E8` and `E9` targets and dword
  cells only.
- The block layout of tag `0x0D` and what the two byte arguments of
  `0x00790380` mean. The reader side of `0x0D` is the first-tag test of
  [UserData](../event/user-data-receiver.md#first-tag-and-materialized-arguments).
- The `ReturnValueList` slots `0x00793550` and `0x00793680`, and what reaches
  `0x00790B20`.
- What the stack store of `0x0B` at `0x0078FF23` belongs to.
- The encoding the Lua side and the text formatter assume for tag `0x02`
  bytes. The decoder is byte transparent, and the UTF-8 reading rests on a type
  name.
- Whether any retail server message carries tags `0x07` to `0x0C` outside the
  SendLog tag `0x0A` samples that SL-06 reports. No capture was read for this
  page.
- No runtime execution or live wire behaviour was observed.

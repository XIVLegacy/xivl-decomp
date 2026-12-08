# Item modifier block and normalItemWork

A full item record carries a presence byte at `+0x29` and 64 bytes at `+0x2A`.
This page records how those bytes become the `_sync` storage that
`normalItemWork` reads on a held item control, and which member reads which
byte.

Labels: STATIC means read from instructions or data in the pinned executable.
SHIPPED means read from installed script bytecode.

## Inputs

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, 1.23b `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000`. Addresses below are VAs |
| Native tools | ghidra-cli 0.2.2 over Ghidra 12.1.4. Table cells, the byte at `0x0130D423` and RTTI names are file reads |

Wire offsets are those of the full item record in
`xivl-client-structs:docs/bazaar-native-wire-contract.md`.

| File under `client/script/` | Bytes | SHA-256 |
|---|---:|---|
| `97qvs89r57y9rr.le.lpb` | 467 | `6ca394625bfe8db15cfa37445f03af7b415ad26d3177064a235084d2bd220ec7` |
| `97qvs89r57y9rr_p.le.lpb` | 1455 | `008c68b70373b9d8decf53d6dc53f1f2d384ddf8ee7e6e5a5e9bddef6a34504c` |
| `1q5x/1q5x89r57y9rr.le.lpb` | 759 | `03331954e7795cd1c820973d74ef975513a4cb1793c3bd78f49568972dc325d7` |
| `1q5x/1q5x89r57y9rr_7vxxvw.le.lpb` | 41430 | `50bd1025ad4ad14c12e51f96f9c73894d990f0c452cd756e0d815d684e5c91f0` |
| `1q5x/1q5x89r57y9rr_p.le.lpb` | 2426 | `c1034a0fbcdb3710060e6adb150d07eb9ce28fa679b18ca1d56384d3cd62f640` |
| `1q5x/wvsx9y/wvsx9y1q5x89r57y9rr.le.lpb` | 695 | `dcebee3ddc9265846f67f0617350f0867ca2adc89ece12946f845c2f52c58f4e` |
| `1q5x/wvsx9y/wvsx9y1q5x89r57y9rr_7vxxvw.le.lpb` | 7026 | `d44575e450e425d34517e31e56b7712a83e20d5dfa9062f05b53c05a970fb77e` |

## From the record to the item object

STATIC. The record decoder `0x0076B760` tests wire byte `+0x29`. When it is not
zero it makes a vector of `0x40` bytes and copies wire `+0x2A` into it. The
`ItemBuilder` constructor `0x006EF520` copies that vector to builder `+0xC0`
(`0x006EF57A -> 0x00722F10`). The `NormalItem` constructor `0x006EFE70` stores
the item work registry at item `+0xC0` (`0x006EFEB2`), writes vtable
`0x00FD5C84`, copies the vector to item `+0xC4` (`0x006EFEB9..0x006EFEC5`) and
registers the item by its 64-bit item id through `0x00770F90`.

## Work objects by item id

STATIC. The registry holds one `Work::Memory::Operator` (vtable `0x0110E2AC`)
for each item id, made by `0x00CCC590` with argument 0 in `0x00770F90` or in the
get-or-create `0x00771120`. The `NormalItem` destructor body `0x006E9430` calls
`0x00769EE0`, which destroys the Operator only when the registry entry counts
one item object with that id, and otherwise removes this object from the entry.

The control creator `0x006E2770` tests the family dword at item `+0x84`
(`0x006E27D4`). Family 0 is the `Normal` item family, whose items are built as
`NormalItem`. See
[held item script class](virtual-item-creation.md#held-item-script-class). For
family 0 the creator takes the Operator of the item id
(`0x006E27E8..0x006E2806`) and passes it to each of the three control
constructors `0x00CC81E0`, `0x00CC8140` and `0x00CC80A0` (argument pushes
`0x006E2844`, `0x006E287C` and `0x006E28B9`, calls `0x006E2855`, `0x006E288D`
and `0x006E28CA`). The ordinary
constructor `0x00CC80A0` forwards it as the work argument of the factory
`0x00CD9360`, which looks up the work record of that Operator through
`0x00CEAC50`, makes one through `0x00CEAF60` when there is none, and installs it
on the new instance. For another family the argument is 0. A second creator,
`0x006E2970`, makes the same family test and passes the Operator to the control
constructor `0x00CC8280`. The two creators are the direct callers of
`0x00771120`.

## Applying the block

STATIC. The `NormalItem` virtual at vtable `+0x14` is `0x006E94D0`. When the
vector at item `+0xC4` is not empty it calls `0x00765CF0` with the item id and
the vector, then empties the vector (`0x0071D2F0`). When the vector is empty it
does nothing, so a record without a modifier block leaves the bytes the Operator
already holds for as long as that Operator lives. See "Order of construction and
destruction".

`0x00765CF0` finds the registry entry of the id and calls Operator vtable `+0x2C`
(`0x00CCBAF0`) with the bytes. That body takes the container index from the byte
at `0x0130D423`, whose file value is 2, the `_sync` container. The
`SyncContainer` (vtable `0x0110EF34`) slot `+0x20` is `0x00CFD560`, which calls
access slot `+0x1C` with its buffer, its provider and the input. The default
access is `SimpleAccess` (vtable `0x0110ECDC`), whose slot `+0x1C` is
`0x00CFE800`. Container construction clears the provider at container `+0x0C`
(`0x00CFE2B0`). With no provider (`0x00CFE82B..0x00CFE838`) `0x00CFE800` takes
the branch at `0x00CFE8D6`, which copies the input and swaps the copy into the
container buffer, so the `_sync` buffer becomes the 64 input bytes.

The four control constructors `0x00CC80A0`, `0x00CC8140`, `0x00CC81E0` and
`0x00CC8280` pass 0 for the factory argument that
`0x00CD9360` hands on as the second argument of the work record maker
`0x00CEAF60` (`0x00CD98C5..0x00CD98E1`), and the record constructor `0x00CE64A0`
replaces the access objects through `0x00CCB920` only for another value.
Operator slot `+0x3C` (`0x00CCBBB0`) can install a provider later through
`SyncContainer` slot `+0x38` (`0x00CFE640`). Its callers are not enumerated
here. With a provider,
`0x00CFE800` first sizes an empty buffer through the provider and then copies the
smaller of the input and buffer lengths into it (`0x00CFE83E..0x00CFE8CC`), so a
buffer of at least 64 bytes receives the same 64 bytes.

The resize slot of the same access, `0x00CFE5F0`, keeps the existing prefix and
zero fills the rest when there is no provider, so a declaration made after the
bytes arrived keeps them. See
`xivl-client-structs:docs/work-binder-native-contract.md`, "Initial values".

The update end command reaches `0x00703700`. With no full item record in the
update it calls `0x006F7880` and then the publication body `0x007034E0` at once.
A full item record sets manager byte `+0x61`, and the same two calls then run
later from `0x007036E0`. See
[player-trade item publication](../net/player-trade-item-publication.md#dirty-slot-publication).

`0x007034E0` has three branches by package key. Key `0xFD` (dword `0x00FE0510`)
goes to `0x007030D0` and does not call `0x006EE550`. Key `0xFC` (dword
`0x00FE0514`) calls `0x006EE550` at `0x00703608`. Every other key calls it at
`0x00703659`, before the `_onUpdateItemPackage` publisher `0x00702E30`.
`0x006EE550` calls item virtual `+0x14` for the item in each changed slot.

A second caller of `0x00765CF0`, `0x0089B9E0`, is a command virtual (vtable cell
`0x0105725C`). The message that builds that command is not identified here.

## Order of construction and destruction

The destructor path above destroys an Operator only with the last item object of
its id. These STATIC facts order the item objects of one update, from its start
command to its publication.

A package copy constructor `0x006EF160` copies each occupied slot through
`0x006E0AA0`, which calls item virtual `+0x04`. For a `NormalItem` that is
`0x006EFF90 -> 0x006EFF00`, which builds a second object and registers it through
`0x00770F90`. A staged copy therefore holds its own item objects, and an edit of
the staged copy does not destroy an object of the committed package.

Full item records do not build item objects when their command runs.
`0x006F4490` queues one `ItemSheetLoadRequest` (vtable `0x00FD5A40`) for each
record on the queue at manager `+0x28` (`0x006F4623..0x006F462E`) and sets byte
`+0x61`. The request virtual at `+0x0C` is `0x006F7A60`. It builds the item
through `0x006F18C0` and only then writes the slot through `0x006EE0F0`, which
destroys the item already there (calls `0x006F7BE7` then `0x006F7C3F`, and
`0x006F7B2B` then `0x006F7B89` for key `0xFC`). A request whose owner control no
longer resolves builds nothing.

The deferred end path queues an `ItemSheetLoadRequestTerminator` (vtable
`0x00FD556C`) on the same queue (`0x00703781 -> 0x006F1B70`, which adds 4 to the
`+0x24` receiver). The queue pump `0x006EF710` stops taking requests at a
terminator, whose virtual `+0x04` answers 1 (`0x006EF781..0x006EF788`). A taken
request is held by an `ItemSheetLoader` (vtable `0x00FD5A30`) whose virtual
`+0x04`, `0x006E0EF0`, calls the request virtual `+0x0C` and then sets loader
byte `+0x0A`. The pump retires a loader only with that byte set
(`0x006EF9AB`), and consumes the terminator only while no loader is active
(`0x006EFA67`). Consuming it leads to `0x007036E0`.

So within one update every record with a live owner has built its item before
`0x006F7880` frees a committed package, including a mode 2 replacement, and
before its own slot write destroys the item it replaces. An id that has an item
both before and after the update therefore keeps one Operator across it.

## Member offsets

SHIPPED. `ItemBaseClass._onInit` calls the superclass `_onInit`, binds sheets and
loads a word table. It declares no work, and neither does any body of the three
`ItemBaseClass` files or of the two `ActorBaseClass` files above.
`NormalItemBaseClass._onInit` calls the superclass `_onInit` and then
`self:init()`, and `init` assigns `normalItemWork._sync` once with the entries
of the table below, in that order, followed by `_assignForChild` 18.

SHIPPED. A search of the 2671 decoded `.lpb` files for the string
`normalItemWork` finds `1q5x/wvsx9y/wvsx9y1q5x89r57y9rr_7vxxvw.le.lpb` above and
`7vxx9w6658p335s/7vxx9w6658p335s65o.le.lpb`, a developer command that names the
member in its help text and takes item work by path.

STATIC. The declaration walker `0x00D1E0F0` asks each descriptor for its width
through slot `+0x0C`. A width that is a multiple of 8 starts on the next byte
boundary (`0x00D1E59F..0x00D1E5B9`) and the cursor then advances by the width
(`0x00D1E5BD..0x00D1E5CD`). The integer descriptors answer 8, 16 and 32 bits
(`0x00D2DE10`, `0x00D2DE20`, `0x00D2DE40`). `ArrayInformation` (vtable
`0x0110F804`) slot `+0x0C`, `0x00D259E0`, multiplies the element width by the
element count (`0x00D258E0`). No wider alignment is applied.

STATIC. The readers of a 1, 2 and 4 byte integer (`0x00D11C70`, `0x00D11CF0`,
`0x00D11E50`) copy that many bytes from the container buffer into an x86
register, so the order is little-endian. The byte position is the level base of
the declaring class plus the member offset (`0x00CE4550`). A level base counts
the sizes declared by earlier levels (`0x00CE5BF0`), and the scripts above
declare none, so the base is 0.

| Block offset | Member | Type |
|---:|---|---|
| 0 | `life` | `integer32` |
| 4 | `use` | `integer16` |
| 6 | `materiaId` | `integer32` |
| 10 | `materiaLife` | `integer32` |
| 14 | `mainQuality` | `integer8` |
| 15 | `subQuality` | `integer8` array of 3 |
| 18 | `polish` | `integer32` |
| 22 | `param1` | `integer32` |
| 26 | `param2` | `integer32` |
| 30 | `param3` | `integer32` |
| 34 | `fitness` | `integer16` |
| 36 | `materiaType` | `integer8` array of 5 |
| 41 | `materiaGrade` | `integer8` array of 5 |
| 46 | `_assignForChild` | 18 bytes |

The members and the reserve total 64 bytes, the size of the block.

## Limits

These ranges do not establish what a server puts in the block, whether any path
installs a storage provider on an item Operator, the message that
reaches `0x0089B9E0`, the time between a record and the construction of its item
object, whether a later update can reach `0x006F7880` while requests of an
earlier one are pending, what a held control reads after the last item of its id
is destroyed, or how any widget draws a member.

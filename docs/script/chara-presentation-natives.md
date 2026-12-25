# CharaBase presentation natives

Call contracts for seven natives registered on `CharaBase`:
`_setDisplayName`, `_getLocation`, `_lookAtDirection`, `_isNameplateVisible`,
`_setNameplateGauge`, `_updateGroup` and `_runCharaSchedulerFromMidstream`.
Each contract gives the declared argument and return lists, the cells the
callback reads, what it stores or sends and what happens when the receiver
resolves to no element. The page also names the neighbour callback
`0x006FA220`.

Pages that own the state behind these natives are linked and not restated:

- the name structure and its packet writer on
  [SetActorName display-name id 0 and the speaker name](../resource/display-name-id-zero.md)
- the look-at records and their arbiter on
  [Chara look-at records and their consumers](../actor/chara-look-at-consumers.md)
- the `0x0130` frame and its send gate on
  [Client update requests](../net/client-update-requests.md)
- the nameplate suppression byte on
  [Nameplate mode selection](../actor/nameplate-mode-selection.md#suppression-byte)
- the one-target action record on
  [Action effect request records](../net/action-effect-requests.md)
- the layout dword of a `CharaElement` on
  [Minimap base tiles](../resource/minimap-base-tiles.md#scene-layout-and-page-inputs)

## Input and method

Input: retail Windows 1.23b `ffxivgame.exe`, PE32 x86, preferred image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are preferred VAs. No client code ran.

Instructions were read with `llvm-objdump` 21.0.0 (`-d`, Intel syntax) over
the original file. Name literals, vtable words and the constants at
`0x00FD865E` and `0x0130CED8` were read from the file bytes through the PE
section table with Python. Caller lists are a byte scan of `.text` for
`E8 rel32` and `E9 rel32` to the stated target, so they cover direct calls
and jumps only. Class names of vtables come from
`config/ffxivgame.vtable_slots.jsonl`. Script facts come from
`xivl-client-scripts:lua/registry.json` and
`xivl-client-scripts:lua/napi_index.json`.

Tiers: STATIC is read from instructions or data at the cited address.
INFERRED is a join across cited facts that no single instruction states.
UNPROVED has a lead and no closing evidence.

The registrar shape, the type registry order and the cell tags are recorded
in `xivl-client-structs:docs/widget-native-call-contract.md`, sections
Registration and Argument marshalling. The `ExecuteParameters` fields used
below are those of the
[NpcBase parameter block](npc-state-query-natives.md#parameter-block). What a
wrong or missing argument does is on
[native argument failure routes](native-argument-failure-routes.md).

## Verdict

| Claim | Tier |
| --- | --- |
| The seven registrars bind the name literals and callbacks listed under [Registration](#registration), and each is called once, from the class installer `0x007574A0` | STATIC |
| `_setDisplayName` declares `Which<Utf8String,int>`, `int` and no result. A string in cell 0 makes a custom name with id `0xFFFFFFFF` and takes the flag byte from cell 1. Any other cell 0 is read as an int id, and cell 1 is not read | STATIC |
| `_setDisplayName` calls the name writer `0x006FAFF0`, the routine `SetDisplayNameReceiver` slot 1 also calls. Those are the only two direct callers of the writer | STATIC |
| The bodies of the `_setDisplayName` callback and of `0x006FAFF0` build no outgoing record. A later `0x013D` for the same actor overwrites what the native stored, and the native overwrites what an earlier packet stored | STATIC for the shared writer and the two bodies, INFERRED for the overwrite order, UNPROVED for the routines `0x006FAFF0` calls |
| `_setDisplayName` does not map id 0 to `0xFFFFFFFF`. The packet path does | STATIC |
| The last argument of `0x006FAFF0` is a notify byte. With 0 the writer raises no `_onUpdateDisplayName` and does not call the display-name sink. With 1 it does both only when the id, the flag byte or the string differs from the stored name | STATIC for the custom branch, INFERRED for the lookup branch, where the byte travels through the lookup request to `0x006FB280` |
| `_setDisplayName` passes notify 0 only when `0x00CD2820` on the object at P `+0x08` returns the receiver and the word from `0x00CD2660` equals the word at `0x0130CED8`, file value `0xFFFE` | STATIC for the two tests, INFERRED for their reading as thread owner and thread word |
| `_getLocation` declares no argument and the result `int`. It returns the dword at `CharaElement +0xB30` | STATIC |
| That dword is the resolved layout value the scene posts with element event `0x5B`. `_getLocation` therefore returns an integer id and no coordinate | INFERRED |
| `_lookAtDirection` declares `float`, `float`, `float` and no result. It writes slot 0 of both look-at banks as kind 3 at priority `0xC8`, with cells 0 and 1 at record `+0x20` and `+0x24` and cell 2 at the weight `+0x18` | STATIC for the stores, INFERRED for the reading of cells 0 and 1 as angles |
| `_lookAtDirection` reaches no direction field of the element and no send routine | STATIC for the walked path `0x006E4600 -> 0x0075C630 -> 0x00589380 -> 0x005880F0` |
| `_isNameplateVisible` declares no argument and the result `bool`. It returns the inverse of bit 1 of `NamePlate +0x190`, and false when the receiver resolves to no element | STATIC |
| `_setNameplateGauge` declares `int`, `int` and no result. It forwards both ints to `NamePlate` slot 4, `0x006A29C0`, whose whole body is `ret 0x8` | STATIC |
| `_updateGroup` declares `int` and no result. The builder `0x0075E860` receives the address of the receiver identity first and the address of the int second | STATIC |
| `_updateGroup` resolves no element before it reaches the `0x0130` builder, so the builder runs for a receiver that has none | STATIC |
| `_runCharaSchedulerFromMidstream` declares `int`, `float` and no result. Its callback reads both cells, discards the float and calls `0x0075C420` with the int, the same glue `_runCharaScheduler` calls | STATIC |
| `_getLocation`, `_lookAtDirection` and `_runCharaSchedulerFromMidstream` use the element pointer from `0x004D9970` with no null test. A receiver with no element makes the client read through a null pointer | STATIC for the missing test, INFERRED for the fault |
| `0x006FA220` is the callback of `_getGrandOnExtraStat`. It returns bit 0 of the status byte at record `+0x10` as a `bool` | STATIC |
| No decoded script calls any of the seven natives | STATIC for the index, UNPROVED for scripts built at run time |

## Registration

STATIC. Each registrar loads the callback into `ESI`, builds the return list
first and the argument list second, hands both with the callback to a binder
and then builds the name from the literal. The order of the two lists is
established on the
[NpcBase registration section](npc-state-query-natives.md#registration).

| Native | Registrar | Name literal | Callback load, callback | Return list builder | Argument list builder | Binder | Called from |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `_setDisplayName` | `0x00755130` | `0x00FD83A8`, pushed at `0x00755219` | `0x00755167`, `0x00708200` | `0x0072B440` | `0x00741DF0` | `0x00726510` | `0x0075768A` |
| `_getLocation` | `0x0074C440` | `0x00FD7D08`, pushed at `0x0074C529` | `0x0074C477`, `0x006FA650` | `0x00728C20` | `0x0072B440` | `0x00726460` | `0x007577B0` |
| `_lookAtDirection` | `0x0073EDE0` | `0x00FD7438`, pushed at `0x0073EEC9` | `0x0073EE17`, `0x006E4600` | `0x0072B440` | `0x0073CE40` | `0x00726460` | `0x00757900` |
| `_isNameplateVisible` | `0x0074C050` | `0x00FD7CC8`, pushed at `0x0074C139` | `0x0074C087`, `0x006FA550` | `0x00728B70` | `0x0072B440` | `0x00726460` | `0x0075775C` |
| `_setNameplateGauge` | `0x0072E9E0` | `0x00FD6668`, pushed at `0x0072EAC9` | `0x0072EA17`, `0x006E4060` | `0x0072B440` | `0x00583CE0` | `0x00726460` | `0x00757732` |
| `_updateGroup` | `0x0072F1C0` | `0x00FD66D4`, pushed at `0x0072F2A9` | `0x0072F1F7`, `0x006E42E0` | `0x0072B440` | `0x00728C20` | `0x00726460` | `0x00757858` |
| `_runCharaSchedulerFromMidstream` | `0x0072F9A0` | `0x00FD6754`, pushed at `0x0072FA89` | `0x0072F9D7`, `0x006E4900` | `0x0072B440` | `0x0072BA20` | `0x00726460` | `0x00757954` |
| `_getGrandOnExtraStat` | `0x0074B5D0` | `0x00FD7C18`, pushed at `0x0074B6B9` | `0x0074B607`, `0x006FA220` | `0x00728B70` | `0x0072B440` | `0x00726510` | `0x00757621` |

The file bytes at each name literal are the native name in the first column.
All eight call sites lie in `0x007574A0`, which
`xivl-client-structs:docs/scheduler-item-native-contract.md` records as the
`CharaBase` installer.

The list builders load these registry entries.

| Builder | Entries appended | Types |
| --- | --- | --- |
| `0x0072B440` | none | empty list |
| `0x00728B70` | offset `+0x08` | `bool` |
| `0x00728C20` | offset `+0x00` (`0x00728C96`) | `int` |
| `0x00583CE0` | offset `+0x00` twice | `int`, `int` |
| `0x0073CE40` | offset `+0x04` three times (`0x0073CEC7`, `0x0073CF00`, `0x0073CF3A`) | `float`, `float`, `float` |
| `0x0072BA20` | offset `+0x00` (`0x0072BAA4`), then offset `+0x04` (`0x0072BADC`) | `int`, `float` |
| `0x00741DF0` | the `Which` entry from `0x0072C4C0` (`0x00741E59`), then offset `+0x00` (`0x00741E85`) | `Which<Utf8String,int>`, `int` |

The `Which` alternatives of `0x0072C4C0`, built through `0x0072BD30`, are
registry entries 3 and 0 by
`xivl-client-structs:docs/binding-map-native-contract.md`. The first two rows
are read on the
[NpcBase page](npc-state-query-natives.md#registration).

The callbacks have no `E8` or `E9` reference in `.text`. They are reached
through the functor only.

## Shared callback shape

STATIC. Each callback takes one stack argument, the `ExecuteParameters`
block P, and the receiver in `ECX`. Five of the seven resolve an element
with the same steps: `0x00CC7510` on the dword at P `+0x04` returns R, the
callback loads the object pointer `[[R]+4]` and passes the dword at that
object `+0x00` or `+0x04` in `ECX` to a glue routine, and the glue calls
`0x004D9970` on the dword that `ECX` points to with the identity dword
copied from P `+0x0C`. The `+0x04` member is used by `_isNameplateVisible`
and `_setNameplateGauge`, the `+0x00` member by the other three.
`0x004D9970` adds `0x4AC` to its receiver and jumps to
`0x004DE190` (`0x004D9970..0x004D9976`). A null return for an identity that
is not registered is recorded on
[Target lock and decide senders](../net/target-lock-decide-senders.md).

Argument cells are 16 bytes each, with the tag byte at cell `+0x0C`. Each
indexed read is preceded by a bounds test of the cell vector that calls
`0x009D22B4` when the cell is absent, as described on
[native argument failure routes](native-argument-failure-routes.md#0x009d22b4).
`0x005819A0` reads an int cell and `0x0071BAC0` reads a float cell. Both
return the address of the value.

## `_setDisplayName`

Call shape: `chara:_setDisplayName(name, flag)` or
`chara:_setDisplayName(id)`, with no return value.

STATIC, callback `0x00708200`:

- The locals start as id `0xFFFFFFFF` (`0x0070824A`), an empty string
  built by `0x00445CF0` (`0x00708252`) and a flag byte copied from
  `0x00FD865E` (`0x0070825E`), whose file value is 0.
- The tag of cell 0 is compared with 3 (`0x00708286`).
- Tag 3, a `Utf8String`: cell 0 is read through `0x0071CE70`
  (`0x007082B4`) and assigned to the local string (`0x007082BE`). Cell 1 is
  read through `0x005819A0` (`0x007082F2`) and its low byte becomes the flag
  byte (`0x007082F9`). The id stays `0xFFFFFFFF`.
- Any other tag: cell 0 is read through `0x005819A0` (`0x0070831E`) and
  becomes the id (`0x00708325`). Cell 1 is not read. The string stays empty
  and the flag byte stays the `0x00FD865E` byte.
- A notify byte starts at 1 (`0x0070832C`). `0x00CD2820` is called on the
  object at P `+0x08` (`0x00708331`). When its result equals the receiver
  (`0x00708336`), a word is copied through `0x00CD2660` (`0x00708344`) and
  compared with the word at `0x0130CED8` (`0x00708354`), file value
  `0xFFFE`. On equality the notify byte becomes 0 (`0x0070838F`). This is
  the idiom of
  [`_setActorExtraStat`](chara-stat-codec-natives.md#_setactorextrastat),
  where its reading as the thread owner and thread word is INFERRED.
- It calls `0x006FAFF0` on the receiver with the dword at P `+0x04`, the id,
  the address of the string, the flag byte and the notify byte
  (`0x00708394..0x007083B0`).

The callback resolves no element. It works on the `CharaBase` receiver, so
a missing element changes nothing in it.

### Relation to the packet writer

STATIC. `0x006FAFF0` has two `E8` callers in `.text`: this callback at
`0x007083B0` and `SetDisplayNameReceiver` slot 1 at `0x0089D649`. Both write
the name structure at `CharaBase +0x60`. Its two branches, a custom string
for id `0xFFFFFFFF` and a lookup for any other id, are on
[The name structure](../resource/display-name-id-zero.md#the-name-structure).
No instruction in the body of the callback or of `0x006FAFF0` builds a game
message. The routines `0x006FAFF0` calls were not walked for a send.

INFERRED. The native is a local write of the same structure the `0x013D`
receiver writes. Neither path keeps a marker of who wrote last, so the
later call wins. A script name survives only until the next `0x013D` for
that actor, and a packet name only until the next script call.

STATIC. Two differences from the packet path:

- The decoder and the receiver constructor map a wire id of 0 to
  `0xFFFFFFFF`
  ([What the decoder does](../resource/display-name-id-zero.md#what-the-decoder-does)).
  The callback passes an int of 0 unchanged, and `0x006FAFF0` branches on
  `-1` only (`0x006FB08E`). A script id of 0 therefore takes the lookup
  branch.
- The receiver always passes the fifth argument as 1. The callback can pass
  0.

### The notify byte

STATIC. `0x006FAFF0` reads its fifth stack argument at `0x006FB02B`.

- With 0 it sets a local changed byte to 0 (`0x006FB082`).
- With a nonzero value it sets the changed byte to 1 (`0x006FB07B`) when
  the stored id, with `-1` read as 0, differs from the id argument
  (`0x006FB049..0x006FB060`), or the stored byte `+0x58` differs from the
  flag argument (`0x006FB062..0x006FB06C`), or `0x00445DB0` reports that
  the stored string and the new string differ (`0x006FB06E..0x006FB079`).
  `0x00445DB0` returns 1 for strings of different length or bytes and 0 for
  equal ones (`0x00445DB0..0x00445DFA`). With no difference the changed
  byte is 0.
- Custom branch: after the stores, a zero changed byte jumps to the exit
  (`0x006FB0C4..0x006FB0CF`). Otherwise the routine raises
  `_onUpdateDisplayName` (literal `0x00FD44F8`) through `0x00CC7A90` with
  the string and the flag byte as arguments (`0x006FB0D5..0x006FB17A`) and
  then calls the display-name sink through `0x006C3E40` (`0x006FB1AC`).
- Lookup branch: the changed byte is passed to `0x0076FFF0` as its second
  argument (`0x006FB21C..0x006FB233`). `0x006FB280` tests its third stack
  argument at `0x006FB2C9` and, when it is 0, jumps past its own
  `_onUpdateDisplayName` raise (`0x006FB379..0x006FB3A3`) and sink call
  (`0x006FB3E1`) to `0x006FB40B` (`0x006FB2DB`). INFERRED: that argument is
  the changed byte. The join is the follow-up value that
  [Numeric request context and completion](../resource/display-name-id-zero.md#numeric-request-context-and-completion)
  follows from `0x0076FFF0` to `0x006FB280`.

A stored custom name has id `-1`, which the compare reads as 0, and a new
custom name has id argument `-1`. The id compare therefore always reports a
difference for a custom name, and a nonzero notify byte always raises the
callback on that branch.

The sink and its two call sites are on
[group store internals](../net/group-store-internals.md). The installed
`_onUpdateDisplayName` body is on
[CharaBaseClass nameplate visibility requests](chara-nameplate-visibility.md#requests-in-_oninit).

## `_getLocation`

Call shape: `chara:_getLocation()` returning one integer.

STATIC, callback `0x006FA650`: it resolves the element through the glue
`0x0075C830` (`0x006FA670`), which returns the dword at element `+0xB30`
(`0x0075C83E`), and pushes that dword through the int pusher `0x00584F70`
(`0x006FA686`). It reads no argument cell.

STATIC. `CharaElement` stores `+0xB30` at `0x0058E553` from the dword that
`EDI` points to.
[Minimap base tiles](../resource/minimap-base-tiles.md#scene-layout-and-page-inputs)
records that store as the arm of element event `0x5B`, which carries the
layout value the scene resolved for the actor position, and records that a
layout miss yields the original id with `0x8000` set.

INFERRED. The result is that layout value. It is an integer id produced on
the client from scene data. It is not a position, it has no unit or frame,
and no instruction on the path reads a server field.

STATIC. `0x0075C830` does not test the pointer from `0x004D9970`. A receiver
with no element reads address `0xB30`. INFERRED: the client faults.

## `_lookAtDirection`

Call shape: `chara:_lookAtDirection(a, b, weight)` with no return value.

STATIC, callback `0x006E4600`:

- Cells 0, 1 and 2 are read through `0x0071BAC0` (`0x006E4633`,
  `0x006E4671`, `0x006E46AF`).
- It calls the glue `0x0075C630` with the address of the identity and the
  three floats in cell order (`0x006E46C2..0x006E46EF`).
- `0x0075C630` resolves the element and calls `0x00589380` on it with the
  same three floats in the same order (`0x0075C639..0x0075C65A`).
- `0x00589380` calls `0x005880F0` with slot 0, priority `0xC8` and the
  three floats (`0x0058939A..0x005893A1`).
- `0x005880F0` addresses the record at element `+0x290 + 0x30 * slot` and
  the record `0x90` bytes after it. For each, unless the stored priority
  byte `+0x02` is above the new one, it clears bits 0 and 3 of the flag
  word and sets bits 1, 2 and 4 (`and 0xFFF6`, `or 0x16`), stores the third
  float at `+0x18`, the priority at `+0x02`, 0 at `+0x03`, the first float
  at `+0x20`, the second at `+0x24` and 0.0 at `+0x28`
  (`0x00588117..0x005881A6`).

The record fields, kind 3 and the scene record `0x0E` that the arbiter
posts for it are on
[Look-at records](../actor/chara-look-at-consumers.md#look-at-records).
That page lists `0x00589380` as a native route and leaves open which native
reaches it through `0x0075C630`. `0x0075C630` has one `E8` caller,
`0x006E46EF` in this callback, and `0x00589380` has one, `0x0075C65A`.

STATIC. The server entry for opcode `0x00DD`, `0x005893B0`, calls the same
worker with slot 1 and priority `0x64` and passes payload dwords 0, 1 and 2
in the positions the native gives cells 0, 1 and 2
(`0x0058D1F8..0x0058D211`, `0x005893B0..0x005893CE`). The argument order of
the native is therefore that of the `0x00DD` payload on
[Server feed](../actor/chara-look-at-consumers.md#server-feed): two angle
floats, then the weight.

STATIC. The four routines above write the two look-at records only. None
stores a direction or position field of the element, and none calls a send
routine. INFERRED: the native does not change the facing the client reports
to the server, and its effect is the head and eye constraint of the look-at
consumer page, whose solver is not traced here.

STATIC. `0x0075C630` does not test the element pointer. With a null element
`0x005880F0` reads the byte at address `0x292`. INFERRED: the client
faults.

## `_isNameplateVisible`

Call shape: `chara:_isNameplateVisible()` returning one boolean.

STATIC, callback `0x006FA550`: it resolves the element through the glue
`0x0075B660` (`0x006FA571`) and pushes the returned byte through the bool
pusher `0x00748870` (`0x006FA587`). It reads no argument cell.

STATIC, glue `0x0075B660`: a null element returns 0 (`0x0075B671`,
`0x0075B686`). Otherwise it calls the entry at offset `+0x48` of the vtable
of the object at element `+0xBA0` (`0x0075B675..0x0075B680`). The
constructor `0x006A3C00`, called on element `+0xBA0`
(`0x0058B73A..0x0058B751`), installs vtable `0x00FCF98C` there
(`0x006A3C47`), which the catalog names
`Application::Main::Element::Chara::NamePlate`. Its word at `+0x48`, slot
18, is `0x006A2A50`. That routine returns 1 when bit 1 of the byte at
`NamePlate +0x190` is clear and 0 when it is set
(`0x006A2A50..0x006A2A5E`).

Bit 1 is the bit `_setNameplateVisible` writes through slot 17,
`0x006A2A30`, as recorded on
[NamePlate pick eligibility](../net/target-cycle-and-pick.md#nameplate-pick-eligibility-and-rectangle-reports).
The native reports that request bit only. It does not read bits 0, 2 and 3
of the same byte, which also suppress the plate
([Suppression byte](../actor/nameplate-mode-selection.md#suppression-byte)),
and it does not read the mode or the distance state. A true result does
not establish that a plate is drawn.

## `_setNameplateGauge`

Call shape: `chara:_setNameplateGauge(a, b)` with no return value.

STATIC, callback `0x006E4060`: cells 0 and 1 are read through `0x005819A0`
(`0x006E4091`, `0x006E40C7`). It calls the glue `0x0075B600` with the
address of the identity, cell 0 and cell 1 (`0x006E40D9..0x006E40EC`).

STATIC, glue `0x0075B600`: a null element returns at once
(`0x0075B60E..0x0075B610`). Otherwise it calls the entry at vtable offset
`+0x10` of the `NamePlate` at element `+0xBA0` with the two ints
(`0x0075B612..0x0075B627`). Slot 4 of vtable `0x00FCF98C` is `0x006A29C0`,
and the only instruction there is `ret 0x8`.

The native therefore stores nothing and draws nothing for any argument
pair. The meaning the two ints were meant to carry is not recoverable from
this build. The HP bar of the plate is fed by the tick described under
[HP bar](../actor/nameplate-mode-selection.md#hp-bar).

## `_updateGroup`

Call shape: `chara:_updateGroup(n)` with no return value.

STATIC, callback `0x006E42E0`:

- Cell 0 is read through `0x005819A0` (`0x006E4333`) and stored in a local
  (`0x006E433D`).
- `0x0075D460`, called on the object `[[R]+4]`, copies the dwords at that
  object `+0x00`, `+0x10` and `+0x14` into a three dword temporary on the
  stack (`0x006E4341..0x006E4350`, `0x0075D460..0x0075D474`). `0x0075AF70`
  is called on the temporary after the builder returns (`0x006E4383`).
- The dword at P `+0x0C` is copied to a second local (`0x006E435D`,
  `0x006E436E`).
- It calls `0x0075E860` on the temporary with the address of that identity
  local as the first stack argument and the address of the int local as the
  second (`0x006E4360..0x006E4372`).

STATIC, builder `0x0075E860`: it loads the dword behind its first argument
(`0x0075E87A..0x0075E87D`) and the dword behind its second
(`0x0075E87F..0x0075E888`), and zeroes two more dwords
(`0x0075E88D..0x0075E891`). It stores opcode `0x130` and size `0x20` in the
first two dwords of the frame (`0x0075E89A`, `0x0075E8A2`) and calls
`0x004D6D30` (`0x0075E8B1`). The identity lies `0x18` bytes into the frame,
the int at `0x1C` and the zeroes at `0x20` and `0x24`, which is payload
`+0x00`, `+0x04`, `+0x08` and `+0x0C` in the layout of
[0x0130 group request](../net/client-update-requests.md#0x0130-group-request).

One script argument reaches the builder, as its second argument. The first
is the receiver identity, which no script argument sets. The int is copied
with no range test and no adjustment.

STATIC. Neither the callback, `0x0075D460` nor the body of `0x0075E860`
calls `0x004D9970` or another lookup of the receiver. The builder is
reached for any receiver identity, including one with no element. Whether
the frame goes out is decided by the
[send gate](../net/client-update-requests.md#send-gate-shared-by-the-four).
The callback pushes no result cell.

## `_runCharaSchedulerFromMidstream`

Call shape: `chara:_runCharaSchedulerFromMidstream(selector, t)` with no
return value.

STATIC, callback `0x006E4900`:

- Cell 0 is read through `0x005819A0` (`0x006E4931`) and kept in `EBP`
  (`0x006E493C`).
- Cell 1 is read through `0x0071BAC0` (`0x006E4967`). The returned address
  in `EAX` is not dereferenced. The next instructions load `ECX` and call
  `0x00CC7510`, which replaces `EAX` (`0x006E496C..0x006E496F`). The
  callback loads the float into no x87 or SSE register.
- It calls the glue `0x0075C420` with the address of the identity and the
  int (`0x006E4980..0x006E4988`).

STATIC. `0x0075C420` takes two stack arguments (`ret 0x8`) and calls
`0x0058CAF0` on the element with the int (`0x0075C429..0x0075C435`).
`0x0058CAF0` calls `0x0058C690` with the int, the dword that `0x004D6750`
reads from element `+0x88` and a zero (`0x0058CAF1..0x0058CB02`). The callback of
`_runCharaScheduler`, `0x006E48A0`, calls the same glue at `0x006E48F3`.

The native therefore reaches `0x0058C690` with the same three arguments as
`_runCharaScheduler(selector)`. INFERRED from
[Action effect request records](../net/action-effect-requests.md#layout),
which owns `0x0058C690`: that is the one-target action record with the
element itself as target and control 0. The float is read for
marshalling only. No start offset inside the scheduler is taken from it.
The name of the second parameter above is a placeholder.

STATIC. `0x0075C420` does not test the element pointer. With a null element
`0x004D6750` reads address `0x88` (`0x004D6750`). INFERRED: the client
faults. The structs page
`xivl-client-structs:docs/scheduler-item-native-contract.md` records the
same missing test for `_runCharaScheduler`.

## Neighbour callback `0x006FA220`

STATIC. The registrar `0x0074B5D0` loads `0x006FA220` at `0x0074B607` and
pushes the literal `0x00FD7C18`, whose file bytes are
`_getGrandOnExtraStat`. It declares no argument and the result `bool`.

STATIC, callback `0x006FA220`: it calls `0x006EEC00` on the receiver
(`0x006FA221`), reads the byte at the returned record `+0x10`
(`0x006FA226`), keeps bit 0 (`0x006FA229`) and pushes it through the bool
pusher `0x00748870` (`0x006FA240`). It reads no argument cell and resolves
no element.

The record and its `+0x10` word are those of
[`_getActorExtraStat`](chara-stat-codec-natives.md#_getactorextrastat),
which returns the whole low byte. The native name suggests that bit 0 is a
ground contact flag. No instruction read here establishes that meaning.

## Missing element summary

| Native | Element lookup | Result with no element |
| --- | --- | --- |
| `_setDisplayName` | none | not applicable, writes the receiver |
| `_getLocation` | `0x0075C830` | read at address `0xB30`, no test |
| `_lookAtDirection` | `0x0075C630` | read at address `0x292`, no test |
| `_isNameplateVisible` | `0x0075B660` | returns false |
| `_setNameplateGauge` | `0x0075B600` | returns, nothing done |
| `_updateGroup` | none | not applicable, the builder runs |
| `_runCharaSchedulerFromMidstream` | `0x0075C420` | read at address `0x88`, no test |

## Script side

STATIC for the index. `xivl-client-scripts:lua/napi_index.json` at
`6647c2dcc07655ae3aeb0e7064c6105e19757e7d` has no entry for any of the
seven names, so it lists no call site for them. `lua/registry.json` lists
the declarations `_setDisplayName_inl`, `_getLocation_inl`,
`_updateGroup_inl`, `_setNameplateGauge_inl`, `_isNameplateVisible_inl` and
`_lookAtDirection_inl`. It holds no `_runCharaSchedulerFromMidstream`
string.

The index has one call site for `_getGrandOnExtraStat`, in
`chara/npc/npcbaseclass_event` at line 22.

`0x0075C830`, the glue behind `_getLocation`, has a second `E8` caller at
`0x006CD734`. That native reader of the layout dword was not traced.

## Open

- UNPROVED. Whether a routine `0x006FAFF0` calls (`0x00CC7A90`,
  `0x006C3E40`, `0x0076FFF0`) sends a game message as a result of
  `_setDisplayName`. Only the two bodies were read for a send.
- UNPROVED. Whether a retail server or a script built at run time ever
  invoked one of the seven natives. No decoded script does.
- UNPROVED. The initial value of `CharaElement +0xB30` before the first
  event `0x5B`, and so the result of `_getLocation` on a fresh element.
- UNPROVED. The id space of the `_getLocation` result beyond the layout
  value of the minimap page, and whether a script compared it with a
  server-supplied id.
- UNPROVED. The angle convention of the two `_lookAtDirection` floats and
  the rotation they produce. The solver is not traced.
- UNPROVED. The role of the `0x0130CED8` word test that clears the notify
  byte. It is open on the stat codec page as well.
- UNPROVED. What the flag byte of `_setDisplayName`, stored at name
  structure `+0x58`, changes for a reader.
- UNPROVED. The intended meaning of the two `_setNameplateGauge` ints and
  of the float of `_runCharaSchedulerFromMidstream`. Neither is used.
- UNPROVED. Whether `0x004DE190` can return a stale element for an identity
  that was removed, which would change the missing element rows above.
- UNPROVED. The meaning of bit 0 of the status byte that
  `_getGrandOnExtraStat` returns.
- No client was run. Every fault named above is a reading of the
  instructions.

## Reproduction

Disassemble the registrars, callbacks and glue routines named above with
`llvm-objdump -d --no-show-raw-insn -M intel` over the stated address
ranges of the identified file. Read the name literals, the vtable words at
`0x00FCF98C + 0x10` and `+ 0x48`, the byte at `0x00FD865E` and the word at
`0x0130CED8` from the file through the PE section table. Scan `.text` for
`E8` and `E9` with a 32-bit displacement to each registrar, callback, glue
routine and `0x006FAFF0`.

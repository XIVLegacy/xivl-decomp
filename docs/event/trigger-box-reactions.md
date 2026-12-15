# Trigger-box reactions and `_onReaction`

This page records how a `_setReactionTriggerBox` registration reaches the
`_onReaction` callback: the reaction record, the matching rule, the enter and
leave receivers, the callback arguments, the trigger-box push condition that feeds them and the
gate byte that must be set first. It does not settle the box geometry or what
produces an inside or outside decision. Those are listed under Unknowns. No
client ran.

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI disassembly, decompilation and cross references. A
byte scan of the `.text` section (file offset `0x1000`, VA `0x00401000`)
looked for virtual calls through slot offset `0x24`.

Tiers are STATIC (read from instructions or data), RETAIL (counted in tracked
retail payload samples), INFERRED and UNKNOWN.

## Reaction record

STATIC. The native `_setReactionTriggerBox` (`0x006F23F0`, argument reads in
[door initialization native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/door-initialization-native-contract.md))
builds one record per call.

| Record offset | Value | Source |
| ---: | --- | --- |
| `+0x00` | reaction name string | argument 0, copied by `0x00447200` inside `0x007167C0` |
| `+0x54` | dword tag | the trigger box name, argument 3 (`door` or `tb01` at the installed call sites) |
| `+0x58` | byte flag | argument 4, nil reads as 0, otherwise the Boolean byte |

`0x007167C0` writes `+0x54` and `+0x58`, and `0x006F0330` appends the record
to the container held at actor `+0x12C`. The container is allocated as `0x10`
bytes and built by `0x006F02C0` when the slot is null (`0x006F2571`,
`0x006F2580`..`0x006F25AD`). The reader of the records steps by `0x5C`
(`0x00706F60`), which is the record size.

STATIC: the tag is the first four bytes of the argument 3 string. The string
variant read `0x0071CE70` returns the string object pointer P (the name
argument 0 takes the same route and P feeds the record copy `0x00447200`
through `0x007167C0`). `0x00447200` builds that string object with the
character pointer in dword 0, the capacity in dword 1 and the length in dword 2
(`0x00447200`: `*param_1 = param_1 + 0x12`, `param_1[1] = 0x40`, the copy
length from `param_2[2]`). The native stores P in EBX (`0x006F24F9`) and
`0x00445210` is `MOV EAX,[ECX]` (`0x00445210`), so it returns the character
pointer. `0x006F256F` loads the dword at that pointer and the record keeps it
as the tag, which is the first four characters. `door` gives `0x726F6F64` and
`tb01` gives `0x31306274`. A string shorter than four characters would read
bytes past its terminator, and the installed names are four characters.

The same native then asks `0x0075C800` whether the actor already has a BG
attachment (actor part `+0xB2C` non-null) and calls `0x0075C7D0` with the
layout and instance integers only when it has none, as the door contract
records.

## Firing and matching

STATIC. `0x0070A6C0` (enter) and `0x0070A6F0` (leave) test the container
pointer at actor `+0x12C` and call `0x00706F60` with the direction constant 1
(enter) or 0 (leave). `0x00706F60` first resolves the actor handle it was
given through `0x00CC7A50` and does nothing when that fails. It then walks the
records in order. A record matches when its `+0x54` tag equals the dword the
receiver carries and its `+0x58` flag differs from the direction constant. The
first match fires the Lua callback `_onReaction` (name built by `0x00447260`,
dispatcher `0x00CC7A90`) with an argument list built from
the record by `0x00748C80` and `0x00748F20`, and the walk ends. No further
record is tried and a walk that finds none does nothing.

Consequence for the installed `DoorStandard` pair: `in` registers flag nil
(0) and matches the enter direction, `out` registers flag true (1) and matches
the leave direction. The name string is only the first callback argument. The
flag selects the direction. The call sites are recorded in
[Map-object door client contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/map-object-door-client-contract.md).

## Callback arguments

STATIC. `0x00706F60` builds the argument list object at stack offset `+0x34`
(constructor `0x00584E10` at `0x0070706A`) and appends two values to it, in
this order, with the same list object as ECX for both calls:

| Order | Call | Variant | Value |
| ---: | --- | --- | --- |
| 1 | `0x00748F20` at `0x007070B1` | tag byte 4, built by `0x0073DDD0` | the object pointer that `0x00CC7A50` resolved from the receiver handle (`0x00706FB1`), which is the object that entered or left |
| 2 | `0x00748C80` at `0x007070C5` | tag byte 3, built by `0x0073DF70` | a heap copy (`0x008A1540`, `0x58` bytes through `0x007182B0`) of the matched record, which carries the reaction name string from record `+0x00` |

Each helper also appends one dword to a second vector on the list object
(`0x0078DD00`). The dword is element 4 of the type registry vector behind
`0x00CCA210` for the pointer and element 3 for the string. `0x0071CE70` tests
the tag byte 3 as the string form when it reads the `_setReactionTriggerBox`
box argument, which fixes tag 3 as the string variant. The callback name
`_onReaction` is built by `0x00447260` (`0x007070DA`) and the dispatcher
`0x00CC7A90` receives the Lua context in `param_3` of `0x00706F60`, the name
and the list object (`0x00707100`).

INFERRED, two links, neither closed here. The list order is the Lua argument
order, because both helpers only append. The dispatcher turns the pointer
variant into the Lua object of that actor and pushes the Lua context as the
receiver. The registry element meanings are read from the string and pointer
helpers, not from a table.

## Enter and leave receivers

STATIC. `ExecutePushOnEnterTriggerBoxReceiver` (vtable `0x00FDFAF8`, constructor
`0x008A3D00`, apply `0x008A4270`) and `ExecutePushOnLeaveTriggerBoxReceiver`
(vtable `0x00FDFB04`, constructor `0x008A3D70`, apply `0x008A4340`) copy two
dwords: `+0x04` from the first constructor argument and `+0x08` from the
second. The Push status routine below passes a handle made by `0x0057AB60` from
its second argument, the NPC, and the condition's `+0x5C` tag.

The enter apply (the leave apply is the same with `0x0070A6F0` and `0x006ED6F0`):

1. Resolves the handle at `+0x04` through `0x00CC7A50` on the first argument
   and does nothing when that fails (`0x008A42A5`).
2. Casts its second argument to `NpcBase` (`0x008A42C5`, type descriptors
   `0x01270964` and `0x012709E4`).
3. Calls `0x0070A6C0` on that `NpcBase` with `+0x08` as the tag
   (`0x008A42EA`).
4. When the resolved object equals the object at `+0x0C` of the structure
   behind context root `+0x04` (`0x008A42D1`..`0x008A42DF` load it,
   `0x008A42EF` compares), calls `0x006ED6C0` with that object as the receiver
   (`0x008A430F`). The object is read as the self actor (INFERRED, one link: no
   name for the structure was traced). The call adds `0xF8` to the receiver and
   calls `0x006ED200`, the gate and start request described below.

## The push condition behind the receivers

STATIC. The Push condition class (vtable `0x01056EA8`, base constructor
`0x00892880`) has these fields.

| Offset | Meaning | Source |
| ---: | --- | --- |
| `+0x58` | status byte, initial `byte[0x0134C3FD]` | `0x00891FF3`. The matchers read it against `byte[0x012C3F77]`, image value 1. |
| `+0x5C` | tag dword | `0x008928C8`. Circle and fan conditions store `0xFFFFFFFF` (`0x00892980`, `0x00892B40`). |
| `+0x60` | byte constructor argument, compared with the passed flag by the matchers `0x00892900` and `0x00892930` | `0x008928CF` |
| `+0x61` | byte, 1 for a trigger-box condition and 0 for circle and fan | `0x008928D2` |
| `+0x62` | gate byte, initial 0 | `0x008928D5` |

The trigger-box leaves are PushBlock (`0x00892A00`, `0x68` bytes) and
PushNonBlock (`0x00892BC0`, `0x64` bytes). Their only constructor caller is
`0x006F2D00`, the handler of the s2c `0x0175` receiver
`SetPushEventConditionWithTriggerBoxReceiver` (slot 1 `0x0089DE20`). It picks
the block leaf when receiver `+0x59` equals `byte[0x0134C3FE]` (`0x006F2D2D`),
appends the object to the vector at actor `+0x108` through `0x00725ED0`
(`0x006F2DF0`), and then runs the same attachment test and creation pair
`0x0075C800` and `0x0075C7D0` as `_setReactionTriggerBox` (`0x006F2E44`,
`0x006F2E5E`). It passes the receiver word `+0x6C` and the receiver dword
`+0x68` to `0x0075C7D0` as its last two stack values (`0x006F2E4D`..`0x006F2E5E`).

[Push condition receivers](push-condition-receivers.md) reads `+0x68` as a
bounding-box pointer and `+0x6C` as a size or count word from the load widths
alone. This page's reading is different: the handler forwards both to the
attachment helper `0x0075C7D0` that `_setReactionTriggerBox` also feeds with
layout and instance integers. The payload decode below shows both are plain
payload values, a dword and a word, so the pointer reading is not carried
here. What the two values select is INFERRED, one link: `+0x6C` is the 16 bit
layout selector and `+0x68` the 32 bit instance, because the widths match the
MapObject constructor arguments (`0x00590230`, word narrowed at `0x00590282`)
that `_setReactionTriggerBox` feeds.

## Receiver fields from the `0x0175` payload

STATIC. The receiver is built by `0x0089DCF0` (vtable `0x010573D0`, the only
caller is `0x007621A0` at `0x00762270`, which is the NullActorImpl cell
`0x00FE0388`). The ctor stores its twelve arguments into the receiver and
`0x007621A0` reads them from the payload view `P` as follows.

| Receiver | Payload | Source in `0x007621A0` |
| ---: | --- | --- |
| `+0x04` condition name | string at `P+0x17` | first ctor argument, `0x0076226D` |
| `+0x58` status byte | byte `P+0x15`, zero replaced by `byte[0x01355296]` | `0x007621CB`, `0x0075AEE0` |
| `+0x5C` tag dword | dword `P+0x08` | `0x00762259` |
| `+0x60` float | float `P+0x0C` | `0x00762232` |
| `+0x64` byte | byte `P+0x14` masked with 3 | `0x0076224C`, `0x00762251` |
| `+0x68` dword | dword `P+0x00` | `0x0076223A` |
| `+0x6C` word | word `P+0x04` | `0x0076222E` |
| `+0x70` dword | dword `P+0x38` | `0x007621DD` |

`+0x59` is a byte filled from the helper `0x0078DDE0` applied to byte `P+0x16`.
`+0x65`, `+0x66` and `+0x67` are bytes made from bits 2, 3 and 4 of byte
`P+0x14` (which bit feeds which offset is not traced). The constructor stores
`+0x64`..`+0x67` at `0x0089DD71`..`0x0089DD87`.
The block flag the handler tests (`0x006F2D2D`) is the byte at `+0x59`.

RETAIL: the one tracked sample (below) decodes to `P+0x00` = 3322, `P+0x04`
word = 321, `P+0x08` = 4, `P+0x0C` float 0, `P+0x14` = 0, `P+0x15` = 3,
`P+0x16` = 0 and the name `in`. Its tag dword is 4. The tag the
`_setReactionTriggerBox` record stores is the first four characters of the box
string argument (see Reaction record). A tag of 4 cannot equal the dword of any
four character ASCII text (`door` is `0x726F6F64`), so this sample's condition
would not match a `door` or `tb01` record through the status apply route. Whether the sample
belongs to a `DoorStandard` actor is not established.

RETAIL: the one tracked s2c `0x0175` sample
(`xivl-captures:derived/payload_samples.json`, `samples.s2c.0x0175`, capture
`move_around_gridania.pcapng`) carries the dwords 3322 and 321, then 4, then
condition name `in` and an empty reaction name. 321 is the layout selector the
Gridania door contract passes to `DoorStandard` for class 5900001
([Door selectors](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/actor-director-initializer-operands.md#door-selectors)).
The first dword of the sample is 3322, not the instance 2937 of that contract,
so reading it as the instance stays INFERRED (one link: the sample and the door
contract share the layout 321 and nothing else joins them).

## Status apply and the transitions that fire

STATIC. Condition slot 9 of the Push class is `0x00894D30` in the Push,
PushBlock and PushNonBlock vtables (cells `0x01056ECC`, `0x01056F00` and
`0x01056F34`). Its arguments are the context, the actor handle and a pointer to
the new status byte. [Event status-condition receivers](status-condition-receivers.md)
and [NPC emote condition wire](npc-emote-condition-wire.md) own the s2c
`0x0136` route that reaches it through `0x006E67C0`, where the type byte 2
selects the vector at actor `+0x108`.

The body keeps the previous status at `+0x58`, compares the new byte and the
old one with `byte[0x012C3F77]` and writes the new byte back (`0x00894E46`).
With the gate byte `+0x62` non-zero it then acts as follows.

| Previous | New | `+0x61` | Action |
| --- | --- | ---: | --- |
| equals 1 | not 1 | 1 | builds a leave receiver with tag `+0x5C` and applies it (`0x00894E08`, `0x00894E21`), then sets `+0x62` to 1 |
| equals 1 | not 1 | 0 | circle or fan leave path (`0x008A41E0`), then sets `+0x62` to 1 |
| not 1 | equals 1 | 1 | builds an enter receiver with tag `+0x5C` and applies it (`0x00894E91`, `0x00894EAA`) |
| not 1 | equals 1 | 0 | circle or fan enter path (`0x008A4150`) |

With `+0x62` equal to 0 neither branch runs and only the status byte is
stored. The two writes of 1 to `+0x62` inside this routine (`0x00894DD6`,
`0x00894E26`) are not the first writer.

STATIC, gate writers. `0x00718400` (called by `0x0071D840`) writes `+0x62` on
the first circle or fan condition whose name matches. `0x00718450` (called by
`0x0071D8D0`) writes it on up to two trigger-box conditions whose tag matches
`+0x5C` through `0x00892960`. `0x0071D8D0` is reached from `0x006ED200` (the
local-player branch of the receivers above) and from `0x006E9A90`, which has no
static caller. A byte scan of `.text` for stores to `[reg+0x62]` and `dword
[reg+0x60]` found no writer of this field in the Push classes beyond those and
the constructor.

STATIC, gate reachability. The three adjacent wrappers `0x006E9A30`,
`0x006E9A60` and `0x006E9A90` (lookup, circle gate write and trigger-box gate
write over `0x0071D7B0`, `0x0071D840` and `0x0071D8D0`) have no reference of
any kind in the image. The cross reference set for each is empty. A byte scan
of the whole image found no absolute dword, no image-relative dword and no
`push` immediate of their addresses. The remaining routes to `0x00718450` are
`0x006ED200` from `0x006ED6C0` (called only by the enter apply `0x008A4270`)
and from `0x006ED6F0` (called only by the leave apply `0x008A4340`). The enter
and leave applies are reached by these routes: the status apply
`0x00894D30` (`0x00894EAA`, `0x00894E21`), which needs the gate byte already
non-zero for its trigger-box transitions, the LuaActorImpl wrappers
`0x00759720` and `0x007597A0` (cells `0x00FDFB78` and `0x00FDFB7C`, slots 19
and 20), and the receivers' own apply cells `0x00FDFAFC` and `0x00FDFB08`,
which a virtual call on a queued receiver reaches. The NullActorImpl
cells `0x00FE02F8` and `0x00FE02FC` (slots 19 and 20) point at the factories
`0x007617B0` and `0x00761860`, which construct a receiver and queue it
(`0x007945A0`). So the first write of the gate byte of a trigger-box condition
needs a call through slot 19 or 20 of an actor implementation. No static
call site of those two slots was identified. The 22 functions other than
`0x00894D30` that call the handle maker `0x0057AB60` were decompiled and none
of them calls through offset `0x4C` or `0x50`. Decompiled sites of the load
form scan (`0x00590BB0`, `0x00592600`, `0x005E39F0`, `0x0062BF30`,
`0x0062C390`, `0x006236B0`, `0x00A714D0`) are list, widget and interface
calls and none passes two stack pointers to an actor implementation. The
`0x4C` and `0x50` site sets (597 and 576 in `.text`) were not exhausted.

STATIC, start request. `0x006ED200` also looks up the trigger-box condition by
tag (`0x0071D7B0`, matcher `0x00892930`, which requires status 1, `+0x61` equal
to 1, `+0x60` different from the passed flag and the tag equal) and calls
`0x00898680`, the routine that builds the event start request for the
condition. The circle counterpart is `0x006ED140` with matcher `0x00892900`.
The c2s frame of that request is not traced on this page.

## Layout trigger-box classes

STATIC, inventory only. The image carries these RTTI names and constructors,
none joined to `_onReaction` by anything traced here.

| Class (namespace `Application::Scene::Actor::Map`) | Evidence |
| --- | --- |
| `TriggerBoxEventManager` | type descriptor `0x012B8328`, vtable `0x00FBAE30`, constructor `0x0062D470` (called by `0x0062D520`), destructor body `0x0062CA10` |
| `Listener::TriggerBoxEventListener` over `SQEX::CDev::Engine::Lay::Stella::Layout::ITriggerBoxEventListener` | vtable `0x0105BA1C` (five cells), constructor `0x008C81C0`, which registers the listener with the object behind the global `0x0133DEF4` through `0x0062BD40` (the destructor `0x008C8060` unregisters through `0x0062B000`) |
| `Instance::TriggerBox` | type descriptor `0x012C82C8`, vtable `0x00FF3C5C` |
| `Layout::RaptureTriggerBoxInstanceObjectProperty` | constructor `0x007FCD80` (`0x80` byte object) |
| `Layout::RaptureTriggerBoxBaseObjectCreator` | vtable `0x0103C51C`, base object (`0x4C` bytes, constructor `0x008D4D40`) and property factories `0x00839B80` and `0x00839C40` |

The config table builder `0x004B8640` registers the key
`enable_create_bg_triggerbox` (string `0x00F9050C`, `0x004BA5A6`) in group 7
next to `enable_create_field_layout` and the other layout creation keys. The
listener's slot 1 (`0x008C80D0`) only forwards through its own slot 3, which
returns a value from the object behind `0x00624430`. No code in the listener
or the manager was found that reaches an actor implementation. The listener
cells are `0x008C82D0` (first cell), `0x008C80D0`, `0x008C80F0`, `0x008C8100` and
`0x008C8130`. Cell 2 `0x008C80F0` is an empty function, so the listener carries
no enter or leave hook, and cells 3 and 4 return object fields.

## Circle gate shape

STATIC. The circle conditions have the same gate shape as the trigger-box ones,
so the missing gate writer is shared by both. The status apply `0x00894D30`
requires `+0x62` non-zero for its circle transitions as well (`bVar1` and `bVar3`
paths calling `0x008A41E0` and `0x008A4150`). The circle apply routines reach the
circle start request `0x006ED140` through `0x006ED560` (from `0x008A41E0`,
`0x008A4237`) and `0x006ED2D0` (from `0x008A4150`, `0x008A41A7`), and
`0x006ED140` is the only caller of the circle gate write `0x0071D840` besides the
unreferenced wrapper `0x006E9A60`. Retail uses circle push conditions
(s2c `0x016F`), so the circle gate also has a first writer that is not among
the status apply paths. The actor implementation vtables hold the trigger-box
receiver factories at slots 19 and 20 (`NullActorImpl` base `0x00FE02AC`,
`LuaActorImpl` base `0x00FDFB2C`). A scan of `.text` for direct calls `FF /2`
with a disp8 found none for slot 19 (`0x4C`) and slot 18 (`0x48`) and two for
slot 17 (`0x44`, at `0x004D6F2D` and `0x0061275D`, not read). The load form
scan for `0x4C` has 597 sites in 385 functions. The 18 of them that call with
two arguments were read as decompiler text and the ones at `0x007CBCC0`,
`0x00C0F4B0` and `0x00CD4EE0` are not receiver factories. The remaining sites
were not read one by one.

## Unknowns

- UNKNOWN: any client-side inside or outside test for a trigger box. The only
  traced producer of a Push status is the s2c `0x0136` route. The scan that
  looked for others covered `.text` (VA `0x00401000`, raw size `11780096`).
  The direct form `call [reg+0x24]` (`FF /2` with a disp8 of `0x24`) has no hit
  there. The load form is `8B` with a disp8 of `0x24` loading a register,
  then `FF D0+reg` (call through that register) within 16 bytes. It has 1081
  hits, 9 of them in the event area `0x006E0000..0x00780000` and
  `0x00880000..0x008A5000`. Those 9 sit in `0x006E67C0` (the Push route
  above), `0x0075B360` and `0x0075B3D0` (calls on a singleton manager),
  `0x0075CD00` (same), `0x0088C960` (a call on its own `this` with arguments
  1 and 1, a widget), `0x00893410` and `0x0089BBA0` (calls on other classes
  with two arguments, not traced further) and one hit at `0x0088C93E` where
  Ghidra has no function. Calls through other encodings were not scanned, and
  the load form needs a register to be loaded before the call, so the absence
  of a collision driven caller is not proved.
- UNKNOWN: the geometry. Neither `0x006F23F0` nor `0x006F2D00` reads a box
  extent. Both pass layout and instance values to `0x0075C7D0` and
  `0x0058BF60`, and the door contract's `door` and `tb01` strings are only the
  tag. Where a box size, position or the player test would come from is not
  found.
- UNKNOWN: which event first writes the gate byte `+0x62` for a trigger-box
  condition. The writers above need either a prior receiver apply, which
  itself needs the gate on the status route, or a call through slot 19 or 20
  of an actor implementation, whose caller is not found (see gate
  reachability). `0x006E9A90` has no reference at all.
- UNKNOWN: the producer of slot 19 and 20 calls. The client also carries a
  layout trigger-box subsystem (next section), so a client side box test is
  not excluded, but nothing traced joins it to those slots.
- UNKNOWN: whether a status of 0 or 1 means inside. The code treats 1 as the
  state a transition into fires the enter receiver for. The 46 tracked s2c
  `0x0136` samples split into 30 (status 1, type 1), 15 (status 1, type 2) and
  1 (status 0, type 2), as [NPC emote condition wire](npc-emote-condition-wire.md)
  records. Only the type 2 samples select the vector at actor `+0x108`.

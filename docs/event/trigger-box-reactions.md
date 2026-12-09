# Trigger-box reactions and `_onReaction`

This page records how a `_setReactionTriggerBox` registration reaches the
`_onReaction` callback: the reaction record, the matching rule, the enter and
leave receivers, the trigger-box push condition that feeds them and the gate
byte that must be set first. It does not settle the box geometry or what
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

INFERRED, one link: the tag is the first four bytes of the argument 3 string.
The code stores the string result of `0x0071CE70` in EBX (`0x006F24F9`), calls
`0x00445210` on it (`0x006F2566`, which returns the first dword of its
argument) and loads the dword that result points at (`0x006F256F`) before
storing it as the tag. Four characters fit the dword exactly.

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

The argument list contents of `0x00748C80` and `0x00748F20` are UNKNOWN.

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
`0x006F2E5E`) with two receiver values, `+0x68` (dword) and `+0x6C` (word),
which the receiver passes as its last two scalar arguments (`0x0089DE20`,
`0x0089DE2B`). Which payload bytes land in those two receiver offsets is not
decoded here.

[Push condition receivers](push-condition-receivers.md) reads `+0x68` as a
bounding-box pointer and `+0x6C` as a size or count word from the load widths
alone. This page's reading is different: the handler forwards both to the
attachment helper `0x0075C7D0` that `_setReactionTriggerBox` also feeds with
layout and instance integers. Neither page proves what the bytes mean, so the
bounding-box reading is not carried here.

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

STATIC, start request. `0x006ED200` also looks up the trigger-box condition by
tag (`0x0071D7B0`, matcher `0x00892930`, which requires status 1, `+0x61` equal
to 1, `+0x60` different from the passed flag and the tag equal) and calls
`0x00898680`, the routine that builds the event start request for the
condition. The circle counterpart is `0x006ED140` with matcher `0x00892900`.
The c2s frame of that request is not traced on this page.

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
  itself needs the gate, or `0x006E9A90`, which has no static caller.
- UNKNOWN: the argument list `_onReaction` receives.
- UNKNOWN: whether a status of 0 or 1 means inside. The code treats 1 as the
  state a transition into fires the enter receiver for. The 46 tracked s2c
  `0x0136` samples split into 30 (status 1, type 1), 15 (status 1, type 2) and
  1 (status 0, type 2), as [NPC emote condition wire](npc-emote-condition-wire.md)
  records. Only the type 2 samples select the vector at actor `+0x108`.

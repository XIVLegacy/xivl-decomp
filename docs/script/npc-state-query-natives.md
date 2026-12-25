# NpcBase state query natives

Call contracts for nine natives: `_isPushing`, `_isMapObj`, `_initAsMapObj`,
`_waitForBgSchedulerFinished` and the four break natives on `NpcBase`, and
`_breakNotice` on `DirectorBase`. Each contract gives the declared argument
and return lists, the cells the callback reads, the state it reads or writes
and what happens when that state is absent.

The behaviour of the break natives is on
[NpcBase break natives](../event/npc-break-natives.md). The map object
natives and the scheduler wait are on
[Map object init natives and the background scheduler wait](../resource/map-object-scheduler-wait.md).
The push condition state behind `_isPushing` is on
[Push condition containment](../event/push-condition-containment.md) and
[Trigger-box reactions](../event/trigger-box-reactions.md). This page does
not restate them. It adds the declared lists, the read cells, the absent
state cases and the `_isPushing` contract.

## Input and method

Input: retail Windows 1.23b `ffxivgame.exe`, PE32 x86, preferred image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are preferred VAs. No client code ran.

Instructions were read with `llvm-objdump` 21.0.0 (`-d`, Intel syntax) over
the original file. Name literals and the bytes at `0x012C3F7A..0x012C3F7E`
were read from the file bytes through the PE section table with Python.
Caller lists are a byte scan of `.text` for `E8 rel32` calls to the stated
target, so they cover direct calls only. The two callbacks named under Script
side were also scanned for `E9 rel32` jumps. Holder class names come from
`config/ffxivgame.vtable_slots.jsonl`. Script facts come from
`xivl-client-scripts:lua/registry.json` and
`xivl-client-scripts:lua/napi_index.json`.

Tiers: STATIC is read from instructions or data at the cited address.
INFERRED is a join across cited facts that no single instruction states.
UNPROVED has a lead and no closing evidence.

The registrar shape, the type registry order and the cell tags are recorded
in `xivl-client-structs:docs/widget-native-call-contract.md`, sections
Registration and Argument marshalling. What a wrong or missing argument does
is on [native argument failure routes](native-argument-failure-routes.md).

## Verdict

| Claim | Tier |
| --- | --- |
| Registrar `0x00750920` pushes the name `_isPushing` (`0x00FD803C`) and callback `0x00706BA0`. Registrar `0x007507D0` pushes `_isMapObj` (`0x00FD8030`) and callback `0x00706B60` | STATIC |
| `_isPushing` declares the arguments `Utf8String`, `LuaControl*` and the result `bool`. Its callback reads cell 0 only | STATIC |
| `_isPushing` returns false when no push condition of the receiver has the name | STATIC |
| For a circle or fan condition `_isPushing` returns bit 2 of the shape slot with that name on the receiver's element, and false when no slot has the name | STATIC |
| For a trigger box condition `_isPushing` returns the gate byte `+0x62` of the condition | STATIC |
| `_isPushing` reads neither the condition status `+0x58` nor the outwards flag `+0x60`, and tests no running event | STATIC |
| `_isMapObj` declares no argument and the result `bool`. `_initAsMapObj` declares `int`, `int` and no result. `_waitForBgSchedulerFinished` declares `Utf8String` and no result | STATIC |
| The four `NpcBase` break natives and `DirectorBase._breakNotice` declare no argument and no result, and their callbacks push no result cell | STATIC |
| The bytes the break thunks pass by address hold 1, 2, 3 and 5 in the image, for talk, push, emote and notice | STATIC |
| `_isPushing`, `_isMapObj` and `_initAsMapObj` pass the element pointer from `0x004D9970` on with no null test. A receiver whose identity resolves to no element makes the client read through a null pointer | STATIC for the missing test, INFERRED for the fault |
| A trigger box condition that was disabled while the gate byte was set keeps reporting true | INFERRED |
| Whether a retail server or a script built at run time ever invoked `_isPushing` or `_isMapObj` | UNPROVED |

## Registration

STATIC. Each registrar builds the return list first and the argument list
second, then calls a per-class wrapper with the callback, the argument list
and the return list. The wrapper forwards its five stack arguments in order
to the functor constructor (`0x0072D46A..0x0072D483`,
`0x0072D51A..0x0072D533`). The constructor passes its fourth argument to
`0x005831A0` with functor `+0x14` as the receiver and its fifth with `+0x24`
(`0x0072D28D`, `0x0072D2A9` in `0x0072D260`, the same pair at `0x0072D35D`
and `0x0072D379` in `0x0072D330`). Those are the argument list and the return
list of the structs page. The registrars
push the first built list as the fifth argument (`0x0075098B`, `0x0075083B`,
`0x00737D4B`, `0x0073813B`).

| Native | Registrar | Name literal | Callback | Return list builder | Argument list builder | Wrapper |
| --- | --- | --- | --- | --- | --- | --- |
| `NpcBase._isPushing` | `0x00750920` | `0x00FD803C` | `0x00706BA0` | `0x00728B70` | `0x0072D810` | `0x0072D400` |
| `NpcBase._isMapObj` | `0x007507D0` | `0x00FD8030` | `0x00706B60` | `0x00728B70` | `0x0072B440` | `0x0072D400` |
| `NpcBase._initAsMapObj` | `0x00737CE0` | `0x00FD6F0C` | `0x006E6600` | `0x0072B440` | `0x00583CE0` | `0x0072D400` |
| `NpcBase._waitForBgSchedulerFinished` | `0x007380D0` | `0x00FD6F4C` | `0x006E98E0` | `0x0072B440` | `0x0072B5B0` | `0x0072D4B0` |
| `NpcBase._breakTalk` | `0x007377A0` | `0x00FD6ED8` | `0x006E1320` | `0x0072B440` | `0x0072B440` | `0x0072D400` |
| `NpcBase._breakEmote` | `0x007378F0` | `0x00FD6EE4` | `0x006E1340` | `0x0072B440` | `0x0072B440` | `0x0072D400` |
| `NpcBase._breakPush` | `0x00737A40` | `0x00FD6EF0` | `0x006E1360` | `0x0072B440` | `0x0072B440` | `0x0072D400` |
| `NpcBase._breakNotice` | `0x00737B90` | `0x00FD6EFC` | `0x006E1380` | `0x0072B440` | `0x0072B440` | `0x0072D400` |
| `DirectorBase._breakNotice` | `0x0073BFD0` | `0x00FD6EFC` | `0x006E1E30` | `0x0072B440` | `0x0072B440` | `0x00726D50` |

The list builders load these registry entries.

| Builder | Entries appended | Types |
| --- | --- | --- |
| `0x0072B440` | none | empty list |
| `0x00728B70` | offset `+0x08` (`0x00728BE9`) | `bool` |
| `0x0072B5B0` | offset `+0x0C` (`0x0072B629`) | `Utf8String` |
| `0x0072D810` | offset `+0x0C` (`0x0072D897`), then offset `+0x10` (`0x0072D8D1`) | `Utf8String`, `LuaControl*` |
| `0x00583CE0` | offset `+0x00` twice, through `0x00583AB0` (`0x00583AE0`, `0x00583B26`) | `int`, `int` |

`0x0072D400` builds its functor through `0x0072D260` and the holder
`0x0072D060`, which installs vtable `0x00FD6524`. The catalog names it
`MemberFunctionHolder` of `void (NpcBase::*)(ExecuteParameters const&) const`.
`0x0072D4B0` goes through `0x0072D330` and `0x0072D140`, vtable `0x00FD6530`,
the same holder for a member that is not const. Only the wait native uses
it. `0x00726D50` goes through `0x00724F50` and `0x0071E290`, vtable
`0x00FD5DF8`, the const holder for `DirectorBase`.

The `_cpp` suffix and the `_inl` alias are on the
[break natives page](../event/npc-break-natives.md#registration).

## Parameter block

STATIC for the reads, INFERRED for the meanings. The callbacks take one
stack argument, the `ExecuteParameters` block, and the receiver object in
`ECX`. They use these fields.

| Offset | Use |
| ---: | --- |
| `+0x04` | engine context. `0x00CC7510` returns its first dword plus `0x220` (`0x00CD7910`). With R as that result the callbacks load `[[[R]+4]]` as the receiver of the element helpers (`0x00706B6D..0x00706B7D`) |
| `+0x08` | the calling thread, passed to `0x00CD2820`, `0x00CD2660` and `0x00CD2860` |
| `+0x0C` | identity dword of the receiver, as in [client update requests](../net/client-update-requests.md) |
| `+0x10` | argument cells. The dword at `[+0x10]+4` points at a vector, begin at `+0x04` and end at `+0x08`, of 16 byte cells |
| `+0x1C` | result sink. `0x00748870` builds a tag 2 cell from one byte through `0x00583E30` (tag store at `0x00583EA9`) and appends it through `0x00584EE0` on the sink's `+0x04` |

The element for an identity comes from `0x004D9970`, which adds `0x4AC` to
its receiver and jumps to `0x004DE190`. That routine searches the tree at
`+0x38` of the adjusted pointer through `0x0071D420`. It returns null for the
identity `0xC0000000` (`0x004DE193`) and for an identity that is not in the
tree (`0x004DE1F9`).

## _isPushing

Receiver: `NpcBase`. Arguments: a condition name, and a declared
`LuaControl*` that the callback never reads. Result: one `bool`. It does not
yield and writes no state.

STATIC. The callback `0x00706BA0`:

1. Tests that the cell vector is not empty (`0x00706BB1..0x00706BBF`) and
   reads cell 0 through the string reader `0x0071CE70` (`0x00706BD3`).
2. Sets the result byte to 0 (`0x00706BE1`).
3. Calls `0x0071CA50` on the vector at receiver `+0x108` with the name
   (`0x00706BE6`). That routine returns the first entry whose string at
   `+0x04` equals the name, by length and bytes (`0x00445D20`), or null.
4. On null it pushes the result byte, which is false (`0x00706BED`).
5. With condition byte `+0x61` zero it calls `0x0075C530` with the identity
   and the name (`0x00706C11`). That routine resolves the element through
   `0x004D9970` and calls `0x0058AC60`, which finds the shape slot by name
   through `0x00586810` at element `+0x3B0`. A missing slot returns false
   (`0x0058AC76`). A found slot returns bit 2 of its first dword
   (`0x0058AC7D..0x0058AC80`).
6. With condition byte `+0x61` nonzero it reads condition byte `+0x62`
   (`0x00706C18`).
7. It pushes the byte through `0x00748870` (`0x00706C2C`).

Byte `+0x61` is 1 for a trigger box condition and 0 for circle and fan, as
the [condition fields](../event/trigger-box-reactions.md#the-push-condition-behind-the-receivers)
record. `0x0058AC60` has one direct caller, `0x0075C54D`, and `0x0075C530`
has one, `0x00706C11`.

### What sets and clears the state

The two arms read different state, and each has its own writers. Both are
documented elsewhere. The summary below only joins them to the native.

Circle and fan. Slot bit 2 is the inside result of the
[containment pass](../event/push-condition-containment.md#evaluation)
`0x0058B1B0`, which runs on every update of the owner's element.

| Event | Bit 2 |
| --- | --- |
| The tested player element is inside the shape on an update | set |
| It is outside, the slot is inactive or no tested element exists | cleared |
| The owner element is destroyed | cleared, see the [edge pass](../event/push-condition-containment.md#edge-pass) |

INFERRED from that page and the callback:

- The value is the containment bit 2, not the reported bit 3. The edge pass
  that copies bit 2 to bit 3 runs right after the containment pass in the
  same update call (`0x0058DFD3`, `0x0058DFDA`).
- The pass does not read the condition status, so a disabled circle or fan
  condition still reports true while the player stands inside.
- The outwards flag does not invert the value.
- When a third shape name was dropped by the
  [two slot limit](../event/push-condition-containment.md#shape-slots), the
  condition exists and no slot has its name, so the native returns false.
- When two conditions share a name the first in the vector decides which arm
  runs.

Trigger box. The gate byte `+0x62` starts at 0. Its writers are listed under
[gate writers](../event/trigger-box-reactions.md#status-apply-and-the-transitions-that-fire),
and the chain from the layout contact to the write is on
[trigger box volume and producer](../event/trigger-box-volume-and-producer.md).

| Event | Gate byte |
| --- | --- |
| Enter apply for the self actor: `0x006ED6C0` passes 1 (`0x006ED6C8`) | 1 |
| Leave apply for the self actor: `0x006ED6F0` passes 0 (`0x006ED6F8`) | 0 |
| Status changes from 1 to another value while the gate is nonzero | the leave receiver is applied, then the status apply writes 1 again (`0x00894E26`) |

STATIC. `0x006ED200` copies that byte into the record it passes to
`0x0071D8D0` (`0x006ED279`), and `0x00718450`, called at `0x0071D903`, stores
it to `+0x62` of each matching trigger box condition (`0x00718486`). Its
counter stops the walk after two matches (`0x00718480..0x00718489`).

INFERRED. After a status change away from 1 the gate byte stays 1 until the
next leave contact, so `_isPushing` keeps returning true for a trigger box
the server disabled while the player was inside. Two box conditions with the
same tag can report from one contact.

### Absent state

- No condition with the name: false (STATIC).
- Circle or fan condition and no shape slot with the name: false (STATIC).
- Receiver identity that resolves to no element: `0x0075C530` passes the
  null result to `0x0058AC60` with no test, and `0x00586810` reads the byte
  at `0x3B0 + 4` (STATIC for the instructions, INFERRED that the read
  faults). The trigger box arm does not resolve the element.
- Empty cell vector: the callback calls `0x009D22B4`
  (`0x00706BC1`). The [failure routes page](native-argument-failure-routes.md#which-argument-shapes-reach-it)
  holds that a fixed formal list always yields one cell per formal.
- Name omitted or nil: the cell has tag 6 and the string reader reports
  `invalid argument` with index 1, as on the
  [failure routes page](native-argument-failure-routes.md#typed-cell-readers-and-0x00cca730).
- Second argument present and neither nil nor a table: the declared
  `LuaControl*` reader takes the null read on the
  [failure routes page](native-argument-failure-routes.md#null-reads), before
  the callback runs (INFERRED from the declared list).

## _isMapObj

Receiver: `NpcBase`, not read. Arguments: none. Result: one `bool`. It does
not yield and writes no state.

STATIC. The callback `0x00706B60` calls `0x0075C800` with the identity
(`0x00706B80`) and pushes its byte (`0x00706B96`). `0x0075C800` resolves the
element through `0x004D9970` and returns whether element `+0xB2C` is nonnull
(`0x0075C80E`). What stores that pointer is on the
[map object page](../resource/map-object-scheduler-wait.md#_initasmapobj-and-_ismapobj).

Absent state. An element with no binding returns false. A null element is
not tested (`0x0075C809..0x0075C80E`), so the compare reads address `0xB2C`
(INFERRED fault). The callback reads no cell, so extra arguments are not
read.

`0x0075C800` has three direct callers: this callback (`0x00706B80`),
`0x006F25E8`, which the
[map object page](../resource/map-object-scheduler-wait.md#_initasmapobj-and-_ismapobj)
places in `_setReactionTriggerBox`, and `0x006F2E44`, which
[trigger-box reactions](../event/trigger-box-reactions.md#the-push-condition-behind-the-receivers)
places in the trigger box condition handler.

## _initAsMapObj

Receiver: `NpcBase`, not read. Arguments: two `int`. Result: none. It does
not yield.

STATIC. The callback `0x006E6600` tests the vector size for each index
(`0x006E661D`, `0x006E664D`), reads cell 0 and cell 1 through the int reader
`0x005819A0` (`0x006E6631`, `0x006E6667`) and calls `0x0075C7D0` with the
identity, cell 0 and cell 1 (`0x006E668B`). It pushes no result cell. The
effect of the two integers is on the
[map object page](../resource/map-object-scheduler-wait.md#_initasmapobj-and-_ismapobj).

Absent state. `0x0075C7D0` passes the element from `0x004D9970` to
`0x0058BF60` as its receiver with no null test (`0x0075C7D9..0x0075C7EA`).
An argument that is not a number becomes 0 at an `int` formal, and an
omitted or nil argument raises `invalid argument`, both as the
[failure routes page](native-argument-failure-routes.md) records.

## _waitForBgSchedulerFinished

Receiver: `NpcBase`, read and written. Arguments: one `Utf8String`. Result:
none. It yields only when the key is recorded.

STATIC. The callback `0x006E98E0` tests that the vector is not empty
(`0x006E9922`), reads cell 0 through `0x0071CE70` (`0x006E9936`) and takes
the first four bytes of the string buffer as the key
(`0x006E993D..0x006E9942`). No length test precedes that read. It looks the
key up in the tree at receiver `+0x130` and installs the checker on the
thread at parameter `+0x08` through `0x00CD2860` (`0x006E99FA`). It pushes
no result cell. The tree, the checker and the completion are on the
[map object page](../resource/map-object-scheduler-wait.md#the-wait).

Absent state is on that page: an absent key returns without yielding, and a
null tree pointer is read with no test.

## Break natives

Receiver: `NpcBase` for four, `DirectorBase` for one. The callbacks do not
read it. Arguments: none. Result: none. State read and written, and the
effect of the cancel, are on the
[break natives page](../event/npc-break-natives.md#what-the-natives-do).

STATIC additions.

- Both lists of all five registrars come from `0x0072B440`, so nothing is
  declared in either direction. No thunk calls a result push.
- Each `NpcBase` thunk reads parameter `+0x08` and calls `0x006E12A0` with it
  and the address of one byte (`0x006E1327`, `0x006E1347`, `0x006E1367`,
  `0x006E1387`). The `DirectorBase` thunk does the same inline with
  `0x012C3F7E` (`0x006E1E7B`).
- The file bytes at those addresses are:

  | Address | Native | Image value |
  | --- | --- | ---: |
  | `0x012C3F7A` | `_breakTalk` | 1 |
  | `0x012C3F7B` | `_breakPush` | 2 |
  | `0x012C3F7C` | `_breakEmote` | 3 |
  | `0x012C3F7E` | `_breakNotice` | 5 |

  The byte between them, `0x012C3F7D`, holds 4. The break natives page
  records that `0x00894520` never reads this argument, so the values do not
  change the behaviour.

Absent state. The thunks read `[P+0xF8]` of the thread owner with no test
(`0x006E12E8`, `0x006E1E75`), as that page lists under its unknowns. A thread
word that matches none of the three sources selects nothing, and the call
returns with no effect.

## Script side

STATIC. `xivl-client-scripts:lua/registry.json` lists `_isMapObj_inl` and
`_isPushing_inl` as methods of `chara/npc/npcbaseclass_u`.
`xivl-client-scripts:lua/napi_index.json` has no entry for `_isPushing` or
`_isMapObj`. The callbacks `0x00706BA0` and `0x00706B60` have no direct
caller in `.text`.

INFERRED. As for the other natives on the linked pages, a server could name
either method in a
[RunEventFunction request](../event/event-base-callback-arguments.md#runeventfunction-binding)
bound to an `NpcBase`.

## Open

- Whether a retail server ever named `_isPushing` or `_isMapObj`, and
  whether any script builds one of the names at run time.
- Why `_isPushing` declares a `LuaControl*` second formal. No instruction of
  the callback reads cell 1.
- Whether the identity at parameter `+0x0C` can resolve to no element while
  a script holds the receiver. The three element natives have no test for
  it.
- Whether storing a shape again under the same name changes slot bit 2
  before the next containment pass. The setters were not read for it.
- Whether a script thread can run between the containment pass and the edge
  pass of one update and so see bit 2 differ from bit 3.
- What the bytes `0x012C3F7A..0x012C3F7E` mean to other readers. Only the
  break thunks were checked as users here.
- How a result cell appended to the sink at parameter `+0x1C` reaches the
  Lua stack. The append helper was not followed.
- Any live behaviour.

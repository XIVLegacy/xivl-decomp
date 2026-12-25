# 1.23b lobby request callback slots

Retail 1.23b `ffxivgame.exe` (15996808 bytes, PE32, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`) reports every lobby request result through one interface,
`Application::Network::LobbyClient::LobbyRequestCallback`, vtable VA
`0x01128A04`. All addresses on this page are VAs.

The method is static analysis. The Ghidra 12.1.4 decompiler and disassembly
listing supplied the leads. The vtable dwords, the jump tables and the cited
call instructions were then read from the executable through its PE section
table and decoded with Capstone 5.0.7. Nothing here was checked in a running
client.

## What this page covers

- The slot layout of the interface and the argument count of each slot.
- The classes that implement it, found through RTTI.
- The call site of each slot inside the lobby client, the lobby Down opcode or
  failure that leads to it, and the arguments passed.
- The first action of each implementer body.

Record layouts and the screen effects behind the callbacks are on the pages
linked from each section and are not repeated here.

Names used below: C is the lobby client object, op is a lobby operation, cb is
the callback pointer at op `+0x34`, N is the object at `MyGameLoginCallback`
`+0x04`, and B is the object at `RaptureLobbyCallback` `+0x68`.

## Static evidence

### Interface table

The table at `0x01128A04` holds 22 slots, `0x01128A04..0x01128A58`. The dword
at `0x01128A5C` is `0x011A1F34`, the RTTI locator of the next table. The base
constructor `0x00DAD750` and the helper `0x00DAD760` write the table pointer.
Slot 0 is the scalar deleting destructor `0x00DADE80`. Every other base slot is
a single `ret N` instruction, which fixes the stack argument count.

| Base stub | Instruction | Stack arguments | Slots |
| --- | --- | ---: | --- |
| `0x00776340` | `ret 4` | 1 | 1, 2, 3, 4, 6, 8, 11, 12, 13, 14, 15, 16, 19, 20, 21 |
| `0x00712B40` | `ret 8` | 2 | 5, 9, 17, 18 |
| `0x00A72A30` | `ret 0x10` | 4 | 10 |
| `0x00530890` | `ret 0x14` | 5 | 7 |

### Implementers

An RTTI scan looked for the type descriptor `0x0126A158` in base class arrays.
It read locators with signature 0 at 4-byte alignment only. It found nine
classes, each with one table at offset 0.

| Class | Table | Slots | Overridden slots |
| --- | --- | ---: | --- |
| `LobbyRequestCallback` | `0x01128A04` | 22 | base |
| `RaptureLobbyCallback` | `0x01056A4C` | 22 | 0, 1, 2, 3, 5, 7, 11, 13, 14, 15, 16, 17, 18 |
| `MyGameLoginCallback` | `0x00F91AB4` | 22 | 0, 1, 2, 11, 12 |
| `LobbyClientMixin::OperationStep` | `0x01127F44` | 23 | 0, 1, 2 |
| `InitOperationStep` | `0x01128024` | 23 | 0, 1, 2, 3, 22 |
| `LobbyLoginOperationStep` | `0x01128084` | 23 | 0, 1, 2, 5, 22 |
| `ServiceLoginOperationStep` | `0x011280E4` | 23 | 0, 1, 2, 8, 22 |
| `GameLoginOperationStep` | `0x01128144` | 23 | 0, 1, 2, 11, 22 |
| `LobbyCharaOperationStep` | `0x011281A4` | 23 | 0, 1, 2, 22 |

The six step tables add slot 22 at `+0x58`. A step keeps a wrapped callback
pointer at `+0x08` and flag bytes at `+0x0C` and `+0x0D`.

`RaptureLobbyCallback` leaves slots 4, 6, 8, 12, 19, 20 and 21 on
`0x00776340`, slot 9 on `0x00712B40` and slot 10 on `0x00A72A30`.

### Slot callers and arguments

The opcodes are lobby Down opcodes. Each parser named here returns 0 before the
callback call is reached.

| Slot | Offset | Call site | Reached from | Arguments |
| ---: | --- | --- | --- | --- |
| 1 | `+0x04` | `0x00DA8896`, `0x004E3158`, `0x00DA6FF9` | waiting, see below | 0 |
| 2 | `+0x08` | `0x00DAD894`, `0x00DA8869`, `0x00DA4567` | error reply and timeouts, see below | pointer to an error record |
| 3 | `+0x0C` | `0x00DA6EC2` | connect wait in `0x00DA6E60`, see below | pointer to a local result |
| 4 | `+0x10` | `0x00DA4FDC` in `0x00DA4F80` | opcode `0x000C` arm of `0x00DA9EC0`, call at `0x00DAA060` | C `+0x1C0` |
| 5 | `+0x14` | `0x00DA4FEB` in `0x00DA4F80` | same, after slot 4 | C `+0x1C0`, pointer to a stack dword holding the zero extended byte C `+0x1C` |
| 6 | `+0x18` | none found | | 1 argument by the stub |
| 7 | `+0x1C` | `0x00DA50D0` in `0x00DA5030` | opcode `0x000D` arm of `0x00DAA9F0`, call at `0x00DAAA8D`, last of four calls | dword C `+0x20`, C `+0x1D0`, C `+0x1E0`, C `+0x1F0`, C `+0x200` |
| 8 | `+0x20` | `0x00DA508C` in `0x00DA5030` | same, first call | C `+0x1D0` |
| 9 | `+0x24` | `0x00DA509D` in `0x00DA5030` | same, second call | C `+0x1D0`, C `+0x1E0` |
| 10 | `+0x28` | `0x00DA50B3` in `0x00DA5030` | same, third call | dword C `+0x20`, C `+0x1D0`, C `+0x1E0`, C `+0x1F0` |
| 11 | `+0x2C` | `0x00DA515F` in `0x00DA5110`, `0x004E32B6` | opcode `0x000F` arm of `0x00DAA950`, call at `0x00DAA9BA`, after slot 12 | 0 |
| 12 | `+0x30` | `0x00DA5154` in `0x00DA5110` | same, first call | C `+0x224` |
| 13 | `+0x34` | `0x00DA5205` in `0x00DA5190` | opcode `0x000E` arm of `0x00DAAC30`, selector 1 pushed at `0x00DAADA1` | C `+0x214` |
| 14 | `+0x38` | `0x00DA522C` in `0x00DA5190` | same arm, selector 2 at `0x00DAAE2C` | C `+0x214` |
| 15 | `+0x3C` | `0x00DA5253` in `0x00DA5190` | same arm, selector 4 at `0x00DAAEB7` | C `+0x214` |
| 16 | `+0x40` | `0x00DA5277` in `0x00DA5190` | same arm, selector 3 at `0x00DAAF42` | C `+0x214` |
| 17 | `+0x44` | `0x00DAB01F` inline in `0x00DAAC30` | opcode `0x000E` arm, action 6 branch at `0x00DAAF4F` | C `+0x1D0`, C `+0x200` |
| 18 | `+0x48` | `0x00DAACFF` in `0x00DAAC30` | opcode `0x0010` arm at `0x00DAACD5` | C `+0x1D0`, C `+0x200` |
| 19, 20, 21 | `+0x4C`, `+0x50`, `+0x54` | none found | | 1 argument each by the stub |

Notes on the rows:

- `0x00DA4F80`, `0x00DA5030` and `0x00DA5110` are thiscall on C with cb as the
  one stack argument. `0x00DA5030` and `0x00DA5110` make their calls only when
  the pointer at C `+0x08` and cb are both nonzero. `0x00DA4F80` first stores 5
  at `+0x8C` of the object at C `+0x08` when that pointer is nonzero
  (`0x00DA4FA4`), then makes its two calls only when cb is nonzero.
- The opcode `0x01F5` arm of `0x00DA9EC0` pushes a literal 0 as the callback
  (`0x00DA9FD1`) before its call to `0x00DA4F80` at `0x00DA9FD3`. That path
  performs the state write to 5 and calls no callback slot.
- The router `0x00DA5190` takes a selector and cb. It indexes the table
  `0x00DA52DC` with the selector minus 1. The entries are `0x00DA51E5`,
  `0x00DA520C`, `0x00DA5257`, `0x00DA5233`, `0x00DA52BF` and `0x00DA527B`.
  Selector 5 makes no call. Selector 6 calls slot 17 with C `+0x1D0` and
  C `+0x200`. Each of the four callers in the `0x000E` arm follows a call to
  `0x00DA79D0`. A scan for direct `E8` calls found no other caller of the
  router, so its selector 6 entry has no observed caller.
- The action 6 branch is selected by the arm's own table at `0x00DAB05C`. It
  calls `0x00DA79D0` at `0x00DAAFB7` and then calls slot 17 inline.
- The opcode `0x0010` arm loads C from op `+0x08` and cb from op `+0x34`. When
  the pointer at C `+0x08` and cb are both nonzero it calls slot 18 and returns
  0. No parser call and no log call precede it. `0x00DA46C0` holds a standalone
  copy of the same call (`0x00DA46E3`). No `E8` or `E9` reference and no raw
  dword reference to `0x00DA46C0` was found in the image.

### Slot 1, the waiting call

`0x00DA87C0` acts only while op `+0x10` is 2 (`0x00DA87F9`). With a nonzero
argument it calls the operation's own virtual `+0x04` (`0x00DA88A2`) and no
callback slot. With argument 0 and no timeout it calls slot 1 on cb with the
single argument 0 (`0x00DA8896`).

Two more slot 1 calls exist. `0x004E3158` calls it on the callback at
N `+0x300` with argument 0 when that pointer is nonzero. `0x00DA6FF9` calls it
on the callback at C `+0x328` with argument 0. That site is reached when
C `+0x328` is nonzero (`0x00DA6E75`), the channel at C `+0x08` is absent or its
dword `+0x8C` is not 3, 4 or 5, and no more than 60 seconds have passed
(`0x00DA6EEF`).

### Slot 2, the error record call

Three sites pass an error record pointer. The record layout is on
[lobby reply error classification](lobby-reply-error-classification.md).

| Site | Condition | Record at the call |
| --- | --- | --- |
| `0x00DAD894` in `0x00DAD7B0` | error reply whose first application dword equals op `+0x0C` | `+0x00` and `+0x04` from application `+0x08` and `+0x0C`, `+0x08` is 5, string from application `+0x14`, word `+0x60` from application word `+0x10` |
| `0x00DA8869` in `0x00DA87C0` | argument 0 and `time(0)` minus op `+0x18` greater than op `+0x30` (`0x00DA8813..0x00DA881C`) | dwords `+0x00`, `+0x04`, `+0x08` all 0, string `TIMEOUT` (`0x01128018`), word `+0x60` is `0x32C9` |
| `0x00DA4567` in `0x00DA44E0` | callback argument nonzero | dwords `+0x00`, `+0x04`, `+0x08` all 0, string `TIMEOUT` (`0x01127910`), word `+0x60` is `0x32C9` |

`0x00DAD7B0` calls `0x00DA4840` on the object at op `+0x08` before the callback
and stores 4 at op `+0x10` after it. `0x00DA87C0` stores 3 at op `+0x10` after
the callback when the state is still 2.

In both timeout builders the value 5 is written to the `+0x08` cell first and
is overwritten with 0 before the call (`0x00DA882A` then `0x00DA884C` in
`0x00DA87C0`, `0x00DA454B` in `0x00DA44E0`). The record from `0x00DAD7B0` keeps
5 there.

`0x00DA44E0` has two callers. `0x004E317E` passes the callback at N `+0x2F8`
when byte N `+0x2D0` is set and more than `0x46` seconds have passed since
N `+0x2D8`. `0x00DA6EFC` passes the callback at C `+0x328` when more than
`0x3C` seconds have passed since C `+0x28`. The limits themselves are on
[lobby client timing](lobby-client-timing.md).

### Slot 3, the connect call

At `0x00DA6E75` the pointer at C `+0x328` must be nonzero. When C `+0x08` is
nonzero and its dword `+0x8C` is 3, 4 or 5 (`0x00DA6E88..0x00DA6E9B`), the code
builds a string object at a stack local through `0x00445CF0`, stores 0 in the
dword in front of it, and calls slot 3 on the callback at C `+0x328` with the
address of that dword (`0x00DA6EC2`). It then stores 0 at C `+0x328`
(`0x00DA6EC8`). The argument therefore points to a dword 0 followed at `+0x04`
by an empty string object.

### Implementer bodies

`RaptureLobbyCallback`, table `0x01056A4C`:

| Slot | Body | First action |
| ---: | --- | --- |
| 0 | `0x0088EDC0` | destructor |
| 1 | `0x0088E1A0` | own body, a bare `ret 4` |
| 2 | `0x0088E5E0` | stores `0x1BC` at B `+0x1BAC` (`0x0088E60E`) |
| 3 | `0x0088E1B0` | not read for this page |
| 5 | `0x0088E250` | see [region byte](lobby-service-account-list.md#region-byte) |
| 7 | `0x0088EAD0` | see [lobby world list records](lobby-world-list-records.md) |
| 11 | `0x0088E190` | not read for this page |
| 13 | `0x0088E1F0` | stores `0x14D` at B `+0x1BAC` (`0x0088E1FB`), then tests the argument's begin and end pair at `+0x04` and `+0x08` with element size `0x2E0` |
| 14 | `0x0088E4F0` | same, store at `0x0088E4FB` |
| 15 | `0x0088E540` | same, store at `0x0088E54B` |
| 16 | `0x0088E590` | same, store at `0x0088E59B` |
| 17 | `0x0088ED80` | stores `0x14D` at B `+0x1BAC` (`0x0088ED88`), then calls `0x0088E870` with its first argument |
| 18 | `0x0088EDA0` | stores `0x14D` at B `+0x1BAC` (`0x0088EDA8`), then calls `0x0088E870` with its first argument |

`MyGameLoginCallback`, table `0x00F91AB4`:

| Slot | Body | Action |
| ---: | --- | --- |
| 0 | `0x004E4210` | destructor |
| 1 | `0x004E3A00` | tail jump to slot `+0x04` of the callback at N `+0x300` (`0x004E3A1A`) |
| 2 | `0x004E3A20` | calls slot `+0x08` of that callback (`0x004E3A42`), then stores 0 at N `+0x300` (`0x004E3A4C`) |
| 11 | `0x004E3A60` | calls slot `+0x2C` of that callback (`0x004E3A82`), stores 2 at N `+0x250` when it is 0 (`0x004E3A95`), then stores 0 at N `+0x300` (`0x004E3A9F`) |
| 12 | `0x004E7460` | calls `0x004E1600` on N with the argument, its u16 `+0x54`, its dword `+0x58`, its address `+0x5C` and its address `+0xB0`. It does not forward |

The second slot 11 call site, `0x004E32B6`, runs on the callback at N `+0x300`
with argument 0. It is made when byte N `+0x24C` is nonzero, after 3 is stored
at N `+0x250` (`0x004E32A0`), and only when the pointer is nonzero.

Operation steps:

- All six step tables share slot 1 `0x00DA4780` and slot 2 `0x00DA4770`. Each
  is a tail jump to the same slot of the wrapped callback at step `+0x08`.
- Slot 0 is `0x00DA8BB0` for `InitOperationStep`, `0x00DA8BD0` for
  `LobbyLoginOperationStep` and `0x00DA8BF0` for the other four.
- Each of the four result overrides logs a string to the stream `0x01363D30`
  and stores byte 1 at step `+0x0D`. None of them forwards to the wrapped
  callback.

| Class | Result slot | Body | Logged string |
| --- | ---: | --- | --- |
| `InitOperationStep` | 3 | `0x00DA53D0` | `InitOperationStep::onConnect` (`0x01127AB8`) |
| `LobbyLoginOperationStep` | 5 | `0x00DA5410` | `LobbyLoginOperationStep::onLobbyLogin` (`0x01127AD8`) |
| `ServiceLoginOperationStep` | 8 | `0x00DA5450` | `ServiceLoginOperationStep::onServiceLogin` (`0x01127B00`) |
| `GameLoginOperationStep` | 11 | `0x00DA5490` | `GameLoginOperationStep::onGameLogin` (`0x01127B2C`) |

Slot 22 holds `0x009D364D` in the `OperationStep` table and `0x00DA4790`,
`0x00DA7040`, `0x00DA7070`, `0x00DA70A0` and `0x00DA70D0` in the five derived
tables, in the order of the implementer table above. In `0x00DA4790` and
`0x00DA7040` a nonzero byte at step `+0x0C` passes the wrapped callback and
step `+0x10` to the starter (`0x00DA45B0`, `0x00DA54D0`) and stores 1 at step
`+0x0D`. A zero byte passes the step itself as the callback.

The router `0x00DA5190` logs a string before each call: `CALL
onReserveCharacterName` before slot 13, `CALL onMakeCharacter` before slot 14,
`CALL onDeleteCharacterName` before slot 15, `CALL onRenameCharacterName`
before slot 16 and `CALL onRenameRetainerName` before slot 17. The inline slot
17 call in the action 6 branch logs the same strings.

## Interpretation

These points are inferences.

- The strings give slot names: 3 `onConnect`, 5 `onLobbyLogin`, 8
  `onServiceLogin`, 11 `onGameLogin`, 13 `onReserveCharacterName`, 14
  `onMakeCharacter`, 15 `onDeleteCharacterName`, 16 `onRenameCharacterName`,
  17 `onRenameRetainerName`. The pairing of string and slot is observed.
  Reading them as the original method names is inferred.
- Slot 2 is the error and timeout callback. Slot 1 is a notification made on
  each poll while a request waits. Both follow from the call sites only.
- Slot 3 is a one-shot connect result with a zero code and an empty message.
- Slots 4, 9 and 10 take a subset of the arguments of the call that follows
  them (slot 5, slot 7). They look like narrower forms of the same result. No
  class among the nine overrides them, so the calls at `0x00DA4FDC`,
  `0x00DA509D` and `0x00DA50B3` reach empty stubs in this executable, subject
  to the limit of the RTTI scan.
- Slot 18 is a retainer counterpart of slot 17. Its `RaptureLobbyCallback`
  body does the same two things as slot 17.
- Step `+0x0D` is a done flag. Step `+0x0C` selects between a step that
  consumes its own result and a step that hands the result to the wrapped
  callback.
- N is the NetworkModule, as
  [lobby game login handoff](lobby-game-login-handoff.md) records for the
  constructor of `MyGameLoginCallback`.

## Consequences for a server or client implementation

- A lobby error reply reaches slot 2 only when its first application dword
  equals the pending operation's value at `+0x0C`. See
  [lobby reply error classification](lobby-reply-error-classification.md) for
  the dispatch and the record.
- An opcode `0x000C` reply drives slot 4 and then slot 5. The screen callback
  receives only slot 5.
- An opcode `0x000D` reply that completes the parser drives slots 8, 9, 10 and
  7 in that order. The screen callback receives only slot 7. Slot 8 is the one
  a `ServiceLoginOperationStep` waits for.
- An opcode `0x000F` reply drives slot 12 and then slot 11. Slot 12 is
  implemented only by `MyGameLoginCallback`, which calls `0x004E1600` there.
  The game login path uses that class, as
  [lobby game login handoff](lobby-game-login-handoff.md) records.
- An opcode `0x000E` reply selects the callback by its action: 1 to slot 13, 2
  to slot 14, 3 to slot 16, 4 to slot 15 and 6 to slot 17. Action codes and
  reply fields are on [lobby character operation](lobby-character-operation.md).
- An opcode `0x0010` subpacket delivered to a pending character operation calls
  slot 18 with C `+0x1D0` and C `+0x200` and parses nothing from the subpacket.
  The screen callback then stores `0x14D` at B `+0x1BAC`, as it does for a
  retainer rename.
- An opcode `0x01F5` subpacket in the lobby login operation calls no callback
  slot from `0x00DA4F80`.
- Slots 4, 9 and 10 are called and have no observed implementation. Slots 6,
  19, 20 and 21 have neither an observed caller nor an implementation.

## Unknowns and limits

- No call site was found for slots 6, 19, 20 or 21 on a lobby callback object.
  All nine tables hold `0x00776340` there. The search was a Capstone linear
  sweep of `0x00DA0000..0x00DB4000`, `0x004DF000..0x004E9000` and
  `0x0088C000..0x00892000` for register indirect calls whose target was loaded
  from displacement `0x18`, `0x4C`, `0x50` or `0x54` within 4 to 10
  instructions. The hits at `0x00DA41FE`, `0x004E443C`, `0x00DAD36A`,
  `0x00DAD37D`, `0x00DB1A1A` and `0x00DB1A2D` are on other interfaces. This is
  a static lower bound. A caller outside those ranges, or one with a distant
  table load, would be missed.
- The implementer list is bounded by the RTTI scan, which reads signature 0
  locators at 4-byte alignment.
- The statements that `0x00DA5190` has four callers and that `0x00DA46C0` is
  unreferenced come from direct call and raw dword scans. An indirect caller
  would be missed.
- No string names slots 1, 2, 4, 6, 7, 9, 10, 12 or 18 through 21. Their source
  names are unknown.
- The purpose of slots 4, 9 and 10 is unknown.
- This page did not trace the values `0x14D` and `0x1BC` stored at
  B `+0x1BAC`. [Lobby character operation](lobby-character-operation.md) and
  [lobby login queue](lobby-login-queue.md) describe that field.
- The `RaptureLobbyCallback` bodies of slots 3 and 11 were not read for this
  page. The slot 22 bodies `0x00DA7070`, `0x00DA70A0` and `0x00DA70D0` and the
  body at `0x009D364D` were located from the tables and not decoded.
- The server conditions under which retail sent opcode `0x0010` are not
  visible in the client.
- [Opcode handling bounds](opcode-handling-bounds.md) records the dispatcher
  that routes each opcode to an operation. This page starts at the operation's
  receive method.

## Reproduction

```text
ghidra disasm 0x00DA4F80 -n 50
ghidra disasm 0x00DA5030 -n 60
ghidra disasm 0x00DA5110 -n 40
ghidra disasm 0x00DA5190 -n 90
ghidra disasm 0x00DAACD5 -n 16
ghidra disasm 0x00DA87C0 -n 70
ghidra disasm 0x00DA44E0 -n 45
ghidra disasm 0x00DA6E60 -n 120
ghidra x-ref to 0x01128A04
```

Read 23 dwords at `0x01128A04` and at each implementer table through the PE
section table to reproduce the slot tables.

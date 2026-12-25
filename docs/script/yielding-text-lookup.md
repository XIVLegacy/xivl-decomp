# Yielding text lookup and its resume path

The Debug native `_getText` formats a text row for an actor through the
routine `0x00773B00`. That routine returns the string at once when the
parameter record and the sheet row are ready. Otherwise it builds a
`TextModuleAdapter::GetStringResumeChecker` and asks the calling Lua thread to
yield. This page records the routine, the checker object, what the checker
waits for and what Lua receives on resume. The address `0x007892B0` is the
constructor of that checker. It is not a resume routine.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`. Addresses are VAs. `llvm-objdump -d -M intel`
disassembled the cited ranges. A Python byte scan of the image, mapped through
the PE section table, read the vftable words, the RTTI names, the string
literal and the data dwords, and found `rel32` calls and absolute operands.
That scan does not see calls through registers. `zword` supplied the caller of
`0x00773B00` as a lead that the byte scan confirmed. Tiers are STATIC
(instructions or data), INFERRED and UNPROVED. No client ran.

Existing records carry most of the surrounding contract, and this page does
not repeat their derivations.

- The registration, argument readers and return operator of `_getText` are in
  the sibling record
  [debug console native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/debug-console-native-contract.md)
  and its manifest
  `xivl-client-structs:manifests/debug_console_native_call_contract.json`,
  row `_getText`. That row leaves the yield condition, the lookup source and
  the result for an id without text open.
- The parameter record N, its fill routine `0x007898E0`, the bytes N `+0x140`
  and N `+0x141` and the target name listener are in
  [BL-06](../resource/battle-log-line-path.md#bl-06-sink-resolver-and-the-parameter-record)
  and
  [target name request and readiness](../resource/battle-log-line-path.md#target-name-request-and-readiness).
- The global context writer `0x00785120` is in
  [BL-07](../resource/battle-log-line-path.md#bl-07-global-context-elements).
- The lookup `0x00CA0930` and its return values are in
  [sheet, row and column](../resource/logcontrol-text-lookup.md#sheet-row-and-column).
- The yield wrapper `0x00CD2860`, `YieldLua` `0x00CCD390` and the state byte
  guard are in
  [the yield restriction page](restrict-yield-function.md#what-a-yield-request-does-on-a-restricted-thread).
- The checker poll `0x00CCD4A0`, the scheduler status values and the resume
  routine `0x00CCF290` are in
  [initialization completion and record insertion](../resource/attribute-resource-and-scene-binding.md#initialization-completion-and-record-insertion)
  and [the message wait page](../resource/logcontrol-message-wait.md).

## Verdict

| Claim | Tier |
| --- | --- |
| The range `0x00773B62..0x00773D80` lies in one routine, `0x00773B00`. Its one `rel32` caller is `0x006E4D49` in the callback `0x006E4C50`, which the registrar `0x0073F470` pairs with the name `_getText` (`0x00FD7488`). | STATIC |
| `0x00773B00` returns the text at once on two paths: an empty string when N `+0x140` is nonzero and N `+0x141` is zero, and the lookup output when both are nonzero and the virtual `+0x0C` lookup returns a value above zero. Neither path requests a yield. | STATIC |
| Every other case reaches the yield request at `0x00773D24`: N `+0x140` is zero, or the lookup returns zero or less. | STATIC |
| `0x007892B0` is the constructor of a `0xD0` byte object with vftable `0x00FE045C`, `.?AVGetStringResumeChecker@TextModuleAdapter@Client@Script@Lua@Application@@`. Its one `rel32` caller is `0x00773CE3`. | STATIC |
| The checker keeps the adapter at `+0x04`, a copy of the owner key string at `+0x08`, the text id at `+0x5C`, the record N at `+0x60`, the adapter cell `+0x08` at `+0x64` and an output string at `+0x7C`. The caller clears its own copies of N before the call, so the checker is the one holder. | STATIC |
| The checker holds no reference to the Lua thread. The request goes through `0x00CD2860` on the dword at `+0x08` of the callback argument with flag 0. | STATIC |
| The thread records the suspension by holding the checker at thread `+0xE8`. | STATIC on the linked pages |
| Checker slot 1 `0x00789360` repeats the readiness tests and the lookup on each poll. It answers the dword at `0x0130CECC` (image value 1) to keep waiting and the dword at `0x01377ECC` to resume. It has no time limit and no failure answer. | STATIC |
| Checker slot 2 `0x0078B530` passes the string at checker `+0x7C` to the Utf8String pusher `0x007487C0` on its third stack argument. `0x00CCF290` calls it at `0x00CCF332` before it resumes Lua. | STATIC |
| On resume Lua receives one string, the string at checker `+0x7C`: the lookup output, or the string as `0x00445CF0` constructed it when the poll that answers resume found N `+0x141` zero and no earlier lookup wrote to it. | STATIC for the slots, INFERRED for the join to the Lua return values and for the empty content |
| The lookup at virtual `+0x0C` is `0x00CA0930`, as for the sibling routine `0x00771C20` on the same receiver. | INFERRED |
| A text id whose sheet or row never becomes available keeps the thread suspended. | INFERRED, from the nonpositive returns on the lookup page |
| On a thread whose yield state is not the accepted value, `_getText` returns normally on the two immediate paths and raises the `YieldLua,639` error on the waiting path. | INFERRED, the guard is STATIC on the linked page |
| The yield path does not append N to the pending list at adapter `+0x0C` that `0x00771C20` uses. | STATIC for the calls in `0x00773B00` |

## The routine and its caller

STATIC. `0x00773B00` is a `thiscall` routine with five stack arguments
(`ret 0x14` at `0x00773D80`). The byte scan finds one `rel32` call to it, at
`0x006E4D49`, and no absolute reference. That call lies in `0x006E4C50`
(prologue at `0x006E4C50`, `ret 4` at `0x006E4D9A`). The registrar
`0x0073F470` loads `0x006E4C50` at `0x0073F4A7` and passes it to the wrapper
`0x00726930` (`0x0073F4DE..0x0073F4EA`). It builds a string from the literal
`_getText` (`0x00FD7488`, pushed at `0x0073F559`) and passes that string and
the wrapper result to the install call at `0x0073F589`
(`0x0073F57F..0x0073F589`). The sibling manifest row carries the same
locators.

The callback pushes, last to first, its argument P, the default name record
built by `0x006BF420`, the actor control from cell 0, the int from cell 1 and
the value list built by `0x007702C0` (`0x006E4D3A..0x006E4D47`). `ECX` is the
dword at Y `+0xDC`, where R is the address that `0x00CC7510` returns for the
dword at P `+0x04`, X is the dword at R and Y is the dword at X `+0x04`
(`0x006E4CF6..0x006E4D05`). The sibling manifest calls Y the world object.
This page calls the receiver A, the adapter. The name follows the RTTI scope
of the checker below and is INFERRED.

`0x00773B00` runs these steps.

1. `0x00758860` runs on the control with the address of a local string S
   (`0x00773B50..0x00773B62`).
   [The SendLog sink chain](sendlog-sink-chain.md) records that getter as
   the copy of the owner string.
2. It allocates `0x148` bytes and builds the parameter record N from the
   value list with `0x00789C30` (`0x00773B72..0x00773B97`).
3. `0x007898E0` on N receives the dword at P `+0x04` and the default name
   record (`0x00773BB3..0x00773BBE`).
4. It tests N `+0x140` (`0x00773BC3`) and N `+0x141` (`0x00773BD0`).

The four outcomes follow.

| N `+0x140` | N `+0x141` | Lookup result | Outcome |
| --- | --- | --- | --- |
| zero | any | not called | waiting path |
| nonzero | zero | not called | pushes the static string object `0x01266B10`, which the linked pages record as the empty string, through `0x007487C0` on the dword at P `+0x1C`, destroys N, returns (`0x00773BD9..0x00773BFB`) |
| nonzero | nonzero | above zero | pushes the output string T through `0x007487C0`, destroys T and N, returns (`0x00773C4A..0x00773C7D`) |
| nonzero | nonzero | zero or less | destroys T, waiting path (`0x00773C82..0x00773C93`) |

On the third and fourth rows the routine first calls `0x00785120` on N with
the dword at P `+0x04` and the dword at A `+0x08` (`0x00773C00..0x00773C0A`).
It then calls slot `+0x0C` of the object that the dword at A `+0x00` points to,
with S, the text id, the constant `0xFF`, N and the local output string T
(`0x00773C20..0x00773C3F`). `setg` at `0x00773C43` keeps only a result above
zero.

INFERRED: that slot is the lookup `0x00CA0930`. The call has the argument
shape that
[BL-06](../resource/battle-log-line-path.md#bl-06-sink-resolver-and-the-parameter-record)
records for `0x00771C20`, which runs on the receiver at `+0xDC` of the same
kind of object. The indirect target was not resolved from `0x00773B00` alone.
On that reading the owner key selects the sheet, the text id is the row and
`0xFF` selects the sheet's default column.

## The waiting path

STATIC. `0x00773C93..0x00773CE3` allocates `0xD0` bytes and calls
`0x007892B0` with A, the address of S, the text id, N and the dword at
A `+0x08`. N travels by value in a stack slot (`0x00773CB5..0x00773CC2`).
`EBX`, which held N for the cleanup at `0x00773D31`, is cleared at
`0x00773CB6` and the local that held N at `0x00773CBA`, both before the
call. The constructor stores the base vftable
`0x00FD4F5C` (`.?AVResumeCheckerInterface@GameEngine@Lua@Component@@`) and
then `0x00FE045C`, and fills the object.

| Checker offset | Content | Locator |
| --- | --- | --- |
| `+0x04` | A | `0x007892FC` |
| `+0x08` | copy of S, made by `0x00447200` | `0x007892F3..0x007892FF` |
| `+0x5C` | text id | `0x00789311` |
| `+0x60` | N. The constructor also clears the stack argument slot that carried it | `0x00789314..0x00789318` |
| `+0x64` | the dword at A `+0x08` | `0x00789324` |
| `+0x6C..+0x78` | zero | `0x00789327..0x00789330` |
| `+0x7C` | string built by `0x00445CF0` | `0x00789338..0x0078933B` |

The constructor does not write checker `+0x68`.

The routine then passes the checker to `0x00CD2860` with `ECX` set to the
dword at P `+0x08` (`0x00773D01..0x00773D24`). The wrapper pushes flag 0 and
calls `0x00CCD390` on the dword at `+0x04` of that receiver
(`0x00CD2885..0x00CD28A3`). After the wrapper returns, `0x00773B00` destroys
S and returns to the callback without a push to P `+0x1C`
(`0x00773D29..0x00773D80`).

When the `0xD0` byte allocation returns null, the routine passes a null
checker to the wrapper and destroys N itself (`0x00773CAD..0x00773CAF`,
`0x00773CEA`, `0x00773D31..0x00773D3D`).

STATIC. The range `0x00773B00..0x00773D80` calls `0x00758860`, the allocator
`0x009D1B35`, `0x00789C30`, `0x007898E0`, `0x007487C0`, `0x00788540`,
`0x00785120`, `0x00445CF0`, `0x00446F50`, `0x007892B0`, `0x00CD2860`, the
release `0x009D1B17`, the stack check `0x009D20F4` and the one virtual slot.
It does not call a list insert. The sibling `0x00771C20` instead appends a
waiting record to the list at its receiver `+0x0C`. Here the checker is the
only holder of N.

The checker stores no thread pointer. The linked pages record that
`0x00CCD390` installs the checker at thread `+0xE8` (`0x00CCD45F`) and that
the executor tests that slot after the native returns. That slot is the
record of the suspension.

## The checker vftable

STATIC. The vftable at `0x00FE045C` has three slots before the next locator
word. `config/ffxivgame.rtti.json` lists the class with three slots.

| Slot | Target | Role |
| --- | --- | --- |
| 0 | `0x00789490` | deleting destructor, calls `0x007893F0` |
| 1 | `0x00789360` | poll |
| 2 | `0x0078B530` | result push |

The byte scan finds `0x00789360` only at `0x00FE0460` and `0x007892B0` only
as the call target at `0x00773CE3`.

### Slot 1, the poll

STATIC. `0x00789360` takes an output pointer and two further stack arguments
(`ret 0xC`). It reads N from checker `+0x60`.

- N `+0x140` zero: it writes the dword at `0x0130CECC` to the output
  (`0x00789366..0x0078936D`, `0x007893D5..0x007893DF`).
- N `+0x140` nonzero and N `+0x141` zero: it writes the dword at
  `0x01377ECC` (`0x0078936F..0x00789382`). The string at checker `+0x7C` is
  not written on this arm.
- Both nonzero: it calls `0x00785120` on N with its second stack argument and
  the dword at checker `+0x64` (`0x00789388..0x00789393`). It then calls slot
  `+0x0C` of the object that the dword at `[checker+0x04]` points to, with
  the key string at checker `+0x08`, the id at `+0x5C`, `0xFF`, N and the
  string at checker `+0x7C` (`0x00789398..0x007893B7`). A result above zero
  writes the dword at `0x01377ECC`. Any other result writes the dword at
  `0x0130CECC` (`0x007893BA..0x007893CF`).

The image value of `0x0130CECC` is 1. `0x01377ECC` lies in the zero fill of
`.data`. The linked scheduler pages record these cells as the waiting value 1
and the ready value 0, and record that `0x00CCD4A0` calls slot 1 at
`0x00CCD527`. That call passes the output pointer, the result of `0x00CC77E0`
on the dword at thread `+0x0C`, and the result of `0x00CD2C80`
(`0x00CCD4F3..0x00CCD527`).

The poll body holds no counter, clock read or third answer. The status 2
that the scheduler pages record is written by `0x00CCD4A0` itself when the
dword at thread `+0xE8` is null (`0x00CCD4C8..0x00CCD4DC`), without a call to
slot 1. Whether the failed `0xD0` byte allocation above, which installs a
null checker, ever reaches that poll was not traced.

### Slot 2, the result push

STATIC. `0x0078B530` takes three stack arguments (`ret 0xC`). It loads the
third into `ECX`, pushes the address of checker `+0x7C` and the address of
its own third argument slot, and calls `0x007487C0`
(`0x0078B530..0x0078B53D`). `0x00CCF290` calls slot 2 at `0x00CCF332` with
the address of a local object as the third argument
(`0x00CCF321..0x00CCF332`). The dword at `+0x04` of that object holds the
address of a local container that the routine sets up first
(`0x00CCF2CD..0x00CCF2FC`). The linked page records the Lua resume later in
the same routine, at `0x00CCF4BF`. The same pusher serves the immediate
paths of `0x00773B00`, there on the dword at P `+0x1C`.

INFERRED: the pushed string becomes the one return value of the suspended
`_getText` call. The basis is the shared pusher and the return operator
`Utf8String` in the sibling manifest. The path from the collector of
`0x00CCF290` to the Lua stack is on the linked pages and was not traced
again.

### Destruction

STATIC. `0x007893F0` restores the vftable, destroys the string at `+0x7C`,
calls `0x004D45E0` on `+0x68`, destroys and releases N when the dword at
`+0x60` is nonzero (`0x00789441..0x00789455`, through `0x00788540`), destroys
the string at `+0x08` and stores the base vftable
(`0x00789419..0x0078946D`).
[Target name request and readiness](../resource/battle-log-line-path.md#target-name-request-and-readiness)
records that `0x00788540` clears the record pointer of a pending target name
listener.

## What the thread waits for

Two conditions hold the thread, and both are polled by slot 1.

- N `+0x140` zero. The linked BL-06 text records that `0x007898E0` clears the
  byte when the target actor's name structure is not ready and requests the
  display name through a `TargetNameListener`, whose callback sets the byte
  to one. STATIC on that page.
- A lookup result of zero or less. The lookup page records that a missing
  sheet or row returns zero, that a row miss can request loading, and that an
  unsupported column type returns -1. STATIC on that page for `0x00CA0930`,
  INFERRED here for the slot target.

INFERRED: the wait covers a display name request for the target and a sheet
row that is not loaded yet. It also covers a row that does not exist and a
column of an unsupported type. Those two never change, so the poll keeps
answering the waiting value and the thread stays suspended until something
else removes the checker or the thread.

The value N `+0x141` zero, which the linked page records for a target handle
that does not resolve, ends the wait without a lookup on that poll. Slot 2
then pushes the string at checker `+0x7C` as it stands. BL-07 records that
`0x00445CF0` builds an empty string. INFERRED: the pushed string is empty,
unless an earlier poll's failed lookup wrote to it, which was not traced.
That is the only outcome that returns a string without a successful lookup.

## Interaction with the yield restriction

STATIC. The request at `0x00773D24` goes through `0x00CD2860`, which passes
flag 0, so `0x00CCD390` applies the state byte guard that
[the yield restriction page](restrict-yield-function.md#what-a-yield-request-does-on-a-restricted-thread)
records. That page lists `0x00773D24` among the wrapper call sites. This page
adds that the site belongs to `0x00773B00` and is reached from `_getText`
only, within the limits of the `rel32` scan.

STATIC. The request is made only on the waiting path. The two immediate
paths leave `0x00773B00` through `0x00773D3D` without reaching
`0x00773D24`.

INFERRED: on a thread in state 1 or 2, `_getText` returns its string when the
record and the row are ready at the call, and ends in the
`Component::Lua::GameEngine::LuaThreadImpl::YieldLua,639` error when they
are not. The outcome therefore depends on load state at the time of the
call. The checker is constructed at `0x00773CE3` before the guard runs. What
releases it when the guard raises was not traced.

## Open

- The indirect target of slot `+0x0C` on the object at A `+0x00` was not
  resolved from this routine. The reading `0x00CA0930` rests on the linked
  record for the sibling `0x00771C20`.
- The class of A and of the cell at A `+0x08`. The RTTI catalog has no class
  named `TextModuleAdapter` itself, only nested classes.
- The role of checker `+0x68..+0x78`. The constructor clears the four dwords
  `+0x6C..+0x78` and does not write `+0x68`. The destructor calls
  `0x004D45E0` on `+0x68`. Slots 1 and 2 do not read them.
- Whether a lookup that returns zero or less can leave text in its output
  string, and so in checker `+0x7C`.
- What ends a wait whose lookup can never succeed. No cancel path was traced
  from this checker. `0x00CCD560` on the yield restriction page installs a
  `CancelResumeChecker` over an existing one, and its callers were not joined
  to this case.
- Whether the checker and N are released when the guard raises on a
  restricted thread.
- The path from the collector that `0x00CCF290` passes to slot 2 to the
  values the resumed Lua call sees.
- The yield state of the threads that run the two script call sites the
  sibling manifest counts for `debug:_getText`.
- Whether the null checker case after a failed allocation is reachable, and
  what the status 2 route `0x00CCE1C0` leaves the caller with.
- Callers through registers of `0x00773B00`, `0x007892B0` and the three
  slots, which the byte scan does not see.

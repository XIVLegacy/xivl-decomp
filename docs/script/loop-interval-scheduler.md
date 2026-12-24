# The `_onLoop` interval scheduler

The client calls the Lua method `_onLoop` from a timer scheduler that is driven
by the words a control stores with `_setLoopInterval`. This page records the
admission, the insert, the fire loop and the call.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. GNU `objdump -d -M intel` disassembled the
cited ranges. `zword` supplied cross references. A byte scan of the image found
`rel32` calls, data pointers, RTTI names and float constants. That scan does
not see calls through registers. Tiers are STATIC (instructions or data),
INFERRED and UNKNOWN. No client ran.

## Name and store

STATIC. The bootstrap `0x00CD8990` stores the string `_onLoop` (`0x0110E7F0`,
pushed at `0x00CD8B08`) in the Lua registry under the key held at `0x0130D4E4`
(value `0x00010001`). `_setLoopInterval` appends a u16 to the record vector at
`+0x20` through `0x00CE2E40` (the
[loop interval vector](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/stub-overload-native-contract.md#actorbase-_setloopinterval)
records the store: the word is in milliseconds and Nil stores `0x7FFF`).

## Scheduler object

STATIC. The object at engine `+0x180` is built by `0x00CEF9E0` (call at
`0x00CDC7B7`).

| Offset | Content |
| --- | --- |
| `+0x00` | engine |
| `+0x04` | name key `0x00010001` |
| `+0x08` | ordered map, u64 due time to a list of {control key, u16 word} |
| `+0x14` | ready list, count at `+0x1C` |
| `+0x20` | u16 time budget in ms. Set to 10 (`0x007635E4..0x007635E8`, `0x00CC96D0` to `0x00CEEB80`) |

The clock is the import at `0x00F3E55C`, `timeGetTime`.

## Admission

STATIC. Each tick `0x00CD85C0` walks the pending list at engine `+0x1A4`. For a
record it calls control virtual slot `+0x30`. When false, the record stays in
the list. When true, the registry name is looked up on the control. A function
value leads to `0x00CEFA70` (schedule, only if not already scheduled), anything
else to `0x00CEED10` (remove all entries of the control). The record then
leaves the list (`0x00CD8748..0x00CD876C`).

The predicate returns byte `+0x5C` of the control for ActorBase (`0x00712A80`).
The base `LuaControl` and the `CommandEventRelation*` control classes return
true (`0x006D6F80`).
The CharaBase and Director forms (`0x006E18B0`, `0x006E1EE0`) also call the
`_onUpdateWork` gate `0x00773D90` when the byte is set. DesktopWidget
(`0x006E1D70`) and NpcBase (`0x006F8660`) add further work.

`0x00CEF900` schedules one entry per stored word. The due time is
`timeGetTime()` at scheduling plus the interval. When the vector is empty it
asks control slot `+0x24`. False (`0x005C5C80`) schedules nothing. ActorBase,
CharaBase, PlayerBase, MyPlayer, NpcBase, DirectorBase, AreaBase, WidgetBase
and DesktopWidget use this form. True (`0x00B73290`) schedules one 100 ms entry
(word at `0x0130CF04`). The base `LuaControl` and the `CommandEventRelation*`
control classes use that form. So a class of the first list that defines
`_onLoop` and never sets an interval gets no calls.

INFERRED: a word appended after admission is not scheduled until the control
is scheduled again.

## Insert

STATIC, `0x00CEEE70`. The word `0x7FFF` (at `0x0130CF00`) is never scheduled.
Delay is `word & 0x7FFF` ms, times 10 when a flag argument is set, in which case
the stored word gets bit `0x8000`. Admission passes flag 0. The routines the
scan ties to setting the flag (`0x00CC7960`) or to rescheduling and rewriting
intervals (`0x00CC7990`, `0x00CC7B30`, `0x00CC7B60`) have no rel32 caller and
no data pointer in the image.

## Fire loop

STATIC, `0x00CEF510`, run after admission by the tick `0x00CDA330`.

1. Move every bucket with due time <= now to the ready list.
2. For each ready entry resolve the control key (`0x00CD8160`). Erase the entry
   when it is gone.
3. Call `0x00CE1840`.
4. If the front entry still has the same key, pop it and insert it again with
   due time = the current `timeGetTime()` + interval. The period is measured
   from the call, not from the previous due time. An entry removed by its own
   callback is not reinserted.
5. When elapsed time exceeds the budget (strictly greater), stop. The rest
   stays for the next tick. A budget of 0 means no limit.

## The call

STATIC. `0x00CE1840` skips a record whose byte `+0x7E` is nonzero and keeps one
LuaThread per record at `+0x10` (not cached when byte `+0x13A` is set).
`0x00CCEAC0` then skips when any of these holds: byte
`[[thread+0xC]+0x1CC]+8` is nonzero, record byte `+0x7F` is zero, or
thread `+0xE8` is nonzero. Otherwise it calls `_onLoop(self, seconds)` with
`seconds = (word & 0x7FFF) / 1000.0` (constant at `0x00F91C48`).

INFERRED: thread `+0xE8` marks a suspended call, and a yielded thread is kept,
so ticks are dropped while an earlier `_onLoop` waits. The entry is still
reinserted.

## Scope

STATIC. `0x00CEF510` has one caller (`0x00CDA5C8`). The scheduler constructor
`0x00CEF9E0` has one caller (`0x00CDC7B7`), and it is given only the `_onLoop`
name key. The fire loop calls the function of that name through `0x00CE1840`
and `0x00CCEAC0`, and neither has another `rel32` caller.

So `0x00CEF510` fires `_onLoop`. It is not the resume side of `_wait`. The
[`_wait` poll](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/scheduler-item-native-contract.md)
is resumed by the update loop `0x00CF1B50`.

## Open

- UNKNOWN: indirect (register) callers of the four unreferenced interval
  routines.

# Command admission, queries and cancel

This page records how the local player's command natives read and change
command state. The priority comparison of the Block arbiter `0x008939C0`, the
Block and NonBlock manager actions and the Lua callback signatures are owned by
[callback arguments and admission](../event/event-base-callback-arguments.md#manager-admission-and-replacement).
The argument marshalling of each native is owned by
[the command and talk contracts](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/command-talk-native-contract.md).

## Input and method

Retail `ffxivgame.exe` 1.23b, `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Native observations come from
`ghidra decompile`, `ghidra disasm` and `ghidra x-ref` on the analyzed program
and from direct PE reads of vtables, RTTI names and data bytes. Script
observations come from the decoded client Lua and are a decompiler rendering of
bytecode. No client ran. Claims are STATIC unless marked otherwise.

## Manager state

The object at MyPlayer `+0xF8` is `PlayerManager` (constructor `0x00895F50`,
vtable `0x0105706C`).

| Offset | Use |
| --- | --- |
| `+0x08` | Active Block record |
| `+0x0C` | Pending (staged) Block record |
| `+0x10` | List of NonBlock records |
| `+0x1C` | Latch: the pending record was admitted and the active record has not finished |
| `+0x1D` | Latch: the pending record can be promoted |
| `+0x1E` | Gate byte that refuses new Block admission |

The names are INFERRED from the reads and writes below. A Block record keeps
`+0x21` set from the call of its command's `_onPreCommand` until
`_onPostCommand` (set by `0x008962C0` or `0x00892F60`, cleared by
`0x00893C80`, `0x00893D00`, `0x00893DE0` or `0x00893E70`).

## Block admission

The arbiter compares unsigned priority bytes and requires a strictly greater
value against the active record and against the pending record. An equal
priority is refused. On the `_executeCommand` route a refusal returns false to
the script and runs no callback.

A server-ordered Block event goes through `0x00895A30`, which calls the same
arbiter and can override a refusal. When the refusal comes back and either
player event slot `+0x128` or `+0x12C` differs from the sentinel dword at
`0x0130C778`, it stages the event instead (`0x00895A82..0x00895AAE`). This
includes a refusal from the gate byte. The new record replaces any pending
record without a further priority comparison. With both slots at the sentinel
the refusal stands, a record is built through `0x0075E3A0` and the routine
returns false.

`_canExecuteCommand` uses a different test, `0x00893320`. It reads `+0x1E` and
the active record at `+0x08` only. It does not read the pending record. The
native also pushes false while byte `+0x5C` of MyPlayer is zero ([contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/command-talk-native-contract.md)). A
Block command can therefore pass `_canExecuteCommand` and then be refused by
`_executeCommand` because a pending record has an equal or higher priority.
With that byte nonzero, `_canExecuteCommand` pushes true for a NonBlock command
without reading the manager (`0x00704AA0`, descriptor slot7).

### Gate byte

`0x008947C0` writes its byte argument to `+0x1E`. A nonzero argument also
deletes the pending record without a callback and ends the active record
through `0x00894630`. The NonBlock list is not touched.

| Caller | Argument written | Skipped for |
| --- | ---: | --- |
| `0x006F94D0` (`0x006F9514`) | 1 | Its stack argument `0x13`, `0x14` or `0x15` |
| `0x00703F60` (`0x00703FA8`) | 0 | Second stack argument `0x16`, which returns first |

The two callers belong to the zone transition paths that
[the warp receiver](../net/s2c-0193-native-state.md) and
[the chocobo state page](../net/chocobo-rental-state.md) describe.
[The kick gate page](../net/kick-dispatcher-clearer.md) records the writer and
another reader of the byte.

`0x00894630` picks by record state. A record with byte `+0x20` set goes to
`0x008935B0`. A record whose slot `+0x10` returns zero gets its cancel slot and
has its Lua thread terminated (`0x00CD09A0`) or is destroyed. Otherwise the
client builds an outgoing record through `0x0075E230` and ends the record
through `0x00893520`. The gate routine does not clear `+0x1C` or `+0x1D`.

`_executeCommand` (`0x0070A010`) tests `+0x1E` itself only when both player
event slots `+0x128` and `+0x12C` hold the sentinel. That test runs before the
descriptor is looked up, so it applies to NonBlock commands as well. When
`+0x128` differs from the sentinel, the native skips it. The Block arbiter
still refuses on the byte for this route, and the NonBlock manager
`0x00896510` never reads it.

## Promotion of a staged command

Staging makes `_executeCommand` return true and sends a record through
`0x0075E510` without the command arguments. The arguments stay with the pending
record (`0x00897290`). `0x0078DE50` converts the command kind byte at
`0x0134C3FF` (zero-fill) to type `50` (`byte[0x012C3F7F]`), and `0x0078DEE0`
converts `50` back.

The EndEvent type switch `0x008A13A0` sends type `50` to the same selector
routine `0x008A10C0` as the talk type in
[server-order talk admission](../event/server-order-talk-admission.md#endevent-selector).

| Selector | Routine | Effect on a staged command |
| --- | --- | --- |
| `2` | `0x00893660` | Admit, when the kind and name match |
| `3` | `0x008937A0` | Delete the pending record and clear both latches, with no callback |

Admission with no active record sets `+0x1D`. With an active record it sets
`+0x1C` and terminates the active Lua thread. It leaves the thread running when
the active record has `+0x20` not 1 and its slot `+0x10` returns nonzero. When
the active record finishes, `+0x1C` becomes `+0x1D` (`0x00893AB0`,
`0x00893B00`, `0x008934A0`, `0x00893520`). MyPlayer vtable slot4 `0x0070A350`
calls `0x00893410`, which moves the pending record to `+0x08` when `+0x1D` is
set and calls record slot8. For a client record that is `0x00896950`, which
checks the stored relation arguments (`0x00896760`) and starts the command
through `0x008962C0`. When the check fails the slot returns false, record slot9
`0x008926D0` calls descriptor slot2, which is `_onCommandRejected`, and the
record is deleted. A server-ordered record's slot8 `0x00893DA0` instead calls
`0x00893B50` and returns true.

So in the routines read here a higher-priority command does not preempt the
active one at the time of the request. Preemption follows the admission reply
(INFERRED from the setters of `+0x1C` found in these routines).

## NonBlock commands

`commandRequest`, `widgetCreate` and `macroRequest` construct
`CommandNonBlock` descriptors
([registration](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/command-descriptor-registration.md)).
`0x00898480` sends them to `0x00896510`, which:

- does not call the arbiter and reads no priority
- does not read or replace `+0x08` or `+0x0C`
- allocates a Lua thread id for each record (`0x00CD09C0`), so records coexist
- calls descriptor slot1 only, so `_onPreCommand` and `_onPostCommand` do not
  run
- builds no staged outgoing record and returns true

`PlayerBaseClass.canCommand` also skips `_canExecuteCommand` when the name is
`commandRequest`
([job command route](../actor/job-soulstone-state.md)). `widgetCreate` and
`macroRequest` still call it and get true. The `commandBurstBlocker` script
check is separate and does not depend on the name, apart from command ids
12017 and 12009 (`chara/player/playerbaseclass.lua`, `canCommand`).

## Thread completion

`PlayerManager` is the thread listener of both managers. Listener slot1
`0x00896090` handles completion and slot2 `0x00896260` handles termination
([listener routing](../event/server-order-talk-admission.md)).

| Record | Completion | Termination |
| --- | --- | --- |
| Client Block | `_onPostCommand(true)` | `_onCommandCancel`, then `_onPostCommand(false)` |
| NonBlock | No command callback | `_onCommandCancel` |

The callbacks in the Block row run only while their record guards allow them.
The boolean of `_onCommandCancel` is the comparison recorded in
[callback arguments](../event/event-base-callback-arguments.md#callback-vectors),
and is false on these two termination routes.

## Playing queries

Both test the kind and name first and then the command actor. An active record
that matches kind and name ends either query, whatever the actor test gives,
and the list is not read.

| Native | Active record matching kind and name | Otherwise, NonBlock list `+0x10` |
| --- | --- | --- |
| `_isCommandPlaying` (`0x00894200`) | Record byte `+0x21`, or false on an actor mismatch | The actor test of the first kind and name match |
| `_countCommandPlaying` (`0x00894370`) | 1, or 0 on an actor mismatch, `+0x21` not read | Number of entries that also pass the actor test |

Neither query reads the pending record at `+0x0C` or writes state. A staged
command with no active or listed match reads as not playing and counts zero. A
server-ordered record counts before its `_onPreCommand` has run, while
`_isCommandPlaying` still returns false. `_isCommandPlaying` also pushes false
while MyPlayer byte `+0x5C` is zero. The actor test and its nil form are in the
command and talk contracts.

## Cancel

`_cancelCommand` has two forms (`0x006E8D90`).

| State | Nil second argument (`0x00895060`) | Integer ceiling (`0x008950D0`) |
| --- | --- | --- |
| Pending match | Deleted, no callback | Deleted, no callback, when its priority does not exceed the ceiling |
| Active match | Cancelled through `0x00894800` | The same, when its priority does not exceed the ceiling |
| NonBlock matches | Every match terminated (`0x008949A0`) | Not touched |

For an active match, `0x00894800` terminates the block thread when record slot
`+0x10` returns zero. A client Block record returns nonzero there while its
resume checker pointer `+0x28` is set. In that case, with `+0x20` not 1, the
routine only builds an outgoing record through `0x0075E230` and leaves the
record active. With `+0x20` equal to 1 it terminates the thread of token
`0x0134BC1C`.

## Priority sources

| Source | Priority the arbiter sees |
| --- | --- |
| `CommandBlock` descriptor | Byte `+0x5C`, returned by slot8 `0x008999D0` |
| `CommandNonBlock` descriptor | Global byte `0x01355296` (`0x008993C0`), never used by `0x00896510` |

The `0x0132` input and the zero substitution for that byte are in the
registration page. The arbiter does not read the command sheet. Sheet column
29 reaches it only indirectly: the base `getPriority` reads it
([selection producers](../input/chara-selection-producers.md)),
`CharaBaseClass.getCommandName` (`chara/charabaseclass.lua:399-496`) uses
`getPriority` to pick a definition name, and that definition carries the byte.

The rules apply in this order.

| Command | Condition | Name |
| --- | --- | --- |
| Any | `isDesktopCommandMode()` | `commandJudgeMode` |
| Id 12017 or 12009 | | `commandRequest` |
| `GameCommandBaseClass` | Judged at craft, harvest or negotiation | `commandJudgeMode`, over any priority |
| `GameCommandBaseClass` | `getPriority` -1, 11, 10, 6 | `commandRequest`, `commandForced`, `commandDefault`, `commandWeak` |
| `SystemCommandBaseClass` | `WidgetOpenCommand`, `MacroCommand` | `widgetCreate`, `macroRequest`, over any priority |
| `SystemCommandBaseClass` | `getPriority` -1, 4 | `commandRequest`, `commandContent` |
| `ItemCommand` | `getPriority` 10 | `commandDefault` |
| Any other case | | nil |

On a game or system command, -1 is therefore a route to a NonBlock name and is
not passed to the arbiter as a priority.

UI commands are a separate registry. `_setUICommandCondition` (`0x006EB6A0`)
and `_setUICommandTemplateCondition` (`0x006EB870`) store their integer
argument as the priority byte with selector `byte[0x0134C3FE]`, which selects
the event form. A nil argument stores priority 0 with selector
`byte[0x012C3F78]` (image value 1), which selects the request form
([UI command vectors](../event/event-base-callback-arguments.md#ui-command-vectors)).

## Reproduction

Decompile `0x00893320`, `0x00893410`, `0x00893660`, `0x008937A0`,
`0x00893AB0`, `0x00893B00`, `0x00894200`, `0x00894370`, `0x00894630`,
`0x00894800`, `0x008947C0`, `0x008949A0`, `0x00895060`, `0x008950D0`,
`0x00895A30`, `0x00896090`, `0x00896260`, `0x00896510`, `0x00896950`,
`0x008A13A0`, `0x006E8D90`, `0x006EB6A0`, `0x006EB870`, `0x006F94D0`,
`0x00703F60`, `0x00704AA0`, `0x0070A010` and `0x0070A350`. Read the vtables at
`0x01056CC4`, `0x01056CF8`, `0x01057030`, `0x0105705C`, `0x0105706C` and
`0x01057080`.

## Not established

- The wire fields and server handling of the records built at `0x0075E510` and
  `0x0075E230`, and whether a retail server answered a staged command with
  selector 2.
- Whether a setter of `+0x1C` exists outside the routines named here.
- The role of record byte `+0x20` and its writers.
- The frame cadence of MyPlayer slot4.
- The result of `_executeCommand` for a nil name or a name with no descriptor.
  The lookup `0x0071CA50` result is used without a null test.
- The run-time values of the zero-fill bytes `0x01355294`, `0x01355296`,
  `0x0134C3FE` and `0x0134C3FF`.

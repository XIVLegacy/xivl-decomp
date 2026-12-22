# Server-order event type values

This page lists the server-order event type for each condition kind, the
EndEvent handling of those types, and the check admission makes on a prior
active block. Push conditions use type `52`. The talk exchange that these
rows generalize is described in
[server-order talk admission](server-order-talk-admission.md).

## Evidence identity and method

These are static observations from retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs at image base `0x00400000`. Instructions and tables were
read with zword, ghidra-cli and direct PE section translation. Labels taken
from RTTI are identified as such.

## Condition kind and event type

Function `0x0078de50` converts a condition kind to an event type through the
jump table at `0x0078debc`. Function `0x0078dee0` converts back through the
table at `0x0078df4c`. Each block class compares the kind through its virtual
method at `+0x18`, which identifies the kind by block name.

| Kind | Block class (RTTI) | Kind test | Event type | Type byte |
| --- | --- | --- | --- | --- |
| `0` | `CommandBlock` | `0x00899130` | `50` | `0x012c3f7f` |
| `1` | `TalkBlock` | `0x00899810` | `51` | `0x012c3f80` |
| `2` | `PushBlock` | `0x008998c0` | `52` | `0x012c3f81` |
| `3` | `EmoteBlock` | `0x00899310` | `53` | `0x012c3f82` |
| `4` | Not identified | Not identified | `54` | `0x012c3f83` |
| `5` | `NoticeBlock` | `0x00899640` | `55` | `0x012c3f84` |

`0x0078de50` sends a kind above `5` to the kind `1` case. `0x0078dee0`
returns kind `1` for a type outside `50..55`.

## EndEvent handling

`0x008a13a0` indexes the byte table at `0x008a149c` by event type and jumps
through `0x008a1464`. Types `50..55` select cases `6..11`. The case for type
`52` is `0x008a1426`, which calls `0x008a10c0`, the routine that the type `51`
case `0x008a141a` also calls. Its selector table therefore applies to push:
selector `2` admits the matching pending block, selector `3` removes it, and
selectors `0`, `1`, `4` and `5` return without changing it.

## Readiness check on the prior block

Admission at `0x00893660` acts on the pending execution event at
PlayerManager `+0x0c`. When an active execution event exists at `+0x08`,
admission reads its byte `+0x20`. The `ExecutionBlockEventBase` constructor
`0x008958e0` clears that byte. A value of `1` takes the cancellation path
without the virtual check. The writer of a nonzero value was not identified.

Otherwise admission calls the active event's virtual method at `+0x10`:

| Execution event (RTTI) | `+0x10` | Result |
| --- | --- | --- |
| `ExecutionClientSideBlockEvent` | `0x00892680` | True when the dword at `+0x28` is nonzero. |
| `ExecutionServerSideBlockEvent` | `0x008926f0` | The byte at `+0x28`. |

A true result leaves the active event running. Admission sets `+0x1c`, clears
`+0x1d` and waits for that event to complete. A false result cancels the
active thread through `0x00cd09a0` before setting the same two latches.

On the client-side event, `0x00892690` stores the pointer at `+0x28` and
`0x008926a0` marks the pointed object complete and clears the pointer. On the
server-side event, `0x00892700` sets the byte and `0x00892710` clears it.
Reading these as "the event is parked waiting to be resumed" is an inference
from the writers and the RTTI name
`ClientOrderEventWaitingResumeChecker`. The callers that set the client-side
pointer were not traced.

# Event cancel routes and the warp gate

This page records what reaches the cancel callback of a block event, which
boolean each route passes, and how a warp of the local player closes and
reopens event admission. The record layout and callback vectors are in
[callback arguments and admission](event-base-callback-arguments.md). The
PlayerManager listener slots are in
[the dispatcher note](../net/dispatcher-subscriber-swap.md#playermanager-token-dispatch).

## Artifact and method

Input: retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The observations use `ghidra` CLI
disassembly, decompilation and cross references, `zword` instruction bytes,
and direct PE reads of vtable cells. No client ran.

STATIC is read from instructions or data. INFERRED joins STATIC items. UNKNOWN
is not established. G is the PlayerManager of the local player. Its active
record is at G+8 and its pending record at G+`0xC`.

## Record bytes

STATIC. The block record constructor `0x008958E0` writes 0 to record `+0x20`
and `+0x21` and 1 to `+0x22`.

| Byte | Meaning | Writers |
| --- | --- | --- |
| `+0x1D` | The cancel slot already ran. Every route below tests it, so slot 1 runs once. | Each route |
| `+0x20` | A delegated function is running. | Set at `0x00897155` in `0x00896F70`, before the Lua call at `0x00897199`. Cleared at `0x00894B70` (completion) and `0x00894C22` (cancel). |
| `+0x21` | `_onPreEvent` ran and `_onPostEvent` is owed. | [Pre, post and cancel timing](event-base-callback-arguments.md#pre-post-and-cancel-timing) |
| `+0x22` | The cancel listener answers the server instead of ending the record. | 1 at construction. `0x00893800` writes 0. `0x00894BC0` writes 1 on its ending arm. |

## The cancel boolean

Record virtual `+0x04` takes a pointer to a reason byte. The Lua boolean of
`_onEventCancel` is the equality of that byte with the byte at `0x01355294`.

- A route that passes the address `0x01355294` gives true.
- A route that passes `0x012D7C38` (image value 1) gives false. `0x01355294`
  is zero fill with no write reference found.

`ExecutionClientSideBlockEvent` slot 1 `0x00893C80` calls `_onEventCancel`
with either value. `ExecutionServerSideBlockEvent` slot 1 `0x00893DE0` calls
it only for true (`0x00893DF1..0x00893DF9`). Both then call `_onPostEvent`
with false when `+0x21` is set. A server ordered record therefore never
passes false to `_onEventCancel`. A false route gives it at most
`_onPostEvent(false)`.

## s2c 0x0131 selectors 4 and 5

The `0x0131` event types 0 to 5 switch on the selector through table
`0x008A0A3C`, as the
[reply rows](npc-emote-condition-wire.md#s2c-0x0131) record.

### Selector 4

STATIC. `0x006E10C0` passes the event name to `0x008935B0`. That routine
acts only when all of these hold (`0x008935DA..0x008935F9`):

- G has an active record.
- The name equals the condition name of that record.
- Record `+0x20` is nonzero.

It then runs slot 1 with true and cancels the Lua thread of token `0xCA`, the
thread of the delegated function (`0x00893625..0x00893636`). It does not read
the event type and does not remove the record. With `+0x20` zero, selector 4
does nothing.

### Selector 5

STATIC. `0x006E10E0` reaches `0x00893800`, which compares no name.

1. It deletes the pending record without a callback (`0x00893828..0x0089384C`).
2. It does nothing more when G has no active record.
3. With `+0x20` equal to 1, it writes 0 to `+0x22`, runs slot 1 with true and
   cancels the `0xCA` thread.
4. Otherwise it runs slot 1 with false. It then cancels the `0xC9` thread of
   the block event when `0x00CD0980` reports it, and otherwise deletes the
   record.

So selector 5 gives a server ordered event `_onEventCancel(true)` only while a
delegated function is running. Between two delegated functions it ends the
event with no cancel callback.

## Thread cancel listener

STATIC. A cancelled thread reaches listener slot 2 of the PlayerManager, as
[server order talk admission](server-order-talk-admission.md) records. Slot 2
is `0x00896260`, and the `0xCA` token routes to `0x00894BC0`. It runs record
slot 1 with true if `+0x1D` is clear, clears `+0x20` and then tests `+0x22`.

| `+0x22` | Effect |
| ---: | --- |
| Nonzero | Builds a 64 byte parameter buffer and calls the c2s `0x012E` sender `0x00894090` with the byte at `0x012C3F72`, image value 1. The record stays active. |
| 0 | Writes 1. Cancels the `0xC9` thread when it is running and otherwise ends the record through `0x00893B00`. |

INFERRED. After selector 4 on a running delegated function, the client sends a
`0x012E` and keeps the event, so the server still has to end it. After
selector 5 it ends the event without that reply. Delivery of the listener
call depends on the cancelled thread being scheduled again.

A script error is not this route. It reaches listener slot 1, the completion
listener, as the
[delegate command producer](../script/delegate-command-producer.md) records.

## Warp gate at G+0x1E

STATIC. The pre warp gate `0x008A4410` calls `0x006F94D0(P, W)` at
`0x008A4450` when the current player P is nonnull. W is the CharaElement state
word, whose callers are on the
[warp end release](../net/s2c-0193-native-state.md#warp-end-release) section.
`0x006F94D0` first cancels and frees the
[job quest presenter](job-quest-triple-receiver.md#cancellation). Unless W is
`0x13`, `0x14` or `0x15`, it then calls `0x008947C0(G, P, 1)`
(`0x006F94EE..0x006F9514`). G is P+`0xF8`.

`0x008947C0` writes the byte to G+`0x1E`. When it is nonzero, it deletes the
pending record without a callback and, for an active record, calls
`0x00894630`.

| Active record state | Effect of `0x00894630` |
| --- | --- |
| `+0x20` nonzero | The selector 4 route, `0x008935B0`, with the record's own name. |
| `+0x20` zero and record virtual `+0x10` true | Builds a record through `0x0075E230`, calls the end routine `0x00893520` (slot 1 with false) and then calls `0x0075AF70` on the built record. |
| `+0x20` zero and virtual `+0x10` false | Slot 1 with false, then cancels the `0xC9` thread or ends the record. |

The post warp routine `0x00703F60` calls `0x008947C0(G, P, 0)` at `0x00703FA8`
unless W is `0x16`.

While G+`0x1E` is nonzero, the block arbiter `0x008939C0` rejects every new
block event (`0x008939C9..0x008939E3`). The NonBlock manager does not test the
byte. `0x006E11D0` returns the same byte to the kick receive step.

INFERRED. A warp of the local player drops its pending event, cancels or ends
its active block event and refuses new block events until the post warp call.
A kick that takes the refusing row of the
[retry queue](order-receiver-retry-queue.md#when-the-kick-receive-step-refuses)
waits there until then. A kick on a row that does not test the byte is not
held.

UNKNOWN. The mapping from W values to kinds of warp, the content of the built
outgoing record, and any live result.

## Server consequences

INFERRED, for an implementation that orders events:

- Selector 4 cancels only a running delegated function, named by the event.
- Selector 5 needs no name. It gives a server ordered director no cancel
  callback unless a delegated function is running.
- Do not expect a block event started while the player is warping to run.

## Reproduction

Check the digest. Disassemble `0x006E10C0`, `0x006E10E0`, `0x008935B0`,
`0x00893800`, `0x008958E0`, `0x00893DE0`, `0x00894BC0`, `0x00896260`,
`0x008A4410`, `0x006F94D0`, `0x008947C0`, `0x00894630`, `0x00703F60` and
`0x008939C0`. List references to `0x01355294`. The token initializers at
`0x00F18620` and `0x00F18640` pass `0xC9` for `0x0134BC18` and `0xCA` for
`0x0134BC1C`.

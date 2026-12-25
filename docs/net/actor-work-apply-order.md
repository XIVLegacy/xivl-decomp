# Actor work apply order and readiness

A clientbound `0x0137` value goes through two steps. The parser stages it in
the registered writer, and a later updater run commits it to the work storage
and notifies Lua. This page records what separates the two steps: the actor
work state, the deferred updater queue and the readiness test of each writer.
It also records how streams that arrive early are kept and replayed.

[Actor work property stream](work-property-stream.md) owns the record grammar,
[actor work completion targets](actor-work-completion-targets.md) owns the
record processor and the `_onUpdateWork` arguments,
[work request queue](work-request-queue.md) owns the requests sent back and
[SyncWriter property handlers](sync-writer.md) owns writer registration.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32
image base `0x00400000`. Addresses are VAs. The instructions were read with
GNU `objdump -d -M intel`, and data cells were read from the file-backed PE
sections with Python. STATIC means read from instructions or data. INFERRED
means concluded from a STATIC read without tracing the use. MEASURED is counted
from a tracked capture-derived file. No client code ran.

Below, C is the work context of one actor (the record with vtable
`0x00FE044C`), C `+0x24` is its state, U is a work updater and H is the object
whose `+0xEC` holds the context manager.

## Staging and commit

STATIC. A writer's apply slot (slot 1, `0x00D30C70` for the common writers)
adds 1 to the counter at writer `+0x0C` and stores the bytes in the writer.
The work storage and Lua are reached only by slot 4 (`0x00D30C90`), which
calls slot 7 and subtracts 1 when the counter is nonzero. The record processor
calls slot 4 for each collected writer from `0x00773F10`
(`0x00774041..0x0077404D`), before the `_onUpdateWork` call.

So the statement that all values are applied during the parse loop holds for
writer storage only. A scalar property listed twice in one stream commits the
last value, because both updater runs read the same writer.

## Work state

STATIC.

| State | Set at | Condition |
|---:|---|---|
| 0 | context construction (`0x0076DCAD`) | none |
| 2 | `0x007758EB` | Activation of a context whose property map is empty |
| 1 | `0x0077593F` | Activation of a context with registered properties |
| 2 | `0x0077533C` | State 1 and the parser reads a completion target with an empty first string and second string `_init` |

The record processor `0x00774220` tests the state at `0x0077424D`. Outside
state 2 it drops every record whose target is not that `_init` target
(`0x00774253..0x0077427D`). A dropped record gets no updater, so it commits
nothing and calls nothing. Its values stay staged in their writers, and they
are committed only if a later admitted record lists the same property again.

The parser writes state 2 while it is still reading tags, and records are
processed after the loop. So one stream that contains a `/_init` completion
target admits all of its records, including those in front of that target.

The `_init` record of state 1 is built with completion byte 1 and callback
byte 0 (`0x00775321..0x00775343`). Every other completion record has both set
(`0x007753C6..0x007753E1`). A `/_init` target read in state 2 is therefore an
ordinary completion: it commits and calls `_onUpdateWork("", "_init")`.
INFERRED: this is how the `_init` arm of a script's `_onUpdateWork` is reached,
since the first `/_init` of an actor with registered work calls no Lua work
callback. An actor with an empty property map is in state 2 from activation, so
its first `/_init` is already an ordinary completion.

## Activation

STATIC. `0x00775890` activates a context. Control slot 11 calls it, from
`0x006E1837` in `0x006E17E0` (CharaBase family) and from `0x006E1FC6` in
`0x006E1F70` (DirectorBase).

1. A key with both top bits set returns at once (`0x0077589C..0x007758A8`).
2. It stores 1 at C `+0x28`. With property map size C `+0x14` zero it stores
   state 2 and returns, so steps 3 and 4 do not run for it.
3. Otherwise it calls `0x00CC72C0` with argument 0 (`0x0077591E`), which
   clears the instance ready byte `+0x7D`
   ([ready byte writers](../actor/run-event-gate-candidates.md)), and stores
   state 1.
4. It looks the key up in the early-stream map at manager `+0x0C`
   (`0x00775946`), calls the parser once for each kept stream in stored order
   (`0x007759B0..0x00775A04`) and erases the entry (`0x00775A19`).

The `_init` record has callback byte 0, so `0x00773F10` calls `0x00CC72C0`
with argument 1 (`0x0077418B`) where it would otherwise call Lua. That sets
`+0x7D` again. An actor with registered work therefore stays not ready from
activation until a `/_init` completion arrives. A stream that holds only the
`/_init` target and no property is enough: the parser builds a record for a
target with an empty property range.

## Streams before the actor

STATIC. Three stores keep early `0x0137` data.

| Store | Used when | Replayed |
|---|---|---|
| Manager `+0x0C`, one list of streams per key | `0x00775A30` finds no context, or a context in state 0 | At activation of a context with registered properties, one parser call per stream |
| NullActorImpl `+0x20`, receiver clones | See below | At bind, before the Lua implementation exists ([receiver dispatch](actorimpl-receiver-dispatch.md#retention-after-actor-lookup)) |
| Updater map of C (`+0x18`), by target | A record with completion byte 0 in state 2 | When a completion record takes it |

The NullActorImpl slot 60 body `0x00775BD0` passes a stream straight to
`0x00775A30` while its byte `+0x51` is clear and the context is not in state 2
(`0x00775C03..0x00775C26`). After that call it tests the last seven stream
bytes (`0x00775C6F..0x00775CFF`): a byte of `0x82` or more followed by
`/_init`. On a match it sets `+0x51`, and every later `0x0137` for that
implementation is queued as a receiver. So the first stream that ends with
`/_init` closes the direct route. Streams are never concatenated.

INFERRED. The NullActorImpl replay at bind runs after the context insertion
of the same actor and after activation
([Replay at bind](actor-work-apply-gate.md#replay-at-bind)).

## Continuation key of an actor

STATIC. The static object at `0x0134BB08` is built from the literal
`/__continue` at `0x00FD8634` (`0x00F18513..0x00F18539`). The parser uses it as
the target of known properties left after the last target record
([target records](work-property-stream.md#target-records-and-the-applied-list)).

- A record with completion byte 0 is stored in the updater map under its own
  target (`0x00774465..0x00774482`).
- A record first looks its own target up. When that misses and the target is
  unindexed, it takes the `/__continue` updater (`0x007742F4..0x007743A7`). An
  indexed target does not fall back. This holds for both completion bytes, so a
  request-band record can take the updater and park it under its own target.
- Properties join the updater once each (`0x00768310`).

This is the rule that
[the group receiver](sync-writer.md#group-updater-apply-and-notification) uses
with its own key object.

## Deferred updater queue

STATIC. `0x00774220` runs a completed updater at once through `0x00773F10`
(`0x007744AE`), without looking at the queue. When the status is not the
success byte it appends the updater to the queue at H `+0xF0`
(`0x007744EF`). The consumer of that queue is `0x00583440`
([queue identity](../event/order-receiver-retry-queue.md#queue-identity) names
its caller). It works from the front:

| Status byte | Effect |
|---|---|
| `byte[0x012C3120]` (1) | Stop the pass (`0x005834E9`). Nothing behind the front is tried |
| `byte[0x012C3121]` (2) | Move the updater aside and go on. Set-aside updaters are put back at the front afterwards (`0x0058366F`) |
| any other | Destroy the updater. The pass ends after 32 (`0x005835E3`) |

A later update that is ready can therefore commit before an older queued one.
A queued updater that never becomes ready holds back every updater queued
after it, for all actors. No timeout was found. An updater whose key no longer
resolves returns success and is destroyed.

Status 2 has one source. `0x00762D20` sets U `+0xC7` when the second target
string is `stateAtQuicklyForAll` (`0x00FD866C`), and `0x00773F10` then returns
2 while `0x0077C440` finds an entry for U in the manager map at `+0x18`
(`0x00773FF1..0x0077401E`). STATIC: the container is a set of u32 keys with
one inserter, `0x00578390`, and the test also requires the dword at manager
`+0x38` to be above 0
([What fills and empties the set](actor-work-apply-gate.md#what-fills-and-empties-the-set)).

## Writer readiness

STATIC. `0x00773F10` requires slot 3 of every collected writer to return
nonzero, else status 1.

| Writer | Slot 3 | Ready when |
|---|---|---|
| Boolean, integers, float, string, individual index | `0x00D30C80` | The counter is nonzero |
| Array and endian-adjusting arrays | `0x00D2FD90`, `0x00D31210`, `0x00D312D0`, `0x00D313B0` | The counter is nonzero and the buffered bytes reach the declared size at `+0x10` |
| Actor | `0x00D2FE00` | The counter is nonzero and each referenced id that passes predicate `0x00CD80F0` resolves to an instance with `+0x7D` set |
| ActorArray | `0x00D307D0` | The counter and declared-size tests above come first. Then one child Actor writer per 4 bytes of declared size must be ready ([ActorArray writer](actor-work-apply-gate.md#actorarray-writer)) |
| ArrayPartial, shared-work wrapper | `0x00D2FDC0`, `0x00CFECF0` | The inner writer's answer |

STATIC. Predicate `0x00CD80F0` is true for a key whose bits 20 to 23 are
`0xF` and whose value masked with `0xF0F00000` equals the value stored for
that group ([Predicate 0x00CD80F0](actor-work-apply-gate.md#predicate-0x00cd80f0)).

## Paged arrays

STATIC. The array apply `0x00D30640` compares the declared size with the dword
94 at `0x0110E1A4` (`0x00D30646`). This is the apply of SyncWriterArray. The
ArrayPartial apply `0x00D30A70` makes the marker step below at every declared
size. Its placement of an indexed window is STATIC in
[ArrayPartial](sync-writer-classes.md#arraypartial). Which property hashes reach the
ArrayPartial writer was not traced.

- Below 94 it replaces the buffer with the record value.
- From 94 up, the last value byte is a page marker. `0x00758B60` (slot 1 of the
  context table `0x00FE0438`) compares it with `byte[0x00FE05A2]`, which is 1.
  A match empties the buffer. Then the first width minus 1 bytes are appended.

Slot 7 (`0x00D302A0`) passes the whole buffer on and empties it.

INFERRED. An intermediate page belongs under a request-band target, which parks
the updater, and only the last page under a completion target. A completion
target on a short buffer queues an updater that may never become ready: the
run that later commits the full array empties the buffer again. A fixed array
below 94 bytes that is sent short is never ready either.

MEASURED. The 60 retained samples of
`xivl-captures:derived/payload_samples.json`, key `samples.s2c.0x0137`
(SHA-256
`2f790fb4045b0772d049a8b4957f67fd530b4b7bb89967e0e08ccee94b3134e6`), hold two
paged property hashes, each with 104 data bytes in two messages.

| Hash | Page | Width | Last byte | Target tag | Samples |
|---|---:|---:|---:|---:|---:|
| `0x2F394338` | 1 | 95 | 1 | `0xB1` | 8 |
| `0x2F394338` | 2 | 11 | 3 | `0xB1` | 8 |
| `0x0AD1CE80` | 1 | 95 | 1 | `0xB1` | 8 |
| `0x0AD1CE80` | 2 | 11 | 3 | `0x8F` | 6 |

`0xB1` is in the request band and `0x8F` is a completion tag. The array writer does not distinguish marker 3 from
any other marker that is not 1.

The two hashes are those of `charaWork.battleSave.skillLevel` (`0x2F394338`)
and `charaWork.battleSave.skillLevelCap` (`0x0AD1CE80`) under
`murmur_hash2_backward(path, 0)` of
[`tools/validate_murmur2.py`](../../tools/validate_murmur2.py).

## Not established

- A runtime observation of a blocked queue or a dropped record.

## Reproduction

```text
objdump -d -M intel --start-address=0x00773F10 --stop-address=0x00774520 ffxivgame.exe
objdump -d -M intel --start-address=0x007752C0 --stop-address=0x00775400 ffxivgame.exe
objdump -d -M intel --start-address=0x00775890 --stop-address=0x00775DC8 ffxivgame.exe
objdump -d -M intel --start-address=0x00583440 --stop-address=0x005836D0 ffxivgame.exe
objdump -d -M intel --start-address=0x00D2FD90 --stop-address=0x00D30000 ffxivgame.exe
objdump -d -M intel --start-address=0x00D30640 --stop-address=0x00D30708 ffxivgame.exe
```

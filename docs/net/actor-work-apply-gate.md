# Actor work apply gate: manager map and predicate

A work updater that is ready to run can still be held back or parked by three
tests that [actor work apply order](actor-work-apply-order.md) left open: the
manager container that holds back a `stateAtQuicklyForAll` completion, the
per-key test of the Actor and ActorArray writers, and the point at which the
streams kept by a NullActorImpl are replayed. This page joins each of them to
the routine that feeds it. It also records the initial value of the two fields
that the instantiation queue reads without a traced source.

[Actor work apply order](actor-work-apply-order.md) owns the work state, the
deferred queue and the status bytes. [s2c 0x0193 native
state](s2c-0193-native-state.md#actioncheck-consumers) owns the two routines
that mutate the container, and [combat result
element](combat-result-element.md#staging) owns their callers. The key
classifier is owned by
[RunEventFunction binding](../event/event-base-callback-arguments.md#runeventfunction-binding).
Facts recorded on those pages are linked here and not repeated.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32
image base `0x00400000`. Addresses are VAs. Instructions were read with
`llvm-objdump -d --x86-asm-syntax=intel` (LLVM 21.0.0) and with Capstone
`5.0.7` over the file-backed `.text` section. Direct callers were found by a
Python scan of `.text` for `E8` and `E9` rel32 operands that resolve to the
target. Data cells and vtable words were read from the file-backed sections
with Python. A decompiler was not used for any claim below. No client code ran.

STATIC means read from instructions or data. INFERRED means concluded from
STATIC reads without tracing every link. UNPROVED means the instructions do not
settle it.

Names used below: M is the manager at `[H+0xEC]` (`0x3C` bytes, constructor
`0x0076FC60`, built at `0x00773399` and stored at `0x007733A7`). H is the
`0x138`-byte object built by `0x00773270`. C is the work context of one actor,
U is a work updater and S is a script-instance record whose byte `+0x7D` is the
[ready byte](../actor/run-event-gate-candidates.md).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The container at M `+0x18` is an ordered set of u32 keys, with its head at `+0x1C` and its count at `+0x20`. The dword at M `+0x38` is a separate word, the ActionCheck value | STATIC | [Manager layout](#manager-layout) |
| `0x0077C440` returns true only when the signed dword at M `+0x38` is above 0 and the set holds the first dword of U | STATIC | [The hold test](#the-hold-test) |
| The constructor stores 0 at M `+0x38`. The only other writer found is the `0x0193` subopcode `0x13` arm | STATIC | [Manager layout](#manager-layout) |
| The direct call sites of the set routines that pass M `+0x18` give one inserter, `0x00578390`, and three removers: `0x005785D0`, the destructor and the clear in `0x007680D0` | STATIC | [What fills and empties the set](#what-fills-and-empties-the-set) |
| With the ActionCheck word at its constructed value, no `stateAtQuicklyForAll` completion is ever held | INFERRED | [Held completion](#held-stateatquicklyforall-completion) |
| The set key of a combat result and the first dword of U are the same actor id space | INFERRED | [Held completion](#held-stateatquicklyforall-completion) |
| The Actor writer waits only for a staged key that passes predicate `0x00CD80F0`, and it then requires a record with `+0x7D` set | STATIC | [Actor writer](#actor-writer) |
| A staged key that fails the predicate is never waited for | STATIC | [Actor writer](#actor-writer) |
| The readiness poll itself calls `0x00CDDE20` when the lookup misses and the key is not on the engine `+0x1C8` list | STATIC | [Actor writer](#actor-writer) |
| ActorArray builds one Actor writer per 4 bytes of declared size and is ready when every child is ready | STATIC | [ActorArray writer](#actorarray-writer) |
| The replay of the NullActorImpl queues runs inside `0x0076C8D0`, after the context insertion and after activation | INFERRED | [Replay at bind](#replay-at-bind) |
| A replayed `0x0137` receiver calls `0x00775A30`, the same entry a direct stream uses | STATIC | [Replay at bind](#replay-at-bind) |
| The queue flag `+0x175` is constructed as 0 by the only direct caller of the constructor | STATIC | [Queue flag and CoreWork](#queue-flag-and-corework) |
| `CoreWork+0x0C` is constructed as 0 and `+0x10` as `0xE0000000` | STATIC | [Queue flag and CoreWork](#queue-flag-and-corework) |
| A blocked queue or a held record in a running client | UNPROVED | [Open](#open) |

## Manager layout

STATIC. Constructor `0x0076FC60` (one caller, `0x00773399`) builds:

| Offset | Content | Site |
|---:|---|---|
| `+0x00` | Map from actor key to context C | `0x0076FC8B` |
| `+0x0C` | Early-stream map | `0x0076FC99` |
| `+0x18` | Ordered set of u32 keys, built by `0x00783770` | `0x0076FCA6` |
| `+0x24` | Request deque, with `+0x28..+0x34` cleared | `0x0076FCB5..0x0076FCBE` |
| `+0x38` | Dword, stored as 0 | `0x0076FCC6` |

The set node holds its key at node `+0x0C` and its nil byte at node `+0x11`
(`0x0062F329..0x0062F349`). The lookup reads nothing else from a node but the
two child links at `+0x00` and `+0x08`, so it is a set and not a map with a
value.

A scan of `.text` for a load of `[reg+0xEC]` followed in straight-line code by
an access at `+0x38` of the loaded register finds three sites: `0x005783FC`,
`0x00578640` and `0x00578D6C`. The first two are the gates recorded in
[ActionCheck consumers](s2c-0193-native-state.md#actioncheck-consumers). The
third is the `0x0193` subopcode `0x13` arm, whose store is `0x00578E94`. In
the range `0x00764000..0x00792000`, which holds the manager methods, the
byte-pattern scan for a dword store, add, subtract, increment or decrement at
`[reg+0x38]` finds three stores: this constructor and the constructors of two
other objects (`0x00765EBC`, `0x007677A6`). So the word starts at 0, which the
[0x0193 page](s2c-0193-native-state.md#handler-arguments-and-stored-words)
left open, and no writer other than the subopcode `0x13` arm was found. The
scans do not cover a store through a pointer to the word.

The two UTF-16 literals on that arm are `ActionCheck` followed by two Japanese
characters at `0x00FA6D64` and at `0x00FA6D8C`. They are the only name the
binary gives this word.

## The hold test

STATIC. `0x00773F10` reaches the test only for an updater whose byte
`U+0xC7` is set (`0x00773FF1`), which
[apply order](actor-work-apply-order.md#deferred-updater-queue) ties to a
second target string of `stateAtQuicklyForAll`. It loads M through
`0x00CC7510`, `[[result]+4]` and `+0xEC` (`0x00773FFC..0x00774006`), pushes U
and calls `0x0077C440` (`0x0077400F`). A true answer returns
`byte[0x012C3121]`, image value 2, the status 2 of the apply order page
(`0x00774018`).

`0x0077C440` has one caller. Its instruction-level account is in the
[readiness gate page](../script/work-callback-readiness-gate.md#exact-local-condition).
With the layout above its two inputs have an identity:

- `[M+0x38]` is the ActionCheck word. A value of 0 or below returns false
  before any lookup (`0x0077C443..0x0077C447`).
- `0x0062F320` is a lower-bound search of the set at M `+0x18`. It compares the
  dword at node `+0x0C` with the dword its argument points to
  (`0x0062F335..0x0062F35F`), and the argument is U, so the key is the first
  dword of U. A miss returns the head, and `0x0077C474` compares the result
  with the head read from M `+0x1C`.

So the answer is `ActionCheck > 0` and `*U` is in the set.

## What fills and empties the set

STATIC. Every operation on M `+0x18` found:

| Operation | Routine | Site | Condition |
|---|---|---|---|
| Insert | `0x00582BC0` | `0x0057840B` in `0x00578390` | ActionCheck above 0 and the effect id outside the exclusions |
| Erase a key | `0x00583290` | `0x0057864A` in `0x005785D0` | The same two conditions, and a nonzero dword at `this+0x04` (`0x00578618..0x0057861D`) |
| Clear | `0x00581A60` | `0x00768152` in `0x007680D0` | None. The count at `+0x20` is zeroed at `0x00768160` and the request deque is cleared at `0x00768172` |
| Destroy | `0x007835A0` | `0x0076EFD0` in `0x0076EF90` | Manager destruction |

`0x00582BC0` has a second call site, `0x00767110` in `0x00767100`, which
passes `this+0x20` of another object. `0x00583290` has no other caller.
`0x00581A60` has two more call sites, `0x00581A97` inside itself and
`0x00582FCA`. `0x007835A0` has a second call site, `0x007730B7`, which passes
`+0x20` of another object, and four jump sites in the range
`0x00EA3117..0x00EA40C5`. `0x007680D0` has one caller, the
[`0x0007` arm](../actor/current-area-master-list.md#trim-on-0x0007), which
loads M at `0x00575FE7` and calls at `0x00575FF2`.

The exclusions are the ones the 0x0193 page lists: effect id `0x7C000062`,
`0x10000000..0x10FFFFFF` and `0x14000000..0x14FFFFFF`
(`0x005783BA..0x005783D9` and `0x005785F7..0x00578616`). The id is the second
stack argument of both routines. Both read the key as the dword their first
argument points to (`0x005783DB..0x005783E6` and `0x0057861F..0x0057862A`).

The callers and their keys, read from the call sites:

| Site | Caller | Key | Runs when |
|---|---|---|---|
| `0x00587347` | Base stager `0x00587210` | Element `+0x88`, read by `0x004D6750` | Record control halfword `+0x32` is nonzero (`0x0058731E`) |
| `0x005873D0` | Single-row stager | Row `+0x00`, the row target actor id | Row text id is nonzero (`0x005873A8`) |
| `0x00587477`, `0x0058754A` | Ten-row and eighteen-row stagers | Row `+0x00` of each row | That row's text id is nonzero |
| `0x00585B44` | `0x00585AF0`, erase | Element `+0x88` | Class 5 drain |
| `0x0058C2E5` | `0x0058C220`, erase | Element `+0x88` | Header line, after the control halfword is cleared |
| `0x0058C61F` | `0x0058C220`, erase | Row pointer, so row `+0x00` | Row loop |

The record and row layouts are in
[combat result staging](combat-result-element.md#staging). An insert is made at
staging time, when the `0x0139` to `0x013C` message is parsed. The matching
erase is made at drain time, one record for each element for each frame
([drain](combat-result-element.md#drain)).

## Held stateAtQuicklyForAll completion

INFERRED from the three sections above. A completion whose second target string
is `stateAtQuicklyForAll` returns status 2 and is appended to the deferred
queue only when all of these hold at the moment `0x00773F10` runs:

1. A `0x0193` with subopcode `0x13` and a value above 0 as a signed dword was
   applied earlier, and no later one lowered it to 0 or below.
2. A `0x0139`, `0x013A`, `0x013B` or `0x013C` was staged for an element whose
   key equals the actor of the completion and whose control halfword is
   nonzero, or one of its rows with a nonzero text id names that actor as
   target. Its effect id is outside the exclusions.
3. The drain has not yet posted that header or row, and no `0x0007` arm ran in
   between.

The queue consumer sets a status-2 updater aside and tries it again on its next
pass ([queue rule](actor-work-apply-order.md#deferred-updater-queue)), so the
completion commits on the first pass after the erase. The properties of that
record stay staged in their writers meanwhile.

Without step 1 the set is never filled and the test returns false at its first
branch. A server that never sends subopcode `0x13` therefore never has a
completion held on this path.

The 0x0193 page states that no gated result of the two routines reaches Lua or
another public consumer. That statement is about their return values.
`0x0077C440` reads the set they mutate, from the work path.

That the key spaces agree is INFERRED. The inserted key is an element key or a
row target actor id, and the looked-up key is the first dword of U, which the
[updater construction](actor-work-completion-targets.md#new-updater-key-construction)
copies from the actor key of the stream. No instruction compares the two
sources with each other.

## Predicate 0x00CD80F0

STATIC. `0x00CD80F0` is `mov ecx,[ecx+0x1C4]` and a jump to `0x00D035D0`. Its
receiver is the script engine and its one stack argument points to a u32 key.
The rule it applies, the group table it reads and the byte `0x0F` at
`0x0130D426` are recorded in
[RunEventFunction binding](../event/event-base-callback-arguments.md#runeventfunction-binding):
true when group `0xF` is registered and `key & 0xF0F00000` equals the value
stored for that group, `0xA0F00000`. Bits 24 to 27 and the low 20 bits are not
tested. That key shape is the one of the
[static-actor registry](../resource/static-actor-registry.md#static-creation-and-the-wire-key).

It has six direct callers:

| Site | In | Use |
|---|---|---|
| `0x00CC70BB` | `0x00CC70B0` | Returns false when the predicate is true, and calls `0x00CD8040` otherwise |
| `0x00CC7192` | `0x00CC7190`, tail jump | The bare predicate |
| `0x00CC7A5B` | Resolver `0x00CC7A50` | Selects lookup `0x00CD81D0` when true, `0x00CD8160` when false |
| `0x00D2FE9D` | Actor writer slot 3 | Readiness, below |
| `0x00D30467` | Actor writer slot 6 | Staging, below |
| `0x00D301F8` | Actor writer slot 7 | Commit, below |

`0x00CD81D0` returns 0 for a key equal to the dword at `0x0130C778`, image
value `0xE0000000` (`0x00CD81D8`), and for a key that fails the same predicate
(`0x00CD81F0`). Otherwise it looks the key up in
the container at engine `+0x17C` through `0x00D0A3D0`.

## Actor writer

STATIC. The Actor writer has vtable `0x01110334`, which
`config/ffxivgame.rtti.json` names
`Component::Lua::GameEngine::Work::Memory::SyncWriterActor`. Its slot 1 is the common
apply `0x00D30C70`, which adds 1 to the 16-bit counter at `+0x0C` and jumps to
slot 6. Slots 3, 6 and 7 are `0x00D2FE00`, `0x00D303C0` and `0x00D30160`. The
writer keeps a deque of 8-byte elements at `+0x14` (block map `+0x18`, first
index `+0x20`, count `+0x24`). An element is a u32 key and a ready byte at
`+4`.

Slot 6, staging:

1. Copies the record value into a zeroed dword local through `0x009D4600`,
   with the length taken from its 16-bit length argument
   (`0x00D303E8..0x00D303FE`), and uses that dword as the key. The ActorArray
   writer below passes the length 4. With writer byte `+0x0E` set the four
   bytes are reversed first (`0x00D30406..0x00D30427`).
2. Calls the predicate on the key (`0x00D30467`). When it is true, it calls
   `0x00CD80D0` and then `0x00CD81D0`, and sets the ready byte if the returned
   record is nonzero with `+0x7D` set (`0x00D30485..0x00D30493`).
3. Appends the element with `0x00D31060` (`0x00D304A0`).

`0x00CD80D0` enters `0x00D037A0`, which for a key of this shape adds 1 to a
per-key count only when classifier byte `+0x54` is set
(`0x00D037A6..0x00D03808`).

Slot 3, readiness (`0x00D2FE00`): a zero counter returns false. Otherwise it
walks every element in order.

- A key that fails the predicate is skipped (`0x00D2FE9D..0x00D2FEA4`).
- An element whose ready byte is already set is skipped (`0x00D2FECC`).
- Otherwise it calls `0x00CD81D0` (`0x00D2FF04`). When that returns 0 it asks
  `0x00CD80E0` (`0x00D2FF1A`), which walks the list at `+0xFC` of the object
  at engine `+0x1C8` and compares the dword at node `+0x08` with the key
  (`0x00D132B0..0x00D132F3`). A key on that list is left unready. A key that is not on it
  is passed to `0x00CDDE20` with a second argument of 0 (`0x00D2FF32`), the
  creation routine that
  [static creation](../resource/static-actor-registry.md#static-creation-and-the-wire-key)
  records.
- A record from either call with `+0x7D` set marks the element ready
  (`0x00D2FF3B..0x00D2FF4A`).
- The first element that is still unready ends the walk with false
  (`0x00D2FF70..0x00D2FF96`).

Slot 7, commit (`0x00D30160`): for each element in order it reads the stored
key through slot 3 of the storage object at `+0x04`, calls `0x00CDB0E0` on it
when it passes the predicate, and writes the new key through slot 1 of the
storage object (`0x00D301DC..0x00D30257`). It then empties the deque
(`0x00D30287`). Several staged values are therefore all written, and the last
one stays.

Consequences, STATIC for the walk and INFERRED as rules:

- A value of 0, `0xE0000000`, or any key outside the `0xA0F00000` shape makes
  the writer ready as soon as its counter is nonzero. A key whose bits 28 to
  31 are not `0xA` or whose bits 20 to 23 are not `0xF` is never waited for.
- A key of the `0xA0F00000` shape holds its updater at status 1 until the
  record of that key has `+0x7D` set. The poll starts the creation itself, so
  the server does not have to send anything for a key the client can create.
- Status 1 at the front of the deferred queue stops the pass
  ([queue rule](actor-work-apply-order.md#deferred-updater-queue)), so every
  updater queued behind it waits for the same record.
- Every staged element is tested, not only the last one. An earlier value with
  an unready key holds the updater even when a later value of the same
  property is ready.

## ActorArray writer

STATIC. The ActorArray writer has vtable `0x011102EC`
(`SyncWriterActorArray` in the same catalog), with slot 3 at
`0x00D307D0` and slot 7 at `0x00D30320`. After the counter and declared-size
tests (`0x00D307D6..0x00D307F2`) slot 3 does this:

1. When the child vector at `+0x28` is empty it builds `declared size / 4`
   children (`0x00D30816..0x00D308AF`). Each child is a `0x28`-byte Actor
   writer from constructor `0x00D30110`, which installs vtable `0x01110334` and
   takes the engine from parent `+0x24`. Child `i` gets the storage object of
   the parent at `+0x04` and the offset `parent[+0x08] + 4 * i` at `+0x08`
   (`0x00D30890..0x00D308A0`).
2. When parent byte `+0x38` is clear it calls slot 1 of each child with the
   address of its 4 bytes in the parent buffer, the length 4 and a third
   argument of 0 (`0x00D308D0..0x00D30917`), then sets `+0x38`
   (`0x00D3092D`). INFERRED: each child stages its key once between two
   slot 7 calls, because only slot 7 clears `+0x38`.
3. It calls slot 3 of every child (`0x00D30967..0x00D3096E`). One false answer
   makes the result false, and the walk still visits the remaining children.

Slot 7 calls slot 4 of every child, clears `+0x38` and empties the buffer
(`0x00D3035A..0x00D303AC`). Slot 4 of a child is `0x00D30C90`, which calls the
child's slot 7 and subtracts 1 from its counter when the counter is nonzero.

The element test is therefore the Actor writer test above, applied to each
4-byte element. One element of the `0xA0F00000` shape whose record is not
ready holds the whole array. Because step 3 visits every child, one poll asks
for the creation of every missing record of the array.

## Replay at bind

STATIC. `0x0076C8D0` drains the NullActorImpl queues in the order that
[binding order](event-message-binding-window.md#binding-order) records. The
`0x0137` receivers are on the queue at `+0x20`, drained by `0x00794480` from
the front (`0x0076CA10`). That routine calls slot 1 of each receiver with the
context holder and the Lua control (`0x00794509..0x0079451A`) and then destroys
it. The loop also stops after the number of receivers given by the dword at
queue `+0x14` when that dword is nonzero (`0x00794545..0x00794555`). Its value
was not traced. The LuaActorImpl is allocated only after both drains
(`0x0076CA15`).

Slot 1 of the `0x0137` receiver is `0x0089E550`, slot 1 of the vtable that
`config/ffxivgame.vtable_slots.jsonl` names
`Application::Lua::Script::Client::Command::Network::SyncMemoryReceiver`. It
calls `0x00775A30` with the manager from `+0xEC` and the stored stream
(`0x0089E59E..0x0089E5AA`). That is the entry a
direct stream uses, so a replayed stream is parsed when the context state is
not 0 and is moved to the early-stream map at M `+0x0C` otherwise
([update before the actor](work-request-queue.md#update-before-the-actor)).

`0x0076C8D0` has two callers:

- `0x00574880` in `0x00574830`, the callback of a waiting node. The pass
  `0x00766F00` runs it at `0x0076703A`, right after it writes control `+0x5C`
  at `0x00767028`, and only for a control whose record has `+0x7D` set
  ([kick gate writer](../actor/kick-gate-writer.md)).
- `0x00774745` in `0x00774700`, on the arm where the control already has
  `+0x5C` set on entry (`0x0077473A..0x0077473D`).

INFERRED order for one actor, from those reads and the linked pages:

1. Instance creation inserts the context in state 0
   ([record insertion](../resource/attribute-resource-and-scene-binding.md#initialization-completion-and-record-insertion)).
   A `0x0137` that arrives now goes straight through NullActorImpl slot 60 to
   `0x00775A30` and is kept at M `+0x0C`.
2. Init completion fires control slot 11, which activates the context. A
   context with registered properties goes to state 1, has `+0x7D` cleared and
   gets the kept streams parsed
   ([activation](actor-work-apply-order.md#activation)).
3. A stream with a `/_init` target moves the context to state 2 and sets `+0x7D`
   again. Until then slot 60 still passes each stream straight through.
   Every later stream is queued as a receiver, because slot 60 queues once the
   context is in state 2 or its byte `+0x51` is set.
4. The next pass of `0x00766F00` finds `+0x7D` set, writes `+0x5C` and runs
   the callback. The queued receivers are replayed in arrival order against a
   context that is in state 2, so each replayed record is admitted.

So the replay is after the context insertion and after activation on this path,
and no record of a replayed stream is dropped by the state test. This is
INFERRED and not STATIC because `+0x7D` has other writers
([explicit activation](../actor/run-event-gate-candidates.md#explicit-activation-and-fresh-records)),
and a control promoted through one of them could be bound while its context is
still in state 1. In that case the replayed records that do not target `/_init`
are dropped by the
[state test](actor-work-apply-order.md#work-state).

A context with an empty property map is in state 2 from activation, and its
activation returns before the kept streams are parsed. Streams that arrived
before its activation stay at M `+0x0C`.

## Anchors already recorded

These two anchors are listed as untraced in `config/actor_instantiation.json`
and are recorded elsewhere. Nothing new was found for them.

- `0x00765410`, the owner readiness test of the commit label: its three
  conditions and their sources are in
  [owner readiness](../actor/actor-instantiation-and-self-player.md#owner-readiness).
- `0x00774700`: the two conditions of the DesktopWidget request, control `+0x5C`
  clear and the class name equal to `DesktopWidget` (`0x00FDF4B8`), are in
  [local DesktopWidget](../actor/actor-instantiation-and-self-player.md#local-desktopwidget)
  and [kick gate writer](../actor/kick-gate-writer.md). The arm with `+0x5C`
  set is the direct bind of the previous section.

## Queue flag and CoreWork

STATIC. Byte `+0x175` of the instantiation queue is the second stack argument
of constructor `0x00773A30` (`0x00773AD4`). The constructor has one direct
caller, `0x0057A5CF`, which pushes the immediate 0 (`0x0057A5C6`) for a
`0x178`-byte allocation (`0x0057A5A9`). A linear disassembly of `.text` holds
five instructions with the displacement `0x175` on a base register other than
`esp`: the store above, the read at `0x007665E9`, and `0x00B68154`,
`0x00B6836A` and `0x00B91B33`. The last of these is a read. `0x00B68154` is in
routine `0x00B67B60`, which stores 1 after it compares a `0x13`-byte name with
`ENABLE_SCD_PRIORITY` (`0x010AE980`, `0x00B68140`). `0x00B6836A` is in routine
`0x00B682A0`, which stores 0 at `+0x174`, `+0x175` and `+0x176` of its
receiver (`0x00B68364..0x00B68370`). The queue constructor stores nothing at
`+0x176`. That these three sites work on another object is INFERRED and their
receivers were not traced. On that reading the queue flag has no writer after
construction and stays 0, and state 5 skips its candidate whenever byte
`+0x174` is also clear.

STATIC. The object whose `+0x0C` the setter `0x00758E40` writes is reached
through `0x00CC7510`, `[[result]+4]` (`0x006E3476..0x006E347D`), the same chain
that reaches H in `0x00773F10`. Constructor `0x00773270` stores 0 at `+0x0C`
(`0x00773325`) and the dword at `0x0130C778`, image value `0xE0000000`, at
`+0x10` (`0x00773328..0x0077332D`). The setter stores the same pair when its
control argument is 0 (`0x00758E44..0x00758E50`). Before the MyPlayer instance
is created `_getMyPlayer` (`0x00707970`) therefore passes a null control to
`0x00748B30`. That this object is the CoreWork of the
[instantiation page](../actor/actor-instantiation-and-self-player.md) is
INFERRED from the shared chain and from the single caller `0x0057A9E9` of the
constructor.

## Open

- A runtime observation of a held `stateAtQuicklyForAll` completion, of a
  queue blocked by an Actor property, or of a record dropped at replay.
- Whether a retail server sends `0x0193` subopcode `0x13` with a positive
  value. No capture was read for this page.
- What `0x00CDDE20` returns for a key of the `0xA0F00000` shape that the
  static-actor registry does not hold. If it returns 0 on every poll, such a
  key in an Actor or ActorArray property never becomes ready and the deferred
  queue stays blocked behind it.
- What puts a key on the list of engine `+0x1C8` that `0x00CD80E0` tests, and
  when it leaves.
- The purpose of the per-key count that `0x00D037A0` raises, and what
  `0x00CDB0E0` does at commit. Its body was not read for this page.
- The value of the dword at queue `+0x14` that can end the drain in
  `0x00794480` early, and whether a receiver can be left queued at bind.
- The receivers of `0x00B67B60`, `0x00B682A0` and the read at `0x00B91B33`,
  which would settle whether any of them is the instantiation queue.
- Whether an element that stops draining can leave its key in the set. The
  [admission gate](combat-result-element.md#admission) decides staging, and no
  path was found that stages without a later drain, but none was excluded.
- When `0x00774700` is entered with control `+0x5C` already set.
- Which of the other `+0x7D` writers can promote a control whose context is in
  state 1.
- The Lua value that `0x00748B30` pushes for the null control.

## Reproduction

```text
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0076FC60 --stop-address=0x0076FCE5 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0077C440 --stop-address=0x0077C48F ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0062F320 --stop-address=0x0062F389 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00578390 --stop-address=0x00578421 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x005785D0 --stop-address=0x00578670 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00578D5A --stop-address=0x00578E97 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x007680D0 --stop-address=0x00768181 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00D2FE00 --stop-address=0x00D2FFA7 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00D30160 --stop-address=0x00D304C9 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00D307D0 --stop-address=0x00D3098F ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0076C8D0 --stop-address=0x0076CA40 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00794480 --stop-address=0x0079459E ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00773270 --stop-address=0x00773340 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00D132B0 --stop-address=0x00D13307 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00B68140 --stop-address=0x00B68376 ffxivgame.exe
```

Read the vtable words at `0x01110334` and `0x011102EC`, the dword at
`0x0130C778`, the byte at `0x0130D426` and the literals at `0x00FA6D64`,
`0x00FA6D8C`, `0x00FDF4B8` and `0x010AE980`. For the caller sets, scan `.text`
for `E8` and `E9` operands that resolve to `0x0077C440`, `0x00CD80F0`,
`0x00582BC0`, `0x00583290`, `0x00581A60`, `0x007835A0`, `0x007680D0`,
`0x0076C8D0`, `0x00773A30`, `0x00773270` and `0x00758E40`.

# Receiver dispatch through LuaActorImpl and NullActorImpl

This page maps inbound receiver classes to dispatch slots on `LuaActorImpl` and
`NullActorImpl`, including the native extra-stat packet route and the
remaining per-opcode mapping boundary.

## TL;DR

**35 of 42 Receiver classes** dispatch via specific vtable slots on
`Component::Lua::GameEngine::{LuaActorImpl, NullActorImpl}` - two
parallel 90-slot vtables. The receiver itself has zero direct
CALL-rel32 callers; its `Receive` method is invoked from inside a
LuaActorImpl slot.

| Vtable | RVA | Slots | Class |
|---|---|---:|---|
| `LuaActorImpl` | `0xbdfb2c` | 90 | Production actor-impl (Lua-bound, used by all spawned actors) |
| `NullActorImpl` | `0xbe02ac` | 90 | Sentinel / no-op impl (used for unloaded actor slots) |

Both classes implement the same interface - slot N in LuaActorImpl
and slot N in NullActorImpl are paired (same Receiver dispatched in
both, but NullActorImpl's body usually no-ops).

## Why this matters

`docs/net/network-dispatch-paths.md` established that
"event-bound" opcodes (Kick, RunEventFunction, EndEvent,
SetEventStatus, etc.) flow through `Application::Lua::Script::
Client::Command::{Network,System}::*Receiver` classes - but did NOT
identify how the network layer reaches those Receivers. The bit
about "Lua engine wires them up at script-load time - that's what
creates the *appearance* of 'runtime registration' but it's actually
compile-time RTTI'd, just under a different namespace than the
network channel" was a hypothesis without a recovered binding.

The recovered binding is:

```
[wire opcode 0x012F arrives]
         down
[opcode dispatcher reads packet header, picks actor]
         down
[actor.lua_impl->vtable[56](payload)]    <- LuaActorImpl::slot56
         down
[stack-build / heap-allocate a KickClientOrderEventReceiver]
[invoke Receiver::Receive(payload) -> vtable slot 2]
[destruct Receiver]
```

The opcode -> slot mapping is **fixed at compile time** (encoded
into the LuaActorImpl vtable layout); only the actor target is
runtime-resolved.

## Two dispatch patterns

The wrapper body determines receiver allocation and application. Vtable
size alone does not select the dispatch pattern:

### Pattern A - stack temporary with direct application

LuaActorImpl::slotN body stack-builds the Receiver, invokes
`Receive`, then destructs it in-place:

```c++
void LuaActorImpl::slot48(SetEventStatusPacket* pkt) {
    char buf[?];
    /* unpack pkt fields */
    SetEventStatusReceiver::ctor(&buf, args);   // FUN_0089d770
    SetEventStatusReceiver::Receive(&buf);      // FUN_0089d860
    SetEventStatusReceiver::dtor(&buf);         // FUN_0089d800
}
```

This is visible by direct CALL rel32 from the LuaActorImpl slot to
the Receiver's `Receive` method.

### Pattern B - retained event receiver

For Receivers participating in the event lifecycle (Kick /
StartServerOrderEvent / EndClientOrderEvent / ChangeActorSubStatStatus), the LuaActorImpl slot
heap-allocates the Receiver and keeps it alive across multiple
packets. `Receive` itself is invoked through the Receiver's own
vtable (slot 2), so the slot has no direct CALL to `Receive` - only
to the Receiver's ctor. The slot mapping is recovered by tracing
**ctor write callsites** instead.

The [UserData receiver](../event/user-data-receiver.md) uses Pattern A
through its two-slot primary interface, despite its separate six-slot
secondary interface. [JobQuestCompleteTriple](../event/job-quest-triple-receiver.md)
has its own two-stage Pattern C path.

## Recovered slot map (LuaActorImpl)

`build/wire/ffxivgame.receiver_actorimpl_map.md` is the regenerable
authoritative version:

| Slot | Slot fn | Receiver | Pattern |
|---:|:---|:---|:---|
| 7   | `FUN_00759630` | ExecuteDebugCommandReceiver         | A |
| 19  | `FUN_00759720` | ExecutePushOnEnterTriggerBoxReceiver  | A |
| 20  | `FUN_007597a0` | ExecutePushOnLeaveTriggerBoxReceiver  | A |
| 21  | `FUN_00759820` | AttributeTypeEventEnterReceiver     | A |
| 22  | `FUN_007598a0` | AttributeTypeEventLeaveReceiver     | A |
| 48  | `FUN_00759d20` | SetEventStatusReceiver              | A |
| 56  | `FUN_0076c0d0` | **KickClientOrderEventReceiver**    | B |
| 57  | `FUN_0076c220` | **StartServerOrderEventFunctionReceiver** | B |
| 58  | `FUN_0076c3b0` | **EndClientOrderEventReceiver**     | B |
| 59  | `FUN_00759e50` | UserDataReceiver                    | A |
| 60  | `FUN_00759ed0` | SyncMemoryReceiver                  | A |
| 61  | `FUN_00759f50` | SetTargetTimeReceiver               | A |
| 62  | `FUN_0076c4d0` | SetDisplayNameReceiver              | A |
| 63  | `FUN_00759fd0` | SendLogReceiver                     | A |
| 64  | `FUN_0075a060` | ChangeSystemStatReceiver            | A |
| 65  | `FUN_0075a0e0` | AddictLoginTimeKindReceiver         | A |
| 66  | `FUN_0075a160` | HateStatusReceiver                  | A |
| 67  | `FUN_0075a200` | ChocoboReceiver                     | A |
| 68  | `FUN_0075a280` | ChocoboGradeReceiver                | A |
| 69  | `FUN_0075a300` | GoobbueReceiver                     | A |
| 70  | `FUN_0075a380` | VehicleGradeReceiver                | A |
| 71  | `FUN_0075a400` | GrandCompanyReceiver                | A |
| 74  | `FUN_0075a4b0` | AchievementPointReceiver            | A |
| 75  | `FUN_0075a530` | AchievementTitleReceiver            | A |
| 76  | `FUN_0075a5b0` | AchievementIdReceiver               | A |
| 77  | `FUN_0075a630` | AchievementAchievedCountReceiver    | A |
| 78  | `FUN_0076c690` | JobQuestCompleteTripleReceiver      | C |
| 79  | `FUN_0075a6b0` | JobChangeReceiver                   | A |
| 80  | `FUN_0075a730` | EntrustItemReceiver                 | A |
| 82  | `FUN_0075a7c0` | HamletSupplyRankingReceiver         | A |
| 83  | `FUN_0075a870` | HamletDefenseScoreReceiver          | A |
| 85  | `FUN_0075a920` | ChangeActorExtraStatReceiver        | A |
| 86  | `FUN_0075a9a0` | ChangeActorSubStatModeBorderReceiver | A |
| 88  | `FUN_0076c720` | ChangeActorSubStatStatusReceiver    | B |
| 89  | `FUN_0075aaa0` | ChangeShadowActorFlagReceiver       | A |

**Slot 56/57/58 - the SEQ_005 event lifecycle** - are particularly
critical: every active script event passes through these three
slots, in order. KickReceiver (slot 56) kicks the event off,
StartServerOrderEventFunctionReceiver (slot 57) advances it,
EndClientOrderEventReceiver (slot 58) closes it.

## Native extra-stat dispatch and mutable holder

The following trace uses retail 1.23b `ffxivgame.exe`, size `15996808`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs with image base `0x00400000`. Retained Ghidra listings
were checked against original PE bytes with pefile `2024.8.26` and
Capstone `5.0.7` in x86-32 mode, including the cited vtable and RTTI data.

The caller `0x004E20A0` obtains holder H through `0x00DAE520`.
With nonnull H, it supplies P=[H+`0x24`] and the key from H+`0x14` to `0x004DC690`
at `0x004E221D`. Keys satisfying `(K & 0x5FF80000)==0x5FF80000`
become `0x5FF80002-(K&1)`. The [wrapper source and frame](network-dispatch-paths.md#the-dispatch-wrapper---fun_00dae520)
qualifies its supplied record, direct publication and post-dispatch reload.
That proof does not equate its H' with this caller's H or establish the
native view's outer-wire relationship.

After its entry checks, the [receive dispatcher](receive-dispatch-ranges.md)
selects `0x004DCFFF` for opcode `0x0145`. Lookup through `0x004D9910`
uses its incoming key. For a nonnull result E, it calls E's slot 9 with
the native packet view P.
CharaElement table `0x00FA7C50` has `0x0058CCA0` at slot 9, with a
zero-offset complete-object locator. The Element constructor's
`0x004DA9A0` path inserts the pair `([E+0x88], E)` in the owning registry.
An equivalent key retains the existing entry. Registration precedes the
final CharaElement table store at `0x0058B53C`; these instructions do not
establish dispatch during construction. Using that E requires the lookup
to select its registered key and entry with that final table installed.

`0x0058CCA0` calls `0x004D8830` before reading the opcode word P+2.
For a zero AL result, `0x0145-0x0137` selects byte zero at `0x0058D8D2`
and target `0x0058CD21` through table `0x0058D8BC`. Nonzero AL branches
directly to that same target. The subsequent `0x0145-0x0135` calculation
selects byte six at `0x0058D9A4` and target `0x0058D4C0` through
cell `0x0058D948` in the dword table based at `0x0058D930`. The selected
byte belongs to the byte table based at `0x0058D994`.
The [snapshot input trace](status-snapshot-input.md#input-and-selected-route)
authenticates both table bases. Thus both AL results admit this opcode on the inspected
path; neither result proves successful script binding.

At `0x0058D4C0..0x0058D4C6`, `0x0058CCA0` passes its packet view plus
`0x10` to `0x00588E30`, retaining its Element receiver E in ECX.
`0x00588E36..0x00588E41` reads a dword from that argument, loads holder
L=[E+`0x80`] and calls `0x00575270` with the scalar. The complete thunk
loads D=[L] and tail-jumps through D's vtable `+0x154`, slot 85, preserving
the incoming stack argument. The holder and its implementation are separate
pointers. The thunk checks neither pointer for null.

The [holder construction and binding trace](../input/chara-selection-producers.md#selected-actor-implementation-handle-and-slot23)
owns the conditional NullActorImpl construction and replacement with
LuaActorImpl through the captured L. The current implementation determines
the slot-85 target:

| D table | Slot-85 cell | Target |
| --- | --- | --- |
| NullActorImpl `0x00FE02AC` | `0x00FE0400` | `0x0076D2B0` |
| LuaActorImpl `0x00FDFB2C` | `0x00FDFC80` | `0x0075A920` |

The inspected teardown `0x004DB6A0` cleans up through L, releases the
holder and clears E+`0x80` at `0x004DB71A`. The binding and reset writes
change [L] instead. Conditional reset `0x00574AB0` can clear [L] at
`0x00574B07` or install its factory result at `0x00574B4D`.
The argument-zero/current-Null arm of `0x00574970` returns without
replacement, so reset does not always discard the pending record.
These concrete paths do not establish every alias writer or the lifetime
of an object returned by a later lookup.

`0x0076D2B0` ignores a zero scalar. For nonzero input, its implementation
`+0x50` flag selects construction of `ChangeActorExtraStatReceiver` through
`0x0089C8E0` and queuing through `0x007945A0`, or a store into the pending
record's `+0x50` obtained through `0x0076A3F0`.
`0x0075A920` constructs that receiver on the stack and calls `0x0089C990`
with `(D+4, [D+8])`; it has no equivalent zero-input filter.
The receiver's ActorBase-to-CharaBase cast precedes `0x006FA980`, which
compares the supplied scalar with the record returned by `0x006EEC00`
at `+0x10`. A changed value is stored at `0x006FA9DA`; equality skips
the store and notifications. Later state-change notifications have
separate bit-change conditions.

The pending record and command queue have different handoffs. Binding
`0x00774AD0` moves the pending record from NullActorImpl `+0x48` into
initialization. On the inspected MyPlayer initialization branch,
`0x006F3420 -> 0x006F0220 -> 0x006EECD0` copies that record's `+0x50`
to current character state `+0x10` at `0x006EED0B`. This direct copy does
not call `0x006FA980`. Separately, `0x0076C8D0` drains the NullActorImpl
command queues through `0x00794480` before constructing LuaActorImpl at
`0x0076CA33`. A queued extra-stat receiver is therefore processed against
the supplied control object before that replacement is published, when
this binding path succeeds. Submission, deferred processing and a later
packet are separate events.

After the slot-85 call, `0x00588E46` rereads the packet dword. That second
load supplies E+`0x128` and property `0x41` through `0x004D7980`.
The publication therefore does not use a saved copy of the pre-call value.
The scalar's native packet-field provenance alone does not establish a
selected BgPlateActor render-mask invocation.

## Slot validation walkthrough - SetEventStatus

The simplest case to read top-to-bottom is slot 48
(`FUN_00759d20`, 180 bytes - `asm/ffxivgame/00359d20_FUN_00759d20.s`):

```
;; bytes 00359d50..00359d62: unpack packet header from arg
MOV ESI, [ESP+0x80]              ; pkt = arg
MOVZX EAX, byte [ESI+0]          ; first byte
LEA ECX, [ESP+0x13]
PUSH EAX; PUSH ECX
CALL 0x0078ddc0                  ; small string ctor

;; bytes 00359d67..00359d75: more arg packing
MOVZX EDX, byte [ESI+4]
PUSH EAX; PUSH EDX; PUSH addr
CALL 0x0078de00                  ; another string ctor

;; bytes 00359d7d..00359d86: --- CTOR ---------------------
PUSH EAX
ADD ESI, 0x5                     ; bump past packed header
PUSH ESI
LEA ECX, [ESP+0x1c]              ; ECX = &stack_receiver
CALL 0x0089d770                  ; SetEventStatusReceiver::ctor

;; bytes 00359d93..00359d9f: --- RECEIVE -----------------
MOV ECX, [EDI+0x8]               ; EDI=actor; ECX = actor field
PUSH ECX
ADD EDI, 0x4
PUSH EDI
LEA ECX, [ESP+0x18]              ; ECX = stack_receiver
CALL 0x0089d860                  ; SetEventStatusReceiver::Receive

;; bytes 00359dac..00359db0: --- DTOR --------------------
LEA ECX, [ESP+0x10]
CALL 0x0089d800                  ; SetEventStatusReceiver::dtor
```

Three sequential calls - ctor / Receive / dtor - confirm Pattern A.

## Why NullActorImpl maps the same slots

For the 5/6-slot Pattern-B receivers (Kick, JobQuestCompleteTriple,
UserData, ChangeActorSubStatStatus, etc.) the same slot index in
NullActorImpl ALSO writes the Receiver's vtable - i.e., NullActorImpl
allocates the receiver too. This makes sense if Pattern B's
"long-lived receiver" must be allocated even when the actor is the
Null impl (so the event lifecycle can complete cleanly).

For Pattern-A 2-slot receivers, NullActorImpl's slot N usually has no
receiver involvement - it just no-ops the packet.

## `Set*EventCondition` receiver family

| Receiver | Pattern |
|---|---|
| `SetCommandEventConditionReceiver` | Unknown |
| `SetEmoteEventConditionReceiver` | NullActorImpl slot 52 `0x00761E10` constructs it, see [emote condition wire](../event/npc-emote-condition-wire.md) |
| `SetNoticeEventConditionReceiver` | Unknown |
| `SetPushEventConditionWithCircleReceiver` | Unknown |
| `SetPushEventConditionWithFanReceiver` | Unknown |
| `SetPushEventConditionWithTriggerBoxReceiver` | Unknown |
| `SetTalkEventConditionReceiver` | NullActorImpl slot 50 `0x00761B90` constructs it, see [talk condition receiver](../event/talk-condition-receiver.md) |

All 7 are **event-condition configurators** - they set "when this
condition fires, kick this event". The receiver itself doesn't
deliver gameplay data; it stores a condition rule into some
per-event registry. For the receivers marked Unknown, the owner is likely
an event-handler instance (one per active event), not the actor's
LuaActorImpl.

This is consistent with the finding that
`SetNoticeEventConditionReceiver` has a fallback that writes into
`ActorBase[+0x118]` - the receiver is "owned" by the actor's
condition list, not by LuaActorImpl.

The owner class, probably under
`Application::Lua::Script::Client::Command::Network::Event::`,
remains unidentified.

## SEQ_005 dispatch path

Per the existing `docs/net/seq005-receiver-gates.md`, the SEQ_005
opening cinematic depends on a sequence of Kick / RunEventFunction /
EndEvent packets reaching their Receivers. The dispatch path is:

1. Network arrives with opcode 0x012F (Kick)
2. Opcode dispatcher routes to `actor.lua_impl->vtable[56]` (LuaActorImpl::slot56 = `FUN_0076c0d0`)
3. Slot 56 calls `KickClientOrderEventReceiver::ctor` (`FUN_0089f180`) - building the receiver in heap-allocated memory
4. The receiver is registered into the event registry
5. The receiver's vtable slot 2 (`KickClientOrderEventReceiver::Receive` = `FUN_0089e450`) is invoked when the kick payload is processed
6. The Receive body gates on `actor[+0x5c]` (the kick gate)

The **gate fault is in the Receiver**, not in the wire path. The dispatch layer
works; the actor-state flag layer is the remaining dependency.

## Remaining opcode-to-slot mapping

The native extra-stat route above reaches an actor-implementation virtual
slot through a C++ wrapper. Absence of direct references to a slot target
does not exclude such a virtual caller or identify a Lua closure.
The complete per-opcode mapping remains outside this bounded trace.
The [outer channel router](packet-dispatch-router.md) and
[opcode translation table](opcode-translation-table.md) describe separate
layers; their lookup and translation results do not by themselves identify
the implementation used by a particular actor packet.

## Regenerating

```sh
python3 tools/extract_receiver_actorimpl_map.py
```

Output:
- `build/wire/ffxivgame.receiver_actorimpl_map.json`
- `build/wire/ffxivgame.receiver_actorimpl_map.md`

Both gitignored under `build/`; the snapshot above is checked in via
this doc.

## Cross-references

- `docs/net/receiver-class-inventory.md` - the 43 Receivers and their
  vtable RVAs
- `docs/net/network-dispatch-paths.md` - the two-path
  dispatch model - Receiver class system vs DummyCallback /
  PacketProcessor
- `docs/script/lua-actor-impl.md` - 90-slot LuaActorImpl
  classification - small/medium/large bindings; this doc *names*
  what those slots do
- `docs/event/kick-order-event-receiver.md` - KickReceiver
  Receive body + `actor[+0x5c]` gate
- `docs/event/start-event-fn-receiver.md`
- `docs/event/end-order-event-receiver.md`
- `docs/event/status-condition-receivers.md`
  - SetEventStatusReceiver + SetNoticeEventConditionReceiver decomp
- `docs/event/actor-substat-receiver.md`
  - ChangeActorSubStatStatusReceiver, the 5-slot System namespace receiver
- `docs/resource/dynamic-cast-hierarchies.md` - RTTI
  recovery; the 43 receiver RTTI addresses come from this sweep
- `tools/extract_receiver_actorimpl_map.py` - the extractor
- `build/wire/ffxivgame.receiver_actorimpl_map.{json,md}` - raw
  regenerable output

## Native 0x0137 SyncMemory route

The [receive ranges](receive-dispatch-ranges.md) route native opcode
`0x0137` through `0x004DCFFF`, object lookup and virtual `+0x24`.
For a selected E with the CharaElement table described above, slot9 reaches
`0x0058CCA0`. Let M be its supplied native packet view. The inspected
opcode is `word[M+2]`; the application pointer below is M+0x10.
The previously described native-view boundary does not establish its
relationship to an outer wire header or an observed packet.

At `0x0058CCE5`, helper `0x004D8830` receives ECX=E. Nonzero returned AL
branches directly to `0x0058CD21`. Zero AL reads the opcode and, for
`0x0137`, selects that same target through the first table row below.
The common path selects `0x0058D675` through the second row, then calls
`0x004D8860(this=E, M)` at `0x0058D678`.

| Selected use | Index | Byte cell/value | Target cell/value |
| --- | --- | --- | --- |
| First selection | `0x137-0x137=0` | `0x0058D8C4 = 0` | `0x0058D8BC = 0x0058CD21` |
| Common selection | `0x137-0x135=2` | `0x0058D996 = 0x18` | `0x0058D990 = 0x0058D675` |
| Subdispatcher | `0x137-0xCC=0x6B` | `0x004D8C8F = 9` | `0x004D8BE4 = 0x004D89EF` |

The table bases/scales come from `0x0058CD63/0x0058CD6A`,
`0x0058D33E/0x0058D345` and `0x004D88D4/0x004D88DB`.
These opcode selectors do not test a property-id sentinel.

`0x004D8860` has a separate guard. If byte[E+0x92], preliminary
L=[E+0x80] and the AL result of `0x00574AA0(this=L)` are all nonzero,
the `0x0137!=0x00CC` comparison returns at `0x004D8BBC` before the
ordinary switch. Otherwise the selected switch reaches `0x004D89EF`,
which reloads L and returns if it is null. The two helper results are
independent opaque results here; neither is established as an actor-state
or binding test. The two slot 2 bodies behind that helper are recorded in
`xivl-client-structs:docs/client-architecture.md`, "The per-actor rebuild
transaction". The [holder finding](../input/chara-selection-producers.md#selected-actor-implementation-handle-and-slot23)
owns conditional construction/replacement of L's implementation.

The admitted arm loads C=`dword[E+0x88]`, forms P=M+0x10, reuses its
incoming packet-argument slot as a local C, and calls
`0x00575070(this=L, &local_C, P)` at `0x004D8A10`.
This wrapper captures D=[L] at `0x00575091`. At `0x00575093-0x0057509E`, it calls `0x00CC9320` with C as its stack
argument and ECX addressing its own first-argument stack slot. The returned EAX becomes the first slot-call
operand. P remains the second operand at `0x005750AB-0x005750BB`.
The helper's returned-address alias and any further role of C are not
established here. Its result is separate from the receiver's later Kp.

At `0x005750BB`, ECX is the captured D and the target is `[D]` virtual
`+0xF0`, slot60. The LuaActorImpl cell `0x00FDFC1C` contains
`0x00759ED0`. The paired NullActorImpl cell `0x00FE039C` selects
`0x00775BD0` for [post-lookup retention](#retention-after-actor-lookup).
With the Lua table installed,
the [SyncMemory wrapper contract](actor-work-completion-targets.md#syncmemory-wrapper-inputs)
therefore receives I=D and exactly P=M+0x10 as its second stack argument.
That wrapper does not read the separate first argument. The current table,
valid memory, expected argument cleanup, preserved registers and normal
helper returns remain conditions. No actual actor, registration, binding,
key value, lifetime, callback arrival or server policy is identified.

This implementation slot60 is separate from the ZoneProtoDown callback
interface's opcode `0x0137` slot56. The structural mapping is recorded in
`xivl-opcodes:data/zone_dispatch_map.json`, case 54. The known
ZoneProtoDownDummyCallback path does not identify D's table.

The retained export run identity was not established. Authenticated
coverage used the same pinned retail `ffxivgame.exe` above,
pefile `2024.8.26` raw-section mapping and Capstone `5.0.7` x86-32 decoding.
The exact code ranges were `[0x0058CCA0,0x0058CCF9)`,
`[0x0058CD21,0x0058CD33)`, `[0x0058CD55,0x0058CD71)`,
`[0x0058D330,0x0058D34C)`, `[0x0058D675,0x0058D6A3)`,
`[0x004D8860,0x004D888F)`, `[0x004D88BB,0x004D88E2)`,
`[0x004D89EF,0x004D8A1A)`, `[0x004D8BBB,0x004D8BC0)` and
`[0x00575070,0x005750E1)`: 456 instruction bytes, without gaps or
undecoded tails inside these selected ranges. The two roots remain partial.
The three selector pairs and two implementation cells cover 23 typed bytes.
To reproduce, authenticate the size/hash/image base above, compare retained
rows to original bytes at these exact ranges, independently decode each
range, and derive/read only the listed indexed cells from their operands.
Unselected callees, other root arms, unwind paths and implementation bodies
are outside the authenticated proof coverage.

### Registry and holder misses

STATIC. The predispatch call at `0x004DC715` enters `0x004CE190`.
Opcode `0x0137` is below the `0x01C3` table base, so the
unsigned range branch at `0x004CE1A1` returns at `0x004CE388`.
The selected middle-range path then reaches `0x004DCFFF`.

The call at `0x004DD005` passes the key to `0x004D9910`.
The lookup on dispatcher `+0x17804` returns zero for the end
iterator at `0x004D9941..0x004D994D`. A found node returns its
value at `+0x10` at `0x004D9963`. An absent entry or a zero
value takes `0x004DD00C -> 0x004DD3A9` and returns at
`0x004DD3CC`. This branch has no receiver call, alternate actor
lookup, or actor-level retention. The inspected caller at
`0x004E221D` does not test a miss result. Its `0x0137` path uses
the common packet-holder handoff at `0x004E2381 -> 0x004E5FF0`
and advances to the next record.

For a found CharaElement on the selected arm, a null holder
`L=[E+0x80]` returns at `0x004D89F7 -> 0x004D8BBB`.
A nonnull L whose implementation `D=[L]` is zero is a
separate state. The wrapper dereferences D at `0x005750AF`
after the key helper without a local null check. The static
route does not establish that this state occurred in a live dispatch.

On the checked kind-2 type-8 construction path, the base stores
the holder and key at `0x004DABB1` and `0x004DABCE`.
The call through `0x004DA9C9 -> 0x004DE940` can add the key
and Element to the same registry. New nodes link at
`0x004DE6AA/0x004DE6C1/0x004DE6CE`, before the final table store
at `0x0058B53C`. This order establishes the dataflow on that
constructor path. Dispatch during construction remains UNKNOWN.
The [override pointer](state-id-transition-helper.md#override-publication-and-lookup)
and the reporting pointer at dispatcher `+0x17834` are separate
from the registry used by the selected receive arm.

### Retention after actor lookup

STATIC. A valid NullActorImpl can queue a stream in its slot-60
body `0x00775BD0`. The arm at `0x00775C03..0x00775C26` checks
implementation `+0x51` or an admitted work-context result from
`0x00764480`. With the queue arm and successful allocation,
`0x0089F4C0` builds the receiver and `0x00775D99` appends it
to implementation `+0x20`. The alternate arm makes a
temporary copy and calls `0x00775A30` at `0x00775C56`.
The checked binding factory processes the retained queue at
`0x0076CA10` before constructing the Lua implementation
at `0x0076CA33`. The walker can stop at the limit in queue
`+0x14` at `0x00794545..0x00794555`. Command virtual `+4` at `0x0079451A`
selects `0x0089E550` for the retained receiver through
cell `0x01057480`.

The work-context gate at `0x00775A85..0x00775AA1` reaches
a different cache when the supplied binding key misses or
its context state `+0x24` is zero. The cache arm at
`0x00775AC5` uses manager `+0x0C`. A later admitted context
path through `0x00775890` can match its key, apply retained
entries at `0x007759F2`, and erase the entry at `0x00775A19`.
On this route, both retention paths follow successful
Element lookup and admitted implementation dispatch.
[Completion target and updater gates](actor-work-completion-targets.md).

The locators use LLVM objdump 21.0.0 and file-backed PE cell reads
on the identified executable. Live arrival order, receiver lifetime,
and the identity of a later matching key remain UNKNOWN.

## Native 0x0133 UserData route

The actor-dispatch interval `0x012E`..`0x013D` selects `0x004DCFFF`
for native opcode `0x0133`. With incoming dispatcher D and lookup key K,
`0x004D9910(D,K)` uses registry D+0x17804. Its load at `0x004D9963`
returns E=`[selected_node+0x10]`, not the address of that field. With
nonnull E, `0x004DD01A` calls virtual `+0x24`, passing native packet M
including its header.

Applying the CharaElement path requires that lookup select the same
registered entry described above and that E's final table remain installed.
Its original slot 9 cell `0x00FA7C74=0x0058CCA0` then selects the
following path, where the opcode word is `[M+2]`:

| Condition or selector | Exact result |
|---|---|
| `0x004D8830(E)` returns zero AL at `0x0058CCE5` | The low selector computes `0x133-0xF=0x124`, exceeding `0xD4`; `0x0058CD03` branches to `0x0058D67D` before table access. |
| The same helper returns nonzero AL | The common low selector computes `0x124`, exceeding `0xD6`; `0x0058CD41` branches to default `0x0058D675`, which calls `0x004D8860(E,M)` at `0x0058D678`. |
| Subdispatcher admits its ordinary switch | `0x133-0xCC=0x67` is within its `0xDC` bound. Byte cell `0x004D8C8B=7` selects dword cell `0x004D8BDC=0x004D89B7`. |

Neither low selector supplies a table cell for this opcode; their rejected
index must not be used as a selector. The helper's AL is an opaque result,
without an established actor-state or script-binding meaning.

The subdispatcher guard described for `0x0137` also applies here. If
byte[E+0x92], preliminary L0=`[E+0x80]` and the result of
`0x00574AA0(L0)` are all nonzero, the `0x0133!=0x00CC` branch at
`0x004D8889` targets epilogue `0x004D8BBC` and returns before the switch.
Reaching the ordinary selector instead requires an earlier zero-test branch
to `0x004D88BB`; its packet load is at distinct address `0x004D88BC`.
These addresses must not be conflated.

The selected arm `0x004D89B7` reloads L=`[E+0x80]` and exits if null
at `0x004D89BF`. Otherwise `0x004D89C5` forms M+0x10 and
`0x004D89C9` calls `0x00575060(this=L, M+0x10)`. The published
[UserData contract](../event/user-data-receiver.md) owns the downstream
thunk and receiver behavior. That thunk loads I=`[L]` and invokes I's
virtual +0xEC, slot 59. With valid I and its actual LuaActorImpl table
`0x00FDFB2C`, original cell `0x00FDFC18=0x00759E50` joins the
UserDataReceiver construction from `(M+0x10,0xC0)` and its conditional
`_onReceiveDataPacket` request. Nonnull L alone does not prove that table.
The expected registers, stack/control and pointers must survive the opaque
calls; no runtime registration, binding, completion or lifetime was observed.

This establishes a conditional actor/UserData route. Identifying it with
the [Group processor](../event/group-shared-work-system.md#retail-derived-queue-record-and-callback-observations)
still needs an actual owner, argument or field handoff to C, P, its temporary
processor or a concrete request. Neither callback-interface slot 52 nor
neighboring handlers provides that identity. No global absence of another
Group handoff is claimed.

Source: the same retail PE identity above, pefile 2024.8.26 raw-section
mapping and Capstone 5.0.7 x86-32 decoding. Selected partial-root ranges
were checked for complete instruction decoding, exact branches, bounded
indices and original table cells. The newly selected arm is
`[0x004D89B7,0x004D89D3)`; the lookup return load is at `0x004D9963`.
The downstream UserData bodies were reused from their canonical finding.
No unselected root arms, callee preservation or exception paths were closed.

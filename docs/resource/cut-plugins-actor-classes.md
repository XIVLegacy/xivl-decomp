# Cut::Plugins schedule actor classes and model lifetime clips

A schedule actor is the object a scheduler builds for one `@CACT` record. This
page gives the `IScheduleActor` slot table, the registered class keys and
their factories, the two ways a schedule actor reaches a game object (an owned
model, or a proxy bound through `IInquiryGameActor`), the `CreateModelClip`,
`DeleteModelClip` and `UnloadClip` begin methods, and what the scheduler does
to actors when it stops or is destroyed. Everything here is client-local. No
packet field is read on these paths.

## Evidence

Source: retail FFXIV 1.23b `ffxivgame.exe`, build `2012.09.19.0001`, PE32
x86, image base `0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All addresses are VAs. Instructions come from `llvm-objdump` 21.0.0 in Intel
syntax over the file. Vtable cells, strings, constants and immediate-reference
scans come from Python 3.10 standard-library reads of the file-backed PE
sections. Direct-call scans decode every `E8` and `E9` rel32 in `.text`.
`ghidra` CLI 0.2.2 `x-ref to` on the analyzed image confirmed the three
no-reference results named below. zword pseudocode of `0x00A1DE10` and
`0x00A1EAC0` was a lead only and each cited step was read in the disassembly.
Class names come from the [RTTI catalog](../../config/ffxivgame.rtti.json).
No target execution was used.

STATIC marks a claim read from instructions or cells at the cited address.
INFERRED marks an interpretation that joins STATIC facts. UNPROVED marks a
claim the inspected output does not settle.

`AD` is the serialized actor record of the
[SCB layout](cut-scheduler-clip-layout.md#resource-header-and-directory), `D`
the serialized clip record, `S` the scheduler, and `H` the scheduler's
`ResourceReference` (vtable `0x01098604`) that the
[actor-factory construction](scb-clip-factory-composition.md#actor-factory-construction)
publishes at `S+0x74`.

## Verdict

| Claim | Tier | Locator |
| --- | --- | --- |
| Every actor class below shares one 24-slot table shape. Slots 3, 4 and 8 to 13 read fixed `AD` fields, slots 5 and 6 edit a listener vector, slot 23 returns the bound object | STATIC | `0x01097DC4`, `0x00A20A20..0x00A20A96`, `0x00A20BD0`, `0x00A20B00` |
| Slot 1 creates and slot 2 deletes the actor's owned object. Only the ModelActor family overrides them with work | STATIC | `0x00DFA870`, `0x00DFA960`, callers `0x00A07C40`, `0x00A07C90` |
| Slots 14 to 21 are a transform get and set surface | INFERRED | base bodies `0x00776340`, `0x00622ED0`, `0x00622F10` |
| The actor class is chosen by the `@CATT` name of `u8(AD+2)`, matched against registered keys. `MotionActor` is registered under the key `MotionCommand` | STATIC for the registered pairs. The selection step is the linked SCB contract | `0x00A4C2C5..0x00A4C34A`, key `0x0109B838` |
| `ModelActor` has no key of its own. `CharacterActor` and `MapActor` are the registered classes that run its code | STATIC | constructor callers of `0x00DFA810` |
| A ModelActor resolves its resource from `s32(AD+0x20)` through `H` slot 0 and asks the world object's factory for a model named `AD+4` | STATIC | `0x00DFA883..0x00DFA94F` |
| Delete does not clear the resource field, so a second create on the same ModelActor returns false without building a model | STATIC | `0x00DFA87A..0x00DFA881`, `0x00DFAA53..0x00DFAA5D` |
| `CreateModelClip` and `DeleteModelClip` begin methods call character listener slots 5 and 6 with the clip and the actor of ordinal `u8(D+3)` | STATIC | `0x00DEA100`, `0x00DEA1A0` |
| `UnloadClip` begin calls slot 4 or 5 of the listener returned by holder slot 10. `CutPackListener` slots 4 and 5 forward a pack name to slot 1 of the pack-resource interface given to `CutScenePlayer::Initialize` | STATIC for both bodies, INFERRED that the holder slot 10 listener is the `CutPackListener` | `0x00DE8240`, `0x00A07650`, `0x00A075F0`, `0x00A01B4B` |
| `CRaptureInquiryGameActor` slot 0 returns a Scene actor for a proxy, by actor ID for `caster` and `target` proxies with a valid ID, otherwise by constructed binding name | STATIC | `0x006303D0..0x00630463` |
| The engine bind begin and the forced-end pass both call that slot through `u32(u32(H+4)+0x10)` | STATIC | `0x00A1BC00`, `0x00A1DE10`, writer `0x00A01780` |
| `0x00A1EAC0` unbinds only the proxies on the `S+0x1B8` list. The Scheduler destructor releases the container at `S+0x70`, whose slot 0 runs slot 0 of every actor in index order | STATIC | `0x00A1EAC0`, `0x00A1F234..0x00A1F247`, `0x00A21E70` |
| The stub `InquiryPackResource` is the pack-resource object the scene thread passes in | UNPROVED | constructor `0x00630470` has no reference |
| `CreateModelClip`, `DeleteModelClip` and `UnloadClip` are absent from the `client/cut` scheduler corpus | STATIC for the census file | [clip class census](cut-scheduler-clip-class-census.md) |

## Base object and slot table

Base constructor `0x00A20B80` takes `(AD, H, keyEntry)` and returns with
`RET 0xC`. It installs `ActorBase` table `0x01097DC4` and stores:

| Offset | Value | Store |
| --- | --- | --- |
| `+0x04` | `AD` | `0x00A20BA0` |
| `+0x08` | second argument | `0x00A20BAB` |
| `+0x10`, `+0x14`, `+0x18` | zero. Begin, end and capacity of a pointer vector whose header starts at `+0x0C` | `0x00A20BAE..0x00A20BB4` |
| `+0x20` | third argument, the class key entry | `0x00A20BBB` |

The second argument is `H` on the SCB path, because the
[actor loop](scb-clip-factory-composition.md#actor-and-track-preparation)
passes its factory argument through, and that argument is `u32(S+0x74)`
(INFERRED from that page's handoff, not re-traced here).

`IScheduleActor` table `0x01097D5C` holds its destructor `0x00A20A10` at
slot 0 and the pure-call stub `0x009D364D` in slots 1 to 23. The concrete
slot bodies are those of `ActorBase` table `0x01097DC4`. Each class below
inherits them unless a row says otherwise.

| Slot | Offset | Base body | Observation | Role |
| ---: | --- | --- | --- | --- |
| 0 | `+0x00` | per class | Runs the destructor chain and returns `this` with `RET 4`. The derived bodies ignore the flag argument and free nothing | destructor (STATIC) |
| 1 | `+0x04` | `0x00B73290` | Returns 1 | create owned object (STATIC from the ModelActor override and its caller) |
| 2 | `+0x08` | `0x00B73290` | Returns 1 | delete owned object (STATIC, same basis) |
| 3 | `+0x0C` | `0x00A20A20` | Returns `AD+4` | authored name |
| 4 | `+0x10` | `0x00A20A30` | Returns `u8(AD+2)` | class ordinal |
| 5 | `+0x14` | `0x00A20BD0` | Appends its pointer argument to the `+0x0C` vector unless an equal element exists | add event listener |
| 6 | `+0x18` | `0x00A20B00` | Removes the first equal element from that vector | remove event listener |
| 7 | `+0x1C` | `0x00622EC0` | Returns whether slot 23 is nonnull | has bound object |
| 8 | `+0x20` | `0x00A20A40` | Returns the inverse of bit 0 of `u8(AD+0x14)` | UNPROVED meaning |
| 9 | `+0x24` | `0x00A20A50` | Returns bit 1 of `u8(AD+0x14)` | UNPROVED meaning |
| 10 | `+0x28` | `0x00A20A60` | Returns `u8(AD+0x15)` | UNPROVED meaning |
| 11 | `+0x2C` | `0x00A20A70` | Returns `u16(AD+0x16)` | UNPROVED meaning |
| 12 | `+0x30` | `0x00A20A80` | Returns `u8(AD+3)` | UNPROVED meaning |
| 13 | `+0x34` | `0x00A20A90` | Returns `u32(AD+0x18)` | UNPROVED meaning |
| 14, 15, 17, 19, 21 | `+0x38`, `+0x3C`, `+0x44`, `+0x4C`, `+0x54` | `0x00776340` | `RET 4` with no effect | setters (INFERRED) |
| 16, 18 | `+0x40`, `+0x48` | `0x00622ED0` | Writes four zero floats through the pointer argument | getters (INFERRED) |
| 20 | `+0x50` | `0x00622F10` | Writes four copies of the float at `0x00F54F70`, value `0x3F800000`, through the pointer argument | getter (INFERRED) |
| 22 | `+0x58` | `0x00B73290` | Returns 1 | UNPROVED meaning |
| 23 | `+0x5C` | `0x00AB7340` | Returns zero | bound object |

The only call through the listener vector found in the classes of this page
is the delete notification at `0x00DFAA17..0x00DFAA1F`, which calls slot 1 of
each element with the actor. INFERRED from that one-argument slot 1 call and
the RTTI name: the elements are `IScheduleActorEventListener` pointers (table
`0x01139BAC`, slot 0 destructor `0x00DF7C10`, slot 1 pure).

Only the Lay scheduler actor tables override slots 14 to 22 (for example
`LaySchedulerUnitMemberActor` table `0x0109F674`, cells `0x00A786A0` to
`0x00A78830`). Those bodies were not read. The transform reading of slots 14
to 21 rests on the four-float output shape and the all-ones default of slot
20 and stays INFERRED.

Base destructor `0x00A20AA0` reinstalls `0x01097DC4`, frees the listener
vector storage through `0x0040DF70`, zeroes the three vector words and
installs `0x01097D5C`.

## Class keys and factories

The record field that selects the class is `u8(AD+2)`, an index into the
`@CATT` name table, as the
[SCB layout](cut-scheduler-clip-layout.md#resource-header-and-directory)
records. The name is looked up in the actor registry. `SchedulerManager`
slot 3, `0x00A4C2A0`, inserts these pairs through `0x00A1FAC0` on the
registry returned by `0x00A01530` (`CutScenePlayer+0x68`):

| Key | Key VA | Factory | Object bytes | Constructor | Final vtable | RTTI class |
| --- | --- | --- | ---: | --- | --- | --- |
| `CharacterActor` | `0x0109B860` | `0x00A4D550` | `0x70` | `0x00DE7280` | `0x01133A0C` | Plugins CharacterActor |
| `MapActor` | `0x0109B854` | `0x00A4D5D0` | `0x70` | `0x00DE72E0` | `0x01133A74` | Plugins MapActor |
| `SoundActor` | `0x0109B848` | `0x00A4D650` | `0x60` | `0x00DE7360` | `0x01133B44` | Plugins SoundActor |
| `MotionCommand` | `0x0109B838` | `0x00A4D6D0` | `0x70` | `0x00A174D0` | `0x01096CEC` | Plugins MotionActor |
| `LayerActor` | `0x0109B82C` | `0x00A4D750` | `0x70` | `0x00A173E0` | `0x01096C1C` | Plugins LayerActor |
| `ActionActor` | `0x0109B820` | `0x00A4D7D0` | `0x70` | `0x00A1A8D0` | `0x0109771C` | Plugins ActionActor |
| `ScheduleActor` | `0x01094254` | `0x00A4D850` | `0xA0` | `0x00DE7410` | `0x01133C14` | Plugins ScheduleActor |
| `LayoutActor` | `0x0109B814` | `0x00A4D8D0` | `0x60` | `0x00DE7AB0` | `0x01133D74` | Plugins LayoutActor |

The registry itself is the object RTTI names `Scheduler::ActorFactory`
(table `0x01097AF8`, one slot, destructor `0x00A1FEF0`). Its constructor
caller at `0x00A1DA4D` then registers `CommonActor` (key pointer cell
`0x012ECFE0`, factory `0x00A1F660`, `0x60` bytes, constructor `0x00A28EB0`)
and `ProxyActor` (cell `0x012ECFE4`, factory `0x00A1F6E0`, `0xF0` bytes,
constructor `0x00A206D0`) at `0x00A1DA6F..0x00A1DA91`. The scene thread later
replaces the `ProxyActor` entry, as the
[ProxyActor name page](cut-proxy-actor-names.md#selected-record-and-interfaces)
records. `0x00A4CDB0` registers the `MotionCommand`, `LayerActor` and
`ActionActor` factories a second time on the registry returned by
`0x00A65570` (`0x00A4CDC9..0x00A4CE06`). The owner of that second registry
was not traced.

Each factory has the shape of `0x00A4D5D0`. A nonnull fifth argument
receives the object size and the factory returns zero. Otherwise it advances
the arena cursor `u32(arena+8)` by the size and constructs in place with
`(AD, H, keyEntry)`. No factory of this group reads `AD` to choose between
classes.

`ModelActor` (table `0x0113A644`) has two constructors. `0x00DFA810` is
called only from the CharacterActor and MapActor constructors
(`0x00DE7294`, `0x00DE72F4`). `0x00DFA840`, which presets `+0x60` from its
third argument and passes a zero key entry, has no direct caller and no
reference (`ghidra x-ref to 0x00DFA840` returned an empty list). CharacterActor
and MapActor differ from ModelActor and from each other only in slot 0.

### Container factories

`ActorContainerFactory` (table `0x010989A0`, one slot, destructor
`0x00A29A30`) and its build method `0x00A298D0` are covered by the
[actor preparation contract](scb-clip-factory-composition.md#actor-and-track-preparation).

`AccMccActorContainerFactory` (table `0x01097784`, one slot, destructor
`0x00A1ABE0`) has the same two retained words. Constructor `0x00A1A960`
stores its first argument at `+4` and its second at `+8`. Build method
`0x00A1A990` takes `(chunk, factory, arena)`. It differs from `0x00A298D0`
in how it finds the records: it wraps the chunk in a local iterator
(`0x00A27350` with flag 1), takes the count from `0x00A273B0` and the first
record from `0x00A27390`. The per-record step is the same: key entry
`u32(this+8) + 8*u8(record+2)`, registry `u32(this+4)`, lookup and
construction through `0x00A1F9C0`, unconditional append through
`0x00A21D10`, advance by `s16(record+0)` (`0x00A1AA20..0x00A1AA4E`). Its
constructor callers are `0x00A19088`, `0x00A19C70`, `0x00A19DC0`,
`0x00A1A7C8`, `0x00A1AD70` and `0x00A1AEC0`. The iterator layout and the
reason for a separate class were not traced.

## Per-class state

| Class | Extra fields set by the constructor | Slot overrides |
| --- | --- | --- |
| VirtualActor | `+0x60` = constructor argument (`0x00A29D00`) or zero (`0x00A29D30`) | 23: `0x0061FF30` returns `u32(+0x60)` |
| ModelActor, CharacterActor, MapActor | `+0x60` = 0 (model), `+0x64` = 0 (resource) | 1: `0x00DFA870`, 2: `0x00DFA960`, 23: `0x0061FF30` |
| SoundActor | none | 1: `0x00DE7340` and 2: `0x00DE7350`, both return 1 |
| MotionActor | `+0x60` = 0, `u8(+0x64)` = 0 | 23: `0x00A174B0` |
| LayerActor | `u8(+0x60)` = `0xFF`, `u8(+0x6C)` = 1 | none |
| ActionActor | `+0x60` = 0 | 23: `0x00A1A8A0`, 24: `0x00A1A8C0` |

VirtualActor passes three zero arguments to the base constructor, so it has
no `AD`. Its slots 3, 4 and 8 to 13 would read through a null record pointer.
No call of those slots on a VirtualActor was looked for. Constructor
`0x00A29D30` has three callers: `0x00A2073C` inside the engine ProxyActor
constructor, which embeds a VirtualActor at `ProxyActor+0x70`, and
`0x00A66C48` and `0x00A675B8`, of which the
[crafting presentation page](../actor/crafting-presentation.md) describes one
owner. Constructor `0x00A29D00` has no direct caller.

MotionActor slot 23 and ActionActor slot 23 forward to slot 23 of the
schedule actor at `+0x60` and return zero when that field is zero.
ActionActor slot 24 returns the `+0x60` pointer itself. The setters are
`0x00A174A0` (MotionActor, callers `0x00A710C1`, `0x00DE8EF1`) and
`0x00A1A890` (ActionActor, callers `0x00A17AE4`, `0x00A7187E`). At
`0x00DE8EE1..0x00DE8EF1` and `0x00A17AD3..0x00A17AE4` the receiver is the
index-0 actor of a scheduler the enclosing method holds (`0x00A1B730` with
index 0) and the argument is a pointer that method already holds.
INFERRED: a MotionCommand or ActionActor is actor 0 of a nested motion or
action scheduler, and `+0x60` links it to the parent scheduler's actor so
that the nested clips reach the parent's bound object. The
[nested scheduler handoff](scb-clip-factory-composition.md) owns the
construction of that child.

`0x00A173D0` writes the LayerActor byte at `+0x6C` (callers `0x0082F8F9`,
`0x00A188CD`, `0x00DE96F9`). The meaning of the two LayerActor bytes was not
traced.

## Model create and delete

### Create, slot 1 `0x00DFA870`

1. A nonzero `+0x64` returns 0 at once (`0x00DFA87A..0x00DFA881`,
   exit `0x00DFA8E9`).
2. `s32(AD+0x20)` below zero leaves the resource null. Otherwise the actor
   calls slot 0 of `H` with `(0, index)` (`0x00DFA883..0x00DFA894`) and
   stores the result at `+0x64`.
3. A null resource formats the message at `0x0113A6A4` with the actor name
   and passes it with level 3 to the function pointer at `0x012651B4`, then
   returns 0. The message is Shift-JIS and says the model resource was not
   found, followed by `actor=%s`.
4. A nonnull resource has the counter at `resource+4` incremented by
   `0x00A3E670`.
5. With a model already at `+0x60`, the actor calls its own slot 2 first
   (`0x00DFA8FC..0x00DFA912`).
6. It takes `W = u32(u32(H+4)+4)`, calls `W` slot 1, and on the returned
   object `G` calls slot 1 with `(AD+4, 0)`. The result is stored at `+0x60`
   (`0x00DFA900..0x00DFA933`).
7. It calls model virtual `+0x3C` with `(resource, 0, 0, 0)` and model
   virtual `+0xA8` with 0, then returns 1 (`0x00DFA92C..0x00DFA953`).

`H` slot 0, `0x00A274F0`, takes `(provider, index)`. It gets a name from its
own slot 2 for the index, reads a type word from the table at
`u32(u32(u32(H+0x10)+4)+4)` when the index is below the `u16` count at
`+0x0C` of the first word of that descriptor, and calls its own slot 1.
Slot 1, `0x00A27490`, asks the supplied provider through provider slot 4 and,
when that is null or returns zero, asks the retained provider at `H+0x0C`
the same way. The model path passes a null provider. An index at or above
the count leaves a null entry pointer that `0x00A27531` dereferences.

`u32(H+4)` is the `SchedulerParameter` block (table `0x01093EF8`) built in
`CutScenePlayer::Initialize`, `0x00A01A50`. That method names its two
arguments in its assertion strings `pWorld != 0` (`0x01093F40`) and
`pPackResource != 0` (`0x01093F2C`), with function name string `0x01093F68`.
It stores them at `0x00A01B3F..0x00A01B4E`:

| Offset | Value |
| --- | --- |
| `+0x04` | `pWorld` |
| `+0x08` | result of `pWorld` slot 2 |
| `+0x0C` | `pPackResource` |
| `+0x10` | zero, later the `IInquiryGameActor` |

So `W` is `pWorld`. Its caller `0x00A492FA` supplies slot 6 of the calling
scene object as `pWorld`. The class of `W`, of the factory `G` and of the
model object, and the meaning of model virtuals `+0x3C` and `+0xA8`, belong
to the scene-object owner and are not established here.

### Delete, slot 2 `0x00DFA960`

1. A zero `+0x64` formats the message at `0x0113A6D8` with the actor name,
   logs it with level 2 and returns 0. The message is Shift-JIS and says
   delete was called for a model that was not created.
2. Otherwise it calls slot 1 of every listener in the `+0x0C` vector with
   the actor (`0x00DFA9C5..0x00DFAA2E`).
3. With a nonnull `H` it calls `G` slot 2 with `u32(+0x60)`, where `G` is
   obtained as in create (`0x00DFAA30..0x00DFAA51`).
4. It stores zero at `+0x60` and calls `0x00A3E680` on `u32(+0x64)`, which
   decrements the counter at `resource+4` (`0x00DFAA53..0x00DFAA5D`).
5. It returns 1.

No instruction of this method writes `+0x64`. Consequences read directly
from the two bodies:

- After one delete, create returns 0 at step 1 and builds nothing.
- A second delete passes step 1, notifies the listeners again, calls `G`
  slot 2 with a null model and decrements the resource counter again.

ModelActor destructor `0x00DFAA70` calls `0x00DFA960` directly at
`0x00DFAA9B` before the base destructor. So the destruction of a
CharacterActor or MapActor that was never created logs the level 2 message,
and the destruction of one that a DeleteModelClip already deleted takes the
second-delete path above. Whether `G` slot 2 and the counter tolerate that
was not traced.

## CreateModelClip, DeleteModelClip and UnloadClip

`SchedulerManager` slot 3 registers the three clip keys in the clip registry
(`0x00A4C54D..0x00A4C57E`, `0x00A4C466..0x00A4C476`, through `0x0063F710`):

| Key | Key VA | Factory | Object bytes | Constructor | Primary vtable | Slot 0 | Slot 1 | Slot 29 |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- |
| `CreateModelClip` | `0x0109B738` | `0x00A4DF00` | `0x38` | `0x00DEA150` | `0x01134DF4` | `0x00DED910` | `0x00DEA100` | `0x00821050`, `D+0x10` |
| `DeleteModelClip` | `0x0109B728` | `0x00A4DF70` | `0x38` | `0x00DEA1F0` | `0x01134EAC` | `0x00DED910` | `0x00DEA1A0` | `0x00821050`, `D+0x10` |
| `UnloadClip` | `0x0109B790` | `0x00A4DBF0` | `0x38` | `0x00DE81F0` | `0x01134474` | `0x00DE83D0` | `0x00DE8240` | `0x00DF0C80`, `D+0x34` |

Every other cell of the three tables equals the base clip cell. Slot 2 is the
base update `0x00A20F90`, and the slot roles are those of the
[clip payloads page](cut-scheduler-clip-payloads.md#objects-and-entry-points).
Create and Delete have no class fields. `UnloadClip` reads `u16(D+0x10)`,
`u8(D+0x12)`, and the addresses `D+0x14` and `D+0x24`.

The [clip class census](cut-scheduler-clip-class-census.md) of the 689
`client/cut` schedulers has no row for any of the three keys. No authored
record of them was examined.

### Create and delete begin

`0x00DEA100` runs the base begin `0x00A20F30`, takes the listener holder at
clip `+0x24`, and calls holder slot 9 for the character listener. With a
nonnull listener it resolves the actor of ordinal `u8(D+3)` through
`0x00A1FFA0` and calls listener slot 5 with `(clip, actor)`
(`0x00DEA10F..0x00DEA138`). `0x00DEA1A0` is the same with listener slot 6.
Neither tests the actor for null or for a class. The
[holder and its fallback](showhide-clip-dispatch.md#concrete-provider-and-fallback-listener)
are documented there.

| Listener table | Slot 5 | Slot 6 |
| --- | --- | --- |
| `CutCharacterListener` `0x01094F44` | `0x00A07C40` | `0x00A07C90` |
| `RaptureCutCharacterListener` `0x00FBE8BC` | `0x00A07C40` | `0x00A07C90` |
| `LayCutCharacterListener` `0x0109E774` | `0x00712B40`, `RET 8` only | `0x00712B40` |

`0x00A07C40` calls actor slot 1. Then, when actor slot 23 is nonnull, it
calls virtual `+0x134` of that object and, on the result, virtual `+0x34`
with `u32(listener+4)` (`0x00A07C51..0x00A07C7E`). `0x00A07C90` calls actor
slot 2 and nothing else. So with the Lay listener a create or delete clip
does nothing after the base begin, and with the other two listeners it runs
actor slot 1 or slot 2, which on a CharacterActor or MapActor is the create
or delete above, plus the one call into the bound object after a create. The two model virtuals are
outside this page.

### Unload begin

`0x00DE8240` runs the base begin, calls holder slot 10 (`+0x28`) and returns
when that listener is null. On the Cut holder interface table `0x00FBEAAC`
slot 10 is `0x00BBEC30`, which returns `u32(interface+0x30)`. It
resolves the actor of ordinal `u8(D+3)`, then:

- With bit 0 of `u8(D+0x12)` set it calls listener slot 4 with
  `(clip, actor, H, D+0x14, D+0x24, r)` (`0x00DE829B..0x00DE82D1`). `H` is
  `u32(u32(context+0x0C)+0x74)` from `0x00A20040`, and `r` is the result of
  `H` slot 8, `0x007143E0`, which returns `u32(H+8)`.
- Otherwise it resolves `u16(D+0x10)` to a name through `0x00A27800` on `H`.
  A failed lookup formats the message at `0x0113451C` (`[ERROR][LoadClip]`
  followed by Shift-JIS text for an invalid PackID and `(=%d)`) and logs it
  with level 2. A successful lookup calls listener slot 5 with
  `(clip, actor, H, name, r)` (`0x00DE82EA..0x00DE839C`).

The argument shapes match `CutPackListener` table `0x00FBE854`: slot 4
`0x00A07650` returns with `RET 0x18` and slot 5 `0x00A075F0` with
`RET 0x14`. Both take `u32(u32(H+4)+0x0C)`, the `pPackResource` of the block
above, and call its slot 1 with a name pointer and their last argument.
Slot 4 passes `D+0x24` as the name and does not read `D+0x14`. INFERRED:
holder slot 10 returns the pack listener. The interface sits at holder object
`+8`, so the field is object `+0x38`. `0x00635841..0x00635847` fills it from
`u32(u32(manager+0x10)+0x30)`, and the object stored there was not traced.

### Pack-resource inquiry

`IInquiryPackResource` (table `0x00FBB238`, RTTI namespace
`SQEX::CDev::Engine::Common::ISceneObject`) has three pure slots and a
destructor. `Application::Scene::Cut::InquiryPackResource` (table
`0x00FBB24C`) fills them with stubs:

| Slot | Body | Observation |
| ---: | --- | --- |
| 0 | `0x00630350` | Returns 0, `RET 8` |
| 1 | `0x00630360` | `RET 8` only |
| 2 | `0x00630370` | Returns 1, `RET 8` |
| 3 | `0x00630560` | Deleting destructor |

The three `CutPackListener` slot pairs call slots 0, 1 and 2 of the
pack-resource object with two arguments, which fits this interface. With
this stub class installed, an unload would do nothing. Its constructor
`0x00630470` (stores its argument at `+4`) has no direct caller and
no reference (`ghidra x-ref to 0x00630470` returned an empty list).
`pPackResource` reaches `CutScenePlayer::Initialize` from the argument of
`SceneThreadImpl` slot 18, `0x004E95F0` (table `0x00F931D4`, cell
`0x00F9321C`), through `0x00A49290`. The caller of that slot was not found,
so which class the client installs stays UNPROVED.

## Binding a proxy to a game actor

`IProxyActor` is the six-slot interface at `ProxyActor+0x60`. The engine
table is `0x01097C64` and the RaptureProxyActor table `0x00FB94C4`. All
bodies read `AD` through `this-0x5C`, with `f = u8(AD+0x20)`:

| Slot | Body | Result |
| ---: | --- | --- |
| 0 | `0x00A209D0` (engine), `0x00622EF0` (Rapture) | destructor thunk |
| 1 | `0x00A20820` | bit 1 of `f` |
| 2 | `0x00A20830` | inverse of bit 1 of `f` |
| 3 | `0x00A20840` (engine) | `AD+0x24` when bit 1 of `f` is set, else null. Rapture replaces it with the [constructed binding name](cut-proxy-actor-names.md#decimal-formatter-and-retained-string) |
| 4 | `0x00A20860` | `u32(AD+0x24)` when bit 1 is clear, else `0xFFFFFFFF` |
| 5 | `0x00A208A0` | query pointer: null when bit 2 is clear, `AD+0x24` when bit 0 is clear, `AD+0x64` when bits 0 and 1 are set, else `AD+0x2C` |

`IProxyActor` table `0x01097B6C` itself holds destructor `0x00A20590` and
five pure slots.

### The inquiry object

`IInquiryGameActor` (table `0x00FBB260`) has one pure slot and destructor
`0x00630540`. `CRaptureInquiryGameActor` (table `0x00FBB26C`, eight bytes,
constructor `0x006304D0`) stores an owner pointer at `+4`. `SceneThreadImpl`
slot 18 builds it with `u32(thread+0x428)` as owner at `0x004E9671..0x004E967A`,
keeps it at `thread+0x434`, and hands it to `0x00A01780`, which stores it at
`CutScenePlayer+0x7C` and at `+0x10` of the `SchedulerParameter` block.

Slot 0, `0x006303D0`, takes one `IProxyActor` pointer `J` and returns a Scene
actor pointer or zero:

1. `K = 0x0060B360(owner)` and `Q = J` slot 5.
2. It compares the dynamic type of `J` with the RaptureProxyActor type
   descriptor `0x012B7F48` (`0x006303EB..0x00630403`).
3. For that type, with `P = J-0x60`, it requires `P` virtual `+0x84` or `P`
   virtual `+0x88` to return nonzero, `u32(Q+0) == 2` and `u8(Q+0x0C) != 0`.
   Then it looks up `u32(Q+8)` through `0x007A0150` on `K+0x54` and returns a
   nonzero result (`0x00630405..0x00630448`).
4. In every other case it takes `J` slot 3 and returns the result of
   `0x007D2930` on `K+0xA4` (`0x0063044A..0x0063045A`).

`0x007D2930` is the exact name lookup of the
[class request page](cut-actor-class-update.md#scene-target-and-emitted-request).
`0x007A0150` is the keyed lookup that the
[mesh matrix input page](../actor/mesh-matrix-input.md) records on the same
`+0x54` member. INFERRED: `u32(Q+8)` is a Scene actor ID.
`P` virtuals `+0x84` and `+0x88` are RaptureProxyActor slots 33 and 34,
`0x00622B90` and `0x00622BD0`. Slot 33 returns true when the string binding
name compares equal to `caster` (`0x00FB9468`) through the CRT
case-insensitive compare `0x009D244E`, or, without a string name, when the
numeric name is `0x2754`. Slot 34 is the same with `target` (`0x00FB9470`)
and `0x2753`.

So a `caster` or `target` proxy with a kind 2 query and a nonzero byte at
`Q+0x0C` resolves by the key at `Q+8`, and falls back to the name lookup
when that lookup returns zero. Every other proxy resolves by name only. `Q`
points into the serialized record. Which code writes the ID and the byte
there was not traced.

### Callers of the inquiry

`0x00A1BC00` (receiver `S`, argument a ProxyActor `P`) reads the inquiry as
`u32(u32(u32(S+0x74)+4)+0x10)`. With both nonnull it calls inquiry slot 0
with `P+0x60` and, for a nonzero actor, `P` slot 25 with that actor. It
returns whether an actor was found. Character listener slot 3, `0x00A07FD0`,
reaches it with the scheduler from clip slot 28. The engine BindActorClip
begin `0x00A16080` calls that listener slot when the actor's class ordinal
equals the ordinal of the key `ProxyActor` (`0x010949AC`, through
`0x00A1BB80`). The
[RaptureActorBindClip create branch](cut-scheduler-clip-layout.md#actor-binding)
is the Rapture replacement of that begin.

The forced-end pass `0x00A1DE10` reads the same inquiry pointer and calls
slot 0 with `record+0x60` for each listed proxy (`0x00A1DED2..0x00A1DEE6`).
This settles the accept test that the
[actor utility clips page](cut-actor-utility-clips.md#raptureactorunbindclip)
left open: a listed proxy has its running clips force-ended only while the
inquiry still returns a game actor for it.

### ProxyActor bind slots

The engine ProxyActor (table `0x01097C84`, 33 slots, constructor
`0x00A206D0`) adds to the base object:

| Offset | Content |
| --- | --- |
| `+0x60` | `IProxyActor` table |
| `+0x64` | `IActorListener` table `0x01097C58` |
| `+0x68` | bound schedule actor, zero at construction |
| `+0x70` | embedded VirtualActor. Its bound object is `ProxyActor+0xD0` |
| `+0xE0` | owned object, zero at construction, released through its slot 0 in the destructor |

| Slot | Body | Observation |
| ---: | --- | --- |
| 23 | `0x00A20670` | Returns `u32(+0xE4)` when `+0xE0` is nonzero, else slot 23 of the `+0x68` actor, else zero. Rapture replaces it with `0x00622C30` |
| 24 | `0x00A206A0` | Returns `u32(+0x68)` |
| 25 | `0x00A205D0` | Stores the game object at `+0xD0`, then tail-calls slot 26 with the embedded VirtualActor |
| 26 | `0x00A208D0` | Stores a schedule actor at `+0x68`. When its slot 23 is nonnull, calls virtual `+0x140` of that object with `this+0x64` |
| 27 | `0x00A20640` | Stores the argument at `+0xD0`, calls slot 28 with the embedded VirtualActor, then zeroes `+0xD0` |
| 28 | `0x00A205F0` | When the argument and its slot 23 are nonnull, calls virtual `+0x144` of that object with `this+0x64`. Zeroes `+0x68` |
| 29 | `0x00A20800` | bit 0 of `f` |
| 30 | `0x00A20810` | bit 3 of `f` |
| 31 | `0x00A20850` | `AD+0x44` when bit 1 of `f` is set, else null |
| 32 | `0x00A20880` | `u32(AD+0x28)` when bit 1 is clear, else `0xFFFFFFFF` |

INFERRED: slots 25 and 26 bind, slots 27 and 28 unbind, and object virtuals
`+0x140` and `+0x144` add and remove the proxy as an actor listener. The
`IActorListener` slot 0 at `+0x64`, `0x00A206B0`, adjusts to the primary
object and jumps to slot 27 with a zero argument. Slot 27 then stores zero at
`+0xD0` and passes the embedded VirtualActor to slot 28. That actor's slot 23
returns the zero at `+0xD0`, so slot 28 skips the `+0x144` call and zeroes
`+0x68`. So a call through that listener slot drops the binding without
calling back into the object. When the game object raises it was not traced. The writer of
`+0xE0` and `+0xE4` was not found.

## Stop, cancel and destruction

The [actor utility clips page](cut-actor-utility-clips.md#raptureactorunbindclip)
records that an UnbindActorClip begin appends its proxy record to the list
at `S+0x1B8` and that `0x00A1EAC0` walks and empties that list. Read with
the slot table above, each step of that walk (`0x00A1EB5E..0x00A1EB6E`) is
slot 28 called with the result of slot 24: the proxy calls virtual `+0x144`
of the bound object with its listener interface and clears `+0x68`. No call
that destroys the game object is in that walk. The entry points of
`0x00A1EAC0` are:

| Site | Context |
| --- | --- |
| `0x00A1F058` | In `0x00A1EF60`, after `0x00A1C6E0` is called on `S+0x44` |
| `0x00A1F129` | In `0x00A1F0C0`, after `0x00A1C6E0` on `S+0x38` and `S+0x44`. The Scheduler destructor `0x00A1F1C0` calls `0x00A1F0C0` at `0x00A1F1F5` |
| `0x00A1F1BA` | Tail of `0x00A1F1A0`, after `0x00A1C6E0` on `S+0x38` and `S+0x44` |
| `0x00A1EF37` | In `0x00A1EF20`, a loop over the scheduler pointer array at `0x01364CB8` with count `0x013650B8`, which then zeroes the count |
| `0x00A1EE20` | Bare jump thunk with no direct caller and no reference |

INFERRED: `0x00A1EF60` and `0x00A1F1A0` are scheduler stop or reset paths.
Their callers were not traced.

A proxy that no UnbindActorClip listed is not touched by `0x00A1EAC0`. It
keeps its binding until its destructor runs.

The Scheduler destructor `0x00A1F1C0` (table `0x01097A54`) calls slot 0 of
the object at `S+0x70` with argument 1 at `0x00A1F234..0x00A1F247`. That
field is the container the ordinal lookup `0x00A1B730` indexes.
`ActorContainer` slot 0, `0x00A21E70` (table `0x01097F68`), calls slot 0 of
every nonnull actor with argument 1, in index order
(`0x00A21E81..0x00A21E99`). The per-class effect is:

| Class | Destructor work beyond the base |
| --- | --- |
| CharacterActor, MapActor | The delete body `0x00DFA960` above, including its log line when no model exists |
| ProxyActor | `0x00A20760` zeroes `+0xD0`, releases the `+0xE0` object, destroys the embedded VirtualActor. It does not call object virtual `+0x144` |
| SoundActor, MotionActor, LayerActor, ActionActor, VirtualActor | none |

The Rapture layer adds its own handling of cut-created characters on unbind,
which the actor utility clips page covers. RaptureProxyActor destructor
`0x00622F50` (body `0x00622B30`) was not read here.

No branch on a cancel state was seen in the bodies read here. The actors are
reached only through the `0x00A1EAC0` entry points and the container
destructor above. Which caller picks which entry point was not traced, so
whether a cancelled cut differs from one that ran to its end stays open.

## Open

- The meaning of `AD` fields `+0x14` (bits 0 and 1), `+0x15`, `+0x16`, `+3`
  and `+0x18` behind slots 8 to 13, and of slot 22.
- The identity of slots 14 to 21. Only the Lay overrides could settle it.
- The classes of `pWorld`, of the model factory it returns and of the model
  object, and model virtuals `+0x3C`, `+0xA8`, `+0x134`, `+0x140` and
  `+0x144`.
- Whether a second delete on a ModelActor is safe, given that `+0x64` is
  never cleared.
- The caller of `SceneThreadImpl` slot 18 and the pack-resource class it
  passes. `InquiryPackResource` has no located construction site.
- The listener object behind holder slot 10 on the Cut holder.
- The writer of the actor ID at `Q+8` and the valid byte at `Q+0x0C` for
  `caster` and `target` proxies.
- The writer of ProxyActor `+0xE0` and `+0xE4`.
- The LayerActor bytes `+0x60` and `+0x6C`, the MotionActor byte `+0x64`, and
  the owner of the second registry used by `0x00A4CDB0`.
- The iterator used by `AccMccActorContainerFactory` and the chunk form it
  expects.
- Whether any shipped scheduler outside `client/cut` authors
  `CreateModelClip`, `DeleteModelClip` or `UnloadClip`.
- Which caller selects each `0x00A1EAC0` entry point, whether `0x00A1EF60`
  and `0x00A1F1A0` are stop paths, and whether cancel differs from a normal
  end above the scheduler.
- The allocation size of `InquiryPackResource`. No allocation site was found.

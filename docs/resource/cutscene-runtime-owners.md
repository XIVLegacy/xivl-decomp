# Cutscene runtime owners and listeners

This page records the classes that own a running cut scheduler in the retail
1.23b client: `CutSceneManager`, `CutSceneCreator`, `CutSceneObjectContainer`,
`CutSceneObjectController`, the scheduler state word, the `ISchedulerListener`
events and the clip listener set. It joins them to the lifecycle of one
cutscene on `CutManagerActor`. Clip payloads, the result transport and the
script return are owned by the linked pages and are not restated.

`CutSceneManager` is not a singleton and holds no state word. It is a 0x28
byte member of three actor classes. The play state lives in the scheduler, and
the end of a cutscene reaches the actor through a scheduler listener.

## Artifact and method

Input: retail Windows 1.23b `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. Addresses are VAs. Nothing was executed.

- Instructions: `llvm-objdump -d --x86-asm-syntax=intel` on the PE, by address
  range.
- Vtable cells, the jump table and strings: `python3` reads of the file bytes
  through the PE section table.
- References to a vtable address: `zword` `xrefs`, checked against a byte
  search for the address in `.text`.
- Class names and slot counts: the tracked RTTI catalog
  [ffxivgame.rtti.json](../../config/ffxivgame.rtti.json) and
  [ffxivgame.vtable_slots.jsonl](../../config/ffxivgame.vtable_slots.jsonl).

Tiers: STATIC = read from the cited instructions or data, INFERRED =
interpretation of them, UNPROVED = not established. Slot numbers count from 0.

Names used below: M is a `CutManagerActor`, PC the `CutScenePlayerControl` at
`u32(M+0x174)`, W a `CutSceneObject` wrapper, S its scheduler `u32(W+8)`, and
J the `CutScenePlayer` that `0x00A02360` returns. W, S and J are those of the
[base scheduler and wrapper contract](action-queue-scheduler-handoff.md#base-scheduler-and-wrapper-return).

## Verdict

| Claim | Tier |
| --- | --- |
| `CutSceneManager` is a 0x28 byte member built by `0x006355F0`. Its three constructor callers are the `CutManagerActor`, `CharaActor` and `WeaponActor` constructors | STATIC |
| The manager holds a `CutSceneCreator` at `+4` and a `CutSceneObjectContainer` at `+0xC`, and no state field | STATIC |
| `CutSceneCreator` create `0x00635690` asks J for a wrapper, appends it to the container and registers the container listener on it | STATIC |
| `CutSceneObjectController` is a 0x10 byte handle that the container lookup `0x00635050` returns. It detaches itself on listener slots 1, 7 and 9 | STATIC |
| The scheduler holds a request word at S+`0x88` and a current state at S+`0x8C`. Slot 20 `0x00A1D1F0` applies the request | STATIC |
| States 1, 2, 3 and 4 are ready, playing, paused and stopped | INFERRED |
| The request 4 arm calls listener slot 1 only when bit 3 of S+`0x90` is set, and slot 7 then slot 1 when it is clear. The scheduler end in `0x00A1E820` sets that bit before it applies request 4 | STATIC |
| Bit 3 set means the scheduler ended by itself, and bit 3 clear at the stop means a requested stop | INFERRED |
| `CutManagerActor` stores 1 or 2 at M+`0x1E4` from those two listener slots, and slot 141 tears the cutscene down while the word is nonzero | STATIC |
| No reader of M in `[0x00605000,0x00625000)` tells the value 1 of M+`0x1E4` from the value 2 | INFERRED from a linear scan of that range |
| The cut resource is requested as two files, a `_2` variant first, and the scheduler is built in stage 1 of E slot 12, after the second request | STATIC for the requests and stages, INFERRED for the path text |
| The clip listener set is one `RaptureListenerInstances` object of 20 listeners, of which 13 are exposed through the holder slots | STATIC |
| `ICutScheduleListener` slots 0 to 4 forward to an object of the bound actor, slots 5 to 9 to the object at `+0x1D0` of their third argument, and slot 10 calls `0x00A1DC50` | STATIC for the forwards, INFERRED for their meaning and for the `AccScheduler` identity of that argument |
| None of the 20 listeners is a class with Mcc in its name. The catalog has `SQEX::CDev::Engine::Cut::Listeners::MccListener` (table `0x01094FFC`), which the `CutCharacterListener` constructor allocates as a member | STATIC |

## Classes

STATIC. Names and tables are from the RTTI catalog. Sizes and fields are from
the constructors cited.

| Class | Table | Slots | Constructor | Fields |
| --- | --- | ---: | --- | --- |
| `Application::Scene::Cut::Scheduler::CutSceneManager` | `0x00FBEB1C` | 1 | `0x006355F0` | `+4` creator, `+0xC` container |
| `...::Scheduler::CutSceneCreator` | `0x00FBE478` | 1 | inline at `0x00635621`, and `0x006347F0` | `+4` container pointer |
| `...::Scheduler::CutSceneObjectContainer` | `0x00FBEB10` | 2 | `0x00635580` | `+8/+0xC/+0x10` vector of W, `+0x14` listener |
| `...::Scheduler::ICutSceneObjectContainer` | `0x00FBDFA8` | 2 | base of the container | none |
| `...::Scheduler::CutSceneObjectContainerSchedulerListener` | `0x00FBDF70` | 13 | `0x00637C00` | `+4` container |
| `...::Scheduler::CutSceneObjectController` | `0x00FBE480` | 1 | `0x006349F0`, and inline at `0x0063519B` | `+4` W, `+8` listener |
| `...::Scheduler::CutSceneObjectControllerSchedulerListener` | `0x00FBDF3C` | 12 | `0x00637AE0` | `+4` controller |
| `SQEX::CDev::Engine::Cut::Scheduler::ISchedulerListener` | `0x00FB7A84` | 12 | base of the three listeners | none |

The only slot of the manager table, `0x0063F900`, is the deleting destructor
and calls the body `0x00635520`. The manager constructor writes the creator
table at `+4`, the address of `+0xC` at `+8` and builds the container at `+0xC`
(`0x00635618..0x00635633`). The container ends at manager `+0x28`.

## Owners

STATIC. The byte search for a call to `0x006355F0` finds three sites.

| Call | Enclosing constructor | Member offset | Slot 133 getter |
| --- | --- | --- | --- |
| `0x00619209` | `CutManagerActor`, table `0x00FB8DA4` written at `0x00619203` | `+0x138` | `0x0060EC60` |
| `0x0065F364` | `CharaActor`, table `0x00FC0D34` | `+0x118C` | `0x0065B6D0` |
| `0x008A5CF8` | `WeaponActor`, table `0x01057EE4` written at `0x008A5CE2` | `+0x174` | `0x008A5680` |

Each getter is `LEA EAX,[ECX+offset]` and `RET`, in slot 133 (virtual
`+0x214`) of its class. `0x00634860` returns manager `+4` and `0x00634870`
returns manager `+0xC`. Every traced user reaches a manager through virtual
`+0x214` of an actor and one of those two getters.

INFERRED. The manager is created with its actor and destroyed with it, so no
request creates it. A cutscene uses the manager of the `CutManagerActor`.
The other two owners hold the schedulers that play on a character or a weapon,
which the [action queue page](action-queue-scheduler-handoff.md#context-and-embedded-dispatch)
follows for `CharaActor`.

## Creator and container

STATIC.

| Routine | Receiver | Behaviour |
| --- | --- | --- |
| `0x00635690`, `RET 0xC` | creator | Calls `0x00A02C60` on J with its three arguments (`0x006356E1..0x006356ED`). On a nonzero wrapper and a nonzero container it appends the wrapper to the vector through `0x00813050` and calls wrapper slot 59 (virtual `+0xEC`) with container `+0x14`. It returns the wrapper. |
| `0x00634820`, `RET 4` | not used | Calls `0x00A02B20` on J with the wrapper. The [retained item section](action-queue-scheduler-handoff.md#retained-item-and-scheduler-update) records what that does. |
| `0x00634FA0`, `RET 4` | container | Calls wrapper slot 60 (virtual `+0xF0`) with container `+0x14`. When the wrapper is in the vector it calls slot 60 a second time through the vector entry and erases the entry (`0x00634FB5..0x00635041`). |
| `0x00635050`, container slot 1, `RET 8` | container | Compares the two 8 byte halves of the key that its second argument points at with `+0x20..+0x2F` of the record that wrapper slot 15 (virtual `+0x3C`) returns. On a match it allocates a controller for that wrapper. With no match it allocates a controller with a zero wrapper. The controller pointer goes to the cell that its first argument points at. |
| `0x00635220`, `RET 4` | container | For each wrapper, takes the record `u32(result)` of wrapper slot 50 then slot 27 of the returned interface. When record `+0x74` equals `u32(argument+0xDC)` and record `+0x6C` is 5, 6 or 7 it calls wrapper slot 13, the stop request. It returns true when any wrapper matched. |
| `0x006352D0`, `RET 8` | container | For each wrapper whose record `+0x6C` is 5, 6 or 7, calls wrapper slot 61 (virtual `+0xF4`) with the callback `0x00634880` and a stack record that holds its first argument. |

Container listener slots 1, 7 and 9 (`0x006353A0`, `0x006353B0`,
`0x006353C0`) all reach `0x00634FA0` with their first argument on the
container at listener `+4`. Slots 1 and 7 call it and slot 9 jumps to it.
Wrapper slot 59 is `0x00A043B0` and slot 60 is `0x00A04300` (table
`0x010942E4`). Both bracket their work on the listener vector at W+`0x10` with
the imports at `0x00F3E16C` (`EnterCriticalSection`) and `0x00F3E168`
(`LeaveCriticalSection`) on J+8, as the
[retained item section](action-queue-scheduler-handoff.md#retained-item-and-scheduler-update)
also records.

The create routine has eight callers: `0x007A974E`, `0x007B2559`,
`0x007B29C3`, `0x007B2E49`, `0x007B3239`, `0x007B4683`, `0x007DFF5E` and
`0x0080F48A`. `0x007DFF5E` is the cutscene path below. `0x0080F48A` is the
[CharaActor action queue path](action-queue-scheduler-handoff.md#context-and-embedded-dispatch).
The destroy routine `0x00634820` has eight callers: `0x007AE539`, `0x007AE804`,
`0x007C28ED`, `0x007C2A43`, `0x007DFD0F`, `0x0080B46A`, `0x0080B4DA` and
`0x0080E4B4`.

INFERRED. The container is the list of wrappers that one actor has created and
not yet lost. An entry leaves the list on a stop or on destruction of its
scheduler, through the listener, and not through the destroy routine itself.

UNPROVED. The identity of the record read at `+0x6C` and `+0x74`, and the
meaning of its values 5 to 7. The routines around the one call site of
`0x00635220` (`0x006098F0`) and of `0x006352D0` (`0x006094B9`) were not
traced. The callback `0x00634880` references the strings `ActionClip`
(`0x00FBD6BC`) and `EffectClip` (`0x00FBD6C8`). What it compares with them
was not traced.

## Controller

STATIC. `0x006349F0` writes the table at `+0`, builds the listener at `+8`,
stores the wrapper at `+4` and calls wrapper slot 59 with the listener when the
wrapper is nonzero (`0x00634A1F..0x00634A46`). `0x00634A70` returns true when
`+4` is zero. `0x00634AB0` calls wrapper slot 60 with the listener and clears
`+4`. Controller listener slots 1, 7 and 9 (`0x00634B90`, `0x00634BC0`,
`0x00634BF0`) do the same on the controller at listener `+4`.

The one traced user is `0x007CE870`. It takes an actor and a key, reaches the
container through virtual `+0x214` and `0x00634870`, calls container slot 1,
and when the controller holds a wrapper calls `0x00634A80` with 1
(`0x007CE89A..0x007CE8FC`). `0x00634A80` takes the same record as above and
jumps to `0x0080BCD0`, which stores its argument at record `+0x48` and calls
`0x0080BB80` on record `+0x50`. `0x007CE870` has no direct `E8` caller. The
catalog lists it as slot 3 of `CharaActorClipListener`,
`LightActorClipListener` and `CameraActorClipListener`.

INFERRED. A controller is a weak handle to one wrapper of an actor, found by a
16 byte key, that clears itself when the scheduler stops or is destroyed.

## Scheduler state

STATIC. The wrapper request slots and the request 2 arm are also recorded on
the [timeline record page](timeline-weather-record-view.md#synchronous-scheduler-callback)
and the [seasonal update page](seasonal-decoration-update-order.md#consumption-of-the-scheduler-command).
Wrapper slot 16 `0x00A03610` takes a state and a flag byte. When
wrapper slot 14 (`u32(W+8)` nonzero) holds, it stores the state at S+`0x88`
through `0x00A1B7D0`. For state 4 with bit 0 of the flag set it also calls
`0x00A1F1A0`, which runs `0x00A1C6E0` on the lists at S+`0x38` and S+`0x44`
and then `0x00A1EAC0`.
Slots 11, 12 and 13 (`0x00A035D0`, `0x00A035E0`, `0x00A035F0`) call slot 16
with 2, 3 and 4 and a zero flag. Slot 17 `0x00A03650` returns `u32(S+0x8C)`.

The scheduler constructor stores the dword 1 at S+`0x8C` and the byte `0x12`
at S+`0x90` (`0x00A1ECC1`, `0x00A1ECCB`). Slot 20 of the base scheduler table
`0x01097A54` is `0x00A1D1F0`. It jumps through the five cell table at
`0x00A1D308` on S+`0x88`. Arms 1 to 4 and a request above 4 store 0 at
S+`0x88` before they return.

| Request | Arm | Effect |
| ---: | --- | --- |
| 0 | `0x00A1D304` | None. |
| 1 | `0x00A1D20A` | Calls scheduler slot 11 and stores state 1. |
| 2 | `0x00A1D228` | From state 4 it first stores request 1 and calls slot 20. From state 1 it takes block instance 0 from `0x00A28090`, passes it with the clock value to `0x00A1CB20` and calls `0x00A1BCC0`, which notifies listener slot 0. It then stores state 2 from any state. |
| 3 | `0x00A1D28C` | From a state of 1 or less it first stores request 2 and calls slot 20. From state 2 it stores state 3. From any other state it does nothing. |
| 4 | `0x00A1D2C6` | From state 2 or 3 with bit 2 of S+`0x90` set, it calls `0x00A1BDF0` when bit 3 is clear and then `0x00A1BD90`. It then stores state 4 from any state. |

The update `0x00A1F3C0` returns after a logged warning when `u32(S+0x50)` is
zero. Otherwise it calls slot 20 first (`0x00A1F41C..0x00A1F421`), so a
request takes effect on the next update of that scheduler. Its further order:

1. When scheduler slot 14 returns 1, `u32(S+0xB8)` is nonzero and listener
   slot 6 returns 1 through `0x00A03510`, the update returns
   (`0x00A1F423..0x00A1F441`).
2. It continues only in state 2, or in state 3 when bit 7 of S+`0x90` is set
   and slot 14 returned 1 (`0x00A1F443..0x00A1F45C`).
3. `0x00A1EF60` runs, then the [mode 1 skip](cut-scheduler-clip-timing.md#mode-1)
   test.
4. On the first pass bit 2 of S+`0x90` is clear. The update clears bit 3, sets
   bit 2 and does not advance the clock. On later passes it advances the clock
   through `0x00A204D0` (`0x00A1F489..0x00A1F4BA`).
5. `0x00A1BE60` notifies listener slot 3.
6. The [frame step](cut-scheduler-clip-timing.md#scheduler-time) runs through
   `0x00A1E380`, and a true result calls the next block routine `0x00A1E820`.
7. `0x00A1BEC0` notifies listener slot 4 (`0x00A1F55B`).

The scheduler end in `0x00A1E820` sets bit 3 of S+`0x90`, clears bit 3 of
S+`0x91`, clears the [skip mode](cut-scheduler-clip-timing.md#skip-state) at
S+`0xC8`, stores request 4 and calls slot 20 at once
(`0x00A1E9B4..0x00A1E9DD`). A linear disassembly of `[0x00A1B000,0x00A21000)`
shows `0x00A1E9C0` as the one instruction that sets bit 3 of a byte at
displacement `0x90`. The first update pass and scheduler slot 11 `0x00A1F0C0`
(`0x00A1F161..0x00A1F17D`) clear it.

INFERRED. State 1 is ready, 2 playing, 3 paused and 4 stopped. Bit 2 of
S+`0x90` records that the scheduler has had one update and bit 3 that it ended
by itself. The driver of the update is the item loop of
[`0x00A025C0`](action-queue-scheduler-handoff.md#retained-item-and-scheduler-update).

## Scheduler listener slots

STATIC. Each wrapper routine below walks the listeners of W and calls one
slot on every listener, with W as the first argument. The routines for slots
0, 1, 2, 5 and 7 to 10 first copy the listener pointers to a local vector.
The routines for slots 3, 4 and 6 call during the walk, and the slot 6 routine
stops at the first listener that returns 1. The frame argument is the 64 bit
clock value from `0x00A20350` minus the qword at S+`0xA0`, divided by the
value that `0x00A20470` returns (`0x00A1BCDD..0x00A1BD07`). The scheduler
routines reach the wrapper through `u32(S+0xB8)` and do nothing when it is
zero.

| Slot | Wrapper routine | Scheduler caller | Arguments after the wrapper |
| ---: | --- | --- | --- |
| 0 | `0x00A04440` | `0x00A1BCC0`, from the request 2 arm at `0x00A1D270` | frame |
| 1 | `0x00A04710` | `0x00A1BD90`, from the request 4 arm at `0x00A1D2EB` | frame |
| 2 | `0x00A045A0` | `0x00A1BD20`, from the block change `0x00A1E710` at `0x00A1E73A` | two words and the frame |
| 3 | `0x00A03410` | `0x00A1BE60`, from the update at `0x00A1F4C1` | frame |
| 4 | `0x00A03490` | `0x00A1BEC0`, from the update at `0x00A1F55B` | frame |
| 5 | `0x00A049D0` | The next block routine `0x00A1E820` at `0x00A1E86E` and `0x00A1E8BD` | the index that `0x00A27C50` returned for the block at S+`0xB4` |
| 6 | `0x00A03510` | The update at `0x00A1F43A` | none |
| 7 | `0x00A04870` | `0x00A1BDF0`, from the request 4 arm at `0x00A1D2E4` | frame |
| 8 | `0x00A04B30` | `0x00A1BF60`, called at `0x00DE7984` | two words |
| 9 | `0x00A04C90` | The scheduler destructor at `0x00A1F206` | none |
| 10 | `0x00A04DE0` | The J cleanup `0x00A022B0` at `0x00A0231E` | none |
| 11 | none | not traced | none |

The next block routine takes the value that the slot 5 routine returns as the
index and tests it against -1. The container and controller listeners have
`0x0086D250` there, which returns its second argument. Slot 6 returns a byte,
and all three concrete listeners have `0x0080FA00`, which returns 0. Slot 11
is the last cell of the interface table. The concrete tables hold
`0x00637CB0`, `0x00637B90` and `0x007E00B0` there, which were not
disassembled in full.

INFERRED. Slot 0 is the start, slot 1 the stop, slot 2 a block change, slots 3
and 4 the two halves of a frame, slot 5 a veto on the next block, slot 6 a hold
on the update, slot 7 an interrupted stop, slot 9 scheduler destruction,
slot 10 release by the player and slot 11 the deleting destructor.

## Lifecycle of one cutscene

The steps before and after the scheduler are on the linked pages. This table
adds the owner calls of each step.

| Step | Routine | What happens | Source |
| --- | --- | --- | --- |
| Request | `_play` adapter `0x006FB830` | The script control sends `0x00CE` selector 0 and installs a `PlayingResumeChecker`. | [selector producers](../net/ferry-scene-notice-producer.md#selector-producers-and-local-results) |
| Accept | `0x0061C4D0`, case 0 of M slot 157 | Copies the request into M and calls the begin `0x00611C30`, which sets the active byte M+`0x180` and zeroes M+`0x1E8`. | [selector-0 consumer](cut-begin-viewport-and-clock.md#selector-0-consumer) |
| Load 1 | `0x0061BE00` | Requests file slot 1 of the event resource E at `u32(M+0x4F0)` and stores stage 0 at E+`0x28`. | this page |
| Load 2 | `0x0061C930` stage 0, then `0x0061BF60` | Stores the slot 1 resource at M+`0x17C`, requests file slot 0 and stores stage 1. | this page |
| Build | `0x0061C930` stage 1, then `0x0061C8A0` | Resolves the scheduler node into M+`0x178` and calls PC slot 1. | this page |
| Create | PC slot 1 `0x007DFEC0` | Calls the creator of the manager at M+`0x138`, stores W at PC+4, registers the actor listener on W, calls W slot 61 with `0x007DFAC0` and sets the rate 1.0 through W slot 24. | this page |
| Start | PC slot 2 `0x007DFCA0` | Calls W slot 11, the play request. `0x0060EF00` then seeds the registers. | [setup and indexed writes](cut-caption-actor-bindings.md#setup-and-indexed-writes) |
| First update | `0x00A1F3C0` | Applies request 2: block instance 0, listener slot 0, state 2. | this page |
| Per frame | `0x00A025C0`, then `0x00A1F3C0` | Listener slot 3, the frame step, listener slot 4. | [scheduler time](cut-scheduler-clip-timing.md#scheduler-time) |
| End in the scheduler | `0x00A1E820` | Sets bit 3, applies request 4, listener slot 1 only. | this page |
| Skip or stop | case 2 of M slot 157, `0x0060F3F0` | Raises M+`0x1E8` and calls PC slot 3. | [result producers](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport) |
| Teardown | M slot 141 `0x0061C790` | While M+`0x1E4` is nonzero: result producer, PC slot 3, end routine `0x00611D60`. | this page |
| Report | `0x0061A0B0`, then `0x006FBC50` | Selector 4 reaches the script control, which fills the checker. | [result producers](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport) |

### Resource load

STATIC. E is an `EventResourceEvent` (table `0x00FB7CE4`), and its slot 12 is
`0x0061C930`. That routine casts `u32(E+8)` to `CutManagerActor` with the RTTI
descriptor `0x012B7894` and reads the stage at E+`0x28`.

The [selector-0 consumer](cut-begin-viewport-and-clock.md#selector-0-consumer)
records the first request. `0x0061BE00` builds a name through `0x0061B020`,
joins it with the literals
`_2` (`0x00FB70EC`) and `.bin` (`0x00FB70E4`), and when `0x00D39290` succeeds
calls `0x006320C0(1, path, 0)` (`0x0061BE4B..0x0061BEF8`). It stores 0 at
E+`0x28` and calls `0x006323D0` whether or not the request was made.
`0x0061BF60` does the same with the one literal `.bin` (`0x00FB70F0`), file
slot 0 and stage 1 (`0x0061BFAB..0x0061C035`). `0x006323D0` calls E slot 12
at once when dword `+0x58` of every record of E is zero and otherwise sets
byte E+`0x20`
(`0x006323D0..0x0063243A`). The
[animation bank page](../actor/animation-bank-routing.md) records that arm
and the completion `0x00631320`.

In stage 0 the callback stores `0x006312D0(1)` at M+`0x17C` and calls
`0x0061BF60` with M+`0x1A1`. In stage 1 it passes `0x006312D0(0)` to
`0x0061C8A0`. That routine clears M+`0x178`. When M+`0x17C` is nonzero it
stores `0x00611FD0(M+0x17C)` there and calls `0x0061C0B0`. When M+`0x178` is
still zero it stores `0x00611FD0` of its argument (`0x0061C8A3..0x0061C8E6`).
With a nonzero M+`0x178` it calls PC slot 1 with that node and `u32(M+8)`, PC
slot 2, `0x00611BA0` and `0x0060EF00`.

INFERRED. The client asks for `<name>_2.bin` before `<name>.bin` and plays the
`_2` scheduler when that file yields one. The string order of the joined path
was read from the call order and was not checked against a file name. With
neither node present nothing is created and no listener event follows.

### Control slots

STATIC. `CutScenePlayerControl` has table `0x00FEF2B0`. PC+4 is W. PC+8 is a
pointer L to a 0xC byte `CutManagerActorSchedulerListener` (table
`0x00FEF314`). The PC constructor allocates it and builds it through
`0x007E0050` with its one argument at `+4` and a zero byte at `+8`
(`0x007DFE58..0x007DFE91`). The listener slots below cast that argument to
`CutManagerActor`.

| Slot | Routine | Behaviour |
| ---: | --- | --- |
| 1 | `0x007DFEC0` | Builds an 8 byte reference object through `0x007DFB50`. Takes the owner from L slot 12 (`u32(L+4)`), the manager from owner virtual `+0x214` and the creator from `0x00634860`, and calls `0x00635690(node, 0, reference)`. It stores the result at PC+4. On a nonzero W it calls W slot 59 with L, W slot 61 with `(0x007DFAC0, 0)` and W slot 24 with 1.0. It returns true for a nonzero W. |
| 2 | `0x007DFCA0` | W slot 11. Returns false when W is zero. |
| 3 | `0x007DFCC0` | With W zero it returns true. When W slot 17 is 2 or 3 it calls W slot 13 and returns false. Otherwise it calls W slot 60 with L, passes W to `0x00634820` on the creator of the owner, clears PC+4 and returns true. |
| 4 | `0x007DFD30` | W slot 12. Returns false when W is zero. |
| 5 to 8 | `0x007DFD50`, `0x007DFD80`, `0x007DFDA0`, `0x007DFDD0` | Slots 17, 18, 29 and 30 of the interface that W slot 50 returns. Slots 5 and 6 are the [register read and write](../event/cutscene-prompt-and-return-register.md#the-returned-dword). |
| 9 | `0x005C5C80` | Returns false. |
| 10 | `0x007DFDF0` | W slot 17, or 0 when W is zero. |

INFERRED. Slot 2 is play, slot 4 pause and slot 3 release. A release of a
playing or paused scheduler only requests the stop. The object is released by
a later call of slot 3, once the state is no longer 2 or 3.

### Notification word and teardown

STATIC. The actor listener slots 0, 1, 3 and 7 cast the result of their own
slot 12, `u32(L+4)`, to `CutManagerActor` with the RTTI descriptor
`0x012B7894`. The ferry page records the stores of slots 1 and 7.

| Listener slot | Routine | Effect |
| ---: | --- | --- |
| 0, 3 | `0x0060EBC0`, `0x0060EBF0` | The cast only. |
| 1 | `0x00611810` | Stores 1 at M+`0x1E4` when it is 0. |
| 4 | `0x0060EC20` | None. |
| 5 | `0x0060EC30` | Stores the byte 1 at L+8 and returns its second argument. |
| 6 | `0x0080FA00` | Returns 0. |
| 7 | `0x00611850` | Stores 2 at M+`0x1E4` when it is 0. |
| 12 | `0x008D5570` | Returns `u32(L+4)`. |

Slot 7 runs before slot 1 in the request 4 arm, so a stop with bit 3 of
S+`0x90` clear leaves 2 and a stop with bit 3 set leaves 1. Three more
routines store 1 when the word is 0 and PC slot 3 returned true: `0x0060F3F0`
(`0x0060F423`), `0x0060F0D0` (`0x0060F0FD`) and `0x006118B0` (`0x006118E3`).
The last two first require and clear byte `+0x1EC`. `0x0060F090` stores its
argument when the word is 0. No `E8` call and no pointer in `.text` or
`.rdata` to `0x0060F090`, `0x0060F0D0` or `0x006118B0` was found.

A linear disassembly of `[0x00605000,0x00625000)` shows these other accesses
with the displacement `0x1E4`: the constructor store of 0 at `0x0061926A`, the
test and clears of slot 141, a comparison with a register at `0x00619829`, a
qword load at `0x00615713` and a byte store at `0x00613CD8`. The routine at
`0x00619829` also counts down a dword at `+0x1EC` of its object, where M has a
byte flag. The objects of the last three accesses were not identified.
INFERRED: they handle other classes, so no reader of M tells 1 from 2.

M slot 141 `0x0061C790` runs these steps when M+`0x1E4` is nonzero and the
byte M+`0x1EC` is clear (`0x0061C793..0x0061C80F`):

1. When byte M+`0x1C1` is 0 it calls the result producer `0x0061A0B0`.
2. It calls PC slot 3, then `0x00614490(1)`, `0x0061B3D0(1)` and `0x006173B0`,
   which [restore the weather light](cut-weather-light-override.md#end-and-skip)
   and remove the cut's actors.
3. When byte M+`0x1C1` is 0 it calls the end routine `0x00611D60` and clears
   the word. Otherwise it sets byte M+`0x1EE` and clears the word.

With M+`0x1EC` set it calls only the result producer, stores `0x2A` at
M+`0x181` and clears the word (`0x0061C812..0x0061C81E`). On a pass with the
word zero and M+`0x1EE` set it calls `0x0062D1C0` or `0x0062C760` on `u32(M+0x340)`, then
`0x0061C640`, and clears the byte (`0x0061C82C..0x0061C87F`).

The begin posts selector 6 with the byte 1 through `0x007CE7B0` at
`0x00611C84`, and the end routine posts selector 6 with the byte 0 at
`0x00611F24`. The selector 6 entry of the `CutManagerElement` table
`0x00566854`, which `0x00566740` indexes by the selector minus 4, passes that
byte to `0x0055D990` (`0x0056678F..0x00566799`). The end routine also calls
PC slot 9 and stores the address M+`0x168` at M+`0x174` on a true result
(`0x00611EED..0x00611F04`), then clears M+`0x1ED`, M+`0x1EE` and M+`0x180`.

INFERRED. M+`0x1E4` is the pending end notification, with 1 for an end and 2
for an interruption. M+`0x168` is an embedded default control. The outcome
that the script sees does not come from this
word. It is the mode at M+`0x1E8` and the register word, as the
[result producer section](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport)
records.

### Report to the script

The result producer, the selector 4 transport, the callback `0x006FBC50` and
the `PlayingResumeChecker` that resumes the `_play` call are on the
[ferry scene notice page](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport).
The request reply that follows the script return is in its
[enclosing request section](../net/ferry-scene-notice-producer.md#enclosing-request-completion).
This page adds one ordering fact. The producer runs in M slot 141 before PC
slot 3 destroys the wrapper, so the register read of the producer still has a
scheduler.

## Clip listener set

STATIC. The clip listeners are separate from the scheduler listeners above.
`CDevSchedulerManager` constructor `0x00634EC0` allocates 0x54 bytes, builds a
`RaptureListenerInstances` (table `0x00FBE8AC`) through `0x0063DC70` and calls
its slot 0 `0x0063E310` (`0x00634F2D..0x00634F73`). Slot 0 first runs the base
`ListenerInstances` slot 0 `0x0063D520` (table `0x00FBE488`), which creates
the thirteen base listeners, and then creates seven game listeners.

| Instances offset | Class | Table | Slots | Holder slot |
| --- | --- | --- | ---: | ---: |
| `+0x04` | `CutBGListener` | `0x00FBE690` | 7 | 0 |
| `+0x08` | `CutCameraListener` | `0x00FBE6B4` | 19 | none |
| `+0x0C` | `CutDrawEnvListener` | `0x00FBE704` | 5 | 2 |
| `+0x10` | `CutEffectListener` | `0x00FBE71C` | 12 | 3 |
| `+0x14` | `CutLightEnvListener` | `0x00FBE750` | 4 | none |
| `+0x18` | `CutLightListener` | `0x00FBE764` | 16 | none |
| `+0x1C` | `CutPostEffectListener` | `0x0109534C` | 34 | none |
| `+0x20` | `CutScheduleListener` | `0x00FBE7A8` | 12 | none |
| `+0x24` | `CutSoundListener` | `0x00FBE81C` | 13 | 8 |
| `+0x28` | `CutMotionListener` | `0x00FBE7DC` | 15 | 11 |
| `+0x2C` | `CutCharacterListener` | `0x01094F44` | 45 | none |
| `+0x30` | `CutPackListener` | `0x00FBE854` | 7 | 10 |
| `+0x34` | `CutResourceListener` | `0x00FBE874` | 6 | none |
| `+0x38` | `RaptureCutScheduleListener` | `0x00FBEA00` | 12 | 7 |
| `+0x3C` | `RaptureCutResourceListener` | `0x00FBEA34` | 6 | 12 |
| `+0x40` | `RaptureCutCameraListener` | `0x01037A2C` | 19 | 1 |
| `+0x44` | `RaptureCutLightListener` | `0x00FBEA54` | 16 | 5 |
| `+0x48` | `RaptureCutLightEnvListener` | `0x00FBEA98` | 4 | 4 |
| `+0x4C` | `RaptureCutCharacterListener` | `0x00FBE8BC` | 45 | 9 |
| `+0x50` | `RaptureCutPostEffectListener` | `0x00FBE974` | 34 | 6 |

The holder slot column is the slot of the `RaptureClipListenerHolder`
interface (table `0x00FBEAAC`, 14 slots) that returns the listener. `CDevSchedulerManager`
(table `0x00FBEAF0`) slot 3 `0x00635760` copies the thirteen pointers from
the instances at `u32(manager+0x10)` into the holder at
`0x006357E7..0x0063585B`. Slots 0 to 12 of the table return consecutive
words of the interface from `+4`, with slots 10 and 11 exchanged
(`0x00BBEC30` reads `+0x30` and `0x00657330` reads `+0x2C` of the interface).
Slot 13 `0x0063E7C0` adjusts the receiver by 8 and jumps to `0x0063E790`. A clip reaches the
holder at clip `+0x24`. The
[light and shadow page](cut-scheduler-light-shadow-clips.md#listeners) records
five of these slots, and the
[show and hide page](showhide-clip-dispatch.md#concrete-provider-and-fallback-listener)
records the second holder of the layout path.

The seven base listeners with a game subclass are created and never exposed
by this holder. None of the 20 tables belongs to a class whose name holds
Mcc. The catalog has `SQEX::CDev::Engine::Cut::Listeners::MccListener` (table
`0x01094FFC`, 4 slots). Its one reference in `.text` is in the
`CutCharacterListener` constructor `0x00A08490`, which allocates 8 bytes,
writes that table and stores the pointer at `+4` of the character listener
(`0x00A084D7..0x00A084E9`).

### Schedule listener slots

STATIC. `ICutScheduleListener` (table `0x00FBE5A8`) has 12 slots. The base
`CutScheduleListener` implements all of them. `RaptureCutScheduleListener`
replaces slots 0 to 4 with `0x00832C00`, `0x00832C30`, `0x00832C60`,
`0x00832C90` and `0x00832CC0`. Each tests that virtual `+0x5C` of its second
argument returns nonzero and then calls the base routine with the same
arguments. Argument numbers below count from 1 after the receiver.

At the traced callers of slots 1 and 4 the second argument X is the object
that `0x00A1FFA0` returns for a clip context and `u8(D+3)`, with D the clip
data at clip `+0x14` (`0x00DE8B00..0x00DE8B0F`, `0x0082F58E..0x0082F59D`). The base routine takes
T = virtual `+0x134` of the result of X virtual `+0x5C`, and does nothing when
either is zero. For slots 5 to 9 the third argument is an object with a
pointer U at `+0x1D0`, and the routine does nothing when U is zero.

| Slot | Base routine | Forward | Traced caller |
| ---: | --- | --- | --- |
| 0 | `0x00A06DA0` | T virtual `+0x4C` with argument 3 | none found |
| 1 | `0x00A06E00` | T virtual `+0x50` with argument 3 and 0 | Plugins `MotionClip` at `0x00DE8B46` and `0x00DE9405`, `RaptureMotionClip` at `0x0082F5FF`, each with clip `+0x38` |
| 2 | `0x00A06E60` | T virtual `+0x54` with argument 3 | none found |
| 3 | `0x00A06EC0` | T virtual `+0x58` with argument 3 | none found |
| 4 | `0x00A06F20` | T virtual `+0x5C` with arguments 3 and 4 | Plugins `MotionClip` at `0x00DE910C`, with clip `+0x38` and a `ScheduleDataTransfer` (table `0x01096E30`) |
| 5 | `0x00A06F80` | U virtual `+0x2C` with argument 4 | none found |
| 6 | `0x00A06FA0` | U virtual `+0x30` with argument 4 and 0 | none found |
| 7 | `0x00A06FC0` | U virtual `+0x34` with argument 4 | none found |
| 8 | `0x00A06FE0` | U virtual `+0x38` with argument 4 | none found |
| 9 | `0x00A07000` | U virtual `+0x3C` with arguments 4 and 5 | none found |
| 10 | `0x00A07030` | `0x00A1DC50` on argument 3 with argument 4 | Plugins `SetGlobalPosClip` at `0x00DF594B`, with the scheduler from `0x00A20070` |
| 11 | `0x0063D120` base, `0x0063E000` game | Deleting destructor | not applicable |

`0x00A1DC50` copies four floats from `+0x30` of its argument to its receiver
`+0x20` and writes four more at receiver `+0x10`
(`0x00A1DC5C..0x00A1DCCE`).

INFERRED. Slots 0 to 4 and slots 5 to 9 are the same five operations on two
targets: a child schedule held by the bound actor, and one held by an
`AccScheduler` (table `0x0109765C`, whose constructor zeroes `+0x1D0` at
`0x00A1A6D8`). No caller of slots 5 to 9 was found, so the class of their
third argument is not observed at a call. From the two traced callers, slot 4
starts a child schedule
with shared registers and slot 1 stops it by its handle at clip `+0x38`. Slot
10 sets the placement of a scheduler. The search for callers matched a load of
clip `+0x24` followed by holder virtual `+0x1C` within a few instructions, so
a caller that keeps the listener in a register across a branch is not
excluded.

## Open

- The purpose of schedule listener slots 0, 2, 3 and 5 to 9, and any caller of
  them. The class of T and of U was not identified.
- Per slot purposes of the other twelve exposed listeners. The linked clip
  pages name single slots where a clip uses one.
- The record behind wrapper slot 50 then slot 27, its type values 5 to 7, the
  routines around the call sites `0x006098F0` and `0x006094B9`, and the
  indirect callers of `0x007CE870`.
- What the callbacks `0x007DFAC0` and `0x00634880` do through wrapper slot 61.
- Scheduler slot 14 `0x00A1BBF0`, which gates the hold test and the paused
  update, and the writer of bit 7 of S+`0x90`.
- Whether any code outside `[0x00A1B000,0x00A21000)` sets bit 3 of S+`0x90`.
- How the Acc and Mcc schedulers reach the game listeners, and the use of the
  `MccListener` member of the character listener.
- The callers of `0x0060F090`, `0x0060F0D0` and `0x006118B0`, and the objects
  of the accesses at `0x00619829`, `0x00615713` and `0x00613CD8`.
- The bodies of listener slot 11 in the three concrete tables.
- The six create callers in `[0x007A9000,0x007B5000)` and the destroy callers
  outside the cutscene path.
- The joined text of the `_2` path and whether a shipped cut directory holds
  such a file.
- Whether the end routine cancels a pending resource request. `0x0060F3F0`
  stores 1 at M+`0x1E4` when PC holds no wrapper, which is the state during
  the load, and stage 1 of `0x0061C930` has no test of the active byte.
- The path of byte M+`0x1EC`. `0x00612140` sets it, calls the begin when its
  second argument byte is nonzero and stores its first argument, or M+`0x168`
  when that is zero, at M+`0x174`. Its one call site `0x00613952` was not
  traced.
- `0x0061C640` and `0x0055D990` in the teardown.
- Which input sends case 2 of M slot 157 with which operand, beyond the skip
  path on the ferry page.

## Reproduction

Disassemble these ranges of the pinned PE with `llvm-objdump -d`:
`[0x006347C0,0x00635760)` for the manager, creator, container and controller,
`0x007DFCA0..0x007DFFD9` and `0x007E0050..0x007E00AB` for the control, `0x00A035B0..0x00A03760` and
`0x00A04300..0x00A05000` for the wrapper, `0x00A1D1F0..0x00A1D307`,
`0x00A1BCC0..0x00A1BF70`, `0x00A1E9B4..0x00A1E9DD` and
`0x00A1F3C0..0x00A1F560` for the scheduler, `0x0061BE00..0x0061C050` and
`0x0061C790..0x0061C99A` for the actor, `0x0060EBC0..0x0060EC40`,
`0x00611810..0x00611886` for the actor listener, `0x0063D520..0x0063D9C0` and
`0x0063E310..0x0063E520` for the listener instances, and
`0x00A06DA0..0x00A0703F` with `0x00832C00..0x00832CF0` for the schedule
listener.

Read the dword cells of tables `0x00FBEB1C`, `0x00FBEB10`, `0x00FBE480`,
`0x00FBDF3C`, `0x00FBDF70`, `0x00FB7A84`, `0x00FEF2B0`, `0x00FEF314`,
`0x00FBEAAC`, `0x00FBE8AC`, `0x00FBE488`, `0x00FBE5A8`, `0x00FBE7A8`,
`0x00FBEA00`, `0x010942E4` and `0x01097A54`, the five cells of the jump table
`0x00A1D308`, and the strings
at `0x00FB70E4`, `0x00FB70EC`, `0x00FB70F0`, `0x00FBD6BC` and `0x00FBD6C8`.
Search `.text` for `E8` calls to `0x006355F0`, `0x00635690` and `0x00634820`
to recover the caller lists.

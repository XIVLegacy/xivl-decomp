# Cut::Plugins motion, label, constraint and position clips

This page records twelve engine clip classes of
`SQEX::CDev::Engine::Cut::Plugins` and the motion listener interface that one
of them calls. For each class it gives the vtable slots that differ from
`ClipBase`, the record fields the class reads, the listener slot it calls with
its arguments, and what its end method undoes. The record D, the shared header
and the base slots are those of the
[clip layout](cut-scheduler-clip-layout.md#clip-records) and the
[first payloads page](cut-scheduler-clip-payloads.md#record-header-words).
Begin, update, end and the phase word are on the
[clip timing page](cut-scheduler-clip-timing.md).

Two words of the shared header carry a sign. The start tick at
`D+0x04` is an `s32`: base slot 7 `0x00A21070` returns the dword, and the
start walk compares the scheduler tick with it as a signed value (`cmp` at
`0x00A1D496`, `jl` at `0x00A1D498`). The `s16` at `D+0x08` is the track
index: base slot 22 `0x00A21190` returns it sign-extended, and the walk passes
it to the gate `0x00A26B00` at `0x00A1D478`, which tests it against the
`@TRK` table as the
[begin gate section](cut-track-gate-random-and-register-clips.md#begin-gate)
records. None of the twelve classes overrides slot 7 or slot 22.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. All addresses are VA. Values are little-endian.

Producing tools: `llvm-objdump -d --x86-asm-syntax=intel` over the cited
ranges of that file, and Python standard-library reads of the file-backed PE
sections for vtable words, RTTI names, strings and constants, with VA to file
offset taken from the section table. Class names are the RTTI type descriptor
names reached from the word before each vtable. The Japanese log literals are
decoded as code page 932 and given here as English glosses. Everything is
static. Nothing here was observed in a running client, and no install record
was read for this page.

S is the scheduler object, C the context passed to slot 1, and "record" in
"actor record" is the object that `0x00A1FFA0(C, ordinal)` returns. "Holder"
is the listener holder at clip +0x24 of the
[listener table](cut-scheduler-light-shadow-clips.md#listeners).

## Verdict

| Claim | Tier |
| --- | --- |
| The slot differences against `ClipBase` `0x01097E64` in [Slot table](#slot-table) | STATIC |
| The holder returns the motion listener from slot 11, the resource listener from slot 12, the schedule listener from slot 7 and the BG listener from slot 0 | STATIC |
| `MotionClip_` is the only class here that calls `ICutMotionListener`, through slots 11, 12 and 13 | STATIC |
| `MotionLabelClip` reads no record field, and no code references its type descriptor or its key literal outside construction and registration | STATIC |
| `TextLabelClip` logs the inline text at `D+0x14` and has no other effect except an abort | STATIC |
| `MotionEndBlendClip` reads one clip index and no time field | STATIC |
| With `RaptureMotionClip` as the target, the `MotionEndBlendClip` test is never satisfied | UNPROVED |
| `ConstrainClip` passes a record string to virtual `+0x54` of its own actor's object and calls virtual `+0xC0` of the other actor's object with the result | STATIC |
| The actor of `s32(D+0x10)` is the constrained one and the clip's own actor supplies the parent node | INFERRED |
| `UnconstrainClip` passes no transform and neither class has an end method | STATIC |
| `SetGlobalPosClip` writes the scheduler origin at `S+0x10` and `S+0x20` | STATIC |
| `S+0x20` is the origin translation and `S+0x10` its rotation angles | INFERRED |
| `IKTargetClip` reaches the IK groups of its own actor through character listener slot 37, which stores a weight and a target position in group members with type code 2, 3 or 8 | STATIC |
| The engine `IKTargetLimitClip` reaches one member with type code 2, a `LookAtIKObject`, through character listener slot 40, which stores its four range limits | STATIC |
| Neither clip writes to a foot fixation, foot placement, hip adjustment or ragdoll object | STATIC |
| `FootSeOnOffClip` calls character listener slot 20, whose body is a bare return | STATIC |
| `FrameSyncClip` holds phase 1 for a frame count times the ticks per frame | STATIC |
| `EndSubScheduleClip` stops the child scheduler of a `ScheduleActor` in slot 4, not in slot 1 | STATIC |
| What steps the child scheduler between `StartSubScheduleClip` and `EndSubScheduleClip` | UNPROVED |

## Registration

The base registrar `0x00A4C2A0` inserts every key below through `0x0063F710`.
The Insert columns give the instruction that stores the key literal ahead of
that call.
The global registrar `0x00A4CDB0` inserts the marked ones a second time into
the registry of the singleton `0x00A65600` returns.

| Key literal | Insert | Factory | Constructor | Global insert |
| --- | --- | --- | --- | --- |
| `MotionClip_` `0x0109B2E8` | `0x00A4CD8D` | `0x00A4FB00` | `0x00DF7940` | `0x00A4D40E` |
| `MotionLabelClip` `0x0109B6F0` | `0x00A4C5F2` | `0x00A4E130` | `0x00DEC4E0` | `0x00A4D05D` |
| `TextLabelClip` `0x0109B6E0` | `0x00A4C613` | `0x00A4E1A0` | `0x00DEC5C0` | none |
| `MotionEndBlendClip` `0x0109B634` | `0x00A4C75D` | `0x00A4E600` | `0x00DEED70` | `0x00A4D129` |
| `ConstrainClip` `0x0109B5C8` | `0x00A4C844` | `0x00A4E910` | `0x00DEF7F0` | none |
| `UnconstrainClip` `0x0109B5B8` | `0x00A4C865` | `0x00A4E980` | `0x00DEFB20` | none |
| `SetGlobalPosClip` `0x0109B414` | `0x00A4CB5C` | `0x00A4F390` | `0x00DF5580` | none |
| `IKTargetClip` `0x0109B428` | `0x00A4CB3B` | `0x00A4F320` | `0x00DF4E00` | `0x00A4D2AF` |
| `IKTargetLimitClip` `0x0109B3EC` | `0x00A4CB9E` | `0x00A4F470` | `0x00DF5CD0` | `0x00A4D2FD` |
| `FootSeOnOffClip` `0x0109B554` | `0x00A4C91F` | `0x00A4EC20` | `0x00DF10B0` | none |
| `FrameSyncClip` `0x0109B7D8` | `0x00A4C3C1` | `0x0063C600` | `0x00A10290` | `0x00A4CE92` |
| `StartSubScheduleClip` `0x0109B67C` | `0x00A4C6D9` | `0x00A4E440` | `0x00DED8B0` | none |
| `EndSubScheduleClip` `0x0109B668` | `0x00A4C6FA` | `0x00A4E4B0` | `0x00DED970` | none |

Two keys are inserted again by application code. `FrameSyncClip` literal
`0x00FBD6AC` goes in at `0x00637867` with the same factory `0x0063C600`, so the
class does not change. `IKTargetLimitClip` literals `0x00FBD260` and
`0x00FBD5D8` go in at `0x00636D6B` and `0x0063740C`, each after an erase
through `0x0063F920`, with factory `0x0063C2A0`. That factory calls constructor
`0x00830030`, which installs vtable `0x01034674`,
`Application::Scene::Cut::Clip::RaptureIKTargetLimitClip`. It replaces slots 0,
1, 3 and 29 of the engine class with `0x008307A0`, `0x00830170`, `0x008300F0`
and `0x00830020`. Those bodies are on the
[Rapture clips page](rapture-facial-physics-chara-clips.md#raptureiktargetlimitclip).

The [census table](cut-scheduler-clip-class-census.csv) of the
[clip class census](cut-scheduler-clip-class-census.md) lists four of
these keys: ConstrainClip, UnconstrainClip, `MotionClip_` and FootSeOnOffClip.
The other nine have no row there. That census does not select schedulers
through a block or directory walk. Its parser scans the bytes of each whole
file below `client/cut` for the `SEDB` signature, so a scheduler inside a
nested `@RES` directory is counted the same as one at the top level of its
file. The record figures this page quotes from the table have that reach.
The [motion control block class table](acb-mcb-container-layouts.md#clip-classes),
built by the same kind of signature scan, lists the key `IKTargetLimitClip`
and does not list `IKTargetClip`.

## Slot table

Each primary vtable has 42 slots except `IKTargetClip`, which has 43. The
table lists every slot whose word differs from `ClipBase` `0x01097E64`. Slot 0
is the destructor entry in every class. Slot 1 is begin, slot 2 update,
slots 3 and 4 the two end methods, slot 8 the end tick and slot 29 an address
relative to D.

| Class | Vtable | 1 | 2 | 3 | 4 | 8 | 29 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `MotionClip_` | `0x01139C84` | `0x00DF7A90` | `0x00DF78C0` | `0x00DF78E0` | `0x00DF7A20` | `0x00DF7A10` | `0x00DEFC20`, D+0x18 |
| `MotionLabelClip` | `0x01135454` | `0x00DEC490` | `0x00DEC4B0` | `0x00DEC4C0` | `0x00DEC4D0` | base | `0x00813000`, D+0x28 |
| `TextLabelClip` | `0x011355C4` | `0x00DEC610` | `0x00DEC580` | `0x00DEC590` | `0x00DEC5A0` | `0x00DEC5B0` | `0x00830580`, D+0x38 |
| `MotionEndBlendClip` | `0x01136184` | `0x00DEED50` | `0x00DEEDC0` | base | base | base | `0x00823CE0`, D+0x14 |
| `ConstrainClip` | `0x01136954` | `0x00DEF8A0` | base | base | base | base | `0x00DEF880`, variable |
| `UnconstrainClip` | `0x01136B3C` | `0x00DEFB70` | base | base | base | base | `0x00DEFC20`, D+0x18 |
| `SetGlobalPosClip` | `0x01138E94` | `0x00DF55D0` | base | base | base | base | `0x00DF5A10`, D+0x48 |
| `IKTargetClip` | `0x01138CE4` | `0x00DF4E30` | `0x00DF4F90` | `0x00DF4D10` | `0x00DF4D50` | `0x00DF4D40` | `0x00DF4DB0`, variable |
| `IKTargetLimitClip` | `0x011391E4` | `0x00DF5D20` | base | base | base | base | `0x00DF5CC0`, D+0x38 |
| `FootSeOnOffClip` | `0x0113755C` | `0x00DF1100` | base | base | base | base | `0x00823CE0`, D+0x14 |
| `FrameSyncClip` | `0x010961BC` | `0x00A102E0` | `0x00A10260` | base | base | base | `0x00DEFC20`, D+0x18 |
| `EndSubScheduleClip` | `0x01135DB4` | base | base | base | `0x00DED930` | base | `0x00821050`, D+0x10 |

The slot 2, 3 and 4 entries of `MotionLabelClip` and `TextLabelClip`, slot 3
of `MotionClip_` and slot 3 of `IKTargetClip` are single jumps to the base
methods `0x00A20F90`, `0x00A21000` and `0x00A21010`. `IKTargetClip` slot 42 is
`0x00DF5050`.

The destructors read here install the vtable of a
`Scheduler::BaseClipImpl<..._CLIP_DATA>` instance before the base destructor
`0x00A212B0`. The template arguments are `MOTION_CLIP_DATA_` (`0x01139BC4`),
`MOTIONLABEL_CLIP_DATA` (`0x0113539C`), `MESSAGE_CLIP_DATA` (`0x0113550C`, for
`TextLabelClip`), `MOTIONENDBLEND_CLIP_DATA` (`0x011360CC`),
`FOOTSEONOFF_CLIP_DATA` (`0x011374A4`), `IKTARGET_CLIP_DATA` (`0x01138C2C`),
`FRAMESYNC_CLIP_DATA` (`0x01096104`) and, for `EndSubScheduleClip` and
`StartSubScheduleClip`, the shared `BASE_CLIP_DATA` (`0x01133DE4`).

## Listener holder slots

The holder builder at `0x006357E7..0x0063585B` copies listener pointers from
the instance set into the holder, and the holder accessors of vtable
`0x00FBEAAC` each return one of them. The instance set is filled by
`0x0063D520` and `0x0063E310`. Reading the three together gives these rows in
addition to the ones on the
[light and shadow page](cut-scheduler-light-shadow-clips.md#listeners):

| Holder slot | Instance field | Constructor | Listener vtable |
| ---: | --- | --- | --- |
| 0 (`+0x00`) | +0x04 | `0x0063CAA0` | `CutBGListener` `0x00FBE690` |
| 7 (`+0x1C`) | +0x38 | `0x0063DF90` | `RaptureCutScheduleListener` `0x00FBEA00` |
| 11 (`+0x2C`) | +0x28 | `0x0063D190` | `CutMotionListener` `0x00FBE7DC` |
| 12 (`+0x30`) | +0x3C | `0x0063E070` | `RaptureCutResourceListener` `0x00FBEA34` |

No class named `RaptureCutMotionListener` has a type descriptor in the image,
and the only instructions that carry the `CutMotionListener` vtable address
are in its constructor `0x0063D190` and its slot 14 body `0x0063D1F0`
(`0x0063D1C5`, `0x0063D218`).

## ICutMotionListener

`ICutMotionListener` vtable `0x00FBE5DC` has 15 slots. Slots 0 to 13 are the
pure call stub `0x009D364D` and slot 14 is the deleting destructor
`0x0063C9F0`. The concrete `Listeners::CutMotionListener` table `0x00FBE7DC`
fills them with `0x00A07050`, `0x00A07070`, `0x00A070B0`, `0x00A07100`,
`0x00A07120`, `0x00A07140`, `0x00A07160`, `0x00A071A0`, `0x00A071C0`,
`0x00A07260`, `0x00A07280`, `0x00A072D0`, `0x00A07320`, `0x00A07370` and the
destructor `0x0063D1F0`.

The three slots that `MotionClip_` calls share one chain. Each calls slot 23
(`+0x5C`) of the actor record, then virtual `+0x11C` of that result and
virtual `+0x150` of the next, and uses the last object, called M below.

| Slot | Body | Arguments after `this` | Call on M |
| ---: | --- | --- | --- |
| 11 | `0x00A072D0` | clip, actor record, resource | virtual `+0x04` with the resource. Returns its result, or -1 when record slot 23 is null. |
| 12 | `0x00A07320` | clip, actor record, handle, dword | virtual `+0x0C` with the handle and the dword. |
| 13 | `0x00A07370` | clip, actor record, handle | virtual `+0x08` with the handle. |

Slots 1, 2 and 10 walk the same chain to virtuals `+0x0C`, `+0x18` and
`+0x38` of M. Slots 3, 4 and 5 call virtuals `+0x24`, `+0x28` and `+0x10` of
the object at +0x1D4 of their third stack argument. Their callers were not
traced.
The classes behind M belong to the motion system and are not described here.

## MotionClip_

The constructor `0x00DF7940` installs the primary vtable `0x01139C84`, the
offset 8 table `0x01139C7C` and, at clip +0x38, the two slot table
`0x01139C70`. The table at +0x38 overrides
`Scheduler::IScheduleActorEventListener` `0x01139BAC`. Its slot 0 `0x00DF7C90`
and the single slot of `0x01139C7C`, `0x00DF7C80`, adjust `this` by 0x38 and by
8 and jump to the primary slot 0 body `0x00DF7CA0`, which calls the destructor
`0x00DF7990`. Its slot 1 is `0x00DF78F0`.

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `D+0x03` | 1 | actor ordinal | `0x00DF7B39`, `0x00DF7A37` |
| `D+0x10` | 4 | `u32` end tick, returned by slot 8 | `0x00DF7A10` |
| `D+0x14` | 4 | `s32` resource index | `0x00DF7AD5` |

| Clip field | Meaning in the code |
| --- | --- |
| +0x3C | Handle from listener slot 11, -1 when none |
| +0x40 | Counter. Slot 1 clears it and slot 2 adds 1 after the base update (`0x00DF78CD`) |
| +0x44 | The actor record the event table was registered on |
| +0x48 | Byte set by the event callback |

Slot 1 (`0x00DF7A90`) runs the base begin, resets the four fields and asks
holder slot 12 for the resource listener. A null resource listener ends slot 1
there. A negative index logs the literal at
`0x01139D2C` (`[WARNING][MotionClip_]`, gloss "invalid Resource",
`index=%d`) and calls slot 18 with 1, the abort route. Otherwise it resolves
the resource exactly as CameraClip does: `0x00A20040`, then its slot 4 and slot
3 with the index, then slot 2 (`+0x08`) of the resource listener with the clip,
the actor record, the reference, the name and the dword
(`0x00DF7B45..0x00DF7B96`). That path is described under
[Resource index and name table](cut-scheduler-clip-layout.md#resource-index-and-name-table).
A null resource or a null motion listener ends slot 1 with no further call.

With both present it calls, in order (`0x00DF7BA0..0x00DF7BE1`):

1. Motion listener slot 11 with the clip, the actor record and the resource.
   The result is stored at clip +0x3C.
2. Motion listener slot 12 with the clip, the actor record, that handle and 0.
3. Virtual `+0x14` of the actor record with clip +0x38, after storing the
   record at clip +0x44.

Slot 4 (`0x00DF7A20`) runs the base method. When the byte at clip +0x48 is 0
and the motion listener exists, it calls listener slot 13 with the clip, the
actor record and the handle when the handle is not -1, sets the handle to -1,
and, when clip +0x44 is not null, calls virtual `+0x18` of the record there
with clip +0x38.

The event callback `0x00DF78F0` takes one argument. When the byte at clip
+0x48 is 0 and the motion listener exists, it calls listener slot 13 with the
clip, that argument and the handle when the handle is not -1, sets the handle
to -1, sets the byte to 1 and calls `0x00A21240`, which stores the slot 8
result at clip +0x28, the elapsed ticks.

INFERRED: slot 11 adds a motion resource to the actor's motion object and
returns its handle, slot 12 starts it, slot 13 removes it, and the callback is
an actor event that releases the motion before the clip ends. The sender of
that event was not traced. The destructor `0x00DF7990` repeats the virtual
`+0x18` call when clip +0x44 is set.

## MotionLabelClip

Slot 1 (`0x00DEC490`) runs the base begin and clears the byte at clip +0x38.
It reads nothing from D. Slots 2, 3 and 4 are the base methods. Slot 29
returns D+0x28, so the template data spans 0x18 bytes from `D+0x10`, whose
layout is UNKNOWN because no instruction of the class reads it.

Two searches over the code section found no other consumer. The type
descriptor `0x0131E8C4` has no code reference, so no `dynamic_cast` targets
the class. The key literal `0x0109B6F0` is referenced only by the two
registration sites. A reader that selects records by `@CCPT` ordinal or walks
D directly would not show up in either search.

## TextLabelClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `D+0x03` | 1 | actor ordinal | `0x00DEC650` |
| `D+0x10` | 4 | `u32` end tick, returned by slot 8 | `0x00DEC5B0` |
| `D+0x14` | up to 0x20 | NUL-terminated text | `0x00DEC6B1` |
| `D+0x34` | 4 | `u32`, placeholder name flags | `0x00DEC63A`, `0x00DEC674` |

Slot 1 (`0x00DEC610`) runs the base begin and clears the byte at clip +0x38.
When the class key entry byte `u8(key+4)` is at least 2, `u32(D+0x34)` is
nonzero and holder slot 12 returns a resource listener, it calls listener slot
4 (`+0x10`) with the clip, the actor record, an empty string, the address of
a zero dword and `u32(D+0x34)`. The body of that slot in both resource listener tables,
`0x00A07760`, returns its last argument AND 1. A zero result calls slot 18
with 1 and returns.

In every other case slot 1 formats `[MESSAGE CLIP] %s` (`0x0113566C`) with the
text at `D+0x14` through `0x00DC42FD` with the size argument 0x3F, copies the
result through the two log formatting calls `0x009D4F9F` and `0x009D4BB4` that
the other log sites on this page use, and passes that buffer with the argument
2 to the function pointer at `0x012651B4`.

The text is therefore inline, it is not an index into the String table, and
its only reader in this class is this log call. With a key entry byte of 2 or more, a flags
word that is nonzero with bit 0 clear aborts the clip without the log.

## MotionEndBlendClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `D+0x10` | 2 | `s16` index of another clip | `0x00DEEDD1` |

Slot 1 (`0x00DEED50`) is the base begin plus a clear of the byte at clip
+0x38. Slot 2 (`0x00DEEDC0`) runs the base update and looks the clip up
through `0x00A1FFB0`. When it exists, slot 2 takes the address of that clip
plus 0x38 as an object with no type check, calls its slot 13 (`+0x34`), and
when the result is 1 calls its slot 38 (`+0x98`) with the arguments 0, 1 and 1
(`0x00DEEDE1..0x00DEEE01`).

Slot 29 returns D+0x14, so the record carries no blend time and no unit
question arises on the clip side.

Both motion clip classes place an `ISceneObject::IMccObject` table at +0x38.

| Target class | Table at +0x38 | Slot 13 | Slot 38 |
| --- | --- | --- | --- |
| Engine `MotionClip` (constructor `0x00DE8B90`) | `0x011347EC` | `0x00CB1C80`, the dword at clip +0x44 | `0x00DE9590`, virtual `+0x64` of the object at clip +0x3C |
| `RaptureMotionClip` | `0x01033724` | `0x00A29AA0`, the dword at clip +0x48 | `0x0082F790`, virtual `+0x64` of the object at clip +0x3C |

The engine class stores 1 in its dword at `0x00DE911A`. In the
`RaptureMotionClip` bodies `0x0082EFF0..0x0082FAE0` the only stores to clip
+0x48 through the clip register are 0 (`0x0082EFF2`, `0x0082F16B`) and 3
(`0x0082F5DB`). UNPROVED: with the Rapture class registered under
`MotionClip`, as the [first payloads page](cut-scheduler-clip-payloads.md)
records for the cut player, the test never passes. A store through another
register or from the object at clip +0x3C was not excluded.

## ConstrainClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `D+0x03` | 1 | actor ordinal A | `0x00DEF925` |
| `D+0x10` | 4 | `s32` actor ordinal B | `0x00DEF8D1`, `0x00DEF932` |
| `D+0x14` | 12 | three `f32`, vector 1 | `0x00DEF9DC` |
| `D+0x20` | 12 | three `f32`, vector 2 | `0x00DEFA1A` |
| `D+0x38` | 1 | `u8` name selector | `0x00DEF942` |
| `D+0x3C` | 4 | `u32` n1, byte length of the first string area | `0x00DEF957` |
| `D+0x40` | n1 | first string | `0x00DEF96C` |
| `D+0x40+n1` | 4 | `u32` n2 | `0x00DEF886` |
| `D+0x44+n1` | n2 | second string | `0x00DEF95D` |

Slot 29 (`0x00DEF880`) returns `D + 0x44 + n1 + n2`. The bytes from `D+0x2C`
to `D+0x37` are not read.

Slot 1 (`0x00DEF8A0`) runs the base begin and takes the character listener
from holder slot 9. A negative `s32(D+0x10)` logs the literal at `0x01136A34`
(gloss "the actor to constrain does not exist") and returns. Otherwise:

1. It resolves record A from `u8(D+3)` and record B from `s32(D+0x10)`.
2. It calls character listener slot 42 (`+0xA8`, `0x00A083E0`) with the clip,
   record A and one string: the first string when `u8(D+0x38)` is nonzero, the
   second when it is 0. The listener calls virtual `+0x54` of the record A
   slot 23 object with that string and returns the result, or -1 when slot 23
   is null.
3. A negative result logs the literal at `0x011369FC` (gloss "invalid
   hierarchy ID", then `%d : "%s" / "%s"`) with the result, the second string
   and the first string, and returns.
4. It calls character listener slot 1 (`+0x04`, `0x00A07B30`) with the clip,
   record A, record B, the node result, vector 1 and vector 2. Each vector is
   passed by address as four floats with a fourth component of 1.0
   (`0x00F54F70`).

Listener slot 1 requires the slot 23 object of both records. It then calls
virtual `+0xC0` of the record B object with the record A object, the node
result and the two vectors (`0x00A07BDD..0x00A07C03`).

The node is looked up on A and the method runs on B. INFERRED: B is attached
to the named node of A, vector 1 is a position offset and vector 2 a rotation.
The roles of the two vectors and the meaning of the two strings were not
traced past the `+0xC0` call. The character listener table in a cut,
`0x00FBE8BC`, holds the engine bodies in slots 1, 2 and 42.

Slots 2, 3, 4 and 8 are the base methods, so the clip has a duration of 0 and
nothing is undone when it ends.

## UnconstrainClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `D+0x10` | 2 | `s16`, tested for a negative value only | `0x00DEFB9D` |
| `D+0x14` | 4 | `s32` actor ordinal | `0x00DEFBF3` |

Slot 1 (`0x00DEFB70`) runs the base begin and takes the character listener. A
negative `s16(D+0x10)` logs the literal at `0x01136C30` (gloss "the clip to
unconstrain does not exist"), and a negative `s32(D+0x14)` logs the literal at
`0x01136BE8` (gloss "the actor to unconstrain does not exist"). Otherwise it
resolves the record of `s32(D+0x14)` and calls character listener slot 2
(`+0x08`, `0x00A07C10`) with the clip and the record. The listener calls
virtual `+0xC4` of the record's slot 23 object with no argument.

The word at `D+0x10` is not used as an index. The actor ordinal comes from
`D+0x14` and not from the header byte `D+3`. The clip passes no transform, so
whether the earlier transform returns is decided inside the `+0xC4` method,
which was not traced. The call is made on the object role that
`ConstrainClip` calls `+0xC0` on.

## SetGlobalPosClip

Slot 1 (`0x00DF55D0`) runs the base begin and takes the BG listener from
holder slot 0 and the schedule listener from holder slot 7. When either is
null it returns. It starts from position P = 0, rotation R = 0 and scale
Sc = (1, 1, 1), each with a fourth component that the code sets to 1.0 where a
record value is copied. The class key entry byte `u8(key+4)` selects the
layout.

| Key byte | Condition | P | R | Sc |
| ---: | --- | --- | --- | --- |
| 0 | always | `D+0x14` | `D+0x20` when `u8(D+0x11)` is nonzero | `D+0x2C` when `u8(D+0x12)` is nonzero |
| 1 | `u8(D+0x13)` is 0 | as key byte 0 | as key byte 0 | as key byte 0 |
| 1 | `u8(D+0x13)` is nonzero | from the layout instance named by `u16(D+0x14)` and `D+0x18` | same | same |
| 2 and above | `u8(D+0x13)` is 0 | `D+0x24` plus `D+0x14` | `D+0x30` when `u8(D+0x11)` is nonzero | `D+0x3C` when `u8(D+0x12)` is nonzero |
| 2 and above | `u8(D+0x13)` is nonzero | from the layout instance named by `u16(D+0x24)` and `D+0x28`, plus `D+0x14` | from the instance | from the instance |

Each vector is three `f32`. Slot 29 returns D+0x48, the end of the layout for
key byte 2.

The instance path reads the `u16` as an index for `0x00A20080`, the String
table lookup of the
[first payloads page](cut-scheduler-clip-payloads.md#rapturephysicslookatclip).
An index of `0xFFFF` writes the four zero floats that `0x0042E830` returns to
P. A null string skips the listener call.
Otherwise the clip calls BG listener slot 5 (`+0x14`, `0x00A05200`) with the
clip, the actor record, the address of the 16 bytes at `D+0x18` or `D+0x28`,
the string and the three output vectors. The listener calls
`0x00A94E90` with the 16 byte name and the string. That routine walks a list
taken from the object `0x00A886E0` returns, compares the first 16 bytes of
each entry's name area with `0x009D5475`, and asks the matching entry's
virtual `+0xF4` for the string. The listener then fills P, R and Sc from
virtuals `+0x58`, `+0x64` and `+0x70` of the result. A failed lookup logs the
literal at `0x010944B0` (gloss "Laytout: failed to get InstanceObject", spelt
as in the image).

The clip then builds one matrix from P, R and Sc through `0x00430430`,
`0x0062DDC0`, `0x00430350` and two calls of `0x0042EDB0`, and calls schedule
listener slot 10 (`+0x28`) with the clip, the actor record, S from
`0x00A20070` and the matrix (`0x00DF58D0..0x00DF594B`). Slot 10 of the cut
table is the engine body `0x00A07030`, which calls `0x00A1DC50` on S with the
matrix. That routine copies the four floats at matrix +0x30 to `S+0x20` and
stores the four floats that `0x00823740` derives from the matrix at `S+0x10`
(`0x00A1DC95`, `0x00A1DCCE`). `0x00823740` calls the helper `0x009DAEBA`
twice (`0x0082380F`, `0x00823846`). That helper is a jump to `0x009ECA10` with
the table `0x012EBB80` in `edx`, and its identity was not established here.

So the clip does not move an actor. It replaces the scheduler origin, the pair
that [SetPosClip](cut-scheduler-clip-payloads.md#setposclip) and the other
position clips convert through. The actor record is passed along and is not
used by `0x00A07030`. INFERRED: `S+0x20` is the origin translation and `S+0x10`
its rotation as angles, and the record or the layout instance supplies them in
the frame the layout uses, which is the world frame. The angle unit of R was
not traced. `0x00A1DC50` has one other caller, at `0x00A03DA5`.

Slots 2, 3, 4 and 8 are the base methods. The origin stays as written when
the clip ends.

## IKTargetClip

This section follows the clip through the character listener to the fields
it writes. The solvers that read those fields are not described.

Slot 42 (`0x00DF5050`) fills a 0x24 byte target block from D. Slot 1 and slot
2 pass clip +0x38 as that block.

| Block offset | Source |
| --- | --- |
| +0x00 | `f32(D+0x20)` |
| +0x04 | Result of character listener slot 41 (`+0xA4`, `0x00A08370`) for the clip's own actor record and the second name, or -1 with no second name |
| +0x08 | `u8(D+0x28)`, the target type |
| +0x09 | low byte of `s32(D+0x24)`, the target actor ordinal, for type 1 or 2 |
| +0x0C | Result of character listener slot 42 for the target actor record and the first name, for type 1 or 2 |
| +0x10 | `f32` triple `D+0x14`, fourth component 1.0 |
| +0x20 | 0 |

With a class key entry byte of 1 the two names are inline: a length byte at
`D+0x2C` followed by the first name, present only for type 1 or 2, then a
length byte and the second name. With any other key byte they are String
table indexes, `s16(D+0x2C)` and `s16(D+0x2E)`, and a negative second index
gives -1. Slot 29 (`0x00DF4DB0`) splits on the same key byte and rounds the end
up to four bytes. On the inline side it counts the first name when
`u8(D+0x28)` is nonzero, where slot 42 tests for 1 or 2.

Slot 1 (`0x00DF4E30`) needs slot 7 of the actor record to be true and a
character listener. After slot 42, a nonzero type with a negative ordinal
byte or a negative node result logs the literal at `0x01138D90` (gloss "the
target has an error") and calls slot 18 with 1. Otherwise it calls character
listener slot 37 (`+0x94`, `0x00A09050`) with the clip, the actor record, the
target actor record or null, the block and a matrix taken from S through
`0x00A1DCE0` and `0x0061F0F0`. When `u8(D+0x29)` is nonzero it then calls slot
12 with 2.

Slot 2 (`0x00DF4F90`) repeats that call through listener slot 38 (`+0x98`,
`0x00A08350`), which jumps to slot 37. Slot 8 returns `u32(D+0x10)`. Slot 4
(`0x00DF4D50`) calls listener slot 39 (`+0x9C`) with the clip, the actor record
and the block. That slot is `0x00A08360` in the cut table and in the engine
table `0x01094F44`, and its whole body is `ret 0xc`. No state is restored at
the end by the clip or by that listener.

### What the target reaches

STATIC. Slots 37, 40 and 41 of the cut table `0x00FBE8BC` and of the engine
table `0x01094F44` hold the same bodies, `0x00A09050`, `0x00A09310` and
`0x00A08370`.

Slot 41 needs slot 7 of the actor record, the object P that virtual `+0x12C`
of the record's slot 23 object returns, and a nonnull result of P virtual
`+0x40`. It returns P virtual `+0x0C` for the name, or -1
(`0x00A08370..0x00A083CE`). So block `+0x04` is the index of a physics group
of the clip's own actor, found by name.

Slot 37 (`0x00A09050`) makes the same three tests and keeps the result of P
virtual `+0x40`, the controller. It then:

1. Builds a position. For type 0 it passes the triple at block `+0x10`
   through `0x00430430` and `0x0042EDB0` with the matrix argument
   (`0x00A090B2..0x00A0916B`). For another type with a target record it calls
   virtual `+0x64` of the target's slot 23 object with the node at block
   `+0x0C`, passes the result to `0x0061F0F0` and adds the triple to three
   floats of the output (`0x00A09180..0x00A09210`).
2. For a group index of 0 or more, requires `0x00AC9BD0` to return 7 for that
   index. Another value logs the literal at `0x010950C4` (gloss "the specified
   IK group is invalid", `phyindex=%d`). Otherwise it calls
   `0x00AC99B0(index, f32(block+0x00))` and `0x00AC9980(index, position)`
   (`0x00A0927E..0x00A092A7`).
3. For a negative group index, makes the same two calls for every index below
   the element count of the vector at controller `+0x18` whose kind is 7
   (`0x00A09221..0x00A09273`).

`0x00AC9BD0` returns the dword at `+4` of the group object, and 7 is the kind
of an IK group. The two setters and the members they write are recorded under
[IK constraints](../actor/chara-look-at-consumers.md#ik-constraints): the
weight goes to a member with type code 2 or 3, and the position to a member
with type code 2, 3 or 8. Those codes are `LookAtIKObject`,
`ConstraintDirectionIKObject` and `TwoJointIKObject`. The setters skip every
other member.

So `f32(D+0x20)` is a weight and the target is a position for the look-at,
direction constraint and two joint members of the named group, or of every IK
group when the record names none. The consumer of the two fields is the step
of each member, which for the look-at object is on the
[look-at page](../actor/look-at-ik-record-and-solver.md).

Relation to the leg IK finding. The
[foot placement and hip IK page](../actor/foot-placement-and-hip-ik.md) finds
that the skeleton loader builds no `FootPlacementIKObject` and no
`HipAdjustmentIKObject`, and that no statically visible code constructs a
`RagdollInstance`. `IKTargetClip` does not depend on any of them. Slot 5
(`+0x14`) of `FootFixationIKObject` (vtable `0x010A90C4`),
`FootPlacementIKObject` (`0x010A9088`) and `HipAdjustmentIKObject`
(`0x010A9230`) returns 5, 4 and 0 (`0x005D29B0`, `0x00602600`,
`0x00AB7340`), so the two setters write nothing to a leg IK member. A ragdoll
group is not kind 7 and fails the kind test.

No installed record of this class is known. The key has no row in the census
table and none in the motion control block class table, as
[Registration](#registration) notes.

## IKTargetLimitClip

The engine slot 1 (`0x00DF5D20`) needs slot 7 of the actor record and a
character listener. It resolves two String table names from `s16(D+0x14)` and
`s16(D+0x16)` and returns unless both exist and are not empty. It multiplies
the six `f32` at `D+0x18` to `D+0x2C` by 180.0 (`0x00F62F40`) and divides by
the double at `0x00F62F48`, 3.1415927410125732. With `u8(D+0x10)` zero or
`s8(D+0x11)` zero it calls character listener slot 40 (`+0xA0`, `0x00A09310`)
with the clip, the actor record, the descriptor, 0 and 0. Otherwise it
allocates `s8(D+0x11)` entries of 0x84 bytes, fills each from a 0x64 byte
record entry starting at `D+0x34` (an `s16` String table index and 24 `f32`),
and passes the count and the array to the same slot.

The six floats are f0 to f5 in record order below.

### What the limit reaches

STATIC. Listener slot 40 (`0x00A09310`) makes the three tests of slot 37 and
returns unless both names of the descriptor are present and not empty. Then:

1. P virtual `+0x0C` resolves the first name to a group index. A negative
   result logs the literal at `0x01095094` (gloss "physics group not found",
   `name=%s`). A null group at that index of the controller array at `+0x08`
   logs the literal at `0x01095140` (gloss "failed to get the IK instance").
2. `0x00ACB1B0` on the group resolves the second name to a member index. A
   negative result logs the literal at `0x010950F8` (gloss "failed to get the
   IK object").
3. It forms `f0 + f4`, `f1 + f4`, `f3 + f5` and `f2 + f5` from the scaled
   floats and calls `0x00AC9AA0(group, member, vector)`
   (`0x00A0948A..0x00A09501`).
4. For each array entry with a name, `0x00ACB240` on the group resolves the
   name to a row index, and the slot calls
   `0x00AC9AD0(group, member, row, vectors, 0.16666667)` (`0x00FE818C`) with
   the eight vectors of the entry (`0x00A0952B..0x00A09646`).

`0x00AC9AA0` requires the dword at group `+4` to be 7 and calls `0x00ACB330`,
which requires slot 5 of the member to return 2, multiplies the four values
by 0.017453292 (`0x010A90FC`) and passes them to `0x00AE9E30` on the member.
With byte `O+8` zero that routine stores them, each times 57.295776
(`0x010A978C`), at `O+0xB4`, `O+0xB8`, `O+0xBC` and `O+0xC0`
(`0x00AE9E39..0x00AE9E81`). Those are the range fields of the
[look-at record map](../actor/look-at-ik-record-and-solver.md#record-to-object-field-map),
and the goal clamp that reads them is under
[look-at additions](../actor/foot-placement-and-hip-ik.md#look-at-additions).
`0x00AC9AD0` reaches `0x00ACB3A0`, which has the same type code test, scales
the first three components of each vector by 0.017453292 and calls
`0x00AE9220` on the member. That routine was not read past its entry.

So the first name is a physics group and the second a member of it. `D+0x18`
and `D+0x1C` set the vertical range, `D+0x24` and `D+0x20` the horizontal
range, `D+0x28` is added to both vertical limits and `D+0x2C` to both
horizontal ones. The receiver is a `LookAtIKObject`, slot 5 `0x00B8D680` of
vtable `0x010A92E4`, and the look-at solver consumes the limit.

Relation to the leg IK finding. The limit does not reach a foot placement,
hip adjustment or ragdoll object, the objects that the
[foot placement and hip IK page](../actor/foot-placement-and-hip-ik.md) finds
no static constructor path for. The type code test rejects every member that
is not the look-at object, which the skeleton loader does build. The slot 5
values of the three leg IK classes are under
[What the target reaches](#what-the-target-reaches).

The engine class has no end method, so it never writes the earlier limits
back. The cut registration replaces this class with
`RaptureIKTargetLimitClip`, as [Registration](#registration) records. That
class does not call listener slot 40. It reaches `0x00AC9AA0` and
`0x00AC9AD0` through its own actor object and writes the record range back
after the clip ends, as the
[Rapture clips page](rapture-facial-physics-chara-clips.md#consumer-of-the-entry)
records. With the engine factory erased from both registries, no caller of
listener slot 40 remains among the clip classes read here (INFERRED, on the
erase reading of [Registration](#registration)).

## FootSeOnOffClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `D+0x03` | 1 | actor ordinal | `0x00DF1126` |
| `D+0x10` | 1 | `u8`, passed as `!= 0` | `0x00DF1122` |

Slot 1 (`0x00DF1100`) runs the base begin and calls character listener slot
20 (`+0x50`) with the clip, the actor record and the boolean. Slot 20 is
`0x00A07FC0` in the cut table `0x00FBE8BC` and in the engine table
`0x01094F44`, and its whole body is `ret 0xc`. The clip therefore has no
effect in this image. The cut footstep switch that does act is
[RaptureFootstepOnOffClip](cut-actor-utility-clips.md#rapturefootsteponoffclip).

## FrameSyncClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `D+0x10` | 4 | `s32` frame count | `0x00A102FE` |
| `D+0x14` | 2 | 16 bit span of the draw, zero-extended by the clip and read as `s16` by `0x00A012E0` | `0x00A102F2` |

Slot 1 (`0x00A102E0`) runs the base begin, calls `0x00A012E0` with 0 and the
span, adds the sign-extended 16 bit result to the frame count, multiplies by
the ticks per frame from `0x00A1FFC0` (the dword at `0x012ED240`), stores the
product at clip +0x38 and calls slot 12 with 1. `0x00A012E0` is the bounded
draw described under
[RandomClip](cut-track-gate-random-and-register-clips.md#randomclip).

Slot 2 (`0x00A10260`) runs the base update and calls slot 12 with 0 when the
elapsed ticks from `0x00A210A0` are above clip +0x38.

Phase 1 is the phase that holds the scheduler time, as the
[phase word section](cut-scheduler-clip-timing.md#phase-word) records. The
clip therefore does not align two things. It holds the scheduler time at its
start tick for the frame count plus a draw below the span, measured in ticks
of the clock, and then releases it. The clip reads no actor and calls no
listener.

## EndSubScheduleClip and its pair

Both classes read only the actor ordinal `u8(D+3)` and treat the actor record
as a `Plugins::ScheduleActor` with no type check. `0x00DE73F0` returns the
dword at record +0x60, the state, and the record holds a child scheduler at
+0x68.

`StartSubScheduleClip` (vtable `0x01135CFC`) overrides slot 1 with
`0x00DED870`. After the base begin, a state of 0 calls `0x00DE7630` on the
record with the clip, the holder and C. That routine carries the assert
strings `ScheduleActor::OnEnter` and `.\ScheduleActor.cpp`. It deletes any
earlier child, reads `s32(AD+0x20)` as a resource index, where AD is the
pointer at record +0x04 (a
negative one logs `[WARNING][ScheduleActor]` at `0x01133CD4`), obtains the
resource through slot 2 (`+0x08`) of the resource listener
(`0x00DE7710..0x00DE775E`), the slot `MotionClip_` uses, builds a child
scheduler
through `0x00A25E80` and `0x00A26640`, stores it at record +0x68, sets bit 6
of the byte at child +0x90 and stores 2 in both record +0x60 and record +0x64
(`0x00DE794A..0x00DE7952`). A nonzero state makes the begin do nothing.

`EndSubScheduleClip` keeps the base slot 1. Its slot 4 (`0x00DED930`) runs
the base method and, for a nonzero state, calls `0x00DE75F0` on the record.
That routine calls `0x00A1BCB0` on the child, then the child's virtual
`+0x2C`, deletes it, and clears record +0x68 and record +0x60.

The pairing is by actor ordinal alone: the two clips name the same
`ScheduleActor` record. The stop runs in the second end method of the
`EndSubScheduleClip`, which the scheduler calls when the clip ends (see
[End](cut-scheduler-clip-timing.md#end)). Slot 8 is the base method, so the
duration is 0.

`Plugins::ScheduleActorClip` (vtable `0x01135E6C`) is the third user of the
same record. Its slot 1 (`0x00DED9C0`) sets phase 2. Its slot 2
(`0x00DED9E0`) calls `0x00DE75C0` while both state words are 2, which runs
`0x00A1F3C0` on the child and sets the state to 3 when the dword at child
+0x8C is 4, and it calls `0x00DE75F0` when the state is 3. Its slot 4
(`0x00DEDA40`) calls `0x00DE75F0` for a nonzero state. Neither
`StartSubScheduleClip` nor `EndSubScheduleClip` calls `0x00DE75C0`.

## Open

- The reader of `MotionLabelClip` data, if any, and the layout of its 0x18
  data bytes. No code path that singles the class out was found.
- The writer of the function pointer at `0x012651B4` and what the default
  target `0x00406330` does with a `TextLabelClip` line.
- Whether any path stores 1 in the dword that `MotionEndBlendClip` tests on a
  `RaptureMotionClip`, and what virtual `+0x64` of the object at clip +0x3C
  does with the arguments 0, 1 and 1.
- The bodies of object virtuals `+0x54`, `+0xC0` and `+0xC4` behind
  `ConstrainClip` and `UnconstrainClip`: which side is the parent, the roles
  of the two vectors and the two strings, and whether release restores the
  earlier transform.
- The [census table](cut-scheduler-clip-class-census.csv) lists 20 byte
  records for all three UnconstrainClip records and for three of the 32
  ConstrainClip records. Slot 29 of `UnconstrainClip` and its read of
  `s32(D+0x14)` imply at least 0x18 bytes, and `ConstrainClip` reads through
  `D+0x44`. No
  install record was read here, so what those records hold and what slot 1
  reads past them is not established.
- The angle unit of the `SetGlobalPosClip` rotation, the identity of the
  routines `0x00430430`, `0x0062DDC0`, `0x00430350`, `0x0042EDB0` and
  `0x009DAEBA`, and the
  objects behind `0x00A886E0`. The other caller of `0x00A1DC50`, at
  `0x00A03DA5`, was not read.
- The [actor utility page](cut-actor-utility-clips.md#rapturemoveposclip)
  names `S+0x10` the origin position and `S+0x20` the rotation. The writer
  `0x00A1DC50` stores the matrix translation row at `S+0x20`. The two readings
  were not reconciled.
- The sender of the `IScheduleActorEventListener` callback of `MotionClip_`
  and the bodies behind M virtuals `+0x04`, `+0x08` and `+0x0C`.
- Who advances the child scheduler of a `ScheduleActor` started by
  `StartSubScheduleClip` when no `ScheduleActorClip` runs on the same record.
- The row reader `0x00AE9220` behind `IKTargetLimitClip`, the branch of
  `0x00AE9E30` for a nonzero byte `O+8`, and the steps of the type 3 and
  type 8 members that read the `IKTargetClip` weight and position.
- Whether any path other than the erased engine `IKTargetLimitClip` calls
  character listener slot 40.
- The object sizes passed by the factories were not read.

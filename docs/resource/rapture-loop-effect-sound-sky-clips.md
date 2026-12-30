# Rapture loop, effect, sound and sky clips with their layout twins

This page records slot 1 and the other overridden slots of fourteen
`Application::Scene::Cut::Clip` classes, the `Lay` classes that reuse their
bodies, and the two caster scheduler listeners. `LoopOnOff`, `WaitEnd`,
`EffectLoopOnOff` and `EffectFadeOut` act on another instance of the same
layout unit. `SoundVolume`, `SoundPause` and `ActionKeep` act on the sound
module, a sound slot and the action controller. The sky classes are owned by
the [sky census](sky-celestial-layout-census.md) and only their joins are
recorded here. The record D, the scheduler S and the base slots are those of
the [clip timing](cut-scheduler-clip-timing.md#clip-start-and-end) page.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. All addresses are VA.

Producing tools: `llvm-objdump` 21.0.0 disassembly of the file (`-d -M intel`
over stated address ranges), and Python reads of the file-backed PE sections
for vtable cells, constants and strings. Callers were found by scanning
`.text` for relative `CALL` and `JMP` targets and for absolute dword operands.
Class names and vtable addresses come from the RTTI catalog
([ffxivgame.rtti.json](../../config/ffxivgame.rtti.json)) and the slot cells
from [ffxivgame.vtable_slots.jsonl](../../config/ffxivgame.vtable_slots.jsonl).
Everything here is static. No install record was measured for this page.

STATIC is read from instructions or data. INFERRED is consistent with the
evidence and not closed by it. UNPROVED was looked for and not established.

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| Each `Lay` twin shares every slot of its `Rapture` class except slot 0 | STATIC | [Vtables](#vtables) |
| None of the fourteen `Rapture` classes has its own code in slot 3 or 4, so none restores its target at end | STATIC | [Vtables](#vtables) |
| `LoopOnOff` calls slot 13 of the interface H that slot 30 of the looked-up property returns, with 1 or 0. For a TimeLine property that writes bit 0 of the LaySchedulerManipulator flag byte | STATIC for the calls and the cells, INFERRED for the receiver class, which the routine does not test | [LoopOnOff](#looponoff) |
| That bit makes the manipulator restart its scheduler when the scheduler reaches state 4 | STATIC for each step, INFERRED for the joined path | [Loop bit consumer](#loop-bit-consumer) |
| `WaitEnd` holds phase 1 until H slot 20 returns 3 or 4, the scheduler state through the CutSceneObject cell | STATIC for the poll, INFERRED for the receiver class | [WaitEnd](#waitend) |
| `EffectLoopOnOff` reads no mode word and always passes 1 to slot 14 of the interface J | STATIC for the call, INFERRED for J being the group effect | [Effect clips](#effect-clips) |
| `EffectFadeOut` converts `f32(D+0x18)` from sixtieths of a second to ticks | STATIC for the arithmetic, INFERRED for the unit | [Effect clips](#effect-clips) |
| `SoundVolume` calls RaptureSoundModule slot 2, or slot 3 with index 5 or 7 | STATIC | [SoundVolume](#rapturesoundvolumeclip) |
| `SoundPause` calls the slot control `0x004438A0` with a duration and a value | STATIC | [SoundPause](#rapturesoundpauseclip) |
| `ActionKeep` stores a tick count as a float at CharaActionController `+0x22C` | STATIC | [ActionKeep](#raptureactionkeepclip) |
| While that float is above 0 the insert gate `0x00844FF0` can refuse a type 6 or 7 record | STATIC | [ActionKeep](#raptureactionkeepclip) |
| `RaptureCelestialSphereClip` writes `+0x920` to `+0xAA0` of the object at clip `+0x3C`, the offsets of the eight-stop block | STATIC for the offsets, INFERRED for the object being the sky draw context | [CelestialSphere](#celestialsphere-clip) |
| The two caster listeners differ only in the owner method that slot 9 forwards to | STATIC | [Caster listeners](#caster-scheduler-listeners) |
| Listener slot 9 erases the child from the owner map whose size is clip `+0x4C` | STATIC | [Caster listeners](#caster-scheduler-listeners) |
| Slot 9 is dispatched from the base Scheduler destructor | STATIC for the one direct caller | [Caster listeners](#caster-scheduler-listeners) |

## Vtables

STATIC. Cells from the RTTI catalog, each checked against the file. A slot
shown as base holds the base method of the
[timing page](cut-scheduler-clip-timing.md#clip-start-and-end): `0x00A20F90`
for slot 2, `0x00A21000` for slot 3, `0x00A21010` for slot 4 and `0x00A21080`
for slot 8. A thunk is a single `JMP` to that base method. Base slot 3
(`0x00A21000`) stores 3 at clip `+0x1C` and base slot 4 (`0x00A21010`) clears
bit 16 of clip `+0x30` and stores 4 at clip `+0x1C`. Neither makes a call.

| Class | Vtable | Slot 1 | Slot 2 | Slots 3 and 4 | Slot 8, the end tick |
| --- | --- | --- | --- | --- | --- |
| RaptureLoopOnOffClip | `0x0103B3DC` | `0x00836930` | thunk `0x008365D0` | thunks `0x008365F0`, `0x008365E0` | `0x008369D0`, `u32(D+0x1C)` |
| RaptureWaitEndClip | `0x0103B494` | `0x00836DC0` | `0x00836600` | thunks `0x00836640`, `0x00836650` | `0x00836AB0`, `u32(D+0x1C)` |
| RaptureEffectLoopOnOffClip | `0x0105F66C` | `0x008D1300` | thunk `0x008D1200` | thunks `0x008D1220`, `0x008D1210` | `0x008D1380`, `u32(D+0x1C)` |
| RaptureEffectFadeOutClip | `0x0105EC14` | `0x008D1020` | thunk `0x008D0F20` | thunks `0x008D0F40`, `0x008D0F30` | `0x008D10F0`, `u32(D+0x1C)` |
| RaptureSoundVolumeClip | `0x0100BFF4` | `0x0081BA80` | base | base | base |
| RaptureSoundPauseClip | `0x0100CA4C` | `0x0081BCE0` | base | base | base |
| RaptureActionKeepClip | `0x0102ABE4` | `0x00828D70` | base | base | base |
| RaptureLookAtClip (44 slots) | `0x0101829C` | `0x00823010` | `0x00823180` | base | `0x00823640`, `u32(D+0x54)` |
| RaptureCelestialSphereClip | `0x0105CFF4` | `0x008C89C0` | `0x008C9650` | base | `0x008C84E0`, `u32(D+0x18)` |
| RaptureCelestialSphereExClip | `0x0105D0AC` | `0x008C8B50` | `0x008C9FB0` | base | `0x008C8570`, `u32(D+0x18)` |
| RaptureExAlphaClip | `0x0105D164` | `0x008C8D20` | `0x008C8860` | base | `0x008C86A0`, `u32(D+0x18)` |
| RaptureMaterialClip | `0x0105D21C` | `0x008C8F30` | `0x008CA3F0` | base | `0x008C86E0`, `u32(D+0x18)` |
| RaptureSunMoonClip | `0x01060F4C` | `0x008D2A40` | `0x008D3990` | base | `0x008D2C80`, `u32(D+0x2C)` |
| RaptureSunMoonChildClip | `0x010602EC` | `0x008D1720` | `0x008D1D60` | base | `0x008D1810`, `u32(D+0x64)` |

The vtables at `0x01060F4C` and `0x010602EC` belong to `RaptureSunMoonClip`
and `RaptureSunMoonChildClip` in the catalog. The `Lay` classes of those
names have their own vtables in the next table.

STATIC. Every slot of each `Lay` vtable equals the slot of its `Rapture`
class except slot 0. The comparison covers all 42
slots, 44 for LookAt and 45 for LightNode.

| Lay class | Vtable | Rapture vtable | Lay slot 0 |
| --- | --- | --- | --- |
| LayRaptureLoopOnOffClip | `0x0103B604` | `0x0103B3DC` | `0x008373E0` |
| LayRaptureWaitEndClip | `0x0103B6BC` | `0x0103B494` | `0x008373F0` |
| LayRaptureEffectFadeOutClip | `0x0103B7DC` | `0x0105EC14` | `0x008375A0` |
| LayRaptureEffectLoopOnOffClip | `0x0103B904` | `0x0105F66C` | `0x00837750` |
| LayRaptureLookAtClip | `0x0103BC7C` | `0x0101829C` | `0x00837CC0` |
| LayRaptureCelestialSphereClip | `0x0103A1CC` | `0x0105CFF4` | `0x00836360` |
| LayRaptureCelestialSphereExClip | `0x0103A284` | `0x0105D0AC` | `0x00836370` |
| LayRaptureExAlphaClip | `0x0103A33C` | `0x0105D164` | `0x00836380` |
| LayRaptureMaterialClip | `0x0103A3F4` | `0x0105D21C` | `0x00836390` |
| LayRaptureLightNodeClip | `0x00FBDFCC` | `0x00FF6464` | `0x00637E30` |
| LayRaptureSunMoonClip | `0x0103BB5C` | `0x01060F4C` | `0x00837B10` |
| LayRaptureSunMoonChildClip | `0x0103BA34` | `0x010602EC` | `0x00837930` |

The `Lay` constructors call the `Rapture` constructor and then store their own
vtable. `0x00836C40` calls `0x00836860` at `0x00836C74` (LoopOnOff),
`0x00836D00` calls `0x008369E0` at `0x00836D34` (WaitEnd), the call at
`0x00837434` reaches `0x008D0F50` (EffectFadeOut), the one at `0x008375E4`
reaches `0x008D1230` (EffectLoopOnOff) and the one at `0x00837B54` reaches
`0x00823050` (LookAt). A `Lay` twin therefore shares the payload reader, the
target call and the end tick of its `Rapture` class. Only slot 0 is its own.

The light node bodies (`0x0080FEB0`, `0x00810800`) are on the
[light curve](weather-light-curve-container-shape.md#light-clip-colour-and-intensity-v)
page.

## Layout unit lookup

STATIC. The constructors of LoopOnOff, WaitEnd, EffectFadeOut and
EffectLoopOnOff copy the globals `0x013657B4` and `0x013657B8` to clip `+0x38`
and `+0x3C` (`0x008368AE..0x008368BC`, `0x00836A2E..0x00836A3C`,
`0x008D0F9E..0x008D0FAC`, `0x008D127E..0x008D128C`). The `Rapture` classes do
this as well as the `Lay` ones. The
[wrapper receiver](limsa-fireworks-scheduler-bindings.md#wrapper-receiver-selection)
section owns those globals and calls the object at clip `+0x3C` the
layout-unit interface U.

All four slot 1 bodies begin with the lookup that the
[CallScheduler clip](limsa-fireworks-scheduler-bindings.md#clip-lookup-and-scheduler-interface)
uses: U slot 50 (`+0xC8`) with `(u32(D+0x14), 1)` returns an instance I, then
I slot 10 (`+0x28`, result unused) and I slot 47 (`+0xBC`) return the property
interface P. LoopOnOff and WaitEnd do not test I and dereference a null
result at `0x00836956` and `0x00836DE7`. The two effect clips return when I
is null (`0x008D1046`, `0x008D1325`). None of the four tests P for a type or
a kind before the next virtual call.

None of these four classes reads the actor ordinal `u8(D+3)`.

## LoopOnOff

STATIC, slot 1 `0x00836930`. After the lookup it calls P slot 30 (`+0x78`)
at `0x0083697F`. In the TimeLine property table `0x00FF2D2C` that cell is
`0x00CB1C80`, which returns the dword at P `+0x0C`. The linked section
identifies that dword as the scheduler interface H of the
LaySchedulerManipulator. A null H returns. The mode
word `u32(D+0x18)` then selects (`0x0083698C..0x008369C4`):

| `u32(D+0x18)` | Call |
| --- | --- |
| 1 | H slot 13 (`+0x34`) with 1 |
| 2 | H slot 13 with 0 |
| other | none |

Both calls are tail jumps (`0x008369AF`, `0x008369C4`). H slot 13 is
`0x00A77E20` in table `0x0109F484`. It copies bit 0 of its
argument to bit 0 of byte H `+0x20`
([manipulator flags](timeline-weather-record-view.md#manipulator-flag-and-attachment-consumers)).

| Offset | Type | Use | Read at |
| --- | --- | --- | --- |
| `D+0x14` | u32 | instance key for U slot 50 | `0x00836941` |
| `D+0x18` | u32 | mode, 1 sets the loop bit and 2 clears it | `0x0083698F` |
| `D+0x1C` | u32 | end tick | `0x008369D3` |

The routine makes no call other than the base begin, the lookup, P slot 30
and H slot 13. Slots 2, 3 and 4 jump to the base methods, so the clip does
not write the bit again when it ends.

INFERRED. The target is a TimeLine instance of the same layout unit. The
routine does not test the class of I, P or H, so the cells above apply only
when the key names an instance whose property has table `0x00FF2D2C`.

### Loop bit consumer

STATIC. The manipulator constructor `0x00A78180` stores table `0x0109F484`
at object `+0x04`, which is H, and the 12-slot listener table `0x0109F44C` at
object `+0x08`, which is H `+0x04`. Listener slot 1 is `0x00A78400`, which
calls H slot 12 (`0x00A77E10`, bit 0 of H `+0x20`) and, when that is true,
sets bit 2 of H `+0x20` (`0x00A78403..0x00A78412`). Teardown `0x00A78290`
passes H `+0x04` to virtual `+0xF0` of the wrapper W at H `+0x08`
(`0x00A7829D..0x00A782A9`).

STATIC. `0x00A04710` calls virtual `+0x04` of each entry of a listener list
with two arguments (`0x00A04820..0x00A04829`). Its one direct caller is
`0x00A1BD90` (`0x00A1BDE1`), which passes the object at `S+0xB8` and whose one
direct caller is at `0x00A1D2EB`. That site runs when the
scheduler state `S+0x8C` is 2 or 3 and bit 2 of `S+0x90` is set, just before
the store of state 4 at `0x00A1D2F0`.

STATIC. The manipulator update `0x00A782E0` answers bit 2 by calling H slot 3
with 0 and the dword at H `+0x14`, and clearing the bit
(`0x00A78358..0x00A7836D`), as the
[ordinary update](timeline-weather-record-view.md#ordinary-update-and-pending-phase-branches)
records. H slot 3 `0x00A77D10` calls W virtual `+0x84` with its first
argument and then W virtual `+0x2C`.

INFERRED. A TimeLine whose loop bit is set restarts from position 0 on the
update after its scheduler reaches state 4, and one whose bit is clear stays
in state 4. The site that registers the listener with W was not read.

STATIC. H slot 25 `0x00A783A0` also calls H slot 13, with the result of
comparing slot 33 of its argument with 1 (`0x00A783B9..0x00A783DB`). The
[manipulator flags](timeline-weather-record-view.md#manipulator-flag-and-attachment-consumers)
section identifies that argument as the attached property. INFERRED: a
LoopOnOff that runs later replaces the value that attachment wrote.

## WaitEnd

STATIC, slot 1 `0x00836DC0`. The lookup and P slot 30 are those of LoopOnOff.
The slot 30 result minus 4, or 0 for a null result, is stored at clip `+0x40`
(`0x00836E12..0x00836E1F`). H is that value plus 4. The routine asserts that
`0x00A20070` returns a scheduler, with the expression text `pSch` and the
function name `Application::Scene::Cut::Clip::RaptureWaitEndClip::OnEnter`
(`0x0103A7E8`, `0x0103A75C`), and calls the phase setter `0x00A210F0` with 1
at `0x00836E51`.

STATIC, slot 2 `0x00836600`. After the base update, a nonzero clip `+0x40` has
slot 20 (`+0x50`) of H, the table at that value plus 4, called. When the
result is 3 or 4 (`ADD EAX,-3`, `CMP EAX,1`, `JA` at `0x00836621..0x00836627`)
the phase is set to 0. H slot 20 `0x00A77EB0` jumps to virtual `+0x44` of W at
H `+0x08`. In the CutSceneObject table `0x010942E4` that cell is `0x00A03650`.
It returns 0 when its own virtual `+0x38` is false and otherwise the dword at
`+0x8C` of the object at W `+0x08` (`0x00A1B7F0`), the scheduler state that
the [entry lifetime](../actor/chara-scheduler-release.md#entry-lifetime)
section records.

| Offset | Type | Use | Read at |
| --- | --- | --- | --- |
| `D+0x14` | u32 | instance key | `0x00836DD2` |
| `D+0x1C` | u32 | end tick | `0x00836AB3` |

Phase 1 after slot 1 stops the begin scan of the holding scheduler behind
this clip ([begin](cut-scheduler-clip-timing.md#begin), step 6), and a clip
ends only with phase 0 ([end](cut-scheduler-clip-timing.md#end)). WaitEnd
therefore holds the clips that follow it until the watched TimeLine is in
state 3 or 4. A watched TimeLine whose loop bit is set leaves state 4 again
on its next update, by the INFERRED path of the
[loop bit consumer](#loop-bit-consumer). Whether a WaitEnd poll can miss that
state was not traced. A zero clip `+0x40` leaves phase 1 in place, because
slot 2 then makes no call to the phase setter and the class has no other
body of its own that does.

## Effect clips

STATIC. Both slot 1 bodies follow the lookup with P slot 37 (`+0x94`) and
return on a null result. They then call slot 25 (`+0x64`) of that result and
return on a null result J. In the VFX property table `0x00FF2E84` the slot 37
cell is `0x0061FEE0`, which returns the dword at P `+0x3C`. In the
LayEffectManipulator table `0x010A1ABC` the slot 25 cell is `0x00CB1C80`,
which returns the dword at `+0x0C`.

INFERRED. The slot 37 result is the backend E of the
[VFX property](ambient-garlean-fleet.md#conditional-vfx-property-and-backend-production)
section with table `0x010A1ABC`, and J has the 56-slot `CDevGroupEffect`
table `0x010B8C8C`. The two routines test no class, and the stores of those
tables were not read for this page. The cells below are read from those two
tables.

`EffectLoopOnOff` slot 1 `0x008D1300` tail-calls J slot 14 (`+0x38`) with the
constant 1 (`0x008D135E..0x008D136B`). It reads `u32(D+0x14)` and nothing
else from D. There is no on and off branch in this routine.

`EffectFadeOut` slot 1 `0x008D1020`:

1. I slot 39 (`+0x9C`) with 0 at `0x008D1063`. In the instance table
   `0x00FF279C` that is `0x00800400`, which copies bit 0 of its argument to
   bit 1 of byte I `+0x2A`.
2. J slot 41 (`+0xA4`) with the truncation of
   `f32(D+0x18) / 60.0 * 300000.0` (doubles `0x00F9D4C8` and `0x00F67020`,
   `0x008D1094..0x008D10C6`).
3. J slot 38 (`+0x98`) with 4 at `0x008D10D4`.
4. J slot 14 with 1 at `0x008D10DF`.

| Class | Offset | Type | Use |
| --- | --- | --- | --- |
| both | `D+0x14` | u32 | instance key |
| both | `D+0x1C` | u32 | end tick |
| EffectFadeOut | `D+0x18` | f32 | fade length, converted to ticks |

The J cells and their group bodies:

| J slot | Cell target | Body | Observation |
| --- | --- | --- | --- |
| 14 | `0x00B9DA80` | `0x00BC71F0` | when bit 0 of group `+0x08` is set, calls virtual `+0x40` of each nonnull child with the argument |
| 38 | `0x00B9DC70` | `0x00BC78E0` | same gate, for each nonnull child passes the result of `0x00BCD2A0(-3, 0)` on the object at child `+0x14` and the argument to `0x00BDA4A0` |
| 41 | `0x00B9DCC0` | `0x00BC79E0` | same gate, calls virtual `+0xA4` of each nonnull child with the argument |

Each cell target subtracts `0xC4` from ECX before it reaches the body, so J
is the group object plus `0xC4`. The children are the `u16` count at group
`+0x0C` of pointers in the array at group `+0x18`.

In the 82-slot `CDevEffect` table `0x010B892C` the cell at `+0x40` is
`0x00BB4290`. It returns when bit 0 of child `+0x1C` is clear. Otherwise it
ORs the argument into child dword `+0x28` and, when bit 0 is newly set, sets
`0x2000` in child `+0x18` and `+0x1C` and zeroes `+0xC4`. That the children
have this table is INFERRED.

INFERRED. 300000 is the tick rate of the
[time unit](cut-scheduler-clip-timing.md#time-unit), so `D+0x18` counts
sixtieths of a second. The meaning of child bit 0, of the value 4 and of the
effect of these calls on a drawn effect belongs to the effect runtime and is
not established here.

## RaptureSoundVolumeClip

STATIC, slot 1 `0x0081BA80`. After the base begin it takes F from
`0x00A20030` and returns when F is null. `0x0060B280` returns the address
F `+0x88`. A constructor call at `0x0060C333` builds a RaptureSoundModule at
`+0x88` of its object (`0x004DD790` stores table `0x00F90F9C` at
`0x004DD7CE`). That F is that object is INFERRED from the equal offset. The
slot cells below are read from that table. The mode word selects the call:

| `u32(D+0x14)` | Call | Site |
| --- | --- | --- |
| 0 | module slot 2 `0x00441A50` with `(f32(D+0x18), u32(D+0x1C))` | `0x0081BAFA..0x0081BB0F` |
| 1 | module slot 3 `0x004422F0` with `(5, f32(D+0x18), u32(D+0x1C))` | `0x0081BADC..0x0081BAF3` |
| 2 | module slot 3 with `(7, f32(D+0x18), u32(D+0x1C))` | `0x0081BABE..0x0081BAD5` |
| other | none | `0x0081BABC` |

Slot 2 stores the float at global `0x0126688C` and, unless byte `0x0132CA94`
is nonzero, passes the float times the float at `0x01266890` and the dword
to `0x00B8FD70`. Slot 3 grows the vector of 8-byte entries at module `+0x0C`
to `index + 1` entries through `0x00442660` with two 1.0 floats when it is
shorter, stores the float at offset 0 of entry `index` and calls
`0x00B8FF10` (`0x00442317..0x00442391`). The code after that call and the two
callees were not followed.

The clip tests neither the scheduler abort flags nor an actor. Slots 2 to 4
are the base methods and slot 8 is the base, which the timing page records as
a jump through slot 7, so the end tick equals the start tick. The clip has no
end code of its own. The values stay until another call replaces
them.

INFERRED. `f32(D+0x18)` is a volume and `u32(D+0x1C)` a transition time in
milliseconds, from the `(1.0, 1000)` call that the
[music end routine](client-music-initiators.md) makes through the same cell.
The names of entries 5 and 7 are not established.

## RaptureSoundPauseClip

STATIC, slot 1 `0x0081BCE0`. A nonzero `S+0xC8`, bit 7 of `S+0x91` or bit 7
of `S+0x90` sends it to the exit that calls slot 18 with 1 and slot 12 with 0
(`0x0081BCF6..0x0081BD25`, `0x0081BDCA..0x0081BDDE`). Those are the three
tests of [RaptureSoundClip](cut-scheduler-clip-payloads-ranks-14-22.md#rapturesoundclip)
slot 2. Otherwise it needs a nonnull F, a nonnull K, which is the dword at
F `+0x10` (`0x0060B360`), and a nonzero `K+0x64`.

The owner O is chosen at `0x0081BD67..0x0081BDA2`. The actor of ordinal
`u8(D+3)` is bound through `0x00A1FFA0`. When its virtual `+0x1C` returns
true, O is the result of its virtual `+0x5C` cast from `IActor` (`0x012B7C48`)
to `CharaActor` (`0x012B7810`) through `0x009DA6CC`. Otherwise O is the
pointer at `K+0x64`. A null O returns.

With n = `u8(D+0x14)`, `0x007CE740(n)` requires `n - 1` to be below the count
of the 0x18-byte elements of the vector at `O+0xBC`. `0x007CE670` then calls
`0x004438A0(u32(D+0x18), u8(D+0x15) != 0)` on element `n - 1`
(`0x0081BDA9..0x0081BDBE`, `0x007CE6AB..0x007CE6C6`). A slot of 0 makes no
call.

| Offset | Type | Use | Read at |
| --- | --- | --- | --- |
| `D+0x03` | u8 | actor ordinal | `0x0081BD54` |
| `D+0x14` | u8 | sound slot n, 1 based | `0x0081BD58` |
| `D+0x15` | u8 | value, nonzero or zero | `0x0081BD50` |
| `D+0x18` | u32 | duration argument | `0x0081BD60` |

`0x004438A0` is the `control(duration, value)` operation of the
[music slots](../net/music-control-runtime.md#selected-slots-and-operations).
That page reads value 1 as consistent with suspension and value 0 with
restoration and leaves the audible result unproved. The same reading applies
here. Slots 2 to 4 are the base methods, so this class makes no second
control call at its end.

INFERRED. The vector at `O+0xBC` is the sound slot vector that
RaptureSoundClip plays through. Other callers of `0x004438A0` on that vector
were not searched.

## RaptureActionKeepClip

STATIC, slot 1 `0x00828D70`. It binds the actor of ordinal `u8(D+3)`,
requires a true virtual `+0x1C` and casts it to `CharaActor` as above. It
then forms a rate (`0x00828DD6..0x00828E2C`): the object that `0x00A20070`
returns has a member at `+0xF0` whose virtual `+0x6C` returns a pointer to a
pointer V. When V is nonnull and `f32(V+0x10)` is above 0.0 (`0x01086650`)
the rate is 1.0 (double `0x00F598A0`) over that float. Otherwise it is 1.0
(`0x00F54F70`).

It calls `0x0065EDC0(actor, trunc(s32(D+0x10) * rate))` with ECX
`actor+0x11B4` at `0x00828E45`. That routine returns when the actor is null
or its virtual `+0x268` is nonzero. Otherwise `0x00844110` converts the
integer to a float and stores it at `+0x22C` of the CharaActionController at
`actor+0x2858` (`0x0065EDDE..0x0065EDE4`, `0x00844116`).

| Offset | Type | Use | Read at |
| --- | --- | --- | --- |
| `D+0x03` | u8 | actor ordinal | `0x00828D82` |
| `D+0x10` | s32 | keep length before the rate | `0x00828E2C` |

Readers and writers of controller `+0x22C`:

| Site | Behaviour |
| --- | --- |
| `0x00845439..0x00845464`, controller tick `0x00845430` | while the float is above 0.0, subtracts the tick argument from it |
| `0x008450C3` | stores 0.0 |
| `0x00845045..0x0084507B`, insert gate `0x00844FF0` | the gate returns true only with a true `0x007A14E0` result on a holder built from its argument, a type dword at argument `+0x04` of 6 or 7, a nonzero dword at controller `+0x14 + 0x14 * type`, the float above 0.0 and a nonzero `0x00844B60(type)` |
| `0x00844130` | returns 1 when the float is above 0.0. Called at `0x007ADF0C` and `0x007C2868` |

The gate is the `0x00844FF0` test of the
[refused insert](../actor/chara-scheduler-release.md#refused-insert), whose
true result refuses a queue insert. Its one direct caller is at `0x00845F12`.
`0x0065EDC0` has one other direct caller, `0x008284C9` inside
`RaptureClientMoveStopClip` slot 1 (`0x008283D0`), which passes `s32(D+0x10)`
times a rate in the same way.

INFERRED. ActionKeep holds a countdown on the action controller. While it
runs, a new type 6 or 7 record that passes the other gate tests is refused
and the two `0x00844130` callers see a true answer. Nothing is restored at
clip end. The countdown ends by the tick subtraction or by the reset store.
The unit of the tick argument, and so whether `D+0x10` counts scheduler
ticks, was not traced.

## RaptureLookAtClip

STATIC. The constructor `0x00823050` copies global `0x013657B4` to clip
`+0x38` and zeroes `+0x3C` (`0x0082309C..0x008230A5`). Slot 1 `0x00823010`
runs the base begin, then its own slot 43 (`0x00823000`, an empty method)
and slot 42 (`0x00823120`).

Slot 42 zeroes clip `+0x3C`, requires a nonnull F and K as above, and calls
virtual `+0xEC` of the object at clip `+0x38` with `(5, D+0x14)`. A null result
repeats the call with `(0xE, D+0x14)`. The result is the target at clip
`+0x3C` (`0x00823142..0x00823170`). `D+0x14` is passed as an address, a
name inside the record.

Slot 2 `0x00823180` runs the base update and returns without a target. It
takes M from virtual `+0x24` of the object at clip `+0x24` and returns when M
is null. It binds the actor of ordinal `u8(D+3)`, calls M virtual `+0x30`
with an output buffer, the clip and the actor, calls target virtual `+0x58`
with a second output buffer, and after the arithmetic calls M virtual `+0x3C`
with the clip, the actor and a result buffer (`0x008231CB..0x0082321C`,
`0x008235FC..0x00823616`).
The arithmetic between those calls, with `0x00823740`, belongs to the
look-at solver and is not recorded here.

| Offset | Type | Use |
| --- | --- | --- |
| `D+0x03` | u8 | actor ordinal |
| `D+0x14` | string | target name |
| `D+0x54` | u32 | end tick (`0x00823640`) |
| `D+0x58` | bytes | address returned by slot 29 `0x00823710` |

## CelestialSphere clip

STATIC. Slot 1 `0x008C89C0` resolves the curve resource of index
`u32(D+0x14)` through `0x00A20090`, builds a node through `0x00A2D1B0` with
the tag dword `0x00666372` and the string `frc` (`0x0105BC04`,
`0x008C8A69..0x008C8A93`) and stores a result at clip `+0x40`
(`0x008C8AC5`). It keeps
at clip `+0x3C` the result of F virtual `+0x18` plus `0x30`
(`0x008C8B0A..0x008C8B16`). The assertion texts name
`RaptureCelestialSphereClip::OnEnter` with `pCurve`, `animNode` and
`container` (`0x0105BC60`, `0x0105BCAC`, `0x0105BD54`).

Slot 2 `0x008C9650` copies two 0xC0-byte blocks (`0x007E9510`) and one float
from `+0x920`, `+0x9E0` and `+0xAA0` of the object at clip `+0x3C` into the
work block that clip `+0x38` points to, samples, and copies the three back
(`0x008C9663..0x008C968F`, `0x008C9753..0x008C9780`). The curve argument is
the result of clip slot 9 over the result of `0x00A1FFC0`, both converted to
float. The samples are:

| Group | Property | Destination in the work block |
| --- | --- | --- |
| `Root` (`0x0105BDE8`) | `tx` (pointer `0x01097E24`) | float `+0x180` |
| `Vertical` (`0x0105BDF0`) through `0x008C9220` | group, then `Vertical_Key0` to `_Key7` | `+0x00` on, per key a vector at `+0x20 + 0x10 * n` and a float at `+0xA0 + 4 * n` |
| `Light` (`0x0105BDFC`) through `0x008C9220` | same shape | `+0xC0` on |

The key loop of `0x008C9220` runs eight times (`0x008C95F0..0x008C961B`)
and builds each name from the prefix, `_Key` (`0x0105BDE0`) and a digit
string of the table at `0x0105D2C4`.

These offsets are the eight-stop block that the sky driver reads from
`ctx+0x920` to `ctx+0xAA0`
([CelestialSphereEx section](sky-celestial-layout-census.md#celestialsphereex-clip-v-vtable-0x0105d0ac-enter-0x008c8b50-update-0x008c9fb0)).
That section left the writer open. INFERRED from the equal offsets: the
object at clip `+0x3C` is the driver's context and this clip is a writer of
the block. Other writers were not searched.
The field order inside each 0xC0 block was not decoded.

| Offset | Type | Use |
| --- | --- | --- |
| `D+0x14` | u32 | curve resource index |
| `D+0x18` | u32 | end tick |

## Material clip

STATIC. Slot 1 `0x008C8F30` resolves two strings through `0x00A20080` from
`u32(D+0x1C)` and `u32(D+0x20)` into clip `+0x68` and `+0xBC`
(`0x008C8F63..0x008C8F8F`), resolves the curve resource `u32(D+0x14)`,
builds the node with tag `0x00666372` and string `frc` (`0x0105C344`) and
keeps the `tx`, `ty`, `tz` and `sx` properties of
group `Attr` (`0x0105C480`) at clip `+0x118` to `+0x124`
(`0x008C909D..0x008C90FC`). It then passes the result of virtual `+0x10` of
the actor of ordinal `u8(D+3)` to `0x00A1B6D0` on the scheduler and sets byte
clip `+0x50` when the returned string equals `LaySystemActor` over 15 bytes
(`0x0105C488`, `0x008C9102..0x008C913B`).

Slot 2 `0x008CA3F0` samples the four properties into clip `+0x40` to `+0x4C`
(`0x008CA5B2..0x008CA62B`). The code before that, which is latched by byte
clip `+0x51` (`0x008CA40B`, `0x008CA4F4`) and uses the object at clip `+0x54`,
and the consumers of the four floats were not traced. The
[Material2 page](uldah-halloween-material.md) records the sibling class.

| Offset | Type | Use |
| --- | --- | --- |
| `D+0x14` | u32 | curve resource index |
| `D+0x18` | u32 | end tick |
| `D+0x1C` | u32 | first string id, stored at clip `+0x68` |
| `D+0x20` | u32 | second string id, stored at clip `+0xBC` |

## Sky classes already recorded

| Class | Owner section |
| --- | --- |
| RaptureCelestialSphereExClip | [CelestialSphereEx clip](sky-celestial-layout-census.md#celestialsphereex-clip-v-vtable-0x0105d0ac-enter-0x008c8b50-update-0x008c9fb0) |
| RaptureExAlphaClip | [ExAlpha clip](sky-celestial-layout-census.md#exalpha-clip-v-enter-0x008c8d20-update-0x008c8860) |
| RaptureSunMoonClip | [SunMoon clip](sky-celestial-layout-census.md#sunmoon-clip-v-0x01060f4c-vtable-enter-0x008d2a40-update-0x008d3990) and [orientation](sun-moon-orientation.md) |
| RaptureSunMoonChildClip | [lesser moon](sky-lesser-moon-and-meteors.md) |

Those pages name the records by their `Lay` class. The bodies they cite are
the cells of the `Rapture` vtables above, which the `Lay` vtables repeat.
None of the four overrides slot 3 or 4.

## Caster scheduler listeners

STATIC. `RaptureCasterSchClipListener` (`0x01011798`) and
`RaptureCasterManagedSchClipListener` (`0x0101231C`) are 12-slot tables of
the `ISchedulerListener` shape (`0x00FB7A84`). Eleven cells are equal. Slots
0, 1, 3, 4, 7 and 8 are `0x00712B40` (`RET 8`), slot 2 is `0x00A72A30`
(`RET 0x10`), slot 5 is `0x0086D250`, slot 6 `0x0080FA00`, slot 10
`0x00776340` and slot 11 `0x0081E9A0`. Slot 9 differs:

| Listener | Slot 9 | Forwards to |
| --- | --- | --- |
| RaptureCasterSchClipListener | `0x0081DD40` | `0x0081DC70` |
| RaptureCasterManagedSchClipListener | `0x00820400` | `0x00820330` |

Each listener is 8 bytes, a vtable and the owning clip at `+4`. The clip
constructors build it inline at clip `+0x3C` (`0x0081DF6D..0x0081DF84` with
`0x0081E940`, `0x0082060D..0x00820624` with `0x00820990`, which store the
vtable and the owner at `0x0081E979` and `0x008209C9`) and build a map at clip
`+0x44` (`0x00656CE0`). Slot 9 loads the owner and jumps.

The two owner methods have the same instructions apart from their warning
text. Each looks its dword argument up in the map at owner `+0x44` through
`0x0062F320`, formats and logs the warning when the result equals the map
end node, and then passes the result to the erase `0x00654B60` on either
path. The texts begin
`[WARNING]RaptureCasterSchClip::DelinkingChildScheduler` (`0x01010EA8`) and
`[WARNING]RaptureCasterManagedSchClip::DelinkingChildScheduler`
(`0x01011B00`). The erase decrements the map size at `+0x08`
(`0x00654DEA..0x00654DED`), which is clip `+0x4C`.

Both clips register the listener the same way. After a child start they call
virtual `+0xEC` of the child object with clip `+0x3C` and, on a true answer,
insert into the map through `0x00655E20` (`0x0081E1BA..0x0081E1DB`,
`0x008207E8..0x00820809`). The clip destructors `0x0081DD50` and
`0x00820410` walk the map and call
virtual `+0x34` and then virtual `+0xF0` with clip `+0x3C` on the object at
node `+0x0C` (`0x0081DDD6..0x0081DDFB`, `0x00820496..0x008204BB`).

STATIC. `0x00A04C90` walks a listener list and calls virtual `+0x24` of each
entry with one argument (`0x00A04D97..0x00A04D9F`). A scan of
`0x00A02300..0x00A05200` for a load of vtable `+0x24` followed by a call
found no other such site. Its direct callers
are `0x00A1F206` in `0x00A1F1C0`, on the object at `S+0xB8`, and a tail jump
at `0x00A1BE5A` in the routine `0x00A1BE50`, which has no direct caller and
no absolute reference in the file. `0x00A1F1C0` begins by storing the two
`Scheduler` tables `0x01097A54` and `0x01097A40`, the pattern of the base
Scheduler destructor.

So the managed listener is not a different mechanism. It is the same child
delink callback bound to a different owner class. The difference between the
two clips is in the owners. The managed clip sets phase 2 at begin and its
slot 2 returns to phase 0 when clip `+0x4C` is 0, as the
[emote note](../actor/chara-scheduler-release.md) records with the writers of
`+0x4C` unknown. The erase above is one writer. The map insert `0x00655E20` is
INFERRED to be the other and its body was not read. The plain clip tests
`+0x4C` at `0x0081E2F7` inside the slot 2 that the
[child start](../actor/effect-caster-and-damage-side.md#caster-clip-child-start)
section records.

INFERRED. Clip `+0x4C` counts the registered children that have not been
destroyed, so a managed clip is done when its children are destroyed and not
when they reach state 4. That the callback argument is the child being
destroyed rests on the one traced caller. The managed registration is
skipped by the byte tests at `0x008207C7..0x008207E2` on a record that was
not identified.

## Open

- The site that registers the manipulator listener `H+0x04` with W, and the
  frame order of the state 4 dispatch against a WaitEnd poll of a looping
  target.
- Whether any path other than slot 25 and LoopOnOff writes bit 0 of H
  `+0x20`.
- The behaviour of U slot 50 for a key of another instance kind. LoopOnOff
  and WaitEnd call P slot 30 and the effect clips P slot 37 without a kind
  test, and the cells of those slots differ by property class.
- What bit 0 of child dword `+0x28`, the J slot 38 value 4 and the J slot 41
  tick count do to a drawn effect, and why `EffectLoopOnOff` has no off
  branch. The meaning of bit 1 of instance byte `+0x2A`.
- The names of sound module vector entries 5 and 7 and the unit of
  `u32(D+0x1C)` in SoundVolume. The driver calls `0x00B8FD70`, `0x00B8FF10`,
  `0x00B52D80` and `0x00B52E30` were not followed, nor was the rest of module
  slot 3 after `0x00442391`.
- The object at `K+0x64` that SoundPause uses when the bound actor fails
  virtual `+0x1C`.
- The object V and its float `+0x10` in the ActionKeep rate, the unit of the
  controller tick argument, and the two `0x00844130` call sites
  `0x007ADF0C` and `0x007C2868`.
- The class of the object captured from `0x013657B4`, its slot 59 and the
  type ids 5 and `0xE` of the LookAt target lookup. The object at clip
  `+0x24`, its slot 9, and slots 12 and 15 of the M that slot 9 returns.
- The field order of the two 0xC0 blocks of the CelestialSphere clip and the
  Material clip receiver chain behind clip `+0x54`. The meaning of the
  key that `0x00A1B6D0` maps to the `LaySystemActor` string.
- The dispatch that reaches the tail jump `0x00A1BE5A`, and the record bytes
  that skip the managed listener registration.
- Install counts and record sizes of ActionKeep, SoundPause, LookAt and the
  layout classes. The
  [dungeon layout token index](dungeon-layout-token-index.csv) lists files
  that name the `Lay` loop, wait and effect classes.

## Reproduction

Read the vtable cells of the two tables in [Vtables](#vtables) from the
file-backed `.rdata` bytes and compare each `Lay` vtable with its `Rapture`
vtable slot by slot. Disassemble `0x00836600..0x00836E5C`,
`0x008D1020..0x008D1386`, `0x0081BA80..0x0081BB13`,
`0x0081BCE0..0x0081BDE3`, `0x00828D70..0x00828E4E`, `0x0065EDC0..0x0065EDEA`,
`0x00844110..0x00844149`, `0x00845040..0x008450CB`,
`0x00823000..0x0082363B`, `0x008C89C0..0x008C978C`,
`0x008C8F30..0x008C917E`, `0x00A77D10..0x00A77EB8`,
`0x00A782E0..0x00A78417`, `0x00A1D28C..0x00A1D2FA`, `0x0081DC70..0x0081DD43`
`0x00820330..0x00820403`, `0x00A04710..0x00A0484A`, `0x00A04C90..0x00A04DA8`,
`0x00B9DA80..0x00B9DCD7`, `0x00BC71F0..0x00BC7A1F` and
`0x00BB4290..0x00BB42C7`. Read the strings, floats and doubles at the
addresses given beside each claim.

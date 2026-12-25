# Rapture facial, physics and character attribute clips

This page records how the retail 1.23b client constructs and runs nine
`Application::Scene::Cut::Clip` classes: RaptureFacialBlinkClip,
RaptureFacialIgnoreBlinkClip, RaptureFacialIgnoreLipSyncClip,
RaptureFacialPoseForMccClip, RaptureIKTargetLimitClip,
RapturePhysicsEnableDrawClip, RapturePhysicsIgnoreLookAtClip,
RaptureCharaShapeAnimeClip and RaptureCharaAttrShowHideClip. Six of them have
rows in the [clip class census](cut-scheduler-clip-class-census.md) and no
payload page. The other three have no record in an embedded `SEDBSCB`
scheduler of the install.

D is the serialized clip record of the
[clip layout](cut-scheduler-clip-layout.md#clip-records) and offsets are
relative to D unless a row says otherwise. All values are little-endian. The
"context" is the argument of slot 1 and slot 3, described on the
[clip timing page](cut-scheduler-clip-timing.md#begin). Start, end and phase
rules are those of that page.

The 16 byte record header is the one of the clip layout. The start tick at
`D+0x04` is an `s32`: base slot 7
`0x00A21070` returns the dword, and the start walk compares the scheduler tick
with it as a signed value (`cmp` at `0x00A1D496`, `jl` at `0x00A1D498`). The
`s16` at `D+0x08` is the track index: base slot 22 `0x00A21190` returns it
sign-extended, and the walk passes it to the gate `0x00A26B00` at
`0x00A1D478`, which tests it against the `@TRK` table as the
[begin gate section](cut-track-gate-random-and-register-clips.md#begin-gate)
records. None of the nine classes overrides slot 7 or slot 22. The same
header precedes the payload of a record inside a motion
control block, whose container is on the
[ACB and MCB page](acb-mcb-container-layouts.md#block-and-clip-records).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 x86, image base `0x00400000`, `game.ver` `2012.09.19.0001`. Addresses are
VAs. `llvm-objdump` 21.0.0 (`-d --x86-asm-syntax=intel`) supplied every
instruction cited here. Python standard-library reads of the file-backed PE
sections supplied vtable cells, strings, float constants, 32-bit literal
searches and relative call searches. zword cross references supplied the two
callers named under RaptureCharaShapeAnimeClip. Class names come from the
[RTTI catalog](../../config/ffxivgame.rtti.json). These are static
observations without target execution. No byte check for this page is in a
manifest.

STATIC means the cited instructions or data show it. INFERRED means the
evidence fits the claim and does not close it. UNPROVED means no evidence
addresses it. OBSERVED values come from a local walk, with the
[scheduler parser](../../tools/scb_clip_scheduler.py), of the 689 schedulers
below `client/cut` of the same install, and from plain byte searches for class
name literals in the files below `client`. That walk does not select
schedulers through a block or directory walk. `find_scheduler_starts` of the
parser scans the bytes of each whole file for the `SEDB` signature, so a
scheduler inside a nested `@RES` directory is counted the same as one at the
top level of its file. The motion control block figures quoted here are those
of the [ACB and MCB census](acb-mcb-container-layouts.md#installed-census),
which finds its containers by the same kind of signature scan.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Each of the nine main vtables differs from the base clip vtable `0x01097E64` only in slots 0, 1 and 29, plus slot 3 for three classes and slot 8 for two | STATIC | [classes](#classes) |
| The seven Rapture-only keys are inserted into the cut registry by manager slot 3 and into the registry of `0x00A65600`, except `RaptureFacialPoseForMccClip`, whose only literal reference is the second registry | STATIC | [registration](#registration) |
| `IKTargetLimitClip` and `PhysicsEnableDrawClip` are base plugin keys that the Rapture group inserts again with the Rapture factories, each after a call of `0x0063F920` with the key | STATIC | [registration](#registration) |
| That call erases the base entry, so the registry holds the Rapture factory | INFERRED | [registration](#registration) |
| RaptureFacialBlinkClip passes `s32(D+0x10)` to the blink request `0x007A3300` on actor `+0x390` | STATIC | [facial blink](#rapturefacialblinkclip) |
| RaptureFacialIgnoreBlinkClip passes `s32(D+0x10)` to the blink hold `0x007A33B0`, and RaptureFacialIgnoreLipSyncClip passes it to the lip hold `0x007A3900` on actor `+0x35C` | STATIC | [ignore clips](#rapturefacialignoreblinkclip-and-rapturefacialignorelipsyncclip) |
| A blink hold stores blink mode 2, which draws no random restart. A lip hold stores lip mode 3, which releases the lip motion at its end, and the lip request keeps only modes 2 and 3 while the hold timer is above 0 | STATIC | [ignore clips](#rapturefacialignoreblinkclip-and-rapturefacialignorelipsyncclip) |
| None of the three facial clips overrides slot 3 or slot 8. A timed blink hold returns to its resume mode when its timer runs out or on a later hold with value 0 | STATIC | [ignore clips](#rapturefacialignoreblinkclip-and-rapturefacialignorelipsyncclip) |
| RaptureFacialPoseForMccClip sends the name at `D+0x10` with `s32(D+0x30)`, `s32(D+0x34)` and `s32(D+0x38) + 1` to the expression request `0x007A6210` | STATIC | [pose for mcc](#rapturefacialposeformccclip) |
| RaptureCharaShapeAnimeClip takes a name, a target float and a signed update count, and the actor update moves the named model value linearly from its current value to the target | STATIC | [shape anime](#rapturecharashapeanimeclip) |
| The shape name is not checked against a list. A name the model does not hold yet gets a new entry | STATIC | [shape anime](#rapturecharashapeanimeclip) |
| RaptureCharaAttrShowHideClip matches the name at `D+0x10` against the attribute names of every model part and writes one byte per match, 1 for a zero value and 0 otherwise | STATIC | [attr show hide](#rapturecharaattrshowhideclip) |
| The byte is a hide flag, so a nonzero record value shows the named attribute | INFERRED | [attr show hide](#rapturecharaattrshowhideclip) |
| Neither the shape clip nor the attribute clip restores the earlier value at clip end | STATIC | [classes](#classes) |
| RapturePhysicsIgnoreLookAtClip requests flag `0x10` on look-at controller slot 0, slot 1 or both at its start and requests the clear of the ones it marked at clip end | STATIC | [ignore look-at](#rapturephysicsignorelookatclip) |
| The actor entry point of that clip makes no write while the pointer at `+0x68` of the actor `+0x118` object is nonnull and byte `+0x180` of its target is set | STATIC | [ignore look-at](#rapturephysicsignorelookatclip) |
| RaptureIKTargetLimitClip builds a request of two names, six floats and optional named rows of 24 floats and assigns it through `0x0084E100` to the entry of the object at actor `+0x1264` whose key is the dword at context `+8`. It inserts no entry | STATIC | [ik target limit](#raptureiktargetlimitclip) |
| At clip end the same object copies its front entry, when the key matches, to a second slot with the value 3.0 | STATIC | [ik target limit](#raptureiktargetlimitclip) |
| The step `0x0084A080` of that object applies a filled entry through `0x00848920`, which writes the four range limits `O+0xB4..O+0xC0` of the `LookAtIKObject` named by the two record names, and releases the clip end copy through `0x00848C30`, which writes the range of the member's own definition record back | STATIC | [consumer](#consumer-of-the-entry) |
| The clip reaches only an IK group member with type code 2. It writes nothing to a foot fixation, foot placement, hip adjustment or ragdoll object | STATIC | [consumer](#consumer-of-the-entry) |
| The six floats are angles in radians | INFERRED | [ik target limit](#raptureiktargetlimitclip) |
| `D+0x18` and `D+0x1C` are the vertical pair, `D+0x24` and `D+0x20` the horizontal pair, and `D+0x28` and `D+0x2C` are added to the vertical and the horizontal pair | STATIC | [consumer](#consumer-of-the-entry) |
| The meaning of the 24 floats of a row | UNPROVED | [consumer](#consumer-of-the-entry) |
| RapturePhysicsEnableDrawClip builds a request of names, each with a dword and one flag bit, and assigns it through `0x0084F020` to the entry of the object at actor `+0x1200` whose key is the dword at context `+8`. At clip end it calls `0x0084AFD0` on that object with the key | STATIC | [enable draw](#rapturephysicsenabledrawclip) |
| The key at context `+8` is the motion object whose scheduler runs the clip | INFERRED | [ik target limit](#raptureiktargetlimitclip) |
| The three classes without scheduler records are authored in other embedded resources of the character and cut files | INFERRED | [corpus](#corpus) |

## Classes

Each main vtable has 42 slots and is preceded by a one-slot secondary table
0x0C below it, which is stored at object `+8`. Slot 0 is the deleting
destructor of each class. "Base" is the base clip method of vtable
`0x01097E64`: slot 1 `0x00A20F30`, slot 2 `0x00A20F90`, slot 3 `0x00A21000`,
slot 4 `0x00A21010`, slot 8 `0x00A21080` and slot 29 `0x009D364D`. All nine
keep the base slot 2 and slot 4. Every cell was read from the image and
compared with the base table.

| Class | Vtable | Slot 1 | Slot 3 | Slot 8 | Slot 29 returns |
| --- | --- | --- | --- | --- | --- |
| RaptureFacialBlinkClip | `0x01021F7C` | `0x00826880` | base | base | `D+0x14` (`0x00823CE0`) |
| RaptureFacialIgnoreBlinkClip | `0x0102342C` | `0x00826CE0` | base | base | `D+0x14` (`0x00823CE0`) |
| RaptureFacialIgnoreLipSyncClip | `0x01023E84` | `0x00826F10` | base | base | `D+0x14` (`0x00823CE0`) |
| RaptureFacialPoseForMccClip | `0x0103657C` | `0x00831E90` | base | base | `D+0x3C` (`0x00DF2D40`) |
| RaptureIKTargetLimitClip | `0x01034674` | `0x00830170` | `0x008300F0` | base | `D+0x38` (`0x00830020`) |
| RapturePhysicsEnableDrawClip | `0x010350CC` | `0x00831000` | `0x00830F10` | `0x00830F90` | computed (`0x00830FC0`) |
| RapturePhysicsIgnoreLookAtClip | `0x010160A4` | `0x00822320` | `0x00822400` | `0x00822310` | `D+0x14` (`0x00823CE0`) |
| RaptureCharaShapeAnimeClip | `0x0101E16C` | `0x008258E0` | base | base | `D+0x38` (`0x00830580`) |
| RaptureCharaAttrShowHideClip | `0x01021524` | `0x00826610` | base | base | `D+0x10` (`0x00821050`) |

A class with the base slot 8 has a duration of 0 ticks. A class with the base
slot 3 adds no write of its own at clip end. Slot 29 is the record end for the
three facial clips and RaptureCharaShapeAnimeClip. It is not the record end
for RapturePhysicsIgnoreLookAtClip, whose slot 1 reads `D+0x18` and `D+0x19`,
or for RaptureCharaAttrShowHideClip, whose slot 1 reads `D+0x30`.

Every slot 1 calls the base begin `0x00A20F30`, takes the actor record for
`u8(D+3)` through `0x00A1FFA0`, requires record slot 7 to return true and
casts the record slot 23 result to CharaActor through the runtime cast
`0x009DA6CC` (type descriptors `0x012B7C48` and `0x012B7810`). The actor entry
points below all return at once for a null actor and when CharaActor slot 154
(virtual `+0x268`) returns nonzero. That slot is the
[removal bit](../net/part-break-drain-gates.md#the-actor-virtual-at-0x268).
A relative call search of the code section finds each actor entry point called
only from the clip slot named with it.

## Registration

STATIC. The Rapture group of manager slot 3, described on the
[first payloads page](cut-scheduler-clip-payloads.md#registration), inserts the
keys below through `0x0063F710`. A second routine inserts the same factories
into the registry at `+8` of the singleton returned by `0x00A65600`, the
second registry named on that page. zword places the second set of sites in a
routine at `0x00636E50`, with that entry marked speculative. Each factory
stores the object size when its size argument is nonnull and otherwise
allocates and calls the constructor. A site in the table is the address of
the 32-bit key literal inside the instruction that stores it, and the factory
address is the literal of the next instruction.

| Key | Cut registry site, key literal | Second registry site, key literal | Factory | Object bytes | Constructor |
| --- | --- | --- | --- | ---: | --- |
| `RaptureFacialBlinkClip` | `0x00636693`, `0x00FBCEF4` | `0x00637138`, `0x00FBD3C4` | `0x0063B130` | `0x38` | `0x008267C0` |
| `RaptureFacialIgnoreBlinkClip` | `0x006366EF`, `0x00FBCF28` | `0x00637186`, `0x00FBD3F8` | `0x0063B250` | `0x38` | `0x00826C20` |
| `RaptureFacialIgnoreLipSyncClip` | `0x0063671D`, `0x00FBCF48` | `0x006371AD`, `0x00FBD418` | `0x0063B2E0` | `0x38` | `0x00826E50` |
| `RaptureFacialPoseForMccClip` | none found | `0x00637111`, `0x00FBD3A8` | `0x0063C450` | `0x38` | `0x00831DD0` |
| `IKTargetLimitClip` | `0x00636D6F`, `0x00FBD260` | `0x00637410`, `0x00FBD5D8` | `0x0063C2A0` | `0x38` | `0x00830030` |
| `PhysicsEnableDrawClip` | `0x00636DBE`, `0x00FBD28C` | `0x00637492`, `0x00FBD61C` | `0x0063C330` | `0x44` | `0x00830E40` |
| `RapturePhysicsIgnoreLookAtClip` | `0x00636329`, `0x00FBCD00` | `0x006371D4`, `0x00FBD438` | `0x0063A680` | `0x3C` | `0x00822250` |
| `RaptureCharaShapeAnimeClip` | `0x0063657F`, `0x00FBCE44` | `0x0063704E`, `0x00FBD318` | `0x0063ADD0` | `0x38` | `0x00825820` |
| `RaptureCharaAttrShowHideClip` | `0x00636665`, `0x00FBCED4` | `0x0063709C`, `0x00FBD354` | `0x0063B0A0` | `0x38` | `0x00826550` |

STATIC. The image holds one copy of the text `RaptureFacialPoseForMccClip`,
at `0x00FBD3A8`, and one 32-bit reference to it, at `0x00637111`. The other
eight texts have a copy for each registry.

STATIC. The base registrar inserts `PhysicsEnableDrawClip` (literal
`0x0109B47C`, site `0x00A4CABB`, factory `0x00A4F160`) and `IKTargetLimitClip`
(literal `0x0109B3EC`, site `0x00A4CBA2`, factory `0x00A4F470`). Each literal
has a second reference, at `0x00A4D217` and `0x00A4D301`, which stores the
same key and factory for a call of `0x0063F710` on `+8` of the result of
`0x00A65600`. The page linked below records the `IKTargetLimitClip` one as
the global insert.
The RTTI catalog names the base classes
`SQEX::CDev::Engine::Cut::Plugins::PhysicsEnableDrawClip` (vtable
`0x01138724`) and `SQEX::CDev::Engine::Cut::Plugins::IKTargetLimitClip`
(vtable `0x011391E4`). In both registries the Rapture group calls `0x0063F920`
with a copy of each key (`0x00FBD24C`, `0x00FBD274`, `0x00FBD5C4`,
`0x00FBD604`) before the insert. The first payloads page reads that call as an
erase by key, so the registry then holds the Rapture factory (INFERRED, as
there). The engine `IKTargetLimitClip` is on the
[motion and constraint clips page](cut-plugins-motion-constraint-clips.md#iktargetlimitclip).
The engine `PhysicsEnableDrawClip` was not read.

## RaptureFacialBlinkClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `0x10` | 4 | `s32` blink mode | `0x008268DB` |

STATIC. Slot 1 calls `0x0065E950(actor, value)`, which calls the blink request
`0x007A3300(value)` with ECX at actor `+0x390`. The request and the blink
object are recorded under
[blink hold](../actor/expression-stack-and-lip-object.md#blink-hold) and
[blink object](../actor/face-default-and-blink.md#blink-object). With the hold
timer at or below 0 the request stores the value as the resume mode at `+0x14`
and sets byte `+0x18`, and the next [blink step](../actor/face-default-and-blink.md#blink-step)
restarts the blink motion in that mode. With the timer above 0 the request
keeps only the values 1 and 2, as the resume mode, and starts nothing.

STATIC, from the blink step `0x007A9A00`. The restart `0x007A3330` stores the
mode and makes the same motion calls in every mode, the ones listed on the
blink object page. Mode 1 then draws the random restart on each update while
no blink is playing (`0x007A9B1E..0x007A9B3C`). Mode 2 stops at the end
frame and starts nothing more (`0x007A9A96..0x007A9B02`). Mode 0 stops at the
end frame and stores mode 2 (`0x007A9BA0..0x007A9C04`).

INFERRED. Value 1 blinks now and leaves automatic blinking on. Values 0 and 2
blink once and leave automatic blinking off.

OBSERVED: 1,259 records in 158 schedulers, all 0x14 bytes with key entry
byte 0. The value is 1 in 645 records, 2 in 432 and 0 in 182.

## RaptureFacialIgnoreBlinkClip and RaptureFacialIgnoreLipSyncClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `0x10` | 4 | `s32` hold value n | `0x00826D3B`, `0x00826F6B` |

STATIC. RaptureFacialIgnoreBlinkClip slot 1 calls `0x0065E9C0(actor, n)`,
which calls the blink hold `0x007A33B0(n)` with ECX at actor `+0x390`.
RaptureFacialIgnoreLipSyncClip slot 1 calls `0x0065E9F0(actor, n)`, which
calls the lip hold `0x007A3900(n)` with ECX at actor `+0x35C`. The three cases
of both routines (n of 0, n of -1 and any other n) are tabled under
[blink hold](../actor/expression-stack-and-lip-object.md#blink-hold). The
[expression push](../actor/expression-stack-and-lip-object.md#push) reaches the
same two routines through `0x0065C2F0` and `0x0065C300`.

STATIC. What the blink hold suppresses. A hold stores mode 2 at blink `+0x10`.
In mode 2 the blink step finishes a blink that is playing and never draws the
random restart. For n above the timer the hold also stores n as the timer at
`+0x08`, and the step counts it down by its float argument and returns to the
resume mode at `+0x14` when it reaches 0. With n of -1 the timer is -1.0, which
the step neither counts down nor accepts for a pending restart, so a
RaptureFacialBlinkClip request stays pending while the timer is -1.0. A hold
with n of 0 stores timer 0.0 and copies the resume mode back.

STATIC. What the lip hold suppresses. A hold stores mode 3 at lip `+0x20`,
and the [lip update](../actor/expression-stack-and-lip-object.md#lip-repeat-count-and-update)
in mode 3 releases the playing lip motion once its time has reached its
length. While the timer at `+0x1C` is above 0 the lip request `0x007A6FC0` of
[RaptureFacialLipSyncClip](cut-scheduler-clip-payloads-ranks-7-13.md#rapturefaciallipsyncclip)
keeps only modes 2 and 3 as pending values and resolves no motion. With the
timer at -1.0 a request of any mode is stored and not started. When a hold
with n of -1 finds mode 2 it stores 2 as the pending mode at `+0x28`. When a
hold that raises the timer finds mode 2 it stores 2 at `+0x28` and the
current set `[+0x24]` at `+0x2C` (`0x007A3958..0x007A396D`). A hold with n of
0 copies `+0x28` back to the mode at `+0x20`. The lip update only resets a
timer that runs out to -10.0 (`0x007AA333..0x007AA359`), and the hold does
not set the request byte `+0x30`.

INFERRED. The saved pair lets a mode 2 lip state return after the hold. The
instructions read here show the mode copy only for a hold with n of 0.

STATIC. The third case converts n with `cvtsi2ss` and compares it with the
timer, with no test of the sign (`0x007A33F2..0x007A3406`,
`0x007A3942..0x007A3956`). A negative n other than -1 therefore stores the
hold mode, and stores n as the timer only when n is above the current timer.
The rest value of both timers is -10.0. A stored negative timer is never
counted down and does not block a pending request.

INFERRED. A negative n other than -1 stops blinking, or the lip motion, at
once without a timed hold, and the next blink or lip request ends that state.

Neither class overrides slot 3 or slot 8. The clip has no duration and adds no
write of its own at its end. The unit of n is the unit of the float argument
of the actor update `0x006679C0`, which passes its argument at `[ebp+8]` to
the lip update (`0x006680A2`) and the blink step (`0x006680B4`). That unit was
not traced.

OBSERVED: RaptureFacialIgnoreBlinkClip has 3 records in 2 schedulers with n of
-3, -23 and 0. RaptureFacialIgnoreLipSyncClip has 5 records in 4 schedulers
with n of 2 (twice), -4, -8 and -247. All are 0x14 bytes with key entry
byte 0. The class name literal `RaptureFacialIgnoreBlinkClip` also occurs in
71 files below `client/chara`.

## RaptureFacialPoseForMccClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `0x10` | 32 | name, NUL terminated ASCII | `0x00831EFA` |
| `0x30` | 4 | `s32` flags | `0x00831EF6` |
| `0x34` | 4 | `s32` fade | `0x00831EF2` |
| `0x38` | 4 | `s32`, passed plus 1 as hold | `0x00831EEB` |

STATIC. Slot 1 calls `0x0065E910(actor, name, flags, fade, hold)`, which calls
the [expression request](../actor/expression-stack-and-lip-object.md#expression-request)
`0x007A6210` with ECX at actor `+0x1BC`. The field names are those of that
page. [RaptureFacialPoseForSchClip](cut-scheduler-clip-payloads-ranks-7-13.md#rapturefacialposeforschclip)
reaches the same request through `0x0065E8D0` with a constant hold of -1.
A stored `D+0x38` of -1 therefore gives hold 0, and a stored 0 gives hold 1,
which takes the stack test that the expression page records for a hold above
0.

OBSERVED: one record in the `client/cut` schedulers, 0x40 bytes with key entry
byte 1. Its name is `cfxf_fear`, the three numbers are 0 and `D+0x3C` is 0.
The class name literal occurs in 3,810 files below `client/chara` and 1,232
files below `client/cut`, outside the parsed schedulers.

## RaptureCharaShapeAnimeClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `0x10` | 32 | shape name, NUL terminated ASCII | `0x00825946` |
| `0x30` | 4 | `f32` target value | `0x0082593E` |
| `0x34` | 4 | `s32` update count | `0x0082593B` |

STATIC. Slot 1 calls `0x0065E5E0(actor, name, target, count)`. That routine
requires the object at actor `+0x2B10` and a true answer from `0x00850F00` on
it, then calls `0x00852F30(name, count, target)` with ECX at actor `+0x2608`.
`0x00850F00` follows `+4` and then `+0x40` of the object, calls virtual `+4`
of the result and returns byte `+0x36` of that answer when bit 7 of its byte
`+3` is set, and 0 otherwise. The meaning of that test was not traced.

STATIC. `0x00852F30` takes the model object M, which is the dword at `+0xD8`
of the result of actor virtual `+0x11C`. It reads the current value of the
name through `0x00C39BC0`, or 0.0 without M, allocates a 0x34 byte node and
appends a pointer to it to the list at `+0x0C` of its object. The name is
copied by `0x009D29FB` with a destination size of 0x20, a routine that was not
read:

| Node offset | Value |
| --- | --- |
| `+0x00` | the name |
| `+0x20` | step, 0 |
| `+0x24` | count |
| `+0x28` | start value, the current value |
| `+0x2C` | target value |
| `+0x30` | last written value |

A count of 0 stores 1 in both the step and the count
(`0x00852FC3..0x00852FCD`). The update compares the step with the count as
signed values and converts both with `cvtsi2ss`
(`0x00852DEF..0x00852E08`), so a negative count removes the node on its first
update without a write.

STATIC. The actor update `0x006679C0` calls `0x00852D90` on actor `+0x2608`
once per update (`0x006680E7`). It runs only while bit 0 of the first byte of
the object is set, which the CharaActor initializer sets through `0x00852CB0`
(`0x00664A68`). For each node whose step is not above its count it computes
`start + (step / count) * (target - start)`, adds 1 to the step and calls
`0x00C3B630(name, value)` on M (`0x00852DEF..0x00852E57`). A node whose step
is above its count is removed. After a pass that computed a value it sets bit 1
of byte `M+0x396` and jumps to `0x00C3AB40` on M. The value therefore reaches
the target on update count + 1 after the clip and stays there. A count of 0
writes the target on the first update.

STATIC. Which names are accepted. `0x00C39BC0` and `0x00C3B630` walk a singly
linked list from `M+0x370` through `0x00C3CAC0`, which compares the whole name
with the string of each entry. A found entry has its float at `+0x24` read or
written. When no entry matches, `0x00C3B630` allocates 0x28 bytes, constructs
an entry from the name and the value (`0x00C3CB30`) and links it at the head
of the list (`0x00C3B68E..0x00C3B6DA`). The clip side holds no table of shape
names or ids. Which names a model's shape data answers to is decided by the
reader of that list, which belongs to the renderer and was not traced.

A second entry point `0x0065BFE0` has the same two tests and the same call
(`0x0065C00E`). No direct call or 32-bit reference to it was found.

OBSERVED: 18 records in one scheduler, all 0x38 bytes with key entry byte 0.
The names are `shp_ta_a` (9 records) and `shp_ta_b` (9 records), each
followed by zero bytes. The target is 0.0 in 11 records and 1.0 in 7. The
count is 0 in 12 records and 120, 150 or 200 in the rest.

## RaptureCharaAttrShowHideClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `0x10` | 32 | attribute name, NUL terminated ASCII | `0x0082668A`, `0x008266A8` |
| `0x30` | 1 or 4 | `s8` value with key entry byte 1, otherwise `s32` | `0x008266A1`, `0x00826684` |
| `0x31` | 1 | `u8` apply flag, read only with key entry byte 1 | `0x0082669D` |

STATIC. Slot 1 reads the [class key entry byte](cut-scheduler-clip-payloads.md#class-key-entry)
through slot 40 (`0x00826671..0x0082667F`). With the byte equal to 1 it calls
`0x00662B60(actor, name, s8(D+0x30), u8(D+0x31) != 0)`. With any other byte it
calls `0x00662B60(actor, name, s32(D+0x30), 0)`.

STATIC. `0x00662B60` takes M as above and calls
`0x00C3AE20(name, value == 0)` on it. When its last argument is nonzero it
then calls `0x00C3AEB0(0)` on M. A missing M skips both.

STATIC. `0x00C3AE20` walks the M array at `+0x36C` (count at `+0x368`, stride
0xB0), and for each element the parts that `0x00C32C10` returns for the
indexes below the element dword `+0x80`. On each part it calls `0x00C42240`.
That routine walks the pointer table at `+0x108` of the part's data object
(part `+0x1C`), whose count is the word at `+0x100`. The name of a table entry
is at the entry address plus the byte-swapped dword at entry `+8`. For the
first entry whose name equals the clip name it stores the flag as one byte at
index i of the byte array at part `+0x3C`, and returns
(`0x00C42260..0x00C422E5`). Every part of the model is visited, so one clip
sets the attribute on every part that names it.

STATIC. `0x00C3AEB0(0)` calls `0x00C41D80(0)` on every part in the same walk.
With argument 0 and a nonempty byte array that routine passes the array to
`0x00C71BB0` on the part's data object and, on a true answer, to `0x00C71F60`
(`0x00C41E66..0x00C41EA0`). Those two were not read.

INFERRED. The stored byte is 1 for a record value of 0, so the array holds
hide flags and a nonzero value shows the attribute. The apply flag pushes the
array to the draw data at once. The clip toggles named attributes of the model
data, not bits of an actor word, and the set of names comes from the model
file.

Slot 3 is the base slot, so the clip adds no write of its own at its end. No
earlier state is saved.

OBSERVED: 8 records in 3 schedulers, all 0x34 bytes with key entry byte 1, so
only the one-byte form ships. The names are `atr_tv_a` (3 records),
`atr_tv_b` (3), `atr_tv_c` (1) and `atr_tv_d` (1). The value is 0 in 5 records
and 1 in 3. The apply flag is 1 in all, and `D+0x32..D+0x33` are 0.

## RapturePhysicsIgnoreLookAtClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `0x10` | 4 | not read by the class | |
| `0x14` | 4 | `u32` end tick, returned by slot 8 | `0x00822313` |
| `0x18` | 1 | `u8`, nonzero selects slot 0 | `0x008223A1` |
| `0x19` | 1 | `u8`, nonzero selects slot 1 | `0x008223AA` |
| `0x1A` | 2 | not read by the class | |

No read of `D+0x10` or of `D+0x1A..D+0x1B` was found in slots 1, 3, 8 and 29.
The table ends at `D+0x1C`, 28 bytes with the header. That is the one record
size the
[motion control block class table](acb-mcb-container-layouts.md#clip-classes)
lists for this class, with revision byte 0. The container around the record is
described on that page and is not repeated here.

STATIC. The constructor clears the two bytes at clip `+0x38` and `+0x39`
(`0x0082229C`). Slot 1 requires a nonnull result of `0x00A20030` followed by
`0x0060B360`, the owner chain of the [utility clips
page](cut-actor-utility-clips.md#classes). For index 0 when `D+0x18` is
nonzero and for index 1 when `D+0x19` is nonzero it stores 1 at clip
`+0x38 + index` and calls `0x0065E880(actor, index, 1)` (`0x008223B3..0x008223E9`).
Slot 3 calls the base end, applies the same owner test and calls
`0x0065E880(actor, index, 0)` for each index whose clip byte is set
(`0x00822474..0x0082248E`). The clip byte is stored before the call at start,
so the end call is made for each index the clip selected, whether or not the
start call wrote the flag. Neither slot 1 nor slot 3 clears a clip byte.
Slot 8 returns `u32(D+0x14)`, which
the timing page reads as the end tick.

STATIC. `0x0065E880` loads the dword at `+0x68` of the object at actor
`+0x118`. When that pointer is nonnull and its byte `+0x180` (read through
`0x0060F5E0`) is nonzero, the routine returns without a write
(`0x0065E899..0x0065E8AD`). Otherwise it calls `0x00853630(index, flag)` with
ECX at actor `+0x2620`. That routine sets or clears flag `0x10` in the flag
dword at `+4` of the 0x40 byte slot at `+0x10 + index * 0x40`, for an index
below 3.

The object at actor `+0x2620` is the look-at
[actor controller](../actor/chara-look-at-consumers.md#actor-controller). That
page records flag `0x10` as the flag that blocks the activation of a slot and
ends its active state, names `0x0065D020` as a second caller of `0x00853630`,
and binds slot 0 of group 0 to the constraint `k0` and slot 1 to `s0`. The
pointer at `+0x68` of the actor `+0x118` object is read on the
[chase gate page](../actor/remote-actor-chase-gate.md) as the cached
CutManagerActor, and its byte `+0x180` as set while a cut plays (INFERRED
there).

INFERRED. The clip switches the `k0` and `s0` look-at constraints of its actor
off for its duration, and its request is ignored while a cut is playing.

What receives the clip. The flag lands in the look-at actor controller at
actor `+0x2620`, in the flag dword of controller slot 0 or 1. The clip calls
no listener slot and reaches no IK object directly. The consumer of flag
`0x10` is the slot activation recorded on the actor controller page.

OBSERVED: no record of this class is in a `client/cut` scheduler. The class
name literal occurs in 5,823 files below `client/chara`, 971 below
`client/cut` and 9 below `client/vfx`. The records are in motion control
blocks, where the class table linked above counts them.

## RaptureIKTargetLimitClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `0x10` | 1 | `u8`, nonzero enables the rows | `0x008302D9` |
| `0x11` | 1 | `s8` row count | `0x00830333` |
| `0x12` | 2 | not read by slot 1 | |
| `0x14` | 2 | `s16` string index, name A, the physics group | `0x00830240` |
| `0x16` | 2 | `s16` string index, name B, the IK member | `0x0083025C` |
| `0x18` | 4 | `f32`, vertical limit to `O+0xB4` | `0x008302DD` |
| `0x1C` | 4 | `f32`, vertical limit to `O+0xB8` | `0x008302EB` |
| `0x20` | 4 | `f32`, horizontal limit to `O+0xC0` | `0x008302F9` |
| `0x24` | 4 | `f32`, horizontal limit to `O+0xBC` | `0x00830307` |
| `0x28` | 4 | `f32`, added to both vertical limits | `0x00830315` |
| `0x2C` | 4 | `f32`, added to both horizontal limits | `0x00830323` |
| `0x30` | 4 | not read by slot 1 | |
| `0x34` | 0x64 each | rows | `0x00830357` |
| row `+0x00` | 2 | `s16` string index, row name | `0x00830364` |
| row `+0x02` | 2 | not read by slot 1 | |
| row `+0x04` | 96 | eight groups of three `f32` | `0x008303B0..0x0083043D` |

The roles of name A, name B and the six floats come from the
[consumer](#consumer-of-the-entry) below, not from slot 1. O is the
`LookAtIKObject` of the
[look-at record page](../actor/look-at-ik-record-and-solver.md#record-to-object-field-map).
A record with n rows ends at `D + 0x34 + n * 0x64`. The record sizes that the
[motion control block class table](acb-mcb-container-layouts.md#clip-classes)
lists for the key `IKTargetLimitClip` are 452, 352 and 52 bytes, which are
that end for 4, 3 and 0 rows. The container around the record is described on
that page and is not repeated here.

A string index is resolved through `0x00A20080`, the scheduler `String` table
lookup of the
[look-at clip section](cut-scheduler-clip-payloads.md#rapturephysicslookatclip).
For name A and name B a negative index gives no name. The row index is passed
without that test.

STATIC. Slot 1 requires record slot 7, a nonnull character listener (virtual
`+0x24` of the object at clip `+0x24`) and a CharaActor. It returns without a
request unless both names are present and nonempty
(`0x00830278..0x00830294`). It builds a request whose first dword is the
dword at context `+8` (`0x008302B1..0x008302C0`), followed by name A, name B
and the six floats in record order. With `D+0x10` zero, or a row count of 0,
it passes the request on with no rows (`0x0083034D`) and then jumps to
`0x00830460`, which passes the same request a second time at `0x00830472`.
Otherwise each row of a positive count adds
its name and eight four-float vectors, each made of three record floats and
the constant 1.0 (`0x00F54F70`), through `0x00830CB0`, and the request is
passed on once at `0x00830472`. Both sites call `0x00849F40` with ECX at actor
`+0x1264`.

STATIC. Row filter. A byte is set when actor `+0xE0` equals `0x7FFFFFFF` and
bit 4 of actor byte `+0x2B74` is set (`0x00830221..0x0083023B`). While it is
set, a row is kept only when `strstr` (`0x009D6090`) finds `j_sebo_c`
(`0x01033E0C`) in the row name (`0x00830371..0x0083038C`). The same actor test
selects the extra names of
[PhysicsEnableClip](cut-actor-utility-clips.md#physicsenableclip). `j_sebo_c`
is the first chain joint of the `pc/c001` look-at record on the
[LookAtIKObject page](../actor/look-at-ik-record-and-solver.md#record-to-object-field-map).

STATIC. Slot 3 calls the base end, repeats the three tests and jumps to
`0x00849DE0` with ECX at actor `+0x1264` and the dword at context `+8`
(`0x0083014F..0x0083015F`). Slot 8 is the base slot, so the scheduler gives
the clip a duration of 0 ticks.

STATIC, call boundary. `0x00849F40`, `0x00849DE0` and the insert `0x00849E80`
all require bit 9 of actor `+0x2B70` (`0x0065DF80`), a zero answer of actor
virtual `+0x268` (`0x0065DF20`) and a nonnull answer of actor virtual
`+0x258`. The object keeps entries in two 0x18 byte containers at `+0x04` and
`+0x1C`. The first dword of an entry is its key.

- `0x00849F40(request)` walks the container at `+0x1C` and then the one at
  `+0x04`. For the first entry whose key equals the request key it copies the
  request into the entry through `0x0084E100` and returns. `0x0084E100`
  stores the key dword, passes request `+4` to `0x0084DE20` on entry `+4`,
  a routine that was not read, and copies the float at `+0x68`. When no entry
  matches it returns without a write (`0x00849FB1..0x0084A04E`). When the
  match is the first entry it looked at, it then calls `0x00849BC0(1)`.
- `0x00849E80(entry, flag)` is the only routine read here that passes an
  entry to a container, the one at `+0x04` for a nonzero flag and `+0x1C`
  otherwise (`0x00849EF0..0x00849EFD`, through `0x0084ECF0`, whose body was
  not read). It calls `0x00849CC0(0, 3)` before that and `0x00849BC0(3)`
  after it. Its direct calls are at `0x007B78A7` and `0x007B8C5F`.
- `0x00849DE0(key)` calls `0x00849CC0(key, 3)`. That routine takes the first
  nonempty container in the same order. When the key is 0 or equals the key
  of that container's first entry, it copies the entry to the slot at `+0x34`
  of the object (`0x0084F100`) and stores 3.0 in the float at `+0x68` of the
  result of `0x006B4670` on that slot (`0x00849D36..0x00849D80`). When the
  key differs it returns without looking at the other container. Its only
  calls on a container are the two iterator reads `0x0084B8D0` and
  `0x0084B910`.
- `0x00849BC0(n)` copies the first entry of the first nonempty container to
  the slot at `+0x44` and stores n as a float at `+0x68` of the result of
  `0x0084BB20` on that slot (`0x00849C36..0x00849C6D`).

INFERRED. The key is a motion object. The two insert sites lie in the motion
request code that the
[gesture layering section](../actor/chara-scheduler-release.md#layering-of-gesture-motions)
names as untraced calls with the first motion object. Slot 1 of
RapturePhysicsEnableDrawClip calls virtual `+0x10` of the context `+8` object
to read a tick value, which is the time slot of an `MccObject` on the
[layer motion objects](../actor/crafting-presentation.md#layer-motion-objects)
rows. So a motion request creates the entry, and the clip of that motion's
scheduler fills it. The floats 3.0 and 1.0 of the slots at `+0x34` and
`+0x44` are countdowns, as the consumer section below shows.

### Consumer of the entry

STATIC. The step. `0x0084A080(dt)` reads the two slots of the object, the
clip end copy at `+0x34` (count at `+0x3C`) and the front entry copy at
`+0x44` (count at `+0x4C`). It returns when both are empty. When both are
filled and their first dwords are equal it empties both through `0x0084E6A0`
and returns (`0x0084A0F6..0x0084A10B`). Otherwise:

- It subtracts `dt` from the float at `+0x68` of the element that
  `0x006B4670` returns for the `+0x44` slot. A result
  not above 0 marks that slot as due (`0x0084A129..0x0084A156`).
- For a filled `+0x34` slot it subtracts `dt` from the same float of that
  slot's element unless
  the other slot is due. When the other slot is due or the result is not
  above 0, it calls the release `0x00849AE0` with the slot's request and
  empties the slot (`0x0084A159..0x0084A1A5`).
- For a due `+0x44` slot it calls the apply `0x00849A00` with the slot's
  request and empties the slot (`0x0084A1AA..0x0084A1C5`).

The step has two callers. `0x00660C30` calls it with 1.0 on actor `+0x1264`
(`0x00660C8F`) behind the three gates of the call boundary above. Its only
reference is cell `0x00FC0F78`, slot 145 of the CharaActor vtable
`0x00FC0D34`. The caller of that slot was not traced. The other caller is the
erase below. So the 1.0 that `0x00849BC0(1)` stores is used up by one call of
slot 145, and the 3.0 of the clip end copy by three.

STATIC. The apply. `0x00849A00` builds a descriptor from the request, name A,
name B and the six floats, and calls `0x00848920` with it and the row list at
request `+0x50`. `0x00848920` takes the actor at `+0x00` of the object, the
result of actor virtual `+0x12C` and the controller from virtual `+0x40` of
that result. It then does what the engine listener slot 40 does on the
[motion and constraint clips page](cut-plugins-motion-constraint-clips.md#iktargetlimitclip):

- Virtual `+0x0C` of the `+0x12C` object resolves name A to a group index,
  and `0x00ACB1B0` on that group resolves name B to a member index. A failed
  lookup ends the routine without a write (`0x0084899B..0x008489D4`).
- With f0 to f5 the six floats in record order, it forms `f0 + f4`,
  `f1 + f4`, `f3 + f5` and `f2 + f5`, each multiplied by 180.0
  (`0x00F62F40`) and divided by the double at `0x00F62F48`,
  3.1415927410125732 (`0x008489DA..0x00848A9B`).
- `0x00AC9AA0(group, member, vector)` requires the dword at group `+4` to be
  7 and calls `0x00ACB330` on the group. That routine requires slot 5
  (`+0x14`) of the member at group `+0x44` to return 2, multiplies the four
  values by 0.017453292 (`0x010A90FC`) and passes them to `0x00AE9E30` on the
  member.
- `0x00AE9E30` with byte `O+8` zero stores the four values, each times
  57.295776 (`0x010A978C`), at `O+0xB4`, `O+0xB8`, `O+0xBC` and `O+0xC0`
  (`0x00AE9E39..0x00AE9E81`). Its branch for a nonzero byte, from
  `0x00AE9E8F`, reads the same four fields and was not read to its end.
- For each row, `0x00ACB240` on the group resolves the row name to its
  position in the name list (count at `+0x10`, list at `+0x0C`) of a member
  record whose type byte `+0x08` is 2 (`0x00ACB283..0x00ACB2EE`), and
  `0x00AC9AD0(group, member, row, vectors, 0.33333334)` (`0x00FBAC48`) calls
  `0x00ACB3A0`. That routine has the same type code test, multiplies the
  first three components of each of the eight vectors by 0.017453292 and
  calls `0x00AE9220` on the member, which was not read past its entry.

Slot 5 of `LookAtIKObject` (vtable `0x010A92E4`), `0x00B8D680`, returns 2.
The fields `O+0xB4..O+0xC0` are the range of the
[look-at record map](../actor/look-at-ik-record-and-solver.md#record-to-object-field-map),
and `0x00AECBB0` clamps the vertical goal to `O+0xB4..O+0xB8` and the
horizontal goal to `O+0xBC..O+0xC0`, as the
[look-at additions](../actor/foot-placement-and-hip-ik.md#look-at-additions)
record. So the look-at solver consumes the limit.

STATIC. The release. `0x00849AE0` builds the same descriptor and calls
`0x00848C30`, which repeats the two lookups and calls `0x00AC9B10(group,
member)`. That reaches `0x00ACBBF0`, which reads the four floats at `+0x44`,
`+0x48`, `+0x4C` and `+0x50` of the member's definition record, the range
columns of the look-at record map, and passes them through the same type
code test and the same scaling to `0x00AE9E30` (`0x00ACBC18..0x00ACBCA7`).
For each row it calls `0x00AC9B40(group, member, row)`, which calls
`0x00ACBCC0` with a float of 0.0. `0x00ACBCC0` takes the row entry of the
member's definition record through the list at record `+0x0C`, reads the 24
floats at `+0x10..+0x6C` of that entry as eight vectors with a fourth
component of 1.0 (`0x00F54F70`) and calls `0x00ACB3A0` with them and the
float (`0x00ACBCEE..0x00ACBEA7`). So the row values of the record go back
through the same type code test. `0x00849AE0`
has one more call, at `0x0084A485`, which was not read.

STATIC. The erase. `0x0084A200(key)` has the three gates, calls
`0x00849CC0(key, 1)`, walks both containers and passes each entry whose key
equals the argument to `0x0084F5F0`, then calls `0x00849BC0(1)` and the step
with 1.0 (`0x0084A278..0x0084A320`). `0x0084F5F0` was not read. Its position
in the walk fits a removal of the entry (INFERRED). The calls of
`0x0084A200` are at `0x007A94C7` and `0x007AFA29`, each after a call of
`0x0084AC50` with the same key on actor `+0x1200`.

So the clip end does stop the limit. Slot 3 leaves the container entry in
place, but its copy at `+0x34` reaches the release after three steps, or at
once when another entry becomes due, and the release writes the range of the
skeleton record back. One case has no release. When the step finds both
slots filled with the same key it empties both, and neither the apply nor the
release runs for them.

Relation to the leg IK finding. The
[foot placement and hip IK page](../actor/foot-placement-and-hip-ik.md) finds
that the skeleton loader builds no `FootPlacementIKObject` and no
`HipAdjustmentIKObject`, and that no statically visible code constructs a
`RagdollInstance`. The limit of this clip does not depend on any of them. Its
only receiver is a member with type code 2 of a kind 7 group, which is the
look-at object that the loader does build. Slot 5 of `FootFixationIKObject`
(`0x010A90C4`), `FootPlacementIKObject` (`0x010A9088`) and
`HipAdjustmentIKObject` (`0x010A9230`) returns 5, 4 and 0 (`0x005D29B0`,
`0x00602600`, `0x00AB7340`), so `0x00ACB330`, `0x00ACB3A0` and `0x00ACBBF0`
write nothing to such a member even when name B selects one.

INFERRED. The six floats are angles in radians. The apply multiplies each sum
by 180.0 over pi, and `0x00ACB330` multiplies by pi over 180.0 before the
store. The engine class of the same key reads the same six offsets and makes
the first conversion in its slot 1. The Rapture slot 1 copies them unscaled
and leaves the conversion to `0x00848920`.

UNPROVED. The meaning of the 24 floats of a row. `0x00ACB3A0` scales them by
pi over 180.0, which fits angles in degrees, and their use lies in
`0x00AE9220`. No record payload was parsed for this page, so no shipped value
is given here.

OBSERVED: no record of this class is in a `client/cut` scheduler. The key
literal `IKTargetLimitClip` occurs in 6,698 files below `client/chara` and
2,444 below `client/cut`. The records are in motion control blocks, where
the class table linked above counts them under that key.

## RapturePhysicsEnableDrawClip

| Offset | Width | Field | Read at |
| --- | ---: | --- | --- |
| `0x10` | 1 | `u8` entry count | `0x008310C3` |
| `0x12` | 2 | `u16` frame count, used by slot 8 | `0x00830F93` |
| `0x14` | | entries | `0x008310C7` |
| entry `+0` | 4 | dword, copied to the request | `0x00831108` |
| entry `+4` | 1 | `u8` L, the byte length of the name field | `0x0083112A` |
| entry `+5` | 1 | `u8`, bit 2 is copied to the request | `0x0083110E..0x00831115` |
| entry `+7` | L | NUL terminated name | `0x008310DE` |

The next entry is at entry `+ L +` clip `+0x3C`, and the constructor stores 7
at clip `+0x3C` (`0x00830E91`). The entry shape matches the current form of
[PhysicsEnableClip](cut-actor-utility-clips.md#physicsenableclip). The
constructor also stores at clip `+0x38` whether byte `+4` of its second
argument is 0 (`0x00830E8D..0x00830E9B`). That byte reads as the class key
entry byte (INFERRED from the slot 40 read on this page). The four slots read
here do not use that byte. Slot 29 walks the entries and returns the record
end rounded up to 4.

STATIC. Slot 1 applies the same three tests as RaptureIKTargetLimitClip. It
builds a request whose first dword is the dword at context `+8` and appends
one 0x24 byte element per entry, holding the name, the entry dword and the
flag bit (`0x008310D0..0x0083114A`, append `0x008319E0`). It passes the
request to `0x0084B130` with ECX at actor `+0x1200`.

STATIC. Slot 1 then stores a frame number at clip `+0x40`
(`0x00831160..0x008311CA`). It converts the tick value that virtual `+0x10` of
the context `+8` object returns to a frame as ticks times 30.0
(`0x00FA7B18`) over 300000.0 (`0x00F67020`), truncated, and subtracts the
clip's elapsed ticks (slot 9) over 10000.0 (`0x00FE0570`). Slot 8 returns
`(u16(D+0x12) + clip+0x40 + 1) * 300000 / 30` (`0x00830F90..0x00830FB7`), so
the end tick is the begin frame plus the frame count plus 1, at 10000 ticks to
a frame.

STATIC. Slot 3 calls the base end, repeats the tests and jumps to `0x0084AFD0`
with ECX at actor `+0x1200` and the dword at context `+8`
(`0x00830F6F..0x00830F7F`). `0x0084B130` has the three gates and the container
walk of `0x00849F40` under RaptureIKTargetLimitClip. It passes the request to
`0x0084F020` on the entry with the same key, calls `0x0084AA30(1)` when that
entry was the first one looked at, and makes neither call without a match.
`0x0084F020` stores the key dword, passes request `+4` to `0x0084E730` on
entry `+4` and copies the float at `+0x18`. `0x0084AFD0` has the same three
gates and calls `0x0084AB30(key, 3)` for a nonzero key. The insert is
`0x0084B070`, called at `0x007B7863` and `0x007B8BF3`. `0x0084E730`,
`0x0084AB30` and `0x0084AA30` were not read, so whether the end call clears
the entry is UNPROVED.

UNPROVED. What the object at actor `+0x1200` does with a listed name, and the
meaning of the entry dword and of bit 2. The name suggests a debug or draw
switch of the named physics sets, and no instruction read here confirms it.

OBSERVED: no record of this class is in a `client/cut` scheduler. The key
literal `PhysicsEnableDrawClip` occurs in 3,653 files below `client/chara`,
1,059 below `client/cut` and 4 below `client/vfx`.

## Corpus

OBSERVED. The walk of the `client/cut` schedulers returns records for six of
the nine classes, with the counts of the
[census table](cut-scheduler-clip-class-census.csv): RaptureFacialBlinkClip
1,259, RaptureCharaShapeAnimeClip 18, RaptureCharaAttrShowHideClip 8,
RaptureFacialIgnoreLipSyncClip 5, RaptureFacialIgnoreBlinkClip 3 and
RaptureFacialPoseForMccClip 1. It returns none for `IKTargetLimitClip`,
`PhysicsEnableDrawClip` and `RapturePhysicsIgnoreLookAtClip`.

OBSERVED. The file counts for class name literals on this page come from a
byte search of every file below `client/chara`, `client/cut` and `client/vfx`.
A count says that the text occurs in the file. It does not say which embedded
resource holds it.

OBSERVED, on the [ACB and MCB page](acb-mcb-container-layouts.md#clip-classes).
The motion control blocks of the install hold records under the keys
`IKTargetLimitClip`, `RapturePhysicsIgnoreLookAtClip`,
`RaptureFacialPoseForMccClip`, `PhysicsEnableDrawClip` and
`RaptureFacialIgnoreBlinkClip`. That page gives the container layout, the
counts and the record sizes, and states that a clip record there has the
header of a scheduler clip record. The field tables of
RapturePhysicsIgnoreLookAtClip and RaptureIKTargetLimitClip on this page end
at the record sizes listed there. No record payload was parsed for this page,
so the field tables of the three classes without scheduler records still rest
on the slot 1 instructions for their values.

INFERRED. A motion control block resolves its classes through the second
registry. The
[utility clips page](cut-actor-utility-clips.md#raptureautowavestartclip-and-raptureautowaveendclip)
makes the same observation for RaptureMccStopAndAutoWaveClip inside `SEDBMCB`
blocks.

## Open

- What returns the lip mode from 3 after a timed lip hold runs out. The lip
  update only resets the timer, and the start `0x007A3840` was not read here.
- The unit of the hold value n of the two ignore clips, which is the unit of
  the float argument of the actor update `0x006679C0`.
- Whether a field actor in a talk runs any of the three facial clips. The
  clips are scheduler records. No sender of a talk was traced to a scheduler
  that holds them.
- How a `client/cut` scheduler resolves the one RaptureFacialPoseForMccClip
  record when the only literal reference to its key inserts into the second
  registry.
- The row floats of RaptureIKTargetLimitClip and their reader `0x00AE9220`,
  the branch of `0x00AE9E30` for a nonzero byte `O+8`, and any shipped
  value.
- The caller of CharaActor slot 145, which sets how often the step
  `0x0084A080` runs, the second call of `0x00849AE0` at `0x0084A485`, and
  `0x0084F5F0`.
- The object at actor `+0x1200`, the entry dword and bit 2 of
  RapturePhysicsEnableDrawClip.
- The engine `PhysicsEnableDrawClip` behind the erased key, and the second
  reference to its literal at `0x00A4D217`.
- `0x0084AB30` and `0x0084AA30` of the actor `+0x1200` object, and whether
  that object has a step like the one of the actor `+0x1264` object.
- A direct read of the context constructor that would name the object at
  context `+8`.
- The test `0x00850F00` on the object at actor `+0x2B10` that gates a shape
  animation, and the renderer reader of the list at `M+0x370`.
- `0x00C71BB0` and `0x00C71F60`, which receive the attribute byte array, and
  who applies the array when the apply flag is 0.
- The caller of the second shape entry point `0x0065BFE0`.
- The bytes that no slot reads: `D+0x10` and `D+0x1A..D+0x1B` of
  RapturePhysicsIgnoreLookAtClip, and `D+0x12`, `D+0x30` and row `+0x02` of
  RaptureIKTargetLimitClip.

## Reproduction

```text
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x826610 --stop-address=0x826fa0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x8258e0 --stop-address=0x825980 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x822250 --stop-address=0x8224c0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x830020 --stop-address=0x831220 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x831e90 --stop-address=0x831f30 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x65e5e0 --stop-address=0x65ea20 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x662b60 --stop-address=0x662be0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x7a3300 --stop-address=0x7a3430 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x7a3900 --stop-address=0x7a3980 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x7a9a00 --stop-address=0x7a9c30 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x852d90 --stop-address=0x853030 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x853630 --stop-address=0x853660 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x848920 --stop-address=0x848d20 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x849a00 --stop-address=0x84a330 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x660c30 --stop-address=0x660c96 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xac9aa0 --stop-address=0xac9b70 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xacb1b0 --stop-address=0xacb4b0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xacbbf0 --stop-address=0xacbeb4 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xae9e30 --stop-address=0xae9e90 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xa1d44f --stop-address=0xa1d49e ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xa26b00 --stop-address=0xa26b1e ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x84afd0 --stop-address=0x84b270 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xc3ae20 --stop-address=0xc3af30 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xc42240 --stop-address=0xc422f0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xc3b630 --stop-address=0xc3b700 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x636310 --stop-address=0x636de0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x637040 --stop-address=0x6374c0 ffxivgame.exe
```

Read 42 dwords at each main vtable and at `0x01097E64`, the strings at
`0x01033E0C` and at the key literals of the registration table, the float at
`0x00F54F70` and the binary64 values at `0x00FA7B18`, `0x00F67020` and
`0x00FE0570`. Search the code section for the 32-bit value of each key literal
and for relative calls to each actor entry point. For the consumer section
read the floats at `0x010A90FC`, `0x010A978C` and `0x00FBAC48`, the binary64
values at `0x00F62F40` and `0x00F62F48`, the dword at `0x00FC0F78`, slot 5 of
the vtables `0x010A92E4`, `0x010A90C4`, `0x010A9088` and `0x010A9230`, and
slots 7 and 22 of the base clip vtable `0x01097E64`.

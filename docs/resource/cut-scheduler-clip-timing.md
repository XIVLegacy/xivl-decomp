# Cut scheduler clip timing

This page records how the retail 1.23b client starts and ends the clips of an
embedded `SEDBSCB` scheduler. It names the clip fields that carry the start and
the end, the unit of those fields, and the scheduler routines that compare them
with the scheduler time. It covers the twenty classes of the
[first payloads page](cut-scheduler-clip-payloads.md), the
[second payloads page](cut-scheduler-clip-payloads-ranks-7-13.md) and the
[third payloads page](cut-scheduler-clip-payloads-ranks-14-22.md). The record D
and its offsets are those of the [clip layout](cut-scheduler-clip-layout.md#clip-records).
All values are little-endian. S is the scheduler object, and `S+0x..` names a
field of it.

## Evidence

The evidence identity, tools and tier labels are those of the
[first payloads page](cut-scheduler-clip-payloads.md#evidence). The manifest
[scb_clip_classes.json](../../config/scb_clip_classes.json) records the timing
instruction/constant byte checks in `staticChecks` and their relationships in
its `timing` section.
`tools/verify_scb_clip_classes.py --exe <ffxivgame.exe>` compares them with the
pinned image, and `--install <game-root>` checks the OBSERVED invariants against
the `client/cut` tree.
The additional [ActionClip limit writers](#actionclip-limit-writers) use the
separate original-PE byte/decode verification described in the linked
[child-delivery reproduction](scb-clip-factory-composition.md#other-checked-entries-and-reproduction).

## Time unit

The scheduler clock counts ticks.

| Item | Locator | Value |
| --- | --- | --- |
| Ticks per second constant | double at `0x00f67020` | 300000.0 |
| Ticks per frame | dword at `0x012ed240` | 10010 in the image |
| Ticks per frame setter | `0x00a20490` | Stores the truncation of 300000.0 / f for a float f. |
| Frame rate helper | `0x00a204b0` | Returns 300000.0 / ticks per frame as a float. |
| Clock advance | `0x00a204d0` | Adds the truncation of ticks per frame times the clock rate to the 64 bit time at clock +8. A nonzero pending delta at clock +0x10 is added to that step once and cleared, and a negative sum is clamped to 0. |
| Pending delta setter | `0x00a203c0` | Stores its dword argument at clock +0x10, or adds it when its byte argument is nonzero. |
| Clock rate | `0x00a203b0` | Returns the float at clock +0x14, or 1.0 when the byte at clock +0x18 is 0. |
| Clock initializer | `0x00a20310` | Sets the time to 0, the rate to 1.0 and the byte at +0x18 to 1. |
| Motion frame rate constant | double at `0x00fa7b18` | 30.0 |
| Frame number | `0x00a1b860` through `0x00a203e0` | The 64 bit clock time at clock +8 divided by ticks per frame, as a signed 64 bit division. |
| Milliseconds per second constant | double at `0x00f91c48` | 1000.0 |

The scheduler keeps its clock at S+0xd0. The motion code converts ticks to frames
by multiplying by 30.0 and dividing by 300000.0 (`0x007ad020`, used by the
[blend clip](cut-scheduler-clip-payloads-ranks-7-13.md#rapturenqmotionblendonoffclip)).
DepthOfFieldClip slot 2 divides the elapsed ticks by the ticks per frame.

INFERRED: a tick is 1/300000 of a second and f is a frame rate in frames per
second, so a frame is 300000 / f ticks. The image value 10010 is the truncation
of 300000 / 29.97. A value of f of 30 gives 10000 ticks per frame, and 10000
divides every start tick in the install.

STATIC, with one UNKNOWN: the float passed to the setter comes from slot 2 of
the object that slot 4 of the object at `[manager +0x74] + 4` returns in `0x00a025c0`, and from
the observer method `0x00a036e0`. For the ordinary update through `0x00a025c0`
the object is the shared ApplicationConfiguration, whose selected initializer
writes f = 30.0, giving 10000
([ordinary clip delta](ferry-door-schedulers.md#conditional-ordinary-clip-delta)).
The float that the observer path passes was not traced. A consumer can use
10000 for the ordinary update with that configuration retained.

## Clip start and end

Every clip is an object that holds D at clip +0x14 and a key entry at +0x18.
The scheduler reads the timing of a clip through these virtual methods.

| Slot | Method | Reads |
| ---: | --- | --- |
| 7 | `0x00a21070` | `u32(D+4)`, the start tick |
| 8 | `0x00a21080` | Jumps through slot 7, so the end tick is the start tick unless a class overrides it. |
| 9 | `0x00a210a0` | Clip +0x28, the elapsed ticks. |
| 11 | `0x00a210e0` | Clip +0x1c, the state. |
| 13 | `0x00a21100` | Clip +0x20, the phase word. |
| 19 | `0x00a21160` | Bit 16 of clip +0x30, the abort bit. |

Slot 12 (`0x00a210f0`) sets the phase word and slot 18 (`0x00a21140`) sets the
abort bit. The duration of a clip is slot 8 minus slot 7. A class that does not
override slot 8 has a duration of 0.

| Class | Start | End | Phase and abort calls |
| --- | --- | --- | --- |
| SetPosClip | `u32(D+4)` | the start tick | none |
| MotionClip | `u32(D+4)` | `u32(D+0x18)` | slot 18 with 1 and slot 12 with 0 or 2 |
| ShowHideClip | `u32(D+4)` | the start tick | none |
| RapturePhysicsLookAtClip | `u32(D+4)` | the start tick | none |
| ClipSyncClip | `u32(D+4)` | the start tick | slot 12 with 1 at begin and 0 when its clips are done |
| LocalCameraClip | `u32(D+4)` | `u32(D+0x10)` plus clip +0x110 | none |
| RaptureNqMotionBlendOnOffClip | `u32(D+4)` | the start tick | none |
| RaptureFacialPoseForSchClip | `u32(D+4)` | the start tick | none |
| RaptureFacialLipSyncClip | `u32(D+4)` | the start tick | none |
| RaptureMesClip | `u32(D+4)` | the start tick | slot 12 with 1 or 2 on the type 0xa route |
| DepthOfFieldClip | `u32(D+4)` | `u32(D+0x10)` | none |
| KillClip | `u32(D+4)` | the start tick | slot 18 with 1 on the clips it lists |
| RaptureNqIdleSetClip | `u32(D+4)` | the start tick | none |
| RaptureAutoMoveClip | `u32(D+4)` | the start tick | slot 12 with 2 while the move runs and 0 when it ends or is aborted |
| RaptureBlackFadeClip | `u32(D+4)` | the start tick | slot 12 with 2 at begin and 0 after the fade frames |
| RaptureSoundClip | `u32(D+4)` | the start tick | slot 12 with 0 for a slot 0 clip, 2 (1 with the preload bit) for a nonzero slot, 0 when aborted |
| ActionClip | `u32(D+4)` | `u32(D+0x18)` | slot 12 with 0 at the loop limit |
| RaptureScaleClip | `u32(D+4)` | the start tick | none |
| RaptureTurnClip | `u32(D+4)` | the start tick | slot 12 with 2 while the turn runs, slot 18 with 1 and slot 12 with 0 after 90 updates |
| RaptureBgmClip | `u32(D+4)` | the start tick | none |

Clip +0x110 of LocalCameraClip starts at 0. The begin method stores the 64 bit
word S+0xa0 at clip +0x108. When bit 2 of `u8(D+0x1a)` is set behind the key
entry gate of the
[first page](cut-scheduler-clip-payloads.md#localcameraclip), the update method
stores the change of S+0xa0 since the begin at +0x110. Slot 8 adds the low dword.

OBSERVED: every start tick is a multiple of 10000, so at 300000 ticks per second
a start falls on a 1/30 second boundary. The MotionClip end tick is above the
start in 21,988 records, equal in 38 and below in 59, so a negative duration
occurs. Of the 22,085 end ticks 19,529 are multiples of 10000. The LocalCameraClip
end field is never below the start, and 11 of its records set bit 2 of
`u8(D+0x1a)`. The DepthOfFieldClip end equals the start in its 5,780 parameter
records and is above it in its 465 preset records.

## Scheduler time

The routine `0x00a1e540` advances a scheduler by one frame step. It calls the
wrapper `0x00a1e380` and then the clock advance `0x00a204d0` (call sites
`0x00a1e5dd` and `0x00a1e5e4` when S+0x1cc is nonzero, and `0x00a1e68f` and
`0x00a1e69a` otherwise). How often it repeats within one frame step was not
traced.

The wrapper first runs the pass over the running clips, `0x00a1e190`. When the
held clip count at S+0x4c is not above 0 it then computes the scheduler time t as
the low 32 bits of the clock time minus the dword at S+0xa0 minus the dword at
S+0x98 (`0x00a1e405` to `0x00a1e412`) and calls the tick `0x00a1d330` with t at
`0x00a1e419`. While the held count is above 0 it adds the step to S+0xa0
instead (`0x00a1e3a1`, `0x00a1e4d2`), so t does not advance.

Before it computes t the wrapper calls scheduler slot 14. When that returns 1 and
bit 1 of the byte at S+0x91 is set, it clears the bit and adds one step, the
truncation of ticks per frame times the clock rate, to the 64 bit word at S+0xa0
(`0x00a1e3ab` to `0x00a1e3f8`), which holds t back by one step. After the tick it
walks the list at S+0x3c (`0x00a1e41e` to `0x00a1e4bd`). A clip with its abort
bit set whose slot 40 name is `ActionClip` gets slot 3 and then slot 4 with a
context that holds S and is removed from that list.

## Begin

The tick scans the list at S+0x30 from the cursor at S+0x94. The list holds the
clips of one block, as described under
[the clip index word](#clip-index-word). For each clip it applies these steps.

1. A clip is skipped when bit 1 of the byte at S+0x90 is clear and slot 30
   returns true (`0x00a1d44f` to `0x00a1d464`). Slot 30 is `0x00b73290`, which
   loads 1 and returns, in the primary vtable (vtable +0x78) of nineteen of the
   twenty classes. ActionClip has `0x005c5c80`, which returns false, so an
   ActionClip is never skipped by this test. For the other nineteen a clip
   begins only while bit 1 of S+0x90 is set. It is also
   skipped when the test `0x00a26b00` on `s16(D+8)`, read through slot 22 and checked against the
   object at S+0x58, is false (`0x00a1d46a` to `0x00a1d47f`).
2. When t is below the start tick of the clip, slot 7, the scan stops and the
   cursor stays at that clip (`0x00a1d485` to `0x00a1d49e`).
3. Only a clip whose state is 0 or 4 can begin (`0x00a1d5c8` to `0x00a1d5e9`).
   While S+0xc8 is nonzero, a clip with bit 2 of `u8(D+0x0b)` set is moved to
   state 4 instead (`0x00a1d5ed` to `0x00a1d610`).
4. A per-clip begun flag in the array behind S+0xbc blocks a second begin when it
   is 1 and bit 0 of `u8(D+0x0b)` is set. Otherwise the tick sets the flag
   (`0x00a1d657` to `0x00a1d67c` and `0x00a1d6bf` to `0x00a1d6d0`).
5. The tick builds a context that carries t minus the start tick and calls slot 1
   with it (`0x00a1d6d0` to `0x00a1d6fa`). The base begin `0x00a20f30` stores
   that overshoot as the elapsed ticks at clip +0x28, sets the state to 1 and the
   phase word to 0. Every class here calls it first.
6. The clip joins a local list. When its phase word is 1 after slot 1, the scan
   stops with the cursor after the clip (`0x00a1d709` to `0x00a1d71c`).

The scan ends when the list is exhausted, when step 2 stops it, or after step 6.

## Update

After the scan the tick calls slot 2 with the context on each clip of the local
list (`0x00a1d7b3` to `0x00a1d7d2`) and then runs the end test below. The base
update `0x00a20f90` clears clip +0x2c and moves state 1 to state 2 without
stepping. In any other state it stores the truncation of ticks per frame times
the clock rate at clip +0x2c and adds that to the elapsed ticks at clip +0x28,
unless the sum would reach 0x7fffffff. The first update of a clip therefore
leaves the elapsed ticks at the overshoot. The running pass `0x00a1e190`
applies the same update and end test to the clips in the list at S+0x3c, and the
wrapper runs it before the tick. A clip that does not end and does not have phase
1 joins that list (`0x00a1d8d8` to `0x00a1d95c`).

## End

The tick and the running pass end a clip when both of these hold, or when its
abort bit is set (`0x00a1d7d4` to `0x00a1d81d`, `0x00a1e1e5` to `0x00a1e232`).

- The elapsed ticks from slot 9 are not below the end tick minus the start tick.
  The subtraction and the comparison are signed 32 bit (`0x00a1d7e8` to
  `0x00a1d7f5`), as is the comparison of t with the start tick (`0x00a1d498`).
  A record whose end is below its start has a negative duration and passes this
  test on its first end check.
- The state is 2 and the phase word is 0.

The end calls slot 3 and then slot 4 with the context (`0x00a1d81f` to
`0x00a1d83b`). The base methods store state 3 and state 4. MotionClip,
LocalCameraClip, DepthOfFieldClip, RaptureAutoMoveClip (slot 3 is a jump to the
base method) and ActionClip override both, and RaptureMesClip and RaptureSoundClip
override slot 3. KillClip ends a listed clip by setting its abort bit.

## Phase word

The phase word is clip +0x20. Phase 0 lets the duration end the clip, and any
other phase stops that. A clip that did not end and has phase 1 is recorded
through scheduler slot 15 (`0x00a1d9b0`) in the held list at S+0x44, whose head
is S+0x48 and whose count is S+0x4c. The tick also adds t minus the start tick to
the dword at S+0xa0 (`0x00a1d894` to `0x00a1d8d1`), so the time derived from the
same clock is the start tick again. While the held count is above 0 the wrapper
runs no tick, and t stays there. The running pass updates each held clip and ends
it, with slot 3 and slot 4, when its state is 2 and its phase word is 0. That test
has no duration check (`0x00a1e2ac` to `0x00a1e344`). When a clip that held phase
1 ends, the tick scans again from the cursor with the same t (`0x00a1d881` to
`0x00a1d88f` and the loop test at `0x00a1d96c`).

ClipSyncClip, MotionClip and RaptureMesClip call slot 12, and so do
RaptureAutoMoveClip, RaptureBlackFadeClip, RaptureSoundClip, ActionClip and
RaptureTurnClip. Phase 2 of MotionClip and RaptureMesClip keeps a clip from
ending by duration without holding the scheduler time. Phase 2 of the five newer
classes does the same. RaptureSoundClip can also take phase 1, which holds the
scheduler time like the RaptureMesClip phase 1.

## ClipSync done states

STATIC. ClipSyncClip update `0x00a10120` reads the count word `u16(D+0x10)`
(bit 15 selects all, and a clear bit selects any) and the `s16` indexes from
`D+0x14`. A listed clip is done when its virtual `+0x2c`, the state, is 3 or 4.
When the test passes, the clip sets its phase to 0. A failed lookup returns at
once without completing. A clip still in state 0 is not done. A clip that
[begin step 3](#begin) moves to state 4 without a begin counts as done.
CDevSchedulerManager slot 3 does not replace the ClipSyncClip key.

## Played block

STATIC, from `ghidra` CLI disassembly and Capstone decoding of the pinned image.
`S+0x50` is the parsed scheduler object. The start arm
`0x00a1d243..0x00a1d270`, taken when the current state is 1, takes block
instance 0 (`0x00a28090(0)` on the container at `[S+0x50]+0x40`) and calls
`0x00a1cb20`. That routine stores the instance at `S+0xb4` and passes its data
byte `+0x00` (`0x00a27bd0`) to `0x00a1ba90`. The latter calls `0x00a26990` for
that entry of the block container at `[[S+0x50]+0x3c]`
(`0x00a1bac1..0x00a1bad8`). `S+0x34` is not the block container. It is an
argument of the list builder `0x00a28210`. Block change `0x00a1e710` does the
same for a later instance.

STATIC. Parser `0x00a24400` (direct caller `0x00a250b3`) walks the children of
the root chunk and compares six tag bytes. For `@CBKT` it calls builder
`0x00a2a2c0` and stores the result at `+0x3c` of the object that it fills
(`0x00a2452b..0x00a24533`). For `@CCNT\0` (string `0x01098224`, compare
`0x00a24542..0x00a24554`) it passes the `s16` at chunk `+0x0a` (`0x00a272f0`) and
chunk `+0x10` (`0x00a272b0`) to builder `0x00a2a0a0` and stores the result at
`+0x40` (`0x00a2456a..0x00a24572`). So `@CCNT` is the chunk that holds the block
instance records, and `s16(+0x0a)` is their count. Each builder walks that many
chunks from chunk `+0x10` with one iterator. It reads the data of the current
chunk at `+0x10` (`0x00a272b0`) and steps by `16 * u16(chunk+6)`
(`0x00a27320`). The append loops `0x00a2a110..0x00a2a13f` (instances) and
`0x00a2a330..0x00a2a37b` (blocks) append in that order (`0x00a280b0` and
`0x00a269f0`), and lookups `0x00a28090` and `0x00a26990` index by that position.
Parsers `0x00a24620` and `0x00a24960` also compare the `@CCNT` tag. Their
branches were not read. Builder `0x00a2a0a0` also has direct callers
`0x00a2234b` and `0x00a234eb`. At `0x00a2233b..0x00a2234b` the parser passes a
count of 1 and a static `@CBIS` record at `0x01097fe8`. The other call was not
read.

INFERRED (link: the object at `S+0x50` of a queue run scheduler is filled by
`0x00a24400`, whose `+0x3c` and `+0x40` cells match the two containers above):
block instance 0 is the first `@CBIS` child of `@CCNT`, and the block that a
scheduler plays first is the `@CBKT` child that this record names, counted
from 0.

The [scheduler end rules](../actor/chara-scheduler-release.md#when-a-scheduler-ends)
own the transitions, and the
[installed gesture schedulers](../actor/chara-scheduler-release.md#installed-gesture-schedulers)
hold the c001 counts. A block has its own timeline. ClipSyncClip and KillClip
indexes address the [list of all clips](#clip-index-word) of the scheduler.

## Skip state

STATIC. `S+0xc8` is the skip mode. Four setters store it only when it is 0, so
the first request wins until the value is cleared. The scheduler end clears it
(`0x00a1e9c9`), and so does a
[StopSkipClip](cut-actor-utility-clips.md#stopskipclip) that begins during a
skip (`0x00df26bc`).

| Value | Setter | CutSceneObject caller |
| ---: | --- | --- |
| 1 | `0x00a1c5e0` | Slot 45 `0x00a03a20`, and slot 49 `0x00a03ac0` when S+0xc4 is not 2 |
| 2 | `0x00a1c620` | Slot 46 `0x00a03a40`, slot 49 when S+0xc4 is 2, and the prompt and message clips (`0x00813bd3`, `0x008144ce`, `0x00814dac`) |
| 3 | `0x00a1c600`, which also stores a block name at S+0xcc | Slot 44 `0x00a03a00` |

A general setter `0x00a1b770` has the same first writer test.

Every nonzero value keeps a clip with bit 2 of `u8(D+0x0b)` from
[beginning](#begin). The other effects differ.

### Mode 1

The update routine `0x00a1f3c0` tests for 1 at `0x00a1f465`. On each such pass
it ends the running clips through `0x00a1c6e0(S+0x38)` and then calls the next
block routine `0x00a1e820` (`0x00a1f46e..0x00a1f47b`).

`0x00a1c6e0` calls slot 3 and slot 4 only on a clip in state 2 whose phase
word is 0 or 2. The end loop of `0x00a1e820` applies the same test
(`0x00a1e953..0x00a1e99a`). A clip held in phase 1 is on the separate held
list and gets neither call on these two paths.

That end loop is on the scheduler end arm only. `0x00a1e820` reaches it when
the entry test `0x00a269d0` returns zero or the next index is negative
(`0x00a1e920..0x00a1e92c`). An ordinary change to the next block jumps from
`0x00a1e926` to `0x00a1e9f2`, past the loop. The block change `0x00a1e710`
clears the cursor S+0x94 and rebuilds the pending list S+0x30 through
`0x00a1ba90`. Neither routine walks the running list S+0x3C on that path.
INFERRED: outside mode 1, a clip that is still running at a block change keeps
running into the next block until its own end, a KillClip or the scheduler end.

In mode 1 `0x00a1e820` does not follow a block transition
(`0x00a1e8c9..0x00a1e926`):

1. When bit 0 of block data `+0x1a` is set on the current block, the scheduler
   ends.
2. Otherwise, when that bit is set on the block of the last block instance,
   the scheduler changes to that instance.
3. Otherwise the scheduler ends.

Block vtable `0x01098ac8` slot 6 `0x00a2b150` reads bit 0 and slot 5
`0x00a2b140` reads bit 1.

### Modes 2 and 3

Both take the transition path of `0x00a1e820`. A block with no transitions
then uses the three steps above, as it does for any nonzero mode. Mode 2 also
repeats the transition past every block with bit 1 of block data `+0x1a`
(`0x00a1e858..0x00a1e89f`), and writes 0 to byte S+0xe8 when bit 0 of S+0x91
is set and S+0x4c is above 0 (`0x00a1f50a..0x00a1f522`). In mode 3 the block
change `0x00a1e710` compares the new block name with S+0xcc and clears the
mode on a match. The nonzero mode reactions of single clip classes are on the
payload pages.

### Shipped blocks and prompts

OBSERVED with a local walk of the 689 schedulers below `client/cut`, which is
not tracked. Bit 0 is set on one block, block 5 of
`rad0w502/rad0w502`, which the last of its 10 block instances names. Bit 1 is
set on block 8 of `man0g020` and block 5 of `rad0r402`. Bit 2 of
`u8(D+0x0b)` is set on 9 MotionClip records and 1 SetPosClip record.

A [prompt clip](../event/cutscene-prompt-and-return-register.md) with
`u8(D+0x20)` of 0 is in phase 2, so a mode 1 skip while it runs calls its
slot 3 and writes its stored value. The RaptureAskClip constructor sets that
value to -1 (`0x008145bf`). With `u8(D+0x20)` nonzero the clip is in phase 1
and writes no register.

INFERRED: in shipped cuts a mode 1 skip begins no later prompt clip. It ends
the scheduler, or in `rad0w502` moves to a block with no Ask record. A
register that a skipped prompt would have written can keep its setup value.

Mode 2 does not satisfy the mode 1 test. INFERRED: after a clip sets mode 2, a
later skip request through these setters is ignored until the scheduler ends or
a StopSkipClip clears the mode.

UNKNOWN: which input calls slots 45 and 49, and the meaning of S+0xc4.

## RaptureActorBindClip phases

STATIC, from `ghidra` CLI disassembly and Capstone decoding of the pinned image.
This class is census rank 9 and is not one of the twenty classes above.
CDevSchedulerManager slot 3 erases the key `BindActorClip` of the base class
(vtable `0x010966c4`, factory `0x00a4e360`) and inserts factory `0x0063bfd0`
(`0x00636ba6..0x00636bf0`), as the
[character factory provider](attribute-resource-and-scene-binding.md#character-factory-and-world-provider)
records. That factory builds RaptureActorBindClip: vtable `0x01031e14`, slot 1
`0x0082e160`, slot 2 `0x0082e490`, with slots 3 to 15 shared with the base.

INFERRED (link: a queue built scheduler looks the key up in that same registry
`J+0x6C` with the registration retained, under the
[queue handoff](action-queue-scheduler-handoff.md#queue-registry-and-motionclip-implementation).
This is the link under which its MotionClip is RaptureMotionClip): the
BindActorClips of a gesture are RaptureActorBindClip.

Slot 1, on its begin routes, calls the base begin and then sets phase 2
(`0x0082e275..0x0082e27e` and `0x0082e46b..0x0082e474`). It has early exits
(`0x0082e476`), including a missing CutManagerActor, that skip the phase store.
Some of them also skip the base begin.

Slot 2 runs the base update. Then, when the CutManagerActor chain resolves, it
runs a step counter in the low 2 bits of clip `+0x44` (table `0x0082e690`) and
advances at most one step per call.

| Step | Address | Behavior |
| ---: | --- | --- |
| 0 | `0x0082e517` | With a bound actor, holds until actor virtual `+0x258` is true (CharaActor `0x006694e0`: bit 5 of actor `+0x2B70` set and the low nibble zero). With no bound actor, advances. |
| 1 | `0x0082e5b4` | With flag bit 1 of clip `+0x40` and a CharaActor, holds until actor virtual `+0x2d4` (bit 16 of that word) is true. Then, with flag bit 0 clear and a CharaActor, posts through actor virtual `+0x274` scene record `0x3A` with a zero dword, or `0x3D` when actor `+0xE0` is `0x7FFFFFFF`. |
| 2 | `0x0082e637` | With flag bit 0 clear and a CharaActor, holds until actor virtual `+0x2bc` (bit 11, `0x00669560`) is true. On advance it sets phase 0. |

Steps that hold, or that advance from step 0 or 1, leave phase 2. Slot 8 of the
base class gives a duration of 0, so the [end rule](#end) applies once the phase
is 0 in state 2.

So this class is not done at its begin call. Given a begin that sets phase 2,
the earliest end is the third slot 2 call, and each gate can hold longer. Phase
2 does not by itself hold the scheduler time. A ClipSyncClip on the clip, which
takes phase 1, does. UNKNOWN: how soon the three gates pass for a live field
actor, which begin branch a queue run `lil` scheduler takes, who sets the gate
bits and when, and what record `0x3A` does to a field actor here (`0x0066388b`
hands it to the desired posture component). No duration in time or frames
follows.

## Clips that count frames or updates

RaptureBlackFadeClip stores the scheduler frame number (`0x00a1b860`) at clip
+0x38 at begin. Slot 2 ends the clip when the frame number reaches that value
plus `s32(D+0x18)`, which is 30 for a negative field. Its duration is therefore
counted in frames of the scheduler clock and not in ticks of the record. The
fade setter receives the same length as ticks at a fixed 10000 per frame, the
product of the frames and 300000 over 30, which does not follow the ticks per
frame setter. RaptureTurnClip counts calls to slot 2 and ends after 90 of them
at the latest. Both are STATIC and described on the
[third payloads page](cut-scheduler-clip-payloads-ranks-14-22.md#raptureblackfadeclip).

RaptureAutoMoveClip holds phase 2 while the move it handed to the actor runs.
RaptureSoundClip slot 2 sets phase 0 when the start helper returns false, which
is the case for every slot 0 clip (1,916 of the 2,763 install records) and means
the clip is one-shot, and after an abort or the end of a preload. A clip with a
nonzero sound slot (847 records) holds phase 2 after the start, so what ends
such a clip is UNKNOWN. ActionClip slot 8 returns `u32(D+0x18)`, which is below
the start tick in 637 of its 816 looping records in the install and so gives a
negative duration, as for MotionClip.

## Clip index word

The shared header word `s16(D+0x0c)`, read through slot 20, is the index of the
clip in the list of all clips of the scheduler. The builder `0x00a28510`, called
from `0x00a1c7f8`, creates that list over every block in record order. The list
builder `0x00a28210`, called from `0x00a1ba90`, looks up each clip record of a
block at its index word in that list (`0x00a28287` to `0x00a28295`) and appends
the clip to the list at S+0x30. The clip lookup of ClipSyncClip and KillClip,
`0x00a1b790`, indexes the same list.

OBSERVED: in all 222,491 records the index word equals the position of the clip
in the clip list that the parser builds. Within a block the start ticks do not
decrease, over 213,369 consecutive pairs. They can decrease at a block boundary,
so a block starts its own timeline.

## ActionClip limit writers

The [child scheduler construction path](scb-clip-factory-composition.md#actionclip-child-scheduler-delivery)
also qualifies several writers of the limit at ActionClip L+0x44. Constructor
`0x00a179c0` clears it at `0x00a179ff`; slot 1 clears it again at
`0x00a1819a`. In slot 49 `0x00a17a30`, D is the fourth argument,
loaded at `0x00a17b64`, and the selected branches write:

| Condition | Limit stored at L+0x44 | Store VA |
|---|---|---|
| `u8(D+0x14)&0x40` nonzero | 1 | `0x00a17be4` |
| Otherwise, `s8(D+0x15)<0` | -1 | `0x00a17bf5` |
| Otherwise | `s8(D+0x15)+s16(AX)` returned by `0x00a012e0` | `0x00a17c17` |

The call to `0x00a012e0` at `0x00a17c06` pushes zero last and a value
whose low word is `s8(D+0x16)+1` first. That helper's implementation and
return semantics remain unqualified; no random or range interpretation follows.
These are authenticated writers, rather than an exhaustive writer census or
selected values. Slot 2 compares L+0x58 with the limit, when it differs from -1, at
`0x00a185e0..0x00a185f3` and calls `0x00a210f0(L,0)` on equality,
under the phase-store contract above.

## Open items

- The block header fields and the scheduler length are UNKNOWN on this page.
  [Played block](#played-block) gives the route from a block instance to its
  block. The start instance, block end test and next block rule are in
  [when a scheduler ends](../actor/chara-scheduler-release.md#when-a-scheduler-ends). The
  [secondary-collection caller relation](scb-clip-factory-composition.md#secondary-collection-callers-and-callback-context)
  qualifies the `0x00a1cb20` and `0x00a1e710` calls to `0x00a1ba90` and
  their receiver/argument flow. It does not establish delivery of a constructed
  combat scheduler to that updater, selected block values or block order.
  The [ActionClip child path](scb-clip-factory-composition.md#actionclip-child-scheduler-delivery)
  qualifies a separately constructed AccScheduler's conditional delivery;
  it does not identify the root combat instance.
  The [queue base-Scheduler item loop](action-queue-scheduler-handoff.md#retained-item-and-scheduler-update)
  qualifies another same-instance delivery under retained J/list/state conditions;
  its actual framework-slot entry and selected callback remain unproved.
- The float that the observer path `0x00a036e0` passes to the ticks per frame
  setter is UNKNOWN.
- The use of S+0x1cc, the repetition of the wrapper within a frame step and the
  seek branches of the tick were not traced.
- The names tick and phase word are INFERRED from the arithmetic and the base
  accessors. The manifest keeps the name phase for the word at clip +0x20.
- The code that sets bit 1 of the byte at S+0x90, which gates every documented
  clip, and bit 1 of the byte at S+0x91 is UNKNOWN.
- The code that returns a RaptureMesClip phase word from 1 to 0 or sets its abort
  bit is UNKNOWN, possibly the message reply path. Until it runs, phase 1 holds
  the scheduler time under the rules above.
- The effect of bit 1 of `u8(D+0x0b)` and of `u8(D+0x0a)` is UNKNOWN.
- The selected ActionClip limit and the return semantics of its
  `0x00a012e0` input remain UNKNOWN; the checked writers are described above.

## Verification

`python tools/verify_scb_clip_classes.py` checks the manifest, including its
`timing` section, the census table and the mutation cases. `--exe <ffxivgame.exe>`
compares the byte checks with the pinned image. `--install <game-root>` checks the
timing invariants listed above on every record.
`python tools/test_scb_clip_classes.py` covers them with synthetic schedulers.

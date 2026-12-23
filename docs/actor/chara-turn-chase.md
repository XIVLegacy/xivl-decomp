# Chara turn chase, delta unit and heading apply

This page traces what moves a chara after a turn start. The turn start, the
class table and the event that ends a turn wait are on the
[turn and field consumers page](chara-turn-and-field-consumers.md#turn-request).
That page left the chase after `0x007A4CD0`, the unit of the frame delta and the
routine that turns the model untraced. This page records them. The Lua side of
a talk turn reads the heading with `_getDir`, the bearing with `_getOrientation`
and writes `_turnDir`, whose natives are in the
[work binder native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/d25367a570b2bf5a83db52eac35463b9b99dd351/docs/work-binder-native-contract.md).
That page records `_turnDir` as a shadowed registration at order 60 that no
script reaches, an alias of `_turnClientDir` (order 61), which is the native
scripts hit.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| CharaActor slot 142 (`0x006679C0`) calls the controller timer `0x007A4B60` at `0x00667F88`, the controller read `0x007A4AE0` at `0x00667F8F`, then runs the controller update `0x007B6C20` in sub-steps of at most 1.0 delta units, then calls the heading apply `0x007A78E0` at `0x00668048` | STATIC | [frame-order](#frame-order) |
| The controller read stores the angle at controller `+0x1AC` as the actor rotation float (second component of the vector from actor virtual `+0x94`) times `2^24` divided by `2 pi`, truncated and masked to 24 bits, so the angle is re-read from the actor each frame before the chase | STATIC | [frame-order](#frame-order) |
| The sub-step loop is skipped when the dword at `+0x0C` of the object at actor `+0x1030` is not -1 (`0x007A50E0`, jump at `0x00667FA1`) | STATIC | [frame-order](#frame-order) |
| The chase `0x007AAEE0`, in state 1 of controller `+0x1B8`, adds scale `+0xF8` times the step to `+0x1C0` and, once that passes the delay `+0x1C8`, stores `+0x1AC` as start `+0x1B0` plus the truncated product of min(1, (progress - delay) / duration at `+0x1C4`) and the signed difference target `+0x1B4` minus start, masked to 24 bits | STATIC | [chase](#chase) |
| The chase ends when progress minus delay reaches the duration: it stores the target, unmasked, at `+0x1AC`, and `0x007AAE80` sets state 2, clears bit 0 of `+0x04`, zeroes `+0x1C0`, `+0x1C4` and `+0x1C8` and calls slot 1 of the object at `+0x2AC` with 1 | STATIC | [chase](#chase) |
| A zero or negative duration makes the fraction 1.0 | STATIC | [chase](#chase) |
| In any other state with the dword at `+0xE0` nonzero the chase turns by `trunc(scale * 10.0 * step * 2^24 / 360)` units per call toward `+0x1B4`, the shorter way, and snaps to the target when the remaining distance is below one step | STATIC | [chase](#chase) |
| For an actor that is not the container's own player actor (`0x0065A500` false), the chase returns before either branch when the actor byte `+0xB3D` is 0 or above 0xD and the byte `+0xB39` or `+0xB38` equals 0x0B | STATIC | [chase](#chase) |
| The heading apply `0x007A78E0` converts `+0x1AC` to radians (`2 pi / 2^24` per unit, wrapped into -pi to pi) and stores it as the second component of the actor rotation vector through actor virtual `+0x8C`, unless bit 3 of actor byte `+0xB7D` is set on the container's own player actor | STATIC | [heading-apply](#heading-apply) |
| The frame delta handed to slot 142 is the scene thread elapsed value divided by the integer part of 300000.0 over the float returned by slot 2 of the object at scene thread `+0x20`, whose constructor `0x00A559A0` loads 29.97003 from `0x0109BEE4` | STATIC | [delta-unit](#delta-unit) |
| The delta of 1.0 is one frame of 1/29.97003 s only if the elapsed value counts 300000 ticks per second | INFERRED | [delta-unit](#delta-unit) |
| The default duration of a turn is 10.0 delta units, about 0.334 s at 29.97 units a second, when the low 6 bits of the dword at controller `+0x258` are 10 or less | STATIC | [duration-bits](#duration-bits) |
| The low 6 bits of `+0x258` come from a named record chosen by the locomotion state, or are 10 when the name has no record | STATIC | [duration-bits](#duration-bits) |
| Which record an idle NPC holds when a talk turn starts | UNPROVED | [duration-bits](#duration-bits) |
| `0x007B6C20` copies the ramp value at `+0x1E4` into the scale `+0xF8` each frame. For a chara other than the container's player actor the ramp rises by 0.08 times the step toward 1.2 while the counter at `+0x1E0` is above 0, and falls toward 1.0 otherwise | STATIC | [scale](#scale) |
| The counter at `+0x1E0` is raised by a far movement target (30), a main state commit (150) and one status controller branch (90), so an idle NPC with none of these recently has scale 1.0 | STATIC for the writers | [scale](#scale) |
| Whether other controller routines that store `+0x1AC` run during a scripted turn | UNPROVED | [movement-overlap](#movement-overlap) |
| Callers of the scene frame rate setter, slot 1 of the object at scene thread `+0x20` | NOT FOUND | [delta-unit](#delta-unit) |

STATIC means read from instructions or data in the pinned executable. INFERRED
means the evidence is consistent with the claim and does not close it. UNPROVED
means no evidence addresses it. NOT FOUND means the named bodies, call sites or
data were searched by the stated method and hold no such behavior.

## Binary and method

The executable is `ffxivgame.exe` of retail 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`. Addresses are VAs. The observations come from
Ghidra 12.1.4 decompilation and LLVM objdump 21.0.0 disassembly of the whole
executable (Intel syntax), cross-checked instruction by instruction at the
cited locators. Constants were read from the executable data:
`0x012C4D20` is the float `2 pi` (6.2831855), `0x00FE7ED8` the double `2^-24`,
`0x00FE7EE0` the double `2^24`, `0x00FC3300` the double 360.0, `0x00F67848` the
double 10.0, `0x00F598A0` the double 1.0 and `0x00F54F70` the float 1.0.
Controller fields are the ones of the
[turn request table](chara-turn-and-field-consumers.md#turn-request) plus those
named here. The controller sits at CharaActor `+0xBF0`.

## Frame order

Slot 142 takes the frame delta `d` as its argument. It returns early when the
actor virtual `+0x268` returns nonzero. Inside the sub-step update `0x007B6C20`,
for the container's own player actor (`0x0065A500` true) with the float at
`C+0x34` above 0, the update lowers that float by `+0xF8` times the step and
returns before the chase. Neither gate affects an NPC. For the controller `C` at
actor `+0xBF0` the frame otherwise runs, in this order:

1. `0x007A4B60` at `0x00667F88` lowers the timers and posts event `0x4A` (see the
   [turn completion](chara-turn-and-field-consumers.md#turn-completion)).
2. `0x007A4AE0` at `0x00667F8F` stores `C+0x1AC` from the actor rotation and
   copies the actor position vector into `C+0x10`. The rotation float is the
   second component of the vector that actor virtual `+0x94` returns. The units
   are `trunc(rotation * 2^24 / 2 pi) & 0xFFFFFF`.
3. `0x007A50E0` on the object at actor `+0x1030` returns whether its dword at
   `+0x0C` differs from -1. A true result jumps to step 5 (`0x00668046`).
4. When `d` is above 0 (`0x00667FA7` to `0x00667FB9`) a loop takes
   `step = min(remaining, 1.0)` (`0x00667FE0` to `0x00667FF6`), calls `0x007A5E70`
   on the object at actor `+0x1070`, calls `0x007B6C20` on `C` with `step` and
   subtracts `step` from the remaining delta. The loop repeats while the
   remaining delta is above 0 (`0x00668037` to `0x00668044`).
5. `0x007A78E0` at `0x00668048` applies the controller to the actor.

`0x007B6C20` returns to its tail `0x007AAB30` at once when `0x0065DFD0` is
nonzero, which the
[chase gate page](remote-actor-chase-gate.md#gate-predicates) identifies as a
mount carrier with a rider link. Otherwise it copies the ramp value at `+0x1E4` into
`C+0xF8` (`0x007B6D7A`), then calls the helper `0x007A7BD0`, the chase
`0x007AAEE0` at `0x007B6E9C`, `0x007B1BB0` and, when the dword at `+0x1EC` is 0
and the actor field `+0x1104` is not 4, the movement update `0x007B4D10`.

The loop gives the chase steps of at most 1.0 that sum to `d`, and the linear
chase below depends only on that sum.

## Chase

`0x007AAEE0` is called with `step`. Its early return for an actor other than the
container's player actor is tested first (`0x007AAEE6` to `0x007AAF15`). The
[idle facing correction](#idle-facing-correction) names the bytes `+0xB3D`,
`+0xB39` and `+0xB38` and bounds what is known about the value 0x0B.

`0x007A4CD0` stores duration 0 in `+0x1C4` and sets bit `0x80` of `+0x04` when
its third argument is 2 (mode 2, see the
[turn request](chara-turn-and-field-consumers.md#turn-request)), so that chase
finishes at once.

State 1 (the turn state that `0x007A4CD0` stores) runs a linear chase:

1. `progress = progress + C+0xF8 * step`, stored at `+0x1C0`. When the delay at
   `+0x1C8` is above `progress` the call ends. `0x007A4CD0` stores 0 in
   `+0x1C8`, so there is no delay.
2. `x = progress - delay`. The fraction is 1.0 when the duration at `+0x1C4` is
   not above 0 and `x / duration` otherwise, in single precision after a double
   divide. The fraction is capped at 1.0 (`0x007AAFCE` against the double 1.0).
3. `+0x1AC = (trunc(fraction * (float)(target - start)) + start) & 0xFFFFFF`,
   where `start` is `+0x1B0`, `target` is `+0x1B4` and the difference is the
   signed 32 bit one. The unwrapped target of the
   [turn request](chara-turn-and-field-consumers.md#turn-request) therefore
   makes the chase go the way the class names, and the interpolation is linear
   in time with no easing.
4. When `x` is not below the duration, `+0x1AC` takes `+0x1B4` as stored, not
   masked, and `0x007AAE80` runs. It acts only in state 1: it copies `+0x1AC` to
   `+0x1B0` and `+0x1B4`, clears bit 0 of `+0x04`, zeroes `+0x1C0`, `+0x1C4` and
   `+0x1C8`, stores state 2 and calls slot 1 of the object at `+0x2AC` with 1
   when that object exists. That object is not traced.

State 2 returns to state 0 at the end of the named record lookup
`0x007B1D40` (`0x007B1ED1` to `0x007B1EDA`).

The unmasked store in step 4 does not leave a stale angle. The next frame
starts from `0x007A4AE0`, which masks the angle again from the actor
rotation, and `0x007A78E0` wraps the radians before it stores them. This closes
the open item about the range of `+0x1AC` on the earlier page for the frame
order above. It does not say what else writes `+0x1AC` in a frame.

With state not 1 and the dword at `+0xE0` nonzero, the chase is a speed turn.
The step is `trunc(C+0xF8 * 10.0 * step * 2^24 / 360)` units. With `u = (target -
current) & 0xFFFFFF`, a `u` below the step or above `2^24` minus the step
stores the target in `+0x1AC` and `+0x1B0`. Otherwise it adds the step to both
when `u` is below `0x800000` and subtracts it when not (`0x007AB03B` to
`0x007AB0D4`). `+0xE0` is the applied locomotion level of
[`0x007AFD90`](locomotion-selection.md#level-enum-and-where-it-lives), so the
speed turn runs while the chara has a nonzero gait.

## Heading apply

When `0x0065E020` returns an object, `0x007A78E0` copies that object's position
to the actor through actor virtual `+0x74` and ends (`0x007A78FA` to `0x007A7932`).
Otherwise it passes the controller position `C+0x10` to `0x007A77B0` or
`0x0065B7F0`, which store the position (untraced here), and then, unless bit 3
of actor byte `+0xB7D` is set on the container's player actor, computes
`radians = +0x1AC * 2 pi * 2^-24`. It subtracts `2 pi` while the value is above
`pi` and adds `2 pi` while it is below `-pi` (`0x007A7A76` to `0x007A7B0C`),
reads the actor rotation vector through virtual `+0x94`, replaces its second
component with the radians and stores the vector through virtual `+0x8C`
(`0x007A7B12` to `0x007A7B3E`). The rotation that this routine gives the actor
is the controller angle, so for a chara it serves, the chase is what turns it.

## Delta unit

`0x007CDE40` calls actor slot 142 with its argument. It is reached from
`0x007D24B0` and `0x007D25D0`, the latter from `0x007C9000`, from
`0x0060C170` (profiler label `RaptureWorld::UpdateDeltaTime`) and from the scene
thread task `0x004E9700` at `0x004E99DC`. The task is registered as
`UPDATE_AI_RAPTURE` in the scene thread constructor `0x004EA870`
(`0x004EAA08` to `0x004EAA15`).

`0x004E9700` receives a pointer to an integer, the elapsed value `e`. It adds
`e` to the accumulator at scene thread `+0x438`, asks slot 5 of the scene thread
for the object at `+0x20` (`0x008DDB90` returns `this + 0x20`) and calls slot 2 of
that object (`0x00A558C0`, which returns the float at its `+0x04`). It passes
`e / (float)(int)(300000.0 / frame_rate)` to `0x0060C170`. The double
`300000.0` is at `0x00F67020`. The constructor `0x00A559A0` of the object
stores the float at `0x0109BEE4`, which is 29.97003, at `+0x04`, and the float
at `0x0109BEE0`, 14.985015, at `+0x08`. The divisor is `int(300000 / 29.97003) =
10010`, so the delta is `e / 10010`.

The unit of `e` was not read at a producer. The same constant converts between
seconds and an integer time value at other sites: `0x00B52600` and `0x00B554D0`
turn an integer `t` into `t / 300000.0 * 1000.0` (the double `1000.0` is at
`0x00F91C48`) and `0x00442430` and `0x00443A10` build a zero time as
`300000.0 * 0.0`. That `e` is such a time value, 300000 ticks to the second, is
INFERRED from the shared constant. Under it one delta unit is `10010 / 300000 =
0.033367` s, and 1.0 is one frame at 29.97003 Hz. The retail frame pacing that
produces `e` and the callers of the setter at slot 1 of the object at scene
thread `+0x20` (`0x00A558B0`, only referenced by its vtable cell `0x0109BEA0`)
were not searched, so a change of the frame rate value in play is not excluded.

## Duration bits

`0x007B1D40` takes a string and looks it up through `0x007C5A30` in the map at
controller `+0x228`. On a hit it first moves the five qwords at `+0x234` to
`+0x25C` and then copies the five qwords at record `+0x28` to `+0x234`
(`0x007B1E0B` to `0x007B1EA9`). The copy covers `+0x254` to `+0x25B`, so the dword
at `+0x258` takes record `+0x4C`. On a miss it stores the bytes `+0x254` = 0x0A,
`+0x255` = 1, `+0x256` = 0, `+0x257` = 0 and the dword `+0x258` = 0x0A
(`0x007B1EAB` to `0x007B1ECB`). A state of 2 at `+0x1B8` becomes 0 at the end.
More than 100 call sites in `0x008A` to `0x008C` pass names, one set per
locomotion state routine, so the record that holds when a turn starts is the
one the actor's current locomotion state last asked for.

The duration of the earlier page is `max(10.0, low 6 bits of +0x258)` in delta
units. With the miss value 10 the duration is 10.0. The name that an idle NPC
passes, and whether it has a record, were not traced.

## Scale

`0x007B6C20` copies `+0x1E4` into `+0xF8` before the chase. For the container's
player actor (`0x0065A500` true) it first stores 1.0 in `+0x1E4` and 0 in
`+0x1E0` (`0x007B6C91` to `0x007B6CA4`). For any other actor, while the counter
at `+0x1E0` is above 0 it lowers the counter by the step and raises `+0x1E4` by
0.08 times the step (the double at `0x00FE8180`) up to the float 1.2 at
`0x00FE8188`. While the counter is not above 0 it lowers `+0x1E4` by 0.08 times
the step down to 1.0 (`0x007B6CA9` to `0x007B6D49`). The
[catch-up writers](remote-actor-auto-move.md#catch-up-multiplier) are the only
nonzero writers that a displacement scan for `+0x1E0` found, so the scale of an
NPC is 1.0 once their windows end and the ramp has fallen back.

## Movement overlap

After the chase, `0x007B6C20` runs the movement update `0x007B4D10` when the
dword at `+0x1EC` is 0 and the actor field `+0x1104` is not 4. That routine adds
a displacement to `C+0x10` and reads `+0x1AC` (`0x007B4D62`). Stores to `+0x1AC`
also exist at `0x007AF28D`, `0x007B0878`, `0x007B08C8`, `0x007B6370` and
`0x007B83CA`. The callers of the routines that hold them were not traced, so
whether any of them runs during a scripted turn of a server driven NPC is open.
`0x007B0878` and `0x007B08C8` are in the
[idle facing correction](#idle-facing-correction), and `0x007B6370` is in the
remote mover that calls it.

## Turn class motion states

STATIC. The turn start `0x007B0530` calls the listener stored at controller
`+0x284` with the turn class and the mode (`0x007B0600` to `0x007B0607`). The
field motion machine installer `0x008C0910` supplies `0x008B57B0` (data
reference `0x008C09C1`) through the setter `0x007A7FB0`, called at
`0x008C09E9`.

STATIC. `0x008B57B0(class, mode)` returns for a mode below 0 or above 1.
Otherwise it jumps through the table at `0x008B5820`, indexed by class plus 3,
and calls the state setter `0x008B2610(state, 1, 10, 0, 0, 0)` except for
class 0:

| Class | Case | State | Motion |
| ---: | --- | ---: | --- |
| -3 | `0x008B57E4` | 4 | `cbnm_trn_bl` |
| -2, -1 | `0x008B57D0` | 2 | `cbnm_trn_l` |
| 0 | `0x008B581D` | none | none |
| 1, 2 | `0x008B57F8` | 3 | `cbnm_trn_r` |
| 3 | `0x008B580C` | 5 | `cbnm_trn_br` |

The motion of each state is the one in the
[motion state tables](locomotion-selection.md#motion-state-tables).

UNKNOWN. The listeners that the other callers of the setter supply, at
`0x008C04C2` (in the battle machine installer `0x008C03C0`), `0x008C0739`,
`0x008C0BA9` and `0x008C0DA9`.

## Heading target writers

STATIC. Controller `+0x70` is the heading target in 24-bit angle units. These
writers were read. The list is not a sweep of every store.

| Writer | Reached from | Effect |
| --- | --- | --- |
| `0x007A46B0` | `0x0065CD10`, from the record `0x34` case (rotation, `0x00662E7C`), when bit 0 of actor `+0x2B78` is clear | Stores the saved angle `+0x1BC`, and stores `+0x70` when bit 1 of controller `+0x04` is clear |
| `0x007A4C30` | `0x0065CAE0` and `0x006667F0` | Stores `+0x70`, `+0x1AC`, `+0x1B0` and `+0x1B4` |
| `0x007B059D` | `0x007B0530` with its save flag 0 | Stores the requested angle |
| `0x007B4D68` | `0x007B4D10`, when actor byte `+0x1108` is nonzero | Copies `+0x1AC` |
| `0x007B53D9` | `0x007B4D10`, when its path index `+0x224` reaches the last point | Copies `+0x1AC` |
| `0x007A7B88` | The player actor only | Value not read here |

The record `0x34` route is the rotation arm of the
[remote actor fan-out](remote-actor-auto-move.md#0x00cf-fan-out).

STATIC. With its save flag set, `0x007B0530` sets bit 1 of `+0x04`, stores the
current `+0x70` as radians in the saved angle `+0x1BC` and leaves `+0x70`
unchanged. The turn back `0x007B0690` posts its done event at once when bit 1
is clear. Otherwise it clears the bit and compares `+0x70` with the saved
angle. Within `0x38E39` units it posts the event at once, and beyond that it
calls `0x007B0530(saved, 0, 0)`.

INFERRED. A turn back after a turn that saved the heading therefore finds no
difference and starts no turn, unless something changed `+0x70` or `+0x1BC` in
between. A record `0x34` rotation during the scripted turn rewrites `+0x1BC`,
and the turn back then compares against the new angle. The return of the chara
to `+0x70` is left to the idle facing correction.

## Idle facing correction

STATIC. `0x007B0740` has two calls, `0x007B6238` and `0x007B6386`. Both are in
the remote mover `0x007B5510`, not in the movement update `0x007B4D10`. The
update `0x007B6C20` calls the mover only under the
[remote mover gate](remote-actor-auto-move.md#gate), which requires the actor
field `+0x1104` to equal 4. The mover dispatches on its state at controller
`+0x84` through the table at `0x007B63BC`:

- State 2 (`0x007B6236`) calls the correction and then stores state 3 when the
  turn state `+0x1B8` is not 1.
- State 3 (`0x007B6259`) calls it when bit 4 of controller `+0x04` is clear
  (`0x007B628E`). With the bit set it moves toward the position target and
  copies `+0x70` into `+0x1AC`, `+0x1B0` and `+0x1B4` (`0x007B6370`).

STATIC. The correction returns early unless the actor bytes `+0xB39` and
`+0xB3A` are equal, `+0xB3D` is 0 or above `0x0D`, and neither `+0xB39` nor
`+0xB38` is `0x0B`. It then takes the difference of the controller vectors
`+0x10` and `+0x50`, with the second component zeroed when `0x0065BA90` returns
true. When its length is above 0.1 (double `0x00FBAD50`) it zeroes `+0x78` and
`+0x7C`, stores mover state 0 and returns. Otherwise it acts only while the
turn state `+0x1B8` is not 1 and bit 1 of `+0x04` is clear. With
`d = (+0x70 - +0x1AC) & 0xFFFFFF`, in this order:

| `d` | Action |
| --- | --- |
| at most `0x22222` or at least `0xFDDDDE` (about 3 degrees) | Copies `+0x70` into `+0x1AC`, `+0x1B0` and `+0x1B4` |
| at least `0xEAAAAB` | Adds `0x22222` to `+0x1AC` (`0x007B0863`) and copies the result to `+0x1B0` and `+0x1B4` |
| above `0x155555` (about 30 degrees) | Calls `0x007B0530(radians(+0x70), 0, 0)` (`0x007B08BE`), a turn with its class motion |
| otherwise | Subtracts `0x22222` from `+0x1AC` (`0x007B0872`) and copies the result to `+0x1B0` and `+0x1B4` |

Both single steps move the angle away from the target. INFERRED: repeated calls
step until the difference passes 30 degrees, after which the ordinary turn
runs.

STATIC. With `S = A+0x590`, the bytes `+0xB38`, `+0xB39`, `+0xB3A` and `+0xB3D`
are `S+0x5A8` (selected main state), `S+0x5A9` (committed state), `S+0x5AA`
(desired state) and `S+0x5AD` (posture phase) of the
[posture inputs](locomotion-selection.md#posture-inputs-and-selected-machine).
The chase and this correction share the test for `0x0B`. The correction also
returns when the committed and desired states differ or the phase is 1 to
`0x0D`.

INFERRED. Main state `0x0B` is a seated state. It selects
[idle kind 4](idle-bank-selection.md#writers), whose bank is
[`cmn/sid/0001`](idle-bank-selection.md#idle-kinds-slot-0x33), and that bank
holds the [`cbem_sit` motions](locomotion-bank-census.md#seat-entries-and-nested-schedulers).
The meaning of the state byte itself was not traced.

The correction runs on each controller sub-step while the mover is in state 3
with bit 4 of `+0x04` clear. A server-driven actor outside a cut holds `+0x1104`
equal to 4 and passes the
[chase gate](remote-actor-chase-gate.md#path-mover-state) (STATIC), so a standing
NPC in main state 0, 2, `0x0F` or `0x5C` runs it. A seated NPC (`0x0B`) calls
the routine but returns at the state test above. The
[hold bit](remote-actor-auto-move.md#deceleration) is set in states other than
these five.

## Consumer contract

What a consumer can implement from this page, with the tier of the claims above:

- Interpolate the controller angle linearly from the start to the unwrapped
  target over the duration in delta units after a turn start, with no delay
  (STATIC), where one delta unit is 1/29.97003 s (INFERRED for the tick base)
- End the turn wait on event `0x4A` at the timer, as the earlier page states,
  and treat the chase end as a separate moment that equals the timer only when
  the timer is 10.0 and the duration is 10.0 (the chase end posts no event)
- Render the chara heading as the controller angle, wrapped into -pi to pi
  (STATIC for a chara other than the container's player actor)

What stays blocked, and why:

- The duration of an idle NPC turn, which the locomotion record name decides
- The stores to `+0x1AC` outside the chase and the gate on the object at actor
  `+0x1030`
- The tick base of the elapsed value and the frame rate setter callers

## Open questions

- UNPROVED: the locomotion record that an idle NPC holds, and its low 6 bits at record `+0x4C`
- UNPROVED: which routines that store `+0x1AC` run during a scripted turn
- INFERRED: 300000 ticks to the second for the scene thread elapsed value
- NOT FOUND: a caller of the frame rate setter at `0x00A558B0`

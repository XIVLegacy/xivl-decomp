# Sqwt animation timeline runtime

[Documentation index](../README.md) | [Clock and capture](sqwt-double-animation-clock.md)

One scheduler, `0x009AC820`, drives every Sqwt timeline. A root Storyboard
feeds it from its own timer and each group feeds it to its children. This page
gives the complete scheduler as rules: the class set, the sample record, spans
and automatic Duration, repeat and auto-reverse, the backward branch,
completion, and Begin, Stop, Pause and Resume. The client has no seek, skip or
fill mode, and no colour, thickness or object animation class.

This is static work. Selected routines were also emulated in isolation.
Nothing was observed in a running client.

## Identity and method

The input is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. Addresses are VAs.

| Label | Meaning |
| --- | --- |
| STATIC | Read from Capstone disassembly, table cells or RTTI |
| EMULATED | Result of running the client's own instructions for the named routine in Unicorn 2.1.4, on constructed objects |
| MEASURED | Count over the decoded `client/sqwt` markup |
| INFERRED | Bounded consequence of the above |

The emulation covers `0x009AC820`, `0x009AD020`, `0x009ACF40`, `0x009CAB40`,
`0x009CAC00`, `0x009CAC70`, `0x009CAB00`, `0x009AD450`, `0x009AE020`,
`0x009ADDB0`, `0x009AC3E0`, `0x009AC3F0` and `0x00988A30`. Target lookup, timer
reset, property notification and the property setter were replaced with stubs.
The DoubleAnimation evaluator was replaced with a recorder.

These pages own adjoining facts and are not repeated here.

- [Clock and capture](sqwt-double-animation-clock.md): the millisecond clock,
  timer epoch, timer dispatch, endpoint capture and `AnimeTime`.
- [Velocity](sqwt-double-animation-velocity.md): the Velocity-derived span.
- [Keyframe targets](sqwt-keyframe-target-binding.md): target resolution,
  child append order, Stop by name and discrete writes.
- [DoubleAnimation sample](damage-plate-numeric-presentation.md#conditional-native-doubleanimation-sample):
  acceleration controls and the cubic.

## Classes

STATIC, from each vtable's Complete Object Locator and base class array.

| Class | Primary vtable | Direct base | Setup `+0x4C` | Evaluate `+0x50` |
| --- | --- | --- | --- | --- |
| Animatable | `0x0107C9C4` | DependencyObject | None | None |
| Timeline | `0x0107CA44` | Animatable | `0x009AD020` | `0x00776340`, empty |
| AnimationTimeline | `0x0106D5F4` | Timeline | `0x009AD020` | `0x00776340`, empty |
| DoubleAnimation | `0x0107DCD4` | DoubleAnimationBase, then AnimationTimeline | `0x009B4680` | `0x009B4A70` |
| PropertyAnimationUsingKeyFrames | `0x0106D734` | AnimationTimeline | `0x009AE290` | `0x009ADDB0` |
| TimelineGroup | `0x0107C24C` | Timeline | `0x009CAB40` | `0x009CAC70` |
| ParallelTimeline | `0x0107C2BC` | TimelineGroup | `0x009CAB40` | `0x009CAC70` |
| Storyboard | `0x0107C32C` | ParallelTimeline | `0x009CAB40` | `0x009CAC70` |

Animatable adds no behaviour of its own. Its table has only the 14
DependencyObject slots. ParallelTimeline differs from TimelineGroup only in its
destructor cell. Storyboard differs from ParallelTimeline in its destructor and
in slot `+0x54`.

The shared timeline slots are as follows. STATIC.

| Slot | Role | Base | Group | Keyframes |
| --- | --- | --- | --- | --- |
| `+0x38` | Begin | `0x009AC4B0` | Same | Same |
| `+0x3C` | Stop | `0x009AC3C0` | `0x009CACE0` | Base |
| `+0x40` | Pause | `0x009AC3E0` | `0x009CAD50` | Base |
| `+0x44` | Resume | `0x009AC3F0` | `0x009CADC0` | Base |
| `+0x48` | Rewind request from a parent | `0x009AC3B0`, forwards to `+0x5C` | Same | `0x009AE020` |
| `+0x54` | Completed hook | `0x009AC400`, empty | Same, except Storyboard `0x009A6490` | Base |
| `+0x58` | Complete | `0x009AD450` | `0x009CAB00` | Base |
| `+0x5C` | New iteration | `0x009AC3A0`, empty | `0x009CAC00` | `0x009ADD80`, forwards to `+0x48` |

### What is absent

STATIC. The markup readers accept `Storyboard`, `DoubleAnimation`,
`PropertyAnimationUsingKeyFrames` and `DiscreteValueKeyFrame` (compares at
`0x00949D1A`, `0x00949E5A`, `0x00949EFB` and `0x0094A033`). RTTI names no other
class under AnimationTimeline than the two in the table and their
DoubleAnimationBase. The file holds no `FillBehavior`, `HandoffBehavior`,
`ColorAnimation`, `ThicknessAnimation`, `ObjectAnimation`, `SeekStoryboard`,
`SkipStoryboard`, `LinearDoubleKeyFrame`, `SplineDoubleKeyFrame` or
`ParallelTimeline` markup text. No timeline slot seeks.

INFERRED. The interpolated type is always one binary32 scalar, formatted as
text. A colour, thickness or enumeration can only change by discrete text
writes, or through separate scalar properties.

## Timeline properties

STATIC. The property array at `0x012E7FB8` has exactly six entries. The
constructor is `0x009AD590`. The setter `0x009AD210` indexes the same six.

| Index | Property | Field | Default | Value grammar |
| --- | --- | --- | --- | --- |
| 0 | `RepeatBehavior` | `+0x3C` word count, `+0x3E` flags | 1, finite | [Below](#repeatbehavior) |
| 1 | `AutoReverse` | `+0x80` bit `0x20` | False | Boolean |
| 2 | `Duration` | `+0x48` qword | 0 | Timespan |
| 3 | `BeginTime` | `+0x58` qword | 0 | Timespan |
| 4 | `AnimeTime` | `+0x68` qword | 0 | Output |
| 5 | `SpeedRatio` | `+0x78` float | 1.0 | Float |

The timespan parser `0x009152B0` yields milliseconds. STATIC.

- With no colon, the whole text is seconds, read by atof.
- Otherwise the parts are read left to right as days, hours, minutes and
  seconds. The first delimiter decides whether a days part is present. A `.`
  means days came first. A `:` means the text starts with hours.
- Days, hours and minutes are integers. Seconds are multiplied by 1000.0 and
  truncated toward zero.
- There is no arm for `Automatic` or `Forever`. INFERRED. Either word used as a
  Duration gives 0, because atof finds no number.

Two parts are therefore hours and minutes, not minutes and seconds. INFERRED.

### RepeatBehavior

STATIC. Parser `0x00915FF0` compares the text with `Forever` (`0x01068B18`),
case-sensitive and whole. A match sets flags `0x03`, where `0x02` means forever.
Any other text goes to the integer parser `0x00988A30`. The low 16 bits become
the count, flag `0x01` is set and flag `0x02` is cleared. The integer parser
accepts a `0x` hexadecimal prefix, skips other leading zeros and stops at the
first character that is not a digit. A trailing `x` is therefore ignored, and
the duration form `0:0:5` reads as a count of 0. EMULATED for the integer parser.

With a count of 0 and a finite D, nothing is evaluated and nothing completes,
because the scheduler returns at `0x009ACA30..0x009ACA3C`. With D all ones the
arm of step 8 [below](#scheduler) runs first, so samples still occur. EMULATED.

## Setup

Begin `0x009AC4B0` calls slot `+0x4C` and stores the returned qword at `+0xE8`.
It is called the span below. Begin skips both when the target lookup fails
(`0x009AC4B4..0x009AC4BE`), but it still restarts the timer. A group prepares
each child through `0x009AC360`, which stores the child's own span in the same
field of the child. STATIC.

`0x009AD020` is the common tail of every setup. It copies the properties into
run state and zeroes the clock. The copied fields are listed in
[Setup of an auto-reversing timeline](sqwt-double-animation-clock.md#setup-of-an-auto-reversing-timeline).
It also clears the pause byte `+0x129`, sets the active byte `+0x128` and copies
SpeedRatio to `+0x124` (`0x009AD10E..0x009AD157`). STATIC.

With D the Duration of one iteration, C the cycle length (D, or 2D with
AutoReverse), N the repeat count and L the iteration limit (N, or 2N with
AutoReverse), it returns

`span = trunc((C * N + BeginTime) / SpeedRatio)`

(`0x009AD19B..0x009AD1E0`). It returns all ones when RepeatBehavior is Forever
or D is all ones (`0x009AD17C..0x009AD199`, `0x009AD1F4`). The span is in the
timeline's own input units, before its SpeedRatio. The float argument that a
group derives from its SpeedRatio and passes down is not read by this routine.
STATIC.

### Automatic Duration

STATIC. Two setups write the Duration property through `0x009AC730` before the
common tail copies it.

| Timeline | Written Duration |
| --- | --- |
| Group | Unsigned maximum of the child spans, 0 with no children (`0x009CAB55..0x009CABE1`) |
| Keyframes | Largest KeyTime after sorting, 0 with no frames (`0x009AE30B..0x009AE35D`) |

DoubleAnimation writes it only when Velocity is set. See
[Velocity setup](sqwt-double-animation-velocity.md#setup). Because that write at
`0x009B4A36` precedes the tail call at `0x009B4A48`, the scheduler's D is the
Velocity-derived span too. STATIC.

The write goes through `0x009C2130` in mode 0, which replaces an explicit value.
It is refused only when property flag `0x02` is set
(`0x009C2151..0x009C2171`), and that flag comes from descriptor flag `0x80`
(`0x009AD969..0x009AD979`), which `AnimeTime` has (`0x00F290F9`). No direct
reference to the flag word of the Duration descriptor was found. Consequently a
`Duration` declared on a Storyboard or on a keyframe animation has no effect. It
is recomputed on every Begin.
EMULATED for a group that declared 5000 and had children with spans 200 and 400.
The stored Duration became 400.

A child that repeats forever has a span of all ones, which is the unsigned
maximum. Its group then never completes. EMULATED.

A child whose target cannot be resolved is not prepared and contributes 0
(`0x009AC36C..0x009AC373`). The constructor leaves count and limit both at 1
(`0x009AD776..0x009AD77C`), so a child that was never prepared gives no sample
when ticked. EMULATED. A later group iteration zeroes its count, and its next
tick then requests one zero-length sample and completes. EMULATED. Both leaf
evaluators return without a write when the target lookup fails
(`0x009B4AC8..0x009B4ACE`, `0x009ADDCE..0x009ADDD4`).

The span is truncated, and so is `trunc(input * SpeedRatio)` in the scheduler.
With a fractional SpeedRatio a child can therefore miss its end inside a group.
EMULATED: a child with Duration 500 and SpeedRatio 1.5 has span 333. Its group
stops at 333, where the child's last sample is 499. The child never gets its end
sample and never completes. As a root the same timeline completes at 334.

## Scheduler

`0x009AC820` receives a record of five qwords.

| Offset | Lane | Use |
| --- | --- | --- |
| `+0x00` | Position in the cycle, 0 to C | Keyframe evaluator |
| `+0x08` | Position in the iteration, 0 to D | DoubleAnimation, and the input of every child |
| `+0x10` | C | |
| `+0x18` | D | |
| `+0x20` | Time since BeginTime, or the iteration boundary | |

The root call supplies elapsed milliseconds in every lane (`0x009ACEF0`). A
group passes its own record unchanged to each child. A child therefore runs on
the parent's iteration position, already scaled by the parent's SpeedRatio and
already past the parent's BeginTime. STATIC.

One tick follows these steps. STATIC, with every finite forward rule EMULATED.

1. `delta = input - previous`. Store input as previous. If paused, return.
2. `total = total + delta`. Publish it as `AnimeTime`.
3. `t = trunc(total * SpeedRatio)`.
4. If delta is negative and t is below BeginTime, set total and t to BeginTime.
5. If t is below BeginTime, return. Nothing is written before BeginTime.
6. If the total before this tick already exceeded the span and the timeline is
   not Forever, return.
7. `t = t - BeginTime`.
8. If D is all ones, evaluate with t in lanes 0, 1 and 4, and return. Such a
   timeline never completes.
9. If not Forever and the forward count (`+0x118`) has reached L, return.
10. Take the forward branch when delta is zero or positive, otherwise the
    [backward branch](#backward-branch).

The forward branch then does this.

1. While Forever or count is below L, and t is at least `(count + 1) * D`:
   - Evaluate the boundary. Lanes 0 and 1 are D. When AutoReverse is set and the
     count is odd, lane 0 is C and lane 1 is 0. Lane 4 is `(count + 1) * D`. With
     D zero every lane is 0.
   - Add one to the count.
   - If count is still below L, call slot `+0x5C` with 1 when AutoReverse is set
     and the new count is odd, otherwise with 0.
2. If Forever or count is below L, take `r = t mod D`. When r is not zero,
   evaluate with lane 1 equal to r, or to `D - r` in an odd auto-reversed
   iteration. Lane 0 is `t mod C`.
3. If count has reached L, call slot `+0x58`.

Consequences. EMULATED.

- When D is not all ones, the sample that completes a forward run is exactly the
  boundary value, however late the tick is. Overshoot is not passed on.
- One late tick evaluates every boundary it crossed, in order, and then the
  remainder.
- A tick exactly on a boundary gives one sample, the end value. There is no
  extra sample at the start of the next iteration.
- The first tick, with elapsed 0, gives no sample when D is positive and not
  all ones.
- A finite timeline with zero D gives one sample per iteration, L in all, and
  completes on the first tick that reaches BeginTime.
- Later ticks after completion return at step 6 or step 9. Completion is
  reported once.
- With BeginTime 300, Duration 500 and SpeedRatio 2, the span is 400. BeginTime
  is compared with scaled time, so SpeedRatio shortens the delay as well.

### Forever with zero Duration

STATIC. A Forever timeline skips the limit test at `0x009ACA60..0x009ACA67`,
and with D zero the boundary stays 0. The loop at `0x009ACA60..0x009ACBAE` then
has no exit. EMULATED: the routine had not returned after 400000 instructions.
INFERRED: a Forever Storyboard whose children all have zero span would hang the
client. An implementation should avoid the loop. The shipped markup never
declares this case. See [Shipped markup](#shipped-markup).

### Children

STATIC. A group evaluates by ticking each child once, first to last, in append
order (`0x009CAC70`). The tick does not test the active byte. A finished child
is skipped by its own count, so it stops writing and leaves its last value in
place.

At each new group iteration, `0x009CAC00` calls `0x009ACF40` on every child
before the remainder sample. It zeroes the child's counters, sets the active
byte, and sets previous and total to 0 for a forward iteration or to the
child's span for a reversed one. It then calls the child's slot `+0x48`, which
passes the request to nested groups and to keyframe cursors. Endpoints are not
captured again.

EMULATED with two children, spans 200 and 400, in a Forever group ticked at 250
and then 450. The second tick gave the second child's end sample, its
completion, the two rewinds, and then the first child's sample at 50.

## Backward branch

A root's input never decreases in normal use. Delta is negative only for
descendants of an auto-reversing group during its odd iterations. INFERRED from
lane 1.

STATIC. The branch at `0x009ACC93..0x009ACEC5` uses its own count at `+0x11C`,
called B.

1. While B is below L and t is at most `(L - B - 1) * D`, evaluate the start of
   the iteration. Lanes 0 and 1 are 0, or D when AutoReverse is set and B is
   even (`0x009ACD39..0x009ACD74`). Lane 4 is `B * D`. Add one to B. If B is
   still below L, call slot `+0x5C` with 1 when AutoReverse is set and the
   forward count is even, otherwise with 0 (`0x009ACDC8..0x009ACDEE`).
2. If B is below L and `r = t mod D` is not zero, evaluate with lane 1 equal to
   r, or `D - r` when AutoReverse is set and B is even.
3. If B has reached L, call slot `+0x58`.

Three side effects differ from a true mirror. EMULATED.

- A child shorter than its group may not play backward. The rewind sets its
  total to its span. If the next input is at or above that span, delta is not
  negative, so the child takes the forward branch, writes its end value,
  completes, and ignores the rest of the reversed iteration. If the first
  reversed input is already below the span, the child plays backward. With child
  spans 200 and 400 the shorter child gave only its end sample after the turn. A
  child whose span equals the group's Duration reverses normally.
- A child with a BeginTime completes when the input falls to BeginTime, and
  reports completion again on each later backward tick.
- The backward loop has no Forever test, so L is 2147483647 for a Forever child.
  Its first reversed tick goes forward, because its rewound total is all ones.
  The next, lower input enters the loop and evaluates one iteration start after
  another. The routine had not returned after 400000 instructions.

## Keyframes

STATIC, `0x009AE290`. Setup sorts the frames by KeyTime ascending, unsigned.
For at most 32 frames the sort is an insertion sort that keeps equal times in
declaration order (`0x009AF1F7..0x009AF203`, `0x009AEF80`). It then copies time
and text to a sample list. With AutoReverse it appends the frames again in
reverse order at time `2 * D - KeyTime` (`0x009AE4BA..0x009AE623`).

STATIC, `0x009ADDB0`. The evaluator compares lane 0 with the last evaluated
time at `+0x158`.

- Not smaller: write every frame from the cursor whose time is at most lane 0,
  in order, and advance the cursor past each.
- Smaller: write every frame from the cursor whose time is at least lane 0, in
  descending order, and move the cursor back. The cursor is the next frame that
  was not yet written, so this arm starts with that frame. It ends on the frame
  at or after lane 0, not on the one before it. EMULATED: after a sample at 250,
  a sample at 150 wrote frame 3 and then frame 2.

There is no interpolation and no selection of a single current frame. Each due
frame is a separate property write. While lane 0 does not decrease, a frame is
not written again until a rewind. EMULATED: frames at 0, 100, 200 and 300
sampled at 0, 50, 250 and 300 wrote frame 0, nothing, frames 1 and 2, then
frame 3.

A frame needs no KeyTime. The constructor default is 0 (`0x009CB150..0x009CB173`).

The rewind `0x009AE020` puts the cursor at the first frame with last time 0, or
at the last frame with last time equal to the span. The second form is used at
an auto-reverse turn, although the mirrored frames expect forward travel. So
the first sample after the turn writes the mirrored frames from the end back to
lane 0, and later samples write the due ones forward again. EMULATED. The
visible result is one sample that shows the next frame early.

## DoubleAnimation

Lane 1 is the only input. The equality test, the linear arm and the nonlinear
arm are described on the pages linked above. These points complete the rules.
STATIC.

- Type 0, `Liner`, on both ends selects the linear arm. `SpeedUp` (1) or
  `SlowDown` (2) on either end selects the cubic for the whole run
  (`0x009B46FF..0x009B485D`, names at `0x012DFF38`).
- The cubic's Y is taken at the linear fraction. The strengths of `SpeedUp` at
  the start and `SlowDown` at the end only move control X, so they do not change
  the result. INFERRED. `SlowDown` at the start gives Y1 equal to its strength,
  and `SpeedUp` at the end gives Y2 equal to 1 minus its strength.
- In the cubic arm the fraction is quantized to thousandths by truncation
  (`0x009B4B15..0x009B4B75`). The linear arm (`0x009B4BB4..0x009B4C5E`) has no
  such step and scales the elapsed time directly. Bit 0 of `+0x198` selects the
  arm at `0x009B4B08`.
- A reversed iteration runs the same curve backward through lane 1. It is not
  eased again from the other end.

## Completion

STATIC. `0x009AD450` runs in this order.

1. Disable the embedded timer and clear the active byte.
2. Call slot `+0x54`. Storyboard's `0x009A6490` calls slot `+0x08` of
   `CompletedCommand` (`+0x158`) with `CompletedCommandParameter` (`+0x168`),
   the interface at `+0xB4` of `CompletedCommandTarget` (`+0x160`) or
   null, and 0. It does nothing without a command.
3. Call slot `+0x08` of each container in the list at `+0x28`, in order. The
   list holds the TimelineCollections that own the timeline.

The last sample has been written before step 1. No step restores a target.
The value stays until another writer changes it, which is the only fill rule.

TimelineCollection `0x0106D70C` slot `+0x08` is `0x009AC460`. It calls slot
`+0x58` of the owning timeline at collection `+0x1C`, passing the child. A
group's `0x009CAB00` ignores any argument except itself, so a finished child
never ends its group. Only the group's own count does. If the owner at
collection `+0x20` is a BeginStoryboard, `0x009AF6C0` then clears the current
action of the trigger collection that began it.

That clear uses `0x009C24F0`. When the collection is exclusive (`+0x20` equal
to 1), it first stops the current action. INFERRED: if `CompletedCommand`
synchronously begins another storyboard in the same exclusive collection, step
3 stops the new one, because the clear does not check which action finished.
The exclusive flag is described in
[Style collection flag](action-menu-timer-icon-style.md#style-collection-flag).

## Begin, Stop, Pause and Resume

Trigger actions call these slots on the BeginStoryboard. STATIC.

| Action | Execute body | BeginStoryboard slot | Timeline slot |
| --- | --- | --- | --- |
| BeginStoryboard | `0x009AF6F0` | `+0x08` | `+0x38` |
| StopStoryboard | `0x009B4270` | `+0x0C`, `0x009AF760` | `+0x3C` |
| PauseStoryboard | `0x009B3ED0` | `+0x10`, `0x009AF7E0` | `+0x40` |
| ResumeStoryboard | `0x009B3B30` | `+0x14`, `0x009AF840` | `+0x44` |

Pause and Resume find their target by `BeginStoryboardName` with the same lookup
and cache as
[Stop](sqwt-keyframe-target-binding.md). A miss does nothing.

- Begin on a running storyboard whose target resolves is a full restart. Setup
  runs again, From is read again from the property if it is not declared, all
  counts and the clock return to 0, and pause is cleared. The interrupted run
  does not complete. No value is written until the next sample.
- Begin of a different BeginStoryboard does not stop the first one, unless both
  share an exclusive trigger collection.
- Stop disables the timer and clears the active byte on the children and then
  the group. It writes nothing and does not complete. Resume cannot restart it.
- Pause sets `+0x129` on the children and then the group. The timer keeps
  ticking. Each tick still moves the previous input, so time spent paused is not
  counted. EMULATED: a 500 timeline paused at 100, ticked at 900 and resumed
  completed at 1300. Children receive no sample while their group is paused.
- Resume clears the byte in the same order. The first tick after Resume adds
  the time since the last paused tick.

## Installed gathering gauges

MEASURED from `widget/MiningInputWidget.tpl`, `widget/FellingInputWidget.tpl`
and `widget/FishingInputWidget.tpl`. `Start_PowerGauge` begins the storyboard
`PowerAnime` on `TemplateLabel_Power`, and `Stop_PowerGauge` runs a
StopStoryboard for that name on the same Label. The tracks below target that
Label itself and are listed in declaration order.

| Window | Property | Track |
| --- | --- | --- |
| Mining | `RenderTransform.ScaleX`, `RenderTransform.ScaleY` | 0 to 1, Duration 1 s, BeginTime 0.1 s, AutoReverse, Forever |
| Felling | `RenderTransform.AngleZ` | To -45, Duration 0 |
| Felling | `RenderTransform.AngleZ` | -45 to 45, Duration 1.5 s, BeginTime 0.1 s, AutoReverse, Forever |
| Fishing | `RenderTransform.AngleZ` | To 0, Duration 0 |
| Fishing | `RenderTransform.AngleZ` | 0 to -45, Duration 0.75 s, BeginTime 0.1 s |
| Fishing | `RenderTransform.AngleZ` | -45 to 45, Duration 1.5 s, BeginTime 0.76 s, AutoReverse, Forever |

INFERRED from the Stop rule above: the last sample stays in the property, and
the property read that the window script makes after `Stop_PowerGauge` returns
it. The two Fishing tracks overlap from 0.76 s to 0.85 s, where the later child
writes last.

## Shipped markup

MEASURED. The `.form`, `.tpl`, `.style`, `.skin` and `.sml` files under
`client/sqwt` were decoded with `xivl extract-resource --as sqwt` and parsed as
in [the BeginTime census](../script/timed-inform-widgets.md#storyboard-begintime-census).
The one file that does not parse is named there.

| Fact | Count |
| --- | ---: |
| Storyboard, each the only child of its BeginStoryboard | 1316 |
| DoubleAnimation | 2740 |
| PropertyAnimationUsingKeyFrames, each with one DiscreteValueKeyFrame | 1229 |
| DiscreteValueKeyFrame with a KeyTime | 88 |
| Storyboard with RepeatBehavior, always `Forever` | 37 |
| DoubleAnimation with RepeatBehavior, always `Forever` | 47 |
| DoubleAnimation with AutoReverse `True` | 28 |
| PropertyAnimationUsingKeyFrames with AutoReverse `True` | 0 |
| Storyboard with AutoReverse, Duration or SpeedRatio | 0 |
| Any timeline with SpeedRatio | 0 |
| StopStoryboard, PauseStoryboard, ResumeStoryboard | 950, 6, 6 |

INFERRED. With no auto-reversing Storyboard and no keyframe reversal, the
backward branch and its side effects are unused by shipped markup. Every Forever
Storyboard has at least one child whose declared BeginTime plus Duration or
KeyTime is positive, and every Forever DoubleAnimation declares a positive
Duration, so the endless loop is not reached while such a child resolves its
target. A numeric repeat count is never declared.

## Open

- The backward keyframe arm with its cursor at the list end calls the checked
  iterator failure routine `0x009D22B4` (`0x009ADF3F..0x009ADF44`). No route to
  that state was traced, and neither was the installed failure handler.
- A SpeedRatio of zero or below was not settled. With zero, the emulated setup
  returned `0x8000000000000000` and the scheduler gave no sample. The live x87
  exception mask is not known.
- Setup with a zero Duration and no Velocity divides by zero in DoubleAnimation
  at `0x009B49BF`. Its exception state is still open, as on the clock page.
- Whether `CompletedCommand` can begin a storyboard in the same exclusive
  collection synchronously was not traced through the command route.
- The order of keyframes with equal KeyTime above 32 frames was not traced.
- The order between timers of separate root Storyboards is the timer dispatch
  order on the clock page. Precedence on a shared target was not studied beyond
  that.
- No timeline, completion or rendered value was observed in a running client.

## Reproduction

Verify the executable identity. Read the vtable cells and their locators.
Disassemble `0x009AC820..0x009ACEE6`, `0x009AD020..0x009AD1FE`,
`0x009ACF40..0x009AD01C`, `0x009CAB00..0x009CAE22`, `0x009AE020..0x009AE678`,
`0x009ADDB0..0x009AE00F`, `0x009AD450..0x009AD4D1`, `0x009A6490..0x009A64CC`
and `0x009AC460..0x009AC49E`.

For the emulation, map the executable's sections at their VAs. Build a zeroed
object with the property fields above and a table whose `+0x50`, `+0x54`,
`+0x58` and `+0x5C` cells point at recorders. Call `0x009AD020`, store the
result at `+0xE8`, then call `0x009AC820` with one value in all five lanes.
Keep decoded markup and listings outside tracked files.

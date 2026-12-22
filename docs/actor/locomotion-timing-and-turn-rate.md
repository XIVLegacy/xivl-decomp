# Locomotion timing, turn rate and Cibm rows

This page records the timing side of local locomotion: the walk debounce, the
rate of the auto-run turn, facing while locked on, the level change ramp, the
stop and turn parameters and the clip fallback. Most of the numbers come from
the installed `cibm` rows. The level enum and the motion states are on the
[selection page](locomotion-selection.md), the remote chase on the
[auto-move page](remote-actor-auto-move.md) and the
[chase gate page](remote-actor-chase-gate.md), and the heading chase on the
[turn chase page](chara-turn-chase.md).

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions and constants were decoded with
Capstone 5.0.7 from the file-backed bytes. Zword decompile, caller and
instruction search results served as leads. Rows were read with Python from an
install of build `2012.09.19.0001`.

`C` is the CharaActor and `H = C+0xBF0` its movement helper. A unit is one
unit of the slot-142 delta. Seconds use the
[delta unit](chara-turn-chase.md#delta-unit) of 1/29.97003 s, which is INFERRED
there.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The local selector runs at most once per slot-142 call, on the whole frame delta | STATIC | [Walk debounce](#walk-debounce) |
| A partial deflection requests walk on the first call that starts with at least 3.0 units in `C+0x11BC`, which starts at 0 | STATIC | [Walk debounce](#walk-debounce) |
| With auto-run on, the input bytes `a` and `c` rotate the direction by `-(a + c) / 20` radians per unit | STATIC, the byte value of a held key is UNPROVED | [Auto-run turn and release](#auto-run-turn-and-release) |
| In the first person and lock arms a positive byte `b` ends auto-run without the latch test or the cone test | STATIC, that `b` is the backward axis is INFERRED | [Auto-run turn and release](#auto-run-turn-and-release) |
| In the lock arm auto-run steers at the locked actor | STATIC | [Auto-run turn and release](#auto-run-turn-and-release) |
| In battle stance a moving local player faces the locked actor. The field machine faces the movement direction | STATIC | [Locked-on facing](#locked-on-facing) |
| A `cibm` row supplies the arrival radius, the level change ramp, the turn duration, the standing turn delay, the loop phase offset and the fallback name | STATIC | [Cibm row](#cibm-row) |
| The player rows hold the values tabulated here | STATIC for the installed bytes, INFERRED that the live actor loads one of these tables | [Installed player rows](#installed-player-rows) |
| The stop row used by a release depends on the time since the last level change | STATIC | [Stop window](#stop-window) |
| With default speeds the arrival radius is 0.660 at walk and 1.285 at run | STATIC formula, INFERRED rows | [Arrival radius](#arrival-radius) |
| A missing start clip plays the second name of its row, or completes at once | STATIC for the path, INFERRED that `cbnm_01f_f_rs` takes it | [Clip fallback](#clip-fallback) |

STATIC means read from instructions or installed data. INFERRED names the link
that is not proved. UNPROVED means no evidence settles it.

## Walk debounce

`0x00665220` has one direct caller, `0x00667D76` in slot 142. Once the local
actor passes the
[report block gates](position-report-cadence.md#actor-gates), every path
reaches it through `0x00667D6D`, whether or not a report is sent. It
receives the slot argument unchanged, so the
[selector](locomotion-selection.md#selector-0x00661270) `0x00661270` sees one
value per frame and not the sub-steps of at most 1.0 used by the movement loop.
With input or auto-run, a null camera or a camera mode above 10 skips the
selector, and so do the two releases of the lock and first person arms.

Outside battle stance and without auto-run, `0x006614C1..0x00661505` compares
`C+0x11BC` with the float 3.0 (`0x00FA7AD8`) first. Below 3.0 it adds `dt` and
returns with the level unchanged. Otherwise it requests level 1. With `dt` of
1.0 the request comes on the fourth call. A running actor whose input drops to
a partial deflection keeps running for the same time. The wait is at least 3.0
units, about 0.100 s.

The constructor stores 0 (`0x0065F3A1`). The only clears in the selector are
the arms with `m <= 0.01` (`0x00661457`) and `m >= 0.99` (`0x00661498`) of that
path. The walk request, the selector's `lock` rule, battle stance and auto-run
leave the sum as it is. At `m >= 0.99` there is no delay: the request is level 2
with the walk toggle `C+0x168` clear, and level 1 with it set
(`0x0066148E..0x006614BE`).

## Auto-run turn and release

The [auto-run page](auto-run-latch.md#per-frame-update) lists the three arms of
the update. `a`, `b`, `c` and `d` are the input bytes divided by 100.0.

| Camera modes | Arm | With auto-run on |
|---|---|---|
| 0, 2, 8, 9, 10 | `0x0066534F` | Release by cone and latch, else turn |
| 1, 3 | `0x006656F8` | `b > 0` releases (`0x00665713`), else turn |
| 4 to 7 | `0x006658A5` | With a target, `b > 0` releases (`0x006658CC`), else steer |

The release jumps to `0x00665590`, which stores latch 1 and calls
`0x007B04A0(H, 0)`. It lies past the latch test at `0x00665583`, so the arms
other than the first need no prior keep pass.

The turn calls `0x007AA5B0` with `(a + c) / -20.0 * dt`
(`0x006655A5..0x006655CB`, `0x00665783..0x006657B3`). That routine, when the
object at `H+0x2D4` permits, rotates the direction `H+0xC0` about the Y axis
and copies it to `H+0x190`. Its matrix comes from `0x0060D290`, built from
`fcos` (`0x009D6280`) and `fsin` (`0x009D63B0`), so the argument is radians.
For `a + c = 1.0` this is 0.05 radians per unit, about 1.50 radians or 85.9
degrees per second. The heading then follows the direction at up to 10 degrees
per unit ([turning](remote-actor-chase-gate.md#turning-while-chasing)).

The lock arm with auto-run on and a resolved target takes the flat vector from
the actor to the target (`0x006658D2..0x00665952`), passes its length to the
selector as `m` and stores its direction through `0x007AA690`. The input bytes
other than `b` do not enter. Without a target it builds the camera relative
vector from the bytes (`0x006659A3`).

## Locked-on facing

`0x007AFD90` copies the identity at TargetActor `+0x134` to `H+0x08` for the
local player (`0x007AFDD5..0x007AFDE4`). That identity is the
[locked actor](camera-held-keys-and-lock-aim.md#receiver) of the camera. The
constructor value of `H+0x08` is `0xC0000000`.

The battle callback `0x008BF0A0` with a nonzero level and a resolved target
calls `0x008AF060(target heading, class)` (`0x008BF122..0x008BF12C`). That
routine passes the target heading to `0x007A7880` when the turn state
`H+0x1B8` is 0 or 2 (`0x008AF09D..0x008AF0BE`). The
[heading chase](chara-turn-chase.md#chase) then turns toward the target at 10
degrees per unit while the direction of travel stays independent. The unlocked
routine `0x008ADEA0` passes the movement heading instead. The field callback
`0x008BF790` reads neither the target flag, the target class nor the target
heading.

`0x007AFD90` computes the class from target heading minus movement heading
(`0x007B00AB..0x007B00FA`): 0 within 45 degrees of zero, 3 from 45 to 135, 1
from 135 to 225 and 2 from 225 to 315. In the start arm at `0x008AF0E0` the
classes 0, 1, 2 and 3 select battle states 10, 16, 14 and 15.

A standing actor uses the
[target-facing update](character-movement-displacement.md#target-facing-update),
which starts a turn once the gap reaches 80 degrees. A ramped change to level 0
sets its delay `H+0x24` (`0x007B0315..0x007B0329`, `0x007B03F2..0x007B03FB`):
the row byte `+0x2A` when a positive ramp pair was read, 30.0 otherwise. A
value of -1 or 0 gives no delay. A change that
[removes the ramp](#level-change-ramp) does not set it. The counter adds the
time scale `H+0xF8` once per call (`0x007B1CD8..0x007B1D10`), not the step
length. It advances only on sub-steps that pass the update's gates and its gap
test. With frame deltas of 1.0 or less and a scale of 1.0 it therefore counts
frames.

## Cibm row

`0x00851770` decodes a row of stride `0x2E` into a `0x28` byte value. The
[loader](remote-actor-auto-move.md#cibm-metadata) keys it by the first name and
`0x007B1D40` copies it to `H+0x234` when a motion state is looked up.

| Row offset | Destination | Use |
|---|---|---|
| `+0x00` | key | motion name, 16 bytes padded with spaces in the installed data |
| `+0x18` | value `+0x10` | second name of 16 bytes, [clip fallback](#clip-fallback) |
| `+0x10` | `H+0x254` | arrival radius count, and ramp length times 2 |
| `+0x11` | `H+0x255` | ease times 10 |
| `+0x12` | `H+0x256` | ramp start speed in tenths of a distance unit per second, negative keeps the current speed |
| `+0x2A` | `H+0x257` | standing turn delay |
| `+0x13` | `H+0x258` bits 0 to 5 | turn duration |
| `+0x15` | bits 6 to 13 | [phase offset](#start-and-loop-phase) |
| `+0x28` | bits 14 to 21 | not traced |
| `+0x29` | bits 22 to 29 | [stop window](#stop-window) |
| `+0x2B` equal to 1 | bit 30 | enables the phase offset |
| `+0x2C` equal to 1 | bit 31 | not traced |

A byte `0xFF` stays -1 for the offsets `+0x10`, `+0x11`, `+0x12` and `+0x2A`
and reads as 0 for `+0x13`, `+0x15`, `+0x28` and `+0x29`
(`0x008517F8..0x0085189E`). A name with no row gives `H+0x254..0x257` of 10,
1, 0, 0 and `H+0x258` of 10 (`0x007B1EAB..0x007B1ECB`).

## Installed player rows

`client/chara/pc/c001/act/cmn/fid/base/0001` (188288 bytes, SHA-256
`dab40cc1f6dcf27ae9d0165b936d429d424ca0d6be0026d080563e251c6eaa27`) holds a
`cibm` table with these values. A dash is `0xFF`.

| Names | `+0x10` | `+0x11` | `+0x12` | `+0x13` | `+0x29` |
|---|---:|---:|---:|---:|---:|
| `cbnm_id0` | 10 | 10 | - | - | - |
| `cbnm_trn_l`, `_r` | - | - | - | 30 | - |
| `cbnm_trn_bl`, `_br` | - | - | - | 45 | - |
| `cbnm_01f_f_ls`, `_f_rs` | 20 | 20 | 2 | - | 10 |
| `cbnm_01f_l`, `_r` | 20 | 20 | 2 | 13 | 10 |
| `cbnm_01f_bl`, `_br` | 20 | 20 | 2 | 20 | 10 |
| `cbnm_02f_f_ls`, `_f_rs` | 10 | 5 | 2 | - | 20 |
| `cbnm_02f_l`, `_r`, `_bl`, `_br` | 10 | 5 | 2 | 10 | 20 |
| `cbnm_01f_lp0`, `cbnm_02f_lp0` | 10 | 10 | - | - | - |
| `cbnm_01f_stp_ls`, `_rs` | 25 | 6 | - | - | - |
| `cbnm_02f_stp_ls`, `_rs` | 25 | 4 | - | - | - |

The stop rows hold `+0x2A` of 15 and the other rows listed hold `0xFF` there.
The loop rows hold `+0x15` of 16 (walk) and 10 (run). Across the 354 tables
under `client/chara/pc` that hold `cbnm_id0`, the byte fields of `cbnm_id0` and
of the four stop rows do not vary. Start and turn rows vary in a minority of
tables. For example `cbnm_trn_bl` is 40 in most. Monster tables were not read.

### Level change ramp

The [branch conditions](remote-actor-chase-gate.md#stop-profile) select the
length from these bytes. The motion callback runs at `0x007B0145`, before the
read at `0x007B01C2`, so the row is that of the state just entered. With
`H+0x1A8` negative:

| Row in `H+0x234` | Length in units | Ease | Start speed |
|---|---:|---:|---|
| walk start | 10.0 | 2.0 | 0.2 per second |
| run start | 5.0 | 0.5 | 0.2 per second |
| `cbnm_id0`, loop rows | 5.0 | 1.0 | current |
| walk stop | 12.5 | 0.6 | current |
| run stop | 12.5 | 0.4 | current |
| no row | 5.0 | 0.1 | 0 |
| `+0x10` or `+0x11` not positive, for example a turn row | 30.0 | 0.5 | current |

Two cases override the table. A level 0 request while the turn state `H+0x1B8`
is 1 and the applied level is nonzero ramps to zero speed over 10.0 units with
ease 1.0 (`0x007AFEF3..0x007AFF17`, `0x007B02E6`, `0x007B03D0`). The flag and
appearance tests of the [branch table](remote-actor-chase-gate.md#stop-profile)
remove the ramp.

`0x007A7BD0` advances the ramp. While `H+0x100 >= 0` it sets the live speed
`H+0xF4` to `v0 + (v1 - v0) * f(t / n)`, with `v0 = H+0xF0`, `v1 = H+0xEC`,
`n = H+0x100`, `t = H+0xFC` and `f(x) = pow(x, ease)`, or `x` for ease 0. It
then adds `H+0xF8 * step` to `t`. When `t` exceeds `n` it stores `v1` and sets
`H+0xFC` and `H+0x100` to -1.0. A stop has `v1` of level 0.

With the stop rows the [remote stop path](remote-actor-chase-gate.md#stop-profile)
has `n = trunc(12.5 + 0.5) = 13` points, about 0.43 s.

### Stop window

`0x007A4950` is true while the current row byte `+0x29` is nonzero and the time
`H+0xE8` is below it. `0x007AFD90` zeroes `H+0xE8` at a level change and
`0x007A4B60` adds `H+0xF8 * step` to it. The stop handler `0x008B2970` runs
before the zeroing, so it reads the time since the previous change.

| Window | Actor | Row left in `H+0x234` | Stop blend count |
|---|---|---|---:|
| true | local | `cbnm_id0` (`0x008B2A20..0x008B2A74`) | 5 |
| true | other | stop row (`0x008B2DE5..0x008B2E3C`) | 15 |
| false | any | stop row (`0x008B3092..0x008B30E9` and the run arm) | 5 |

The `cbnm_id0` seed named on the
[selection page](locomotion-selection.md#state-machine) therefore applies to a
release early in a start clip: within 10 units at walk or 20 at run. Such a
local release ramps down over 5.0 units with ease 1.0 and no turn delay. A
later release, including any from a loop, ramps over 12.5 units with ease 0.6
or 0.4 and a turn delay of 15.

### Arrival radius

The [radius rule](remote-actor-auto-move.md#arrival-radius) sums
`v * (1 - pow(i / 25, ease))` for `i` from 0 through 25 over the stop row, with
`v` the table speed of level `H+0x80`. With the default speeds of 1/15 and 1/6
per unit and f32 steps this gives 0.660 at walk and 1.285 at run. A server
that sends other `0x00D0` speeds scales the radius by the same factor.

### Turn duration

The turn start `0x007B0530` calls the
[turn motion listener](chara-turn-chase.md#turn-class-motion-states) at
`0x007B0607` before `0x007A4CD0` at `0x007B0631`. With the field listener and
mode 0 or 1, the listener enters a turn state, which looks up the turn row.
`0x007A4CD0` then takes `max(10.0, bits 0 to 5)` from that row. The same value
is the timer that ends a turn wait
([turn request](chara-turn-and-field-consumers.md#turn-request)).

With the player rows a talk turn lasts 30 units (about 1.00 s) for the side
classes and 40 or 45 units for the back classes. Mode 2 stores 0. A mode
outside 0 and 1 enters no turn state and keeps the current row, which for
`cbnm_id0` gives 10.0. Which rows an NPC holds depends on its resident bank and
is UNPROVED.

The field walk and run handlers make their start turns through `0x007AA7D0`
(`0x008B4610`, `0x008B56E6`) when the turn state is 0. They pass a listener flag
of 0 and mode 0, so no turn motion plays and the duration comes from the start
row. It is 13 units (walk side), 20 (walk back) or 10 (every run start and the
straight walk).

### Start and loop phase

The walk and run handlers pass phase 0 for a start state. `0x008AC890` returns
the value passed in unless bit 0 of `C+0x2B78` is set, in which case it can
copy the phase of another actor that is playing `cbnm_id0`. The end-of-clip
callback passes its carried overshoot. When the previous row has bit 30, the
caller adds row byte `+0x15` of the new row
(`0x008B2722..0x008B274B`). Start rows with `+0x2B` of 1 in the table above are
`cbnm_01f_f_ls`, `_f_rs`, `_l`, `_bl` and `cbnm_02f_f_ls`, `_f_rs`, `_r`,
`_bl`. The loop after such a start therefore begins 16 (walk) or 10 (run)
phase counts further in. The
[phase unit](locomotion-selection.md#blend-count-and-phase-fields) of 1/30 s is
INFERRED.

## Clip fallback

1. `0x007B9030` tests whether an `mcb` resource exists for the name
   (`0x00665F60`). When the third character is `n` it retries with `b`
   (`0x007B90F1..0x007B9142`). It returns 0 when both fail.
2. The handler then calls `0x007B1AA0` with the same name. A `cibm` row for it
   supplies the second name, and the handler plays that
   (`0x008B27E5..0x008B2837`).
3. With no row, or a second failure, it calls the completion holder at once
   with the current state and phase 0 (`0x008B2851..0x008B2875`). A start state then goes
   to its loop, and a stop or turn state to idle.

The second name of `cbnm_01f_f_rs` is `cbnm_01f_f_ls` and that of
`cbnm_02f_f_rs` is `cbnm_02f_f_ls` in the table above. The
[bank census](locomotion-bank-census.md) finds no `f_rs` motion entry, so a
right-foot start is INFERRED to play the left-foot clip. The `mcb` test itself
was not run against the banks.

## Open

- The signed byte that a held movement key writes to `C+0x11B8`, and so the
  auto-run turn rate for one key. The
  [keyboard polling helper](../input/player-movement-command-origin.md#keyboard-polling-helper-own-body)
  writes 100 or -100 into its argument pair, but the path from that pair to the
  byte is not traced here.
- The screen direction of a positive rotation.
- Which of the `cibm` tables a live actor holds when several are loaded, and
  the values of monster and NPC tables.
- The alias maps that `0x007B1960` applies to a name before the lookup.
- The writers of `H+0x1A8`. A value of 0 or more removes the ramp.
- Row bytes `+0x28` and `+0x2C`.
- No live retail session was observed.

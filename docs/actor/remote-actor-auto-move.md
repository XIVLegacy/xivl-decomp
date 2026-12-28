# Remote actor auto-move

A remote actor (an NPC or another player) is moved by two server records.
Map clientbound `0x00D0` fills a per-actor speed table. Map clientbound
`0x00CF` supplies a gait level, a target position and a rotation. The client
does not place the actor at the `0x00CF` position. A chase step moves the actor
toward the target each timestep at the table speed of the gait level, and the
actor decelerates once it is within an arrival radius. This page records that
contract, its constants and the points that remain open. The
[locomotion selection finding](locomotion-selection.md) owns the animation
level and state machine that the chase feeds. The
[wire census](../net/move-actor-wire-census.md) owns the capture counts, and
[retail movement attribution](retail-movement-attribution.md) splits them by
actor kind.

Labels. STATIC means the cited instructions and data state it. OBSERVED means
it was counted in the retail captures. INFERRED is an interpretation of STATIC
evidence. OPEN is not established. The client notes also use the
[client implementation labels](../ai_agents/evidence-and-claims.md#client-implementation-labels).

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VA.

Producing tools are Ghidra CLI decompile and cross-reference queries,
Capstone 5.0.7 x86-32 disassembly, LLVM 21.0.0 disassembly and original PE
section mapping. Decompiler output supplied leads for instruction checks.
`python tools/verify_remote_actor_auto_move.py --exe <ffxivgame.exe>`
authenticates the executable and the listed `staticChecks` ranges in
`config/remote_actor_auto_move.json`. The Cibm producer and easing constants
below are separate disassembly and PE observations. No live session was
observed.

Roles. `C` is the CharaActor. `H = C+0xBF0` is the movement helper. `E` is the
CharaElement. `T` is the `0x00CF` or `0x00D0` wrapped actor record, counted
from its first byte (the u16 opcode is at offset 2). A step is one unit of the
timestep argument that the slot-142 update passes to `0x007B6C20`.

## Verdicts on the working assumptions

| Assumption | Verdict |
|---|---|
| `0x00D0` fills a four-slot table, wire value divided by 30 per step | The table has 16 slots. The wire carries slots 0 to 3. The divisor is STATIC. The wire value being per second is INFERRED. |
| Nonzero `0x00CF` state sets the auto-move level and the first vector is the target | STATIC. A zero state keeps the previous level, and the target is still replaced. |
| The actor advances toward the target at the table speed and stops by arrival | STATIC for the chase and the arrival test, behind the [chase gate](remote-actor-chase-gate.md). |
| The gait handed to the pose layer is the moving level | STATIC. The chase requests level `H+0x80` every step and the arrival requests 0. |
| The second vector often carries `(0,h,0)` with `h` near 1.1 to 1.7 | Refined. OBSERVED in 416 of 15100 records. Its `x` and `z` are always 0 and the client consumes only `y`, as a height above the ground, never as a position. |

## `0x00D0` speed list

Receiver `0x0058D052` (row `speed table receiver`) reads the count byte at
`T+0x90` and copies records `i` below the count, at most 16, as a float at
`T+0x10+8i` and a u16 slot at `T+0x14+8i`, into `E+0x188`. It writes slot
`0xFFFF` after the last record and sends element command `0x10` with `0x88`
bytes. The command arm (table below) is `0x0065CE50`. For each record it calls
`0x007A4750(slot, float / 30.0)` with the double `30.0` at `0x00FA7B18`.

`0x007A4750` stores `H+0x10C+4*slot` without a bound, then sets the live speed
scalar from the entry of the applied level `H+0xE0`. The scalar is `H+0xF4`, or
`H+0xEC` when the ramp length `H+0x100` is positive (the ramp is in the
[level change ramp](#level-change-ramp) section). A second 16-slot table at
`H+0x14C` is initialised like the first and then filled from the model's
[`cibg` resources](#authored-gait-speeds).

The float comes first and its slot follows in the same record. The payloads
agree. In the on-foot records the u16 values 0, 1, 2, 3 follow the floats 0.0,
2.0, 5.0, 5.0 (see the [wire census](../net/move-actor-wire-census.md#0x00d0-records)).
The `xivl-captures` study `movement-speed-band-observations` reads the same
bytes as `(slot, float)` and so pairs every value with the previous slot. The
client reading is the one that applies.

### Defaults before any `0x00D0`

The helper constructor (`0x007B82B0`, rows `constructor speed defaults` and the
two float rows) clears both tables, then stores slot 0 as 0.0, slot 1 as the
float `0x3D888889` at `0x00FE7FC4` (2.0 / 30) and slots 2 and 3 as the float
`0x3E2AAAAB` at `0x00FE818C` (5.0 / 30). The default list is therefore
0, 2, 5, 5 per second, equal to the most common retail list. The mounted list
in the captures is 0, 3.6, 9, 9.

### Authored gait speeds

`0x007B95C0` calls the `cibm` loader and then `0x007B4A60` (`0x007B95CB`).
The second loader requests tag `0x63696267` (`cibg`) through the same actor
virtual `+0x198`. A resource holds a 4 byte header and then u8 pairs of slot and
value, parsed at `0x00852310`. Loop `0x007B4C50..0x007B4C7E` stores
`value / 10 / 30` at `H+0x14C+4*slot` (the divisors are the doubles at
`0x00F67848` and `0x00FA7B18`, slot reader `0x008515F0`, value reader
`0x00851620`). No bound is applied to the slot. The list insert compares each
resource name with `cmn` (`0x007B4B5D`), and a later resource overwrites an
earlier one.

When a cut begins, `0x007A4500` (call `0x0065E4C1`) copies table slots 0 to 3 of
`H+0x14C` over the live table and sets the time scale to 1.0. The path mover
reset does the same copy
([speed scalars](remote-actor-chase-gate.md#speed-scalars)). Each sub-step also
writes `C+0x46C` as the multiplier times live speed over base speed for the
applied level. INFERRED: `C+0x46C` scales the gait playback so that feet match
ground speed, but its consumer was not traced.

The values below were read from `cibg` resources in
`client/chara/{pc,mon}/*/act` of build `2012.09.19.0001` on a retail install.
The 624 banks that hold a `cibg` resource all parsed, 585 player-tree and 39
monster-tree. Speeds are in units per second, the value divided by 10. Slot 1 is
walk, 2 run and 3 battle move. Zero pairs pad the resources and are omitted. The
tree name is the directory, and the table does not say which creature or race a
model is.

| Bank | Models | Speeds |
|---|---|---|
| `pc` `cmn/fid/base/0001` | `c001` to `c009`, `c021`, `c022`, `c023` | 1: 2.0, 2: 5.0 |
| `pc` `cmn/fid/base/0001` | `c024`, `c025` | 1: 0.6, 2: 2.5 |
| `pc` `*/bid/base/0000` | `c001` to `c010` | 3: 5.0 |
| `pc` `*/cid/base/0000` and `*/pid/base/0000` | `c001` to `c009` | 3: 5.0 |
| `pc` `*/bid/base/0000` | `c022`, `c023` | 3: 4.0 |
| `pc` `*/bid/base/0000` | `c021` | 1: 2.0, 2: 5.0 |
| `pc` `*/bid/base/0000` | `c024`, `c025` | 1: 0.6, 2: 2.5 |
| `pc` `cmn/fid/base/0010` | `c001`, `c002`, `c008` | 1: 2.0 |
| `pc` `cmn/fid/base/0010` | `c003`, `c004` | 1: 1.2 |
| `pc` `cmn/fid/base/0010` | `c007` | 1: 0.9 |
| `pc` `cmn/fid/base/0010` | `c021` | 1: 0.4 |
| `pc` `cmn/fid/base/0011` | `c007` | 1: 0.7 |
| `pc` `cmn/fid/base/0011` | `c021` | 1: 2.0, 2: 5.0 |
| `pc` `cmn/fid/base` banks `1010` to `2033` that hold the resource | varies by bank | 1: 2.0, 2: 5.0 |
| `pc` `cmn/rid/base/0001` | `c001` to `c004`, `c007` to `c009` | 1: 2.5, 2: 8.0 |
| `pc` `cmn/rid/base/0001` | `c005`, `c006` | 1: 2.5, 2: 10.0 |
| `mon` `cmn/fid/base/0001` | `m030`, `m031`, `m056`, `m901`, `m905`, `m910`, `m911`, `m912`, `m917` | 1: 2.0, 2: 5.0 |
| `mon` `cmn/fid/base/0001` | `m902`, `m903`, `m904` | 1: 2.5, 2: 5.5 |
| `mon` `*/bid/base/0000` | `m030`, `m911` | 1: 2.0, 2: 4.0 |
| `mon` `*/bid/base/0000` | `m031`, `m056`, `m901`, `m905`, `m912` | 1: 2.0, 2: 5.0 |
| `mon` `*/bid/base/0000` | `m902`, `m903`, `m904` | 1: 2.5, 2: 5.5 |
| `mon` `*/bid/base/0000` | `m917` | 3: 5.0 |

Player `c001` to `c009` speeds equal the retail `0x00D0` list (0, 2, 5, 5) that
the captures show for the local player on foot. If `C+0x46C` scales playback as
inferred above, a server that sends another speed changes the playback rate by
the ratio. Whether the feet then match the ground was not shown.

### Which slot is used

The speed is the entry of the applied level. Levels are 0 idle, 1 walk, 2 run
and 3 battle move (see the selection finding). The chase requests level
`H+0x80`, the last nonzero `0x00CF` state, so wire state 1, 2 and 3 select
slots 1, 2 and 3.

## `0x00CF` fan-out

The `0x00CF` case body is at `0x0058CEF7` (row `s2c 0x00CF case body`). The
local actor takes a signal branch (clear `E+0x26D` bit 0, call `0x00586F40`
with `0x4FD`). A remote actor stores the u16 at `T+0x28` to `E+0x210`. Both then
run the following.

| Step | Source in `T` | Function | Commands sent |
|---|---|---|---|
| First vector | floats at `+0x18`, `+0x1C`, `+0x20`, rotation at `+0x24`, state u16 at `+0x28` | `0x0058F240` | `0x36` (state), `0x34` (rotation), `0x35` (16-byte vector with 1.0 in the fourth lane) |
| Second vector | floats at `+0x30`, `+0x34`, `+0x38` | `0x0058F160` | `0x26` (16-byte vector, fourth lane 1.0) |

`0x0058F240` and `0x0058F160` also keep copies in the element
(`E+0x184`, `E+0x214`, `E+0x21C` and `E+0xB0`, `E+0xB8`). Both send only when
their broadcast argument is nonzero, which the `0x00CF` case always passes as 1.

The actor command dispatcher is CharaActor vtable slot 157 (`0x00662D30`, cell
`0x00FC0FA8`). It maps a command through the byte table at `0x00663C08` and
then the arm table at `0x00663AE8`.

| Command | Arm | Effect |
|---|---|---|
| `0x10` | `0x00663844` | speed list, see above |
| `0x26` | `0x00663074` | `0x0065CC60` stores the vector `y` (below) |
| `0x34` | `0x00662E7C` | `0x0065CD10` calls `0x007A46B0` with the rotation |
| `0x35` | `0x00662E9D` | `0x0065CCA0` calls `0x007A76C0`, the target setter |
| `0x36` | `0x00662ECF` | `0x007A4700`, the level setter |

The arms are STATIC. `0x004D7980` builds a scene packet with the command plus
`0x15`, and the scene dispatch `0x007C93C0` subtracts `0x15` and calls slot 157
of the keyed actor (`0x007C95D3..0x007C95F2`), so the arm receives the
unshifted command. The
[weather transition finding](../net/weather-transition-runtime.md) records the
same route.

### Level setter `0x007A4700`

It stores the argument at `H+0x80` only when the argument is nonzero and
`C+0x2B78` bit 0 is clear. A state of 0 therefore never lowers the level. Actor
command `0x46` writes that bit, see the
[chase gate](remote-actor-chase-gate.md#gate-predicates). When it is set, the
level setter, the target setter and the chase are all skipped.

### Target setter `0x007A76C0`

With `C+0x2B78` bit 0 clear it shifts the target history and stores the new
target. `H+0xA0` takes `H+0x90`, `H+0x90` takes `H+0x50`, and `H+0x50` takes
the new vector with 1.0 in the fourth lane. `H+0xB4` takes `H+0xB0` and
`H+0xB0` is zeroed. The history has no reader among the traced code. Every
`0x00CF` therefore replaces the target, including records with state 0. The
chase does not run while an
[action motion](action-motion-movement.md#targets-during-the-hold) is held.

It then measures the flat distance, over x and z only, from `H+0x10` to the new
target. When that distance exceeds the double 30.0, `C+0xE0` is not
`0x7FFFFFFF`, predicate `0x0065A580` is false and `C+0x2B78` bit 0 is clear, it
stores the float 30.0 at `H+0x1E0` (see catch-up below). `0x0065A580` is the
[cut begun byte](remote-actor-chase-gate.md#gate-predicates).

### Second vector

Command `0x26` reaches `0x0065CC60`, which reads only the `y` float of the
vector and calls `0x007A42B0` on `C+0x590`. That stores `y` at offset `+0x588`
and, when flag bit `0x200` of `+0x5B4` is set, also at `+0x58C` and clears the
flag. The only reader found, `+0x58C` through `0x007A42F0`, is the CharaActor
position method at vtable cell `0x00FC0FCC` (slot 166, `0x00660F70`). When its
ground query reports a hit it replaces the actor `y` with the hit `y` plus
`+0x58C`. Without a hit the actor keeps its own `y`. INFERRED: the second
vector `y` is a height above the ground, which the server sends as 0 for
ordinary ground actors. In the captures only airborne monster classes carry a
nonzero `y` among attributed actors (OBSERVED, see
[second vector height](retail-movement-attribution.md#second-vector-height)).
How `+0x588` is smoothed into `+0x58C` is OPEN. The vector `x`, `z` and the element copy at `E+0xB0` have no traced reader.
`xivl-client-structs:manifests/0x00CF_moveactor_pipeline.json` describes the
`0x0058F160` write as an interpolation helper for the current position. The
instructions cited here show a height store for command `0x26` and no reader of
the element copy, so that description is not supported.

## The chase

### Gate

`0x007B6C20(H, dt)` runs once per step. It first calls `0x0065DFD0` on the
actor (row `catch-up early return gate`). When that is true the function copies
the float at `+0x46C` from the object of `0x0065E020` to the actor (when the
object exists and its virtual slot `+0x268` returns 0) and returns, which skips
the catch-up ramp and the chase. The role of `0x0065DFD0` is OPEN. Otherwise,
for the selected actor (`0x0065A500`) it fixes the multiplier `H+0x1E4` at 1.0,
clears the window `H+0x1E0` and takes no ramp. With `H+0x1EC` equal to 0 it calls
`0x007B5510` only when `C+0x1104` equals 4, the actor is not the selected actor
(`0x0065A500`), `C+0x2B78` bit 0 is clear and `0x0065A580` is false (row
`remote mover gate`). Any other `C+0x1104` calls `0x007B4D10`, which does not
chase `H+0x50`.

The dword `C+0x1104` is the state of the path mover. Construction and reset
store 4, and only a cut moves it, so a server-driven actor holds 4 and takes the
chase ([path mover state](remote-actor-chase-gate.md#path-mover-state)).
`0x0065DFD0` is true for a mount carrier with a rider link
([gate predicates](remote-actor-chase-gate.md#gate-predicates)).

### Step

`0x007B5510` keeps a state at `H+0x84`: 3 hold (the constructor value), 0 chase,
1 deceleration playback, 2 release. It forms the vector from `H+0x10` to the
target `H+0x50`. When predicate `0x0065BA90` (bit 3 of `C+0x2AF0`) is set the
`y` component is zeroed, so the distance is flat. The chase is state 0.

The chase continues while the arrival radius `H+0x1DC` is below the distance or
the applied level `H+0xE0` is 0 (row `arrival test`). The step then, in order
(row `chase step`):

1. Stores the unit direction at `H+0xD0` and passes it to `0x007AA690`.
2. When `H+4` bit 3 is clear and the object at `H+0x2D4` grants it, writes
   `H+0x1A0 = H+0x80` (the requested level).
3. Calls `0x007AFD90` to apply the level and the direction.
4. Adds the delta of `0x007A7E50(dt)` to `H+0x10`. The delta is the direction
   times `H+0xF4`, `H+0x1E8` (1.0 after reset), `H+0xF8` and `dt`. The delta is
   also multiplied by the double 0.0 at `0x00F62F70` (row `constant 0.0 double`)
   when the object at `*(C+0x118)+0x78` is nonzero and `0x006245D0` is true, and
   again when `C+0x2B78` bit 0 is set. Under either condition a chasing actor
   moves 0 per step. `0x006245D0` reads the
   [MapLayoutActor](remote-actor-chase-gate.md#gate-predicates).
5. Copies `H+0xF4` to `H+0x74`. When `H+0x80` was 0 it sets `H+0x80 = 1` and
   `H+0x84 = 3`.

There is no clamp to the remaining distance. The last item means a first
record with state 0 moves one step with a requested level of 0 and then uses
level 1.

### Catch-up multiplier

`H+0xF8` takes `H+0x1E4` every step for a non-selected actor (row
`catch-up multiplier ramp`). While the timer `H+0x1E0` is positive it falls by
`dt` and `H+0x1E4` rises by `0.08 * dt` up to 1.2. Once the timer is not
positive `H+0x1E4` falls by `0.08 * dt` down to 1.0. The constants are the
double `0.08` at `0x00FE8180` and the float 1.2 at `0x00FE8188`. A far target
(flat distance above 30.0, see the target setter) therefore starts a window of
30 steps with a speed multiplier that reaches 1.2 after 2.5 steps and returns
to 1.0 after the window. For the selected actor the multiplier is fixed at 1.0.

Three writers open a window on `H+0x1E0` besides the reset, which clears it.

| Writer | Window in delta units | Trigger |
|---|---:|---|
| Target setter `0x007A76C0` | 30 | flat distance to a new target above 30.0 |
| Posture commit `0x007BA850`, store at `0x007BACAA` | 150 (float `0x00FE816C`) | each commit of a selected main state on an actor with `C+0xE0` not `0x7FFFFFFF`, outside a cut, with `C+0x2B78` bit 0 clear |
| `0x007A4550`, called at `0x007C2A77` | 90 (3.0 s times 30, `0x00FA7AD8` and `0x00FA7B18`) | a branch of the [result drain](hit-damage-schedulers.md#result-drain-0x007c21b0) `0x007C21B0` at `C+0xFC0`. Its condition was not traced |

The same commit routine sets the hold state and bit 4 of `H+4` for some states,
see [hold](#deceleration).

### Arrival radius

Reset stores 0.0 at `H+0x1DC` (row `helper reset clears arrival radius`).
The computed-radius setter `0x007A45A0` has five direct callers, including
field callback `0x008BF790`. At this call site a radius write requires a
nonzero low byte of the seventh [callback argument](locomotion-selection.md#motion-callback-inputs)
at `0x008BF84B` and a hit from the name lookup `0x007B1F00` at
`0x008BF868..0x008BF86F`. A failed guard leaves the radius untouched at
this call site. A hit supplies a 0x28-byte value `V`.

On a hit, the callback uses the value of `H+0x80` as index `j` into
`H+0x10C+4*j`. The index must be valid. It reads `n` as signed byte
`V+0x20` at `0x008BF897`. A negative `n` stores zero. Otherwise it sums
`0x007A4DB0(table[j], 0, n, i, ease)` over integer `i` from 0 through `n`
inclusive. The call at `0x008BF927` reaches the setter's store at
`0x007A45A6` (row `arrival radius sum`). The ease input is the unsigned
32-bit value of the sign-extended byte at `V+0x21`, divided by 10.0 and
narrowed to f32.
At `0x008BF8A6..0x008BF8D3`, the signed integer conversion is followed
by an addition of f32 4294967296.0 from `0x00F54A54` for a negative
operand. Both arms divide by f64 10.0 from `0x00F67848`.
`0x007A4DB0(a, b, n, i, ease)` uses `a + (i / n) * (b - a)` when
`ease` is zero and the curve through `0x009DB280` otherwise. For positive
`n` and zero ease the linear sum is `speed * (n + 1) / 2`, subject to
floating-point rounding. STATIC.

#### Cibm metadata

Constructor `0x007B82B0` initializes the map at `H+0x228` empty through
`0x007C8E70` at `0x007B8312`. It separately clears the two 0x28-byte
values at `H+0x234` and `H+0x25C` at `0x007B836A..0x007B83B6`.

Initializer case 4 at `0x006BE4EF` reaches `0x00660570` at
`0x006BE514` on a successful CDevActor-to-CharaActor cast. It passes
`H` at `0x00660583` to the call chain `0x007B95C0 -> 0x007B8460`.
The loader requests tag `0x6369626D` (`cibm`) through current actor
virtual `+0x198` at `0x007B84D7`. CharaActor cell `0x00FC0ECC`
selects `0x007CF490`, whose nonnull `C+8` arm forwards the query at
`0x007CF544`. The loader puts resources whose name starts with
`template` at the head of its list and the other resources at the
tail (`0x007B856B..0x007B85F6`). Each visited resource constructs a
temporary at `0x007B8646` through `0x00852370`. Its table
`0x01040A1C` has COL `0x0116E738`, offset zero, and descriptor
`0x012D11E8` naming `.?AVCibm@Cib@Chara@Actor@Scene@Application@@`.

For a valid retained resource `R`, preparation `0x008516E0` obtains
payload base `B` through `R+0x40` virtual `+4` at `0x008516F6`.
It sets the count at `0x0085171C` when the u32 length
`(u32(R+0x34) & 0x7FFFFFFF) - 4` is divisible by 0x2E. A missing
resource or rejected length leaves the fresh count zero. The preparation
pass replaces spaces with NUL in both 16-byte names unless `B+3` mask
`0x80` is already set. It then sets the mask (`0x0085171F..0x00851758`).

The signed count must exceed zero at `0x007B865D`. With valid storage and
strings, decoder `0x00851770` selects row `B+4+i*0x2E` at
`0x008517C1..0x008517C4`. It copies row names at `+0x00` and `+0x18`
to `V+0x00` and `V+0x10`, and preserves row bytes `+0x10` and
`+0x11` at `V+0x20` and `V+0x21` (`0x008518C4`, `0x008518D1`).
The loop calls writer `0x007B75A0` at `0x007B8672`. The writer supplies
the first name as key to `0x007C8A80`, which finds or inserts the map
node and returns its `+0x28` value address. The writer copies the 0x28
bytes of `V` there (`0x007B761A..0x007B764B`). A later row with the same
key replaces the value. Reader `0x007B1F00` copies that value and returns
one on a hit (`0x007B1FD7..0x007B2008`). A miss returns zero without a copy
(`0x007B200C`). The separate current-clip fallback is outside this reader
and supplies no value to the radius call. STATIC.

The field callback requests state 13 for level 1 and the default arm
(`0x008BF83C`), and state 22 for levels 2 and 3 (`0x008BF822`).
The [state table](locomotion-selection.md#motion-state-tables) supplies
`cbnm_01f_stp_ls` and `cbnm_02f_stp_ls`, respectively. Before lookup,
`0x008AA100` calls `0x007B1960` on `C+0x590` at `0x008AA54D`.
It copies the first alias hit from helper maps `+0x320` then `+0x32C`,
or the original name after two misses. The
[calls that fill the maps](status-pose-and-face.md#idle-replacement) pass only the
idle names as keys, so neither stop name is replaced. The level 0 arm leaves this
lookup buffer empty. Actual Cibm resource selection and stop-row values remain
OPEN. The [MTB clip lengths](locomotion-bank-census.md)
describe a separate input.

### Deceleration

When the distance is within the radius and the level is nonzero, the step
requests level 0 and builds a path of points that ends exactly on `H+0x50`
(state 1). Two cases follow, selected by the live speed.

- Live speed `H+0xF4` below half of `table[H+0x80]` (the double 0.5 at
  `0x00F59898`): the point count is `int(distance * 15.0)`, raised to 15 when
  smaller.
- Otherwise: the point count is the integer from `H+0x100 + 0.5`, converted with
  `cvttsd2si` at `0x007B5C54`. Outside a ramp `H+0x100` is -1.0, so the count
  is 0 and the path holds only the target.

Playback (state 1) advances an index by `dt` per step with linear interpolation
between points and, at the end, writes the last point and enters state 2. INFERRED
from the count of 0: with no ramp running at arrival the actor reaches the
target on the next playback step instead of easing in. State 2 and then state 3
(hold) follow. Hold first sets `y` to the target `y` when `0x007A47A0` accepts
the difference. With `H+4` bit 4 clear it then calls `0x007B0740`, which
re-enters the chase (`H+0x84 = 0`) when the actor is farther than the double
0.1 from the target (row `hold re-engage`). With the bit set it skips that call
and instead moves the actor toward the target by a fraction `0.1 * dt` of the
offset, no more than 1/15 per step. The glide changes no gait level and starts
no walk or run motion.

The bit is set and cleared by the posture commit `0x007BA850` for actors other
than the local player (`0x007BAC0F..0x007BAC4A`). It reads the selected main
state byte `S+0x5A8` through the byte table at `0x007BAD78`. States 0, 2, `0x0B`,
`0x0F` and `0x5C` clear the bit. Every other state, including 1, 3 and values
above `0x5C`, sets it and stores mover state 3 (hold). So a corpse or another
non-walking state takes a new `0x00CF` target as a slide without a gait, and a
standing or battle actor walks to it. STATIC.

State `0x0B`, the seated state, is different. `0x007B0740` returns before its
distance test when the committed or selected state is `0x0B` (`0x007B0772` to
`0x007B0786`), so a holding actor in that state neither walks nor slides to a new
target. STATIC. The same routine returns early while the committed and desired
states differ or the posture phase is 1 to `0x0D`.

### Level change ramp

`0x007AFD90` handles a change of the requested level. It starts a ramp of the
live speed scalar from the previous value `H+0xF0` to the new entry `H+0xEC` over
`H+0x100` steps with easing `H+0x104`, advanced by `0x007A7BD0` (row `speed ramp
tick`). In the branch taken when the clip metadata gives no ramp the length is
the float 30.0 at `0x00F932E4` and the easing is 0.5. Other branches use 10.0,
half the signed byte at `H+0x254`, or -1.0 for no ramp, which is the reset
value. The condition that
chooses a branch reads clip metadata bytes at `H+0x254` to `H+0x256` and
is on the [chase gate page](remote-actor-chase-gate.md#stop-profile), with the
curve `0x009DB280`.

## Timestep unit

The chase moves a distance of `H+0xF4 * dt` per call and the slot-142 update
splits its timestep into calls of at most 1.0. The wire value divided by 30
makes `H+0xF4` a distance per unit of timestep. INFERRED: one unit is one thirtieth
of a second, because the local player's `0x00CA` reports average 4.92 distance
units per second against the on-foot run entry 5.0
(`xivl-captures:studies/c2s-00ca-position-report`). The source of the timestep
argument (the frame clock) was not traced. A
[runtime check](position-report-cadence.md#runtime-check) on a recompiled
client measured 4.99 to 5.02 units per second running and 1.99 walking, the
latter from one sample (runtime-confirmed, recomp build).

## Client implementation notes

A client may implement as STATIC or OBSERVED:

- Parse `0x00D0` with the count byte at record offset 144 and, for each record,
  the float at `16+8i` and the u16 slot at `20+8i`. Store `float / 30` per step
  at the slot, with at most 16 records applied. Slots 0 to 3 are the observed
  range.
- Start from the default list 0, 1/15, 1/6, 1/6 per step before any `0x00D0`.
  The per-second reading 0, 2, 5, 5 is INFERRED from the timestep unit.
- On `0x00CF`, keep the last nonzero state `s` as the gait level, which is also
  the speed slot. Replace the target with the first vector every record, even for
  state 0. Apply the rotation float at offset 36.
- Chase: each step move the actor along the unit vector to the target (flat
  when the actor is ground-locked) by `table[s] * multiplier * dt` without
  clamping. Request level `s` for the pose layer while chasing and level 0 on
  arrival.
- Catch-up: when a new target is more than 30.0 flat units from the current
  position, run a 30-step window with the speed multiplier rising from 1.0 to
  1.2 by 0.08 per step and falling back by the same rate afterward.
- Read only the `y` of the second vector, as a height added above the ground
  height. Do not use it as a position. Its `x` and `z` are 0 in every capture.
- The count byte may be 1, 3 or 4. Slots not listed keep their previous value.

Keep as AUTHORED or CALIBRATION:

- The wall-clock length of a step (CALIBRATION; 1/30 s is INFERRED only) and
  the frame clock that supplies `dt`.
- The numeric arrival radius is CALIBRATION until the selected Cibm stop rows
  are known. The reset value is 0.0.
- The stop profile. The common retail case INFERRED to land on the target on the
  next playback step. An eased stop is AUTHORED.
- Level change ramps (30 steps, 10 steps, easing 0.5) are INFERRED branch
  constants. Use them as CALIBRATION until the condition that selects them is
  settled.
- The [gate predicates](remote-actor-chase-gate.md#gate-predicates) that stop
  the chase (`0x0065DFD0` skips it, `0x006245D0` or `C+0x2B78` bit 0 zeroes the
  step), and the [hold bit](#deceleration) `H+4` bit 4 that replaces walking
  with a slide in non-walking main states.
- Movement lock timers, see the
  [status movement flags](status-movement-flags.md#lock-timers).

## Open

- The tick base of the frame clock, which the
  [delta unit](chara-turn-chase.md#delta-unit) infers.
- The installed Cibm resource selection. The
  [timing page](locomotion-timing-and-turn-rate.md#installed-player-rows) holds
  the player stop rows.
- The consumer of `C+0x46C`.
- The condition on the `0x007A4550` call in `0x007C21B0`.
- The smoothing from `+0x588` to `+0x58C` and the reader of the `E+0xB0` copy.
- No live retail session was observed.

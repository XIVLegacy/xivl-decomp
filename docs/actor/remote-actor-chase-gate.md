# Remote actor chase gate

The [auto-move page](remote-actor-auto-move.md) owns the s2c `0x00CF` and
`0x00D0` records, the chase step, the arrival test and the catch-up multiplier.
This page records which actors reach that chase, what moves them otherwise, how
the chase turns, and the shape of the stop.

`C` is the CharaActor, `H = C+0xBF0` the movement helper, `P = C+0x1070` the
path mover and `M = u32(C+0x118)` the RaptureActorContainer. A delta unit is the
unit of the slot-142 timestep, see the
[turn chase page](chara-turn-chase.md#delta-unit).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| `C+0x1104` is the state dword `P+0x94` of the path mover, and construction and reset store 4 | STATIC | [Path mover state](#path-mover-state) |
| The path mover leaves 4 only through the RaptureAutoMoveClip of a cut, so a server-driven actor outside a cut holds 4 | STATIC for the traced stores and callers, INFERRED for "only": stores through other base registers were not swept | [Path mover state](#path-mover-state) |
| The gate tests no actor class. Every CharaActor other than `u32(M+0xD0)` that passes the tests below chases | STATIC | [Who chases](#who-chases) |
| `0x0065DFD0` is true for a mount carrier with a rider link, which takes no chase | STATIC | [Gate predicates](#gate-predicates) |
| `0x0065A580` is the cut begun byte of the CutManagerActor | STATIC | [Gate predicates](#gate-predicates) |
| `0x006245D0` reads the MapLayoutActor. Two routines that write those fields are called from the range `0x00612D00` to `0x00613A99` | STATIC. That a cut drives it is INFERRED from the neighbouring cut code | [Gate predicates](#gate-predicates) |
| The constructor clears `C+0x2B78` bit 0 and actor command `0x46` writes it. s2c `0x00D6` and `0x00D7` send that command with 0, three other element sites send it with 1 | STATIC for the arm and the sites. INFERRED that the sends reach the arm with the same command number | [Gate predicates](#gate-predicates) |
| No distance snaps the chase in the traced bodies. A hold corrects height alone when it differs by more than 4.0 | STATIC for the named routines, NOT FOUND for a horizontal snap | [Snap and other movers](#snap-and-other-movers) |
| A moving actor turns toward its movement heading at 10 degrees per delta unit times the multiplier, or by a timed turn from a start state | STATIC for the walk and run handlers, UNPROVED for battle handlers | [Turning while chasing](#turning-while-chasing) |
| `0x009DB280` is the CRT power function, so the eased fraction is `pow(i / n, ease)` | STATIC | [Stop profile](#stop-profile) |
| The stop plays a path of `n` points at one point per delta unit, ending on the target. A default stop ramp gives `n = 30` | STATIC. Which clip metadata a retail actor holds is UNPROVED | [Stop profile](#stop-profile) |
| Displacement is linear in the timestep, so chase speed does not depend on frame rate. Wire value `v` is `v * 29.97003 / 30` units per second | STATIC for linearity, INFERRED for seconds | [Time step](#time-step) |

STATIC means read from instructions or data in `ffxivgame.exe` (retail 1.23b,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`, VA). The instruments were Capstone x86-32 disassembly
of the file bytes and zword instruction search. INFERRED names the link that is
not proved. UNPROVED means no evidence settles it. NOT FOUND means the named
bodies hold no such behavior.

## Path mover state

The CharaActor constructor builds the component at `C+0x1070` with
`0x007A98E0` (call at `0x0065F33D`). Its reset `0x007A5BE0`, called at
`0x007A9930`, executes `mov dword ptr [esi+0x94], 4`. `0x1070 + 0x94` is
`0x1104`, so these stores carry no `0x1104` displacement. A search for that
displacement finds only the store of 3.

| Value | Store | Meaning read from the code |
| ---: | --- | --- |
| 4 | `0x007A5B16`, `0x007A5BE6`, `0x007A5D1D`, `0x007A5DEE` | idle |
| 0 | `0x007AF362`, end of the path start `0x007AE8B0` | path built |
| 1 | `0x007A2E9E`, called from `0x007B4E5B` | following |
| 2 | `0x007A5EFA` in `0x007A5E70`, after a time test, when the distance to the end is within the radius `P+0x88` | arrived |
| 3 | `0x007B534C` in `0x007B4D10` | playing its stop path |

`0x007B4D10` dispatches on the value through the table at `0x007B54F4`
(`0x007B4DD8`, `0x007B4E77`, `0x007B4F09`, `0x007B536D`). When its stop path is
used up it resets the mover to 4 (`0x007B539E`). When byte `C+0x1108` is set it
resets the mover and copies the vector at `C+0x10B0` into the position
(`0x007B4D40` to `0x007B4D4E`). `0x007A5E70` sets that byte once its elapsed
time reaches `P+0x90`.

The path start `0x007AE8B0` has one caller, `0x0065EAF0` (call `0x0065EB14`),
which skips an actor whose virtual `+0x268` returns nonzero. `0x0065EAF0` has
one caller, `0x008122CA`, in a method at `0x00811C80` of the vtable
`0x00FF851C`, RTTI `.?AVRaptureAutoMoveClip@Clip@Cut@Scene@Application@@`. The
same class cancels through `0x0065EB20` (`0x00811999`, `0x00811BCA`) and polls
`0x0065EB60`, which returns `P+0x94 != 4` (`0x00811C0D`). The path speed is the
command float divided by 30.0 (`0x007AE905`).

## Who chases

Slot 142 of CharaActor (`0x006679C0`, the only data reference is vtable cell
`0x00FC0F6C`) runs `0x007A5E70` and then `0x007B6C20` for each sub-step. It
returns early when virtual `+0x268` is nonzero, or when `C+0xE0` is
`0x7FFFFFFF` and virtual `+0x270` returns zero (`0x00667A5F` to `0x00667A81`).
It skips the sub-step loop when `u32(C+0x103C)` is not -1 (`0x00667F9A`).

`0x007B6C20` then selects in this order:

| Test | Result |
|---|---|
| `C+0x2B98 != 0` | Copies the rider's `+0x46C` when the reciprocal link and rider virtual `+0x268` allow, then jumps to the tail `0x007B7180`. No chase |
| `C == u32(M+0xD0)` with float `H+0x34` above 0 | Lowers `H+0x34` and returns |
| `u32(H+0x1EC) != 0` | Skips chase and path mover (`0x007B6EAF`) and runs the forced move at `0x007B6F20` |
| `C+0x1104 != 4` | Path mover `0x007B4D10` |
| `C == u32(M+0xD0)` | Adds the input displacement of `0x007A7E50` when `C+0xB7D` bit 2 is clear (`0x007B6EF9`). No chase |
| `C+0x2B78` bit 0 set, or cut begun | Neither mover runs, so this chain leaves the position in place |
| otherwise | Chase `0x007B5510` |

A chase restarts from the release or hold state: `0x007B0740` sets the chase
state `H+0x84` to 0 when the position is more than 0.1 from the target. This
state is not the path mover state. Its posture guards are on the
[turn chase page](chara-turn-chase.md#idle-facing-correction).

## Gate predicates

`0x0065DFD0` returns `u32(C+0x2B98) != 0`. That is the back link of a
[mount carrier](goobbue-mount-resolver.md#resolved-carrier-association) to its
rider. The rider keeps `+0x2B94` and remains subject to the ordinary gate.

`0x0065A580` takes `u32(M+0x68)`, the
[cached CutManagerActor](chara-scheduler-release.md), and returns its byte
`+0x180` through `0x0060F5E0`, or 0 for a null object.

`0x006245D0` acts on `u32(M+0x78)`. `M+0x78` is filled by actor type `0x13`
(dispatcher `0x007A02D0`), whose factory `0x0079FBE0` builds a
`MapLayoutActor`. The predicate needs nonzero `+0x168` and `+0x170`, looks up
the id `+0x170`, and returns true when the dword at `+0x7C` of the returned
pointer minus 4 is from 1 to 5. The field setter
`0x00629650`, which can store `+0x168` (`0x0062972D`), is called at
`0x00612D49`, `0x00612E54`, `0x00612EC9` and `0x00613A83`. `0x00629760`, which
zeroes both fields on one path with a nonzero argument (`0x00629795`,
`0x006297A5`), is called at `0x00612D55`, `0x00612E5F`, `0x00612ED4` and
`0x00613A93`. Other stores to the two fields exist and were not traced. What the
value selects is UNPROVED.

The CharaActor constructor clears `C+0x2B78` bit 0 (`0x0065F7BE`). Command
`0x46` (arm `0x00663A09`) copies bit 0 of its payload byte into it. The element
senders go through `0x004D7980`, whose link to the dispatcher command number is
[INFERRED](remote-actor-auto-move.md#0x00cf-fan-out). The s2c `0x00D6` and `0x00D7` case (`0x0058D0C6`) sends it with 0 at
`0x0058D131`. The senders `0x006A775E`, `0x006A8D65` and `0x006ACF24` pass 1.
The classes and triggers of those three were not identified.

## Speed scalars

Each non-carrier sub-step also writes `C+0x46C` as the multiplier `H+0xF8` times
`table[level] / base[level]`, where `table` is `H+0x10C`, `base` is `H+0x14C`,
`level` is `H+0xE0` and the ratio is 1.0 when the base entry is not above 0
(`0x007B6D49` to `0x007B6E2D`). The base table holds the model's
[authored gait speeds](remote-actor-auto-move.md#authored-gait-speeds). The
consumer of `C+0x46C` was not traced. The
path mover reset copies base slots 0 to 3 back over the live table while a cut
is begun (`0x007A5C6C` to `0x007A5CA6`).

## Snap and other movers

The traced bodies of `0x007A76C0` (target setter), `0x007B5510`, `0x007B0740`
and `0x007B6C20` hold no far-distance placement. A flat distance above 30.0 only
opens the [catch-up window](remote-actor-auto-move.md#catch-up-multiplier).
Other records that place an actor were not traced here.

In the hold state, `0x007A47A0` accepts when no cut is begun,
`C+0xDC & 0xE0000000` is zero, the actor is ground-locked and the absolute
height difference is above 4.0 (`0x00FC3328`). The mover then takes the target
height (`0x007B628B`).

`H+0x1EC` selects a forced move. Actor command arm `0x00663256` installs mode 5
through `0x007AA890`. Mode 5 adds `H+0x1F0 * step` to the position while the
time `H+0x210` lasts, then writes the end vector `H+0x200` and clears the mode.
Other nonzero modes approach that vector by a per-call rule that was not
reduced.

## Turning while chasing

The chase calls `0x007AFD90`, which derives a heading from the movement
direction and passes it to the motion callback. In the walk handler
`0x008B3600` (dispatch `0x008B45AA`) and the run handler `0x008B46D0` (dispatch
`0x008B5680`), the motion state selects:

- Loop states 12 and 21 pass the heading to `0x007A7880`, which stores the
  target `H+0x1B4` unless turn state `H+0x1B8` is 1.
- Start states 6 to 11 and 15 to 20 call `0x007AA7D0` when the turn state is 0,
  which starts a timed turn through `0x007A4CD0`, and `0x007A7880` when it is 2.

The controller turn `0x007AAEE0` handles both. A timed turn is linear over its
[duration](chara-turn-chase.md#duration-bits), and its clock advances by
`H+0xF8 * step`. The [turn chase page](chara-turn-chase.md#chase) records the
posture bytes that skip the controller turn. Otherwise, while the applied
level is nonzero, it turns the shorter way by
`trunc(H+0xF8 * 10.0 * step * 2^24 / 360)` angle units and snaps within one such
step (`0x007AB02E` to `0x007AB0DB`). At multiplier 1.0 and 29.97003 units per
second that is about 299.7 degrees per second (INFERRED, time base below).

## Stop profile

The arrival step requests level 0 and calls `0x007AFD90` before it reads the
ramp, so `H+0x100` is the ramp that the stop itself starts.

| `0x007AFD90` condition on the level change | `H+0x100` | ease `H+0x104` |
|---|---:|---:|
| `H+4` bit `0x40` set, or a posture state byte test holds (`0x007B0183` to `0x007B01AE`), or clip bytes `H+0x254` and `H+0x255` are positive with `H+0x1A8 >= 0` | -1.0 (no ramp) | 0 |
| Both bytes positive with `H+0x1A8 < 0` | `H+0x254 * 0.5` | `H+0x255 / 10` |
| Otherwise | 30.0 | 0.5 |

Further flags inside the last two rows replace the length with 10.0 and ease
1.0, or remove the ramp (`0x007B02E6` to `0x007B041C`). `0x007B1D40` fills the
four bytes at `H+0x254` from motion metadata, with a fallback of 10, 1, 0, 0.

The ease function `f(i, n, e)` is `i / n` when `e` is 0 and `pow(i / n, e)`
otherwise. Let `D` be the remaining distance and `v` the live speed `H+0xF4`.

- When `v >= table[H+0x80] / 2`, `n = trunc(H+0x100 + 0.5)`. Point `i` adds
  `k * v * (1 - f(i, n, e))` along the direction `H+0xD0`, for `i` from 0 to
  `n - 1`. `k` scales the sum of those terms to `D`, or is 1.0 for a zero sum
  (`0x007B5C3D` to `0x007B5EDD`).
- When `v` is lower, `n = max(trunc(15 * D), 15)`. The first
  `L = max(3, min(n / 5, 5))` points add `v + (table / 2 - v) * i / L`, for `i`
  from 0 (the indirect call through `0x012C4CF4` holds `0x007A55C0`, which
  returns `i / L`). The rest
  decay the last of those values by `1 - f(j, n - L, e)`, scaled to the distance
  left (`0x007B5677` to `0x007B5C2E`).

Both end with point `n` equal to the target `H+0x50`. Playback advances the
index by the sub-step and interpolates between points, so the stop lasts `n`
delta units. With `n = 0` the path is the target alone.

The radius that triggers arrival is set as on the
[auto-move page](remote-actor-auto-move.md#arrival-radius). The step has no
clamp. INFERRED: with the reset radius 0, arrival needs a zero distance, so a
client that reuses this rule needs a nonzero radius or a clamp.

## Time step

Slot 142 splits its delta into sub-steps of `min(remaining, 1.0)`
(`0x00667FE0` to `0x00668044`). The chase displacement is
`direction * H+0xF4 * H+0xF8 * H+0x1E8 * step`, the catch-up ramp and timer are
linear in the step, and the path and stop indexes advance by the step. Total
movement over a span therefore does not depend on how it is divided, apart from
tests evaluated once per sub-step (arrival overshoot is at most one sub-step).
The hold-state approach under `H+4` bit 4 uses a fraction `0.1 * step` per call
and is not exactly division-independent.

The [delta unit](chara-turn-chase.md#delta-unit) is 1/29.97003 s if the scene
clock counts 300000 ticks per second (INFERRED there). The stored speed is the
wire value divided by 30.0, so `v` moves about `0.999 * v` units per second and
a 30-unit stop lasts about 1.001 s.

## Open

- The meaning of the `MapLayoutActor` value behind `0x006245D0`.
- What calls the three senders of command `0x46` with 1.
- The object whose handle `C+0x103C` suppresses the sub-step loop.
- Which `H+0x254` metadata and `H+0x1A8` value a retail actor holds at a stop.
- The turn requests of the battle motion handlers.
- No live retail session was observed.

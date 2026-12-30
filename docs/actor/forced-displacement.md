# Forced displacement

A combat result can move an actor on the client. The effect id of a result row
selects a knockback, side step or draw-in, and every client that plays the
result computes the destination itself. No position packet is needed for the
move to happen.

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, table cells and constants were
read with Capstone 5.0.7 from the file bytes.

`C` is the CharaActor, `H = C+0xBF0` its movement helper and `E` the effect id
of a result row. A delta unit is the unit of the
[slot-142 timestep](chara-turn-chase.md#delta-unit).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The result decoder `0x007BFBD0` starts a forced move on a target actor from bits of the row effect id | STATIC | [Result rows](#result-rows-that-move-the-target) |
| Retail captures hold result rows with effect ids that select a move | STATIC for the decode, observed rows from `xivl-captures` | [Retail rows](#retail-rows) |
| The move runs in the movement helper and replaces input, chase and path movement while it lasts | STATIC | [Forced move](#forced-move) |
| The local player sends no periodic position report while it lasts | STATIC | [Forced move](#forced-move) |
| A remote actor keeps its old `0x00CF` target and can walk back to it afterwards | INFERRED | [Remote actors](#remote-actors) |
| Action schedulers lock movement with two move stop clips | STATIC | [Movement lock](#movement-lock) |
| No action or effect scheduler under `client/vfx` or `client/chara` holds a clip that travels along a path | STATIC for the parsed install files | [Scheduler clips](#scheduler-clips) |
| A `cbbr_*` motion with a `root` section moves the logical position of the actor that plays its `cbbm_*` partner | STATIC, live movement not observed | [Root motion](#root-motion) |

## Forced move

`0x007AA890(H, actor, vector, mode, duration)` is the one setter found for a
nonzero mode in `H+0x1EC`. A scan of stores with displacement `0x1EC` in
`0x007A0000..0x007C8000` and `0xDDC` in `.text` found no other. It releases the handle at `C+0x103C` when one is held, stores
the mode, stores the current actor position (virtual `+0x88`) at `H+0x1F0` with
1.0 in the fourth lane and fills the destination `H+0x200` (jump table
`0x007AAB18`).

| Mode | Destination | Locator |
|---:|---|---|
| 1 | start plus `vector` | `0x007AA950` |
| 2 | start plus `vector` turned by -pi/2 about the vertical axis | `0x007AA97E` |
| 3 | start plus `vector` turned by +pi/2 | `0x007AA9CB` |
| 4 | the position of `actor` plus `r` times the horizontal unit direction from `actor` to the mover | `0x007AAA17` |
| 5 | start plus `vector`, and a velocity of `(destination - start) / duration` in `H+0x1F0` | `0x007AAAA6` |

In mode 4 `r` is the body radius that `0x0065C590` returns for `actor`: the
second component of its scale times the radius byte of the
[collision page](local-actor-collision-and-fall.md), or 0 when the record has
none. The angles of modes 2 and 3 are the float 2 pi at `0x012C4D20` times the
binary64 0.25 at `0x00FC1060`, through the rotation matrix of `0x0060D290`.

The movement update `0x007B6C20` tests `H+0x1EC` at `0x007B6EA8`. A nonzero
value skips the path mover, the chase and the local input displacement and runs
the forced move at `0x007B6F20`. The two earlier exits of the
[chase gate](remote-actor-chase-gate.md#who-chases) still apply: a mount
carrier, and the selected actor while `H+0x34` is above 0.

Modes 1 to 4, for a step `dt`:

1. A guide point at `H+0x1F0` moves by `0.1 * dt` of its distance to the
   destination (`0x007B6F99..0x007B6FDA`).
2. When the guide point is within 0.01 of the destination the mode is cleared
   (`0x007B7027..0x007B7030`). The rest of this step still runs.
3. The actor position `H+0x10` moves by `0.5 * dt` of its offset to the guide
   point, capped at `dt / 3` units (`0x007B703A..0x007B714A`).

Mode 5 lowers the timer `H+0x210` by `dt` and adds `H+0x1F0 * dt` to `H+0x10`.
When the timer reaches 0 it writes the destination and clears the mode
(`0x007B6F33..0x007B6F7D`).

The new position then goes to `0x007A77B0` (`0x007B717B`), with argument 1 for
the selected actor and 2 for any other. That is the entry of
[ground placement](ground-placement-acceptance.md) and, for the selected actor,
the [collision sweep](local-actor-collision-and-fall.md). A wall can therefore
shorten the move of the local player (INFERRED).

DERIVED for `dt = 1`: modes 1 to 4 over distances of 1 to 10 units clear after
44 to 66 delta units and leave the actor about 0.01 short. The actor moves at no
more than 1/3 unit per delta unit, about 10 units per second. Sub-steps of 0.5
to 0.125 delta units lengthen the same distances to at most about 69 delta
units. The draw-in distance is the separation from the source less the body
radius and is not limited by the move table, so a long draw-in lasts longer.

While `H+0x1EC` is nonzero, `0x007AA710` suppresses the local
[position report](position-report-cadence.md#actor-gates) (`0x007AA76D`). The
helper resets `0x007A7570` and `0x007AB250` clear modes other than 5.

## Result rows that move the target

The [damage drain](hit-damage-schedulers.md#result-drain-0x007c21b0) passes a
queued copy of the [result record](../net/combat-result-element.md#staging) to
`0x007BFBD0`, its only caller being `0x007C23C6`. The staged record sits at copy
`+0x68`, so the source actor id is at copy `+0x74` and row `i` has its target at
`+0xA0 + 0x14*i` and its effect id at `+0xA8 + 0x14*i`.

The receiver is the target, and one whose virtual `+0x268` is nonzero is
skipped. The routine needs the source actor to exist
(`0x007BFC2D..0x007BFC38`) and takes one row whose target is the receiver. When the signed byte at copy
`+0x0C` is negative, the constructor value, that is the first such row. A
nonnegative byte selects through the list at copy `+0x2C` and a row ordinal
match (`0x007BFC48..0x007BFCB4`), and its writer was not traced. The kind is `(E >> 27) & 0xF`. Kinds 1 and 2 read a code `(E >> 9) & 0x3F`
through the table `0x007C0DA4`. Kind 6 reads `(E >> 8) & 0x3F` through the byte
table `0x007C0D90` and the table `0x007C0D64`.

| Code, kinds 1 and 2 | Code, kind 6 | Mode | Distance in units | Kind 1 or 2 arm |
|---:|---:|---:|---:|---|
| 11 | 10 | 1, away from the source | 1.0 | `0x007C0620` |
| 12 | 11 | 1 | 3.0 | `0x007C06C3` |
| 13 | 12 | 1 | 5.0 | `0x007C076A` |
| 14 | 13 | 1 | 7.0 | `0x007C0814` |
| 15 | 14 | 1 | 10.0 | `0x007C08BE` |
| 16 | 15 | 3 | 2.0 | `0x007C0968` |
| 17 | 16 | 3 | 5.0 | `0x007C09FB` |
| 18 | 17 | 2 | 2.0 | `0x007C0A8E` |
| 19 | 18 | 2 | 5.0 | `0x007C0B21` |
| 20 | none | 4, draw-in to the source | the source body radius | `0x007C0BB4` |

For modes 1 to 3 the vector is the unit direction from the source position to
the receiver position, times the distance. The direction keeps its vertical
component, so the flat distance is shorter when the two actors stand at
different heights. Coincident positions give a zero vector (INFERRED from the
normalizer).

Every move arm also requires bit 0 of copy byte `+0x08`. The record constructor
`0x0080C550` sets it. The multi pass builder of the
[auto attack schedulers](attack-scheduler-selection.md) sets it on the last pass
only, so a multi hit attack moves once.

The kind 6 arms with a move play `cbbm_dmgm_f`, `cbbm_dmgm_r` for mode 3 or
`cbbm_dmgm_l` for mode 2, or the `cbnm` form. Kinds 1 and 2 use the
[damage motion names](effect-caster-and-damage-side.md#damage-motion-names-0x007bbdd0).
The move does not depend on whether a motion resolves, on the numeric value of
the row or on the [status flags](status-movement-flags.md).

The drain starts from the enter of an
[action select damage clip](hit-damage-schedulers.md#raptureactionselectdamagemccclip-enter)
or from the auto attack path. INFERRED: a result whose scheduler never reaches
either route does not move its target.

### Retail rows

`xivl-captures:studies/battle-result-backfit/derived/battle-result-rows.csv` at
commit `d7e2374521e07cf549f002033ba8c4b37ce12c13` holds these rows with a move
code. All are `0x0139`. The names are from
`xivl-client-data:derived/command_battle_params.csv`.

| `row_index` | Command | Effect id | Decode |
|---|---|---|---|
| 20 | 23079 Hoofkick | `0x08001E0C` | kind 1, code 15, 10 units away |
| 342 | 23167 Head Butt | `0x0800184C` | kind 1, code 12, 3 units away |
| 364, 371, 436, 464, 477 | 23091 Head Butt | `0x08001E4C` | kind 1, code 15, 10 units away |

The `command_notes` cells of the
[battle command workbook](https://github.com/XIVLegacy/xivl-captures/blob/d7e2374521e07cf549f002033ba8c4b37ce12c13/studies/historical-battlecommand-workbook/derived/commands.json)
mention knockback for 23079 and 23091. Positions reported after these rows were
not examined.

## Other forced move senders

A scan of direct calls and jumps found these callers of `0x007AA890` besides
the result arms.

| Actor command | Arm | Move | Sender found |
|---|---|---|---|
| `0x37` | `0x00662EF1`, through `0x0065CD40` | Mode 5 to the payload point over 20 delta units | `0x0058B095`, the push back of a [reserved push condition name](../event/push-condition-containment.md#reserved-name-prefixes) |
| `0x28` | `0x00663256`, only when payload dword `+0` is 0 | Mode 5, duration from payload `+4`, vectors at `+0x10` and `+0x20` | `0x006B3BF4`, inside the lobby code range (INFERRED to serve no field actor) |

The first row settles the relocation that the push condition page infers. It is
a client decision made from the shape the server registered. The other command
`0x28` posts from `0x0059D68D` to `0x0059DD3A`, reached from s2c `0x00D9` among
others, set bit 0 of payload dword `+0`, so the arm ignores them. Posts of
command `0x28` in `0x0055CA00..0x0055CD20` were not traced to a receiver.

## Remote actors

The forced move does not change the move target `H+0x50`. The chase is skipped
while the mode is set and resumes afterwards. A holding actor re-enters the
chase when it is more than 0.1 from its target
([idle facing correction](chara-turn-chase.md#idle-facing-correction) and
[auto-move](remote-actor-auto-move.md)). INFERRED: unless the server sends a new
`0x00CF` target near the destination, a knocked back monster or player walks or
slides back to where it was.

Each client computes the destination from the positions it holds for the source
and the target, so two clients can disagree until the next position update.

## Movement lock

Three things on this page or its neighbors stop a chara.

- A forced move, as above.
- `RaptureClientMoveStopClip` and `RaptureServerMoveStopClip`, the
  [lock timers](status-movement-flags.md#lock-timers). The forced move branch
  does not test them.
- The [status flags](status-movement-flags.md#effect-on-the-local-player), which
  the ids of the `0x0177` and `0x0179` status messages set.

## Scheduler clips

The calls of the 261 clip vtables with at least 20 slots in the RTTI catalog
were followed to a depth of three direct calls, looking for the movement
setters of this page and its neighbors.

| Clip | What it reaches |
|---|---|
| `RaptureSetPosClip` | Position and rotation setters `0x0065E660` and `0x0065E690` ([SetPosClip](../resource/cut-scheduler-clip-payloads.md#setposclip)). The position setter resets the movement helper and path mover (`0x0065CB80`) |
| `RaptureAutoMoveClip` | The [path mover](remote-actor-chase-gate.md#path-mover-state) and the position setter |
| `RaptureClientMoveStopClip`, `RaptureServerMoveStopClip` | The lock timers. No position write |
| `RaptureMovePosClip` | The bound CharaActor's position, rotation and scale virtuals, not `0x0065E660` ([MovePosClip](../resource/cut-actor-utility-clips.md#rapturemoveposclip)) |
| `RaptureTransformClip` | Virtual setters of its target object. Whether a CharaActor is a target was not traced |

Indirect calls were not followed, so other clips are not excluded by this walk.

MEASURED with `tools/scb_clip_scheduler.py` over every `SEDBSCB` found
uncompressed in the install trees.

| Tree | Schedulers | Movement related clip records |
|---|---:|---|
| `client/vfx` | 1593 | client move stop 139, server move stop 137 |
| `client/chara` | 23174 | client move stop 6626, server move stop 6624, `SetPosClip` 2 |
| `client/cut` | 689 | `SetPosClip` 33078, `RaptureAutoMoveClip` 3381, `TransformClip` 280, `MovePosClip` 268, `AutoMoveClip` 5 |
| `data` | 4165 | `LayTransformClip` 1560, `LaySetPosClip` 159 |

The two `SetPosClip` records under `client/chara` are in
`pc/c006/act/cmn/fid/base/1500` and `pc/c007/act/cmn/fid/base/1500`. Their
position override bytes are 0 and their rotation override bytes are 1.

### Move stop durations

Slot 1 of each move stop clip (`0x008283D0`, and the server form that calls
`0x0065ED60` at `0x00828775`) stores `trunc(s32(D+0x10) / f)` delta units, where
`f` is the float `+0x10` of the effect parameter when it is above 0 and 1.0
otherwise. MEASURED over the 6765 client and 6761 server records of
`client/vfx` and `client/chara`: the values run from 0 to 565, and the most
frequent are 60, 30, 45, 150 and 35.

## Root motion

The actor position that the movement update reads each step is the logical
position: `0x007A4AE0` copies it into `H+0x10`. A motion named `cbbm_*` starts
a `cbbr_*` partner through `0x007AB470`, and the motion controller adds the
translation of the partner's `root` section to the actor position. The route
and its limits are on the
[Elusive Jump page](elusive-jump.md#root-motion-start). The handle of that
motion is at `C+0x103C`: the movement update skips input, chase and path
movement while it is held, `0x007AA890` releases it, and `0x007AB470` starts no
new one while `H+0x1EC` is nonzero. The hold and the approach and return legs
are on the [action motion page](action-motion-movement.md).

The interpolation at `0x008AC53D..0x008AC86A` is a separate mover. It is ticked
by `0x007A7090` only when the selected or committed main state is `0x0B` during
a posture phase. INFERRED: it is the sit down and stand up slide. The walk and
run loop clips carry no forward travel
([gait clips](locomotion-bank-census.md#what-the-gait-clips-encode)). No
installed `RootMoveClip` record was counted above. That clip is not the route
described here
([root motion](../resource/mtb-layer-playback.md#root-motion)).

## Open

- Retail position reports after a move row, which would give a live check of
  the distances.
- Effect id kinds 1, 2 and 6 codes outside the move table change motions and
  plates. Their meaning was not mapped here.
- What a mounted target or a mount carrier shows when a move row arrives.
- No client session was observed.

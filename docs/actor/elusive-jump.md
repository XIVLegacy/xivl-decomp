# Elusive Jump

Elusive Jump is command `27267`. Its client description says that the user
jumps to a location far behind, and it reduces enmity. The client moves the
user itself. The character bank that the command plays holds a second motion,
`cbbr_ws05_3`, whose `root` section carries a translation from 0 to -15 on the
forward axis, and the client applies it to the actor position along the
heading of the actor.

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA, read with Capstone from the file bytes. Install
files are under `client/` of a `2012.09.19.0001` install with that executable.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The command plays selector `0x12326416`, category `wsc`, character bank 806, effect bank 1046 | STATIC for the split and the files. The word for this command is from a historical workbook | [Command and animation](#command-and-animation) |
| Bank 806 of bodies `c001` to `c009` holds root motion that ends 15 units backward | MEASURED over the nine banks | [Root track](#root-track) |
| A motion named `cbbm_*` also starts its `cbbr_*` partner, and a partner name ending `3` moves the actor along its own heading at scale 1 | STATIC | [Root motion start](#root-motion-start) |
| The motion controller adds the root translation to the actor position | STATIC for the arithmetic. That this controller is the one started is INFERRED | [Applying the track](#applying-the-track) |
| While the motion runs, input, chase and path movement are skipped | STATIC | [Movement and reports](#movement-and-reports) |
| On flat ground the client moves 15.0 units with no position packet | runtime-confirmed, recomp build | [Runtime check](#runtime-check) |
| A wall shortens the move and turns it along the wall | runtime-confirmed, recomp build, one wall | [Runtime check](#runtime-check) |
| The server does not need to move the jumping player with a position packet | runtime-confirmed, recomp build | [Server obligations](#server-obligations) |
| What drops, ledges and slopes do to the move | UNPROVED | [Open](#open) |

## Command and animation

`xivl-client-data:derived/command_battle_params.csv` row `27267` gives class job
19, recast 180, range 15, effect range 0 and class path
`/Command/Game/Ability/Ability`.

The row of the
[battle command workbook](https://github.com/XIVLegacy/xivl-captures/blob/d7e2374521e07cf549f002033ba8c4b37ce12c13/studies/historical-battlecommand-workbook/derived/commands.json)
gives animation type 18, model animation 806, effect animation 1046, packed
`0x12326416`, self target and knockback id 0. The workbook is not retail wire
data. For the 13 category `0x12` commands present in the retail
[battle result rows](https://github.com/XIVLegacy/xivl-captures/blob/d7e2374521e07cf549f002033ba8c4b37ce12c13/studies/battle-result-backfit/derived/battle-result-rows.csv),
117 rows, its word equals the captured word in every row.

Category `0x12` is `wsc` in the
[category table](animation-bank-routing.md#packed-selector). The selector loads:

| File | SHA-256 |
|---|---|
| `vfx/wsc/1046` | `a4e9f85f18a0e573fc547b051d6169b8d1b1523ff790f9ff364678b6391cba37` |
| `chara/pc/c001/act/2sp_emp/wsc/base/0806` | `28aec016c9a11caacb48eade17e1c4ee8113b024ad10067d97e509fa91d8ba7f` |

`2sp_emp` is the polearm directory.

## Root track

Bank `0806` holds two motion containers. `cbbm_ws05_3` has the joint channels.
`cbbr_ws05_3` has no joint channel and keeps a
[`root` section](../resource/mtb-container-framing.md#install-census). Its
header f32 values are 30.0 and 60.0.

The section holds two properties. The mask `0x0104` names the first one `tz`
through the [property name table](../resource/cut-camera-ccb.md#mtb-property-names).
The second is a type 5 quaternion record and was not decoded.

The `tz` record has type byte 10. From the record start `q`, two bytes after
the type byte:

| Offset | Content in this file |
|---:|---|
| `q+0` | u16 `0x8001`: one segment, two value bytes per key |
| `q+2` | f32 `a` = -7.5 |
| `q+6` | f32 `b` = 7.5 |
| `q+10` | u8 key count 40, then 40 u8 key frames, then 40 u16 values |

The evaluator `0x00A370B0` reads a value `v` as
`a + s * ((v & 0x7FFF) / 32767) * b`, where `s` is -1 when bit 15 of `v` is set
and 1 otherwise (`0x00A372A5..0x00A37314`, divisor at `0x010997F0`). The key
frame is the key byte plus 255 times the segment index.

| Frame | 0 | 5 | 10 | 20 | 30 | 38 | 60 |
|---|---|---|---|---|---|---|---|
| `tz` | 0.0 | -1.917 | -4.687 | -9.786 | -14.086 | -15.0 | -15.0 |

The nine banks `c001` to `c009` give the same end value of -15.000.

## Root motion start

`0x007B98B2` calls `0x007AB470` when the fourth character of the started motion
name is `m`. `0x007AB470` takes the object at `C+0x1030` of the CharaActor `C`.
It copies the name, writes `r` over that character (`0x007AB4A9`) and looks up
the motion of the new name. The caller `0x007B9830` skips the step when actor
virtual `+0x268` is nonzero or a byte of its own object at `+0xAB` is set.

The end of the name selects the behavior. For `cbbr_ws05_3` it ends in `3`
(`0x007AB500`):

| Step | Locator |
|---|---|
| The motion starts even when its target is the actor itself | `0x007AB520..0x007AB52D` |
| It does not start while a [forced move](forced-displacement.md#forced-move) is set, `C+0xDDC` not 0 | `0x007AB54E` |
| The direction is the vector (0, 0, 1) turned by the yaw of the actor, the scale is 1.0 and the added yaw is 0 | `0x007ABA53..0x007ABACC`, vector at `0x00FB7A70` |
| The target distance scaling is skipped | `0x007ABAFE..0x007ABB04` |
| Direction, scale and yaw go to virtuals `+0x40`, `+0x44` and `+0x48` of the object that actor virtual `+0x124` returns, and the new motion handle is kept at `C+0x103C` | `0x007ABC85..0x007ABEA9` |

A partner name ending `1` that does not take this route is scaled by the
distance to its target (`0x007ABB0A..0x007ABC2C`). Bank `0804`, which the
workbook gives for Jump, holds `cbbr_ws04_1` with `tz` from 0 to 1 and
`cbbr_ws04_2` with `tz` from 0 to -1. INFERRED: those are the approach and the
return of Jump. The name test and the two legs are on the
[action motion page](action-motion-movement.md#motion-start).

## Applying the track

CharaActor virtual `+0x124` (`0x00A5FA40`) forwards to a member object. The
setters `+0x40`, `+0x44` and `+0x48` of the `MotionController` vtable
`0x0109E464` store the three vectors at `+0x5A0`, `+0x5B0` and `+0x5C0`. That
the member is a `MotionController` is INFERRED from the matching slots.

The controller routine that starts at `0x00A6E8B0` samples the root
translation through `0x00DFF8E0`. When bit `0x10` of byte `+0x29C` of the owner
is clear, it multiplies the vector at `+0x5A0` by the third lane of that
translation (`0x00A6ED26..0x00A6ED3C`) and adds the result into the position it
writes back to the scene object (`0x00A6ED64..0x00A6ED8F`). The vector is the
heading and the lane runs negative, so the actor moves backward. The other
branch, at `0x00A6EA65`, was not fully traced and does not read `+0x5A0`.

## Movement and reports

| Behavior | Locator |
|---|---|
| While the handle at `C+0x103C` is held, the movement update skips its step loop, which holds the path mover, chase and input of `0x007B6C20` | `0x00667F94..0x00667FA1` |
| The update still calls `0x007A78E0`, which can pass the position to the placement routine `0x0065B7F0` | `0x00668046` |
| The handle is checked each update and released when the motion reports finished | `0x007A8200`, called at `0x006680BF` |
| The periodic [position report](position-report-cadence.md#actor-gates) of the local player is held while the handle is set and the value of the motion is below 5.0, and passes afterwards | `0x007A8170` |
| A forced move releases the handle | `0x007AA890` |

The result row of a self command cannot move the user through its effect id.
The [result decoder](forced-displacement.md#result-rows-that-move-the-target)
normalizes receiver minus source, which is zero here, and `0x0061CFD0` returns
a zero vector unchanged.

## Other things in the files

The effect bank `vfx/wsc/1046` holds no position clip. Its two move stop clips
hold 48 delta units. The joint motion `cbbm_ws05_3` keeps the hips within 0.51
of the actor origin horizontally. Body `c001` also has a channel from 0 to 10
on the joint `n_throw`, a
[weapon attach joint](weapon-slot-attach-and-sheathe.md#attach-step-and-joint-names).
It is absent from the other bodies and is not the root motion.

## Runtime check

A recompiled build of the client binary above ran against a private server as a
level 50 Dragoon with a polearm drawn, one character body. Positions came from
the client, the server log of `0x00CA` and a packet capture, which agreed. The
server move for the command was removed, and no `0x00CE` or `0x00CF` was sent
between the command and the landing.

| Case | Start | End | Horizontal move |
|---|---|---|---:|
| Flat ground, heading 0.000 | (639.000, 183.700, 140.000) | (639.000, 184.000, 125.000) | 15.000 backward |
| Cliff face about 1.3 behind | (620.840, 184.563, 130.150) | (623.796, 184.464, 131.473) | 3.24, along the wall |

The heading did not change in either case. A second flat run with the server
still sending a self `0x00CF` 10 units back ended 15 units back, and a wall run
with that packet pointing past the wall ended at the same collision point.

The server answered the command with a `0x013C` that had no result row and
carried the animation word, and the jump played. Position reports, about 0.35 s
apart before the command, paused and resumed about 1.8 to 1.9 s later already at
the landing point. The client position, sampled every 100 and 300 ms, changed in
one step about 2 s after the key press, with no intermediate value seen.

## Captures

The 54 captures of the `pcap-1.23b` set were reassembled with
`tools/extractors/extract_streams.py` of `xivl-captures`, and actor wrapped
payloads in both directions were searched for the bytes of `27267` (`83 6A`).
There is no occurrence. What retail sent around this ability is not observed.

## Server obligations

These follow from the traced and run client. They are not an observed retail
sequence.

| Step | Basis |
|---|---|
| Send the battle result of command `27267` with animation `0x12326416` | workbook word, played on the recompiled client |
| Send no position packet to the jumper for the move | runtime-confirmed, recomp build |
| Put no knockback or draw-in code on the row of the jumper. A forced move blocks or releases the root motion | STATIC |
| Accept the `0x00CA` reports that follow as the new position, including a change of up to 15 units, and do not correct the player back | runtime-confirmed for the report, INFERRED for the rest |
| Relay those reports to observers as usual. Each observer that plays the result runs the same motion on its copy of the jumper, and the copy then returns to its latest [`0x00CF` target](forced-displacement.md#remote-actors) | INFERRED |

A wall can end the move far short of 15 units, so a predicted landing place can
be wrong. The next report is the position.

## Open

- What drops, ledges and slopes do to the move.
- The move on the other character bodies at runtime.
- How an observer client shows the jump of another player.
- The branch of `0x00A6E8B0` taken for a player character.
- That the `MotionClip` of the played schedulers reaches `0x007B9830`. It has
  two direct callers, `0x007B9C44` and `0x007BF828`, which were not traced
  upward.
- A retail capture of one use, for the packets around it.

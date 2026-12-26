# Action motion movement hold, approach and return

An action animation can move the actor that plays it. While the root motion
runs, the client skips the whole movement step of that actor, so server
movement records wait. A motion with an approach name moves toward the action
target from a position that the client saves, and a later motion with a return
name moves the actor back to that position.

This page owns the hold and the two legs. The partner name rule, the root track
and the controller that applies it are on the
[Elusive Jump page](elusive-jump.md#root-motion-start). The target slot and the
chase are on [remote actor auto-move](remote-actor-auto-move.md), and the frame
order is on [chara turn chase](chara-turn-chase.md#frame-order).

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`. Addresses are VA. They were read with
`llvm-objdump` disassembly of the file, and constants were read from the file
bytes.

`C` is the CharaActor, `H = C+0xBF0` its movement helper and `A = C+0x1030` the
action motion object. `u32(A+0x0C)`, which is `u32(C+0x103C)`, is the held
motion handle, and -1 means none.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| While the handle at `C+0x103C` is held, the actor update `0x006679C0` skips every movement sub-step, and no server or client movement inside `0x007B6C20` advances | STATIC | [Hold](#hold) |
| A `0x00CF` received during the hold replaces the single target `H+0x50`, and only the latest target is chased afterwards | STATIC | [Targets during the hold](#targets-during-the-hold) |
| The first accepted motion whose partner name is not a return name saves the actor position, and aims at the action target unless the name ends `3` | STATIC | [Approach leg](#approach-leg) |
| The next motion with a return name moves toward the saved position | STATIC for the direction and scale | [Return leg](#return-leg) |
| The names of installed monster attack motions follow this rule | MEASURED in one bank, STATIC for the name test | [Names](#names) |
| Movement input of the local player releases a held motion once it has played 5.0 frames and no other movement gate is closed | STATIC | [Local input](#local-input) |
| Standing monsters lunged and came back to their start with no `0x00CF` | observed, recompiled client build, two monsters | [Live observation](#live-observation) |
| Which server packet of an action reaches the target record and the motion start of a retail monster attack | UNPROVED | [Open](#open) |

STATIC means read from instructions or data in the pinned executable. INFERRED
means the evidence is consistent with the claim and does not close it. UNPROVED
means no evidence addresses it.

## Hold

`0x007A50E0` returns whether `u32(A+0x0C)` differs from -1. The actor update
calls it at `0x00667F9A` and on a true result jumps to `0x00668046`, past the
sub-step loop (`0x00667FA1`). The loop holds `0x007A5E70` and `0x007B6C20`, so
the catch-up ramp, the turn chase, the path mover, the remote chase, the local
input displacement and a forced move do not advance. The timer call
`0x007A4B60`, the position read `0x007A4AE0` and the apply call `0x007A78E0`
still run, and the root motion itself is applied by the motion controller.

The handle is tested, not the distance. A motion whose scale is zero holds the
movement step for as long as it is held.

### Release

| Site | Effect | Saved position and leg state |
|---|---|---|
| `0x007A8200`, called at `0x006680BF` | Calls `0x007A5110`, which removes the motion and stores -1, when the motion answers finished at virtual `+0x14` | Kept |
| `0x007AB55D` | A new `cbbm_*` partner start calls `0x007A5110` first | Kept, then advanced by the start |
| `0x007AE1EC..0x007AE20C` | Removes the handle when the timer at `+0x54` of a record runs out and byte `+0x6B` of that record equals the tag at `A+0x24` that the start stored. INFERRED: the end of the starting clip | Kept |
| `0x007A5190`, called at `0x0065C331` when the second argument of `0x0065C310` is 5 to 7 | Removes the motion, then does what `0x007A5070` does. The meaning of the argument was not traced | Reset |
| `0x007A5070` | Stores -1, clears the two leg state bits of `A+0x04` and bit 0 of `A+0x08`, and reloads `A+0x10` with the current position. It does not remove the motion | Reset |

`0x007A81C0` removes the motion and then calls `0x007A5070`. Other callers
reach `0x007A5070` from a forced move (`0x007AA8EC`), from a third motion of a
pair (`0x007AB62C`), from the death scheduler setup `0x007AC7F0` after its
level zero request (`0x007AC8C4`), from the result drain `0x007C21B0`
(`0x007C29C2`, `0x007C2B51`, conditions not traced) and from actor reset
(`0x006645D2`, `0x00664D17`). The locomotion applier `0x007AFD90` also releases
and resets when the actor is the selected actor and the requested level
`H+0x1A0` is not zero (`0x007AFF44..0x007AFF84`).

### Local input

STATIC. Input of the local player reaches that release during a hold. The actor
update calls the input routine `0x00665220` at `0x00667D76`, before the hold
test at `0x00667F9A`, and the routine does not read the handle. It passes the
input to the level selector `0x00661270` and then calls `0x007AFD90` at
`0x00665A9D`.

`0x007AFD90` first asks the gate `0x007AA710` (`0x007AFE8A`). A true answer
sets the requested level to 0, so nothing is released. While a motion is held,
the gate answers true until the layer time of that motion is at least 5.0
frames (`0x007A8170`, float at `0x00FA7B20`, layer time read by `0x00A72660`).
The other
[gates of the position report](position-report-cadence.md#actor-gates) apply
as well. The [lock timer](status-movement-flags.md#lock-timers) `H+0x1CC` above
0 is one of them, so a move stop clip that lasts longer than 5 frames keeps the
hold until it ends.

The release clears the saved position and the leg state. A return name that
starts afterwards is dropped.

An approach start in state 0 also stops a running player. `0x007A4440`, called
at `0x007AB97C`, clears the requested level, the applied level `H+0xE0` and the
speeds at `H+0xE8` to `H+0xF4`. INFERRED: a held key resumes the run once the
gate opens.

## Targets during the hold

The `0x00CF` command arms run outside the sub-step loop. The target setter
`0x007A76C0` writes the new vector to `H+0x50` as on any other frame
([target setter](remote-actor-auto-move.md#target-setter-0x007a76c0)). The two
older copies at `H+0x90` and `H+0xA0` have no traced reader. Each record
therefore overwrites the one destination. After the release the chase runs
straight toward the last target, and earlier points are not visited.

A target more than 30.0 flat units away opens the catch-up window at
`H+0x1E0` when it arrives. The window is counted down inside the skipped step,
so it starts to run at the release.

## Motion start

`0x007B98B2` calls `0x007AB470(A, name, tag, time)` for a motion whose fourth
name character is `m`. The routine copies the name to `A+0x28` and writes `r`
over that character. It leaves the held motion and the leg state alone when the
target actor at `A+0x20` is not found or while a forced move is set. Otherwise
it removes the held motion (`0x007AB55D`) before it looks up the partner, so a
partner that does not resolve leaves no handle.

The target is written by `0x007A5210`. Its caller at `0x00665D04` stores a
listed actor id that differs from the actor's own, after `0x007A81C0`, or else
the own id without that call. INFERRED: this is the action start, so an action
on another actor begins with a clear leg state. A start whose target is the
actor itself stops unless the
partner name ends `3`, the
[self directed route](elusive-jump.md#root-motion-start).

### Names

The routine tests the end of the partner name (`0x007AB4BF..0x007AB50C`,
strings at `0x00FE74F8`, `0x00FE74FC` and `0x00FE7500`).

| Partner name ends | Meaning |
|---|---|
| `2` or `rac` | return name |
| `3` | self directed, resets the leg state first |
| anything else | approach name, and only an ending of `1` gets a nonzero distance scale |

MEASURED: the bank
`client/chara/mon/m002/act/emp_emp/btl/base/0001`, SHA-256
`c29a2075d7b47eb45feb307795d6890dfb8bb3118655cb02db8507c4ec1fd865`, holds
`cbbm_atk_a_1`, `cbbm_atk_a_2`, `cbbm_atk_a_rac`, `cbbm_atk_b_1` and
`cbbm_atk_b_2`, each with its `cbbr_*` partner. Player banks hold such pairs
too, so the rule is not limited to monsters.

The two low bits of `A+0x04` select what a start does:

| State | Approach name | Return name |
|---|---|---|
| 0, reset | Starts the approach and sets state 1 | Dropped |
| 1, approach taken | Dropped, and no handle is held | Starts the return and sets state 2 |
| 2, return taken | Any further start is removed and `0x007A5070` resets | Same |

The state outlives the approach handle. Between the two legs the movement step
runs again and the chase can move the actor.

## Approach leg

In state 0 the routine stores the position of `C` (actor virtual `+0x88`) at
`A+0x10` (`0x007AB9A4`). The direction is the flat vector from `C` to the
target actor, both as the client holds them at this frame. The yaw is that
bearing less the heading `H+0x1AC`. `0x007AB0F0` ends a running turn chase.
A name ending `3` takes the
[self directed route](elusive-jump.md#root-motion-start) instead. It aims along
the facing with scale 1.0 and skips the distance rule below.

The scale is zero unless the partner name ends `1`. For that name, let `d` be
the flat distance less the body radius `0x0065C590` of both actors, and let
`a`, `b`, `c` and `e` be the results of `0x0065C610`, `0x0065C6D0`,
`0x0065C790` and `0x0065C910` (`0x007ABB0A..0x007ABC2C`):

- the scale is 0 when `d` is below `a`
- else it is `d - a` while that is below `e`
- else it is the larger of `d - b` and `e`
- and it is never above `c`

The scale is forced to zero when the target actor holds a motion aimed at `C`
(`0x007A50F0`) or when bit `0x04` of byte `C+0xB7D` is set. When bit 0 of
`A+0x08` is set, the four values are 0.0, 0.1, 20.0 and 1.5 and the bit is
cleared (`0x007ABB3E..0x007ABB7A`). `0x007A5220` sets that bit for an
`rmovecheck`
[parameter clip](../resource/cut-status-and-parameter-clips.md#character-parser-boundary)
with value `off`.

### Distance sources

STATIC. Each of the four functions takes the index 0 and answers a record value
times the scale `y` of the actor (virtual `+0x9C`). It asks the CharaWeaponController at
`C+0x1960` first, for the weapon in slot 0 (`controller+0x58`). A weapon value
above 0 is used. Otherwise the value comes from the
[Cibb object](cibb-pointer-and-record-flag.md) at `C+0x2B10`, and it is 0 when
that object is null. The choice is made for each value on its own.

| Value | Function | Weapon reader, `cibw` offset | Body reader, `cibb` offset |
|---|---|---|---|
| `a`, no approach below | `0x0065C610` | `0x00851F50`, `+0x04` | `0x00851000`, `+0x26` |
| `b`, distance kept | `0x0065C6D0` | `0x00851F90`, `+0x06` | `0x00851040`, `+0x28` |
| `c`, largest scale | `0x0065C790` | `0x00851FD0`, `+0x0A` | `0x00851080`, `+0x2C` |
| `e`, short step | `0x0065C910` | `0x00852050`, `+0x08` | `0x00851110`, `+0x2A` |

All eight fields are signed 16-bit values divided by the binary64 1000.0 at
`0x00F91C48`. A reader answers 0 when bit `0x80` of record byte `+0x03` is
clear. The installers set that bit for the lengths on the
[Cibb page](cibb-pointer-and-record-flag.md) and, for `cibw`, at `0x20` bytes
or more ([Cibw page](cibw-pointer-source.md)). With no weapon in the slot the
weapon answer is -1.0 (`0x00F62F80`), so the body value applies. The body radius
is `u8(+0x25) * 0.1` times the same scale.

MEASURED in client extraction `2012.09.19.0001`: every
`client/chara/wep/*/skl/0001` holds one 32 byte `cibw` member, 111 in all. The
class is byte 0 of the weapon class index in `data/15/D9/00/00.DAT`
(`xivl-client-data:docs/weapon-class-index-and-attach-table.md`). The values
fall into four groups:

| Weapon class | Models | `a` | `b` | `c` | `e` |
|---|---:|---:|---:|---:|---:|
| `clw` | 14 | 0.5 | 1.0 | 1.0 | 0.5 |
| `swd` 5, `2ax` 3, `rap` 1, `2sw` 1 | 10 | 1.0 | 1.5 | 1.5 | 1.0 |
| `2sp` 8, `clb` 1 | 9 | 2.0 | 2.5 | 2.3 | 1.5 |
| every other class | 78 | 0 | 0 | 0 | 0 |

A weapon of the last group leaves the choice to the body record. Selected body
records of `skl/0001`:

| Skeleton | Radius | `a` | `b` | `c` | `e` |
|---|---:|---:|---:|---:|---:|
| `pc/c001` | 0.3 | 1.0 | 1.5 | 1.5 | 1.0 |
| `mon/m001`, `mon/m002` | 0.5 | 0.2 | 0.4 | 1.8 | 1.0 |
| `mon/m003` | 0.8 | 0.5 | 0.7 | 1.8 | 1.0 |
| `mon/m502` | 0.2 | 0 | 0.3 | 3.0 | 1.0 |

A body record with four zeros, such as `mon/m040`, gives a scale of 0, because
`c` limits it. INFERRED: slot 0 is the main hand.

The direction, the scale and the yaw go to the motion controller, which adds
the root translation of the partner to the actor position
([applying the track](elusive-jump.md#applying-the-track)).

## Return leg

In state 1 the vector is the current position less `A+0x10`, flattened
(`0x007AB641..0x007AB689`). The scale is its length, plus 0.3 for an actor that
is not the selected actor (double at `0x00FB7DE0`). The vector points away from
the saved position, so a partner track that runs negative moves the actor back.
The bank that the Elusive Jump page lists for Jump holds a track from 0 to -1
on its `_2` partner.

The 0.3 is added before the test that follows (`0x007AB742..0x007AB75D`), so
only the selected actor can fail it. When the scale is below 0.01 and the dword
at `+0x54` of the object at `C+0x2B5C` is not 1, the routine removes the motion
and returns zero (`0x007AB90A..0x007AB957`).

The destination is the position saved at the approach start. It is not the
server position and not the current `0x00CF` target.

## Live observation

Observed on a recompiled build of the client binary above against a private
server. This is not retail. A client snapshot log recorded the actor position
and move target of each actor per frame, and a packet log recorded the server
records. The log field names were not tied to client offsets here (INFERRED to
be `H+0x10` and `H+0x50`).

Two monsters attacked a standing player. Eleven of their `0x0139` attack
results had no `0x00CF` from 1.0 s before to 3.5 s after. In ten of them the
position left the target and returned to it exactly, and the target did not
change. The times count from the result record:

| Run | Monster | Results | Largest displacement | First displaced | Back at start |
|---|---|---:|---|---|---|
| 1 | A | 3 | 0.301 to 0.302 | 0.14 to 0.24 s | by 2.48 to 2.59 s |
| 2 | A | 4 | 0.465 to 0.480 | 0.23 to 0.25 s | by 2.46 to 2.50 s |
| 3 | B | 3 | 0.465 to 0.477 | 0.15 to 0.24 s | by 2.45 to 2.54 s |

In the eleventh the log ends 0.47 s after the result, with monster A displaced
by 0.138. The path within a span was not a single out and back. The motion names
that played were not logged. A chase to the unchanged target after a release
would also end at the start, so the positions do not separate the return leg
from that chase. Results of three other monsters in other runs showed no
displacement. No `0x00CF` sent during a hold was tested against the saved
position.

## Server obligations

These follow from the traced client. They are not an observed retail sequence.

| Step | Basis |
|---|---|
| Send no position records to create or undo an attack lunge. Motions with approach and return names move the actor themselves | INFERRED, a lunge seen on the recompiled build |
| Do not expect a `0x00CF` path sent during an action motion to be walked. Only its last target is used, after the release | STATIC |
| Time movement after an action so that it does not depend on the start of the motion. The client chases late, from where the motion left the actor | INFERRED |
| Expect the return leg to lead to where the client had the actor at the approach start, even if the server has moved it since. The chase then walks it to the latest target | INFERRED |
| Keep the server position of the attacker unchanged by the lunge. The `0x00CF` target stays the authority | INFERRED |
| Expect clients to differ. Each computes the legs from the positions it holds for attacker and target | INFERRED |

A retail server may have held monsters still while an action played. This page
does not show it.

## Open

- The clip that reaches `0x007B9830` for each leg, and so which actions play
  both legs.
- The conditions of the two releases in `0x007C21B0`.
- How long the move stop clip of each action keeps the input gate closed.
- No retail session was observed.

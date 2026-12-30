# Gameplay camera follow and lock placement

What the key 0 and key 4 cameras do while a character moves, where the key 4
helper places the eye and focus between the player and the locked actor, and
which inputs make the follow predicate hold. The
[camera input chain](camera-input-chain.md) owns the context keys and the
update pipeline. The [held key page](camera-held-keys-and-lock-aim.md) owns
the key 0 orbit and height steps and the lock record. The
[transform input page](camera-transform-inputs.md) owns the collision queries
and smoothing. The
[camera element page](../resource/character-creation-camera-elements.md#look-at-helpers)
owns the model elements and the focus helper `0x00664100`.

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, table cells and constants were
decoded with Capstone 5.0.7 from the section mapped file bytes. Zword output
served only as a lead. No process ran.

Names used below: `ctx` is the context object, `cam` the `CameraActor`, `C` a
`CharaActor`, `H = C+0xBF0` its movement helper, `dt` the update argument.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Neither the key 0 nor the key 4 update calls `0x007A4610` or reads the actor rotation slot directly. Neither turns toward the player's heading by a follow rule of its own | STATIC | [Follow while walking](#follow-while-walking) |
| Ordinary `MoveCharacter` walking does not set the follow predicate `0x007A4610` | INFERRED, indirect writes are not excluded | [Follow predicate](#follow-predicate) |
| Camera command `0x29`, the middle drag, is another writer of that predicate and moves the actor | STATIC, by the [pointer path](camera-input-chain.md#pointer-path) | [Middle drag steering](#middle-drag-steering) |
| Key 0 blends the two interest elements by the previous level eye distance | STATIC | [Key 0 focus](#key-0-focus) |
| The focus heights come from model elements, not from a constant in the context code | STATIC | [Look-at vectors](#look-at-vectors) |
| Key 4 focus lies on the line from the locked actor's point to the player's head point, at weight 0.3 to 0.85 | STATIC | [Key 4 placement](#key-4-placement) |
| The traced collision sphere radius of keys 0, 2 and 4 is 0.2. Key 4 casts from the player point, not the focus | STATIC | [Collision margin](#collision-margin) |
| The context blend lasts 30 units of `dt`, nominally one second | INFERRED, rests on the update clock | [Time unit](#time-unit) |
| Key 4 reads both camera words, so a target lock leaves `MoveCamera` in use | STATIC for the reads, INFERRED that no earlier gate drops the input | [Lock and MoveCamera](#lock-and-movecamera) |
| The lock-on control counter does not stop `MoveCamera` | INFERRED, rests on the absence of a traced reader | [Lock and MoveCamera](#lock-and-movecamera) |
| Command `0x2E` reports the level eye distance and eye height to the camera element | STATIC, receiving element INFERRED | [Command 0x2E](#command-0x2e) |

## Follow while walking

STATIC. The key 0 update `0x007F3BA0` makes no call to `0x007A4610`. Its own
actor calls are slot `+0x258`, slot `+0x88` (position) and the focus helper
`0x00664100`. When the target differs from `ctx+0x04`
(`0x007F3BDA..0x007F3BE9`), it first calls context slot `+0x10`
(`0x007F6170`), which reads actor slot `+0x94` once (`0x007F619F`). The key 4
update `0x007F7260`, with `0x007F66F0`, `0x007F63F0` and `0x007F4B20`, also
makes no call to `0x007A4610` and no direct read of slot `+0x94`. While the
target is unchanged, the actor basis reaches both only through the model point
helpers.

Key 0 therefore follows as a trailing camera: each update rebuilds the level
direction from the previous candidate eye to the new focus, see the
[key 0 update](camera-held-keys-and-lock-aim.md#key-0-update). Key 4 rebuilds
its direction from the previous candidate eye and the new focus in the same
way, see [key 4 placement](#key-4-placement).

## Follow predicate

`0x007A4610` returns bit 3 of `H+0x04`, the
[auto-run flag](auto-run-latch.md).

STATIC. The setter `0x007B04A0` holds the `or dword [esi+4], 8` at
`0x007B04AA`. Its direct rel32 callers and jumps are:

| Site | Source |
|---|---|
| `0x00662DB0`, `0x00662E04`, `0x00662E2C` | Actor command arms of the [auto-run page](auto-run-latch.md#command-arms) |
| `0x0066559B` | Auto-run release |
| `0x00618FE0` | Camera command `0x29`, below |
| `0x0065BEE9` | Tail jump of routine `0x0065BED0`. No rel32 call, jump or data dword naming `0x0065BED0` was found |

A byte scan of the code section for an 8 bit immediate `or` of 8 into `+0x04`
finds `0x007B04AA` and three sites outside the movement helper routines. The
same scan for `+0xBF4` finds none. Register masks and other encodings were not
scanned.

INFERRED. A keyboard or pad walk reaches the movement update arm
`0x0066534F` with the flag clear and none of these writers on its path. The
predicate is then false. So during an ordinary walk the
[key 2 follow tick](camera-input-chain.md#follow-tick) writes `ctx+0x10 = 0`
and does not blend yaw toward the heading, and a key 2
[right drag](camera-input-chain.md#drag-rotation) orbits the camera. Under
auto-run or a middle drag steer the tick follows the heading and the drag
turns the actor.

## Middle drag steering

STATIC. The `CameraElement` mouse move handler `0x0055C9B0` sends command
`0x29` with 4 bytes, two signed words holding the cursor offset from the
middle button press point. It sends only when `|dx| + |dy|` is at least 32
(`0x0055CA54`) and the player control count is zero (`0x0055CA6D`). The middle
release `0x0055CB60` sends `0x29` with two zero words only when the offset at
release is below 32 (`0x0055CBF3..0x0055CC0D`). A release farther out sends
nothing.

The receiver arm `0x0061ACEF` drops the command while camera word `+0x1BC` or
`+0x1BE` is nonzero. The handler `0x00618CB0` calls the key setter with 2 for
keys 0, 2, 4 and 6 and with 3 for keys 1, 3, 5 and 7
(`0x00618CD2..0x00618CFF`). It then acts only when the resulting key is 2 or
6, on the actor that `cam+0x440` or the container `+0xD0` names.

| Key | Offset words | Flag | Effect |
|---|---|---|---|
| 2, 6 | both zero | set | Clear the flag (`0x00618D64`) |
| 2, 6 | both zero | clear | None |
| 2 | nonzero | set | Turn the actor by `f32(-dx * 0.0002)` through `0x007AA5B0`, with no `dt` factor (`0x00618E9E..0x00618ECC`) |
| 2 | nonzero | clear | Rotate `(dx, 0, dy)` by camera float `+0x420`, call the locomotion selector `0x00661270` with 1.0 and 1.0, store the negated normalized vector through `0x007AA690`, call `0x007AFD90`, set the flag (`0x00618EE8..0x00618FE0`) |
| 6 | nonzero | either | With a locked actor record at container `+0x70`, store the level direction from the actor to the locked actor through `0x007AA690` after the selector call, call `0x007AFD90`, set the flag (`0x00618D6D..0x00618E6E`). The offset values do not enter the direction |

INFERRED. A drag past 32 units starts a steered run that continues after the
button is released. A middle click without a long drag stops it.

Client consequence. A client needs this path only for middle button steering.
Ordinary movement keys leave the camera in the orbit state.

## Look-at vectors

STATIC. Three helpers build the focus points from
[cached element matrices](../resource/character-creation-camera-elements.md#charaactor-camera-elements).
Each carries the matrix translation through the actor scale and rotation and
adds the position of slot `+0x88`.

| Helper | Used by | Element |
|---|---|---|
| `0x00664100(out, t)` | Keys 0 and 2 | The [state table](../resource/character-creation-camera-elements.md#look-at-helpers), default blend of `EID_CAMINT_HI` to `EID_CAMINT_LOW` by `t` |
| `0x00663F80(out)` | Key 4 player point, first person | `EID_CAM_HEAD`. When `0x007A40A0` finds byte `C+0xB39` equal to 15 or 91, `EID_CAM_CHO`, or `EID_CAM_GB` if dword `C+0x2B9C` is nonzero (`0x0066407F..0x006640C8`) |
| `0x00663CE0(out)` | Key 4 locked point | The state byte `C+0x1350` table of `0x00664100` (`0x00663DD8..0x00663EC1`), with `EID_CAM` (`+0x17C0`) as the default and no blend |

Heights are therefore per skeleton and per actor state. No single height
constant exists for a client to copy.

### Key 0 focus

STATIC. Key 0 passes `t = f32((d - 1.5) / 8.5)` to `0x00664100`, where `d` is
the level distance between the previous candidate eye `ctx+0x30` and focus
`ctx+0x50` (`0x007F3DDC..0x007F3E48`). The helper limits `t` to 0..1. A close
camera looks at the high interest point and a far one moves toward the low
point. At level distance 4.5, `t` is `3 / 8.5`. Key 2 passes 0.5.

The focus X and Z come from the helper. Its Y is the position Y plus
`ctx+0x70`, the helper Y minus the position Y. While `cam+0x1D4` is positive,
`ctx+0x70` moves toward that value by `min(1.0, 0.15 * dt)`. Otherwise it
takes the value at once (`0x007F3E4D..0x007F3F44`). The update counts
`cam+0x1D4` down by `dt` and floors it at zero (`0x00619610..0x00619644`).
`0x0065BBC0` and `0x0065BC00` write 60.0 to it on a
[posture state change](mounted-movement-and-camera.md#focus-blend). The
`CameraActor` stores found in `0x0060C000..0x00624000` and
`0x007F0000..0x007FA000` write zero or the countdown. The store at
`0x00613C9D` belongs to `GameManagerActor`, in the routine described for a
[neighboring offset](camera-input-chain.md#lens).

## Key 4 placement

STATIC. `0x007F7260` fills the context, then calls `0x007F66F0`. `S` is the
player point at `ctx+0x30` from `0x00663F80`. `T` is the locked point at
`ctx+0x40` from `0x00663CE0`. The positions of slot `+0x88` sit at `ctx+0x10`
and `ctx+0x20`. The player position and `S` are refreshed only when
`0x007AA710(H)` is false or `H+0x1EC` is nonzero
(`0x007F72B1..0x007F72FB`), see the
[state gates](position-report-cadence.md#element-gates).

The context holds an orbit angle `a` at `+0x90`, a dead band at `+0x94`, a
height limit at `+0x98` and the eye height `h` over the focus at `+0x9C`.

### Inputs

`x` and `y` are camera words `+0x1BC` and `+0x1BE` divided by 100.0, negated by
`cam+0x1C6` bits `0x08` and `0x04`. `s` is `cam+0x1D8`.

Focus:

```text
w = 0.6 * |a| / 2.094395160675049 + 0.3
O = T + w * (S - T)
```

Height (`0x007F6891..0x007F696B`): `h` loses `y * 0.15 * dt * s` and is
limited to -5.0..8.0. With `y` zero and `h` above 6.0, `h` moves toward 6.0 by
`min(1.0, 0.5 * dt)`.

Orbit with `x` nonzero (`0x007F6981..0x007F6A2D`), where `E` is the previous
candidate eye `ctx+0x60`, `up = (0, 1, 0)` and `L = |E - O|`:

```text
E -= normalize((E - O) x up) * (x * 1.5 * dt * s / (1.0 + 0.5 * L))
a += x * 0.04 * dt * s
direction = normalize(E - O)
```

With `x` zero, `a` returns toward zero only while `|a|` is above the dead band:
it changes by `min(0.03 * s, 0.1 * s * |a|) * dt` against its sign
(`0x007F6A32..0x007F6B38`). In all cases `a` is then limited to
+-1.9198622703552246, which is 110 degrees. So `w` runs from 0.3 to 0.85.

A nonzero `cam+0x424` adds `cam+0x424 * dt / 10.0` to radius slot 1 through the
clamp setter (`0x007F6B8C..0x007F6BD3`).

### Radius and eye

`0x007F4B20` builds an ideal point `Q`. `R` is radius slot 1, `d` is
`normalize(S - T)` and `n` is the unit part of `up` perpendicular to `d`:

```text
Q = S + rotate_about(n, a, R * d + (0, 0.5, 0))
r = |Q - O|
```

`r` comes from `0x007F6330`, which recomputes `O` with the updated `a`. The
focus passed on to `0x007F63F0` still carries the weight from the previous
`a`.

`0x007F63F0` then places the candidate eye:

1. `E = O + r * direction`, then `E.y = O.y + h`.
2. `u = min(R - 0.3, 4.0)`, `k = clamp(r / 15.0, 0, 1)` and
   `D = u + k * (1.5 - u)`. If the level distance from `Q` to `E` exceeds `D`,
   `E` X and Z move to distance `D` from `Q` along that line.
3. `E.y` is raised to the player position Y if it is lower.
4. The limit is the player position Y plus `ctx+0x98`, or plus
   `min(R - 0.3, 3.0)` when `ctx+0x98` is zero. A higher `E.y` is cut to the
   limit and `h` becomes `E.y - O.y`.

The [key 4 queries](camera-transform-inputs.md#key-4-endpoint-queries-and-smoothing)
then adjust `E`, store it at `ctx+0x60` with `O` at `ctx+0x80`, and the caller
smooths toward both.

INFERRED. At `a = 0` the ideal point sits on the far side of the player from
the locked actor. A horizontal camera word turns the view around the focus and
shifts the focus toward the player. The screen direction of the turn was not derived.

### Entry and setters

STATIC. Vtable `0x00FF110C` slot `+0x08` (`0x007F1BD0`) runs on entry from key
0, 2 or 6 and seeds `h` from camera `+0x330` Y minus `+0x340` Y. Slot `+0x10`
(`0x007F4CE0`), used for other previous keys, seeds `h = 0.5`. Both set
`a = 0`, seed the eye from camera `+0x330` and the focus from `O`, and run the
update 30 times with `dt = 1.0`.

Slots `+0x40` and `+0x44` store `ctx+0x94` and `ctx+0x98`. Camera command
`0x30` reaches them for keys 4 and 6 through `0x00619FE0`. The constructor
stores zero in both. The
[camera settings](camera-scripted-control.md#camera-settings) send the command
from `cam_tplock_limit`.

## Collision margin

STATIC. The radius query of keys 0, 2 and 4 uses binary32
`0.20000000298023224` at `0x00FF0714`, for a segment longer than
`0.5000000074505806`. Key 2 loads it at `0x007F5853`. Key 0 casts from the
focus toward the eye. Key 4 casts from the player point `S` at `ctx+0x30`
(`0x007F6CF1..0x007F6DB0`). The other rules are on the
[key 0](camera-transform-inputs.md#key-0-endpoint-queries-and-smoothing),
[key 4](camera-transform-inputs.md#key-4-endpoint-queries-and-smoothing) and
[key 2](camera-endpoint-calculation.md#query-results-and-branch-paths) pages.
The admitted geometry is on the
[query filter page](camera-collision-query-filter.md).

Client consequence. Use radius 0.2 for the sphere cast toward the eye, and
start it at the player point under key 4. The line queries that run before it
are on the linked pages.

## Time unit

INFERRED. The [update clock](../resource/character-creation-camera-input.md#update-clock)
reading gives `dt` 30 units a second, with the conditions stated there. Under
it the [context blend](camera-input-chain.md#blend) timer of 30.0 lasts one
second. With `s` 1.0 and a camera word of 100, key 4 turns `a` by 0.04 radians
a unit, or 1.2 a second. With `s` 1.0 it recenters at no more than 0.9 radians
a second.

Client consequence. Integrate these rates with `dt = seconds * 30`. The
weights of the form `min(1.0, k * dt)` depend on the frame rate.

## Lock and MoveCamera

STATIC. The [key 4 rules](#inputs) read both camera words. A `MoveCamera` pair
requests key 0 or 1, and the
[key setter](camera-input-chain.md#context-keys) moves that request into the
lock range while the lock predicate asks for it. In third person a held key
under a target lock therefore drives the key 4 orbit and height.

The lock-on control counter is a different thing. Its add routine
`0x0054B650` increments `+0x40` and returns. The camera counter's add
`0x0054B680` also reaches the `RaptureCommands.MoveCamera` command object, see
`xivl-client-structs:docs/tutorial-control-native-contract.md`, "Control
counters". The lock-on count's
[command record](../net/s2c-0193-native-state.md#raptureusercontrol-groups)
lists that name without a setup registration.

INFERRED. With no
[traced reader](camera-held-keys-and-lock-aim.md#control-count-readers) of the
lock-on counter besides the script query, that lock leaves `MoveCamera` usable.
A read through a retained pointer or a consumer of the command record would
overturn this.

## Command 0x2E

STATIC. For keys 0 and 2 the ordinary update sends command `0x2E` with two
floats (`0x006199F6..0x00619A26`). `0x00619010` returns the level distance
between working eye `+0x310` and target `+0x320`. `0x006190E0` returns eye Y
minus target Y. The `CameraActor` receiver table maps `0x2E` to its epilogue
`0x0061AE32`.

STATIC. `0x007CE7B0` queues the record for the element side, which receives the
same code `0x2E` in element slot 8
([queue](chara-turn-and-field-consumers.md#turn-completion)). `CameraElement`
slot 8 `0x0055EFD0` (vtable `0x00FA47A0`) maps `0x2E` to `0x0055F049`, which
stores the first float at element `+0x128` and the second at `+0x138`
(`0x0055F049..0x0055F058`). INFERRED: the element that the camera actor's key
selects is a `CameraElement`. The readers of the two fields were not traced.

## Open

- Which state each `C+0x1350` value and each `0x007A40A0` value names.
- The readers of `CameraElement` `+0x128` and `+0x138`, which command `0x2E` fills.
- The screen direction of the key 4 turn.
- Indirect writers of `H+0x04` bit 3, and live retail behavior.

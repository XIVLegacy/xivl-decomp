# Rotation basis, Euler order and camera clips

This page gives the numeric conventions of the client rotation helpers and the
behaviour of three cut scheduler camera clips. The helpers serve the sun and
moon nodes, the two sky lights and the cut camera rig. Call sites and records
are on the [sun and moon orientation](sun-moon-orientation.md),
[sky celestial layout census](sky-celestial-layout-census.md#sunmoon-clip-v-0x01060f4c-vtable-enter-0x008d2a40-update-0x008d3990)
and [cut camera](cut-camera-ccb.md) pages.

## Binary and method

The executable is `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instructions were decoded with Capstone 5.0.7
over the PE sections. zword supplied RTTI names, strings and cross-references.
The numeric statements come from running the client routines in Unicorn 2.1.4
on the mapped image with synthetic inputs. Object pointers and virtual getters
were stubbed where a routine needs them. No client process was run.

STATIC means the instructions show it, including their output under emulation.
INFERRED names the unproved link.

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| `0x0062DDC0` builds `Rx(a0) * Ry(a1) * Rz(a2)` for row vectors, angles in radians | STATIC | [Euler order](#euler-order) |
| `0x007DD840` returns angles that `0x0062DDC0` rebuilds into the same matrix | STATIC | [Euler order](#euler-order) |
| Cut camera chain A passes `rx`, `ry`, `rz` in that lane order | STATIC | [Euler order](#euler-order) |
| `0x0061D050` returns its stack matrix times its `ECX` matrix | STATIC | [Products](#products) |
| `0x008D2C90` builds a right-handed basis with row 2 pointing from `at` to `eye`, with special cases for `eye = at` and a vertical view | STATIC | [Look-at basis](#look-at-basis) |
| The moon node matrix is the roll about local Y followed by a basis whose +Z points at the camera | STATIC for the matrix, INFERRED that the getter vector is the camera position | [Sun, moon and sky lights](#sun-moon-and-sky-lights) |
| Cut camera roll rotates the up vector about the view direction by minus the roll | STATIC | [Cut camera roll and up](#cut-camera-roll-and-up) |
| The quake clip is a decaying sine pitch of the view, started from two record words and the actor to camera distance | STATIC | [Camera quake clip](#camera-quake-clip) |
| The quake duration unit is 1/30 s | INFERRED, the tick rate of the elapsed value is unproved | [Shake law](#shake-law) |
| The near and far clip writes one of two pairs of floats | STATIC for the stores, INFERRED for the near and far names | [Near and far clip](#near-and-far-clip) |
| The offset clip samples `tx ty tz` into two listener vectors | STATIC | [Offset clip](#offset-clip) |
| Which listener vector moves the eye and which the interest point | UNPROVED | [Offset clip](#offset-clip) |

## Euler order

Matrices are stored as four rows and points are row vectors (`p' = p * M`).
`0x0062DDC0(out, angles)` produces `Rx * Ry * Rz`, so a point is rotated about
X first, then Y, then Z, about fixed axes. With `c` and `s` of each angle:

```text
Rx = (1 0 0) (0 c s) (0 -s c)
Ry = (c 0 -s) (0 1 0) (s 0 c)
Rz = (c s 0) (-s c 0) (0 0 1)
```

All three are proper rotations. Over 200 random angle triples this product
matched the routine within `3e-7`, and each of the other five orders missed by
more than 1 on some triple.

`0x007DD840` (matrix in `ECX`, angles out) is the inverse for the same order.
Over 200 random triples, feeding its result back to `0x0062DDC0` matched the
input matrix within `2e-7`. The middle angle can lie outside plus or minus
pi/2, because the routine picks the cosine sign from a matrix lane
(`0x007DD8D8`).

The cut camera evaluator loads the curves named `rx`, `ry` and `rz` into lanes
0, 1 and 2 of the vector it passes at `0x00A116E5`
(`0x00A11576..0x00A116DC`), after the degree to radian multiply. This gives the
rotation order that the
[cut camera page](cut-camera-ccb.md#evaluation-at-a-frame) lists as open. The
SunMoon orbit position uses the same routine.

The roll builder `0x0042FDC0` produces `Ry(angle)`. The matrix builder
`0x0061F250(out, angle)` produces `Rx(angle)`.

## Products

`0x0042E930(out, b)` with `a` in `ECX` returns the cross product `a x b`
(`x` cross `y` gives `+z`).

`0x0061D050(out, B)` with `A` in `ECX` returns `B * A`. In row-vector terms B
applies first.

## Look-at basis

`0x008D2C90(out0, out1, out2, eye, at, up)` writes three rows:

```text
Z = normalize(eye - at)
X = normalize(up x Z)
Y = Z x X
```

`X`, `Y` and `Z` are rows 0, 1 and 2, with determinant +1. The local -Z axis
points from `eye` toward `at`. For `eye` at the origin, `at = (0, 0, 5)` and up
`+Y`, the rows are `(-1, 0, 0)`, `(0, 1, 0)` and `(0, 0, -1)`.

Three poses are special:

- When `eye` and `at` have equal x, y and z, the routine uses
  `Z = (0, 0, 1)` (`0x008D2D79..0x008D2E3F` stores `(0, 0, -1)` for
  `at - eye`). The x, y, z rows are the identity.
- When `up` equals `normalize(at - eye)` in x, y and z, the routine returns
  without writing any output (`0x008D2E45..0x008D2E8D`). This is the view
  straight along `+up`.
- Otherwise there is no parallel-up fallback. The normalizer `0x0042EAD0` has
  no zero guard, so with `eye` straight above `at` and up `+Y`, rows 0 and 1
  are NaN.

The second case is a bit compare after normalization. Under emulation with
`eye` straight below `at`, distances 0.7, 1, 3, 5 and 10 took the early
return and 0.1 and 123.456 gave NaN rows. The `RSQRTPS` result depends on the
CPU, so which distances round exactly is not fixed. A reimplementation needs
its own rule for both vertical poses.

The view matrix of the gameplay camera is a separate builder, described on
[camera transform inputs](../actor/camera-transform-inputs.md).

## Sun, moon and sky lights

The non-mode-4 path `0x008D3400` calls the builder with `eye` equal to the
normalized vector from the node to the camera getter, `at` zero and up `+Y`
(`0x008D3625`). The rows are packed in order (`0x008D363E`). The product at
`0x008D365D` has the packed basis in `ECX` and the roll matrix as `B`, so the
node matrix is

```text
M = Ry(45 degrees * phase index) * basis(toward camera)
```

With basis rows `X = up x Z`, `Y` and `Z` toward the camera, and `a` the roll
angle, the rows of M are `cos(a) X - sin(a) Z`, `Y` and
`sin(a) X + cos(a) Z`. Only at phase index 0 does the moon node local +Z point
at the camera. The roll turns the node about the basis Y axis, not about the
view line, so at index 4 its local +Z points away.
`0x007DD840` then converts M to the `rx ry rz` triple given to the node. That
the node setter composes the triple as `0x0062DDC0` does is INFERRED from the
inverse relation. The setter body was not traced.

For a mode 4 sky light (`0x008D3170`) the same builder runs with `eye` equal to
the node position P. Row 2 is `p = normalize(P)`, row 0 is
`normalize(up x p)` and row 1 is `p x row0`, with no roll. The
[orientation page](sun-moon-orientation.md#mode-4-light-path) derives the light
direction `-p` from row 2.

## Cut camera roll and up

CameraObject `+0x38` holds the roll in radians, `+0x3C` the up point, `+0x4C`
the eye and `+0x5C` the interest point. The role names follow the
[cut camera page](cut-camera-ccb.md#evaluation-at-a-frame). The up getter
`0x00A10F20` reaches `0x00A10A80`, which computes

```text
f  = normalize(interest - eye)
u  = normalize(up_point - eye)
up = u rotated about f by (-0.0 - roll)
```

The constant at `0x00F62FA0` is `-0.0`. `u` is not made orthogonal to `f`.
For a level camera a positive roll tips the up vector toward screen left:
looking along -Z, a roll of +90 degrees gives up `(-1, 0, 0)`.

The listener method `0x00A058C0` (slot `+0x28` of table `0x01037A2C`, named
in the [projection section](cut-camera-ccb.md#projection-inputs)) applies a
scheduler transform to the three vectors. It builds R with `0x0062DDC0` from
an angle vector and takes a translation T. Eye and interest become
`p * R + T`. Up becomes `up * R`. Its virtual caller `0x00A059A0` reads T from
`0x00A1C030` and the angles from `0x00A1C040`.

## Camera quake clip

`RaptureCameraQuakeClip` has primary vftable `0x0102DF9C`, object size `0x38`
(factory `0x0063BC70`) and key literals `0x00FBD124` and `0x00FBD5AC`. Its
`BaseClipImpl` vftable is `0x0102DEE4`. Slot 1 `0x00829C00` runs once at begin.
The [clip class census](cut-scheduler-clip-class-census.md) of `client/cut`
has no row for this class. Its use in other schedulers was not surveyed.

| Record offset | Width | Use |
| --- | --- | --- |
| `D+0x03` | u8 | actor ordinal. The actor must be a CharaActor |
| `D+0x10` | u16 | `a`, the strength |
| `D+0x14` | u16 | `b`, the duration |

Slot 1 calls `0x0065FAA0` on that actor with `(a, b)`.

Four gameplay sites call the same routine: `0x007D073D`, `0x007D079F`,
`0x007D0D3E` and `0x007D0DF6`. Each passes `b = 6` and takes `a` from
`0x0065C530`, which returns byte `+0x34` of a record when bit 7 of its byte
`+3` is set and 0 otherwise (`0x008511A0`).

### Start conditions

The routine reads the actor container at CharaActor `+0x118`, the camera at
container `+0x64` and the actor at container `+0xD0`. It returns when the
camera or that actor is null, or when `a` is zero. With `d` the 3D distance
from the clip actor to the camera (both through virtual `+0x88`):

```text
s = a / 10
R = s * 0.5 * 15 + 5          (that is 0.75 * a + 5)
continue only when d < R
```

It then does two things.

First, it calls `0x0065A760` on the container `+0xD0` actor, not on the clip
actor, with `v = trunc(9 * s * (d / 20) + 1)`, taken as the low byte with a
minimum of 1, and with `b`. That method stores `v` at actor `+0x15C`, `b` as a
float at `+0x154` and 0 at `+0x158`, unless the stored value is larger than
`v`. With `b = 0` it stores 0 at `+0x15C`, not `v`. It then calls
`0x007CE780`. What consumes these fields was not traced.

Second, only when `a > 4`, it starts the camera shake through `0x0060E600`
with

```text
A = (a - 4) * 0.002 * (d / 20)      radians
N = b / 5 + 1                       integer division
D = b
```

Both `v` and `A` grow with distance up to the cutoff `R`. This is what the
arithmetic does (`divsd` by 20.0 at `0x0065FB87`, then multiplies).

### Shake law

`0x0060E600` accepts a shake only when `A` is greater than the current camera
`+0x460`. It stores `+0x460 = A`, `+0x464 = N * 2pi`, `+0x468 = 0` and
`+0x46C = D`.

The view builder `0x00617A80` runs the shake while `+0x46C > 0`
(`0x00617C99..0x00617E25`). Each call adds the frame delta to `+0x468` first.
When the elapsed value `t` reaches `D` it clears all four fields. Otherwise

```text
x     = t / D
angle = A * sin(N * 2pi * x) * (1 - x)
view  = view * Rx(angle)
```

The rotation is about the view-space X axis, applied after the view matrix.
The eye and target positions do not move and there is no translation or roll.
A positive angle moves a point ahead of the camera up on screen, so the camera
pitches down first.

The frame delta is `elapsed * 30 / 300000`, as the
[update pipeline](../actor/camera-input-chain.md#update-pipeline-and-command-receiver)
records. With the INFERRED tick rate of 300000 per second, `b = 6` is 0.2 s
with 2 cycles. The arm of the update at `0x006196EA` zeroes `+0x460`, `+0x464`
and `+0x468` when camera `+0x448` bit 0 is set.

## Near and far clip

`RaptureCameraNearFarClip` has vftable `0x01008924`. Slot 1 is `0x0081A150`.
The census counts 39 records of 36 bytes in 19 schedulers.

| Record offset | Width | Use |
| --- | --- | --- |
| `D+0x14` | u32 | pair selector, 0 or 1. Other values do nothing |
| `D+0x18` | u32 | bit 0 applies `+0x1C`, bit 1 applies `+0x20` |
| `D+0x1C` | f32 | first value (near, by name and order) |
| `D+0x20` | f32 | second value (far) |

The target object is the word at container `+0x68`. Its setters store through
the object returned by virtual `+0x18` of its `+0x114` member.

| Selector | First value | Second value | Default used for a negative value |
| --- | --- | --- | --- |
| 0 | `+0x950C4` | `+0x950C8` | target `+0x480`, `+0x484` |
| 1 | `+0x950BC` | `+0x950C0` | target `+0x488`, `+0x48C` |

What each pair controls is on
[near and far view range pairs](view-range-pairs.md). The class vftable keeps the
base slot 3, so the clip end does not restore the values.

## Offset clip

`RaptureCameraOffsetClip` has vftable `0x0100938C`. The census counts 7 records
of 32 bytes in 7 schedulers.

| Record offset | Width | Use |
| --- | --- | --- |
| `D+0x14` | u32 | returned by slot 8 (`0x0081A380`), the end tick |
| `D+0x18` | u8 | 0 writes both vectors, 1 only A, 2 only B |
| `D+0x1C` | u16 | resource index |

Slot 1 (`0x0081A5A0`) opens the resource and binds the curves `tx`, `ty` and
`tz` of the group `CameraOffset`. Slot 2 (`0x0081A530`) samples them at
elapsed ticks divided by the ticks per frame, and `0x0081A400` forms
`v = (tx, ty, tz, 1)`. A vector that the mode does not write is sent as
`(0, 0, 0, 1)`. The setter `0x00832340` stores A at listener `+0xB0` and B at
`+0xC0`. Slot 3 (`0x0081A390`) sends zeroes to both at the clip end.

The listener getter `0x008322C0` returns A and B. Its caller was not traced,
so the pairing of A and B with the eye and the interest point is UNPROVED, as
is the space in which the offset is added.

## Open

- The body of the node angle setter at target vtable `+0x3C`.
- The consumer of the actor fields written by `0x0065A760`.
- The consumer of the offset vectors.
- The meaning of the two near and far pairs.
- The compass handedness of the world +X and +Z axes. The statements above are
  in world coordinates only.
- No live retail session was observed.

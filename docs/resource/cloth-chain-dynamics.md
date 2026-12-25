# Cloth and chain dynamics

This page records how the retail 1.23b client builds and steps the chains used
for secondary bone motion. The reviewed `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, size
15,996,808 bytes and image base `0x00400000`. All results are static. Offsets
are hexadecimal and little-endian in memory.

Class names come from the executable's RTTI. The solver classes are in
`SQEX::CDev::Engine::Phieg::ClothDynamics`. The owning instance is
`Phieg::Controller::Misc::ChainInstance`, vtable `0x010A9664`.

## Summary

- Chains are built from group kind 4 of a PHB resource.
- The solver is position based. It has per-link springs, an optional length
  limit and a list of extra constraints.
- One time unit is 1/30 second. The initial data selects one step per update,
  with the step clamped to 1.
- `chara_bone_physics` enables and disables only groups whose name starts with
  `b_`.
- The installed `client/chara` files hold 700 kind 4 groups in 289 files. All
  700 parse with the record layout below, and all have names that start with
  `b_`.

## Resource and reach

The raw PHB factory, its resource node and the node data getter are described
in [Attribute resource and scene binding](attribute-resource-and-scene-binding.md).
Kind 1 group content is described in
[PHB surface and query fields](phb-surface-and-query-fields.md) and
[PHB branching tree](phb-branching-tree.md). The model's
[resource directory](res-directory-semantics.md) `bped` child is a separate
structure.

A scene object reaches its groups through this path:

1. `0x00A612E0` allocates a `PhysicsController` of 0xB0 bytes when scene object
   `+0xF8` is null, stores it there (`0x00A6134A`) and calls its slot `+0x04`.
   The constructor is `0x00A6C2E0`.
2. The create body `0x00A6CA70` compares the resource node's type chain with
   the value at `0x013655F4`. On a match it passes the node data and the
   `PhysicsInstance` at controller `+0x0C` to `0x00AC0450` (`0x00A6CC22`).
   It then visits child nodes through node `+0x18` and `+0x1C`.
3. `0x00AC0450` creates one instance for each group in the data.

### PHB header

| Offset | Meaning | Read at |
|---|---|---|
| `+0x08` | Version. Accepted range is `0x118` to `0x120` | `0x00AC071F`, `0x00AC0738` |
| `+0x0C` | Byte. Nonzero selects the byte-swapped form, converted by `0x00AC0770` | `0x00AC06E9`, `0x00AC0759` |
| `+0x3C` | Offset of the group offset table, relative to this field | `0x00AC0588` |
| `+0x40` | Group count | `0x00AC04B5` |

Each table entry is an offset relative to the entry itself (`0x00AC0591`).
A group whose byte `+0x0C` is zero is disabled after creation through
`0x00AC95D0`. A nonzero byte takes the calls to `0x00ACA250` and `0x00AC9680`
(`0x00AC0641`).

### Group kinds

`0x00ACA9C0` switches on group `+0x00`.

| Kind | Instance | Size | Constructor |
|---:|---|---:|---|
| 1, 2, 3, 6, 9 | `BaseInstance` | 0x28 | `0x00AC9240` |
| 4 | `ChainInstance` | 0xBC | `0x00ADC280` |
| 5 | none | | |
| 7 | `IKInstance` | 0xF4 | `0x00ACC690` |
| 8 | `ClippingInstance` | 0x48 | `0x00AD8EF0` |

Group `+0x04` is the name offset, relative to that field. Kind 4 is filled by
the builder `0x00ADB960`.

## Record layout

An offset field in these records is relative to the field itself. Lengths and
radii marked "scaled" are multiplied by the float at `PhysicsInstance` `+0x50`.

### Chain group, kind 4

Read in `0x00ADB960`.

| Offset | Meaning |
|---|---|
| `+0x18`, `+0x1C` | Chain records, offset and count, stride 0x44 |
| `+0x20`, `+0x24` | Force list applied to the group, offset and count |
| `+0x28`, `+0x2C` | Constraint list, offset and count |
| `+0x30` | Byte interval. Zero becomes 1 |
| `+0x34`, `+0x38` | Capsule chain records, offset and count, stride 0x70, built by `0x00ADB010` |

### Chain record

Read in `0x00ADA800`. The header is the solver block at `ChainObject` `+0x2C`.

| Offset | Meaning | Header field | Constructor default |
|---|---|---|---:|
| `+0x08`, `+0x0C` | Node records, offset and count, stride 0x24 | | |
| `+0x10`, `+0x14` | Collision list for the whole chain | | |
| `+0x18` | Gravity scale | `+0x14` | 0.35 |
| `+0x1C` | Link stiffness | `+0x18` | 0.5 |
| `+0x20` | Damping | `+0x1C` | 0.4 |
| `+0x24` | Maximum length ratio | `+0x20` | 1.2 |
| `+0x2C` | Extra x and z velocity factor | `+0x24` | 1.0 |
| `+0x30` | Byte. Length limit on | flag 1 | on |
| `+0x31` | Byte. Link spring on | flag 2 | on |
| `+0x32` | Byte. Iteration count | `+0x30`, low 28 bits | 1 |
| `+0x33` | Bit 0 is swept collision, bit 1 keeps velocity in the length limit | flags 4 and 8 | |
| `+0x34` | Maximum speed. Zero or less means no cap | `+0x28` | |
| `+0x38`, `+0x3C` | Link records, offset and count, stride 0x20 | | |
| `+0x40` | Optional sub-table of 0x34-byte entries, applied by `0x00E1C8D0` | | |

The flag numbers are mask values in header `+0x2C`. The defaults are written at
`0x00E1D3F2` to `0x00E1D457`.

### Node record

One node makes one particle. The particle stride is 0x90.

| Offset | Meaning | Particle field |
|---|---|---|
| `+0x00` | Joint name offset | |
| `+0x04`, `+0x08` | Collision list for this node | |
| `+0x0C`, `+0x10` | Force list for this node | |
| `+0x14` | Radius, scaled | `+0x4C` |
| `+0x18` | Wind factor | `+0x48` |
| `+0x1C` | Force factor | `+0x44` |
| `+0x20` | Flags. Bit 0 exempts the particle from collision | `+0x54` |

### Link record

| Offset | Meaning | Particle field |
|---|---|---|
| `+0x00` | Vector, used when flag bit 0 is set | `+0x60` |
| `+0x0C` | Flags. Bit 0 sets particle mask 1, bit 1 sets mask 4 | `+0x80` |
| `+0x10` | Signed 16-bit parent index | `+0x8A` |
| `+0x14` | Rest length, scaled, used when flag bit 2 is set. Only a positive value is stored, and it sets particle mask 8 of `+0x80` | `+0x84` |
| `+0x18` | Optional offset to a quaternion and a vector, stored by `0x00E1C880` | |

A node at or past the link count uses the previous node as its parent. Node 0
has parent -1.

### Constraint record

The type is the unsigned 16-bit value at `+0x08`, dispatched in `0x00ADB960`
from `0x00ADBF44` to `0x00ADC0D2`. Type 0 is ignored. Another unknown type
logs the message at `0x010A95E4`.

| Type | Name | Fields |
|---:|---|---|
| 1 | Pin | `+0x0C` chain, `+0x0E` particle, `+0x10` joint name offset, `+0x14` local anchor |
| 2 | Spring | `+0x0C`, `+0x0E` and `+0x10`, `+0x12` chain and particle pairs, `+0x14` rest length (scaled), `+0x18` stiffness |
| 3 | Nail | As pin, then `+0x20` rest length (scaled) and `+0x24` stiffness |

### Force record

Read in `0x00E35CA0`. `+0x08` is a joint name offset and byte `+0x0C` is the
type.

| Type | Force | Fields |
|---:|---|---|
| 1 | Gravity | Vector `+0x10` times scalar `+0x1C` |
| 2 | Wind | Per axis: base `+0x10`, amplitude `+0x1C`, period `+0x28`, phase `+0x34`. Base and amplitude are multiplied by `+0x44`. `+0x40` is also read, and its use was not traced |
| 3 | External | Vector `+0x10` times scalar `+0x1C` |

### Collision record

Read in `0x00AC0FE0`. Its jump table is at `0x00AC3508`. `+0x08` is a joint
name offset.

| Kind | Primitive | Selector |
|---:|---|---|
| 1 | Sphere or inside sphere | Byte `+0x38`. Nonzero selects inside |
| 3 | Capsule or inside capsule | Byte `+0x3C`. Nonzero selects inside |
| 5 | Ellipsoid or inside ellipsoid | Byte `+0x40`. Nonzero selects inside |
| 7 | Plane or lock plane | Byte `+0x34` bit 0. Set selects lock plane |
| 8 | Lock plane | |
| 11 | Capsule or inside capsule with a second joint at `+0x28` | Byte `+0x48` bit 0. Set selects inside |
| 12 | Three-point plane, joints at `+0x08`, `+0x28`, `+0x38` | |

Other kinds from 1 to 12 return no collision. For the sphere, `+0x28` is the
scaled radius, `+0x2C` friction, `+0x30` response factor and `+0x34` response
mode. For the capsule of kind 3 the last three fields are at `+0x30`, `+0x34`
and `+0x38`.

## Simulation step

### Time

`0x00AC8E00` multiplies an integer tick count by the float at `0x010A8FDC`,
which is 1/300000. This gives seconds when a tick is 1/300000 second. The task
constructor `0x0060DC80` binds this function to the task named
`UPDATE_MODELS_PHYSICS`. It binds the task named `UPDATE_CLOTH_PHYSICS` to
`0x00AC8E30`, which returns at once.

`ChainInstance` slot `+0x28`, `0x00ADA660`, does the chain update. It returns
early when bit 0 of scene byte `+0xC0` is set. It steps the solver only when
instance byte `+0xAF` is nonzero. It computes:

```text
frames = PhysicsInstance[+0x54] * seconds * 30
```

Instance byte `+0xB0` then selects one of two rules.

| `+0xB0` | Step size `dt` | Steps per update |
|---|---|---|
| Nonzero | `min(frames, 1)` | 1 |
| Zero | `interval * frames / n` | `n = trunc(frames + 0.95)` when `frames >= 1.1`, otherwise 1 |

The builder copies `+0xB0` from the global byte at `0x012F9124`
(`0x00ADBA78`). Its value in the file is 1, so the single-step rule is the
initial state. No other direct reference to that address was found. The
interval has no effect on `dt` under the single-step rule. Under the other rule
`dt` and `n` are computed only when the counter at `+0xAD` is 0. The counter
wraps at the interval, and `n` is 1 on the updates between.

A paused instance (`+0x24` bit 2) runs one pass with `dt` 0. Joint output is
requested only on the last step of an update, and only when instance byte
`+0xAE` is nonzero.

### Order inside one step

Each step first calls `0x00E1AC40`. This advances the force clocks and then
runs the constraint pre-step, which is where spring constraints act. Next
`0x00E1AD00` steps each chain. An ordinary chain uses `0x00E1CDF0`.

`0x00E1CDF0` updates the collision and constraint anchors once. It then repeats
the following list. The repeat count is the signed low 28 bits of header
`+0x30`, with a default of 1.

1. Add gravity, wind and external forces to each particle's accumulator.
2. Add the particle velocity to the accumulator (`0x00E1D01D`).
3. Apply the link springs (`0x00E1D820`).
4. Apply pin and nail constraints, one pass in list order (`0x00E1D052`).
5. Integrate (`0x00E1D910`).
6. Apply the length limit (`0x00E1D9A0`).
7. Compute the new velocity (`0x00E1DAF0`).
8. Resolve collisions, one pass in list order (`0x00E1D09E`).
9. Store the previous positions (`0x00E1D500`).

Collisions are resolved after the velocity is computed.

### Integration and damping

Fixed particles (particle `+0x80` bit 4) are skipped in steps 3, 5, 6 and 7
and by gravity and external forces.

```text
position += dt * friction_factor * accumulator
sum       = velocity + (position - previous) / dt
velocity  = sum * 0.5 * (1 - damping)
```

The first line is `0x00E1D910` and the others are `0x00E1DAF0`. The quotient is
zero when `dt` is not positive. When `sum` is longer than the old velocity, the
x and z results are also multiplied by header `+0x24`. When the maximum speed
is positive, the velocity length is capped at `dt * maximum speed`.

The friction factor is particle `+0x40`. A contact sets it to `1 - friction`.
`0x00E1D500` then raises it by 0.3 each iteration, up to 1.

### Gravity and wind

The builder adds a default gravity of (0, -1, 0) from `0x00E360E0` to every
chain unless scene byte `+0xC0` bit 6 is set (`0x00ADBCAD`). The solver
multiplies it by the header gravity scale, the particle force factor and
particle `+0x70` (`0x00E1C1B0`). The integrator sets that last field to 1.

Wind is evaluated per axis in `0x00E25E40`:

```text
angle = (clock / period + phase + offset) * pi / 180
wind  = (f(angle) * amplitude + base) * strength
```

`f` is the math routine at `0x00DC43FF`. Its table-driven reduction and its use
here fit a sine. That identity is an inference. The clock advances by `dt` in
`0x00E25AE0`.

`0x00E1C270` applies the wind to a chain. For each particle it projects the
wind minus the particle velocity on a direction derived from the wind and the
adjacent links. It adds the projection, times the particle wind factor, to the
accumulator. Wind shorter than 0.01 adds nothing.

## Constraints

Positions in the spring and nail formulas are the previous positions.

| Constraint | Function | Effect |
|---|---|---|
| Pin | `0x00E20610` | Sets the particle position to the anchor and clears its accumulator |
| Nail | `0x00E20BA0` | Adds `(rest - distance) * stiffness` along the line from anchor to particle. Only the particle moves |
| Spring | `0x00E20F00` | Adds equal and opposite corrections of `(rest - distance) * stiffness * min(dt, 1)^2` to two particles. The two can be in different chains |
| Link spring | `0x00E1D820` | Same form between a particle and its parent, without the `dt` term. Uses the header stiffness |
| Length limit | `0x00E1D9A0` | When the distance to the parent exceeds `ratio * rest`, moves the child to that distance. The parent does not move |

`0x00E1D130` marks a pinned particle as fixed and sets its collision exemption
bit. The pin anchor is the joint matrix applied to the local anchor
(`0x00E206B0`). The nail anchor is computed the same way in `0x00E20AA0`,
which also keeps the previous anchor. The nail uses the previous anchor once
one exists.

The nail and spring act in both directions. They push when the distance is
shorter than the rest length and pull when it is longer. The length limit only
shortens. With flag 8 clear and `dt` positive it also subtracts
`excess / dt` along the link from the child velocity.

The link spring and the length limit are chain properties, not constraint
records.

## Collision response

Every primitive has a resolver in vtable slot `+0x08`. All resolvers except the
lock plane use these fields:

| Offset | Meaning |
|---|---|
| `+0x08` | Response mode |
| `+0x10` | Friction. The particle friction factor becomes `1 - friction` on contact |
| `+0x14` | Response factor |

In mode 0 the full push is added to the position and the push times the
response factor is added to the velocity. In mode 1 the push times the response
factor is added to the position and the velocity is unchanged.

| Primitive | Resolver | Push |
|---|---|---|
| Sphere | `0x00E19F40` | Out along the line from the center, to sphere radius plus particle radius |
| Capsule | `0x00E17AE0` | Out from the closest point on the segment, to capsule radius plus particle radius |
| Inside sphere | `0x00E18FE0` | In toward the center, to sphere radius minus particle radius |
| Inside capsule | `0x00E17330` | In toward the segment, to capsule radius minus particle radius |
| Ellipsoid | `0x00E16A50` | Out in unit-sphere space, to `1 + r` |
| Inside ellipsoid | `0x00E16080` | In within unit-sphere space, to `1 - r` |
| Plane | `0x00E15780` | Along the normal when the particle is behind the plane offset by its radius. The depth is multiplied by 1.05 |
| Three-point plane | `0x00E143D0` | As plane |
| Lock plane | `0x00E14E70` | Projects the particle onto the plane from either side |

For the ellipsoids, `r` is the particle radius divided by the mean length of
the three axes of the matrix at `+0x60`. The position is taken to unit-sphere
space with the inverse of that matrix.

The lock plane ignores the particle radius, the friction and the velocity.

A particle with bit 0 of `+0x54` set is skipped. The sphere and capsule apply
that test only when they resolve the whole chain, not when they are attached to
one node (`0x00E1A00F`, `0x00E17BDE`).

The sphere and capsule also have a swept test. It uses the previous and current
positions of both the particle and the primitive (`0x00E294D0` and
`0x00E29CC0`). It runs only when chain flag 4 is set and the response mode is
0. The capsule resolver turns it off for capsule chains (`0x00E17B4E`).

## The bone physics setting

`chara_bone_physics` (`0x00F8D268`) is registered at `0x004C6487` as entry 2 of
configuration group 4. The value is held at `0x012C5E20`, written at
`0x00613F41`. Its value in the file is 1.

`0x007D1320` compares that value with bit 2 of the character sub-object at
`+0x2830`. On a difference it calls:

- Off: character slot `+0x1D8`, `0x0065BB60`, which disables groups.
- On: slot `+0x1DC`, `0x0065BB80`, which enables groups. It then requests seven
  resets and calls slot `+0x1E0`, `0x0065BBA0`, with 1.0.

Bit 2 is updated only when the called slot succeeds. All three slots reach
`0x007D1500`. That loop acts only on groups whose name starts with `b_`
(`0x007D157A` to `0x007D1583`). It does not test the group kind. A chain group
without that prefix would not be changed by this setting. No installed chain
group lacks it. The loop also returns without action when bit 1 of the
sub-object flags is clear.

Another path, `0x0065A5E0`, disables five groups by name: `y_hara`, `y_ude_r`,
`y_ude_l`, `y_asi_r` and `y_asi_l`. It does not read the setting.

## Reset

`ChainInstance` slot `+0x24`, `0x00ADC220`, is the reset. It rebuilds the
instance from its record, restores the enabled or disabled state and runs
warm-up updates. `0x00AD6550` uses a 1/30 second step for those. The argument
1.0 gives 30 updates.

A reset request stores a count in bits 3 to 5 of the sub-object flags.
`0x007D1460` copies it to one byte for each enabled `b_` group and clears the
byte of each disabled one. While the count is nonzero, `0x007D1320` calls slot
`+0x1E0` with 1.0 and lowers the count. It clears the count when bit 2, the
applied setting, is clear. Each call lowers each nonzero group byte and calls
the reset slot of that group when the group is enabled.

| Request | Rule |
|---|---|
| `0x007D1610` | Adds to the count, up to 7 |
| `0x007D1650` | Sets the count, or 7 when `0x0065A580` returns true |

Requests were read at these sites. The list may be incomplete.

- `0x007D1383`, when the setting turns on.
- `0x0065CABF`, `0x0065CB59` and `0x0065CC30`, each only when the
  function's second stack argument is nonzero.
- `0x00660D5E`, when the computed distance between a new vector and the stored
  one is above zero.
- `0x00666A10`. The condition for reaching this site was not traced.

The game events behind the last five sites are not established.

## Installed file check

The installed client keeps PHB data in two trees.

### `data`

This tree has 140,180 files. The leading signature of every file was read.
There are 5,203 standalone `SEDBPHB` files. Each has version `0x120` and one
group of kind 1.

Every other file was searched for the bytes `SEDBPHB`, except files with a
`GTEX` or `SEDBSSCF` signature. No embedded copy was found. The search included
all 9,970 `SEDBRES` files. Compressed or encoded content was not decoded.

### `client`

All 51,784 files were searched for the same bytes. There are 820 embedded blocks
in 689 files, all under `client/chara`. Their groups are 700 of kind 4, 255 of
kind 7 and 336 of kind 8. The kind 7 groups are described in
[Foot fixation, foot placement and hip IK](../actor/foot-placement-and-hip-ik.md).

The kind 4 groups are in 289 files, 637 groups under `pc` and 63 under `mon`.
The chain, node, link, constraint, force and collision lists were followed for
all 700. The capsule chain records and the 0x34-byte entries were not. No read
left the file data, every node joint name was printable text, and every parent
index was in range.

| Field | Values found |
|---|---|
| Group byte `+0x0C` | 1 in all 700 |
| Interval | 1 in 699 groups, 2 in one |
| Chains per group | 0 to 8, 965 in total |
| Capsule chain records | 0 in 680 groups, 1 in 20 |
| Group force list | Empty in all 700 |
| Constraints | 1,013 pin, 96 spring, 445 nail |
| Nodes per chain | 2 in 872 chains, 3 in 74, 4 in 19 |
| Gravity scale, damping | Vary by chain |
| Link stiffness | 0.5 in 963 chains, 0.3 and 0.2 in one each |
| Maximum length ratio, extra x and z factor | 1.0 in every chain |
| Length limit, link spring, iteration count | 1 in every chain |
| Byte `+0x33` | 2 in 513 chains, 0 in 452. Swept collision is never set |
| Chain `+0x28` and maximum speed | 0 in every chain |
| Node force factor, node flags | 1.0 and 0 in every node |
| Node forces | 530 external, 1 gravity, no wind |
| Collisions, node lists | Kinds 1 (1,284), 3 (19), 7 (582), 11 (88) and 12 (84) |
| Collisions, chain lists | Kinds 1 (49) and 7 (376) |

## Evidence boundary

The control flow, offsets and constants above were read from capstone
disassembly of the pinned executable. The installed file counts were read from
the files. Ghidra 12.1.4 decompilation was used for
navigation. Class names were resolved from vtable RTTI locators.

Observed: the record reads, step order, formulas, resolver behavior, setting
path and reset path. Inferred: the descriptive field names, and the sine
identity of `0x00DC43FF`.

Not established:

- the capsule chain step `0x00E1F370` and the 0x70-byte capsule chain record
- how solved positions are written back to joints
- the use of the 0x34-byte sub-table entries and chain record `+0x28`
- which resource load brings each embedded block to the scene object at run time
- live behavior, since the client was not run

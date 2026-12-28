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
- Particles are in world space. The result is written as a joint rotation that
  aims each link's parent joint at the child particle.
- The installed `client/chara` files hold 700 kind 4 groups in 289 files. All
  700 parse with the record layout below, and all have names that start with
  `b_`.
- A [capsule chain](#capsule-chains) is a net of particles with its own record,
  step and writer. The front apron group `b_base_maedare` and the skirts of
  `m910` and `m911` use it.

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
| `+0x34`, `+0x38` | Capsule chain records, offset and count, stride 0x70, built by `0x00ADB010`. See [Capsule chains](#capsule-chains) |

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
| `+0x40` | Optional sub-table of 0x34-byte cone limit entries, applied by `0x00E1C8D0`. See [Twist and cone limit](#twist-and-cone-limit) | | |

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
| `+0x00` | Vector in joint space, used when flag bit 0 is set. See [Seeds](#seeds) | `+0x60` |
| `+0x0C` | Flags. Bit 0 sets particle mask 1, bit 1 sets mask 4 | `+0x80` |
| `+0x10` | Signed 16-bit parent index | `+0x8A` |
| `+0x14` | Rest length, scaled, used when flag bit 2 is set. Only a positive value is stored, and it sets particle mask 8 of `+0x80` | `+0x84` |
| `+0x18` | Optional offset to the rest block, a quaternion (x, y, z, w) and a vector, stored by `0x00E1C880`. See [Rest data](#rest-data) | |

A node at or past the link count uses the previous node as its parent. Node 0
has parent -1.

### Constraint record

The type is the unsigned 16-bit value at `+0x08`, dispatched in `0x00ADB960`
from `0x00ADBF44` to `0x00ADC0D2`. Type 0 is ignored. Another unknown type
logs the message at `0x010A95E4`. Chain indices count the ordinary chains
first, then the capsule chains.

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

STATIC. The kind 3 capsule has its center at `+0x10`, rotation angles in radians
at `+0x1C`, scaled radius at `+0x28` and scaled axis length at `+0x2C`. Its two
end centers lie half the length either way along the rotated local Y axis. Both
follow the joint at `+0x08` (`0x00E177F0`, `0x00E178B0`, `0x00E17920`).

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
`0x00E1AD00` steps each chain. An ordinary chain uses `0x00E1CDF0`. A capsule
chain uses `0x00E1F370`, whose order is in [Capsule step](#capsule-step).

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

In an ordinary chain, `0x00E1D130` marks a pinned particle as fixed and sets
its collision exemption bit. The pin anchor is the joint matrix applied to the
local anchor (`0x00E206B0`). The nail anchor is computed the same way in
`0x00E20AA0`, which also keeps the previous anchor. The nail uses the previous
anchor once one exists.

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

STATIC. When the distance to the center is below 0.00001, the sphere resolver
pushes along +Y and uses 0.01 as the distance. The capsule resolver has no zero
test before its division at `0x00E17CA3`.

The lock plane ignores the particle radius, the friction and the velocity.

A particle with bit 0 of `+0x54` set is skipped. The sphere and capsule apply
that test only when they resolve the whole chain, not when they are attached to
one node (`0x00E1A00F`, `0x00E17BDE`).

The sphere and capsule also have a swept test. It uses the previous and current
positions of both the particle and the primitive (`0x00E294D0` and
`0x00E29CC0`). It runs only when chain flag 4 is set and the response mode is
0. The capsule resolver turns it off for capsule chains (`0x00E17B4E`).

## Joint output

The labels in this section are STATIC unless a sentence says otherwise.
Formulas use row vectors.

### Writer and joint interface

The writer is `ChainEnvelopeOperator`, vtable `0x0113D0C4`, constructor
`0x00E21530`. The chain reader `0x00ADA800` allocates one of 0x14 bytes for each
ordinary chain.

| Offset | Meaning | Value |
|---|---|---|
| `+0x04` | Joint interface | |
| `+0x08` | Hierarchical flag | 1 |
| `+0x0C` | Weight | 1.0 |
| `+0x10` | Enable | 1 |

`0x00E1AD00` steps a chain. For an ordinary chain, when joint output is
requested, it then calls `0x00E1BBF0`, which stores the weight and runs the
write body `0x00E22390`.

The joint interface at `ChainInstance` `+0x30` is
`CDevJointObjectProxy<CharacterSkeletonNode>`, vtable `0x0109DED4`.

| Slot | Action |
|---|---|
| `+0x0C` | Joint index by name |
| `+0x18` | Parent joint |
| `+0x1C` | Joint matrix, after refreshing dirty ancestors |
| `+0x28` | Current local matrix without scale |
| `+0x2C` | Stores a local rotation and translation, and marks the joint and its descendants dirty |
| `+0x34` | Refreshes one subtree |
| `+0x38` | Refreshes every dirty joint |

The pose is written through slot `+0x2C`. The guarded call at `0x00ADA7ED` is
slot `+0x38`, which only recomputes joint outputs. The instance loop
`0x00AC9880` calls that slot again after all groups.

### Space

Slot `+0x1C` returns the joint record at skeleton `+0x44`, stride 0xA0,
multiplied by the skeleton matrix (`0x00A6D6B1`, `0x0061D050`). That matrix is a
[copy of the Drawable placement](../actor/nameplate-layout-and-attachment.md#from-joint-space-to-the-nameplate-input).
Particles are therefore in world space. Pin and nail anchors use the same slot,
so actor translation and turning reach the solver through the anchors. There
is no separate inertia term.

### Seeds

The constructor places each particle at its joint's world position. When link
flag bit 0 is set, it uses the link vector times the joint's world matrix
instead. Current and previous positions are equal, and velocity and accumulator
are zero. A particle with a stored rest length is then moved along the line
from its parent to that length. Otherwise the seeded distance becomes the rest
length (`0x00E1BFA0`, `0x00E1C840`).

### Driven joint

The writer visits particles 0 to n-2 and handles the link from particle i to
particle i+1. It writes the joint of the parent node of particle i+1. A child
particle never drives its own joint through that link. The last node's joint is
not written when the chain has more than one node or when node 0 is pinned. A
link whose child particle has mask 4 is skipped.

### Rest data

Each driven joint has a rest rotation and a rest direction. The rest block at
`+0x18` of the parent node's own link record supplies them as its quaternion and
its vector. The block on the last node's record is therefore not used for a link.

Without the block, `0x00E21530` captures both at construction. The rest rotation
is the driven joint's current local rotation. The rest direction is the
normalized vector from its particle to the next particle, in the space of the
driven joint's skeleton parent (`0x00E21791`, `0x00E21983`).

### Rotation

`P` is the world matrix of the driven joint's skeleton parent, `O` the aim
origin and `C` the child particle.

```text
direction      = normalize((C - O) * rotation(inverse(P)))
aim            = shortest_arc(rest_direction, direction)
local_rotation = rest_rotation * aim
```

The rest rotation applies first, and the aim is in the space of the skeleton
parent. The animated local rotation is not an input at weight 1. The shortest
arc is `0x00AD30C0`. For exactly opposite vectors its axis is zero and it
returns a negated identity, not a half turn.

### Translation and scale

`O` is normally the joint's world position. For an unpinned node 0 it is the
position of particle 0. For any other parent particle that itself has a link
vector, `O` is that vector times the joint's current world matrix, read before
the joint is written (`0x00E22836`).

A pinned node 0 keeps the joint's current local translation. Later nodes keep
theirs as well. A joint that is a direct skeleton child continues from the
parent just written, and any other joint keeps its current world position. Only
an unpinned node 0 writes a translation, taken from particle 0 through the
inverse parent matrix. No scale is written.

### Weight

The instance weight `+0x14` is passed to every chain.

| Weight | Result |
|---|---|
| 0 | Nothing is written |
| 1 | The solved rotation is written |
| Other | The current and solved local rotations are blended as quaternions along the shorter side and normalized (`0x00E23310`, `0x00E23230`) |

The blend covers the rotation only. With the hierarchical flag set, a translation
from an unpinned node 0 is written without blending (`0x00E23141`). An enabled
group is loaded with duration 0, so its weight is 1.0 at once. The bone physics
setting also uses duration 0. A timed change follows a linear curve or one of two
quadratic curves in `0x00AD6210`.

### Twist and cone limit

Up to four child particles with mask 4 supply a twist. Their angles about the
rest direction are averaged and applied as a rotation about that direction
before the aim.

A particle with an entry in the 0x34-byte sub-table has its child moved back
inside two direction limits. The moved position is written back to the particle
(`0x00E1B5E0`, `0x00E25590`, `0x00E1BED0`).

MEASURED. No installed chain reaches either path. See the
[installed file check](#installed-file-check).

### Frame order

The priorities are those of the
[frame task phase table](../script/frame-task-phase-table.md#update-rows).

| Priority | Work |
|---:|---|
| 184 | `0x00A6E810` samples motion, then copies the Drawable placement into the skeleton matrix through `0x00C39B20` |
| 190 | Updates matrices |
| 402 | `UPDATE_MODELS_PHYSICS` steps every `PhysicsInstance` through `0x00AC8D50` and `0x00AC8B80` |
| 403 | Runs the queued resets |
| 409 | Modifies joints |

The pass at 184 needs an active controller and a positive time step. Its
placement copy is skipped when `MotionController` dword `+0x5D4` has bit 2 set
and bit 3 clear. The pass at 402 needs a positive time step and bits 4 and 8 of
scene dword `+0xC0` clear.

A per-model update at 194 is enrolled only when bit 4 of that dword is set
(`0x00A61CE2`). The scene constructor clears the dword at `0x0060DE08`.
INFERRED: the client uses the route at 402. Byte-pattern scans found no code
that sets the bit, but a write through another instruction form is not excluded.

Within one character, one loop runs all groups in instance order, including
kinds 4, 7 and 8 (`0x00ACA730`). Each chain is stepped and written before the
next chain of its group is stepped, so later chains read joints already moved
by earlier ones. MEASURED: all 27 skeleton files with chain groups store their
IK blocks first, then the chain block, then the clipping block. INFERRED:
look-at and foot IK run before the chains, so hair and cloth follow the turned
head. This assumes that resource nodes are visited in file order.

INFERRED: a frame draws the pose finished by the previous update.
`0x00A404C0` rewrites the joint output records, the
[draw route](skeleton-output-float4-submission.md) submits three rows of each
from output `+0x40`, and draw rows run before update rows in a frame.

## Capsule chains

A capsule chain is a net of particles joined by two kinds of link. The first
links in its list are primary links, which form columns and drive joints. The
rest are cross links, which only tie particles together. Unless a sentence says
otherwise, this section is STATIC.

`0x00E1AD00` tests object `+0x04`. The value 0 is an ordinary chain and 4 is a
`CapsuleChainObject`, vtable `0x0113CF54`. The capsule step `0x00E1F370` takes
the same [`dt`](#time). When joint output is requested, `0x00E1E3A0` stores the
weight, unless it is negative, and runs the
[capsule writer](#capsule-writer). The capsule chains of a
group are built after its ordinary chains and added to the same list.

### Capsule chain record

The record has stride 0x70 and is read in `0x00ADB010`. Offset fields and
"scaled" have the meaning given in [Record layout](#record-layout).

| Offset | Meaning |
|---|---|
| `+0x08`, `+0x0C` | Node records, offset and count, stride 0x40 |
| `+0x10`, `+0x14` | Link records, offset and count, stride 0x24 |
| `+0x18` | Primary link count |
| `+0x1C`, `+0x20` | Collision list for the whole chain |
| `+0x24` | Gravity scale |
| `+0x28` | Link stiffness |
| `+0x2C` | Damping |
| `+0x30` | Maximum length ratio |
| `+0x34` | Extra x and z velocity factor |
| `+0x38`, `+0x39` | Bytes. Length limit on, link spring on |
| `+0x3A` | Byte. Iteration count |
| `+0x3B` | Bit 0 is swept collision, bit 1 keeps velocity in the length limit |
| `+0x3C` | Maximum speed. Zero or less means no cap |
| `+0x40` | Stiffness of the extra pair springs |
| `+0x44`, `+0x48` | Pair spring list, offset and u16 count. A pair is two u16 particle indices, so the pair count is half |
| `+0x4C`, `+0x50` | Cone limit entries, offset and count, stride 0x34 |

The builder does not read `+0x00`, `+0x04` or `+0x54` to `+0x6F`.

Node record:

| Offset | Meaning |
|---|---|
| `+0x00` to `+0x1C` | As in the ordinary [node record](#node-record) |
| `+0x20` | Collision flags |
| `+0x24` | Offset vector in joint space, used when byte `+0x30` is nonzero |
| `+0x34` | Optional offset to the rest block, a quaternion (x, y, z, w) and a direction vector |

Link record:

| Offset | Meaning |
|---|---|
| `+0x00`, `+0x04` | Parent and child particle |
| `+0x08` | Link radius, scaled |
| `+0x0C` | Bit 0 exempts the link from whole-chain collisions |
| `+0x10` | Length added to a seeded rest length, scaled |
| `+0x14` | Bit 0 marks a twist link, bit 1 turns off the length limit for the link, bit 2 selects the stored rest length |
| `+0x18` | Rest length, scaled, used only when positive |

Link `+0x1C` and `+0x20` are not read. Without a stored rest length, `0x00E1E860`
uses the seeded distance plus the `+0x10` value, with a floor of 0.00001.

The operator constructor `0x00E23A80` [seeds](#seeds) particles as for an
ordinary chain, with the node's offset vector in place of the link vector. It
does not move a seed to its stored rest length. The length limit shortens a
seed that is too far away in the first step. Only the link springs push out one
that is too close, over several steps.

### Capsule step

`0x00E1F370` updates the collision shapes and then the constraint anchors once.
Each iteration then does the following.

1. Add gravity and external forces to each accumulator. Wind is skipped
   (`0x00E1F44C`).
2. Add the velocity to the accumulator.
3. Apply the springs (`0x00E1FDA0`).
4. Apply pin and nail constraints in list order.
5. Integrate (`0x00E1FFD0`).
6. Apply the length limit (`0x00E20050`).
7. Compute the new velocity (`0x00E202C0`).
8. Resolve link collisions for the whole collision list.
9. Resolve particle collisions for the whole collision list.
10. Return every pinned particle to its anchor (`0x00E1FF70`).
11. Apply the length limit again.
12. Store the previous positions and raise the friction factor by 0.3, up to 1
    (`0x00E1FC30`).

Gravity, integration, the nail and the link spring formula are those of the
ordinary chain. The springs act on primary and cross links in list order, when
the distance is above 0.00001. The velocity differs, because the displacement is
not divided by `dt`:

```text
sum      = velocity + (position - previous)
velocity = sum * 0.5 * (1 - damping)
```

The extra x and z factor and the speed cap apply as in
[Integration and damping](#integration-and-damping).

A pin sets the particle's fixed bit, particle `+0x88` bit 1 (`0x00E1F720`). It
does not set the collision exemption that an ordinary pin sets. A collision can
therefore push a pinned particle in step 9, and step 10 puts it back.

### Capsule length limit

`0x00E20050` handles the cross links first and then the primary links, each in
list order. The limit is `max(rest * ratio, 0.00001)`. Links are only shortened,
and a pinned particle is never moved.

| Link | Particles moved |
|---|---|
| Primary | The child only, to the limit distance from its parent |
| Cross, both ends free | Both, placed symmetrically about their midpoint |
| Cross, one end pinned | The free end only |

When the keep-velocity bit is clear, the removed excess vector is taken out of
the velocity without a division by `dt`. A primary child loses all of it, as does
the free end of a cross link with one end pinned. When both ends of a cross link
are free, each loses half.

### Capsule collisions

A collision attached to a node acts in step 8 on the primary link whose child is
that node, and in step 9 on the node's particle. When the node is no primary
child, step 8 skips it. A collision on the whole chain acts on every link, cross
links first, and then on every particle.

The link tests are `0x00E194A0` for a sphere and `0x00E18060` for a capsule. They
take the closest point on the link segment to the sphere center, or the closest
points of the two segments. The link is pushed along the line from the shape
point to the link point until the distance is link radius plus shape radius.

- For a primary link the full push goes to the child only. Contact exactly at
  the parent end gives no push.
- For a cross link the full push goes to both ends.
- At zero distance the push is along +Y, with 0.1 used as the distance.

The code divides a primary push by the cosine between the link and the line from
the parent to the contact point. It gives no push below 0.01 and clamps the
cosine to at least 0.4. Without the swept test the contact point is on the link,
so the cosine is 1 and the division changes nothing.

The response modes and the friction factor are those of
[Collision response](#collision-response).

### Capsule writer

The writer is `CapsuleChainEnvelopeOperator`, vtable `0x0113D0E0`, body
`0x00E24860`. It visits the primary links in list order and writes the joint of
each link's parent node through slot `+0x2C`. Cross links write nothing.

The [rotation](#rotation) formula is that of the ordinary writer. `C` is the
child particle, or the average of the child particles when several primary links
share a parent. `P` is read after the earlier writes. The rest data comes from
the parent node's rest block. Without the block, the constructor captures it as
in [Rest data](#rest-data).

When the parent node is pinned or is the child of a primary link, `O` is the
joint's current world position plus the node's rotated offset vector, if it has
one. The joint then keeps its current local translation. Otherwise `O` is the
parent particle, which also supplies the translation.

Weight 0 writes nothing. A weight below 1 blends as in [Weight](#weight). A
weight of 1 or more writes the solved rotation without a blend (`0x00E253C1`),
while the ordinary writer blends at any weight other than 0 and 1. A joint with
index -1 is skipped, as is one whose inverse parent matrix has a sum of squares
above 1e10.

### Installed capsule chains

MEASURED. 20 groups under `client/chara` hold one capsule chain record each. The
[file table](#client) names their skeletons. All 20 records share these values:

| Field | Value |
|---|---|
| Length limit, link spring, iteration count | 1 |
| Link stiffness | 0.5 |
| Maximum length ratio, extra x and z factor | 1.0 |
| Maximum speed | 0 |
| Pair springs, cone limit entries, swept bit | None |
| Link `+0x14` | 4, the stored rest length only |
| Link `+0x0C`, `+0x10` | 0 |
| Node wind factor, force factor, flags | 1.0, 1.0 and 0 |

No installed record therefore reaches the twist, cone limit, pair spring, swept
or speed cap paths.

MEASURED. In all 20 records every primary parent and every primary child is
unique, so the averaging case does not occur. The column roots are exactly the
pinned nodes, each pin names its own node's joint with a zero anchor, and
parents precede their children in link order. Each tip names the same joint as
its parent and has an offset vector as long as its rest length. No other node
has one. All 68 primary links have a unit rest direction. In the 48 that name
one joint at both ends, it equals the local X axis turned by the rest quaternion
within 0.001, in the row-vector form.

| | `b_base_maedare` | `b_base_skirt` |
|---|---|---|
| Records | 18 | 2 |
| Nodes, primary links, cross links | 4, 2, 1 | 22, 16, 8 |
| Gravity scale | 0.045, or 0.046 in `c009` | 0.03 |
| Damping | 0.11 | 0.12 |
| Keep-velocity bit | Clear | Set |
| Pinned roots | Nodes 0 and 2 | Nodes 0, 4, 8, 12, 16 and 19 |
| Nails | Nodes 1 and 3, to `j_asi_b_r` and `j_asi_b_l`, rest 0, stiffness 0.1 | None |
| External forces | None | One of strength 0.04 on every unpinned node |
| Collisions | One sphere on each tip, on `j_asi_a_r` or `j_asi_a_l`, radius 1.5, response 0.5 | Four capsules on the whole chain, on `j_asi_a_l`, `j_asi_a_r`, `j_asi_c_l` and `j_asi_c_r`, response 0.3 |

Every collision is an outside shape with friction 0 and mode 0.

MEASURED. In `b_base_maedare`, nodes 0 and 1 name `j_maedare_r` and nodes 2 and
3 name `j_maedare_l`. The primary links are 0 to 1 and 2 to 3, and the cross
link is 1 to 3. In `c001` their rest lengths are 0.35, 0.35 and 0.19, and the
tip offset is (0.35, 0, 0). The link radius is 0.03. The node radii are 0.03,
0.03, 0.05 and 0.03. Nodes 0 and 2 have the rest quaternion (0, 0, 0.1074,
0.99422) and the rest direction (0.97693, 0.21356, 0).

MEASURED. In `b_base_skirt` the roots, in node order, are `j_skirt_a_a_l`,
`j_skirt_e_a_l`, `j_skirt_e_a_r`, `j_skirt_a_a_r`, `j_skirt_d_a_l` and
`j_skirt_d_a_r`. The first four columns have three links and the last two have
two. All radii are 0.05. The capsules turn by 1.5708 about Z, so their axes lie
along the joint's local X.

MEASURED. A byte search found `j_maedare_r` or `j_maedare_l` in 1,300 model
files under `client/chara`: 320 `top_mdl`, 24 `dwn_mdl` and 956 `pch_mdl`. It
found `j_skirt_a_a_l` in one, the `e001` `top_mdl` of `m910`. INFERRED: these
models have skin weights on those joints.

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
1.0 gives 30 updates, with joint output on. The new seeds come from the joint
matrices current at the call.

A scale change also resets. When the uniform scale of joint 0's world matrix
differs from `PhysicsInstance` `+0x50` by more than 0.0001 (`0x00F67200`),
`0x00ACA320` stores the new scale and resets every group with argument 0. That
rebuilds without warm-up.

A reset request stores a count in bits 3 to 5 of the sub-object flags.
`0x007D1460` copies it to one byte for each enabled `b_` group and clears the
byte of each disabled one. While the count is nonzero, `0x007D1320` calls slot
`+0x1E0` with 1.0 and lowers the count. It clears the count when bit 2, the
applied setting, is clear. Each call lowers each nonzero group byte and calls
the reset slot of that group when the group is enabled. This queue runs from
CharaActor slot `+0x244`, `0x00660C30`, in `UPDATE_RESET_PHYSICS_RAPTURE` at
priority 403, after the chain update.

| Request | Rule |
|---|---|
| `0x007D1610` | Adds to the count, up to 7 |
| `0x007D1650` | Sets the count, or 7 when `0x0065A580`, the [cut begun byte](../actor/remote-actor-chase-gate.md#gate-predicates), is nonzero |

Requests were read at these sites. The list may be incomplete.

- `0x007D1383`, when the setting turns on.
- `0x0065CABF`, `0x0065CB59` and `0x0065CC30`, in the three CharaActor setters
  below. Each requests a count of 1, only when the setter's second argument is
  nonzero.
- `0x00660D5E`, in the scale setter `0x00660CD0`, when the new scale differs
  from the current one.
- `0x00666A10`, in `0x006667F0`, which creates a second character object, the
  [mount carrier](../actor/goobbue-mount-resolver.md#resolved-carrier-association),
  and copies position and facing to it.
- `0x0065BB56`, in the wrapper `0x0065BB50`. The
  [look-at state machine](../actor/chara-look-at-consumers.md) calls it with 1
  when it answers a slot whose weight is zero.

| Setter | Stores | Actor record |
|---|---|---:|
| `0x0065CA50` | Size vector, in the [size component](../actor/appearance-size-preset.md) at actor `+0x1650` | 0x23 |
| `0x0065CAE0` | Facing | 0x24 |
| `0x0065CB80` | Position | 0x25 |

STATIC. The record handler `0x00662D30` calls these setters with a literal 1.
Records 0x24 and 0x25 are posted by the
[s2c 0x00CE arrival](../actor/zone-arrival-and-loading-release.md#position-and-heading)
and by the script natives
[`_setPosition` and `_setDirection`](../script/actor-placement-natives.md#what-the-actor-does-with-the-two-records).
An arrival, warp or script placement therefore requests a reset. The cut
setters `0x0065E660` and `0x0065E690` pass the inverse of bit 0 of
[SetPosClip](cut-scheduler-clip-payloads.md#setposclip) byte `D+0x37`. The route
from the move target setter `0x0065CCA0` to `0x007A76C0` requests none.

INFERRED: ordinary walking and turning do not reset the chains.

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
all 700. The capsule chain records are described in [Installed capsule
chains](#installed-capsule-chains). In the table below, the group, interval,
record count, group force and constraint rows cover both kinds of chain. The
other rows cover ordinary chains only. No read left the file data, every node
joint name was printable text, and every parent index was in range.

| Field | Values found |
|---|---|
| Group byte `+0x0C` | 1 in all 700 |
| Interval | 1 in 699 groups, 2 in one |
| Chains per group | 0 to 8, 965 in total |
| Capsule chain records | 0 in 680 groups, 1 in 20 |
| Group force list | Empty in all 700 |
| Constraints | 1,013 pin, 96 spring, 445 nail |
| Nodes per chain | 2 in 872 chains, 3 in 74, 4 in 19 |
| Parent index | The previous node in every link |
| Node 0 | Pinned to its own joint with a zero anchor in all 965 chains. No later node is pinned |
| Link flag bit 1 | Never set |
| Rest block | Present in 2,005 of 2,042 link records. Missing from both links of 18 two-node chains and from the last link of one chain |
| Sub-table entries | 0 in every chain |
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

MEASURED. The 872 two-node chains drive one joint each, that of node 0. In 866
of them both nodes name the same joint and the second particle is a virtual tip
at the link vector. An example is (0.11, 0, 0) on `j_ex_h005_ke_l` of
`pc/c001/kao/h004`. In the other 6 the second node names another joint, such as
`j_sippo_b` to `j_sippo_c` on `m702`. The last two nodes name the same joint in
every three-node and four-node chain, so those drive 2 and 3 joints.

MEASURED. Of the link records before the last node, 1,059 carry a rest block, and
all their quaternions and vectors are unit length. In 941 of these the next node
names the same joint and has a link vector. In all 941 the rest direction equals
`normalize(link_vector * R(quaternion))` within 0.001 in the row-vector form,
where the link vector is that of the next node. The transposed form fits only 61.

MEASURED. Where the groups are:

| Files | Groups |
|---|---|
| `skl/0001` of 15 player skeletons and 12 monsters | Skirt, pouch, weapon hanger and `j_kami` chains |
| 96 `hir_mdl` and 166 `met_mdl` files | Hair and helmet chains |
| The 15 player skeletons, `m030`, `m910` and `m911` | Capsule chain group `b_base_maedare` |
| `m910` and `m911` | Capsule chain group `b_base_skirt` |

The 20 capsule chain groups hold no ordinary chain. The checked hair file, `h004`
of `c001`, also embeds the skeleton block that names its `j_ex_` joints.

## Evidence boundary

Outside [Capsule chains](#capsule-chains), the control flow, offsets and
constants above were read from capstone disassembly of the pinned executable, and
Ghidra 12.1.4 decompilation was used for navigation. The capsule chain formulas
were read from that decompilation, and the record reads, step order and velocity
rule were also checked in disassembly. The installed file counts were read from
the files. Class names were resolved from vtable RTTI locators.

Observed: the record reads, step order, formulas, resolver behavior, joint
output, setting path and reset path. Inferred: the descriptive field names, the
sine identity of `0x00DC43FF` and the statements marked INFERRED above.

Not established:

- the value of the time multiplier at `PhysicsInstance` `+0x54`
- whether a scaled `m910` or `m911` scales its collision capsule length twice.
  The length is multiplied by the root scale, and the end offsets also pass
  through the joint matrix. Whether that matrix carries scale was not settled.
  This has no effect at scale 1
- which model `m911` draws, since no `m911` model file names the skirt joints
- how a [cut physics clip](cut-plugins-physics-sound-clips.md) that names
  `b_base_maedare` or `b_base_skirt` changes those chains in a cut
- the use of chain record `+0x28`
- whether resource nodes are visited in file order, and the order of a hair or
  helmet part's groups relative to the skeleton's groups
- the effect on the pose of the kind 8 clipping groups, which run after the
  chains in the same loop
- which pose is current when a chain without a rest block captures its rest
  data at spawn
- which resource load brings each embedded block to the scene object at run time
- live behavior, since the client was not run

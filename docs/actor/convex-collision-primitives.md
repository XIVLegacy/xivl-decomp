# Convex collision primitives and ray results

This page records how the retail 1.23b client represents convex collision
shapes, which queries use an iterative distance solver, and what a raycast
returns. The reviewed `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, is 15996808
bytes long and has image base `0x00400000`. All addresses are virtual addresses.

The evidence is static Capstone disassembly plus RTTI names. Statements are
STATIC observations unless labelled INFERRED or UNKNOWN. No client was run.

The shape type ids, the per-type routine tables and the pair tables are on
[layout shape groups and flags](../resource/layout-shape-groups-and-flags.md).
Capsule contact arithmetic is on
[capsule contact generators](capsule-contact-generators.md).

## Shape objects

The solver sees a shape through a small object in the namespace
`SQEX::CDev::Engine::Phieg::Collision::Convex`. Its virtual table has four
entries: destructor, support point for a direction, projection of a point onto
the surface, and size. The pose rows are at `+0x10..+0x40`. The dimensions start
at `+0x50`, except that the convex classes keep their vertex and neighbour
arrays from `+0x90`.

| Type | Class | Table | Support | Projection | Size |
|---:|---|---|---|---|---|
| 0 | `BoxGjkObject` | `0x010A9FF4` | `0x00E30910` | `0x00E304E0` | `0x00E30960` |
| 1 | `SphereGjkObject` | `0x010A9EB0` | `0x00E30990` | `0x00E30590` | `0x00E30370` |
| 2 | `PlaneGjkObject` | `0x010AA008` | `0x00E30A80` | `0x00E31790` | `0x00E30390` |
| 3 | `CapsuleGjkObject` | `0x010A9EC4` | `0x00E30C30` | `0x00E30EE0` | `0x00E30630` |
| 4 | `CylinderGjkObject` | `0x010AA01C` | `0x00E310B0` | `0x00E31250` | `0x00E30660` |
| 5 | `EllipseGjkObject` | `0x010A9ED8` | `0x00E30690` | `0x00E30730` | `0x00E313E0` |
| 6 | `HemiSphereGjkObject` | `0x010A9EEC` | `0x00E31410` | `0x00E31580` | `0x00E316E0` |
| 7 | `ConvexProxy` | `0x010A9A2C` | `0x00E270B0` | `0x00B04FB0` | `0x00E26FF0` |

`ConvexObject` (`0x010A9A40`) and `ConvexBufferedProxy` (`0x010AA260`, namespace
`RigidDynamics::Detail`) share the three `ConvexProxy` routines. Their
projection `0x00B04FB0` returns its input unchanged. Type 8, the triangle mesh,
has no such object. Three more classes have no shape type id: `PointGjkObject`
(`0x0113D148`, support `0x00E304A0`), `SegmentGjkObject` (`0x010A9E9C`, support
`0x00E30840`) and `TriangleGjkObject` (`0x0113D15C`, support `0x00E317E0`).

Support points in local space:

- Box: the half extents with the signs of the direction (`0x00E30910`).
- Point: always the local origin (`0x00E304A0`).
- Segment: the half vector, negated when its dot product with the direction is
  negative (`0x00E30840`).
- Sphere: the normalized direction times the radius. A zero direction gives the
  centre (`0x00E30990`, `0x00E30A60`).
- Cylinder: the axis is local Y. The end is chosen by the sign of direction Y,
  and the normalized horizontal direction times the radius is added. A direction
  with no horizontal part gives the end centre (`0x00E310B0`).
- Capsule: the axis is local Y, the radius is `+0x50` and the half length is
  half of `+0x54`. The end is chosen by the sign of direction Y (`0x00E30C49`).
  A radius-length offset is added along an adjusted direction. When `|y| * radius` is below the horizontal
  length times the half length, the offset is purely horizontal. Otherwise Y is
  first reduced toward zero by the horizontal length times half length over
  radius (`0x00E30D4E`, `0x00E30D60..0x00E30D79`).
- Ellipse: the normalized direction times the three semi-axes (`0x00E30690`).
  The direction is not scaled by the axes before normalization.
- Hemisphere: the ellipse point with its centre moved by -0.375 times the Y
  semi-axis (`0x00E3141E`, constant `0x010A98F8`). When the unshifted Y is below
  that same offset, the point is recomputed from the direction with Y set to
  zero (`0x00E314CD..0x00E314DC`).
- Plane: a finite slab. It reaches 10.0 along each of two tangents and 10.0
  behind the plane (`0x00E30AF9`, constant `0x00FA95A0`), but only 0.001 in
  front of it (`0x00E30BF7`). Its size entry returns 100.0 (`0x00E30390`).
- Triangle: one of the three vertices at `+0x50..+0x70`, chosen by the
  projections of the direction on three stored vectors at `+0x80..+0xA0`
  (`0x00E317E0`).
- Convex: a walk from the cached vertex `+0xA8` to the neighbour with the
  largest projection, until none improves (`0x00E27120..0x00E27185`). Without a
  usable cached vertex it scans every vertex (`0x00E271A3..0x00E271FC`).

## Iterative solvers

Three solver routines are used by the queries on this page. All keep up to four
simplex points and share the subset solve `0x00E33FE0`.

| Routine | Result | Ends when |
|---|---|---|
| `0x00E31C70` | overlap, true or false | separating direction (`0x00E32107`), repeated vertex (`0x00E32114`) or failed subset solve (`0x00E3214F`) give false. Four retained points (`0x00E32158`) or squared distance within tolerance squared (`0x00E321A6`) give true |
| `0x00E321D0` | overlap plus two surface points | same false tests (`0x00E32567`, `0x00E32581`, `0x00E325BC`) and the same true tests (`0x00E32614`, `0x00E32666`), or a step counter of 100 (`0x00E32670`). The counter restarts at 1 when a vertex is shorter than every earlier one (`0x00E325FE..0x00E32611`) |
| `0x00E32780` | closest points | distance within tolerance (`0x00E32925`), relative gap to the lower bound at most 0.001 (`0x00E32BAA..0x00E32BB9`), repeated vertex (`0x00E32BC6`), failed subset solve (`0x00E32C08`), four retained points (`0x00E32C0A`, `0x00E32C4E`), or 10000 iterations (`0x00E328E5`, `0x00E32935`) |

`0x00E31C70` has no iteration counter in its loop. The tolerance is the larger
of 1.0e-5 and 0.01 times an extent. The extent is the largest of the shape
sizes, scaled by the largest matrix element of their transforms, and the
absolute translation components of those transforms. `0x00E33920` takes only the
relative transform, so it leaves the first shape's size unscaled. The tolerance
is computed by `0x00E33920` (`0x00E339DF`, `0x00E339EF`) and `0x00E33A10`
(`0x00E33B5C`, `0x00E33B6C`). A vertex counts as repeated when its squared
distance to a retained one is at most about 1.0e-6 (`0x00E33730`, constant
`0x0113D17C`).

`0x00E321D0` projects its two closest points onto the two shapes through the
projection entry before it returns (`0x00E326B4`, `0x00E3271D`). When
`0x00E32780` finds no separation, both output points are the midpoint of the two
shape origins (`0x00E32D28..0x00E32D4F`).

## Which query uses which method

| Query | Method |
|---|---|
| Line (`0x00B09E10`) | Closed form, types 0 to 7 |
| Radius (`0x00B0B040`) | Closed form, types 0 to 3 |
| Body contacts among types 0 to 3 (`0x00B13D20`) | Closed-form pair routines |
| Body contacts with a type 4 to 7 (`0x00B1D3A0`) | `0x00E321D0`, except plane against cylinder, which is closed form (`0x00B19F60`) |
| Shapes touching a sphere (`0x00B0F350`), segment (`0x00B0FFE0`) or capsule (`0x00B10C00`) | Closed form for box, sphere, capsule and cylinder candidates. `0x00E31C70` for ellipse and hemisphere |

In the last row, convex candidates use `0x00E32780` for a sphere (`0x00E2BE20`,
which represents the sphere centre as a point at `0x00E2BEC9`) or capsule
(`0x00E2C140`) and `0x00E321D0` for a segment (`0x00E34420`). The mesh triangle
routines `0x00E2A570` (sphere), `0x00B12BC0` (segment) and `0x00B12AE0`
(capsule) reach none of the three solvers. Their arithmetic was not traced.
Plane candidates are skipped by all three (`0x00B0F8A4`, `0x00B10537`,
`0x00B11277`). The capsule query also skips cylinders. Mask `0x04` of the shape
flag byte `+0x4B` excludes a candidate (`0x00B0F40B`, `0x00B100AB`,
`0x00B10CAB`).

A solver contact is one point. `0x00B19B10` calls the solver at `0x00B19B39`,
takes the midpoint of the two surface points as position, their normalized
difference as normal and the difference projected on that normal as depth, then
emits it at `0x00B19BDB`. `0x00B19A60` does the same for convex pairs
(`0x00B19AFB`). Plane against convex runs the solver through `0x00E34C60`
(`0x00B1C864`) and then emits from a loop (`0x00B1CBB2..0x00B1CBC7`), so it can
give more than one point. The emitter `0x00B24620` drops a contact whose normal
length is not between 0.9 and 1.1 (`0x00B2465D`, `0x00B24674`) or that exceeds
the buffer (`0x00B2468B`).

The convex against hemisphere routine `0x00B1D130` calls `0x00E35A40`, which
installs the `EllipseGjkObject` table at `0x00E35A71`. INFERRED: a hemisphere
collides with a convex shape as a full ellipsoid.

## Ray tests

Each leaf returns a distance along the ray, or -1.0 for a miss (constant
`0x00F62F80`). The sphere leaf does not divide its roots by the squared
direction length, so its result is a distance only for a unit direction.
"Inside" below means that the ray starts inside the shape.

| Shape | Routine | Behaviour |
|---|---|---|
| Box | `0x00E26100` | Slab test in local space between minus and plus the half extents. An axis whose squared direction component is below 1.0e-5 is treated as parallel (`0x00E261FD..0x00E26212`). Inside returns 0 (`0x00E2616E`, `0x00E26279`) |
| Sphere | `0x00E26640` | Quadratic. Returns the near root if it is not negative, otherwise the far root, so inside returns the exit distance (`0x00E266EB..0x00E2672D`) |
| Plane | `0x00E26590` | One-sided. Misses when the negated dot product of direction and normal is below 1.0e-4 (`0x00E265D4`). A start behind the plane returns 0 (`0x00E2661D..0x00E26630`) |
| Capsule | `0x00E26EE0` | Two end spheres plus the cylinder test `0x00E26740`. Returns the smallest result that is not negative |
| Cylinder | `0x00E26740` | Side and caps. A negative first root is a miss (`0x00E26946..0x00E2694F`), so inside is a miss unless the ray is nearly parallel to the axis. The parallel branch returns 0 for inside (`0x00E268A1`, `0x00E268C7`) |
| Ellipse | `0x00E26A00` | Scaled to a unit sphere, then near root or far root |
| Hemisphere | `0x00E26BD0` | See below |
| Convex | `0x00E2EE60` | Clip against the face planes. Inside returns 0 |

The hemisphere test scales the shape to a unit sphere centred at -0.375 on
scaled local Y (`0x00E26C77`). It intersects the sphere
(`0x00E26D6A..0x00E26D9E`) and the base disc (`0x00E26DC0..0x00E26E40`). A
sphere root counts only when its Y is not below the base. The smaller of the
disc and the accepted sphere root is returned (`0x00E26E46..0x00E26EB3`),
otherwise the disc result alone (`0x00E26EC3`). The disc distance has no sign
test. INFERRED: a ray that starts inside the hemisphere and points away from a
disc behind it returns a negative value, so the caller rejects the shape even
though the dome is ahead.

The caller `0x00B0CA00` accepts a hit only when the distance is not negative and
is below the best so far (`0x00B0CBA1`, `0x00B0CBB0`). The best starts at the
requested length (`0x00B0CA9C`), and the final distance is compared with that
length again (`0x00B0CC22`).

`0x00B0A4B0` then computes the normal for primitive shapes by the table
`0x00B0AB84`:

- Box: the face axis with the largest ratio of offset to half extent
  (`0x00B0A4D7`).
- Sphere: from the centre to the point (`0x00B0A6D4`).
- Plane: the rotated plane normal (`0x00B0A781`).
- Capsule: from the nearest axis point to the hit (`0x00B0A7BD`).
- Cylinder: the cap axis near an end, otherwise radial (`0x00B0A86B`).
- Ellipse: the ellipsoid gradient (`0x00B0A8F4`).
- Hemisphere: local -Y at the base, otherwise the ellipsoid gradient
  (`0x00B0AA1F`).
- Convex and mesh: not written here (`0x00B0AB7A`). Mesh normals come from the
  [mesh leaf](../resource/phb-surface-and-query-fields.md).

These rows supply the line-query arithmetic that
[camera collision query filter](camera-collision-query-filter.md) leaves open.

## Raycast result

`0x00B0CA00` fills the engine result. `0x00B006B0` adds the two pointers. Both
run under `0x00B016E0`, which `0x00AF93D0` calls.

| Offset | Field | Writer | Value on a miss |
|---|---|---|---|
| `+0x00` | hit point, origin plus distance times direction | `0x00B0CC51` | not written |
| `+0x10` | normal | `0x00B0CBD3`, `0x00B0CC64` | negated ray direction (`0x00B0CA98`) |
| `+0x20` | distance | `0x00B0CC36` | largest finite float (`0x00B0CA77`) |
| `+0x24` | body index | `0x00B0CBC9` | -1 (`0x00B0CA83`) |
| `+0x28` | shape index | `0x00B0CBCC` | -1 (`0x00B0CA89`) |
| `+0x2C` | u16 triangle word | `0x00B0CBCF` | `0xFFFF` (`0x00B0CA8C`) |
| `+0x30` | body pointer | `0x00B007E0` | 0 (`0x00B0CA7C`) |
| `+0x34` | shape pointer | `0x00B007F9` | 0 (`0x00B0CA7F`) |

The candidate walk has a counter that starts at 1000 and ends the walk when it
is negative (`0x00B0CAAF`, `0x00B0CAD0`, `0x00B0CBE1`). The direction W
component must be 0 or an assertion fires (`0x00B0CA27`).

No instruction on this path writes the normal of a type 7 convex hit. The leaf
returns only a distance, and `0x00B0A4B0` returns without a store
(`0x00B0AB7A`). The field keeps the value copied at `0x00B0CBD3` from a local
that only the mesh leaf fills. INFERRED: that value is stale or uninitialised.

Game code sees a different record, `ILayPhysicsManager::RaycastResult` (table
`0x010A85C4`). Slot 2 of the `LayPhysicsManager` table `0x0109EA3C`,
`0x00A73740`, fills it:

| Offset | Field | Writer |
|---|---|---|
| `+0x10` | hit point | `0x00A737C4` |
| `+0x20` | normal | `0x00A737CD` |
| `+0x30` | triangle word, widened to u32 | `0x00A737D1` |
| `+0x34` | reference to a rigid-body object bound to the hit body | `0x00A737F6` through `0x00AB63E0` |

When no object is available the `+0x34` store is skipped, but the routine still
returns 1 (`0x00A737E0`, `0x00A737FC`). The distance is not copied. A miss is a
null engine shape pointer. The routine then returns 0 and leaves the record
untouched (`0x00A737A6..0x00A737AD`). The constructor `0x00AB64F0` sets only the
table and a zero at `+0x34`, so the point, normal and triangle word have no
defined miss value.

## Character proxy shapes

Two routes build a proxy, and each accepts only a sphere or a capsule.

The engine reader `0x00AD4950` walks a list of shape entries. Type 1 goes to the
sphere builder `0x00AD4260` and type 3 to the capsule builder `0x00AD43F0`. Any
other type logs `Illegal shape type for characterProxy %d` (`0x00AD49A6`, string
`0x010A9414`) and the walk continues. The first sphere or capsule ends it. No
direct caller of this reader was found.

The game controller has two methods whose own error strings name them
`CreateCapsuleProxy` and `CreateSphereProxy`:

- `0x007D5B00` calls `0x00A681C0` (`0x007D5BDF`), which builds a capsule through
  `0x00A692B0`. It is slot 3 of the `RaptureCharacterController` table
  `0x00FEE17C`, stored at `0x00FEE188`. The segment length has a floor of 0.01
  (`0x00A681F1`).
- `0x007D5C30` calls `0x007D4C60` (`0x007D5D03`) with radius 0.5 (`0x007D5CEA`),
  which builds a sphere through `0x00A69180`. No direct caller of `0x007D5C30`
  and no stored pointer to it was found.

INFERRED: traced game actors use the capsule. Its dimensions, segmenting, slope
limit and re-query budget are on
[local actor collision and fall](local-actor-collision-and-fall.md).

## Limits

- UNKNOWN: which game systems issue the sphere, segment and capsule touch
  queries.
- The closed-form pair routines were checked for solver calls. Their contact
  arithmetic was not traced here.
- The 9 by 9 overlap table based at `0x010AA2E8`, read by `0x00B24F80`
  (`0x00B2505D`, `0x00B2507E`), was not traced to an outcome.
- Absence of a caller means no direct call or stored pointer was found. A
  computed call is not excluded.
- Results are static. No live hit, contact or proxy was observed.

## Reproduction

Disassemble the listed ranges in the identified executable with any x86
disassembler that decodes SSE, and read the tables as little-endian dwords. RTTI
names come from the locator pointer one dword before each virtual table. The
constants cited by address are binary32 values.

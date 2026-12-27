# Capsule contact generators

This page records the contact arithmetic for a querying capsule against
triangle meshes, boxes and spheres, and how the records reach the
[contact resolver](local-actor-collision-and-fall.md#contact-resolver) of the
local actor. Plane and capsule pairs were not read. Cylinder, ellipse, hemisphere
and convex pairs use the solver on
[convex collision primitives](convex-collision-primitives.md#which-query-uses-which-method).

## Evidence identity

- Binary: retail 1.23b `ffxivgame.exe`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
  base `0x00400000`. Addresses are VAs.
- Tools: GNU objdump disassembly of the PE image. Constants and jump tables
  were read from the file bytes. zword 'decompile' and 'callees' were used for
  orientation only.
- STATIC is read from instructions or bytes. INFERRED is a stated join.
  UNKNOWN is not resolved.
- No client run was observed.

## Verdict

| Claim | Tier |
|---|---|
| A querying capsule against a triangle mesh goes to `0x00B21130` | STATIC |
| A mesh contact normal is the triangle face normal from the vertex order, not the direction between the closest points | STATIC |
| A mesh triangle can give up to two contacts | STATIC |
| Mesh contact depth is `radius - distance` and is not negative | STATIC |
| The face normal is turned toward the capsule only when shape flag `+0x4B` has bit `0x20`; default shapes do not | STATIC |
| Box and sphere contacts reach the resolver with a depth of zero or less | STATIC |
| Contacts reach the resolver as: `0x00B13D20` shapes, then `0x00B1D3A0` shapes, then mesh | STATIC |
| A vertical step of more than about 0.113 stops a walking actor | INFERRED (model) |
| A face at up to 70 degrees is climbed; a steeper one cannot be entered from level ground | INFERRED (model) |
| A drop of more than 5 is not descended | INFERRED (query lengths, model) |

## Dispatch

STATIC. `0x00B06240..0x00B063F7` enumerates candidates and picks a route by
the candidate record byte `+0x4A`: 8 to `0x00B21C10`, 4 to 7 to `0x00B1D3A0`,
others to `0x00B13D20`. The pair is (querying body, candidate). The
admission tests before this switch are on the [local actor collision page](local-actor-collision-and-fall.md#admission).

`0x00B13D20` calls `table[hi + 4 * lo]` at `0x010A9F00`. The lower shape type
is always the first argument. A capsule is type 3.

| Candidate | Routine | First argument |
|---|---|---|
| Box (0) | `0x00B17830` | box |
| Sphere (1) | `0x00B181F0` | sphere |
| Plane (2) | `0x00B18420` | plane |
| Capsule (3) | `0x00B187D0` | querying capsule |

`0x00B21C10` switches on the querying shape type through the table at
`0x00B21D8C`: box `0x00B1F900`, sphere `0x00B20480`, capsule `0x00B21130`.

## Mesh contacts, `0x00B21130`

STATIC. `radius` is shape `+0x50` (0.5). `0x00B21DB0`, called at `0x00B21741`,
builds the axis from the pose centre `+0x30` minus and plus half of shape
`+0x54` along the pose's local Y. End 0 is the minus end, so an upright actor
has its axis from 0.5 to 1.5 above the base. The points at pose `+0x40` and
`+0x50` are the minimum and maximum of the capsule's world box, radius
included. They serve the box test only.

Per triangle that passes the box test and the surface word filter:

1. A scaled mesh is transformed first. With an odd number of negative scale
   axes, vertices 0 and 2 are swapped (`0x00B215CB..0x00B215FE`,
   `0x00B218E5..0x00B218FC`).
2. `0x00E2AD30` returns closest point pairs (axis point, triangle point) and a
   count of 1 or 2 (output `+0x40`).
3. For each pair with `0 <= |a - t|^2 <= radius^2`:
   `depth = max(radius - |a - t|, 0)` (`0x00B219B7..0x00B219D2`).
4. The normal is computed by `0x00B0E730` as
   `n = normalize((v1 - v0) x (v2 - v0))`. It does not depend on the pair.
5. When mesh shape `+0x4B` has bit `0x20` and
   `dot(t - capsule_centre, -n) < 0`, `n` is negated
   (`0x00B21A06..0x00B21A69`). Capsule centre is querying pose `+0x30`.
6. The contact point is the triangle point `t`.

The stored normal is `-n`. `0x00B05FC0` negates it again for the querying
body (see "Handoff"), so the resolver receives `n` (with the sign from step 5).

A contact at an edge or a vertex therefore carries the face normal. The
distance to the edge sets only the depth.

### Closest pairs, `0x00E2AD30`

| Case | Pairs |
|---|---|
| Axis crosses the triangle (`0x00B0EF50`) | one, at the crossing point, distance 0 |
| Both axis ends project inside the triangle (`0x00B0ED40`) | each end with its projection |
| Only end 0 inside | end 0 with its projection, then the nearest edge pair |
| Only end 1 inside | an edge pair, then end 1 with its projection |
| Neither end inside | the three edge pairs without the farthest one, in edge order |

The edges are `e0 = v0-v1`, `e1 = v1-v2` and `e2 = v2-v0`. An edge pair is the
closest pair of that edge and the axis (`0x00E2A8C0`). Every comparison is
strict, so the lower edge index wins a tie. An axis end outside the triangle is
never a candidate.

- Only end 1 inside: the nearer of `e0` and `e1` is taken first. `e2` replaces
  it when the squared distance of **end 1's own projection** is greater than
  that of `e2` (`0x00E2B1D8..0x00E2B25E`). The returned edge is therefore not
  always the nearest.
- Neither inside: `e0` is dropped when it is farther than both others. Otherwise
  `e1` is dropped when it is farther than `e2`, and else `e2`.
- An end counts as inside when two unnormalized products of its projection are
  each at least `1e-6` (`0x00B0EC50`). Near an edge, float32 rounding decides.
- For an edge parallel to the axis the search starts at axis end 0. An upright
  edge that spans the lower axis end gives that end and the edge point at the
  same height.

When the two triangle points of a result differ by less than `1e-6` squared
(`0x00FEE2B0`), the count is 1. Triangle point 0 is kept with the nearer of the
two axis points (`0x00E2B46F..0x00E2B4F1`).

No plane distance test and no facing test comes before the pair call. The
original helper routines were run in a CPU emulator on random triangles, and
the selection above agreed with them.

### Contact append, `0x00B24430`

STATIC. Among contacts already added for the same mesh shape, the new one is
not appended when `|p - p_old|^2 < s_a * s_b * 0.64` (`0x010AA258`) and
`dot(n_old, n_new) > 0.999` (`0x010AA254`). `s_a` and `s_b` are the two pose
floats at `+0x60`. The match keeps the smaller depth of the two, with that
contact's point and normal. With `s = 0.05` on both (INFERRED for the mesh
body) the distance limit is 0.04.

The record is `0x40` bytes: point `+0x00`, stored normal `+0x10`, body indices
`+0x20` and `+0x24`, shape indices `+0x28` and `+0x2C`, depth `+0x34`. After a
mesh shape, `+0x30` gets `1 / contacts`. `0x00B05FC0` does not copy it.

### Sidedness

STATIC. The record initializer `0x00AFC9E0` sets `+0x4B = 0x18`, so bit `0x20`
is clear. `0x00AFD520` sets or clears the bit. A scan of the image found no
direct call to it and no stored pointer to it. The only `or byte [..+0x4B],0x20`
found is inside it.

The other `+0x4B` writes read near the physics code change other bits
(`0x00AFB13E` and `0x00AFB18E` bit `0x10`; `0x00AFBB0E` ors a register holding
`0x40`).

With the bit clear the normal follows the winding. This matters where the
resolver direction is the normal, that is for steep contacts. A segment leaving
the back of such a face has `dot(m, n) > 0`, and the resolver skips it.
INFERRED: steep mesh faces block movement from the front side only. This does
not hold for ground and low contacts, whose resolver direction is up and not
`n`.

### Installed winding

OBSERVED (private install, file census of layout regions 101, 103 and 104).
Each distinct PHB hull placed there has one shape child of raw type 10, a
triangle mesh. No placed part has a mirrored transform.

| Region | Edges shared by two triangles that agree on winding | Closed shell faces whose `n` points outward |
|---|---|---|
| 101 | 1231056 of 1231430 | 30006 of 30008 |
| 103 | 891076 of 892075 | 33760 of 34072 |
| 104 | 988296 of 989036 | 57147 of 57150 |

Closed shells are a small part of the triangles. Most collision is open sheets,
where only the agreement between neighbours is shown. Some open sheets face
away from ground a model walker can reach. INFERRED: such a sheet does not stop
an actor from that side.

## Box contacts, `0x00B17830`

STATIC. The axis ends are taken into box space and compared through 22 point
pairs: 8 box corners with their closest axis points, 2 axis ends with the same
point clamped into the box, and 12 box edges (index pairs at `0x010A9FC0`)
with the axis (`0x00E2A8C0`). The two smallest distances are kept.

- First contact: when `d^2 <= radius^2`. Normal is
  `normalize(axis_point - box_point)`, depth `max(radius - d, 0)`, point the
  box point.
- Second contact: tried only when the first distance test passed. It needs
  `d^2 <= radius^2`, a box point more than `1e-4` squared from the first
  (`0x00F67200`), and a normal with a positive dot product with the first
  normal (`0x00B17ED1..0x00B17F33`).
- `0x00B24620` drops a contact whose normal length is outside 0.9 to 1.1
  (`0x0106692C`, `0x00FEB19C`).

A zero difference is left unnormalized, so `0x00B24620` drops it. A zero
distance pair also sorts first, and the second contact then fails its dot test
against the zero vector. So when any pair has zero distance, for example an
axis end inside the box, the box adds no contact at all. `0x00B24620` does no
duplicate merge.

## Sphere contacts, `0x00B181F0`

STATIC. `a` is the axis point closest to the sphere centre `c` (`0x00B12500`).
There is a contact when `|a - c| - radius - sphere_radius <= 0`. The normal is
`normalize(a - c)`, the stored depth is the negated left side, and the point is
`c + normal * (|a - c| - radius)`.

## Handoff to the resolver, `0x00B05FC0`

STATIC (`0x00B064FB..0x00B066E9`). Each record is rebuilt as point, normal and
depth. The test is whether record `+0x20` is the querying body.

| Record `+0x20` | Normal | Depth |
|---|---|---|
| Querying body | negated | stored |
| Other body | stored | `-0.0 - stored` (`0x00F62FA0`) |

Mesh and capsule candidates have the querying capsule first. Box and sphere
candidates have the other shape first, so their depth changes sign. The normal
still points toward the querying capsule. INFERRED: plane contacts, also with
the other shape first, behave the same; `0x00B18420` was not read.

In the [resolver](local-actor-collision-and-fall.md#contact-resolver) `0x007D70D0`
a negative depth has these effects (STATIC, `0x007D72F0..0x007D74EC`):

- the slide along the direction still applies;
- the push-out (`k >= 0.1`) never applies;
- a steep contact never counts as deep;
- a low contact with `n.y >= 0` is skipped, because `n.y * depth` is then
  below 0.001.

The list order is the `0x00B13D20` results, then `0x00B1D3A0`, then mesh
(`0x00B064F0`, `0x00B06592`, `0x00B06644`). The capacity is `0x400`.

## Edges and corners

INFERRED from the contact rules above and the
[resolver](local-actor-collision-and-fall.md#contact-resolver), with a model of
both. It is not a retail observation.

A contact at the upright edge of a mesh wall or post carries the face normal,
and the resolver reads no feature kind. For a post face wound toward the actor:

| Heading | Result while the capsule overlaps the edge, even by 0.05 |
|---|---|
| Straight at the face | The slide removes the whole motion and the segment is cancelled. The actor stops and does not round the edge |
| More than about 0.6 to 0.9 degrees off, away from the corner's other face | Slides along the face |
| Against both outward faces of the corner | Both components are removed. The actor stops |
| Along or away from the face normal, for example past the far end of a wall | The contact is skipped. The actor passes |

A box shape gives the closest-point direction instead, so an actor slides around
its edge. In the installed regions 101, 103 and 104 the number of box and sphere
shapes whose shape word admits them to this query is 0, 1 and 124, against
25140, 28430 and 34879 mesh parts (OBSERVED, private install).

## Behaviour near the limits

INFERRED. A model of the documented placement, segment, resolver and settle
rules with the mesh contacts above was run on flat triangles. It is not a
retail observation. The one-end-inside pair choice was simplified to the
single nearest pair. Contacts were merged per triangle, not per mesh shape.
Every face was wound to face the open side. Speeds were 2 and 5 units per
second at 30 updates per second.

| Scene | Result |
|---|---|
| Ramp 20 to 69.5 degrees | Climbs at full horizontal speed. From 35 degrees up, the base stays 0.06 to 0.23 above the plane under the actor |
| Ramp 70.5 to 85 degrees from level ground | Stops 0.4 to 0.5 before the foot |
| Vertical step 0.05 to 0.11 | Climbed |
| Vertical step 0.12 and more | Stopped |

The step limit follows from the low-contact rule: `radius * c * (1 - c)` is
about 0.113. Above it the riser edge is a steep contact with the horizontal
face normal. The placement ray is cast at the proposed position, which stays
short of the riser, so it does not lift the actor.

### Ledges

| Drop depth | Result in the model |
|---|---|
| 0.3 to 4.9 | The capsule eases down while its rounded bottom still overlaps the upper floor, then reaches the lower floor. From a depth of 1, most of the drop comes in one update |
| 5.1 and more | No descent. The actor keeps the ledge height |

The limit is the placement ray, which starts 2 above and has length 7. The
settle ray reaches only 4 below the base. No fall speed, acceleration or fall
state is involved.

## Open

- Contact arithmetic of `0x00B18420` and `0x00B187D0`.
- Which side of the shipped open sheets is meant to be walked, and whether an
  actor passes them from the back in retail.
- Whether any indirect route sets shape flag bit `0x20`.
- Retail observation of slopes, steps and ledges.

# Local actor wall collision and falling

The movement step only proposes a position. Zone geometry is applied later by
the actor's `RaptureCharacterProxy`, which moves a capsule toward that position
in short segments, removes the part of each segment that points into a contact,
and then sweeps the capsule downward. Descent comes from the ground query and
that downward sweep. No path that turns a falling velocity into displacement
was found for this proxy.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| A queued absolute position is swept against geometry only when proxy flag `0x100` is set, which the client keeps for the selected actor with collision mode on | STATIC | [Route](#route) |
| The body is a capsule of radius 0.5 and total height 2.0 with its base at the actor position | STATIC (constants and construction) | [Capsule](#capsule) |
| Ordinary movement places once per slot 142 call, after the sub-step loop, and the controller holds one queued target | STATIC | [Sweep cadence](#sweep-cadence) |
| Slot 86 runs after slot 142 in the same scheduler walk, so one sweep covers the whole update displacement | STATIC (registration and walk order) | [Sweep cadence](#sweep-cadence) |
| Each displacement is cut into segments of at most 0.1, with up to 5 re-queries per segment | STATIC | [Segments](#segments-and-refusal) |
| Running out of re-queries restores the position held before the whole move | STATIC | [Segments](#segments-and-refusal) |
| The query admits body groups 1, 2, 5 and 16, rejects shape flag `0x01`, and ignores triangles whose surface word has bit `0x02` | STATIC (group row from the linked page) | [Admission](#admission) |
| A contact normal counts as ground at `normal.y >= cos(70 degrees)` | STATIC | [Resolver](#contact-resolver) |
| Into-contact motion is removed along the contact normal, or along up for ground and low contacts | STATIC | [Resolver](#contact-resolver) |
| The ground placement can set a target height up to 5 below the actor in one update | INFERRED (query length from the linked page) | [Falling](#falling) |
| With collision mode on, each settle call sweeps the capsule 1.5 downward when its ray hits anything | STATIC | [Settle](#ground-settle) |
| The proxy integrates a gravity velocity but its gravity step writes no position | STATIC | [Falling](#falling) |
| The world gravity vector is `(0, -9.80665, 0)` at world construction | STATIC | [Falling](#falling) |
| The body query admits no character body group that the traced writers assign | STATIC | [Other characters](#other-characters) |
| The selected actor is pushed back horizontally from one other actor, keyed by the movement helper | STATIC | [Other characters](#other-characters) |
| A fall acceleration, speed limit or falling motion state for the local actor | NOT FOUND | [Falling](#falling) |

Binary: retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Tools: ghidra CLI 0.2.2 (decompiler, xrefs),
with Capstone 5.0.7 over the PE file bytes for the instruction and constant
checks.

`C` is the CharaActor, `T = u32(C+0x118)`, `P` the proxy and `B` its rigid
body at `P+0x2C`. The selected actor is `u32(T+0xD0) == C`.

## Route

STATIC. The movement update `0x007B4D10` adds the
[displacement](character-movement-displacement.md) to the helper position. The
[ground placement](ground-placement-acceptance.md) then chooses the height and
hands the position to the controller:

| Placement call | Controller entry | Effect |
|---|---|---|
| Modes 1 and 2, `0x007CE290` to `0x00A5F7C0` | Slot 7 `0x00A67F80`, queued state 1 | Slot 10 `0x00A68000` calls controller slot 32 `0x00A68060`, which jumps to proxy slot 1 `0x007D8080` |
| Mode 0, `0x007CE080` to `0x00A5F760` | Slot 9 `0x00A67FD0`, state 3, applied at once through slot 10 | Slot 34 `0x00A680D0` jumps to proxy slot 2 `0x007D8E90`, which writes the position. No query |

`0x007D8080` takes the displacement as target minus the current `B` position,
in all three axes. When `u32(P+0x40)` bit `0x100` is clear it writes the target
to `B` with no query (`0x007D8E90` behaviour). The routine around
`0x00A60195` calls controller slot 10 (`0x00A601A3`) and then publishes the
position read back from `B` through `0x00A61130` (`0x00A601C1`).

`0x00A60195` is a branch of `0x00A5FF60`, `CharaActor` virtual slot 86, and
other scene actor classes use the same routine. The branch is taken when the
actor follows no parent (`u32(this+0x48)` or its `+0x20` is zero). The
controller is at `C+0x18`
([character group index](../resource/attribute-resource-and-scene-binding.md#character-group-index-and-collision-matrix))
and the movement update's placement calls, through `0x007A77B0` and
`0x007A78E0`, run inside `CharaActor` slot 142
([frame order](chara-turn-chase.md#frame-order)). The placement routines also
have other callers. A mode 1 or 2 placement is queued and applied by a later
controller slot 10 call, which slot 86 makes
([sweep cadence](#sweep-cadence)).

`0x00856EC0`, the collision flag evaluation
([Character group index](../resource/attribute-resource-and-scene-binding.md#character-group-index-and-collision-matrix)),
drives the proxy flags from `F = u8(C+0x2AF0)`:

| Proxy flag | Setter | Value |
|---|---|---|
| `0x01` | Controller slot 18 `0x00A685C0` | `F` bit 2, on change |
| `0x02` (gravity) | Controller slot 16 `0x00A68590` | `F` bit 2, on change |
| `0x04` | Controller slot 14 `0x00A68560` | `F` bit 2, on change |
| `0x100` (sweep) | `0x007D4500` | `F` bit 1 for the selected actor, 0 for any other |

The evaluation acts only when `F` bit 0 is set. When bits 1 and 2 differ it
calls slots 16, 14 and 18 with bit 2 and then copies bit 2 into bit 1
(`0x00856EDD..0x00856F53`), so bit 1 is the applied copy of bit 2.

So other actors are written straight to their targets. The selected actor is
swept when its collision mode is on, the same condition that gives it body
group 6.

The `RaptureCharacterProxy` constructor `0x007D4560` leaves the flags at
`0x209` (base value `0x2E` from `0x00A69E30`, then `and 0xFFFFFED9`,
`or 0x201`). Bit `0x200` suppresses the settle step and zeroes velocity. Both
ground slots rewrite it through `0x007D44D0`. For slot 165 it is set only when
the map-ready gate discards the query (`0x00660E29..0x00660EB4`). A query that
misses while the gate is open clears it. Slot 166 instead sets it whenever it
has no accepted hit, a miss included (`0x00661074..0x006610A3`).

## Sweep cadence

STATIC. Slot 142 takes `d` in [delta units](chara-turn-chase.md#delta-unit) of
a nominal 1/30 s, calls `0x007B6C20` in sub-steps of at most 1.0 and then calls
`0x007A78E0` once at `0x00668048`
([frame order](chara-turn-chase.md#frame-order)). `0x007B6C20` reaches its
placement call `0x007B717B` only when all of these hold:

1. `u32(C+0x2B98)` is zero (`0x007B6C3A..0x007B6C43`).
2. The early return for the selected actor with the float `H+0x34` above 0 is
   not taken (`0x007B6E37..0x007B6E82`).
3. `u32(H+0x1EC)` is nonzero at `0x007B6F20..0x007B6F28`.

`H` is the movement helper at actor `+0xBF0`, the object the
[frame order](chara-turn-chase.md#frame-order) page calls its controller, not
the controller at actor `+0x18`. A nonzero `H+0x1EC` selects the
forced move in place of the path mover and input displacement
([gate order](remote-actor-chase-gate.md#gate-predicates)). Value 5 is a timed
linear move and values 1 to 4 approach the target at `H+0x200`. A sub-step that
finishes the move and clears the dword still places. The mode passed is 1 for
the selected actor and 2 for any other (`0x007B716B..0x007B717A`).
`0x007AA890` stores its third argument there (`0x007AA8F6`). A scan of
`0x007A0000..0x007D2000` for `mov` stores with displacement `0x1EC` found no
other store of a nonzero value. Stores through other addressing are not
excluded.

So while `H+0x1EC` is zero, which covers walking and running under input, no
sub-step places. The only placement is the `0x007A78E0` one, with the sum of
the sub-step displacements, subject to its
[dispatch table](ground-placement-acceptance.md#dispatch).

The controller has one queue slot: the state at `+0x0C` and the target at
`+0x10..+0x1F`. Slot 7 `0x00A67F80`, slot 8 `0x00A67FB0` and slot 9
`0x00A67FD0` store state 1, 2 or 3 and overwrite the target. Nothing is
appended. Slot 10 `0x00A68000` applies the held target according to the state
and stores state 0. With state 0 it applies nothing, so no sweep and no settle
step run. A forced move therefore queues a target in each sub-step and again
after the loop, and only the last one is swept. Each mode 1 call still runs
the slot 165 ground query. `0x00A5F7C0` also passes the queued, unswept target
to virtual `+0x3C` of the object at actor `+0x0C`, and slot 86 later passes the
position read back from `B` to virtual `+0x34` of the same object. INFERRED:
those calls set the actor position.

Slot 86 is scheduled per actor. The constructor at `0x00A60BFB..0x00A60C2A`
builds a record at actor `+0x68` with group 170 (dword at `0x010935B8`), name
`UPDATE_MODEL_TRANSFORM` and thunk `0x00A61180`, which jumps to vtable
`+0x158`. It links the record into the group list
(`0x00A60CC0..0x00A60CEA`) that also holds `UPDATE_AI_RAPTURE`, group 145,
whose callback `0x004E9700` reaches slot 142
([selected scene clock input](character-movement-displacement.md#selected-scene-clock-input)).
The [group walk](../resource/action-queue-scheduler-handoff.md#dispatch-and-argument-cleanup)
ascends, so within one walk slot 142 runs, sub-steps and final placement
included, before slot 86. This holds while both records stay linked and the
actor record keeps a zero offset; a carried actor moves its group by `0x32`
([carrier offset](goobbue-mount-resolver.md#selected-idle-request-and-update-ownership)).

INFERRED: the local player is swept once per scene update, from the current
body position to the last queued target, however many sub-steps the update had.
That one scene update is one presented frame was not traced.

## Capsule

STATIC. The activation routine calls controller slot 3, `0x007D5B00`, which
calls `0x00A681C0` with radius 0.5 (`0x00F62F60`) and height 2.0
(`0x00F62F64`). `0x00A681C0` derives a segment length of
`height - 2 * radius = 1.0` and a local centre of `(0, 1.0, 0)`, and
`0x00A692B0` builds the shape with an identity basis, `P+0x30 = 0.5`,
`P+0x34 = 1.0` and shape kind `P+0x20 = 2`. No actor scale enters this path.

## Segments and refusal

STATIC. `0x007D8080` starts with a budget of 5. It calls the dispatcher
`0x007D77E0` when any displacement component is nonzero.

- Proxy slot 4 `0x007D8EA0` returns `0.1 * radius`. The segment limit is twice
  that, 0.1.
- The cut is greedy: pieces of the full limit, then the remainder
  (`0x007D7895..0x007D78EB`). A displacement of 0.1667 gives 0.1 and 0.0667.
- Each segment goes to the resolver `0x007D70D0` with its own copy of the
  budget.
- A resolver result of true (the segment was cancelled) stops the remaining
  segments. Segments already committed stay. The cancelled segment's reduced
  budget becomes the shared budget (`0x007D7985..0x007D7989`), so the closing
  settle sweep starts with fewer retries.
- A segment whose budget reaches 0 sets the shared budget to 0. `0x007D8080`
  then writes the saved starting position back to `B`, discarding every
  segment of this move (`0x007D8127..0x007D814C`).
- With bit `0x200` clear, the dispatcher also runs the settle step each time
  the segment length accumulated since the last such step exceeds 0.2
  (binary64 at `0x00FC3368`). The settle sweep started by `0x007D8080` can do
  this too. A settle started from here does not nest again, and it receives a
  copy of the budget, so its exhaustion restores nothing
  (`0x007D7937..0x007D7959`).

## Admission

STATIC. The resolver does not cast a swept shape. `0x00B06790` adds the
segment to the body translation and `0x00B05FC0` collects the contacts the
capsule overlaps at that target. The mask is the collision matrix row of the
body's own group, passed unchanged (`0x007D7157..0x007D7187`). The filter is
the pair at `P+0x60`, set by the constructor to mask 2, expected 0, relation
equal.

A candidate shape is used when all of these hold
(`0x00B06330..0x00B063A6`):

1. It is not on the querying body.
2. Its group bit is in the mask. For group 6 the row is `0x00010026`, groups 1,
   2, 5 and 16.
3. Flag byte `+0x4B` has bit `0x01` clear and bits `0x18` both set.
4. For a non-mesh shape, shape word `+0x4E` has bit `0x02` clear.

For a mesh shape (type 8) the same comparator goes to the triangle leaves
`0x00B1F900`, `0x00B20480` and `0x00B21130`, which keep a triangle only when
`surface & 2 == 0` (`0x00B20E44..0x00B20E8B`, `0x00B20154..0x00B20196` and
`0x00B21898..0x00B218DA`).

This differs from the
[camera filter](camera-collision-query-filter.md), whose comparator tests bit
`0x01` of those words, and from the slot 167 ground query, which also clears
group 2 from its mask. Bit
`0x01` of `+0x4B` excludes the TriggerBox group 5 shapes (that bit is INFERRED
on the camera page). Character body groups 6, 7 and 31 are not in the row, so
this query does not collide actors with each other. Mounting is covered on the
[mounted movement page](mounted-movement-and-camera.md#collision-and-speeds).

## Contact resolver

STATIC, `0x007D70D0`. Each contact record holds a point at `+0x00`, a normal at
`+0x10` and a penetration depth at `+0x20`. The depth is signed, see
[handoff to the resolver](capsule-contact-generators.md#handoff-to-the-resolver-0x00b05fc0). `v` is the working displacement,
`m` the normalized displacement at entry of this level (a recursive level
enters with the reduced displacement), `up = (0, 1, 0)`, `h` the height of
the contact point above the current position, and `s` the float at rigid body
record `+0x60`. Proxy `+0x38 = c` and `+0x3C = radius * c`.

`0x00856EC0` calls `0x007D4530` on every evaluation with 70 degrees (dword
`0x46` at `0x012D150C`, only read by this routine). `0x00A68FC0` stores
`c = cos(70 degrees)`, about 0.342. This replaces the constructor default
0.7986 (`0x0109DB4C`). The capsule then has `radius * c` of about 0.171.

`s` is 0.05 (`0x0109C418`), written when the body record is allocated at
`0x00AFA149`. The setter `0x00AFB290` has no direct call, jump or stored
pointer in the image.

Contacts with a NaN normal x are skipped. The others are classified in order:

| Contact | Direction `d` | Magnitude `k` | Ground-like |
|---|---|---|---|
| `n.y >= c` | `up` | `n.y * depth` | yes |
| `n.y < c`, `n.y^2 < (1-c)^2` and `h < radius*c*(1-c)` (about 0.113) | `up` | `n.y * depth`, skipped when below 0.001 | yes |
| Any other | `n` | `depth` | no |

For each contact:

1. Skip it unless `-dot(m, d) >= 1e-5`. A level or rising segment therefore
   ignores every `up` direction contact.
2. If `dot(d, v) < 0`, set `v = v - dot(d, v) * d`. This is the slide. For a
   wall it uses the full three axis normal, not a flattened one.
3. If `k >= 2s` (0.1), add `-dot(m, d) * (k - 2s) * d` to `v`. This pushes out
   penetration beyond the margin.

After the list:

- When `|v|^2 <= 1e-6`, nothing is written and the result is true.
- When a contact changed `v` and budget remains, the budget drops by 1 and the
  resolver recurses with the new `v`. A position is written only from a level
  that needed no change, or after a child cancelled to true.
- When a level needed no change, `B` position plus its input displacement is
  written.
- What is written is always `B` position plus that level's own input
  displacement. After a child cancels, this is the input from before this
  level's adjustments, not `v`.
- A level holding a contact that is not ground-like, at least `2s` deep, does
  not write after a child returns true and returns true itself. Only a contact
  that passed the skip test in step 1 marks the level this way
  (`0x007D7586`, `0x007D764D`).
- With a changed `v` and no budget left, the level writes nothing and returns
  false.

The ground flag output is set for a `n.y >= c` contact with `h < radius * c`
on a segment that is not moving up. It is also set when `v` cancels, the flag
is clear, and the normalized sum of the steep contact normals has `y > 0.8`
(`0x00F9D4B4`).

## Ground settle

STATIC, `0x007D79C0`, capsule branch. It runs at the end of every swept move
whose budget is not exhausted, including a zero displacement, and periodically
as above, while bit `0x200` is clear.

It casts a ray from the capsule centre plus 2.0 along the capsule axis,
downward, length 7.0 (`0x00FC33C4`), with the same mask and `P+0x60` filter.
With no hit, the Rapture proxy changes nothing: the no-hit branch needs flag
`0x20`, which the constructor clears and no traced store sets.

With a hit, flag `0x01` (collision mode) sends it straight to a downward sweep
of `length + radius = 1.5` through the resolver (`0x007D7AFA`,
`0x007D7BD2..0x007D7C0D`). It then zeroes the vertical velocity `P+0x14` and
sets the grounded flag `0x08`.

INFERRED, by resolver arithmetic: this sweep holds the actor on the surface.
Downward segments stop at ground-like contacts. A capsule already more than
0.1 inside a ground contact receives the upward push-out and is committed
higher. That is how it can follow ground that the placement's rise rule
refused.

Without flag `0x01` the step sweeps only when the vertical velocity is not
positive and the ray distance is at most `length + radius + radius * t`, with
`t` 0.5 when grounded and 0.1 otherwise. Failing that it accepts the ground
flag passed in by the move's sweep, or, when already grounded, probes down
`0.5 * 0.05` and clears the grounded flag when no ground is met. This arm is not reached by a swept local actor under the flag
table above.

## Falling

STATIC. Two traced routes lower a swept local actor, besides the contact
response above:

1. Ground placement slot 165 sets the target height to the query hit, with no
   fall limit ([selected actor](ground-placement-acceptance.md#selected-actor-slot-165)).
   INFERRED from the [query inputs](../resource/attribute-resource-and-scene-binding.md#character-query-inputs):
   with `C+0x11E0` zero the ray starts 2 above and has length 7, so it reaches
   5 below. The sweep then moves the capsule toward that target.
2. The settle sweep of 1.5 described above. One move can contain several
   settle sweeps.

With no hit the placement keeps the current height and clears the accepted-hit
bit, so the next hit applies with no rise limit. No rule that refuses a
horizontal move for lack of ground was found in the placement or the proxy
route.

The controller callback `0x00A68500` calls proxy slot 5 with
`dt = count / 300000` (binary64 at `0x00F67020`), unless `C` virtual `+0xC8`
returns nonzero. The Rapture override `0x007D58C0`, when flag
`0x02` is set, adds `dt` times the world gravity vector (world `+0x10`) to the
velocity at `P+0x10`. While grounded with a velocity component along gravity
of zero or more, it removes that component instead. Bit `0x200` then zeroes
the velocity. The routine applies no speed limit and writes no position.
The world constructor `0x00AFF0E0`, called from `0x00AF92D0`, stores
`(0, -9.80665, 0, 0)` at world `+0x10` (binary32 at `0x010A9A00`). The only
dedicated setter found, `0x00AF9740`, has no direct call, jump or stored
pointer in the image. The base proxy slot 5 `0x00A693F0` does move its actor by velocity
under flag `0x04`, but the Rapture class replaces it. The settle step reads the
sign of the vertical velocity. No routine that turns it into displacement for
this proxy was found.

The [movement update switch](character-movement-displacement.md) on `C+0x1104`
has arms 0 to 3 and none was identified as a fall state. The grounded flag is exposed by controller slot 21
`0x00A685F0`. No consumer that selects a falling motion was traced.

INFERRED, from the placement and settle query lengths: the settle ray starts 3
above the capsule base and ends 4 below it, and the placement reaches 5 below.
When neither query meets an admitted surface, the move changes height only
through its contacts. A swept local actor can then move horizontally past a
ledge without descending until a surface comes within reach. The velocity
built by the gravity step does not change this.

## Slopes near the limit

INFERRED, by arithmetic on the resolver rules above. No slope was observed in a
client. A model with the mesh contacts is on
[capsule contact generators](capsule-contact-generators.md#behaviour-near-the-limits).

- A surface within 70 degrees of level (`n.y >= c`) has direction `up`. A level
  segment has `dot(m, up) = 0`, so it ignores the contact and moves into the
  slope. The following downward settle segments meet the same contact. Their
  downward part is removed, and once `n.y * depth` reaches 0.1 the excess
  pushes the capsule up. The actor climbs through the settle step.
- A steeper surface has direction `n`, the full normal, except for the low
  contacts of the next point. A level segment with
  horizontal part `v` into the slope is changed to `v - dot(n, v) * n`. For
  `n.y > 0` the result has a positive vertical part, so the slide itself
  deflects the segment up the face. The downward settle segments are deflected
  down the face by the same rule. The page does not establish the net height
  after both.
- A low contact (`h` below about 0.113 with `n.y^2 < (1-c)^2`) has direction
  `up`, so a level segment ignores it too.

## Other characters

STATIC. The traced group writers give character bodies groups 6, 7 and 31
([character group index](../resource/attribute-resource-and-scene-binding.md#character-group-index-and-collision-matrix),
which lists other group writers as open)
and the selected actor's row `0x00010026` holds none of them. Actors that are
not selected are written to their targets with no query. The body query
therefore never blocks on another player or an NPC body. Layout shapes placed
near an NPC are ordinary geometry and are outside this statement.

A separate rule runs for the selected actor only, in `0x007AAB30`, the tail of
the movement helper update `0x007B6C20`. It uses the actor `O` found by the key
at helper `H+0x08`
([movement displacement](character-movement-displacement.md)). Positions are
`H+0x10` for the selected actor and the virtual `+0x88` position of `O`, with
the vertical difference set to zero. The helper position is changed only when
all of these hold (`0x007AAB7D..0x007AACC3`):

1. `u32(O+0x2B70)` has bit `0x200` and `O` virtual `+0x258` returns true
   (`CharaActor` `0x006694E0`: bit `0x20` set and the low nibble zero).
2. The horizontal distance is below the sum of the two radii.
3. The selected actor's step from `0x007A7E50` at multiplier 1.0 is not zero.
4. The previous horizontal distance, stored at `H+0x44`, is greater than the
   current one.
5. `O` has no step of its own, or `dot(step of O, H - O) < 0`, that is `O` is
   moving away.

The new helper position is `O` plus the normalized horizontal offset times
`min(previous distance, radius sum)`, keeping the selected actor's height
(`0x007AACC5..0x007AAD3D`). The placements that follow use that position. The rule
therefore holds the distance already reached instead of pushing the actors out
to the full radius sum.

A radius is `scale.y * u8(record+0x25) * 0.1` (binary64 at `0x00FBAD50`). The
scale is actor virtual `+0x9C`. The record comes from the object at
`actor+0x2B10` through `0x00850FC0`, and only when its byte `+0x03` has bit
`0x80`. Otherwise the radius is 0.

The writer of `H+0x08`, and so which actor `O` is, is not established. No
other actor to actor positional rule was traced for the selected actor.

## Open

- UNPROVED: that nothing rewrites the world gravity vector at run time. The
  constructor and the setter were read, not every store through a world
  pointer.
- UNPROVED: that no other indirect call reaches controller slot 10 or slot 86
  between a placement and the scheduled slot 86 call.
- UNPROVED: which gameplay events call `0x007AA890`.
- UNPROVED: that no path writes rigid body record `+0x60` other than the
  allocator, so `s = 0.05` at run time. This is also the `s` of the ground
  placement rise rule.
- UNPROVED: who reads the velocity (controller slot 11 `0x00A68100`) or the
  grounded flag, and any fall animation chosen from them. A scan of the image
  for calls through `u32(X+0x18)` to vtable `+0x2C` or `+0x54` found no call on
  this controller. Callers that obtain the controller another way are not
  excluded.
- UNPROVED: the net vertical distance of one update when placement and nested
  settle sweeps combine. It depends on the contacts of each segment.
- UNPROVED: how retail behaves on slopes near the 70 degree limit or where the
  rise rule refuses the placement. [Slopes near the limit](#slopes-near-the-limit)
  is arithmetic only and no client run was observed.
- UNPROVED: the contact arithmetic of the plane and capsule to capsule routines
  listed in
  [query leaves](../resource/layout-shape-groups-and-flags.md#non-mesh-query-leaves).
  Cylinder, ellipse, hemisphere and convex pairs give one
  [solver contact](convex-collision-primitives.md#which-query-uses-which-method).
  Mesh, box and sphere contacts are on
  [capsule contact generators](capsule-contact-generators.md). `0x00B13D20`
  and `0x00B1D3A0` are dispatchers. The line leaves `0x00B0C970` and
  `0x00B0B040` belong to the ray and radius queries, not to the overlap route
  above.

## Reproduction

Read the vtables at `0x00FEE17C` (controller) and `0x00FEE210` (proxy).
Disassemble `0x007D8080`, `0x007D77E0`, `0x007D70D0`, `0x007D79C0`,
`0x007D58C0`, `0x007D5B00`, `0x007B6C20`, `0x00A67F80..0x00A68060`,
`0x00A60BFB..0x00A60CEA`, `0x00A681C0`, `0x00856EC0`,
`0x00B06330..0x00B063FC`, `0x00A5FF60..0x00A601E5`, `0x007AAB30..0x007AAE40`,
`0x00850FC0` and `0x00AFF0E0..0x00AFF1C0`. Read the floats at `0x00F62F60`,
`0x00F62F64`,
`0x0109C418`, `0x00FC33C4` and the dword at `0x012D150C`.

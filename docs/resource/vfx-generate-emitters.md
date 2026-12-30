# Qix emitters and generated motion

A veff effect spawns child units with the Generate controls. This page records
what the installed effects use, where the random draws come from, how the
Genesis graphs turn time into events, what the spawn handlers do with an event,
how the area shapes and the receiver controls turn the spawn payload into
motion, and the particle batch controls of the ManyGenerate family. It ends with
the math a renderer needs.

The tables the controls belong to are on the
[control module registry](vfx-control-module-registry.md) page, the arrays they
read are on the [effect data body](vfx-effect-data-body.md) page and the frame
update is on the [effect runtime](vfx-effect-runtime.md) page. The
[DrawResource page](vfx-drawresource-and-shaders.md) owns what a child unit
draws. The `generate` section and `install.emitters` census of
[`vfx_effect_runtime.json`](../../config/vfx_effect_runtime.json) hold the
machine-checked observations for `tools/verify_vfx_effect_runtime.py`.
The parser is `tools/vfx_emitter_body.py` and the reference math is
`tools/vfx_emitter_math.py`. The [shell observation](#generatetimearea-shell)
uses separate bounded checks. The identity and tier labels on the
[container page](vfx-qix-resource-container.md#identity-and-method)
apply here. Addresses are virtual addresses of the pinned `ffxivgame.exe`.

## What the install uses

The census counts control nodes and the effects that hold at least one. It covers
the banks below `client/vfx`, which hold 1,069 effects of version `0x1d`. 722 of
them hold an emitter control. The effects in the DAT files under `data/`, such as
those of the [weather layouts](weather-layout-effects.md), are not in it.

| Control | Nodes | Effects |
|---|---:|---:|
| `GenerateMaster` | 1,086 | 600 |
| `ManyGenerateFormSphere` | 191 | 145 |
| `ManyGenerateUnitTime` | 191 | 145 |
| `ManyGenerateMotionEmission` | 189 | 143 |
| `ManyGenerateDrawLine` | 183 | 140 |
| `ContinualPolygonNormal` | 96 | 86 |
| `GenerateTimeArea` | 85 | 62 |
| `GenerateTime` | 40 | 39 |
| `GenerateTimeVertex` | 20 | 18 |
| `ManyGenerateContinualPolygonNormalCylinder` | 4 | 3 |
| `ManyGenerateDrawObject` | 4 | 3 |
| `ManyGenerateDrawSimpleContinualPolygon` | 3 | 3 |
| `ManyGenerateMotionSphereRotation` | 2 | 2 |
| `ManyGenerateDrawPoint` | 1 | 1 |

The receivers that a spawn feeds are `Position3DGenerated` in the coordinate
variants Root (574 nodes), Local (352) and World (218), `Angle3DGenerated` in
Root (165), Local (28), World (16) and PureWorld (2), `Scale3DGenerated` in
Local (7) and Root (12), and `Position3DMapBindGenerated` Root (2). The registry
page counts declarations, so it lists 605 `GenerateMaster` effects. The census
counts nodes.

Every spawner holds a Genesis slot. The Genesis values belong to
`GenerateMaster` (1,086), `ManyGenerateUnitTime` (191), `GenerateTimeArea` (85),
`GenerateTime` (40) and `GenerateTimeVertex` (20), which is one value per node.
INFERRED from the install.

## Random source

STATIC. All emitter draws come from one MT19937 object. Its pointer sits at
`0x0137b780` and every draw loads it into `ecx` before calling `0x00e3f1b0`.

| Part | Address | Fact |
|---|---|---|
| Seed | `0x00bc3aa0` | The DefaultContext constructor calls `clock()` and passes the result to the generator constructor `0x00bc3980`. |
| Counter | `0x00bc39c4` | The constructor stores the address of the counter at `+0x9c4` into `+0x9c0`. |
| Fill | `0x00e3f040` | `state[0] = seed` and `state[i] = 1812433253 * (state[i-1] ^ (state[i-1] >> 30)) + i`. |
| Refill | `0x00e3f080` | The standard twist with matrix constant `0x9908b0df` and offset 397. Then it stores `0x26f` in the counter that `+0x9c0` points to. |
| Output | `0x00e3f1b0` | Decrements the counter, refills when the old value was -1, then tempers `state[0x270 - old]`. The masks are `0xff3a58ad` shifted left 7 and `0xffffdf8c` shifted left 15, which are the standard `0x9d2c5680` and `0xefc60000`. |

The counter makes the output index differ from the textbook order. After a refill
the first output is word 1, the 624th output tempers the pointer word at `+0x9c0`
(the address of the counter at `+0x9c4`) and the next call refills and outputs
word 0. A reimplementation may use a standard MT19937 because the seed is the
clock.

Draw conversions, STATIC from the constants and the instructions around
`0x00d9a741`:

| Draw | Rule | Constant |
|---|---|---|
| Unit | output word divided by 4294967295, stored as float. Range 0.0 to 1.0 | `0x010c6268` |
| Signed | signed output word converted to binary32, multiplied by 2^-31 and narrowed to binary32. Round-to-nearest can produce +1.0. | `0x010cfd40` |
| Integer up to n | `0x00e3f240` masks each output to the next power of two minus one and retries until `value - 1 <= n` as unsigned numbers. For n above 0 the value lies in 1 to n + 1 and a caller takes it modulo n + 1, which gives 0 to n | none |

## Graph time and the frame stage

STATIC. The graph update `0x00be4550` evaluates each polynomial binding at
`x = (unit time - segment start) / 5000`. The unit time is the tick word at
UnitNode `+0x8c`. It grows by the frame delta, which is scaled by the float at
`+0x94` when bit 6 of the flags at `+0x98` is set (`0x00bce8a4`). A new unit starts
at 0. One frame is 5000 ticks.

The walk starts at the segment the last update ended in and moves on while the
unit time has reached the next start tick. The start ticks compare as signed
integers, so the start `4294963412` of one installed binding is negative (a
one-off observation outside the census). At each boundary the module slot `+0x24`
runs and at the end the evaluator slot `+0x20` runs with `x`. For a polynomial
module `+0x24` is `0x00bec470`. It writes the constant term of the entered segment
plus the carried value. The routine behind module slot `+0x28` (`0x00bec710`)
changes the carried value when a looping unit
[rewinds](vfx-unit-loop-rewind.md#rewind). The
evaluator `0x00bec2c0` is the one on the [data body
page](vfx-effect-data-body.md#graph-records-and-polynomial-segments). A binding
whose start ticks do not rise walks one start at a time, so a segment is entered
only after every earlier start has passed.

For a unit node with bit 1 of `+0x98` set, the stage `0x00bc6690` runs a zero
delta pre-pass and then the graph update with the unit delta and time, the unit
time advance with child creation, the control calc pass and last the event pass
`0x00bcc830` when bit 14 of `+0x98` is set. STATIC. Other
[frame passes](vfx-unit-loop-rewind.md#frame-passes) run these steps over the
context unit lists. The root unit node takes `0x00bc6e30` instead. Which pass
first updates a unit created by a spawn is UNKNOWN.

A unit ends when its time reaches the end tick at unit entry `+0x28`. With bit 1
of the instance flags at `+0x0f` set, a time at or past the loop end
`+0x2c + +0x30` becomes `(time - loop end) % +0x30 + +0x2c` while the loops done
stay below the count at `+0x34`. STATIC at `0x00bce8a4` to `0x00bcea0e`.

The count byte is `0xff` in every installed unit. The check against it runs
first. On the `0xff` path the code stores no count and calls `0x00bb35d0` with
mask 1 on the object at UnitNode `+0x00`. The routine returns whether bit 0 of the
dword at `+0x28` of that object is set, and a true result ends the loop
(`0x00bce950` to `0x00bce96a`). The meaning of that bit is UNKNOWN, so whether a
looping instance repeats forever is UNKNOWN. The census counts 70 instances with
the loop bit (`loopInstances`). The end ticks of the 1,075 resolved
`GenerateMaster` children run from 25,000 (5 frames) through 1,135,000 (227
frames) with a median of 230,000 (`childEndTicks`). INFERRED from the install.

## Genesis graphs

A Genesis graph is a unit graph of module `StandardPolynomialGenesis` or
`StandardPolynomialSureGenesis`. The polynomial is the cumulative number of
events and not a rate. The value object keeps the constant term at `+0x00` and the
number already emitted at `+0x0c`. STATIC, `0x00becfa0` and `0x00bed1b0`.

| Rule | Where | Fact |
|---|---|---|
| Gate | `0x00becfdd`, `0x00bed1bb` | A nonzero dword at `[[value +0x04] +0x10]` makes the burst routine store the constant term and the elapse routine store `N(x)` into `+0x00`, and both emit no event. The dword is the link to a random value, whose routine then emits the events. See [random Genesis graphs](#random-genesis-graphs). |
| First update | `0x00becfc0` | A degree 0 first segment emits the truncated constant term. |
| Entering a segment | `0x00becfc0` | A degree 0 segment emits the truncated constant term minus the number emitted. A segment of degree 1 or 2 emits nothing here. |
| Degree 1 | `0x00bed5c9`, `0x00bed774` | The peak count is `c0 + c1 * x` for `c1 > 0` and `c0 + c1 * max(x - span, 0)` otherwise. |
| Degree 2 without a quadratic term | `0x00bed2c2` | The peak is `c0 + c1 * x` for `c1 >= 0` and `c0 + c1 * (x - span)` otherwise. |
| Degree 2 | `0x00bed2fe` | With `h = c2 / 2` the peak is `N(vertex)` when the vertex `-c1 / (2h)` lies in `[x - span, x]` and is at least `N(x - span)`. Else it is the larger of `N(x - span)` and `N(x)`. |
| Emission | `0x00bed3fb` | No event when the peak is below the number emitted. Otherwise `n = trunc(peak - emitted)` events and the emitted count grows by `n`. |

`x` is the segment time of the sub-interval end and `span` is the length of the
sub-interval in frames. A step that crosses a segment start splits into one
sub-interval per segment. The coefficients use the layout of the polynomial
segments, so `N(t) = c0 + c1 * t + 0.5 * c2 * t^2`.

The event count of a step stays `n`. For a degree 2 segment with `c2 > 0` the
routine evaluates `N(x)` through `0x00beca90` and queues the first
`m = trunc(N(x) - emitted)` of the `n` events with one shared age
(`0x00bed44c`). The loop at `0x00bed4f0` then solves the ages of events `m + 1`
to `n` with the root solver `0x00becda0`. With `c2 > 0` the vertex is the
minimum of `N`, so the peak is the larger of `N(x - span)` and `N(x)` and `m`
does not exceed `n` apart from float rounding. The one exception is a vertex
that lies exactly on `x - span`: the peak is then `N(x - span)`, the `m` events
are still queued and the emitted count grows by `n` only. The reference math
does not model that case. The census counts 28 degree 2 segments with `c2 > 0`
(`risingQuadraticSegments`). A one-off check outside the census found no `c1 = 0`
among them. STATIC for the reads, INFERRED for the bound on `m`. The age is the
number of ticks between the event and the end of the step. No handler traced here
reads it, so only the event counts matter.

The installed forms, counted in bindings and segments:

| Module | Bindings | Segments | Degree 0 | Degree 1 | Degree 2 |
|---|---:|---:|---:|---:|---:|
| `StandardPolynomialSureGenesis` | 1,231 | 2,307 | 155 | 1,835 | 317 |
| `StandardPolynomialGenesis` | 191 | 358 | 30 | 322 | 6 |

The common shapes are `t0:d1[1, r] t(k):d1[n, 0]`, a straight count that reaches
`n` after `k` ticks, and `t0:d2[1, a, b] t(k):d2[n, 0, 0]` with a bent count. The
second segment holds the exact total, so the handoff emits the last whole event
that the float arithmetic left short. A sample is `t0:d2[1, 1.4478, -0.0807]
t40000:d2[10, 0, 0]`, which emits 10 events in 8 frames. The sure and the plain
form differ in the buffer that holds the events. The two buffers belong to the
GenesisManager `0x00bd4cf0` and the module id bit `0x10` selects the sure one.
INFERRED. The capacity of the plain buffer is UNKNOWN.

### Random Genesis graphs

A Genesis slot whose [random index](vfx-effect-data-body.md#slot-record-16-bytes)
is not `0xff` adds a `RandomPolynomialGenesis` or `RandomPolynomialSureGenesis`
binding to its standard one. STATIC:

- The builder stores the standard value object at `+0x10` of the random value
  object and the reverse (`0x00bf6bc0`, `0x00bf7070`). The second store is the
  dword that the gate above tests.
- The count is `N(x) + amplitude(x) * r`. `N(x)` is the value that the standard
  routine stored and the amplitude is the random graph (`0x00bf3d80`,
  `0x00bf3df0`).
- For value kind 0, `r` is drawn once when the value is constructed
  (`0x00bf3d20`, `0x00bf3f80`) and then held. Slot byte `+0x05` gives its range:
  0 is -1 to 1, 1 is 0 to 1 and 2 is -1 to 0 (`0x00bf3ed0`).
- `0x00bf3b10` emits `trunc(count - emitted)` events with one shared age and
  adds that number to the emitted count. It has no peak search. It runs from the
  elapse routine `0x00bf3d80`. The construct and segment routines only store the
  count.

The census holds 1 `RandomPolynomialGenesis` and 4 `RandomPolynomialSureGenesis`
bindings. A separate count over 920 effects in the DAT files under `data/` found 18
and 86, in 18 and 61 effects. Two units there could not be read.

## Event handlers

STATIC. The enqueue `0x00bd48a0` stores the event with its age in one of the two
buffers of the effect. The event pass calls descriptor slot `+0x9c` of the control
node that owns the Genesis slot once per event, with the work buffer, the control
parameter block, a flag and the age (`0x00bdb780`). The handlers of the emitters:

| Control | Slot | Address | Role |
|---|---|---|---|
| `GenerateMaster` | `+0x9c` | `0x00d6ad10` | Spawn one child when the chance passes. |
| `GenerateTime` | `+0x9c` | `0x00d6b380` | Spawn one child at the emitter. |
| `GenerateTimeArea` | `+0x9c` | `0x00d6b540` | Spawn one child on a random shell. |
| `GenerateTimeVertex` | `+0x9c` | `0x00d6b890` | Spawn one child at a [model vertex](#generatetimevertex). |
| `ManyGenerateUnitTime` | `+0x9c` | `0x00d79bb0` | Count one particle with a chance. |

None of the handlers uses the age. A handler of a node that has no child unit
does nothing.

## GenerateMaster

The block of a `GenerateMaster` control holds a pointer to the record and a kind
byte at `+0x04`. The kind is 1 in all 1,086 installed blocks and the calc body
`0x00d6ad50` acts only on kind 2, so the calc does nothing. The record, STATIC:

| Offset | Width | Field |
|---|---:|---|
| `+0x00` | 12 | Spawn step. The handler adds it to the three floats at node work `+0x30` after every call. |
| `+0x0c` | 4 | Base chance, f32. 1.0 in 1,074 nodes. |
| `+0x10` | 12 | Camera gate: near, far and the chance beyond far. |
| `+0x1c` | 8 | Child reference: a pointer and a kind byte at `+0x20`. |
| `+0x21` | 1 | Bit 0 enables the camera gate. Set in 49 nodes. |
| `+0x24` | 8 | Area reference: a pointer to the area record and a kind byte at `+0x28`. |
| `+0x2c` | 4 | Chance spread, f32. 0.0 in 1,083 nodes. |

A child reference of kind 1 points to a cell that holds the payload offset of a
unit entry. 1,075 of the 1,076 kind 1 references land on a unit entry. Kind 2
points to a list of weights and child pointers and picks one by a unit draw times
the weight sum (`0x00d819f0`). 10 nodes use it and their pointer cells are not
resolved by the parser. UNKNOWN.

One event runs these steps in `0x00d9a710`. STATIC unless stated.

1. Draw a signed word `s`, then a unit word `u`. The chance is
   `p = base + spread * s`. The handler stops when `u > p`.
2. When the gate bit is set, the spawner position and the camera position give a
   distance `d`. The camera position is the translation of the inverse of the
   matrix that the effect context returns, INFERRED. With a far-chance of 1.0 or a
   `d` at or below `near` the spawn stays. Otherwise the chance is `far-chance` for
   `d >= far` and `1 - (d - near) / (far - near) * (1 - far-chance)` inside, and
   one more unit draw above that chance drops the spawn (`0x00d99da0`).
3. Resolve the child unit and create it (`0x00e3a3c0`). Without a child the
   handler logs an error and stops.
4. Sample the area record (below) into the payload.
5. Send the payload to the receivers of group 0, 1 and 2 (below).
6. After the call returns, the spawn step is added to the sum at node work
   `+0x30`. This also happens when the chance or the gate stopped the spawn.

The census of the 1,086 nodes: area kinds 0 (199), 1 (616), 2 (26), 3 (30), 4
(215), the surface bit in 231 spheres, 2 boxes and 22 cylinders. 1,004 of the
1,075 resolved children contain a DrawResource node. INFERRED from the install.
The child holds its own color, matrix and DrawResource nodes and the spawn adds no
other link, so a particle is drawn by the unit-local links of
[the DrawResource page](vfx-drawresource-and-shaders.md#the-drawresource-module).

## Area record and shapes

The area record starts with slot references. A slot reference is two s16 values,
the graph index in the unit list and the binding index in that graph. The area
reader `0x00d9a5c0` resolves the speed scalar at `+0x00` and the acceleration
scalar at `+0x04` for the payload. The reference at `+0x08` gives the drag factor.
The references at `+0x0c`, `+0x10`, `+0x14` and `+0x18` give the angular speed,
the angular acceleration, the scale speed and the scale acceleration. STATIC.

| Offset | Width | Field |
|---|---:|---|
| `+0x1c` | 1 | Distance scale flag. A nonzero value scales the sampled position by a camera dependent factor. The factor is not decoded. |
| `+0x1e` | 1 | Bit 0 selects the surface. Bits 1 to 6 are three pairs for the x, y and z axis. |
| `+0x20` | 4 | Sphere and cylinder: radius slot reference. Box: first spread float. |
| `+0x24` | 4 | Sphere and cylinder: radius jitter float. Box: second spread float. |
| `+0x28` | 4 | Cylinder: height slot reference. Box: third spread float. |
| `+0x2c` | 4 | Cylinder: height jitter float. Box: half extent slot reference. |

The sampler `0x00d99f50` draws the three axis values first, in the order x, y, z.
A flag byte with no bit in `0x7e` returns a zero position and direction. The pair
`(a, b)` for an axis gives a unit draw `u` as `2u - 1` for `(1, 1)`, `u` for
`(1, 0)`, `-u` for `(0, 1)` and 0 for `(0, 0)` (`0x00d999e0`). Each axis consumes a
draw even when its pair is `(0, 0)`.

| Kind | Name | Rule after the axis draws `v` |
|---|---|---|
| 0 | point | Position and direction stay zero. |
| 1 | sphere | Draw `j`. `r = radius + jitter * j`. Without the surface bit draw `k` and `r = r * k`. Position `normalize(v) * r`. |
| 2 | box | Find the axis of the largest value by comparing `abs(v[i]) >= best`, where `best` is the signed value kept so far. The surface bit sets that component to +1, or to -1 when it is not above zero. Then draw one unit word per axis. Component `i` is `(draw_i * spread_i + extent_i) * v[i]`. |
| 3 | cylinder | `angle = atan2(v.x, v.z)`. Draw `a` and `h` and set `r = a * radius` and `H = height + height_jitter * h`. With the surface bit the sample is a cap when the horizontal length of `v` is below `abs(v.y)`. The cap sets `y = +1` or `-1` by the sign of `v.y`. Otherwise `r = radius`. Draw `j` and add `radius_jitter * j`. Position `(cos(angle) * r, H * y, sin(angle) * r)`. |
| 4 | model vertex | Calls `0x00d996b0` with the model resource of node work `+0x2c`. INFERRED. The vertex choice is UNKNOWN. |
| 5 | unchanged | Position and direction stay zero. |

The direction is `normalize(position)` for the sphere and the box. A vector of
zero length stays zero. The cylinder direction is `normalize((x, 0, z))`. The
draw order inside kind 3 is `a`, `h`, `j`. The compare of the box takes the signed
best value, so a negative value found early makes any later axis win. The shapes
are STATIC at `0x00d9a164` to `0x00d9a50f`.

## Payload and receivers

A spawn builds one payload. The offsets are bytes. STATIC from the builder and the
three receivers.

| Offset | Width | Group 0 | Group 1 | Group 2 |
|---|---:|---|---|---|
| `+0x00` | 16 | position | euler angles | scale |
| `+0x10` | 16 | direction | unused | unused |
| `+0x20` | 16 | unused | speed | speed |
| `+0x30` | 16 | unused | acceleration | acceleration |
| `+0x40` | 4 | speed scalar | unused | unused |
| `+0x44` | 4 | acceleration or drag | unused | unused |
| `+0x48` | 1 | bit 0 drag mode | unused | unused |

Group 0 goes to the `Position3DGenerated` nodes of the child, group 1 to the
`Angle3DGenerated` nodes and group 2 to the `Scale3DGenerated` nodes. The control
entry holds a list per group at `+0x08` as 8 byte pairs of a pointer and a count.
A list holds u16 indices into the node order of the child unit. The census confirms
the module of every listed node, with 939 position, 185 angle and 19 scale
receivers among the resolved `GenerateMaster` children.

The group 0 payload carries the area sample (`+0x00`, `+0x10`) and the scalars
(`+0x40` is the speed reference value and `+0x44` the acceleration reference
value). When the drag reference is not 1.0 the builder sets bit 0 of `+0x48` and
stores the drag factor in `+0x44`. It then transforms position and direction by the
coordinate id of the first group 0 receiver, read from descriptor `+0x58`
(`0x00e3a360`, `0x00d98f00`):

| Id | Coordinate | Transform |
|---:|---|---|
| 0 | World | Position by the spawner matrix, direction by its rotation part. |
| 1 | Root | The same, then by the matrix returned by `0x00420200` on the effect root. That routine is a 4x4 inverse. INFERRED. |
| 2 | Local | None. |
| 3 | PureWorld | None. |

Descriptor `+0x50` is 1 for every `Generated` receiver. The manifest lists the 16
receivers and the verifier compares both words with the image.

The group 1 payload holds the euler angles of the spawner matrix plus the spawn
step sum, the angular speed and the angular acceleration. The group 2 payload
holds the lengths of the first three matrix rows, the scale speed and the scale
acceleration. The matrix to angle conversion is `0x00823740`. INFERRED.

Each receiver keeps the payload at message type 2 and counts ticks from its own
construction. With `t = ticks / 5000`:

| Receiver | Output |
|---|---|
| `Position3DGenerated` | `base + origin + dir * speed * t + dir * accel * t^2 / 2` before any expression |
| `Angle3DGenerated` | `parent + origin + speed * t + accel * t^2 / 2` |
| `Scale3DGenerated` | `parent * (origin + speed * t + accel * t^2 / 2)` |

The position calc reads its base pointer from work `+0x60` at
`0x00BA5264`. See the [selected standard slot](#selected-generated-position-input)
for the graph and expression join. The position output has a fourth
value of 1.0. STATIC at `0x00BA5260`, `0x00BA5CB0` and
`0x00BA6320`. In the drag mode the position receiver keeps the line
`L = origin + dir * speed * t`, a running sum and a factor that starts at 1.0. Each
update adds `(L - previous L) * factor` to the sum, then multiplies the factor by
the drag value and the output before any expression is `base + sum`. The damping therefore applies once
per update and not per tick. STATIC at `0x00ba52a2` and INFERRED for the reading.

### Selected generated position input

The Limsa child uses `Position3DGenerated:GendNormal:CoordLocal` at
descriptor `0x01301D90`. Descriptor fields `+0x2C/+0x30` hold
`0x60/1`, static link count `+0x38` is zero and expression fields
`+0x3C/+0x40` hold `0x64/1`. Calc slot `+0x78` is
`0x00BA5260`. STATIC.

The selected control's one slot at file `0x10C0` has graph bytes
`(1, 0, 0xFF)` at `+0x09..+0x0B`. The builder reads graph A index
at `0x00BDBA70` and binding index at `0x00BDBA99` on the
`0xFF` random-index branch. The store at `0x00BDBB05..0x00BDBB0D`
puts the selected value pointer at work `+0x60` for this descriptor.
The selected standard polynomial XYZ binding starts with
`(0, 7.556225776672363, 0)` at tick zero. STATIC for the field and
pointer reads, INFERRED for the decoded graph components.

At `0x00BA5478..0x00BA54C9` calc adds the pointed-to XYZ to the
generated motion and writes the resulting XYZ and a fourth lane of
1.0. The selected expression word at file `0x1424` is
`0x10000000`. The [expression decoder](vfx-effect-data-body.md#link-codes)
therefore leaves work `+0x64` null, and `0x00BA54CE..0x00BA54DF`
skips the expression helper. STATIC. The installed XYZ curve remains
an input to the local result. The child's downstream
[parent matrix](limsa-rain-presentation.md#position-calculation-and-child-link)
is a separate dependency.

Reproduce the PE loads and branches with LLVM x86-32 disassembly at
`0x00BDBA22..0x00BDBB12`, `0x00BDC307..0x00BDC3EB`,
`0x00BA5260..0x00BA529C` and `0x00BA5478..0x00BA54DF`.
Read the descriptor words from the PE section map and the selected
slot and expression from the identified DAT below.

## Child units

A spawned child is a full unit node. `0x00bce540` creates it through the UnitNode
constructor `0x00bcd8c0`, which clears the time. Its own polynomial graphs, such as
the color, scale and alpha curves, run at that time by the rules above, so the
curves of a particle start at the segment 0 of each binding at the moment of the
spawn. STATIC for the creation and the time. The color, matrix and DrawResource
nodes of the child read the receiver outputs through unit-local links, and 1,004
of the 1,075 resolved `GenerateMaster` children hold at least one DrawResource
node. INFERRED from the install. The child ends at its end tick, see the section
on graph time.

## GenerateTime and GenerateTimeArea

`GenerateTime` has the record fields child pointer at `+0x0c`, gate flags at
`+0x10` and the camera gate floats at `+0x00`. Its handler tests the density factor
of the manager (`0x00e3a100`), then the camera gate, creates the child and sends a
zero payload to group 0 after the transform of the spawner matrix. The child starts
at the spawner position with zero speed and acceleration. STATIC. The density
factor is the current global Qix manager's binary32 at `+0x2C`. It keeps a
spawn when it is 1.0 or more and otherwise with that chance.
`GenerateMaster` does not test it.

### Density owner and constructed value

STATIC. `GenerateTimeArea` passes its work pointer at `0x00D6B597`
to the call at `0x00D6B5A1`. The checked `0x00E3A100` body does not
read that argument. Calls at `0x00E3A103/0x00E3A10A/0x00E3A111`
reach `0x00BAAEA0`, `0x00BAAF30` and `0x00E3AF80`.
They read global `0x01367F44`, return root `+0x20`, then read the
binary32 at that object's `+0x0C`. The effective input is therefore
root `+0x2C`, independent of the supplied work pointer. The reader
contains no null-root guard. The adjacent predicate `0x00E3A170`
uses the same settings object but reads `+0x10` through `0x00E3AF90`.
Those are distinct inputs.

The constructed root route is
`0x00A4C0B0 -> 0x00A4BAE0 -> 0x00B947E0 -> 0x00BABE70`.
The latter passes root `+0x20` at `0x00BABE90` to initializer
`0x00E3AF20` at `0x00BABE9D`. The initializer loads binary32 1.0
from `0x00F54F70` and writes settings `+0x08/+0x0C/+0x10/+0x14`
at `0x00E3AF37..0x00E3AF46`. The store at `0x00E3AF3C` therefore
initializes root `+0x2C` to 1.0. After successful allocation and normal
constructor return, `0x00A4C140` publishes that root at `0x01367F44`.
The allocation-failure branch instead writes zero at `0x00A4C15A`.

With that root retained and its constructed density unchanged at the
reader, the 1.0 comparison at `0x00E3A119..0x00E3A129` passes without
consuming a random word. That result applies while the constructor's
value remains current. The selected
[Limsa rain](limsa-rain-presentation.md#selected-rain-camera-placement)
uses this shared reader, without a separate weather-ID argument here.
The current root, any intervening settings write and retention between
publication and the emitter callback remain UNKNOWN. The constructor
constant does not establish an immutable runtime setting.

Ghidra CLI located the calls and constructor chain. LLVM objdump 21.0.0
and section-mapped reads of the pinned PE checked the call operands,
getter bodies, initializer stores, constant and global publication.
The evidence is static.

### GenerateTimeArea shell

STATIC. LLVM objdump 21.0.0, Ghidra disassembly and PE section reads check
the handler, selector table, math helpers and constants. Python `struct`
and the effect body parser check the selected record below.

Descriptor `0x013126C0` slot `+0x9C` selects handler `0x00D6B540`. A null
child pointer at record `+0x0C` returns before the density gate.
`0x00D6B5A1` calls the same `0x00E3A100` density test as `GenerateTime`.
For finite density `d`, `d >= 1` passes without a draw. Otherwise the
test draws one unit value and passes when `draw <= d`.

After density passes, bit 0 of record `+0x10` selects the camera gate.
`0x00D9A6B0` passes the spawner translation row and the fourth row
returned by `0x00420200` on the effect context matrix to `0x00D99DA0`.
For finite inputs, far chance equal to 1 or XYZ distance at or below
near passes without a draw. The other cases draw once and admit when
`draw <= chance`. Chance equals far chance at or beyond far and varies
linearly from 1 to far chance between the thresholds. The record holds
near, far and far chance at `+0x00/+0x04/+0x08`.

| Record offset | Shell input |
| --- | --- |
| `+0x20` | XYZ scale, three binary32 values |
| `+0x2C` | Base radius |
| `+0x30` | Authored XYZ Euler angles, in radians |
| `+0x3C` | Radius spread |

The shell helper `0x00D990C0` uses the shared RNG at `0x0137B780`.
Its calls at `0x00D990D3/0x00D99108/0x00D9913D/0x00D991AF` reach
`0x00E3F230 -> 0x00E3F1B0`. Each draw converts signed32 to binary32,
widens and multiplies by binary64 `2^-31` at `0x010CFD40`, then
narrows to binary32. The first three also multiply in binary64 by
`3.1415927410125732` from `0x00F62F48` and narrow to binary32.
They supply Z, Y and X angles in draw order. The fourth draw supplies
`radius = base + spread * signedDraw`, evaluated in binary64 and
narrowed once. Density and an enabled camera gate can advance the same
RNG before the shell calls.

Both angle matrix calls pass selector 4 at `0x00D991A1/0x00D99243`.
The selector table at `0x00D95D4C` reaches `0x00D95AA8` in
`0x00D95350`. Its orientation in row-vector convention is
`Rz(z) * Rx(x) * Ry(y)`. With the usual sine and cosine abbreviations,
the branch builds these three rows before applying the Z rotation.

| Row | Value |
| --- | --- |
| A | `(cosY, 0, -sinY)` |
| B | `(sinX*sinY, cosX, sinX*cosY)` |
| C | `(cosX*sinY, -sinX, cosX*cosY)` |

It writes `cosZ*A + sinZ*B`, `cosZ*B - sinZ*A`, C and the homogeneous
row through `0x00D95B7E..0x00D95BEB` and `0x00D95941..0x00D9595B`.
The all-zero angle branch at `0x00D953CB..0x00D953DA` copies the
[initialized identity source](vfx-model-material-values.md#value-area-construction-reset-and-predefined-conditions).

Let Q be the random rotation, E the authored rotation, S the diagonal
scale and T(p) the translation with fourth row `(p.xyz, 1)`.
The [shared row-product contract](vfx-root-matrix-mode-zero.md#conditional-equation-and-simd-boundary)
gives the following operand order.

| Locator | Operation |
| --- | --- |
| `0x00D9921E` | `p = (radius,0,0,1) * Q` through `0x0042EC50`. |
| `0x00D99254/0x00D99269` | `0x00430350` builds `S = diag(sx,sy,sz,1)`. `0x0042EDB0` computes `S * E`. |
| `0x00D992D2/0x00D992E7` | `0x00430430` builds `T(p)`. `0x0042EDB0` computes `T(p) * (S * E)`. |
| `0x00D99335..0x00D9933E` | The helper copies the final matrix's fourth row as the position source. |
| `0x00D6B680..0x00D6B684` | The caller supplies the same stack address as the fourth-row output to `0x0053B750`, which writes a separate direction vector. |

For finite values without overflow, the position is the sampled XYZ scaled
per axis and then rotated by E. The direction derives from that same XYZ.
The normalizer squares the source at `0x0053B78D`. The shuffles
and rounded adds at `0x0053B793..0x0053B79E` produce
`(z*z+x*x)+y*y`, `(x*x+y*y)+z*z` and `(y*y+z*z)+x*x` in XYZ.
The operation at `0x0053B7A9` forms a reciprocal-square-root estimate
per lane, then the following arithmetic refines it using 1.0 and 0.5.
The zeroed register at `0x0053B7B0` and ordered less-than comparison
at `0x0053B7B3` select `0 < sum` per lane. The mask at
`0x0053B7DB..0x0053B7E1` chooses the normalized lane on true and the
source lane otherwise. The shuffle at `0x0053B7E7..0x0053B7EA`
restores the fourth source lane. The precision of a portable
normalizer and behavior under subnormal inputs remain separate from
these static instructions.

The handler samples before child creation at `0x00D6B6D6`. A nonnull
child and nonempty group 0 precede the coordinate transform at
`0x00D6B720`. Helper `0x00E3A360` reads the first listener's
coordinate ID from descriptor `+0x58`.
The message-2 loop at `0x00D6B730..0x00D6B749` sends to group 0.
The written fields are position XYZ at `+0x00`, direction XYZ at
`+0x10`, speed and acceleration at `+0x40/+0x44` from work slot
pointers `+0x20/+0x24`, and cleared bit 0 at `+0x48`. The builder
leaves the other lanes unspecified. The [receiver contract](#payload-and-receivers) owns coordinate
transforms and motion. The census counts 84 of 85 nodes with a resolved
child, all using group 0 only.

In the [selected Limsa rain effect](limsa-rain-presentation.md#concrete-request-decoder-and-selected-rain-draw-records),
`data/89/8D/00/54.DAT` is 9616 bytes with SHA-256
`d71826ba3098594b97ddca10724a46d47eaedae68164052643733fded2cacfbc`.
Control 10 uses the block at file `0x24D0` with scale
`(1, 2.200000047683716, 1.399999976158142)`, radius base `2.5`,
spread `0.699999988079071`, zero angles and clear camera gate.
The group 0 target is child unit 1's local node 1, whose
`Position3DGenerated:GendNormal:CoordLocal` descriptor
`0x01301D90` supplies ID 2. On the admitted path with the identity
source retained, the sampled position and its sample-derived direction reach
the local message without a matrix multiply in `0x00D98F00`.
Slot records at file `0x11C0/0x11D0` select the
constant speed `0.0010000000474974513` and acceleration `0.0`.
These authored inputs leave live density, RNG state and event time open.

### GenerateTimeVertex

STATIC, from Ghidra and Capstone disassembly. Descriptor `0x013127a8` slot
`+0x9c` selects handler `0x00d6b890`.

1. Return when the spawn model is missing or the child pointer at record `+0x0c`
   is null.
2. Apply the [density test](#density-owner-and-constructed-value) `0x00e3a100`,
   then the camera gate `0x00d9a6b0` when bit 0 of record `+0x10` is set.
3. Read the current vertex of the spawn model (`0x00d98bb0`) and transform it by
   the matrix of its model node. The direction is the normalized result.
4. Create one child (`0x00e3a3c0`), apply the coordinate transform of the first
   group 0 receiver and send the same payload to groups 0, 1 and 2. Without a
   group 0 receiver nothing is sent.
5. Step to the next vertex (`0x00d99500`). An early return, a failed gate, vertex
   read or child creation skips this step.

| Record offset | Width | Field |
|---|---:|---|
| `+0x00` | 12 | Camera gate: near, far and the chance beyond far |
| `+0x0c` | 4 | Child pointer |
| `+0x10` | 1 | Bit 0 enables the camera gate. Bit 1 rebuilds the mesh order when every mesh is used |
| `+0x14` | | Model reference |
| `+0x34` | 4 | Mesh name pointer. An empty name uses every mesh of the node, any other name only that mesh |
| `+0x39` | 1 | 0 shuffles the mesh order |
| `+0x3a` | 1 | 0 shuffles the vertex order |

The vertex choice is a shuffle without replacement. `0x00d99350` fills an index
list and, for a clear order byte, swaps each entry with a random one from the
[shared generator](#random-source). `0x00d993f0` builds both lists at setup
(`0x00d6b7d0`). The step takes the next vertex of the mesh, then the next mesh
with a new vertex list. After the last mesh, bit 1 of `+0x10` rebuilds the mesh
order too. With the bit clear the mesh order restarts unchanged and the vertex
list is still rebuilt. A named mesh is a list of one (`0x00d98b43`).

The [lightning effects](weather-layout-effects.md#lightning) use this control.

## ManyGenerate batches

The census finds 181 units that carry `ManyGenerateFormSphere`,
`ManyGenerateMotionEmission`, `ManyGenerateUnitTime` and `ManyGenerateDrawLine`
together. INFERRED from the install.

`ManyGenerateUnitTime` is the trigger. Its construct `0x00d79b70` zeroes the
pending count and sets the mode byte at work `+0x18` to 1. Its event handler
`0x00d79bb0` draws a unit word and adds 1 to the pending count when the draw is
not above the float of its second slot. Its calc
`0x00d79b90` moves the pending count to the per-frame particle count at work
`+0x14` when the delta is nonzero. STATIC. The spawn engine `0x00d92650` reads that
count in mode 1 and creates that many particles per frame. Mode 2 spaces particles
along the travel distance of the emitter and no installed effect uses it.
INFERRED for the mode names.

Each particle gets its start state from two routines:

* `ManyGenerateFormSphere` (`0x00d8ff8d`): three draws of `0.5 * s` give a cube
  vector, the record center is added, bit 0 of `+0x1d` takes the absolute value of
  the y axis, the direction is the normalized vector and the radius is
  `rec[0x0c] + rec[0x10] * s`. The transform of the position into the effect is
  UNKNOWN.
* `ManyGenerateMotionEmission` (`0x00d8f410`): `speed = rec[0x0c] + rec[0x1c] * s`
  and `drag = rec[0x2c] + rec[0x3c] * s`. Then each velocity axis `i` is
  `rec[4i] + rec[0x10 + 4i] * (s * 0.5)` with a sign flip when a further signed draw
  times 3 is below 1, and each acceleration axis follows the same rule with the
  records at `+0x20` and `+0x30`. When the drag is exactly 1.0 the direction times
  the speed is added to the velocity. The draw order is speed, drag, then a jitter
  and a sign draw for each of the six axes. The record offsets follow from the work
  buffer offsets the routine reads and from the values 0.075, 0.025 and 1.0 that
  one installed record holds (a one-off observation outside the census). INFERRED,
  because that the work buffer is the veff record is not shown.

The step of every particle is `0x00d942a0`. With `dt = ticks / 5000` the position
becomes `p + (v + a * dt / 2) * dt` and the velocity `v + a * dt`. STATIC.

`ManyGenerateDrawLine` sets the lifetime of a line in `0x00d72fb0`. The lifetime
is `(rec[0x2c] + n) * 5000` ticks with `n` an integer in 0 to `rec[0x50]`. The
history length is `rec[0x0d] + m` with `m` in 0 to `rec[0x54]`. One installed
record holds 16 and 8 for the lifetime and 2 and 2 for the history (a one-off
observation outside the census), which gives 16 to 24 frames. The routine is
STATIC and the record offsets are INFERRED like those above. How the line is
drawn, the form transform, the clamps of the motion record at `+0x40` and the
other draw controls are UNKNOWN.

## Emitter math

1. Seed one MT19937 with the clock or any value. Convert a word to a unit draw by
   `word / 4294967295` and to a signed draw by `int32(word) * 2^-31`.
2. Keep one unit time per unit in ticks, starting at 0. Advance it by the frame
   delta times the unit time scale and evaluate every graph at
   `x = (time - segment start) / 5000`. Walk the segments one start at a time with
   signed starts.
3. For every Genesis binding of a unit keep a segment index and an emitted count.
   A binding with a random graph follows the
   [random Genesis rules](#random-genesis-graphs) instead. For the others each
   update emits
   `trunc(peak - emitted)` events per sub-interval with the peak rules above, and
   `trunc(c0 - emitted)` when a degree 0 segment is entered or first read. Deliver
   each event once to the control that owns the slot.
4. On a `GenerateMaster` event run steps 1 to 6 of the section above. Draw order
   matters only when a replay of the client is needed.
5. Sample the area kind with the three axis draws first. Build the payload and
   apply the coordinate id of the first position receiver.
6. Create the child unit. Its position, angle and scale come from the receiver
   formulas with `t` counted from the child's creation. Its color, matrix and
   DrawResource nodes read those outputs through their unit-local links.
7. End the child when its time reaches the end tick of its unit entry, or loop it
   by the loop fields when the instance sets the loop bit. Whether the loop
   repeats depends on the UNKNOWN flag test of the graph time section.
8. For `ManyGenerate` units count one particle per accepted event, give each
   particle the form and motion start state, step it by `p + (v + a * dt / 2) * dt`
   and end it after its line lifetime.

The functions of `tools/vfx_emitter_math.py` restate the arithmetic of steps 1 to 6
and 8 over plain numbers and the test `tools/test_vfx_effect_runtime.py` pins them
with literal values.

## Boundaries

* No effect was played back. Nothing here shows a rendered frame or a spawn
  sequence of the retail client.
* The frame delta, the unit time scale and the order in which a spawned child is
  first updated are UNKNOWN. The same holds for the random time scale that the
  UnitNode constructor `0x00bcd8c0` applies in some modes.
* The model vertex area, the weighted child list, the distance scale of the area
  and the matrix to angle conversion remain unexpanded. The `GenerateTimeArea`
  shell covers Euler selector 4. The internals of matrix helper `0x00420200` and
  the other Euler selectors remain open.
* The distance based calc of `GenerateMaster` (block kind 2) is not used by the
  install and not decoded.
* The calc of `ContinualPolygonNormal`, the matrix controls that compose the
  generated position, angle and scale and the draw side of the ManyGenerate family
  are not read.
* The plain event buffer capacity is UNKNOWN. The density owner has the
  constructed value above. Its current value and intervening writes remain open.
* A Genesis slot with a random value kind other than 0 is not covered. The time
  of the first Genesis evaluation after a unit starts is not traced.
* The census describes the `client/vfx` tree of one 1.23b installation. It does
  not show which effects the client plays.

## Verification

```text
python tools/verify_vfx_effect_runtime.py --exe orig/ffxivgame.exe
python tools/verify_vfx_effect_runtime.py --install <game-root>
python tools/test_vfx_effect_runtime.py
```

`--exe` compares the byte checks and the coordinate ids of the receivers with
the pinned executable. `--install` recounts the emitter census, which includes the
loop-bit instances, the child end ticks and the rising quadratic segments. The
tests build a synthetic effect with a spawner, a Genesis graph and a child unit,
and pin the reference math against literal values.

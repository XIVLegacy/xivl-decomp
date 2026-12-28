# Weather light curve container shape

Where the time-varying light, fog and vertical fog values of a weather layout
sit in the install, and which parts decode with the tracked MTB pages. Counts
and shapes only, with no retail values except the light bias figures. Static
read of the `fst_f0` weather DAT `data/29/B0/00/0F.DAT` (`wtr_fine`, 129,856
bytes) and of `ffxivgame.exe`
(SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`). Tiers: V = verified from file bytes or instructions,
I = inferred, U = unknown.

This page owns the timelines, the curve containers and the light clip
semantics. The MTB framing and property record sizes are in
[MTB container framing](mtb-container-framing.md) and the key layout in
[MTB FixedCurve sampling](mtb-fixed-curve.md). The DAT inventory and clip
class names are in
[Weather layout resource shape](weather-drawenv-resource-shape.md). The row
selection of `0F.DAT` (the first type 0 row of the `fst_f0` root, id 8001) is
in [Region weather resource rows](region-weather-resource-rows.md) and the
[environment path](weather-sky-fog-environment-path.md). The clock, light node
and draw-time list are in
[Zone lighting source and time of day](zone-lighting-source-and-time-of-day.md).

## Static lyb nodes carry no animated colour (V)

The `lyb` payload of `0F.DAT` is a normal node-type table (SEDB frame at file
offset `0x3C0`, payload header `0x18`). Node types of interest:

| Class | Count | Node size | Reference fields |
|---|---:|---|---|
| LightBaseObject | 29 | `0x50` | class `+4`, name `+8` only |
| DrawEnvObject | 10 | `0x3C` | class, name, node references at `+0x18/+0x20/+0x24/+0x28/+0x30`, one float at `+0x34` |
| FogObject | 11 | `0x18` | class, name, record reference at `+0x10` |
| LightSetObject | 10 | `0x1C` | class, name, member list at `+0x10/+0x18` |

A LightBaseObject node holds no colour or intensity reference. Its words are
a fixed per-object template (the same prefix on main, sub and ambient nodes).
Each FogObject record (12 dwords) is the same default template on the three
nodes read. So the colour, intensity and fog values come from the timelines.

## Timelines are SCB blobs holding MTB containers (V)

Between `0x8870` and the end of the lyb frame the DAT holds 12 SCB blobs
(one sound definition, sky, cloud, the eight lanes and `time_sqnc_24`), found
as 12 `@CRST` chunks, with nested `SEDB mtb` containers named
`FCurveNNNN.fcr`. The `time_dwev_00` SCB (file
offset `0xF2D0`) binds `main_lght_00`, `sub_lght_00`, `amb_lght_00`,
`fog_00`, `envmap_00`, `scev_00`, `vfog_00`, `lightMapOcclusionColor` and
`diffuseColor_00` through clip classes, and 8 MTB containers follow it.

Every container checked is version `0x43`, header size `0x40`, declared size
zero, with the tracked framing. Walking the Curve sections with the property
record sizes of the framing page ends cleanly on all 8 containers of the
`time_dwev_00` timeline.

| Group name list | Curve section shape (property types and key counts) |
|---|---|
| `Root TransForm MoveRatio Color Extra CharaBias VfxBias` (light clips) | Root: no properties. TransForm: 9 type 0 constants. MoveRatio: one type 4 property with 2 keys. Color: 6 type 2 curves (3 with 12 to 14 keys, 3 with 8 to 14). Extra: one type 0 constant. CharaBias: 3 type 2 curves (8 to 11 keys). VfxBias: 3 type 0 constants |
| `Root Range TopColor MiddleColor BottomColor` (vertical fog clip) | Root 3 constants, then three sections each with 3 type 2 curves of 12 keys, 3 type 2 curves of 10 keys and 1 constant |
| `Root Color Fog CharaBias VfxBias` (fog clip) | Color: 7 type 2 curves of 12 keys. Fog: 3 type 2 curves of 12 keys and 3 constants |
| `Root Attr` (two containers) | one section of 3 curves of 11 keys plus 1 constant, or 4 constants |
| `Root Glare` (glare clip) | 7 properties, 4 type 2 curves of 7 to 16 keys |

Key times are the first lane of each type 2 key. Over every curve read the
times are monotonic and span `0.0` to `240.0` (a few light curves end at
`210.0` and hold their last key by the clamp). A span of 240 units is one
Eorzea day at 10 units per hour, which matches the timeline position
`(int)(length * phase)` of `0x0083AFF0`. That rule and the clock inputs are in
[Zone lighting source and time of day](zone-lighting-source-and-time-of-day.md#time-of-day).
The timeline length is a tick count rather than 240, see the SCB section
below.

## Section roles and property names (V)

The first dword of every Curve section payload is a group-name index (low 31
bits, into the group-name table). The curve container finds a group by name
(`0x00A2B720`, container vtable `+0x28`) and a property inside it by name
(`0x00810FE0`). The 14 mask-selected property names are filled by the
initializer `0x00A2FE50` into the string table at `0x01365164` (stride `0x1C`,
mask to slot map in `0x00A30110`):

| Mask | `0x1` | `0x2` | `0x4` | `0x2000` | `0x4000` | `0x8000` | `0x10` | `0x20` | `0x40` | `0x100` | `0x200` | `0x400` | `0x800` | `0x1000` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Name | tx | ty | tz | rx | ry | rz | sx | sy | sz | qrot | qx | qy | qz | qw |

Section order in every light container equals the group name order, so the
roles of a light container are:

| Group | Properties in the install | Read by |
|---|---|---|
| Root | none | nothing in LightClip |
| TransForm | tx ty tz translation, rx ry rz rotation in degrees (degrees to radians with pi/180 in `0x00A0E6A0`), sx sy sz scale | `0x00A0ECA0`, `0x00A0E6A0` |
| MoveRatio | tx, type 4 | same |
| Color | tx ty tz sx sy sz | `0x00A0D0B0`, `0x00A0CD00` |
| Extra | tx, optionally ty tz sx sy sz | same |
| CharaBias, VfxBias | tx ty tz | not LightClip, see [the light copies](#character-and-effect-light-copies-v) |

Over the 525 light-shaped containers in the DATs of `data/29/B0/00`, Extra is
tx alone as a type 0 constant in 464 and tx as a type 2 curve in 60 (with at
most one further curve). Color holds six type 0 constants in 357, constant tx
ty tz with type 2 sx sy sz in 100, six type 2 curves in 35, a type 2 tx with
constant ty tz and type 2 sx sy sz in 23, constant tx ty tz with type 4 sx sy
sz in 6 and constant tx ty tz sx with type 2 sy sz in 4. Every light container
has a type 4 MoveRatio ahead of Color, so a section walk meets types 0, 2 and 4
before it reaches Color. The record sizes are in the
[framing page](mtb-container-framing.md#property-record-sizes).

## Light clip colour and intensity (V)

LightClip enter (`0x00A0D0B0`) binds Color tx ty tz sx sy sz to six curve slots
(CurveR CurveG CurveB CurveRS CurveGS CurveBS in its assertion strings) and
Extra tx ty tz sx sy sz to six more (CurveIntensity first). Update
(`0x00A0CD00`) samples each bound curve through its vtable `+0x0C` with one
float and stores the raw float, with no clamp, no 255 scale and no gamma:

| Node offset | Value |
|---|---|
| `+0xC0 +0xC4 +0xC8` | Color tx*sx, ty*sy, tz*sz (R*RS, G*GS, B*BS) |
| `+0xCC` | constant 1.0 (`0x00F54F70`) |
| `+0xD0` | Extra tx, the intensity, written before the flag tests below |
| `+0xE0` | Extra ty |
| `+0xE8 +0xEC +0xF0` | Extra tz, sx, sy |
| `+0xE4` | Extra sz floored at 0.001 (`0x00FB7AB4`) |

The clip does not multiply colour by intensity. The draw does, see
[zone-lighting-source-and-time-of-day.md](zone-lighting-source-and-time-of-day.md).
The curve argument is the clip local time in ticks divided by the frame length
global at `0x012ED240`. That global reads 10010 in the image and
`0x00A20490(fps)` sets it to `(int)(300000 / fps)`. Callers are in
`0x00A025C0` and `0x00A036E0`. The ordinary scheduler update through
`0x00A025C0` writes 10000 from the selected 30.0 configuration rate
([ordinary clip delta](ferry-door-schedulers.md#conditional-ordinary-clip-delta)),
which gives 240 at phase 1.0. INFERRED: that is the value in effect when weather
curves are sampled. The order of the two in a frame was not traced.

STATIC. The seek `0x0083AFF0` passes the timeline position to virtual `+0x98`
of each clip (`0x0083B0AD`). The five `LayRapture*Light*Clip` classes of the RTTI
namespace `Application::Scene::Cut::Clip` and its `RaptureLightNodeClip` share
slot 2 `0x00810800`, which calls the update at `0x0081080C`, the only direct call
of `0x00A0CD00` (relative call and jump scan of `.text`). All six inherit slot
`+0x98` `0x00A21090`, which stores the position at clip `+0x28`, and slot `+0x24`
`0x00A210A0`, which returns it for the update (`0x00A0CD1E..0x00A0CD25`).

STATIC. Before that read the update calls `0x00A0E6A0` (`0x00A0CD0C`), which
calls `0x00A20F90` (`0x00A0E6B5`). Outside clip state 1 that routine adds the
[ordinary clip delta](ferry-door-schedulers.md#conditional-ordinary-clip-delta),
the frame length times the scheduler rate, to clip `+0x28`. The sampled local
time therefore equals the seek position only when that delta is zero. UNPROVED:
the state and scheduler rate of the weather light clips, and so whether the
curve argument leads the seek position.

Colour writes are skipped when record byte `+0x19` has bit 7 set. The
`+0xE0..+0xF0` writes are skipped when record byte `+0x18` has bit 0 set. Every
light clip record of `0F.DAT` has a `+0x18` byte of `0x07` or `0x0B` and a
`+0x19` byte of zero, so only Color and Extra tx are applied. The shared
transform update (`0x00A0E6A0`) returns before writing anything when bit 1 of
`+0x18` is set, so these lights keep the transform of their layout node and
never apply TransForm or MoveRatio. The TransForm constants are therefore not
the light axis source for weather lights.

## Character and effect light copies (V)

A weather light clip with a resolved base node keeps three light nodes: base at
clip `+0xBC`, character at `+0xF4` and effect at `+0xF8`. Slot 1 `0x0080FEB0`
binds tx, ty and tz of the groups CharaBias (`0x00FF59BC`) and VfxBias
(`0x00FF59C8`). Slot 2 `0x00810800` runs the update above, copies the base node
into the other two through `0x00C2F430`, intensity included, and then writes
their colour:

| Copy | rgb | Alpha |
|---|---|---|
| Character | base rgb times CharaBias (`0x00810933..0x0081098F`) | 1.0 |
| Effect | base rgb times VfxBias, or character rgb times VfxBias when the dword at clip data `+0x20` is nonzero (`0x008109DE..0x00810A9C`) | 1.0 |

Both colour writes are skipped when bit 7 of clip data byte `+0x19` is set
(`0x008108CD`). The intensity of both copies is the base intensity. Point light
clips [share both slots](zone-lighting-source-and-time-of-day.md#point-light-clip-v)
and so keep the same copies.

The copies reach the DrawEnv light sets in these steps:

1. `0x0083C410` passes the three nodes to `0x0083B1D0`. It finds the node of the
   layout's `+0x3F4` tree by the name of the base light and writes the character
   light at `+0x64` and the effect light at `+0x68`
   (`0x0083B358..0x0083B35B`). The base light is read from `+0x60`, whose writer
   is not traced.
2. `0x007E7B90` clones the three into the weather manager's tree, where each is
   [blended between the two weathers](weather-runtime-defaults.md#operands).
3. `0x007E8910` fills one light set per copy (`0x007E8430`) and gives the base,
   character and effect sets to the
   [DrawEnv tree fields](weather-fog-parameters.md#character-and-vfx-fog-copies)
   `+0x64`, `+0x68` and `+0x6C` (`0x007E6210`). Field `+0x70` then shares the
   set of `+0x64`, and `+0x74` the set of `+0x68`
   (`0x007E8A08..0x007E8A25`).

Which copy an actor takes is under
[Ordinary actor light and DrawEnv source](chara-engine-samplers-and-light-inputs.md#ordinary-actor-light-and-drawenv-source-v-unless-marked).

MEASURED over the 4064 main, sub and ambient lane light clips in 160 installed
files. All carry CharaBias. It is 1.0 on all three channels in 2130 and not in
1934. Five store it as type 4 curves with one key. Byte `+0x19` is 0 in all
4064, so none skips the colour writes (I: the clip data pointer is the record
start).

MEASURED CharaBias of two lanes in `0F.DAT`:

| Lane | main | sub | amb |
|---|---|---|---|
| 00, key span | 0.3 to 40 | 0.1 to 300 | 1.0 to 1.5 |
| 21, constants | (1, 1, 1) | (61, 60, 55) | (5, 2, 1) |

Evaluated with the [FixedCurve relation](mtb-fixed-curve.md), the lane 00
character copy at phase 0.5 has 0.400 of the base main light and an equal
ambient light. Its sub light is 0.1881 per channel against 0.0006 (colour times
intensity). At phase 0 the factors are 40 on main, 0.400 on sub and 1.5 on
ambient. These are computed inputs, not observed pixels.

## SCB clip table and fcr pairing (V)

An SCB is a 0x30 byte header followed by tagged chunks `@CRST`, `@CRES`,
`@CATT`, `@CCPT`, `@CACT`, `@CDPT`, `@CTRK`, `@CBKT`, `@CBLK`, `@CCNT`,
`@CBIS` and three more `@CRES` chunks. Parts that matter for lights:

* `@CACT` lists the actors in index order (`main_lght_00`, `sub_lght_00`,
  `amb_lght_00`, `fog_00`, `envmap_00`, `scev_00`, `vfog_00`,
  `lightMapOcclusionColor`, `diffuseColor_00` for lane 00).
* `@CBLK` holds the block name at `+0x10`, a u32 length at `+0x24`, a u32 clip
  count at `+0x28` and the clip records from `+0x40`. The length reads
  2,400,000 in the sky, cloud and eight lane SCBs of `0F.DAT` (the first sound
  definition SCB reads 9,000,000 and `time_sqnc_24` reads 24,000,000). The fcr
  Header length float reads 240.0 and light records carry 240 at `+0x1C`.
* A clip record is a u16 size, a u8 class index, a u8 actor index and a u32
  time, then class fields. The class index points into a per-SCB class name
  list (`LayRaptureDirectionalLightClip` is 0 in the sky, cloud, `00`, `20`
  and `01` SCBs and 3 in the other lanes, so the index is not portable across
  SCBs).
* The FCURVE `@CRES` chunk is a u16 count, then one u16 per entry giving the
  entry offset in 16 byte units from the first entry. An entry is the
  `FCurveNNNN.fcr` name followed by its container. Offsets are monotonic, so
  entry order is file order. NNNN is an authoring number and is not an index.
* A light clip finds its container by the u16 at record `+0x1A` (clip enter
  `0x00A0ECA0` reads it and resolves it with `0x00A20090` and `0x00A220A0`).
  Fog, vertical fog, glare and material clips use the u32 at `+0x14`.

Light entry indices read from the records of `0F.DAT` (each selects a
light-shaped container and no two lights of an SCB share one):

| SCB | main | sub | amb |
|---|---|---|---|
| sky | 1 | 0 | none |
| cld | 1 | 0 | 2 |
| 00 | 1 | 0 | 7 |
| 20 | 1 | 0 | 2 |
| 01 | 1 | 0 | 4 |
| 10, 11, 12, 21, 22 | 3 | 4 | 2 |

Pairing the lights with the light containers in file order would give the main
light the sub container in five SCBs (sky, cld, 00, 20, 01) and the ambient
container in five (10, 11, 12, 21, 22). Fog,
vertical fog and glare of lane 00 read entries 3, 2 and 6 and the two Attr
containers belong to `diffuseColor_00` and `lightMapOcclusionColor` through
entries 4 and 5.

### FCURVE entry lookup (V)

`0x00A20090` loads `u32(ECX+0x0C)`, pushes its index argument and calls
`0x00A1CA20`, then calls `0x00A220A0` on the returned object. `0x00A1CA20`
returns with a plain `RET`, so the pushed index stays on the stack as the
argument of `0x00A220A0`, which returns with `RET 4`. `0x00A1CA20` returns
`u32(ECX+0x50)+0x1C`, or the static empty table `0x0136510C` when that word
is zero (`0x00A1CA35..0x00A1CA84`). With `T` that table,
`0x00A220A0(i)` returns `(u16(u32(T)+2+2*i) << 4) + u32(T+4)`
(`0x00A220A0..0x00A220B1`). So `u32(T)` addresses the u16 count and the offset
list, and `u32(T+4)` addresses the first entry. The index is not compared
with the count here.

File layout, from an install scan with `tools/scb_clip_scheduler.py` and a
throwaway directory walk. In each SCB directory resource whose tag is
`@CRES` and whose name at `+0x10` is `@FCURVE`, the u16 count is at resource
`+0x20` and the u16 offsets follow it. The first entry starts at the first
16-byte boundary after the offsets, counted from resource `+0x20`. An entry
is a 16-byte NUL-terminated name, a u32 container size at entry `+0x10` and
the container from entry `+0x20`. Every RaptureAutoMoveClip of the installed
cut tree resolves through this layout, see
[RaptureAutoMoveClip](cut-scheduler-clip-payloads-ranks-14-22.md#raptureautomoveclip).

## Open

* The frame order of the frame length write against the weather curve sampling.
* Whether the update's clip delta moves the weather curve argument past the
  timeline seek position.
* Which effect draws read the effect light copy.
* The fog record field roles against the Fog and Color sections are in
  [Weather fog parameters and fog mix](weather-fog-parameters.md).
* The meaning of Extra ty tz sx sy sz for point lights beyond the node offsets
  above. Weather lights do not apply them.

# Weather fog parameters and fog mix

How the 1.23b client turns a DrawEnv fog entry into the fog term of the
character shaders, and where the entry values come from in the weather
layouts. Static read of `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, size
15,996,808 bytes, image base `0x00400000`) and of the install. Instruction
evidence comes from read-only `ghidra-cli 0.2.2` disassembly and cross-reference
queries on that binary. File evidence comes from throwaway parsers over the
install, outside this repository. All addresses are VAs. No retail values are
recorded, only addresses, counts, shapes and code immediates. Tiers: V =
verified from cited instructions or file bytes, I = inferred, U = unknown.

Owners of the neighboring facts:

- Draw context writes, the pixel driver constant list and lane selection are
  in [Weather, sky and fog environment path](weather-sky-fog-environment-path.md).
- Layout classes, object names and the DAT inventory are in
  [Weather layout resource shape](weather-drawenv-resource-shape.md).
- Curve containers, the frame length global and the SCB clip table are in
  [Weather light curve container shape](weather-light-curve-container-shape.md).
- The weather queue and the blend fraction are in
  [Weather transition runtime](../net/weather-transition-runtime.md).

## Data flow

| Stage | Locator | Tier |
|---|---|---|
| Authored clip record in the weather DAT | `fog_NN` record of an SCB, see [Clip record census](#clip-record-census) | V |
| Clip plugin writes DrawEnv fog entry 0 | `FogParamClip` OnIdle `0x00A0F5F0` | V |
| Weather blend of entries between two weather DrawEnvs | `0x008CB080`, `0x007E49E0` through `0x008CB610` | V |
| DrawEnv entries to one blended entry | `0x00C20050` through `0x00C1F6A0` | V |
| Blended entry to draw context C | `0x00C48A10` (colour), `0x00C48390` (start, end, exponent) | V |
| C to shader constants `fogColor` and `fogParam` | `0x00C22DD0`, `0x00C22A90` | V |
| Vertex program fog factor to pixel program mix | `TEXCOORD6.w` | V |

## Shader side

### Vertex programs end with the fog factor (V)

All 4 distinct vertex programs found in the 994 `_mdl/0001` files under
`client/chara/pc/c001/{equ,kao,acc}` carry the same fog tail. The programs
were decoded as vs_3_0 with their embedded CTAB, using a throwaway parser. The
tail reads the model-view z, negates it, and writes one output component:

    depth = -(view z)
    fog   = pow(saturate((depth - fogParam.x) / (fogParam.y - fogParam.x)), fogParam.z)
    TEXCOORD6.w = fog

The instruction forms are `add` of the negated z and the negated `fogParam.x`,
`add` of `-fogParam.x` and `fogParam.y`, `rcp`, `mul_sat`, `log`, `mul` by
`fogParam.z`, then `exp` into the output register. The view z is the dot of the
model position with the z column of `worldViewMatrix`. Only `x`, `y` and `z` of
`fogParam` are read. The output register differs between the 4 programs and its
`dcl` usage is `texcoord6` in all 4. The CTAB names the constant `fogParam`
and its register index differs between the 4 programs.

### Pixel programs mix the fog colour (V)

40 of the 41 distinct pixel programs in the same files end with one tail, in
two instruction spellings (`lrp` or the equivalent `mad` pair). The 41st is an
empty program that holds only the end token. The pixel input read for the factor is
`dcl_texcoord6` in all 40. The tail, with `c` the pre-fog colour:

    lit = c * shadow
    w   = min(fogColor.a, TEXCOORD6.w)
    out = lerp(lit, fogColor.rgb, w)
    out = out * modulateColor
    out.rgb = (out.rgb * latitudeParam.x + latitudeParam.y) * latitudeParam.z
    oC0.rgb = out.rgb * glareLdrScale.x
    oC0.a   = out.a

`fogColor.a` is therefore a cap on the fog opacity and `TEXCOORD6.w` is the
distance ramp. The shadow term and the family colour logic are in
[Character material pixel shaders and colour flow](chara-material-shader-colour-flow.md).
The CTAB of each of the 40 programs names `fogColor`, `modulateColor`,
`latitudeParam` and `glareLdrScale`.

Scope: this section covers the c001 equipment, face, hair and accessory
models. Programs of zone models are under
[Zone model programs](#zone-model-programs). Sky programs are U.

## Zone model programs

V (file). Method: a throwaway token walker over the resources that the tables
of the 287 installed `MapLayoutResourceData` files name with tag `brt` or
`ldmv`. It found 3429 distinct shader model 3 programs with a CTAB.

| Program group | Count | Fog form |
|---|---|---|
| Pixel, `w = min(fogColor.a, TEXCOORD6.w)` then mix to `fogColor.rgb` | 3061 | The character tail above |
| Pixel, `fogColor` mixed by another expression | 82 | The one read in `0x5D1E0001` takes the factor from the `w` lane of an interpolant with no `min` |
| Pixel, no fog constant | 100 | None |
| Vertex, `fogParam` only | 120 | The same distance ramp as the character programs, written to `TEXCOORD6.w` |
| Vertex, `fogParam` and `fogColor` | 58 | The mix is done per vertex. The one read in `0x5D1E0000` uses `pow` on the same ramp, `min` with `fogColor.a` and writes the mixed colour |
| Vertex, no fog constant | 8 | None |

So ordinary zone geometry and the character families share one distance fog
law. The ramp input is the negated view z, not the radial distance to the
camera.

## Vertical fog

V (file). 179 of the pixel programs above also read `vfogRange`,
`vfogTopColor`, `vfogMidColor` and `vfogBottomColor`. All 179 evaluate the
same function, in four instruction spellings, after the distance fog mix and
before `modulateColor`. The input `y` is `TEXCOORD1.y`, and the 120 ramp
vertex programs write a world matrix product to `TEXCOORD1`. With
`R = vfogRange`:

    if y <= R.y: v = lerp(vfogMidColor, vfogBottomColor, saturate((y - R.y) / (R.z - R.y)))
    else:        v = lerp(vfogTopColor, vfogMidColor,    saturate((y - R.x) / (R.y - R.x)))
    rgb = lerp(rgb_after_distance_fog, v.rgb, v.a)

Vertical fog has no distance term. It depends on height alone, and the alpha
of the chosen colour is its opacity. I: `R.x`, `R.y` and `R.z` are the top,
middle and bottom heights in descending order. With that order each of the
three colours is reached and both ramps run between their end colours. The
formula is continuous at `R.y` for any order.

V. `PixelLightShaderDriver` Apply uploads the four constants at
`0x00C23165..0x00C233B8` when byte C `+0xBA0` is set and C `+0xC38` is
nonnull. The writer of that byte, the clip curves and the weather blend are on
[vertical fog enable, curves and blend](vertical-fog-clip-and-enable.md). The
values come from the getters `0x00C1F460`, `0x00C1F470`,
`0x00C1F480` and `0x00C1F490`, which return DrawEnv `+0x418`, `+0x428`,
`+0x438` and `+0x448`. I: the four are the range, top, middle and bottom
colours in the order Init resolves the names. The VFX shader manager also
looks these names up, see
[BG water material inputs](bg-water-material-inputs.md).

## Driver constants (V)

`VertexLightShaderDriver` (vftable `0x010D3BB0`, slot 1 Init `0x00C20EA0`, slot 2
Apply `0x00C22A90`) and `PixelLightShaderDriver` (vftable `0x010D3BC4`, slot 1
Init `0x00C21120`, slot 2 Apply `0x00C22DD0`). Class names are in
`config/ffxivgame.rtti.json`.

| Constant | Init store | Apply value |
|---|---|---|
| `fogColor` (pixel) | handle at driver `+0xD0`, resolved by name through `0x00420900` | rgb copied from C `+0x30C` by `0x00C48A30`, alpha is `clamp01(C+0x30C.w + C+0x4F8)` |
| `fogParam` (vertex) | handle at driver `+0xC4` | `(C+0x31C + C+0x4FC, C+0x320 + C+0x500, C+0x324, C+0x328)` |

`0x00C48A30` copies 16 bytes from C `+0x30C` and clamps the added alpha with the
float constant 1.0 at `0x00F54F70` (V by reading the constant bytes). The
accessors `0x00C48350` and `0x00C48370` return the sums for x and y.

Two guards run before the `fogParam` store at `0x00C22B64..0x00C22BA7`. Both
compare against the float `FLT_MIN` at `0x00FB9034`.

- If `|y - x|` is below `FLT_MIN`, the value stored for y is the sum plus the
  double constant at `0x010D3C20`, which reads as 2^-126.
- If `|z|` is below `FLT_MIN`, the value stored for z is `FLT_MIN`.

`C+0x328` is read for w and no cited function writes it. The vertex programs
ignore w, so its value is U and unused.

### Enable bytes (V)

Both Apply functions write `fogColor` and `fogParam` only when C byte `+0x4E4`
or C byte `+0x4E5` is nonzero (getters `0x00C483D0` and `0x00C483F0`).

- `+0x4E4` is set to 1 by the context reset at `0x00C48E91`. Its setter
  `0x00C483C0` is called from `0x00C3D5D0` (pushes a register zeroed at
  `0x00C3D60C`), `0x00C3D340` (pushes a value derived from a flag bit),
  `0x00C439C0` (pushes 1) and `0x00C43FD0` (pushes a register). The
  [per pass writes](#per-pass-fog-enable-writes) section owns their
  conditions.
- `+0x4E5` is cleared by the same reset. Its setter `0x00C483E0` has one caller,
  `0x00A098F0`, which forwards its own argument. Its role is U.

### Per pass fog enable writes

V. `0x00C439C0` and `0x00C43FD0` are slots 1 and 2 of the
`Renderer::MeshDrawTag` vftable `0x010D7A04`. Each compares the signed word at
tag `+0x04` with the dword at C `+0x1A4` and writes the enable only inside the
arm taken when they differ. Slot 1 pushes 1 (`0x00C43ADD..0x00C43AE1`). Slot 2
stores 1 at byte C `+0xB9E` (`0x00C44037`) before that arm and pushes EBX,
zeroed at `0x00C43FEE` (`0x00C440E8..0x00C440EB`). It stores 0 back to the byte
at `0x00C444B5` before it returns.

V. `0x00C3D340` returns early to its tail when the object in ECX equals the
cached one at `0x01374CA8` (`0x00C3D384..0x00C3D38D`). Otherwise, when byte C
`+0xB9E` is zero, it sets C `+0x4E4` to the complement of bit `0x40` of the
first byte of the record at ECX `+0x30` (`0x00C3D3AA..0x00C3D3C8`). When the
byte is nonzero it leaves the enable alone. `0x00C3D5D0` sets it to 0
(`0x00C3D60C..0x00C3D611`). The one direct caller of `0x00C3D340` is in
`0x00C3ECA0` and that of `0x00C3D5D0` is in `0x00C3EFD0`.

I. A tag group drawn through `MeshDrawTag` slot 1 starts with fog on, and a
newly bound material record with bit `0x40` set turns it off. Under slot 2 the
fog stays off and the material write is blocked. Which render passes call each
slot, which programs reach `0x00C3D5D0`, and the bit's value in zone
materials are U.

### Fog block source byte

V. The byte at `0x01308D28` that [Layer blend](#layer-blend-v) tests selects
between the DrawEnv block and the context block at C `+0x34C`. Among its
writes, `0x007DD0F7` in `0x007DCF50` stores 0 when bit `0x200` of that
routine's mask argument is set. Slot 25 of `CutPostEffectListener`
(`0x0063E970`) stores a register, and slot 25 of
`RaptureCutPostEffectListener` (`0x0063EF70`) stores 0 at `0x0063EF9F` and 1
at `0x0063EFD7`. `0x00610979` and `0x00612BE9` also store 0, and `0x0060E407`
and `0x0060E766` store 1. The image value is 1. I: the stores of 0 start
override states. Which state holds during ordinary play is U.

### Wobble terms (V instructions, I meaning)

C `+0x4F8`, `+0x4FC` and `+0x500` are written by `0x00C48550`. Each is a mean of
three sine-like terms from `0x009D63B0`, scaled by C `+0x4EC`, `+0x4F0` and
`+0x4F4` respectively. Those scale floats and C `+0x4E8` are stored by
`0x00C484A0`, `0x00C484C0`, `0x00C484E0` and `0x00C48500`, called from
`0x00C25ED0` with fields 1 to 4 of the block at C `+0x34C`, a fog block with the
same shape as the DrawEnv one below (I for the object `0x00C25ED0` passes as C).
`0x00C48550` has one caller, `0x00C26CA5`. All seven slots `+0x4E8..+0x500` are
cleared by the reset at `0x00C48C40`. That the block at C `+0x34C` is a slow fog
filter and the amplitudes are zero in normal play is I. The sums above treat
them as 0.

## DrawEnv fog block (V)

`DrawEnv::SetFogParameterCount` (`0x00C201D0`) asserts the count is at most 7,
stores it at DrawEnv `+0x08` and the entries start at `+0x1C` at 0x30 bytes
each (`GetFogParameter` `0x00C203B0` computes `+0x1C + 0x30 * no`). The four
dwords at `+0x0C..+0x1B` precede the entries. The FogObject name pointer is at
`+0x19C` (setter `0x00C1F360`, getter `0x00C1F370`).

Entry field order (dwords). The order is V from the stores in the layout
initializer `0x00A82020`, the clip `0x00A0F5F0` and the reads in `0x00C1F6A0`.
The meanings are I.

| Dword | Role |
|---|---|
| 0 to 2 | colour rgb |
| 3 | alpha, the cap that becomes `fogColor.a` |
| 4, 5, 6 | start, end, exponent |
| 7 | never written by the initializer or the clip |
| 8, 9, 10 | direction |
| 11 | angular weight |

### Layer blend (V)

`0x00C20050` is called with the DrawEnv as `this` and C as its argument by
`DrawScheduler::SetDrawEnvParameter` (`0x00C58310`). It picks a fog block, runs
the layer blend `0x00C1F6A0` and stores the 0x30 byte result in the DrawEnv at
`+0x32C..+0x35C`, not in C. It then copies the colour into C `+0x30C` (`0x00C48A10`) and dwords 4 to 6 into C
`+0x31C..+0x324` (`0x00C48390`).

- The DrawEnv block is used when its count is positive and the byte at
  `0x01308D28` is nonzero. That byte reads 1 in the image and has 9 write sites in 7
  other functions and one reader, `0x00C20050`. Otherwise the block at C
  `+0x34C` is used.
- One entry passes through unchanged. Its weight is 1 because the sum of the
  other weights is 0.
- With several entries, entry i (i >= 1) gets
  `max((dot(camera forward, normalize(entry.dir)) + 1) / 2 - (1 - entry.w), 0) / entry.w`,
  with the normalisation by `0x0042EAD0` being I. A weight of 0 gives 0. When the sum of those weights is below 1, entry 0 takes
  the remainder `1 - sum`. When the sum reaches 1 or more, the weights are
  scaled by `1 / sum`, so entry 0 gets 0. The constants 0.5 and 1.0 are read at
  `0x00F62F60` and `0x00F54F70`. The scaled branch is I from the shape of the
  code around `0x00C1F8E8`.

### Reset defaults (V)

The reset at `0x00C48C40` stores colour rgb as zero at C `+0x30C` and an alpha
built from the `255.0` constant at `0x00F62F68` (I: 1.0, the divide operand is
not traced). It stores `(4096.0, 4096.0, 1.0)` at C `+0x31C..+0x324` from the
float at `0x010D7EA8` and the float 1.0 at `0x00F54F70`.

## Weather blend (V call structure, I fraction)

`0x008CB610(dst, b, a, t)` computes `a + (b - a) * t` for dwords 0 to 3, 4 to 6
and 8 to 11 of an entry. Dword 7 is not touched. It is called from two places.

- `0x008CB080`, reached from `0x008CB340`, which `0x007E4CA0` calls twice at
  `0x007E4E7D` and `0x007E4E9D`. `0x007E4CA0` has no name test in its body. It
  is called from `0x007E6460` at `0x007E64BE` and `0x007E656D`. The loop in
  `0x008CB080` runs over the entry count of one endpoint, then blends the light
  block at DrawEnv `+0x3DC` (getter `0x00C1F3E0`) with the same float.
- `0x007E49E0`, called from `0x007E6460` at `0x007E658F`. It skips an entry
  unless its boolean argument is nonzero and the DrawEnv name contains `dwev_1`
  or `dwev_2` (string compares at `0x007E4A40` and `0x007E4A52`). The fog lerp
  at `0x007E4BD6..0x007E4C5C` is one part of that guarded block.

A name with neither `dwev_1` nor `dwev_2` is skipped by `0x007E49E0`, so the fog
blend of an outdoor `dwev_0N` name, if any, is the `0x008CB080` path (I). The
same float feeds fog and lights in `0x008CB080`, which makes the fog fraction
the light fraction (I for the identity with the queue fraction).

V. The call at `0x008CB1F7` passes the older weather's entry as `a` and the
newer one's as `b`, so fog blends as `old + (new - old) * t`. The same operand
roles follow from the discrete fields, see
[operands](weather-runtime-defaults.md#operands).

V. The boolean that `0x007E49E0` takes is set at `0x007E6494..0x007E64AF` when
the name buffer at `+0xC0` of the screen environment controller contains
`dwev_0` (string `0x00FEF520`). That buffer holds the name of the DrawEnv at
the [followed position](weather-sky-fog-environment-path.md#followed-position-and-direction),
so the boolean means the followed position is outdoors.
`0x007E6460` calls `0x007E49E0` at `0x007E658F` only when WeatherManager
`+0x8C` is at least 1.0 and the name at `+0x90` is not empty. So the extra
`dwev_1` and `dwev_2` blend runs for an outdoor viewer after the spatial fade
has finished. It writes the blended fog of the lane named at `+0x90`
(`0x007E4BD3..0x007E4C5C`).

V. Both viewer-driven passes, the spatial fade `0x007E4690` and `0x007E49E0`,
write only distance fog, to the blocks at DrawEnv `+0x08` of
[tree fields](#character-and-vfx-fog-copies) `+0x70` and `+0x74`. The light sets
of those fields are not changed. So the viewer's lane can alter the fog of
scenery and of another actor but not their lane lights.

### Viewer lane change

Scenery draws with field `+0x70` of
[its own lane](zone-lighting-source-and-time-of-day.md#scenery-drawenv-and-light-set).
The viewer's lane changes the distance fog of `dwev_1` and `dwev_2` lanes only:

| Viewer goes | Fog of the `dwev_1` and `dwev_2` lanes |
|---|---|
| Outdoor to indoor | Fades over 60 frames from the held fog to each lane's own fog |
| Indoor to outdoor | Fades over 60 frames from the held fog to the fog of the outdoor lane entered |
| Outdoor to outdoor | Takes the fog of the new lane at once, or after a fade that is still running |
| Indoor to indoor | No change |

V. `0x007E7480` stores the new lane name at `+0x90` on every call, before the
class tests (`0x007E74BA..0x007E74C3`). When the viewer goes indoors it puts the
old, outdoor name back (`0x007E7588..0x007E7595`). It starts the fade only on a
change between outdoor and indoor, and only when the name at `+0x90` is in the
blended set (`0x007E759A..0x007E75F0`).

V. For each lane with `dwev_1` or `dwev_2` in its name
(`0x007E764B..0x007E766D`), `0x007E7480` calls `0x007E0F60` twice with 60.0
(`0x00FC0B74`) to build the steps. They start from the held fog of `+0x70` and
`+0x74`. The targets are the fog of `+0x64` and `+0x68`, in the lane's own node
when the viewer goes indoors and in the outdoor lane's node when the viewer goes
outdoors (`0x007E767F..0x007E768F`). The counter is the
[spatial fade](../net/weather-transition-runtime.md#independent-spatial-fade).

V. A `dwev_0` lane never takes the fog of another lane. While the fraction is
below 1.0, `0x007E4CA0` passes a flag that makes `0x008CB080` skip the distance
fog blend for every lane (`0x007E4E46..0x007E4E61`, `0x008CB083`), so a `dwev_0`
lane holds its fog for the length of the fade.

## Clip plugin

### Classes (V)

The weather SCB class name is `LayRaptureFogParamClip` (string `0x00FBEB90`). Its
RTTI class `Application::Scene::Cut::Clip::LayRaptureFogParamClip` has vftable
`0x00FBE3CC`. Slot 1 `0x0080FBF0` calls the plugin OnEnter and slot 2
`0x0080FFF0` calls the plugin OnIdle, then copies the 0x30 byte record at
`this+0x54` into the records addressed by the pointers at `this+0x8C` and
`this+0x90`, scales their colour and passes both to the weather layout, see
[Character and VFX fog copies](#character-and-vfx-fog-copies). The plugin class is
`SQEX::CDev::Engine::Cut::Plugins::FogParamClip` (vftable `0x01095EDC`) and the
scheduler class `...::Lay::Default::External::Cut::Scheduler::Clip::LayFogParamClip`
(vftable `0x010A0E34`, RTTI string at `0x012F31C0`) uses the same two functions
in slots 1 and 2: OnEnter `0x00A0F990` and OnIdle `0x00A0F5F0`.

### OnEnter (V)

It reads the FogObject name of each target DrawEnv through `0x00C1F370` and
compares it with the clip actor name, which is `fog_NN` (V for the getter call,
I for the equality match). It binds the curve container by `animNode` lookups to
two groups, `Color` with 7 property lookups and `Fog` with 6 (V from the
group-name strings and the lookup calls at `0x00A0FB3E..0x00A0FC28`).

### OnIdle (V)

It divides the clip local tick count (virtual call at slot `+0x24`) by the frame
length global at `0x012ED240` (read through `0x00A20470`, 10010 in the image,
see [Weather light curve container shape](weather-light-curve-container-shape.md#light-clip-colour-and-intensity-v)),
samples the bound curves with that float, then fills the 0x30 byte record at
`this+0x54`:

| Record dword | Source |
|---|---|
| 0, 1, 2 | product of curve slot pairs (`+0x68`,`+0x58`), (`+0x6C`,`+0x5C`), (`+0x70`,`+0x60`) |
| 3 | curve slot `+0x64` |
| 4, 5, 6 | curve slots `+0x74`, `+0x78`, `+0x7C` |
| 8, 9, 10, 11 | by the mode dword at clip data `+0x20`, see below |

The first three rows come from the `Color` group and match the light clip
arithmetic of tx times sx and so on, with alpha from the seventh curve (I for
the property names). Rows 4 to 6 come from three type 2 curves of the `Fog`
group (start, end, exponent by the field order above). The group shapes are in
the [curve container page](weather-light-curve-container-shape.md#timelines-are-scb-blobs-holding-mtb-containers-v).

Mode dispatch at `0x00A0F7D0` is a jump table over modes 0 to 3, with an
assertion for any other value.

| Mode | Dwords 8 to 10 | Dword 11 |
|---|---|---|
| 0 | fixed axis (0, 0, 1) | 1.0 |
| 1 | fixed axis (0, -1, 0) | 1.0 |
| 2 | fixed axis (0, 1, 0) | 1.0 |
| 3 | the three `Fog` constants (slots `+0x80`, `+0x84`, `+0x88`) | 1.0 |

The mode 3 constants are read only for that mode. After the dispatch the clip
sets the fog count of each matched DrawEnv to 1 (`0x00C201D0`) and copies the
record into entry 0 (`0x00C1F3C0`).

### Layout default record (V)

V (file, structure-only read of the 287 installed layouts). All 1835
`FogObject` nodes hold 1 at `+0x14`, and a `DrawEnvObject` names at most one
of them, at `+0x20`. 1333 DrawEnv nodes name one and 321 name none. I: `+0x14`
is the record count the initializer reads. A DrawEnv built from the installed
data then has no more than one fog entry, the weather clip also sets 1, and the
angular weighting under [Layer blend](#layer-blend-v) is not reached by
shipped data.

The layout initializer `0x00A82020` reads 11 dwords of a FogObject record through
a vtable call and stores them into entry `i` of the DrawEnv: record dwords 0 to
2 into entry dwords 0 to 2, record 3 to 5 into entry 4 to 6, record 6 into
entry 3, record 7 to 9 into entry 8 to 10 and record 10 into entry 11. It sets
the entry count from the record list length and the name at `+0x19C`. The
record is the default template (see the
[resource shape page](weather-drawenv-resource-shape.md#class-inventory-v)),
and the clip overwrites entry 0 of the matched DrawEnv once it runs.

## Clip record census

Method: a throwaway parser over the 16 weather DATs under `data/29/B0/00`
(`0F` to `17` and `1A` to `20`). Each DAT has 12 SEDB SCB blobs, so 192
in all. The class name tables and clip records follow the layout in the
[curve container page](weather-light-curve-container-shape.md#scb-clip-table-and-fcr-pairing-v).

- 128 SCBs carry exactly one `LayRaptureFogParamClip` in their class table and
  64 carry none. The 64 are the sound, sky, cloud and `time_sqnc_24` SCBs. In
  every DAT the 8 fog SCBs are the lanes `00 10 20 11 21 12 22 01`.
- Each of those 128 SCBs holds exactly one 0x30 byte clip record whose actor
  name is `fog_NN` for its lane. 16 records exist for each of the 8 names.
- The record header u16 at `+0x02` has the class index in its low byte, and in
  all 128 the per-SCB class list resolves that index to `LayRaptureFogParamClip`.
  The high byte is the actor index.
- Record `+0x14` holds the container index, `+0x20` the mode, `+0x24` a 12 byte
  NUL padded actor name. The mode is 0 in all 128. The container index is
  below the count of `FCurveNNNN.fcr` entries of its SCB in all 128.
  `+0x18` and `+0x1C` hold one distinct value each over the 128 records (the
  same duration fields as the light records).
- `vfog_00` appears in every DAT and `vfog_01` additionally in `14` and `17`,
  which match a second `LayRaptureVerticalFogClip` class string in those two.

Whether mode 0 is the shipped default for the retail playback of all lanes is I.
The clip reads the mode at `+0x20` of the clip data pointer held at clip `+0x14`
(`0x00A0F7D0`), and the equality of that pointer with the record start is I.

### Character and VFX fog copies

V. A weather layout does not keep one fog per lane. Slot 1 of the Application
clip (`0x0080FBF0`) binds two further curve groups named `CharaBias` and
`VfxBias` (strings `0x00FF5790` and `0x00FF579C`), each with the properties
`tx`, `ty` and `tz`. Slot 2 (`0x0080FFF0`) evaluates them at the same frame
argument as the clip and builds two copies of the record:

| Copy | rgb | Other dwords |
|---|---|---|
| Character, `this+0x8C` | record rgb times `CharaBias` (`0x00810110..0x0081018D`) | Unchanged |
| VFX, `this+0x90` | record rgb times `VfxBias`, or the character rgb times `VfxBias` (`0x008101E0..0x00810277`) | Unchanged |

The second VFX form is taken when the dword at `+0x44` from the record pointer
at `this+0x14` is nonzero (`0x008101E7`). V (file, structure-only read): the
installed fog clip records are `0x30` bytes with the actor name at `+0x24`,
which is the offset slot 2 passes to `0x0083ACB0` (`0x00810293`). I: the pointer
is the raw record, so the dword lies in the data that follows it, at `+0x14`
past the record end. That word is zero after 823 of 1186 installed records and
nonzero after 363. Whether the loaded data keeps the file layout was not
traced, so which form retail draws for a given lane is U.

`0x0083ACB0`, called from slot 1 at `0x0080FDC0` and from slot 2 at
`0x00810297`, walks the layout's DrawEnv tree at `+0x3D0`. For each entry whose
FogObject name equals the clip actor name it sets the fog count of four further
DrawEnv objects to 1 and writes their entry 0:

| Tree node field | Fog written |
|---|---|
| `+0x64` | Not written here. It holds the FogObject name that is compared, and its entry 0 is the source of `+0x70` |
| `+0x68` | Character copy |
| `+0x6C` | VFX copy |
| `+0x70` | Copy of `+0x64` |
| `+0x74` | Character copy |

V. The call at `0x007E913E` hands `0x007E7C50` the layout's `+0x3D0` tree
(getter `0x0083A740`), and `0x007E7C50` passes the same five node fields to
`0x008CB370` (`0x007E7CFC..0x007E7D2C`), which builds the five clones of the
blend work set. I: the plugin OnIdle has already written the `+0x64` entry.

V. An actor's controller takes the character copies unless a flag selects the
plain ones, see
[Ordinary actor light and DrawEnv source](chara-engine-samplers-and-light-inputs.md#ordinary-actor-light-and-drawenv-source-v-unless-marked).
The selection for background and effect draws is on
[vertical fog enable, curves and blend](vertical-fog-clip-and-enable.md#weather-change-and-no-clip).

## Clear colour

A D3D9 `ClearTask::Process` (`0x00435B50`) calls device vtable slot `+0xAC`,
which is `IDirect3DDevice9::Clear` by the D3D9 ABI, with the flags from task
`+4`, the colour from `+8`, z from `+0x10` and stencil from `+0xC`. The factories
`0x00434110` and `0x004374F0` are referenced only from the data words at
`0x00F656A4` and `0x00F65BB4` (I: render-interface slot `+0x54`). The config key
`view_clear_color` (string `0x00F90378`) is registered in `0x004B8640` at
`0x004BA1AC` with the immediates `0xAAAAAAAA` and `0xFFFFFF` pushed at
`0x004BA1C5` and `0x004BA1CA`. No caller that passes a colour to a factory was
found, no reader of the key was found, and no link from the fog colour or the
weather layouts to the clear colour was found. The clear colour source is U.

## Unknowns

- Which render passes end with `+0x4E4` or `+0x4E5` set, so which draws mix
  fog at all, beyond the [per pass writes](#per-pass-fog-enable-writes).
  Sky programs were not walked.
- Whether the old name at controller `+0xC0` is cleared on a map change, and so
  whether the first lane of a new map can start a spatial fade.
- Which VFX colour form [applies](#character-and-vfx-fog-copies).
- The value role of dword 7 of an entry, which no function writes.
- The clear colour producer and the key reader.

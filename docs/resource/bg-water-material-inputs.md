# Background water material inputs

What the installed water materials feed their shader programs, which client
drivers can reach them, and how layout motions move their UV offsets.
Static read of the pinned install and `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`, all addresses are VAs). Counts and shapes only.
Tiers: V = verified from file bytes or instructions, I = inferred, U = unknown.
Where the labels are written out, STATIC is V from instructions, MEASURED is V
from installed files and INFERRED is I.
Context pages: [pram-packed-render-state.md](pram-packed-render-state.md),
[body-shader-constant-join.md](../actor/body-shader-constant-join.md),
[sky-celestial-layout-census.md](sky-celestial-layout-census.md),
[appearance-color-rows.md](../actor/appearance-color-rows.md),
[mtb-layer-playback.md](mtb-layer-playback.md).

## Method

- SHD and PRAM parsing and `vs_3_0` and `ps_3_0` disassembly with a local
  material probe over the install. The probe is an instrument, and the
  observations below name the bytes they rest on.
- Ghidra 12.1.4 string, cross-reference and memory queries over the executable.
- A byte search of the install `data` tree for ASCII names.
- A local parser over the installed motion files, layouts and models, for the
  motion, node and sampler record counts.

## Water materials (V)

PRAM render word `0x0819` is the water word, and it also carries rock and
effect materials (see [pram-packed-render-state.md](pram-packed-render-state.md)).
Loading the layouts of regions 101, 102, 103 and 105 with their live children
builds 882 meshes with that word. They use 49 distinct materials. The water
and wave materials among them are named `mizu*` and `nami*` (for example
`f0f_c0_mizu1_uv`, `f0t_b0_mizu1_uv`, `l0f_c0_mizu1_uv`, `r0f_c0_mizu1_uv`,
`f0f_c0_mizu2_uv`, `s0f_c0_nami1_uv`, `s0t_b0_mizu3_2h`, `s0t_b0_mizu4_2h`).
The others are `rock*`, `ent*`, `koux`, `kage`, `clot` and `TechCgfxShader*`.

## The uvofs vertex constants (V)

Thirty-eight of the 49 materials have a vertex program that declares
`uvofs0`, with `uvofs1`, `uvofs2` or `uvofs3` on some. Each is a Float4 in the
vertex CTAB. In the vertex programs read for `f0f_c0_mizu1_uv`,
`f0f_c0_mizu2_uv`, `r0f_c0_mizu1_uv`, `f0t_b0_mizu2_uv`, `s0f_c0_nami1_uv`,
`s0t_b0_mizu3_2h` and `s0t_b0_mizu4_2h`, `uvofsN.xy` is added to the
`texcoordN` vertex input and the sum is written to the matching varying, with
the V flip applied after the sum. The mizu1 and mizu2 programs use registers 28
to 30. The nami program uses 28 and 29, and its `fogParam` sits at register 30.
None of these 7 programs multiplies the offset by anything, so the constant is
a UV translation in texture units in the programs read. The other 31 materials
that declare `uvofs0` were not read by hand.

## The uvofs values the material carries (V)

The PRAM of each of those materials has one parameter record per declared
`uvofsN`. The record is stage 0 (vertex), kind byte 1, component count 2, with
bytes `+0x03..+0x0F` zero and the Float4 at `+0x10`. Nothing in the record
other than the Float4 differs between a water material and a rock material.
The mizu and nami materials carry nonzero values on some lanes and zero on
others. The nonzero magnitudes are mostly 0.02 or less, and a few lanes hold
whole numbers (2.0, 1.0, -1.0 and 30.0 on uvofs0 lanes, 1.0 on others, 1.328881
on one). The `rock*` and `ent*` materials carry zero. These values are fixed
offsets, not rates. A [motion](#motion-writer) replaces the lanes it names (the
join to the material is I), and the other lanes keep them. A whole number is a
no-op under a repeating sampler. The default-record writer reads PRAM values at
draw time and uploads them without change for the body table (`0x00C3DF50`,
`0x00C3E8B0`, see
[body-shader-constant-join.md](../actor/body-shader-constant-join.md#names-material-records-and-bbox)).
That the zone materials take the same writer is I, since the same material
application `0x00C3EE71` serves them and no zone-specific branch was read.

## No time input in the programs (V)

The scan covers declared CTAB names only, so time carried in an unnamed
constant or inside a shared register such as `fogParam` is not excluded.
Across the vertex and pixel CTAB names of all 49 materials, none contains
time, tick, frame, scroll, ripple, anim, mime or distortion. The names with
`waving`, which are `wavingIndex`, `wavingDirR`, `wavingDirG`, `wavingDirB`, `wavingPowerR`,
`wavingPowerG` and `wavingPowerB`, appear in the programs of 2 materials,
`l0f_p0_koux1_1h` and `r0f_bv_kage0_1h1`. The name `mimePercent` appears in
none. Neither program name is a `mizu` or `nami` material. The
[wind driver](wind-sway.md#order-against-the-material-values) overwrites the
PRAM values of the waving constants at each draw, including the 0.001 that 13
installed records carry for `wavingPowerB`.

## Shader drivers that do not apply (V)

`WaveAnimShaderDriver` initialization `0x00C65410` resolves `wavingIndex`,
`wavingPower*`, `wavingDir*` and `mimePercent` by name, and its acceptance test
at `0x00C656A1..0x00C656B3` needs `wavingIndex` or `mimePercent`
([body-shader-constant-join.md](../actor/body-shader-constant-join.md#accepted-driver-registers)).
The `mizu` and `nami` vertex programs declare neither, so the driver does
not accept them.

`DistortionShaderDriver` (RTTI `.?AVDistortionShaderDriver@shaderDriver@Renderer@Dw@Engine@CDev@SQEX@@`,
string `0x0130A418`) names the sampler `distortionMap` (string `0x010D2560`) and the
constants `distortionModelCenter` (`0x010D2920`), `distortionRotMatrix`
(`0x010D2938`), `distortionScreenTexSize` (`0x010D294C`), `distortionNormalPower`
(`0x010D2964`), `distortionPivot` (`0x010D297C`) and `distortionParam`
(`0x010D298C`). The constant names are each referenced only from `0x00C133E0`
(below), one reference per name between `0x00C1352C` and `0x00C135F4`. The
sampler name `distortionMap` is referenced only from `0x00C11230` (at
`0x00C11990`, `0x00C11F5A` and `0x00C11FCF`), which also references
`screenMap` and `vfxDepthMap` and has the single caller `0x00C123F0` (call at
`0x00C1240C`). That reference is a sampler name
lookup of the distortion path, not a constant handle, so only `0x00C133E0`
resolves the six `distortion*` constant names. No water program declares any of
those names. In the 7 programs read by hand and in the CTAB name scan of all 49
materials, none declares a `distortion*` name. The scan cannot rule out time
carried in an unnamed constant or in a shared register such as `fogParam`.

## Writers of the name uvofs in the client (V)

| Place | Observation |
|---|---|
| `0x00C133E0` | Looks up `uvofs0` to `uvofs3` and `textureMatrix0` to `textureMatrix3`, then `controlColor`, `modulateColor`, `depthOffSetWVPMatrix`, `vfxVanmMergePercent`, the six `distortion*` constant names, `fogParam`, `fogColor`, `vfogRange`, `vfogTopColor` and `vfogBottomColor`. The strings are referenced at `0x00C133E4..0x00C133FC` and `0x00C1343A`, a second use of `uvofs0` and `uvofs1` after the first loads, which is not explained here. The only caller is `0x00BBB610` at `0x00BBB814`, the constructor of `SQEX::CDev::Engine::Vfx::Qix::Resource::Shader::ShaderManager`. |
| `0x01308800` | A data row holding the pointer to the `uvofs0` string. The [VFX default table](vfx-drawresource-and-shaders.md) lists the `uvofs0` to `uvofs3` defaults. The row has no cross-reference in the Ghidra project. |
| `0x00C11230` | The sampler-side lookup of the distortion path. It references `distortionMap`, `screenMap` and `vfxDepthMap`. Its single caller is `0x00C123F0` (call at `0x00C1240C`), which has three callers `0x00C138A0`, `0x00C13990` and `0x00C13F40`. Nothing here names `uvofs`. |
| Appearance writer `0x008DC189..0x008DC28B` | Writes `diffuseColor*`, `multiDiffuseColor*`, `specularColor*`, `reflectivity*` and `shininess`. No `uvofs` name. |

The only other occurrence of the bytes `uvofs` in the file is the `uvofs0`
name inside the embedded vertex constant table `0x010BFB80`
([model-draw-context-matrix-registers.md](model-draw-context-matrix-registers.md#register-names-from-embedded-constant-tables)),
which is shader metadata and not a string that code looks up. The VFX shader
manager resolves the handles for the VFX programs and not for the zone
materials.

## Layout and script routes (V)

A byte search of the install `data` tree finds `RaptureMaterial` (the layout
clip classes `RaptureMaterialClip`, `RaptureMaterial2Clip` and the `Lay`
variants) in 137 files. Those files carry the material parameter names
`vertexColorBias`, `emissiveColor`, `diffuseColor`, `wavingPowerR`, `wavingPowerG`,
`wavingPowerB`, the nine `wavingDir*` lanes, `multiDiffuseColor`, `modulateColor`,
`diffuseScale` and four occlusion colors. The waving names belong to embedded
[wind curve files](wind-sway.md#models-that-sway), not to a clip. None of the
137 files contains the byte string `uvofs`, so no layout clip names it. The
layout names `uvofs`
motions through the [motion list of a BG node](#motion-list-of-a-bg-node)
instead. The decoded client Lua registry carries no native that names a
material, UV or scroll parameter.

## Mutable parameter route (V)

`MaterialInstanceNode` vtable `0x010D646C` slot 4 is `0x00C3F310`, a setter by
name with a component letter, and `0x00C3EA90` applies the mutable entries
each draw ([body-shader-constant-join.md](../actor/body-shader-constant-join.md#names-material-records-and-bbox),
[appearance-color-rows.md](../actor/appearance-color-rows.md)). The executable
holds no lane name such as `uvofs0Y` to pass to it. The curves of installed
motion files carry such names, and the section below gives their route.

## Motion writer

STATIC. The per-frame writer is the motion layer sampler. For a layer that is
not additive ([layer byte `+0x90`](mtb-layer-playback.md) bit 0 clear),
`0x00E01530` calls `0x00E0B720` for each enabled unit, which calls
`0x00E0A000`. The additive branch calls `0x00E0B7D0` instead and was not traced
to a material. `0x00E0A000` walks a list of targets. For each curve it evaluates
the curve at the layer time (curve slot `+0x0C`), reads the curve name (curve
slot `+0x04`) and passes both to target slot `+0x10` through a register-indirect
call at `0x00E0A0FA`. In the `MaterialInstanceNode` vtable that slot is the
setter `0x00C3F310`.

INFERRED. The target of a water curve is the model's `MaterialInstanceNode`.
The binder `0x00E09130` finds a target for each curve section by name, with a
case-insensitive compare in `0x00A3B390` or through `0x00A3B600`. It then
queues through `0x00E0B950` every curve whose name `0x00E09410` does not
recognise. The slot layout, lane names and installed material names fit this
target. The code that registers material nodes in the searched set was not
read.

STATIC. In that setter the value replaces the PRAM lane and is not added to it.
A new override record starts from the PRAM Float4 (`0x00C3CEE0`) and the setter
replaces one lane. `MaterialInstanceNode::Apply` `0x00C3ECA0` applies the PRAM
defaults first and the override records afterwards through `0x00C3EA90`. The
depth path `0x00C3EFD0` makes the same call at `0x00C3F08C`.

STATIC. On this route a material moves only when a started motion names it, only
on the named lanes, and only for parameters it has as a PRAM record. The setter
stores nothing for a missing name.

## Motion list of a BG node

STATIC. A BGChip or BGParts node holds a list reference at `+0x14`, a count at
`+0x18` and a signed default index at `+0x1C`. Each entry is 12 bytes.

| Entry field | Meaning |
|---|---|
| `+0x00` | Motion name reference |
| `+0x04` dword | Time offset in motion frames, used when flag bit 0 is set |
| `+0x08` byte | Not traced |
| `+0x09` flag byte | Bit 0 selects the global-time variant, bit 1 randomises the offset |

STATIC. Setup `0x00A97420` (BGChip) or `0x00A98330` (BGParts) walks every entry
and needs a non-null model object.

- Bit 0 clear: the motion is registered, and started only when the default
  index is zero or greater.
- Bit 0 set: `0x00A96D50` (BGParts `0x00A97C60`) registers and starts the motion
  whatever the default index holds. An index of zero or greater only issues a
  second play request.

## Motion clock

STATIC. An entry with bit 0 clear starts at time 0 when the instance is set up
(`0x00ABA970`, `0x00ABA830`). It then follows the ordinary
[layer time advance](mtb-layer-playback.md#time-advance) at rate 1.0, which is
30 motion frames per second of elapsed time and not a count of drawn frames.
Looping is on, with the [wrap rule](mtb-layer-playback.md#loop-and-clamp) of
that page.

STATIC. An entry with bit 0 set uses a `GlobalTimeMotionInfo`. The property
routine `0x00A96F70` (property virtual `+0x24`, `0x00A96FE0`) calls `0x00ABAA80`
for each such entry, which sets the motion time in frames to
`30 * (clock + offset * 300000 / 30) / 300000`. The clock comes from slot 9
(`0x00A92350`) of the layout world at `0x0136578C`, which reads the global time
object at world `+0x38`. For `RaptureLayoutWorldGlobalTime` (vtable
`0x00FBFA4C`) the clock is 0 at construction (`0x006530D0`), grows by the passed
delta at each update and is masked with `0x7FFFFFFF` (`0x00653140`).

STATIC. The time setter `0x006291C0` reduces a non-negative time with
`fmod(time, end + 1.0)`, where `end` is the layer end frame (`0x00A726E0`,
`0x00E00E70`). A global-time motion therefore repeats every `end + 1` frames.
Times from `end` up to `end + 1` then pass through the wrap rule, which gives
`2 * (time - end)` for start 0.

INFERRED. The Rapture class is the object at world `+0x38`, and its update delta
is in 1/300000 s.

## Installed water motions

MEASURED. 86 installed files, all standalone `SEDBmtb`, carry `uvofs` lane
curves. All have header scalar 30.0, and their end frames range from 149 to
6400. The most common are 3199 (39 files), 600 (12) and 3200 (9). They hold 528
`uvofs` lane curves: 336 of type 3 (`FixedCurve16`), 99 of type 4
(`LinearCurve16`) and 93 constants. All four parameters occur, on X and Y lanes
only. The curves name `mizu*`, `nami*`, `wate*`, `wtr*` and `ktei*` materials.

MEASURED. On all 435 non-constant lanes the last key value minus the first is a
whole number within 0.002, so the first and last keys give the same picture
under a repeating sampler. Scrolling lanes move by whole tiles and swaying
lanes return to their start.

| File | Material | End frame | Lanes |
|---|---|---:|---|
| `data/61/AA/00/13.DAT` | `f0f_c0_mizu1_uv` | 600 | `uvofs0X` constant 2.0. Linear: `uvofs0Y` 0 to -2, `uvofs1X` 0 to -2, `uvofs1Y` 0 to 2, `uvofs2X` 0 to 2, `uvofs2Y` 0 to 1 |
| `data/61/AA/00/16.DAT`, `data/61/AA/00/1E.DAT` | `f0t_b0_mizu2_uv`, `_f0t_b0_mizu2_uv` | 600 | Only `uvofs1Y`, 0 to 10 |
| `data/89/92/00/0A.DAT` | `s0f_c0_nami1_uv` | 300 | Sway: `uvofs0Y` 0, 0.1, 0 and `uvofs1Y` 0, -0.05, 0 |
| `data/89/92/00/06.DAT` | `s0f_c0_mizu1_uv` | 3200 | Moving lanes shift one tile per loop. `uvofs2X` and `uvofs3Y` stay 0 |

MEASURED. Layout rows tagged `btm` reference 84 of the 86 motions. The other
two are `0x89EE0000` and `0x89EE0001`. 1227 BG nodes in 72 layouts use one, with
one motion entry each. These are layout nodes, and placed instances were not
counted.

- Flag bit 0 is set on 824 entries and clear on 403. Entry dword `+0x04` is 0 on
  all.
- The default index is 0 on 1225 nodes and -1 on 2 (`data/28/D9/00/00.DAT` node
  `0x20C74` and `data/28/D9/00/05.DAT` node `0x19DB28`). Both -1 nodes have flag
  bit 0 set, so setup still starts their motion.
- On 1225 nodes the model contains every material name the motion animates. On
  the other 2 (`data/29/D9/00/05.DAT` node `0x110EB0` and `data/29/D9/00/07.DAT`
  node `0x4708C`) it contains none.
- Within one layout no model key is used with two different motions or flag
  values.

## Environment map of the water samplers

The water pixel programs declare the samplers `reflectMap` and
`lightDiffuseMap`, and the material sampler records carry the name
`DrawEnv00Texture_0` for both (V). STATIC. That name is not looked up. The bind
routine `0x00C402B0` selects a DrawEnv slot by
[record flag bit and slot byte](chara-engine-samplers-and-light-inputs.md#sampler-records-and-the-engine-bind-v).

MEASURED. The 783 distinct models used by the nodes above hold 1854 sampler
records with a DrawEnv texture name at record `+0x20`. All 1854 have flag byte
`0xA0`, argument 0 and slot 0. Another 1854 occurrences of the name are not at
that record position and were not counted as records.

STATIC. The layout initializer `0x00A82020` fills the slots from the
[environment-map object](zone-lighting-source-and-time-of-day.md#cube-object-reference)
of the DrawEnv node. The concrete type that supplies the textures is unresolved.
Other writers copy another DrawEnv's slots or assign pooled entries. The draw
uses the DrawEnv at node `+0xF4`, or the
[scheduler default](chara-engine-samplers-and-light-inputs.md#same-machinery-for-actors-and-terrain-v-unless-marked)
when that is null. When both are null, `0x00C58310` leaves the previous DrawEnv
in place. BG setup `0x00AA97C0` (BGChip) and `0x00AAA920` (BGParts) install a
DrawEnv on the model when the `+0x00` reference of the
[instance property record](map-layout-open-fields.md#nine-descriptor-node-bg-instance-property)
is non-null and its lookup succeeds.

STATIC. In weather modes 1 to 3 the weather DrawEnv of the same name
[replaces that layout DrawEnv](zone-lighting-source-and-time-of-day.md#scenery-drawenv-and-light-set).
A placement whose record names none takes the default DrawEnv.

INFERRED. At a zone draw both samplers share one cube, from the DrawEnv that the
placement holds.

## Not established (U)

- The code that registers a model's `MaterialInstanceNode` objects in the target
  set searched by `0x00E09130`.
- Whether the additive branch `0x00E0B7D0` of `0x00E01530` also writes material
  lanes.
- The caller that runs `0x00A96F70` for global-time entries and how often it
  runs.
- Whether anything starts the motions `0x89EE0000` and `0x89EE0001`.
- Which DrawEnv names the water placements hold. The
  [name census](zone-lighting-source-and-time-of-day.md#installed-drawenv-names)
  does not count water separately.
- The identity of the default object bound for an empty slot.
- Any water-specific reflection or refraction pass. None was found on the path
  above, which does not prove that none exists.
- Water motion in a running client. No execution was observed.

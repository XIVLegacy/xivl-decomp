# Background water material inputs

What the installed water materials feed their shader programs, which client
drivers can reach them and that no writer of a time varying input is found.
Static read of the pinned install and `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`, all addresses are VAs). Counts and shapes only.
Tiers: V = verified from file bytes or instructions, I = inferred, U = unknown.
Context pages: [pram-packed-render-state.md](pram-packed-render-state.md),
[body-shader-constant-join.md](../actor/body-shader-constant-join.md),
[sky-celestial-layout-census.md](sky-celestial-layout-census.md),
[appearance-color-rows.md](../actor/appearance-color-rows.md).

## Method

- SHD and PRAM parsing and `vs_3_0` and `ps_3_0` disassembly with a local
  material probe over the install. The probe is an instrument, and the
  observations below name the bytes they rest on.
- Ghidra 12.1.4 string, cross-reference and memory queries over the executable.
- A byte search of the install `data` tree for ASCII names.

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
on one). Several magnitudes in the probe logs are exact reciprocals: 0.003333333
(1/300), 0.001666667 (1/600) and 0.01666667 (1/60). That is a pointer for the
unit question below and does not settle it. The `rock*` and `ent*` materials carry zero. A whole number is a no-op
under a repeating sampler, so the whole-number lanes read as static offsets or
as unit fields and nothing in the record or the program says which (U). The
default-record writer reads PRAM values at draw time and uploads them
without change for the body table (`0x00C3DF50`, `0x00C3E8B0`, see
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
none. Neither program name is a `mizu` or `nami` material.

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
`diffuseScale` and four occlusion colors. None of the 137 files contains the
byte string `uvofs`, so no layout clip names it. The decoded client Lua
registry carries no native that names a material, UV or scroll parameter.

## Mutable parameter route (V)

`MaterialInstanceNode` vtable `0x010D646C` slot 4 is `0x00C3F310`, a setter by
name with a component letter, and `0x00C3EA90` applies the mutable entries
each draw ([body-shader-constant-join.md](../actor/body-shader-constant-join.md#names-material-records-and-bbox),
[appearance-color-rows.md](../actor/appearance-color-rows.md)). A producer
that called this setter every frame with a `uvofs` name could animate the
offset. No caller that passes such a name was found, and the executable holds
no string a caller could pass for it.

## Not established (U)

- The writer that changes `uvofs0` to `uvofs3` of a `mizu` or `nami` material
  over time, if one exists. The direct string, layout and Lua routes above are
  closed. Callers of the setter `0x00C3F310` reached through register-indirect
  calls were not enumerated.
- The unit of the stored values per second or per frame, and the clock a
  writer would use.
- Whether retail scrolls these materials at all. The PRAM values alone give a
  fixed offset.
- Any water reflection or refraction pass. The pixel programs of the water
  materials declare the samplers `reflectMap` and `lightDiffuseMap`, and the
  material sampler records bind both to the name `DrawEnv00Texture_0`, a
  draw-environment texture. What fills that texture and whether a
  water-specific pass writes it were not traced (U).

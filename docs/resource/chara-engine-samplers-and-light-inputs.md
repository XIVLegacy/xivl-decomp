# Chara engine samplers and light inputs

How a character material pixel program gets its two environment cube
samplers and its light constants from the engine, and where the engine side
of that data lives. Static read of `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, PE32 image base `0x00400000`, all locators VA) plus a structure-only
read of the installed `client/chara` tree and `data/29/B0/00/0F.DAT`. No
retail bytes are recorded. Only addresses, counts, register numbers and
shapes. Tiers: V = verified from cited instructions or file bytes,
I = inferred, U = unknown.

Instruments: Ghidra 12.1.4 through ghidra-cli (`disasm`, `x-ref`, `strings`,
`memory read`) over the executable, and a local ps_3_0 token decoder run on
the embedded shader bytes. Offsets of vtable slots are byte offsets from the
RTTI vftable listed in `config/ffxivgame.rtti.json`.

Neighbouring owners:

- Pixel formulas for the PRAM families, and the non-PRAM constant list, are in
  [Character material pixel shaders and colour flow](chara-material-shader-colour-flow.md).
- The light node, the draw-time light list and the ambient accumulation are in
  [Zone lighting source and time of day](zone-lighting-source-and-time-of-day.md).
- The DrawEnv fog path and the lane selection are in
  [Weather, sky and fog environment path](weather-sky-fog-environment-path.md).
- The call chain into `SetEnvmapTexture` is in
  [DrawEnv texture-binding boundary](draw-env-texture-binding-boundary.md).
- The weather layout object inventory is in
  [Weather layout resource shape](weather-drawenv-resource-shape.md).

## Summary

- The two cube samplers of a character material, `reflectMap` and
  `lightDiffuseMap`, are bound by a flag bit and a slot byte in the PRAM
  sampler record, not by name. Both records read slot 0 across the whole
  `chara` corpus, so both samplers bind the same cube, slot 0 of the draw's
  DrawEnv (V).
- The layout loops forward indexed values from a lookup return. Known cube
  interfaces expose matching array storage, but the concrete lookup return
  and serialized resource identity remain unresolved. Other observed slot
  writers copy another DrawEnv's pointer or assign weather-pool entries (V).
- Each character controller selects its light set and DrawEnv from the ground
  under its own actor, or from an override name, and fades between sources over
  60 frames, see
  [Ordinary actor light and DrawEnv source](#ordinary-actor-light-and-drawenv-source-v-unless-marked)
  (V).
- The per-node ambient block that seeds the draw ambient colour is the 16
  bytes at node `+0x134`, seeded to (0, 0, 0, 1.0) and summed with the node's
  type 4 lights (V).

## Pixel program inputs (V)

Program `mtc001e216pc_a_000.fpo`, the ps_3_0 program of the c001 equipment
material `e216` (`pch`), at file offset 3520 of
`client/chara/pc/c001/equ/e216/pch_mdl/0001`. The PRAM block of that file
starts at file offset 13760. The `_001` sibling at file offset 9312 is not
decoded here.

CTAB register map for the light and environment inputs:

| Name | Register | Note |
|---|---|---|
| `reflectMap` | `s0` | cube sampler (declared texture type 3) |
| `lightDiffuseMap` | `s1` | cube sampler (declared texture type 3) |
| `_sampler_00 _01 _02` | `s2 s3 s4` | 2D |
| `shadowMap0` | `s10` | 2D |
| `DirLightDirections`, `DirLightColors` | `c187..c188`, `c189..c190` | two directional lights |
| `PointLightPositions`, `PointLightColors`, `PointLightParams` | `c171..c174`, `c175..c178`, `c179..c182` | four point lights |
| `ambientLightColor`, `ambientColor` | `c191`, `c200` | two ambient terms |
| `latitudeParam` | `c199` | |
| `reflectMapLod`, `reflectivity`, `reflectMapInfluence`, `refAlphaRestrain` | `c207`, `c208`, `c209`, `c211` | |
| `lightDiffuseMapLod`, `lightDiffusePower`, `lightDiffuseInfluence` | `c212`, `c213`, `c214` | |
| `fresnelExp`, `fresnelLightDiffBias` | `c215`, `c216` | |
| `specularInfluence` | `c204` | |

The CTAB has no hemisphere constant and no single light direction constant.
All directional lighting comes through `DirLightDirections[2]` and
`DirLightColors[2]`.

Observed arithmetic, in the order the program applies it:

- Direct light: `albedo * (ambientColor + ambientLightColor + sum over the two
  directional lights of sat(N . -L) * colour + point loop)`, multiplied by
  `v0`. The per-light accumulation is two `rep` loops, the point loop selects
  its slot with `cmp` ladders over `c171..c182`.
- Diffuse cube term: `lightDiffuseMap` is read with `texldl` at the perturbed
  world normal, LOD in `.w` from `lightDiffuseMapLod`. The term is `albedo *
  v7 * cube * (lightDiffusePower * view factor)`, scaled by `1 - sat(length(
  latitude(direct)) * lightDiffuseInfluence)`, and added on top of the direct
  light. The view factor is `lrp_sat` of the fresnel `pow(1 - |N . V|,
  fresnelExp)` between `fresnelLightDiffBias` and 1.
- Reflection: `reflectMap` is read with `texldl` at the reflected view vector,
  LOD from `reflectMapLod`. The sample is multiplied by `reflectivity` (mixed
  with `multiReflectivity` by the colour mask), the fresnel factor and
  `refAlphaRestrain`, and attenuated by `1 - sat(length * reflectMapInfluence)`.
- Specular uses the same attenuation form with `specularInfluence`.
- Tail: shadow term, fog mix with `fogColor`, `* modulateColor`, the
  `latitudeParam` scale and offset, then `* glareLdrScale.x`.

The PRAM block of this material carries `lightDiffuseMapLod` 6.3,
`lightDiffusePower` 2.5, `lightDiffuseInfluence` 0.58, `reflectMapLod` 4.0,
`reflectMapInfluence` 0.58, `fresnelExp` 2.0, `fresnelLightDiffBias` 0.6,
`ambientColor` 0 and `ambientLightColor` 0. The strings `ambientColor`,
`lightDiffuseMap`, `reflectMap`, `lightToneMap` and `shadowMap0` are not
defined as standalone strings in the executable. A search for
`lightDiffuseMap` and `reflectMap` finds only `cubeLightDiffuseMap` at
`0x010D2AFC` and `cubeReflectMap` at `0x010D2AEC`, referenced from `0x00C13D70`
and from a table at `0x01308BEC`, a different consumer that is not traced here.
So no engine code resolves `ambientColor` by name. `ambientLightColor` is
resolved by the driver, see
[colour flow](chara-material-shader-colour-flow.md#client-side-drivers-for-the-non-pram-constants-v-locators).
(I: `ambientColor` therefore keeps its PRAM value unless a colour row writes
it. The colour-row lanes in the colour-flow page do not include it.)

The cube resources in the weather bundles are 128 by 128 RGBA8 with 8 mip
levels, see
[DrawEnv cubes](zone-lighting-source-and-time-of-day.md#drawenv-cubes). By
arithmetic, level 6 is 2 by 2 and level 7 is 1 by 1, so a sample at LOD 6.3
lies between those two levels (I: an irradiance-like blur). The `texldl` LOD
is the PRAM float, so a lower authored value reads a sharper level.

## Sampler records and the engine bind (V)

PRAM sampler record, fields read by the bind routine at `0x00C402B0`:

| Record byte | Use |
|---|---|
| `+0x03` | Flag byte. Bit `0x80` marks an environment sampler. Bit `0x20` passes the state block at `+0x10`. |
| `+0x0C` | Sampler argument passed to the bind helper `0x00C46020`. `0xFF` skips the record. |
| `+0x0D` | Environment slot. Signed byte, the routine skips the record above `0x1F` unsigned. |
| `+0x10` | Sampler state block, passed by address when flag bit `0x20` is set. |

Layout of the PRAM body that those reads assume: sampler count at body `+0x14`,
a table of record offsets at the body offset stored at body `+0x18`, and a
table of sampler name offsets at the body offset stored at body `+0x1C`. The
first candidate string of a record starts at record `+0x20`.

`0x00C402B0` has two callers, both in `0x00C3D340` (the packed-state consumer
described in [PRAM packed render state](pram-packed-render-state.md)), at
`0x00C3D57C` and `0x00C3D597`. The routine runs only when the draw context
byte at `C +0x776` is set (`0x00C47AC0`). For each record with flag bit `0x80`:

| Condition | Observed operation |
|---|---|
| `C +0xC38` is null | Nothing is bound for the record. |
| `+0x0D` above `0x1F` | Nothing is bound. |
| Otherwise | `C +0xC40` receives the slot, `GetEnvmapTexture` (`0x00C20480`) is called on the DrawEnv at `C +0xC38`. |
| Slot holds a texture | The object at texture `+0x40` is bound through `0x00C46020` with the record argument. A zero object skips the bind. |
| Slot is empty | The bind helper receives entry 4 of the pointer vector at `[0x01374DB8] +0x14` instead. |

(I: the entry 4 object is a default texture. Its identity is not traced.)
Records without flag bit `0x80` take the other branch. When the flag byte
shares a bit with the byte at `0x01374D78`, the record binds global textures
through `0x00C3F630` for flag bits `0x01`, `0x02`, `0x04` and `0x08`.
Otherwise it binds the per-record texture the caller supplies, resolved by
name per material instance, see
[Chara global texture names](chara-global-texture-names.md). The executable holds the strings `Global00Texture`, `Global01Texture`
and `Global02Texture` at `0x010D7384`, `0x010D73A0` and `0x010D73BC`. No
`DrawEnv0...` string exists, and no routine compares a record's candidate
strings with anything on the environment branch.

Corpus scan over the installed `client/chara/{pc,mon,wep}` files whose path
ends in `_mdl` and that hold `SEDBshd` (5462 `pc`, 163 `mon`, 322 `wep`, 5947
total), parsing every PRAM sampler record by the layout above:

| Group | Records with flag bit `0x80` | Flag byte | `+0x0C` | `+0x0D` |
|---|---|---|---|---|
| `pc` | 14804 | all `0xA0` | all 0 | all 0 |
| `mon` | 566 | all `0xA0` | all 0 | all 0 |
| `wep` | 900 | all `0xA0` | all 0 | all 0 |

That is 16270 records. By name table, 8186 are `lightDiffuseMap` and 8084 are
`reflectMap`. 8084 PRAM blocks carry both and 102 carry `lightDiffuseMap`
alone. The first candidate string of these records is `DrawEnv00Texture_0` in
10932 records and `DrawEnv00Texture<N>_0` with N from 1 to 36 in the rest, a
few lack the `_0` tail. Slot 0 is read in every case, so the candidate string
does not choose the slot.

Result: a null DrawEnv binds nothing, an empty slot binds the default object,
and both engine samplers bind slot 0 of the draw's DrawEnv. `reflectMap` and
`lightDiffuseMap` therefore read the same cube resource. Their different
sampling (reflected view vector at `reflectMapLod`, normal at
`lightDiffuseMapLod`) uses the same resource.

### Sampler state block and LOD bias (V)

The bind helper `0x00C46020` reads the state block that the record passes:

- Byte `+0` gives the min and mag filter arguments, 1 when it is zero and
  2 otherwise. Byte `+1` gives the mip filter argument the same way
  (`0x00C4605F..0x00C46085`).
- Byte `+2` is a signed bias in eighths, `byte * 0.125` (binary64 0.125 at
  `0x00F598A8`, `0x00C46056..0x00C46076`).
- When the texture has one level the helper passes bias 0.0 and mip filter
  0 (`0x00C46088..0x00C46093`).
- Bytes `+3` and `+4` reach `0x00418380` and a three-entry selector
  (`0x00C46099..0x00C460E7`), not traced here.

`0x004186E0` stores the bias as the byte `bias * 8.0` (binary64 `0x00F57E48`)
in the stage record at `0x013290D8 + 0x30 * stage` and passes it to
`0x0041CD00` (`0x004186F9..0x00418733`). `0x0041CD00` writes sampler state
8 (`D3DSAMP_MIPMAPLODBIAS`) as `byte * 0.125` plus 0.0, 0.5 (binary64
`0x00F59898`) or 1.0 (binary64 `0x00F598A0`) for the value 0, 1 or 2 that
`0x004181E0` reads from `0x01329888` (`0x0041CD00..0x0041CD90`). It then
writes states 6, 5 and 7, the last as 2, and with a mip argument of 0 it
writes states 9, 8 and 7 as 0 (`0x0041CDB8..0x0041CE59`).

`0x01329888` is written only by `0x0041BCF0`, reached through the thunk
`0x004181D0`, whose one caller is `0x00403183` in `0x00402B30`. It passes the
dword at its frame `+0x398`. The setting behind that value is not traced.

I: a state block whose byte `+2` is `0xF8` gives a bias of -1.0 plus the
selector's 0.0, 0.5 or 1.0. Whether `texldl` honours
`D3DSAMP_MIPMAPLODBIAS` on the target hardware is not established here.

## Selected equipment sampler stages (V)

The installed `client/chara/pc/c001/equ/e216/pch_mdl/0001` has
35280 bytes and SHA-256
`dd5e2f98859bcee333f2a74e5ab9a4ed76fb6847f781c4ba7d7519c951ed02f4`.
Its PRAM body at file offset `0x35D0` has five samplers. Both
`mtc001e216pc_a_000.fpo` and `mtc001e216pc_a_001.fpo` reflect
the same two cube names in their pixel program constant tables.
The serialized stage and the reflected register are separate inputs.

| Ordinal and name | Record offset | Kind, flags | Serialized stage, DrawEnv slot | State key | Reflected stage in both programs |
|---|---|---|---|---|---|
| 0 `reflectMap` | `0x3BEA` | 2, `0xA0` | 0, 0 | `0xCF67CD28` | 0 |
| 1 `lightDiffuseMap` | `0x3C5A` | 2, `0xA0` | 0, 0 | `0x952C03D1` | 1 |

The two pixel bytecodes begin at `0x0DC0` and `0x2460`.
For the first program, the named constant table entries are at
`0x1018` and `0x0F50`. For the second they are at `0x26B8`
and `0x25F0`. Each entry uses register set 3 and count 1.
Pixel program creation passes the same bytecode to reflection
at `0x00419603` and creation at `0x00419612`. The reflection
reader stores the name hash and register index at
`0x0041A0FA/0x0041A102`.

The ordinary table builder `0x00C3E872 -> 0x00C3DDB0`
starts each ordinal at stage `0x0F`. For kind 2 it looks up
the PRAM name in the program's reflection at `0x00C3DE87`
and stores a resolved stage at `0x00C3DF2A`. The apply path
selects the mapping whose identity equals draw context
`+0xBB8`. With context `+0x776` clear, the record reads
its DrawEnv slot at `0x00C3EF2F` and updates the retained
parameter by ordinal. `0x00C5B28E` reads the mapped stage
and `0x00C5B35C` offers the retained handle at that stage.
Given one of the two equipment programs, an available slot-zero
cube and no replacement, both offers use that cube at stages 0
and 1. The parameter path can substitute the handle before
the offer.

With context `+0x776` set, the separate direct path can
refresh the mutable record stage on a program-handle mismatch.
`0x00C40D73` stores the stage found by PRAM state key in
the selected global pixel object's map. That map receives
its reflected stage and hashed PRAM name at
`0x00C57144/0x00C57146`. A miss can try the separate name
lookup at `0x00C40D8E`. The binder rereads record
`+0x0C` and the distinct slot byte `+0x0D`.
This route uses the equipment map only if a compatible
program supplies it. Without the override at context
`+0xBA8`, the enabled path uses internal programs at
`0x010F80E0` and `0x010F8290`. Each reflects only
`projectedMap` at stage 0 and was built with null PRAM.

`0x00418410` can substitute a zero texture under the
global texture mask, preserving the stage. The wrapper
at `0x0041BEFC` forwards it to the backend at
`0x004231C7`. All three backend paths preserve it at
task `+4`, through the device call at `0x00435796`.
The selected live draw, actual masks, effective texture,
queue execution and device result remain unknown.

## Where the cube comes from (V unless marked)

Writers of the DrawEnv slot array (`SetEnvmapTexture`, `0x00C20410`, see the
[binding boundary](draw-env-texture-binding-boundary.md)):

| Caller | Observed source |
|---|---|
| `0x00A82020` | Layout initializer. Loop `i` from 0, return of the unresolved lookup receiver's slot `+0xAC(i)` stored into slot `i`. Known cube interfaces select `0x008D5980`, but the actual return type is unresolved. |
| `0x00A816C0` | Second loop of the same shape, in slot 34 of the `LayoutDrawEnvObject` vftable (`0x0109FD44`, entry at `0x0109FDCC`). |
| `0x008CB370`, `0x0083BBE0`, `0x007D4E30`, `0x007D6180` | Each reads `GetEnvmapTexture(i)` from another DrawEnv and stores the pointer, with no generation. |
| `0x007E6300` | Reads the DrawEnv argument's slots, then stores entries of a pooled list into slots. |

`0x008D5980` is a bounds-checked array getter: array pointer at `+0x50`,
24-bit count at `+0x54`, a null return for an index at or above the count.
Its address is in vftable slots 42 and 43 of RTTI
`SQEX::CDev::Engine::Lay::Stella::Layout::CubeMapBaseObject` (vftable
`0x010A659C`) and of
`Application::Scene::Actor::Map::Layout::RaptureCubeMapBaseObject` (vftable
`0x01061704`).

The known cube writer and getter address the same storage after their
four-byte interface adjustment. This does not identify the layout lookup
return, establish loader ordering or select a serialized resource. The
[binding boundary](draw-env-texture-binding-boundary.md#conditional-source-and-runtime-storage-joins)
retains those joins and limitations. Other observed writers copy a pointer
or assign an entry of a pooled list. `Leap` for the DrawEnv fog parameters (`0x007D4E30`) copies the
source's 32 slot pointers rather than blending them. The entries that
`0x007E6300` assigns are the render targets of the
[cube fade](zone-lighting-source-and-time-of-day.md#cube-fade), which mixes the
time slices and the queued weathers.

`DrawEnvCubeBlendShaderDriver` is not part of that fade and does not read the
clip fields. The class (RTTI vftable `0x010F8E1C`) has an init at
`0x00C67E50` resolving the constants `drawEnvCubeMap` and `drawEnvBlendRatio`
(strings `0x010F8DB4`, `0x010F8DC4`) and an apply at `0x00C67EA0`. The apply
reads `C +0xC3C`, `C +0xC40` and `C +0xC44`, requires the ratio strictly
between the float at `0x01086650` and 1.0, calls `GetEnvmapTexture` on the
`C +0xC3C` object with the slot at `C +0xC40`, and binds the result. `C +0xC40`
is the slot the environment bind at `0x00C402B0` last stored. `C +0xC3C` is
the node `+0xF8` value stored by `SetDrawEnvParameter`, see the
[environment path](weather-sky-fog-environment-path.md#from-drawenv-to-the-pixel-programs).
Which pass runs this driver, and who writes `C +0xC44`, are U.

Layout cube names in the weather layout `data/29/B0/00/0F.DAT` (`wtr_fine`),
read as strings from the file:

| Group | Names |
|---|---|
| Lane envmaps | `envmap_00`, `envmap_01`, `envmap_10`, `envmap_11`, `envmap_12`, `envmap_20`, `envmap_21`, `envmap_22` |
| Outdoor time slices | `f0f_fine_000`, `f0f_fine_050`, `f0f_fine_060`, `f0f_fine_120`, `f0f_fine_180`, `f0f_fine_190` |
| Dungeon | `f0d_dwev11_01..04`, `f0d_dwev12_01`, `f0d_dwev12_02` |
| Indoor | `f0i_dwev21_01..03`, `f0i_dwev22_03`, `f0i_dwev22_04` |
| Fixed | `env_00_de`, `env_01_de` |

(I: the three-digit suffixes of the `f0f_fine_` names read as Eorzea hours 0,
5, 6, 12, 18 and 19 scaled by 10.) The class strings `LayEnvMapClip`
(`0x010A0EDC`, RTTI `.?AVLayEnvMapClip@Clip@Scheduler@Cut@External@Default@Lay@Engine@CDev@SQEX@@`
at `0x012F3278`) and the `EnvironmentMapDrawEnvObject` layout class exist. The
clip's key pair and ratio are under
[Cube object reference](zone-lighting-source-and-time-of-day.md#cube-object-reference).

## Same machinery for actors and terrain (V unless marked)

`DrawScheduler::SetDrawEnvParameter` (`0x00C58310`, see the
[environment path](weather-sky-fog-environment-path.md#from-drawenv-to-the-pixel-programs))
takes the DrawEnv for a node from node `+0xF4`, or the scheduler default at
scheduler `+0x10` when that is null. It stores the choice at `C +0xC38`. A
character model and a terrain piece take the same path, so the cube a
character samples is the cube of whichever DrawEnv the scheduler selects for
that node. A BGChip or BGParts node holds the DrawEnv of
[its own layout name](zone-lighting-source-and-time-of-day.md#scenery-drawenv-and-light-set).

Setters on `SQEX::CDev::Engine::Fw::SceneObject::ModelObject` (vftable
`0x0109CE2C`) and `Application::Scene::RaptureModelObject` (vftable
`0x010653A4`), catalogued as `vfunc37` and `vfunc46`:

| Slot | Function | Observed stores |
|---|---|---|
| 37 | `0x008DD020` (`0x008DD510` for the Rapture class) | Argument to `this +0x288`. When the virtual at `+0x148` (it reads the pointer at `this +0xD8`, `0x006576B0`) returns nonzero, the getter is called again and the argument is stored at the second returned object's `+0xF4`. |
| 46 | `0x008DD060` (`0x008DD570`) | Argument to `this +0x290`. The Rapture wrapper tests the same getter, rereads the saved `+0x290` value, calls the getter again and stores the saved value at the returned object's `+0xF0`. |

(I: slot 37 installs the model's DrawEnv and slot 46 its light source.)
A conditional controller caller is described below. Cut-scene lighting uses
separate machinery. The executable has the RTTI names
`CutDrawEnvListener`, `CutLightEnvListener`, `RaptureCutLightEnvListener`, the
clip names `LayAmbientLightClip`, `LayRaptureAmbientLightClip`,
`LayRaptureDirectionalLightClip`, `LayRapturePointLightClip` and
`LayRaptureSpotLightClip`, and `RaptureDrawEnvNameClip`.

## Conditional character controller installation (V unless marked)

`0x007D81E0` dispatches controller `C` through primary slot `+0x70`, then
its returned actor through primary slot `+0x11C`. A null model return exits.
Original PE RTTI and table cells identify these conditional joins:

| Receiver table | RTTI identity | Slot and target | Observed result |
|---|---|---|---|
| `0x00FEE17C` | `.?AVRaptureCharacterController@Controllers@Scene@Application@@` | `+0x70`, cell `0x00FEE1EC`, target `0x007143E0` | Reads actor pointer `[C+8]`. |
| `0x00FC0D34` | `.?AVCharaActor@Chara@Actor@Scene@Application@@` | `+0x11C`, cell `0x00FC0E50`, target `0x00CB1C80` | Reads model pointer `[actor+0x0C]`. |
| `0x010653A4` | `.?AVRaptureModelObject@Scene@Application@@` | `+0x94` and `+0xB8`, cells `0x01065438` and `0x0106545C` | Selects `0x008DD510` and `0x008DD570`. |

These tables have complete-object offset zero in their RTTI locators
`0x01162408`, `0x011581C8` and `0x01176D68`. Their type descriptors are
`0x012C6320`, `0x012B7810` and `0x012DCD58`. Dispatch meanings require the
receivers to retain the stated tables and the model to expose compatible
slots. The getter at model `+0x148` reads `[model+0xD8]`. The Rapture wrappers
call it a second time when its first return is nonzero. Getter stability, object survival
and state across intervening virtual calls are not established.

The installer first sends null to model slot `+0x94` at `0x007D8211`, then
calls `0x008DCF30` on `C+0x6C0`. Its remaining pointer arguments and literal
flag gates are:

| Gate | Callsite | Model slot and argument |
|---|---|---|
| Mask `2` at byte `C+0x58` is set | `0x007D8231` | `+0xB8`, null. |
| Mask `2` is clear | `0x007D8242` | `+0xB8`, address `C+0x6A0`, before testing `[C+0x6D8]`. |
| `[C+0x6D8]` is nonnull and mask `8` is set | `0x007D8269` | `+0x94`, address `C+0x6E0`. |
| `[C+0x6D8]` is nonnull, mask `2` is set and `0x00C1F330([C+0x6D8])` returns nonzero | `0x007D82C2` | `+0xB8`, address `C+0x6A0`. |

A null current `C+0x6D8` source exits the later work at `0x007D824B`.
Thus the mask-2-clear installation does not require a nonnull source or
container. The mask-2-set path first clears the model slot and only later
installs the embedded address under both gates. The DrawEnv argument is
embedded storage at `C+0x6E0`, not the selected pointer `[C+0x6D8]`.
Helper `0x007D6180` follows that installation with `C+0xB38`, `C+0x6E0`
and source `[C+0x6DC]`. It computes the
[fade steps](#ordinary-actor-light-and-drawenv-source-v-unless-marked).

`0x007D85D0` provides a conditional source-change caller. It takes a separate
actor argument and requires that actor's `+0x11C` model return to be nonnull.
Its selection arm requires `[C+0x130]` to be nonnull or the string at `C+0x84`
to begin with a nonzero byte. It saves `[C+0x6D8]` at `C+0x6D4`, calls
`0x007D3B70` at `0x007D86AA` and `0x007D86CE`, and stores their returns at
`C+0x6D8` and `C+0x6DC`. After a nonnull selected-source result and intervening
calls, current `C+0x6D8 != C+0x6D4` at `0x007D8761` reaches the installer
call at `0x007D876B`. This does not establish immutable state across calls.

Controller table cell `0x00FEE208`, primary slot 35, selects `0x007D8AF0`.
A reached arm loads `[C+0x1494]` at `0x007D8D13`, pushes that loaded pointer
at `0x007D8D1B` and calls `0x007D85D0` with flag zero at `0x007D8D1E`.
The entry has readiness tests and early exits. This is conditional reachability,
not an unconditional scheduling claim. The argument is a stored pointer,
not the field address. Both fields have the constructor input described below.
Their equality at a later update remains conditional.

### Common actor input at construction

CharaActor primary slot 68, table cell `0x00FC0E44`, selects `0x007CD360`.
Let `P` be that method's actor receiver. It preserves `P` at `0x007CD385`.
On the arm with a nonnull auxiliary object, it requests `0x14A0` bytes at
`0x007CD3FD`. A nonnull allocation return admits the call to constructor
`0x007D49F0` at `0x007CD419`, with `P` pushed as argument 1 at `0x007CD416`.
Normal return publishes the returned controller at `P+0x18` at `0x007CD42A`.

For constructor receiver `C`, `0x007D4A1F` preserves argument `P` in EBX.
It forwards `P` to base constructor `0x00A68CB0` at `0x007D4A2A`.
The base reads argument 1 at `0x00A68CDA` and stores it at `C+8` at
`0x00A68CE1`. The derived constructor installs table `0x00FEE17C` at
`0x007D4A59`, then stores preserved `P` at `C+0x1494` at `0x007D4BC7`.
The argument remains preserved under normal ABI-conforming calls. This is
one concrete input flow to the two direct assignments, not an identity
inferred from matching types or offsets.

The base store precedes intervening direct and indirect calls. The derived
constructor writes `C` to global `0x0134DFB0` at `0x007D4B7C`. It also calls
the object loaded from global `0x0136578C` through primary `+0x50` at
`0x007D4BC1`, with `C+0x50` pushed at `0x007D4B85`, before the later actor
store. These observations do not exclude visibility, reentry or mutation
during construction. The indirect call's semantic role remains U.

INFERENCE: if construction completes, the same controller and actor survive,
and no intervening or later mutation changes the two stored fields or receiver
identities, the installer getter and query argument can both supply `P`.
Alias writes, callbacks, replacement, partial construction and lifetime remain
conditions. This is not an exhaustive writer search or an observation of
field equality at an arbitrary update.

Work-set readiness, lifetime and the selected cube remain U. This static call
chain does not establish a live ordinary character session or a rendered
lighting result.

## Ordinary actor light and DrawEnv source (V unless marked)

The controller update `0x007D8AF0` probes the ground under its own actor. The
rays and the second cast are on the
[ground material page](footstep-detector-and-ground-material.md#ground-material).
Each cast that hits stores the DrawEnv named by the hit triangle at `C+0x130`,
or null when the triangle names none. A missed cast leaves `C+0x130`
unchanged (`0x007D8929..0x007D898E`).

The probe is wanted when the actor position or heading differs from the saved
one, or when the collision record of the last hit no longer resolves
(`0x007D8B51..0x007D8C28`). With an unchanged actor and a -1 at `C+0x94` or
`C+0x98` it is not. The position and heading are saved after a probe only when
byte `C+0xA2` is nonzero, bit 2 of `C+0x58` is set and `C+0x60` equals `C+0x94`
(`0x007D8C76..0x007D8CB1`). A countdown in bits 8 to 14 of the word at `C+0x20`
admits one of every 4 wanted probes, or every one when actor `+0xE0` is
`0x7FFFFFFF`. Updates past the entry gates without a probe still call
`0x007D85D0` (`0x007D8D1E`), so the held values keep following the source.

`0x007D85D0` looks up the name of the probed DrawEnv, or the override name at
`C+0x84` when it is not empty, in the blended set of the weather manager. Bit 0
of `C+0x58` selects the copies, as indices of `0x007D3B70`
(`0x007D3BED..0x007D3C0F`) and fields of the
[DrawEnv tree node](weather-fog-parameters.md#character-and-vfx-fog-copies):

| Bit 0 | `C+0x6D8` | `C+0x6DC` | Copies |
|---|---|---|---|
| clear | index 4, `+0x74` | index 1, `+0x68` | character |
| set | index 3, `+0x70` | index 0, `+0x64` | plain |

When the name or the weather manager is missing, the probed DrawEnv itself is
the source. It is null when only an override name is held. With no probed
DrawEnv and no override name, a controller that already took a source keeps its
held values without following (`0x007D8614..0x007D865D`).

The constructor clears bits 0 and 2 of `C+0x58` and sets bits 1 and 3
(`0x007D4A4F..0x007D4A56`). In that state, once a source is held, the installer
gives the model its embedded light container and DrawEnv, both filled from the
character copies. The light part of those copies is on the
[light curve page](weather-light-curve-container-shape.md#character-and-effect-light-copies-v).

### Which actors take the plain copies

BG object models (`chara/bgobj`) take the plain copies. `pc`, `mon` and `wep`
models take the character copies. The choice is byte `+0x17` of the `cibb`
record of the actor's own base model, counted on
[Cibb bytes](../actor/equipment-part-hiding.md#cibb-bytes-0x15-to-0x17).

STATIC. Actor setup `0x00664890` rebuilds the `cibb` reader at actor `+0x2B10`
(`0x006648B0`). With a reader it calls actor slot `+0x1EC` with 0, and then with
1 when the byte is nonzero (`0x00664B77..0x00664BC6`). That slot, `0x007CD650`,
writes bit 0 of `C+0x58` and does nothing without a controller. Without a reader
the new controller keeps bit 0 clear. The one bit selects both the light source
and the DrawEnv and fog source (`0x007D868E..0x007D86E4`).

MEASURED. `bgobj` model `b001` has no `cibb` record, so its actor stays on the
character copies.

STATIC. A `bgobj` appearance is
[category 3](../actor/appearance-path-decoder.md) of a CharaVisual owned by a
CharaActor. Mode 3 of that visual casts its owner to CharaActor and calls setup
with no category test on the call (`0x006BE4B4..0x006BE4D6`). The map class
BgObjActor (vtable `0x00FBA6DC`) is a separate case. Its slot `+0x130` returns
null, so it has no controller for slot `+0x1EC` to write.

STATIC. Each setup destroys the old controller and builds a new one through slot
`+0x110` (`0x00664981`, `0x007CD387..0x007CD42A`). When an applied appearance
bank finishes loading, setup runs again and decides bit 0 from the new base
model. Bits 1 and 3 start set again.

Setup also clears a flag on plain copy actors that would let a
[shade test](../actor/character-shade-test.md) dim a light on them.

### Source change fade

- On a changed `C+0x6D8` pointer `0x007D85D0` runs the installer and sets the
  fraction at `C+0x1490` to 0, or to 1 when there was no earlier source or an
  override name is set (`0x007D8758..0x007D878B`). The test compares pointers, not the
  outdoor or indoor class of the lane.
- Per-frame steps are (target - held value) / 60.0 (`0x00FC0B74`). The fog and
  wind target is `C+0x6DC` through `0x007D6180`, and the light targets are the
  lights of the `C+0x6D8` light set through `0x007D6A50`
  (`0x007D8294..0x007D830B`). A change during a fade starts from the values held
  at that moment.
- The frame count of an update is ticks * 30 / 300000
  (`0x007D85E2..0x007D8602`), and the fraction grows by 0.0166667 per frame
  (`0x00FEE2B8`), so a fade takes 60 frames, or 2 seconds. `0x007D6F60` steps
  light colour, intensity, position and direction linearly and apart
  (`0x007D3C80`). Cube pointers are copied, not blended.
- The steps keep the target sampled at the start of the fade. When the fraction
  would pass 1 it becomes 1 (`0x007D87A8..0x007D87C7`), and from that update on
  the controller copies the `C+0x6D8` source, which follows time of day and
  weather.

`0x007D8340` reinstalls the same source and sets the fraction to 0, so a fade
can restart with no lane change. `0x007E6C00` calls it for every actor that has
a controller. WeatherManager OnDraw (`0x007E6DB0`) is one of its callers and
reaches it when the bytes `+0x1A5` and `+0x1A6` are set and `0x007E2020` passes.
OnUpdate sets `+0x1A6` when it builds a new blend set, and `0x007E0D20` sets it
for several other callers.

`0x007D8360` clears the sources, the probed DrawEnv and the held and override
names, sends null to the model's DrawEnv slot, and to its light slot when bit 1
is set, and invalidates the saved position. The next source then applies at
once. `0x00629FF0` calls it for the actors and is reached from the map change
routine `0x0062D1C0`.

### Cut overrides

`RaptureDrawEnvNameClip` (`0x00829E30`) writes or clears the override name at
`C+0x84` through `0x0065F090`. `RaptureBgLightTargetClip` (`0x00818770`)
switches bits 1 and 3 of `C+0x58` for two groups of CharaActors:

| Group | Members | Bit 1 value | Setter |
|---|---|---|---|
| Character | Visual category not 3, or bit 1 of actor `+0x2B74` set | cut manager `+0x4C4` | `0x00614490` |
| BG object | Category 3 with that bit clear | cut manager `+0x4C5` | `0x0061B3D0` |

[RaptureLightActorClip](cut-scheduler-light-shadow-clips.md#rapturelightactorclip)
moves one actor between the groups. For value 0 the BG object setter also
installs an empty LightSet on all map scenery, layout effects and sky models and
leaves their DrawEnv in place, and for value 1 it restores them. The
[cut weather light override](cut-weather-light-override.md) page covers the
scenery result, the restore and the cuts that use it. Neither setter writes bit
0, so a plain copy actor stays plain in a cut.

While bit 1 is clear the installer empties the controller's light container and
still gives it to the model (`0x007D8213..0x007D8242`). The light copy
`0x007D84B0` and the point light pick `0x007D5750` return early (`0x007D84E4`,
`0x007D5789`). The container then holds no weather main, sub or ambient light
and no zone point light. Bit 3 gates the DrawEnv and fog instead.

The flag dword of `RaptureBgLightTargetClip` is at record `+0x14`
(`0x008187B9..0x00818883`):

| Bit | Meaning |
|---|---|
| 0 | Apply to the character group |
| 1 | Light value (bit 1 of `C+0x58`) of the character group |
| 2 | Apply to the BG object group |
| 3 | Light value of the BG object group |
| 4 | A character light value of 0 also clears bit 3 of `C+0x58` |
| 5 | A BG object light value of 0 also clears bit 3 of `C+0x58` |

Otherwise bit 3 of `C+0x58` is set for an applied group. Bits 4 and 5 are read
when key entry byte `+4` is 1. With key byte 0 both count as set.

MEASURED over the 77 installed records, in 37 files. The key byte is 0 in the
`0x07` and `0x0F` records and 1 in the others:

| Flags | Records | Effect |
|---|---:|---|
| `0x3D` | 36 | Characters lose weather light and DrawEnv, BG objects keep both |
| `0x35` | 19 | Both groups lose both |
| `0x2D` | 10 | Characters lose weather light and keep DrawEnv, BG objects keep both |
| `0x3F` | 5 | Both groups keep both |
| `0x07`, `0x0F`, `0x1D`, `0x21`, `0x25`, `0x2F`, `0x39` | 1 each | By the bit table |

The cut manager teardown `0x0061C790` sets bit 1 again for both groups on its
normal arm (`0x0061C7CA..0x0061C7D7`), which a skip also takes, and does not
call the setters of bit 3. It then
[removes the cut's actors](cut-weather-light-override.md#end-and-skip).
`0x0061C4B0` also writes bit 1 as 1 for both groups.
A controller rebuilt during a cut starts with bits 1 and 3 set. No code that
applies the cut values to it again was found.

INFERRED: in ordinary play an actor whose `cibb` byte `+0x17` is 0 or missing is
lit by the character copies of the main, sub and ambient lights of the weather
lane under its own position, blended between weathers, plus up to two nearby
[zone point lights](zone-lighting-source-and-time-of-day.md#actors-0x007d5750-v).
During a fade it holds a step between its earlier values and that source. This
assumes a hit is held, the name exists in the blended set, and the constructor
flags and empty override name are unchanged.

No tone or exposure input that belongs to characters alone was found. The tail
constants come from the draw context, see
[Pixel driver constants](screen-env-glare-latitude.md#pixel-driver-constants-v),
and [Character diffuse at noon](screen-env-glare-latitude.md#character-diffuse-at-noon)
gives a worked case of the character copies.

## Per-node light list and ambient seed (V)

`0x00C628F0` builds a node's light block. Its argument is the node. The first
dword of its `this` object is the fallback DrawEnv when node `+0xF4` is null.
The routine does nothing when node byte `+0x2A8` has bit 0 set, which the
routine sets after the sources below, and it seeds only when node dword
`+0xA0` has bit `0x400`. The sources below run only when node byte `+0x2A8`
has bit 1. The block base is node `+0x134`.

Seed:

- `0x00C69C90` zeroes block `+0x130..+0x147` (node `+0x264..+0x27B`), sets the
  bytes at node `+0x284`, `+0x285`, `+0x286` to 0 and node `+0x287` to 1.
- `0x00C628F0` then stores (0, 0, 0, w) at node `+0x134..+0x143`, with w
  loaded from the float at `0x00F54F70` (bytes `0000803F`, 1.0).

So the 16 bytes at node `+0x134` start as (0, 0, 0, 1.0). The draw context
receives the block address in `SetDrawEnvParameter`'s caller region: the
instruction at `0x00C5870A` stores node `+0x134` into `C +0x308`. That
resolves the 16 byte base of the block the pixel driver reads, see the
[draw-time light list](zone-lighting-source-and-time-of-day.md#draw-time-light-list-and-rules).

Fill, through `0x00C69D20(light, flag)` (called at `0x00C62A35`, `0x00C62BB4`,
`0x00C62CF4`, its only direct callers):

| Light type (`+0xDC`) | Observed operation |
|---|---|
| 4 (ambient) | Block 16 bytes `+=` (`+0xC0 +0xC4 +0xC8 +0xCC`) times the intensity at `+0xD0`, on all four lanes, as one packed add. Nothing is appended. |
| other | Appended when the count byte (block `+0x150`, node `+0x284`) is below 8 and the category counter is below 4. The category counter is block `+0x152` (node `+0x286`) when `flag == 1`, else block `+0x151` (node `+0x285`). The slot is at block `+0x10 + n * 0x24` with the light pointer at slot `+0x20`, and the flag is stored at block `+0x148 + n`. |

Since the add is packed, lane w of the block becomes 1.0 plus the light's
`+0xCC` times its intensity for each ambient light summed. The pixel shader
reads only the xyz lanes of `ambientLightColor` (I).

Sources, in order of the routine:

1. A container of light nodes: node `+0xF0`, else the pointer at DrawEnv
   `+0x328` (`0x00C1F330`) of the DrawEnv selected as node `+0xF4` or the
   scheduler default. Each member must pass the magic `0x4C544E44` at light
   `+0xFC`, an enable byte at `+0xF8` and a nonzero type. Skipped entirely
   when the dword at `0x01374E74` is nonzero. Members call `0x00C69D20` with
   flag 0. A dword at node `+0x26C` is incremented for each one that is not
   type 4 (its use is U).
2. `LightEnv::GetLightList` (`0x00C31E30`, magic `0x4C544556` at `+4`) on the
   object at node `+0x290`.
3. `GetLightList` on the LightEnv embedded at DrawEnv `+0x1A0` (`0x00C1F350`)
   of the DrawEnv selected as above (I for that selection). Installed layouts
   put no light there, see
   [DrawEnv node references](zone-lighting-source-and-time-of-day.md#drawenv-node-references).

Ambient lights of 2 and 3 take a second route. `GetLightList` sums their colour
times intensity into an accumulator (`0x00C3209B..0x00C3215A`), and `0x00C69CD0`,
a jump to the four-lane add `0x0061CE60`, adds it to the block (`0x00C62B77`,
`0x00C62CBA`). Neither route scales the ambient.

For 2 and 3 the routine computes a pair of 16 byte vectors with `0x0062E180`
(`this` node `+0x70`, input node `+0x30`) and passes it as argument 2. It also
passes the block address plus `0x130` and two remaining-capacity values
computed as 4 minus node `+0x285` and 4 minus node `+0x286`. `GetLightList`
forms a centre and a radius from the vector pair (half the sum, and half the
length of the four-lane difference, with the 0.5 at `0x00F62F60`). (I: it
picks lights near that sphere.) The ranking and the per-light skips are in the
zone lighting page. Each returned light is applied through `0x00C69D20` with a
flag taken from a returned bit mask (I for the mask).

The pixel driver Apply (`0x00C22DD0`) then reads `C +0x308`: the count at block
`+0x150`, the slot pointers from block `+0x30` at stride `0x24`, the enable
bytes at block `+0x148 + i`, and the first 16 bytes (copied at
`0x00C236D4`). I: pass 2 of the
[draw-time rules](zone-lighting-source-and-time-of-day.md#draw-time-light-list-and-rules)
never meets a type 4 slot for a block built here, because `0x00C69D20` adds type
4 lights into the 16 bytes and stores no slot for them.

INFERRED: character draws take this ambient sum at 1.0, in ordinary play and in
a cut. The `/N` and `0.5` step of that page needs a type 4 light in the model's
own LightSet list, which is
[empty in every installed model](model-lightset-source.md#installed-census).

## Unknowns

- Which cube the zone DrawEnv supplies when no weather lane matches, and
  which element is `CubeMapBaseObject` index 0 for a given layout.
- Which scheduler default DrawEnv a character draw takes while its model slot
  is null.
- Whether the point lights picked for an actor use their character copy.
- Which light a cut actor shows while bit 1 of `C+0x58` is clear. It depends on
  the cut light environment.
- Whether any cut reloads a model while its lights are switched off.
- The virtual callers of CharaActor slot `+0x210`, which also runs setup
  (`0x00666573`), beyond `0x0060F1CA` and `0x0061B369`.
- Whether a character in a weather lane is ever given exactly one point light of
  priority below 200. If so, sub comes before main in the
  [light order](zone-lighting-source-and-time-of-day.md#draw-time-light-list-and-rules).
  Otherwise main comes first (INFERRED).
- What ambient the fallback DrawEnv adds. When the node's DrawEnv differs from
  it, the call at `0x00C62CAA` reads the light environments of both.
- The callback at `0x01374E78`, called with the node at `0x00C62ADB`. No writer
  was found.
- Which render pass runs `DrawEnvCubeBlendShaderDriver`, and the writer of
  `C +0xC44`.
- The pass choice between `_000` and `_001` and which bit value selects
  `_000`. The decoded math of `_001` is in
  [Character lighting model](chara-lighting-model.md#the-two-passes).
- The identity of the default object bound for an empty slot, state block
  bytes `+3` and `+4`, and the setting behind `0x01329888`.
- Cube pixel values. No cube texel was read.

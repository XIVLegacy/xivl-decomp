# Post effect chain, filter enables and target effects

How the 1.23b client builds its post filters, the order they run in, what
switches each one on, and how the target outline is drawn.

## Artifact and method

Input: `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Observations come from a Capstone x86-32
decode of the cited ranges, RTTI vtable names, and scans of the first section
for relative calls, jumps and absolute references. Shader facts come from
`tools/d3d9_shader_decode.py` and the constant table inside each program.

All results are static. No client run, capture or installed data file was used.
Tiers: V = read from instructions or data, I = inferred, U = unknown. A
statement that a function has no caller means that no relative call, relative
jump or absolute dword reference was found, except where a reference is named.
An indirect call through a computed address is not excluded.

Names used here:

- P is the parameter block of
  [ScreenEnv Glare clip](screen-env-glare-latitude.md), which also owns the
  Glare passes and the chain bytes.
- C is the draw context at renderer `+0x30`.
- The chain is the object at post-effect `+0x08`, built by `0x00C4BF70`. The
  post-effect object is in global `0x01365554`.

## Frame phase and order

The [frame task phase table](../script/frame-task-phase-table.md) owns the
phases. The chain runs in the `DRAW_POST_EFFECT` task through `0x00A57D70`. The
cross fade runs later, in the `DRAW_COMPOSITE` function `0x00A52C50`, and the
plane fade after that.

The chain draw `0x00C4D070` tests its bytes in this order (V):

| Order | Filter | Chain member | Byte | Test |
|---|---|---|---|---|
| 1 | `DepthShadowFilter` | `+0x28` | `+0x35` | `0x00C4D26C` |
| 2 | ambient occlusion | `+0x08` | `+0x2E` | see the Glare page |
| 3 | `GlareFilter` | `+0x00` | `+0x2D` | see the Glare page |
| 4 | volumetric light | `+0x10` | `+0x2C` | `0x00C4D62F` |
| 5 | `VolumetricCloudFilter` | `+0x24` | `+0x34` | `0x00C4D694` |
| 6 | depth of field | `+0x04` | `+0x2F` | `0x00C4D714` |
| 7 | colour correction | `+0x14` | `+0x30` | `0x00C4D785` |
| 8 | `LUTColorCorrectionFilter` | `+0x18` | `+0x31` | `0x00C4D7D9` |
| 9 | `PlaneFilter` | `+0x1C` | `+0x33` | `0x00C4D832` |
| 10 | `ScreenBlurFilter` | `+0x20` | `+0x32` | `0x00C4D8C4` |

The constructor builds these ten members without a condition. Those the Glare
page leaves open are:

| Member | Class | Constructor | Vtable | Draw slot 2 |
|---|---|---|---|---|
| `+0x18` | `LUTColorCorrectionFilter` | `0x00C80ED0` | `0x01101EBC` | `0x00C81090` |
| `+0x1C` | `PlaneFilter` | `0x00C80360` | `0x01101A18` | `0x00C80A10` |
| `+0x20` | `ScreenBlurFilter` | `0x00C7FAC0` | `0x010FCA34` | `0x00C7FBD0` |
| `+0x24` | `VolumetricCloudFilter` | `0x00C7EDC0` | `0x010FC808` | `0x00C7F0F0` |
| `+0x28` | `DepthShadowFilter` | `0x00C7D460` | `0x010FBE58` | `0x00C7D780` |

`CellEdgeFilter` has a member at `+0x0C`. The constructor leaves it null, and
the draw function above does not run it.

### Source and destination

The chain alternates two full-size targets (V). The current source starts as
the scene target passed in, and the working target starts as chain `+0x70`.
When a filter's slot 2 returns nonzero, the two are swapped, as at
`0x00C4D61D..0x00C4D62D` for Glare. `PlaneFilter` updates the current source
only (`0x00C4D8BC..0x00C4D8C0`). `ScreenBlurFilter` runs last and does not
swap (`0x00C4D8CA..0x00C4D8F2`).

The function returns the current source (`0x00C4D900`). The post-effect draw
then copies it onto the scene target through `0x0041B9D0`
(`0x00A5800F..0x00A58068`). For Glare, `G+0x48` is therefore the current scene
and `G+0x4C` the destination (`0x00C4D5E1..0x00C4D5EB`).

The gate at `0x00A57F21..0x00A57F6B` decides whether the chain runs. Bytes
`+0x34` and `+0x35` do not open it, so cloud and depth shadow cannot run the
chain alone (V). Besides the other enable bytes, the gate also opens for a
non-null chain `CellEdgeFilter` (`0x00C4C490`) and for a true result of
`0x00BBAE70`.

## The two layers

The game side has a second set of filter objects.
`PostEffectController` (vtable `0x00FB7DC8`, constructor `0x00621090`) sits at
`GameManagerActor+0x160`. Handler `0x00613B10` writes a numbered record into
one filter and marks it dirty. Update `0x006125E0` pushes dirty filters to the
engine.

| Record | Controller offset | Filter | Destination |
|---|---|---|---|
| 0 | `+0x04` | `PlaneFade` | [Plane fade record](plane-fade-scene-record.md) |
| 1 | `+0x20` | `CrossFade` | `0x00A5AC20` on global `0x01365564` |
| 2 | `+0x30` | `GlareFilter` | P `+0x120`, mask 2 |
| 3 | `+0x54` | `GammaCallibration` | float at `u32(0x013654FC)+0x44` |
| 4 | `+0x60` | `SsaoFilter` | engine filter, directly |
| 5, 6, 7 | `+0x7C`, `+0x88`, `+0x94` | `TargetEffectFilter`, `2`, `3` | context byte C`+0x779` |
| 8 | `+0xA0` | `DofFilter` | P `+0x13C`, mask 4 |
| 9 | `+0xD0` | `VolLightFilter` | P `+0x5B0`, mask `0x80` |
| 10 | `+0x150` | `ColorCorrectionFilter` | P `+0x160`, mask 8 |
| 11 | `+0x1C0` | `LUTColorCorrectionFilter` | P `+0x1C0`, mask `0x10` |
| 12 | `+0x500` | `BlurFilter` | P `+0x4F0`, mask `0x20` |
| 13 | `+0x550` | `LatitudeFilter` | P `+0x00`, mask 1 |
| 14 | `+0x564` | `FogFilter` | P `+0x630`, mask `0x200` |
| 15 | `+0x710` | `ShadowFilter` | P `+0x530`, mask `0x40` |

The gamma row is the store at `0x00612735..0x0061273E`. It writes the field
that [Present blit gamma and dither](present-gamma-blit.md) reads as the
exponent.

The P rows write an override block, not the weather block. The update takes the
controller at `+0x470` of the object it reaches from the actor, writes the
block at controller `+0x28`, and sets the mask bit in controller `+0x2C`. The
Glare case is `0x006126AE..0x006126F9`. A disabled filter clears the bit
(`0x006126FB..0x00612705`). The constructor `0x007DA6D0` stored at `+0x470` by
`0x0061B91E..0x0061B92F` installs the `RaptureScreenEnvController` vtable
`0x00FEED84` (V). That both sites use the same object is I.

`0x007DD560` applies the weather block with the inverse of that mask, then the
override block with the mask. An override therefore replaces weather one mask
section at a time (V).

## What enables each filter

`0x00A5AF60(P, mask)` copies enable bytes from P into the chain (V).

| Mask | Chain byte | Filter | Sources found |
|---|---|---|---|
| 2 | `+0x2D` | Glare | weather, cut, record 2 |
| 4 | `+0x2F` | depth of field | weather, cut, record 8, configuration switch |
| 8 | `+0x30` | colour correction | weather, cut, record 10, untraced writers |
| `0x10` | `+0x31` | LUT colour correction | weather, cut, record 11 |
| `0x20` | `+0x32` | screen blur | weather, cut, record 12 |
| `0x80` | `+0x2C` | volumetric light | weather, cut, record 9 |
| `0x100` | `+0x33` | plane | weather, cut |
| none | `+0x2E` | ambient occlusion | record 4, configuration switch |

- Weather: `0x00A73BE0` fills P from the ScreenEnv object. Each section has a
  present slot and an enable slot. The volumetric light section also tests
  mask `0x02` of the record byte at `+0x0C` (`0x00A7411D`).
- Cut: `RaptureCutPostEffectListener` (vtable `0x00FBE974`) has one slot per
  section. They are Latitude 9 `0x0063EB90`, Glare 11 `0x0063EBE0`, depth of field 13 `0x0063EC70`,
  colour correction 15 `0x0063ED00`, blur 17 `0x0063EDB0`, volumetric light 21
  `0x0063EE90`, LUT 23 `0x0063EF00`, Fog 25 `0x0063EF70` and plane 28
  `0x0063F000`. The clips that call them are on
  [Cut Plugins render clips](cut-plugins-render-clips.md#listener-sections).
- The untraced writers of `+0x30` are `0x00D67403`, `0x00D67842` and
  `0x00D679B0`.

### Configuration switch

`RaptureWorld` holds two bytes that gate ambient occlusion and depth of field
(V). Its initialization reads system configuration group 9 through
`0x00443E40`.

| Key | Byte | Store | Stored setting |
|---|---|---|---|
| 0 | `+0xB8` | `0x0060CBE4` | `C+0x30`, ambient occlusion |
| 1 | `+0xB9` | `0x0060CBFF` | `C+0x34`, depth of field |

In this table C is the saved configuration record. The copy into group 9 is in
[System configuration consumers](../input/system-configuration-consumers.md)
and the captions are in
[Config utility settings](../input/config-utility-settings.md).

`0x0060B490` is the on switch and `0x0060B390` the off switch. Each part acts
only when its byte is nonzero.

| Part | On | Off |
|---|---|---|
| Ambient occlusion | enable 1, type 0, floats 1, 1, 10, 1 | enable 0 |
| Depth of field | writes override P `+0x13C`, enable 1 | same block, enable 0 |

Both depth of field paths leave mask bit 4 set, so the override also holds
weather depth of field off after the off switch (`0x0060B47A`, V for the bit, I
for the effect).

| Switch | Call site | Context |
|---|---|---|
| on | `0x004EA170` | not identified |
| off | `0x00611C9D` | cut begin `0x00611C30` |
| on | `0x00611F10` | cut end `0x00611D60` |
| off | `0x006197CB` | camera state `+0x434` equal to 8 or 9 |
| on | `0x00619731` | other camera states except 10 |

The cut functions are identified by
[Cut begin viewport and clock](cut-begin-viewport-and-clock.md). With the
setting on, ambient occlusion is switched off for a cut and on again after it.

### Script senders

The `GameManagerElement` functions that send records 1 to 15 have no caller,
directly or through their wrappers `0x00562930`, `0x005629F0`, `0x00562A70`,
`0x00562AA0` and `0x00562AF0` (V within the scan limit). Examples are record 4
`0x00560800`, records 5 to 7 `0x00560850`, `0x00560870` and `0x00560890`, and
record 8 `0x005608B0`. The value `0x00560800` also stands at `0x0111396C` and
`0x01113D6C`, among neighbouring dwords such as `0x002A0800` and `0x00760800`
that have the same low half. That these are table values and not code pointers
is I. Only the record 0 sender `0x005606B0` has callers. No
script native that drives records 1 to 15 was found.

## Target effects

The three game filters select no separate drawing (V). When any is dirty,
`0x006127C3..0x0061281F` passes 1 to `0x00A596A0` only when all three filter
bytes are nonzero, and 0 otherwise. The value reaches context byte C`+0x779`
through `0x00C47A20`.

### Objects and targets

`TargetEffect` (constructor `0x00A597C0`, global `0x0136555C`) creates three
square targets in `0x00A59560`. The side is N, N/2 and N/2, where N is
`u32(u32(0x01323914)+0x38)`. `0x00C23F80` stores them in context slots
C`+0x764`, `+0x768` and `+0x76C`.

The renderer constructor builds a `TargetEffectCollector` at renderer
`+0x5D060` with 1,024 `TargetEffectCaster` entries (`0x00C62400`). It gives
every entry the `GaussFilter` at renderer `+0x95084` and the `CellEdgeFilter`
at renderer `+0x95088` (`0x00C28422..0x00C28439`).

### Marking

An object is marked by bit `0x2000` of drawable `+0xA0`. When C`+0x779` is set,
`0x00C27B50` queries drawables with mask `0x2001` and adds each one to the
collector (V). [Projection shadow map](projection-shadow-map.md) owns the flag
word and its setter `0x00C2E270`. That setter is reached through actor virtual
slot `+0x1F8` (`0x007CDBF0`), and three routes call it.

| Site | Action |
|---|---|
| `0x0065FD4E` | sets the mark, or clears it when `0x006B71B0` returns true |
| `0x008424F5`, `0x0084365E` | clear the mark |
| `0x008484B7` | copies the mark, colour and width of another actor |

`0x0065FCB0` holds the first site and also sets colour and width. The caller
`0x00842450` compares actor `+0xDC` with two globals, when bit `0x40` of its
own byte `+0x24` is set:

| Global | Argument | Colour (r, g, b, a) | Width |
|---|---:|---|---:|
| `0x012D0E34` | 1 | 1.0, 0.8, 0.2, 0.75 | 2.0 |
| `0x012D0E3C` | 0 | 0.2, 0.2, 0.0, 0.75 | 2.0 |

An actor that does not match the first global has its mark cleared at
`0x008424F3..0x008424FD` before the second test, and a match there sets it
again. The first global wins when both match. `0x00843654` also calls
`0x0065FCB0` with argument 1, and the clear at `0x0084365E` follows at once.
`TargetActor` record 0 writes `0x012D0E34` from its field `+0x130`, or from
`+0x12C` when `+0x130` is `0xC0000000` (`0x006131E6..0x0061322C`). `0x012D0E3C`
is the hover identity in [Target cycle and
pick](../net/target-cycle-and-pick.md). That `0x012D0E34` is the selected
target is I.

The colours are built on the stack at `0x0065FCC4..0x0065FD30`. The widths are
two equal floats at `0x00FC1030`. `RaptureModelObject` stores the colour at
drawable `+0x320` (`0x008DE0D0`) and the width at `+0x330` (`0x008DE160`). The
drawable constructor starts both at 1.0 (`0x00C3C050..0x00C3C057`). The mesh
draw copies them to C`+0x1E4` and C`+0x1F4`, for example at
`0x00C5878F..0x00C5880A`.

### Drawing

`TargetEffectCasterDrawTag::Draw` (`0x00C92880`) does this for each marked
object (V):

1. It clears the N target and draws the object into it.
2. It runs the cell edge filter with that target as source. Colour channels are
   scaled by 255 and stored as integers, and width comes from C`+0x1F4`
   (`0x00C92B79..0x00C92C51`).
3. It copies the filter's own target into the first N/2 target, and that into
   the second (`0x00C92CB8..0x00C92D83`).
4. It restores the previous target and draws the second N/2 target over the
   scene with blending on (`0x00C92E5D..0x00C93032`).

The result is an outline of the object's silhouette in one flat colour (I). A
second path at `0x00C92A15..0x00C92A8F` would use the Gauss filter, but only
when the entry has no cell edge filter. The renderer constructor always assigns
one.

### State without a sender

The context constructor clears C`+0x779` (`0x00C48F18`). The setter has two
call sites. One passes 0 (`0x006124D7..0x006124DF`). The other is the update
above, which needs records 5, 6 and 7. No live sender for those records was
found, so the pass is off on every path traced here. The marking code still
runs its flag, colour and width writes.

## Filter details

### Depth of field

`0x00C4DA10` receives the destination, the scene, the 1/2-size target at chain
`+0x3C` and the two 1/4-size targets at chain `+0x40` and `+0x44`. The depth
texture arrives separately, through `0x00C4DA00` into filter `+0x18`.
`0x00C4E160` draws three passes and `0x00C4E620` the composite. Neither reads
the 1/2-size target (V).

| Pass | Target | Vertex, pixel program | Pixel inputs |
|---|---|---|---|
| Downsample | 1/4 A | `0x010F3180`, `0x010F32A0` | scene, depth, `invSrcTextureSize`, `ScaleBias`, `NearLimit` |
| Blur | 1/4 B | `0x010F3180`, `0x010F3620` | 1/4 A, `invSrcTextureSize` |
| Blur | 1/4 A | `0x010F3180`, `0x010F3620` | 1/4 B, `invSrcTextureSize` |
| Composite | destination | `0x010F3A40`, `0x010F3B60` | scene, 1/4 A, depth, `invSrcTextureSize`, `ScaleBias`, `FarLimit` |

The first pass stores near blur in alpha. The composite takes the larger of
that alpha and a far term from depth.

| P offset | Filter field | Use in `0x00C4E8E0` |
|---|---|---|
| `+0x140` | `+0x20` | focus distance F |
| `+0x144` | `+0x24`, clamped to 0 or more | near sharp edge is F minus this |
| `+0x148` | `+0x28`, clamped to 0 or more | far sharp edge is F plus this |
| `+0x14C` | `+0x2C` | near ramp length |
| `+0x150` | `+0x30` | far ramp length |
| `+0x154` | `+0x44` | near limit, read at `0x00C4E3C5` |
| `+0x158` | `+0x48` | far limit, read at `0x00C4E8BE` |

Both ramp lengths have a floor of 0.01. The configuration switch writes 11, 10,
40, 4, 128, 1 and 0.5 to these fields when on.

### Volumetric light

`0x00C83310` works on the scene, the destination, the same two 1/4-size targets
and depth. The chain stores the first four in the filter at
`0x00C4D635..0x00C4D651` (V).

| Pass | Vertex, pixel program | Pixel inputs |
|---|---|---|
| Source, into a 1/4 target | `0x01102398`, `0x01102468` | depth, `SunColorCenter`, `SunColorEdge`, `Aspect`, `Param`, `ScreenLightPos` |
| Radial blur, repeated | `0x011026C8`, `0x01102798` | `ColorSampler`, `Param`, `ScreenLightPos` |
| Five-tap blur, when byte `+0x114` is set | `0x01102998`, `0x01102A68` | `srcSampler`, `blendFactor`, `Param`, `ScreenLightPos` |
| Composite, into the destination | `0x01102D08`, `0x01102F08` | scene, 1/4 result, `Alpha` |

The constructor sets byte `+0x114` to 1 at `0x00C83003`. Its setter
`0x00C4C9A0` has no caller, so the five-tap blur is on by default.
The repeat count is field `+0x108`. The constructor sets it to 5
(`0x00C82FEF`), and the draw tests it at `0x00C83F50` and `0x00C8401A`.
The draw returns 0 before any pass when its view factor is not above 0
(`0x00C83874..0x00C83DBE`). The chain then keeps its source.

| P offset | Filter field |
|---|---|
| `+0x5B4`, `+0x5B8`, `+0x5BC` | `+0xB0`, `+0xB4`, `+0xB8` |
| `+0x5C0`, `+0x5C4`, `+0x5C8` | `+0xBC`, `+0xC0`, `+0xC4` |
| `+0x5CC`, `+0x5D0`, `+0x5D4` | `+0xEC`, `+0xF0`, `+0xF4` |
| `+0x5E0`, `+0x5F0`, `+0x600`, four floats each | `+0xCC`, `+0xDC`, `+0xF8` |
| `+0x610`, integer | `+0x108`, repeat count |
| `+0x614`, dword | `+0x110` |
| `+0x618` | `+0x10C`, read by the composite at `0x00C8424B` |

The setter calls are at `0x00A5B523..0x00A5B670`. Filter `+0xCC` is
`SunColorCenter` and `+0xDC` is `SunColorEdge` (`0x00C83E17..0x00C83E3F`).
Fields without a stated use have no name proven here.

### Cell edge

The filter (constructor `0x00C63640`) owns its output, a target of back buffer
size. `0x00C63780` draws into it from the source at `+0x08` with programs
`0x010F73C8` and `0x010F7508` (V).

- `edgeColor` is the four integers at `+0x20` divided by 255. The constructor
  default is 0, 0, 0, 192.
- `uvShift` is `(width / W, 0, 0, width / H)` with the width at `+0x30`,
  default 1.0.
- The pixel program compares source alpha at the pixel with alpha one shift
  right and one shift down. Any difference outputs the `edgeColor` channels.
  Output alpha is the `edgeColor` alpha only when the sum of the output red,
  green and blue is above 0, and 0 otherwise. The black default colour
  therefore gives alpha 0.

The live instance is the renderer's, used by the target effects. The chain
instance is covered under
[Compiled but not enabled](#compiled-but-not-enabled).

### Cross fade

`CrossFade` (constructor `0x00A5A930`, global `0x01365564`) is not a chain
member. It keeps an earlier screen image and lays it over the frame (I).

- Record 1 gives a frame count and an end alpha. The count is scaled to ticks
  of 1/300,000 second at 30 frames per second (`0x00613BBC..0x00613BF4`).
- `0x00A5AAD0` starts alpha at 1.0 when the duration is above 0. Otherwise it
  sets the end alpha at once.
- `0x00A5A690` interpolates linearly. At alpha 0 it releases the screen slot
  through `0x00A56060`.
- `0x00A5AAD0` takes one of two screen slots from `0x00A55EF0`.
- `0x00A5A460` draws the slot's texture as a screen quad through `0x00425CD0`,
  called at `0x00A5317A` inside `0x00A52C50`. It skips the quad at alpha 0.
- Alpha is written to all four channels of the device blend factor, render
  state 193 (`0x00A5A5B7..0x00A5A5ED`, `0x0041CFD0`). There is no private pixel
  program or alpha constant in this function.
- Blending is off when alpha is 1.0 or more, when byte `+0x39` is zero, or when
  the ready query `0x00A55BF0` for slot 0 returns zero (`0x00A5A549..0x00A5A562`).

The cut listener also calls this object in slots 1 to 3 (`0x00A09890`,
`0x00A09820` and `0x00A09800`).

## Compiled but not enabled

| Item | Finding |
|---|---|
| `DepthShadowFilter`, byte `+0x35` | Setter `0x00C4BF60` has no caller. The constructor clears the byte at `0x00C4BFED`. |
| `VolumetricCloudFilter`, byte `+0x34` | The only store found in the chain and post-effect code ranges is the constructor clear at `0x00C4BFD5`. The store at `0x00C4C6CB` targets `+0x34` of the chain `CellEdgeFilter`, not the chain. |
| Chain `CellEdgeFilter` | Created only by `0x00C4C4A0`, called only from `0x00A57200`, which has no caller. |
| Plane source override | Setter `0x00A57BD0` has no caller. |
| Target effect pass | C`+0x779` needs records 5 to 7, whose senders have no caller. |
| Gauss path of the target effect | Never selected, because each entry has a cell edge filter. |

The byte `+0x34` search covered `0x00C4BF00..0x00C4DB00` and
`0x00A56A00..0x00A58700`.

## Unknowns

- Any indirect route to the uncalled senders and setters above.
- Which draw step the target effect tags run in, relative to scene passes.
- The meaning of the test in `0x006B71B0`, which returns true when field `+0x54`
  is 1 and field `+0x58` is 999.
- The owner of the colour correction writers near `0x00D67403`.
- The class of the object in `0x0136A2C8` and its alternative branch at
  `0x00A57FF6`, which can also open the chain gate.
- Units and names of the unlabelled volumetric light fields.
- Which shipped weather files enable each section. The cut clip counts are under
  [installed use](cut-plugins-render-clips.md#installed-use).
- Live rendering results.

# ScreenEnv Glare clip and the pixel tail tone constants

How the 1.23b client turns the weather ScreenEnv Glare clip into the
`latitudeParam` and `glareLdrScale` constants that end the pixel programs.
Static read of `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, size
15,996,808 bytes, image base `0x00400000`) and of the install. Instruction and
data evidence comes from read-only `ghidra-cli 0.2.2` disassembly, decompilation
and cross-reference queries on that binary. File evidence comes from a
throwaway scan of the weather DATs outside this repository. Pixel program
statements come from decoding the Direct3D 9 shader token streams embedded in
the image: the version token, constant table names, register indices and
operations. All addresses are VAs unless marked RVA. Apart from the figures of
[one worked case](#character-diffuse-at-noon), no retail values are recorded,
only addresses, offsets, counts, shapes and code immediates, and no shader
bytecode. File enum and flag bytes are recorded where they select a
code path. Tiers: V = verified from cited instructions, data or file
bytes, I = inferred, U = unknown.

Owners of the neighboring facts:

- The pixel tail order, the `fogColor` mix and the `PixelLightShaderDriver`
  constant list are in
  [Weather fog parameters and fog mix](weather-fog-parameters.md) and
  [Weather, sky and fog environment path](weather-sky-fog-environment-path.md).
- The sky programs that end with the same tail are in
  [Sky layout census and celestial sphere constants](sky-celestial-layout-census.md).
- The character programs that end with it are in
  [Character material pixel shaders and colour flow](chara-material-shader-colour-flow.md).
- ScreenEnv objects, lanes and the DAT inventory are in
  [Weather layout resource shape](weather-drawenv-resource-shape.md).
- Curve containers and the frame length global are in
  [Weather light curve container shape](weather-light-curve-container-shape.md).
- The draw context `C = R + 0x30` is in
  [Selected floor draw-context shadow state](floor-shadow-context.md).

## Data flow

| Stage | Locator | Tier |
|---|---|---|
| Clip binds seven transform handles of its `Glare` group by name | `RaptureScreenEnvGlareClip` slot 1 `0x00810CF0` | V |
| Clip evaluates the handles each tick and calls ScreenEnv setters | slot 2 `0x00810520` | V |
| Setters write the Glare section of the ScreenEnv record | `RaptureScreenEnvBaseObject` vftable `0x01061BAC` | V |
| Controller copies the ScreenEnv into a parameter block P each frame | `0x007DD4C0` -> `0x007DD3F0` -> `0x00A73BE0` | V |
| Blocks cross-fade when the ScreenEnv object changes | `0x007DBEF0`, `0x007DAA60`, `0x0063E9C0` | I |
| Block pushed to the render state | slot 8 `0x007DD560` -> `0x00A5AF60` | V |
| Render state fields `R+0x1E4`, `R+0x1E8`, `R+0x1EC` | `0x00A57AF0`, `0x00A57D70`, `0x00A5AF60` | V |
| Context fields `C+0x1B4`, `C+0x1B8`, `C+0x1BC` to `latitudeParam` | `PixelLightShaderDriver` Apply `0x00C22DD0` | V |
| Context field `C+0x1C0` to `glareLdrScale` | `0x00C22DD0` | V |
| Post-effect `+0x0C` stored to `R+0x1E4`, then the filter chain runs | `PostEffect::Draw` `0x00A57D70`, store `0x00A57F8F`, call `0x00C4D070` at `0x00A57FEF` | V |
| Glare settings written into `GlareFilter` | `0x00A58170`, `0x00A58220`, `0x00A581C0`, `0x00A58190`, `0x00A581F0` | V |
| Glare composite divides `C+0x1B4` back out | `0x00C880A0`, pixel program `0x011057A8` | V |

## Glare clip

### Classes (V)

The scheduler class `Application::Scene::Cut::Clip::RaptureScreenEnvGlareClip`
has vftable `0x00FF65DC` (RVA `0x00BF65DC`). Its subclass
`Application::Scene::Cut::Clip::LayRaptureScreenEnvGlareClip` has vftable
`0x0103A51C` (RVA `0x00C3A51C`). Both vftables hold `0x00810CF0` in slot 1 and
`0x00810520` in slot 2. The weather SCB class tables name the Lay class (string
`LayRaptureScreenEnvGlareClip`). Class names are in `config/ffxivgame.rtti.json`.

### OnEnter binds handles by name (V)

Slot 1 `0x00810CF0` resolves the curve container, asserts through the source
string `RaptureScreenEnvGlareClip.cpp`, and looks up the group `Glare`. The
target object comes from a call through the target's interface slot `+0x68`
with kind `0x0D`, the ScreenEnv kind in
[Weather transition runtime](../net/weather-transition-runtime.md). The clip
stores the object, minus 4, at clip `+0x44`.

`0x00810FE0` finds a property in the group by a string compare of its name.
Seven handles are stored. The name pointers are variables in the `.data`
range at `0x01097E24..0x01097E44` that point at the strings
`0x01096300..0x01096320`.

| Clip offset | Name | String VA |
|---|---|---|
| `+0x48` | `tx` | `0x01096320` |
| `+0x4C` | `ty` | `0x0109631C` |
| `+0x50` | `tz` | `0x01096314` |
| `+0x54` | `sx` | `0x01096308` |
| `+0x58` | `sy` | `0x01096304` |
| `+0x5C` | `sz` | `0x01096300` |
| `+0x60` | `rx` | `0x01096318` |

The strings `rz` (`0x0109630C`) and `ry` (`0x01096310`) sit in the same block
and are not bound. The names are the generic transform names also used by the
light clips, so they do not describe the values.

### OnIdle drives the setters (V)

Slot 2 `0x00810520` returns early when the object at clip `+0x44` is null or
when its Glare section is absent (interface slot `+0xB4`). It divides the clip
tick count (virtual slot `+0x24`) by the integer returned through
`0x00A1FFC0 -> 0x00A1B840 -> 0x00A20470`, the frame length global at
`0x012ED240`, and passes the float to each handle's evaluate call (vtable
slot `+0x0C`). The global and the division match the fog clip in
[Weather fog parameters and fog mix](weather-fog-parameters.md#onidle-v).

It then calls these interface slots of the ScreenEnv object with the evaluated
values.

| Handle | Setter slot (VA) | Getter slot (VA) | Glare section field | Engine debug label |
|---|---|---|---|---|
| `tx` | `+0xC8` (`0x00AAFBF0`) | `+0xC4` (`0x00AAFBE0`) | `+0x10` | `Glare Threshold` |
| `ty` | `+0xD0` (`0x00AAFC20`) | `+0xCC` (`0x00AAFC10`) | `+0x14` | `Glare Brightness` |
| `tz` | `+0xE0` (`0x00AAFC80`) | `+0xDC` (`0x00AAFC70`) | `+0x18` | `Glare ColorSaturaion` (sic) |
| `sx` | `+0xE8` (`0x00AAFCB0`) | `+0xE4` (`0x00AAFCA0`) | `+0x1C` | `Glare LatitudeMin` |
| `sy` | `+0xF0` (`0x00AAFCE0`) | `+0xEC` (`0x00AAFCD0`) | `+0x20` | `Glare LatitudeMax` |
| `sz` | `+0x128` (`0x00AAFEF0`) | `+0x124` (`0x00AAFEE0`) | `+0x34` | none |
| `rx` | `+0x130` (`0x00AAFF20`) | `+0x12C` (`0x00AAFF10`) | `+0x38` | none |

The slot addresses are the vftable `0x01061BAC` entries at those offsets. Each
getter and setter loads the record pointer from interface slot `+0x20`
(`0x008D5570`, which returns `this+4`), then the Glare section pointer at record
`+0x18`, then reads or writes the float at the listed offset. The debug labels
are the format strings used by the dump function `0x00AB1980` (vtable slot
`+0x98`, entry `0x01061C44`): `Glare Threshold` `0x010A7A34`, `Glare
Brightness` `0x010A7A1C`, `Glare ColorSaturaion` `0x010A79F0`, `Glare
LatitudeMin` `0x010A79D8` and `Glare LatitudeMax` `0x010A79C0`. The dump also
prints `Glare Type` (`0x010A7A0C`), `Glare Enabled` (`0x010A7A48`), `Latitude
Min(%f) Max(%f)` (`0x010A7A5C`) and `Glare MultiDirectionLatitude`
(`0x010A799C`). Both `sz` and `rx` have no dump label, so their meaning is U.

Around the setters the clip also reads the Glare enabled bit (slot `+0xBC`),
writes the byte at section `+0x24` from the byte at `+0x5C` of the clip data
pointer held at clip `+0x14` (slot `+0xD8`), and writes the enabled bit back
(slot `+0xC0`). The enabled bit therefore round-trips unchanged and the clip
overwrites the Glare Type byte each tick (V from `0x00810637..0x00810678`).
Which values the clip data byte takes is U.

## ScreenEnv record sections

`RaptureScreenEnvBaseObject` (vftable `0x01061BAC`, RVA `0x00C61BAC`, 255
slots) is the object the clip drives. Its record pointer is at `this+4`. The
class registration for ScreenEnv is in the runtime page above.

| Record offset | Section | Present test | Fields |
|---|---|---|---|
| `+0x14` | Latitude | slot `+0x9C` (`0x00AAF690`) | `+0x10` Min (slot `+0xA4`), `+0x14` Max (slot `+0xAC`) |
| `+0x18` | Glare | slot `+0xB4` (`0x00AAFB60`) | see below |

Glare section fields (V from the slot bodies): `+0x10` threshold, `+0x14`
brightness, `+0x18` saturation, `+0x1C` Latitude Min, `+0x20` Latitude Max,
`+0x24` byte type (slots `+0xD4`, `+0xD8`), `+0x25` bit 0 enabled (slots
`+0xBC`, `+0xC0`), `+0x25` bit 1 multi-direction latitude (slots `+0xF4`,
`+0xF8`), `+0x34` and `+0x38` the two unnamed floats. The dump prints the
header `Latitude(%s) Glare(%s) DoF(%s) Shadow(%s)` from the present tests of
slots `+0x9C`, `+0xB4`, `+0x134` and `+0x17C`.

The record byte at `+0x10` (read by `0x00A94B70`) is a version. `0x00A73BE0`
reads the `+0x34` and `+0x38` fields only when it is above 5.

## Parameter block P

Controller slot 7 `0x007DD4C0` is entered through the vftable of
`Application::Scene::Controllers::RaptureScreenEnvController` (`0x00FEED84`,
RVA `0x00BEED84`, slot 7 at `0x00FEEDA0`). Per frame it calls `0x007DD3F0`,
which calls `0x00A73BE0(P, object)` for the object at controller `+0x18` into
the block at `+0x04` and for the object at `+0x1C` into the block at `+0x08`.
`0x00A73BE0` first resets P through `0x00A5B6F0`.

| P index | Source | Default |
|---|---|---|
| `P[0]` Latitude Min | Latitude section Min (slot `+0xA4`), then Glare Latitude Min (slot `+0xE4`) | 0.0 |
| `P[1]` Latitude Max | Latitude section Max (slot `+0xAC`), then Glare Latitude Max (slot `+0xEC`) | 1.0 (`0x00F54F70`) |
| `P[4]` | multi-direction latitude count (slot `+0x104`), 0 when the bit is clear | 0 |
| byte `P+0x120` | Glare enabled (slot `+0xBC`) | 0 |
| `P[0x49]` | Glare type (slot `+0xD4`) | 1 |
| `P[0x4A]` | Glare threshold (slot `+0xC4`) | 1.05 (`0x00F9D4AC`) |
| `P[0x4B]` | Glare brightness (slot `+0xCC`) | 1.0 |
| `P[0x4C]` | Glare saturation (slot `+0xDC`) | 1.0 |
| `P[0x4D]` | record `+0x34` (slot `+0x124`), version above 5 | 0 |
| `P[0x4E]` | record `+0x38` (slot `+0x12C`), version above 5 | `0x00FBAE34` |

The Latitude section assignments run when the section is present. The Glare
assignments, including the second write of `P[0]` and `P[1]`, run only when the
Glare section is present and its enabled bit is set. A present but disabled
Glare section therefore leaves `P[0]` and `P[1]` at the Latitude section values
or the defaults. With neither section the defaults give the identity tone of
the [pixel driver](#pixel-driver-constants-v).

Over the 16 weather DATs each lane has a ScreenEnv and a Glare object, see
[the census below](#weather-dependence-v).

## Lane change smoothing

Tiers here are I unless marked. When the object at controller `+0x1C` differs
from the one at `+0x18`, `0x007DD3F0` sets the fraction at controller `+0x14` to
0 and calls `0x007DBEF0` with 60.0 (`0x00FC0B74`). V: the test compares the two
objects and has no outdoor or indoor condition (`0x007DD431..0x007DD452`). That
function stores
`(P[+0x08] - P[+0x0C]) / 60.0` per field into a delta block at controller
`+0x10`. While the fraction is below 1.0 the controller calls `0x007DAA60`,
which adds `delta * dt` to the block at `+0x0C`, then adds `dt * (1/60)`
(double `0x00FEE2B8`) to the fraction. At 1.0 or more `0x0063E9C0` copies the
block at `+0x08` over the block at `+0x0C`. `dt` is
`(double)elapsed * 30.0 / 300000.0` from slot 7, with the constants at
`0x00FA7B18` and `0x00F67020`.

The interpolation is linear per field, so `P[0]` and `P[1]` fade linearly and
the derived `x` and `y` below do not. Within one object the clip curves are
sampled directly each tick and no fade applies. The unit of `elapsed`, and
therefore the fade duration, is U. V: `0x007DCDF0` moves the object at `+0x1C` to
`+0x18` and stores at `+0x1C` the one its position query returns, or the object
that `0x007E4630` finds under the same name (`0x007DCEBD..0x007DCF11`), see
[lane selection](weather-sky-fog-environment-path.md#lane-selection-by-spatial-drawenv-name).

The faded values belong to the whole screen, among them tone, glare and the
[Shadow section](projection-shadow-map.md#weather-screenenv-shadow-section). So
scenery shows this change of the viewer's lane, although its
[light](zone-lighting-source-and-time-of-day.md#scenery-drawenv-and-light-set)
does not follow that lane.

Slot 8 `0x007DD560` pushes the block at controller `+0x0C` through
`0x00A5AF60` with mask `~(+0x2C)` when byte `+0x86` has bit 2 or bit 3 set, then
pushes the block at `+0x28` with mask `+0x2C` when that mask or the dword at
`+0x30` is nonzero (V from the disassembly). The block at `+0x28` is an override
that replaces weather per section, see [the two layers](post-effect-chain.md#the-two-layers).
The role of the bits of `+0x86` is U.

## Render state writes (V)

`0x00A5AF60(P, flags)` reaches the renderer R through the singleton at
`0x01365528` (virtual calls at slot `+0x18` twice). The draw context is
`C = R + 0x30`, so `R+0x1E4`, `R+0x1E8` and `R+0x1EC` are `C+0x1B4`, `C+0x1B8`
and `C+0x1BC`.

- Flag 1, with `P[4] == 0`: `R+0x1E8 = P[0]` and `R+0x1EC = P[1]`
  (`0x00A5AF9A..0x00A5AFB0`). A nonzero count skips both stores. In every case
  it then passes the list at `P+0x10` to `0x00C49E00`, which adds `0x7E0` to C
  and jumps to `0x0063DE80`. That copies the list to `C+0x7E0` and does not
  touch `C+0x1B8` or `C+0x1BC`, see
  [Multi-direction latitude](#multi-direction-latitude-v).
- Flag 2 uses the post-effect object in the global `0x01365554`. It calls
  `0x00A57AF0(P+0x120)` and then pushes the Glare values into the
  `GlareFilter` object reached through the filter chain at post-effect `+0x08`,
  see [the filter chain](#filter-chain-v): type to `+0x0C` (`0x00A58170`),
  brightness `P[0x4B]` to `+0x10` (`0x00A58220`), threshold `P[0x4A]` to `+0x14`
  (`0x00A581C0`), saturation `P[0x4C]` to `+0x1C` (`0x00A58190`) and `P[0x4E]`
  to `+0x24` (`0x00A581F0`). `P[0x4D]` has no push in this function.

`0x00A57AF0` stores the enable byte at filter chain `+0x2D` and sets the
post-effect field `+0x0C` to the float 0.75 (`0x00F5988C`) when enabled or
1.0 (`0x00FB7A60`) when disabled. When disabled it also writes that 1.0 to
`R+0x1E4` at once. When enabled it does not write `R+0x1E4`. It does not read
the post-effect byte `+0x01`.

`PostEffect::Draw` (`0x00A57D70`, the string `"PostEffect::Draw"`) returns
early at `0x00A57DA7` when the post-effect byte `+0x01` is clear, without a
store to `R+0x1E4` and without the chain call. Otherwise it writes the
post-effect `+0x0C` field to `R+0x1E4` inside its effect-active branch
(`FLD` of `+0x0C` at `0x00A57F87`, `FSTP` to `C+0x1B4` at `0x00A57F8F`), before
it calls the filter chain process `0x00C4D070` at `0x00A57FEF`. So `C+0x1B4` is
0.75 for draws made while the Glare effect is enabled and 1.0 otherwise, once
the draw path has run (V for the stores, I for the timing). The Glare composite
divides the 0.75 out, see [the composite](#post-effect-composite). The context
constructor `0x00C48C40` (called at `0x00C282A4` while building R) sets
`C+0x1B4 = 1.0`, `C+0x1B8 = 0.0`, `C+0x1BC = 1.0` and `C+0x1C0 = 1.0`.

### Multi-direction latitude (V)

`0x00C488A0`, called from `0x00A52A2C`, passes the addresses of `C+0x1B8` and
`C+0x1BC` to `0x00C74920` with the list at `C+0x7E0`. `0x00C74920` leaves at
`0x00C7493B` when the count is zero. With a nonzero count it mixes a list result
into the current min and max by the weight at list `+0x04`, clamped to 0 through
1. A count of 1 uses element 0 alone. Only a count above 1 makes the result
depend on a direction derived from the matrix at `C+0x20`.

INFERRED: the lanes of the 16 weather DATs do not use this path, see
[the node flags](#weather-dependence-v).

## Pixel driver constants (V)

`PixelLightShaderDriver` Apply `0x00C22DD0` (vftable `0x010D3BC4`, slot 2)
receives C as its argument. Init `0x00C21120` stores the `latitudeParam` handle
at driver `+0xBC` (string `0x010D372C`) and the `glareLdrScale` handle at
`+0xF8` (string `0x010D397C`). The string `glareLdrScale` has no other
cross-reference in the image.

`latitudeParam` is built from `min = C+0x1B8`, `max = C+0x1BC`:

| Lane | Value |
|---|---|
| x | `float(1.0 / (double(max) - double(min)))`, the 1.0 being the double at `0x00F598A0` |
| y | `float(double(float(-0.0 - min)) * double(x))`, the -0.0 being the float at `0x00F62FA0` |
| z | `C+0x1B4` |
| w | 1.0 (`0x00FB7A60`) |

The four lanes are stored at driver `+0xC0..0xCF` and sent through the handle.
The tail therefore computes `(rgb * x + y) * z`, which with `y = -min * x` maps
`[min, max]` to `[0, 1]` before the scale by `z`. No guard runs before the
divide, so `max == min` gives an infinite `x`. With Glare enabled the 0.75 in
`z` is divided out again by the
[Glare composite](#post-effect-composite).

The context byte at `C+0x77C` (getter `0x00C47F80`, setter `0x00C47F70`) is
tested right after `x` and `y` are built. When it is nonzero and `x > 1.0`, the
code sets `x = 1.0` and `y = 0.0` and leaves `z` untouched. That test is the
only reader of the byte: `0x00C22E49` is the sole cross-reference to the
getter. The sole cross-reference to the setter is `0x00C43EB7` in `0x00C439C0`,
slot 1 of the `MeshDrawTag` vftable `0x010D7A04` (slot at `0x010D7A08`). It
passes bit 2 of the byte at offset `+0x2B0` of the object returned by
`0x00C32C70`, which reads `+0x78` of the tag's component record at tag
`+0x118`. [Floor model render path](floor-model-render-path.md) places the
DrawableObject at that record offset. The constructor clears the byte at
`0x00C48F2A`. Slot 2 of the same tag vftable, `0x00C43FD0`, does not call the
setter. Within `0x00C20000..0x00C50000` the only instructions that write
object byte `+0x2B0` are two clears, `AND 0xFE` at `0x00C2DD1E` and `AND 0xF8`
at `0x00C2EBD4`, plus a float store at `0x00C492E1` that belongs to another
layout and was not traced. The scan read the first 400 instructions of each of
the 927 functions in that range. An image-wide search for byte, dword, `LEA` and
`ADD` forms with displacement `0x2B0` found no setter of bit 2 either, so the
bit source is U. In the renderer range no byte bit operation was found at the
displacements the field would have from the embedded bases `+0x70`, `+0x110` and
`+0x134`. INFERRED: the clamp is off for ordinary character draws. A setter
through another base or a block copy is not excluded.

`glareLdrScale` is `float(1.0 / double(C+0x1C0))`. Apply copies `C+0x1C0` to
driver `+0xFC` at `0x00C23010..0x00C2301C`, then divides at
`0x00C2309D..0x00C230B6` and sends one value through the handle at `+0xF8`.
There is no guard for a zero `C+0x1C0`. The pixel programs multiply the x lane
of the constant (`glareLdrScale.x`). An image-wide byte search for `MOVSS`,
`MOV r/m32`, `MOV imm32` and `FLD`, `FST` or `FSTP` memory forms with a 32-bit
displacement of `0x1C0` or `0x1F0` (the `R+` spelling of `C+0x1C0`) found one
store in the context code, the constructor store at `0x00C48D75`. It is the only
store through an object pointer at either displacement in
`0x00C20000..0x00CA0000`. Besides Apply, the bright pass (`0x00C87214`) and the
composite (`0x00C88120`) read the field. One wider store, 8 bytes at
displacement `0x1BC` (`0x00C89255` in `0x00C89070`), also covers `+0x1C0`, but
its object holds eight corner vectors from `+0x80` and does not look like the
context. Hits elsewhere were screened from matching decompiled lines and none
was recognised as a context write. Seven hits did not decompile and were not
read. The byte stores at `0x00A5B97C` (in the reset `0x00A5B6F0`) and
`0x00A74423` (in the fill `0x00A73BE0`) write byte `P+0x1C0` of the parameter
block, the enable byte in front of the `0x300` byte table at `P+0x1C1`.
INFERRED: `glareLdrScale` is 1.0 for character draws. A write through a computed
pointer or a block copy is not excluded.

A second function, `0x00BF7530`, builds the same four floats from
`C+0x1B4..0x1BC` with the same double arithmetic and constants and stores them
as two 8-byte writes to the globals `0x0136E600` and `0x0136E608`. This path
has no `C+0x77C` test. The [ordinary RainFilter pixel path](limsa-rain-presentation.md#ordinary-pixel-latitude-inputs)
can consume this quad. Other callers remain unresolved.

## Pixel tail (V, from the neighboring pages)

The character, zone and sky pixel programs end with the same order, with `c`
the lit colour:

    out = lerp(c * shadow, fogColor.rgb, min(fogColor.a, TEXCOORD6.w))
    out = out * modulateColor
    out.rgb = (out.rgb * latitudeParam.x + latitudeParam.y) * latitudeParam.z
    oC0.rgb = out.rgb * glareLdrScale.x

The sky sphere program ends the same way without the fog mix, see the sky
census page. The sky programs declare the same two constants, and the only
driver found that resolves `glareLdrScale` is `PixelLightShaderDriver` Init.
Which draw kinds attach that driver to the sky programs is U. Of the
`latitudeParam` string uses at `0x010D26BC`, the RainFilter finding traces
`0x00C11230`. The uses in `0x00C195D0` and `0x00C1A100` remain unresolved.

## Post-effect composite

What happens to the scene colour after the pixel tail, in the post-effect
filter chain. The pixel programs below are Direct3D 9 `ps_3_0` token streams
embedded in `ffxivgame.exe`. Their version token, size and constant table
names were read from the image bytes, and their operations were decoded from
the token stream.

### Filter chain (V)

The post-effect object (global `0x01365554`) holds the filter chain at `+0x08`.
`0x00A57870` allocates it with size `0xA8` and runs the constructor
`0x00C4BF70`. The constructor builds these members, whose RTTI names are in
`config/ffxivgame.rtti.json`.

| Chain offset | Class in `SQEX::CDev::Engine::Dw::Renderer` | Constructor | Size | Vftable |
|---|---|---|---|---|
| `+0x00` | `GlareFilter` | `0x00C86A90` | `0x13C` | `0x01106568` |
| `+0x04` | `DepthOfFieldFilter` | `0x00C4DDD0` | `0xB4` | `0x010F406C` |
| `+0x08` | `AmbientOcclusionFilter` | `0x00C84F00` | `0x60` | `0x011045A8` |
| `+0x10` | `VolumetricLightFilter` | `0x00C82CF0` | `0x148` | `0x01103258` |
| `+0x14` | `ColorCorrectionFilter` | `0x00C81D70` | `0xA4` | `0x01102360` |

The members at `+0x18..+0x28` are the LUT, Plane, ScreenBlur, VolumetricCloud
and DepthShadow filters of the
[post effect chain](post-effect-chain.md#frame-phase-and-order). The chain byte `+0x2D`
is the Glare enable written by `0x00A57AF0`. The `GlareFilter` vftable has
three slots: `0x00C884F0`, `0x00776340` and `0x00C88420`.

### GlareFilter settings (V)

Each push setter loads the chain from post-effect `+0x08`, then the
`GlareFilter` pointer from chain `+0x00`, then stores the field. The
`GlareFilter` constructor `0x00C86A90` sets the type to 2 and sets `+0x10`,
`+0x14`, `+0x18` and `+0x1C` to the float at `0x00F54F70`.

| Field | Setter | Source in P | Role |
|---|---|---|---|
| `+0x0C` | `0x00A58170` | `P[0x49]` | type, dword |
| `+0x10` | `0x00A58220` | `P[0x4B]` | brightness |
| `+0x14` | `0x00A581C0` | `P[0x4A]` | threshold |
| `+0x1C` | `0x00A58190` | `P[0x4C]` | saturation |
| `+0x24` | `0x00A581F0` | `P[0x4E]` | U |

### Glare passes (V)

`0x00C4D070` tests the chain byte `+0x2D` at `0x00C4D5A1`. When it is set, the
function calls `0x00C85F30` on the `GlareFilter`, then calls `GlareFilter`
slot 2 (`0x00C88420`).

- `0x00C85F30` takes 16 dword arguments and returns with `RET 0x40`. When
  arguments 7 to 16 are all nonzero (`0x00C85F56..0x00C85F9F`) it stores
  argument 1 at `GlareFilter+0x48`, argument 2 at `+0x4C`, argument 3 at
  `+0x50` and arguments 5 to 16 at `+0x54..+0x80`, and does not store argument
  4 (`0x00C86643..0x00C86695`). Otherwise it requests scratch render targets at
  1/8, 1/16, 1/32, 1/64 and 1/128 of the size given by the virtual calls at
  `+4` and `+8` of argument 1, two per scale and ten in all. Every request
  carries the constant 4 in its last field, read as the format enum (I). The
  results are cached in the globals `0x01375F40..0x01375F64`.
- Slot 2 calls `0x00C87F60`, then `0x00C88320` when the `GlareFilter` byte
  `+0x44` is nonzero, then `0x00C880A0`. The constructor clears `+0x44` and its
  writer is U.
- `0x00C87F60` loads the float `C+0x1B4`, calls the bright pass setter
  `0x00C870A0`, and then calls `0x00C866C0`, six times `0x00C86930` and six
  times `0x00C87990`. Their roles are in
  [Glare pass sequence](#glare-pass-sequence-v).
- `0x00C880A0` is the composite setter.

The `GlareFilter` constructor registers six program pairs through
`0x004194E0` (vertex, token version `vs_3_0`) and `0x00419590` (pixel, version
`ps_3_0`), and resolves the constant handles by name from the strings at
`0x01105B88..0x01105D30`. The constructor stores the program handles at
`GlareFilter+0x88..+0xB4`:

| Fields | Vertex program | Pixel program | Pixel size |
| --- | --- | --- | --- |
| `+0x88/+0x8C` | `0x011045B8` | `0x01104688` | `0x2C0` |
| `+0x90/+0x94` | `0x01104948` | `0x01104A18` | `0x360` |
| `+0x98/+0x9C` | `0x01104D78` | `0x01104E48` | `0x3A0` |
| `+0xA0/+0xA4` | `0x011051E8` | `0x011052B8` | `0xC0` |
| `+0xA8/+0xAC` | `0x01105378` | `0x01105448` | `0x290` |
| `+0xB0/+0xB4` | `0x011056D8` | `0x011057A8` | `0x3E0` |

The pixel sizes are the size arguments pushed at `0x00C86B8F..0x00C86D79`.
Every vertex size argument is `0xD0`.

### Filter chain order (V)

`0x00C4D070` runs the members in this order, each gated by a chain byte:

| Order | Chain byte | Member | Call |
| ---: | --- | --- | --- |
| 1 | `+0x2E` | `+0x08` AmbientOcclusionFilter | `0x00C84680` at `0x00C4D55C` |
| 2 | `+0x2D` | `+0x00` GlareFilter | `0x00C85F30` at `0x00C4D5EB`, then slot 2 |
| 3 | `+0x2C` | `+0x10` VolumetricLightFilter | from `0x00C4D635` |
| 4 | `+0x34` | `+0x24` VolumetricCloudFilter | from `0x00C4D69A` |
| 5 | `+0x2F` | `+0x04` DepthOfFieldFilter | `0x00C4DA10` at `0x00C4D73B` |
| 6 | `+0x30` | `+0x14` ColorCorrectionFilter | `0x00C813C0` at `0x00C4D794` |
| 7 | `+0x31` | `+0x18` LUTColorCorrectionFilter | from `0x00C4D7DF` |
| 8 | `+0x33` | `+0x1C` PlaneFilter | `0x00C80060` at `0x00C4D889` |
| 9 | `+0x32` | `+0x20` ScreenBlurFilter | from `0x00C4D8CA` |

The chain byte tests are at `0x00C4D545`, `0x00C4D5A1`, `0x00C4D62F`,
`0x00C4D694`, `0x00C4D714`, `0x00C4D785`, `0x00C4D7D9`, `0x00C4D832` and
`0x00C4D8C4`. Before the first of them, `0x00C4D26C` tests chain byte `+0x35` for
the DepthShadowFilter at `+0x28`.

### Glare targets (V)

The post-effect target setup `0x00A578F0` requests three targets at
post-effect `+0x10`, `+0x14` and `+0x18`, then two chains of seven targets in
the loop at `0x00A579B4..0x00A57A2B`. The outer loop starts at `+0x1C` and
then `+0x20`, the inner loop steps by 8, and each level takes
`(x & 1) + (x >> 1)` of the previous width and height, starting from the
base size. Each request passes the format global `0x012EFCEC`. So
`+0x1C + 8k` and `+0x20 + 8k`, for k from 0 to 6, are the two targets of
level k + 1, from 1/2 to 1/128, each half rounding up.

`PostEffect::Draw` `0x00A57D70` copies post-effect `+0x10`, `+0x14` and
`+0x1C..+0x50` into a local array, replaces an entry by the corresponding
dword from `+0x60` onward when that dword is nonzero
(`0x00A57E1D..0x00A57E56`), and passes the 16 entries to `0x00C4BDE0` at
`0x00A57EAB`. That setter stores arguments 1 and 2 at chain `+0x70/+0x74` and
arguments 3 to 16 at chain `+0x38..+0x6C` (`0x00C4BDE0..0x00C4BE50`). Without
overrides, chain `+0x38 + 8k` and `+0x3C + 8k` are the two level k + 1
targets.

The `0x00C85F30` call at `0x00C4D5EB` passes two targets of the draw
followed by chain `+0x38..+0x6C` (`0x00C4D5AB..0x00C4D5EA`). With the stores
above, `GlareFilter+0x50` is a level 1 (1/2) target, `+0x54/+0x58` the level 2
(1/4) pair and `+0x5C..+0x80` the pairs of levels 3 to 7 (1/8 to 1/128). The
second level 1 target is not stored. Which target holds the scene before the
call and which receives the composite depend on the ping-pong state of the
chain, which is not traced.

### Glare pass sequence (V)

Let `G` be the `GlareFilter`. `0x00C87F60` runs:

1. Bright pass `0x00C870A0(C, C+0x1B4, G+0x50, G+0x48)`
   (`0x00C87F63..0x00C87F7D`). It sets the render target from its third
   argument and the texture from its fourth, and binds programs
   `G+0x88/+0x8C`.
2. `0x00C866C0` binds programs `G+0xA0/+0xA4`.
3. Six calls `0x00C86930(dst, src)` with (`+0x54`, `+0x50`), (`+0x5C`,
   `+0x54`), (`+0x64`, `+0x5C`), (`+0x6C`, `+0x64`), (`+0x74`, `+0x6C`) and
   (`+0x7C`, `+0x74`) (`0x00C87F89..0x00C87FDE`). Each sets the first
   argument as render target and the second as texture stage 0, and draws
   through `0x00C86800`.
4. Six calls `0x00C87990(w, A, B)` with `A = G+0x54 + 8i`, `B = G+0x58 + 8i`
   for i from 0 to 5 (`0x00C87FE3..0x00C8808E`). The weight `w` is
   `table[t][i]` with the table of six-float rows at `0x01106580` and
   `t = G+0x0C`, replaced by 2 when it is 3 or more (`0x00C87FE3..0x00C87FEB`).
   A negative type is not clamped.

| Type row | Weights |
| --- | --- |
| 0 | 1.4, 1.3, 1.2, 1.2, 0.0, 0.0 |
| 1 | 1.3, 1.2, 1.2, 1.2, 1.5, 0.5 |
| 2 | 1.0, 1.1, 1.2, 1.4, 1.6, 2.0 |

`0x00C87990` caches the f32 31.0 from `0x01106578` in `0x01375F38` and
computes in binary64 with `D = 31.0`: `s_blendFactor0` (handle `G+0x110`) =
`(16w/D, 4w/D, 2w/D, w/D)` with the doubles 16.0 `0x00FC3320`, 4.0
`0x00FEE2A0` and 2.0 `0x00F63028`, and a second vector `(0.5w/D, 0, 0, 0)`
through `G+0x114`. It then draws twice. The first draw binds A as texture and
B as render target and writes `s_texelOffset0` (`G+0x118`) = `(1/W, 0, 2/W, 0)`
and `s_texelOffset1` (`G+0x11C`) = `(3/W, 0, 4/W, 0)`, with W from A's virtual
`+4`. The second binds B as texture and A as render target and writes
`(0, 1/H, 0, 2/H)` and `(0, 3/H, 0, 4/H)`, with H from A's virtual `+8`. The
constants 1.0, 3.0 and 4.0 are the doubles at `0x00F598A0`, `0x00F62FF0` and
`0x00FEE2A0`. Both draws bind programs `G+0xA8/+0xAC`.

Slot 2 `0x00C88420` sets stage 0 sampler state before `0x00C87F60` through
`0x004183C0(0, 2, 2, 0, 0)` and `0x00418300(0, 2, 2, 0, 7)`
(`0x00C88468..0x00C884A9`). Each downsample calls `0x004183C0(0, 2, 2, 0, 0)`
and `0x00418300(0, 2, 2, 2, 7)` (`0x00C8699E..0x00C869EA`). `0x00418300`
reaches `0x0041CC60`, which maps its second, third and fourth arguments
through the table at `0x00F59750` (1, 2, 3, 4, 3, 1) and writes sampler states
1, 2 and 3 (address U, V and W). Index 2 maps to 3, `D3DTADDRESS_CLAMP`, so U
and V clamp. `0x004183C0` reaches `0x0041CD00`. With filter arguments
2 and a zero mip argument it writes magnification filter 2 (linear),
minification filter 2 or 3 (linear or anisotropic, chosen by the value of
`0x004181C0`), and then mip filter 0 (none) with maximum mip level 0 and a
zero bias. The blur draws set no sampler state of their own.

The composite `0x00C880A0` sets render target `G+0x4C`, binds `G+0x48` on
stage 0 and the levels from `G+0x54` stepping by 8 on the following stages,
and binds programs `G+0xB0/+0xB4`.

### Decoded pass programs (V)

Decoded with `tools/d3d9_shader_decode.py --listing` at the file offsets of
the program VAs:

- `0x011052B8` (downsample) is one `texld` of `s0` at the texture
  coordinate.
- `0x01105448` (blur) declares `s_blendFactor0` c0, `s_texelOffset0` c1 and
  `s_texelOffset1` c2. It sums the centre tap times `c0.x`, the taps at
  `+-c1.xy` times `c0.y`, at `+-c1.zw` times `c0.z` and at `+-c2.xy` times
  `c0.w`. `c2.zw` is unused, so the weights sum to `30w/31`.
- `0x01104688` (bright pass), on the `s_ldrScale >= 1` path: with
  `L = (rgb, max(r, g, b))` of the sampled colour, it forms
  `f = sat((L / s_threshold)^32 - 0.1)` per lane by four squarings and a
  `mad`, takes `k = f.w` and writes
  `(s_saturation * (f - L * k) + L * k) * s_latitudeRCP`.

### Programs and constants (V)

| Pixel program | Size | Constants (register) | Samplers |
|---|---|---|---|
| `0x01104688` | `0x2C0` | `s_threshold` c0, `s_saturation` c1, `s_latitudeRCP` c2, `s_ldrScale` c3 | `s_colorSampler` s0 |
| `0x01104A18` | `0x354` | `s_threshold` c0, `s_saturation` c1, `s_latitudeRCP` c2, `s_depthScale` c3, `s_thresholdFactor` c4 | `s_colorSampler` s0, `s_depthSampler` s1 |
| `0x01104E48` | `0x3A0` | `s_threshold` c0, `s_saturation` c1, `s_latitudeRCP` c2, `s_depthParams` c3, `s_depthNearFar` c4, `s_thresholdLowHigh` c5 | `s_colorSampler` s0, `s_depthSampler` s1 |
| `0x011057A8` | `0x3E0` | `s_colorScaleRCP` c0, `s_blendFactor` c1, `s_ldrScale` c2 | `sourceSampler` s0, `glareSampler0..5` s1 to s6 |

The three bright pass programs end with the main result times
`s_latitudeRCP.x`. The strings `s_ldrScale`, `s_colorScaleRCP` and
`s_latitudeRCP` occur only in these programs and in the name table at
`0x01105B88..0x01105D30`, all within `0x01104xxx..0x01105dxx`.

Bright pass setter `0x00C870A0`, with `C` the draw context and `G` the
`GlareFilter`, writes through the handles at `G+0xB8`, `+0xBC`, `+0xC0` and
`+0xCC`:

| Constant | Value |
|---|---|
| `s_threshold` | `float(double(G+0x14) * double(C+0x1B4))` |
| `s_saturation` | `G+0x1C` |
| `s_latitudeRCP` | `float(1.0 / double(C+0x1B4))`, the 1.0 being the double at `0x00F598A0` |
| `s_ldrScale` | `C+0x1C0` |

The first bright pass program compares `s_ldrScale` with 1.0 (a `ge` test
against a defined constant). At 1.0 or more the main path runs. Below 1.0 a
second path writes `scene * s_ldrScale - s_threshold` with alpha 1.0. The
other two programs have no `s_ldrScale`. Which of the three programs a draw
uses is U.

Composite setter `0x00C880A0` writes through the handles at `G+0x120`,
`+0x124` and `+0x128`:

| Constant | Value |
|---|---|
| `s_blendFactor` | `float(double(G+0x10) * double(0x00FB8650))`, the double being the float 0.15 widened |
| `s_colorScaleRCP` | `float(1.0 / double(C+0x1B4))` |
| `s_ldrScale` | `C+0x1C0` |

The composite program `0x011057A8` computes, with `sat` the clamp to `[0, 1]`:

    g = sat(s_blendFactor.x * (glareSampler0 + ... + glareSampler5))
    s = sat(sourceSampler * s_colorScaleRCP.x * s_ldrScale.x)
    oC0 = sat(g + s - g * s)

The first multiply of `s` is not clamped. The six glare levels share the one
`s_blendFactor`. Which target is bound to `sourceSampler` is U.

### The 0.75 cancels (V from the constants, I for the target format)

Let `z = C+0x1B4`, `L = C+0x1C0` and `T = rgb * x + y` from the pixel tail.
The tail writes `T * z * (1 / L)` to the scene target, so an 8-bit target holds
`stored = clamp01(T * z / L)` (I for the clamp). The composite reads `s = sat(stored * (1 / z) * L)`. Where
`T * z / L` is in `[0, 1]` the product is `T`, and above it `s = min(1, L / z)`.
The scene term is therefore `min(max(T, 0), 1, L / z)`, which equals
`clamp01(T)` whenever `L >= z`. With the constructor value `L = 1.0` and
`z = 0.75` the 0.75 has no effect on the displayed scene colour. It changes
the 8-bit quantisation of the stored value and lets `T` up to `L / z` reach
the bright pass before the clamp (I). The bright pass sees the stored value, so
its threshold is multiplied by `z` and its result is multiplied by `1 / z`.

With Glare disabled `z` is 1.0 and the composite does not run, so the output
is `clamp01(T / L)`. `L` is not derived from the 0.75: the tail multiplies by
`1 / L`, the bright pass receives `L` and the composite multiplies by `L`.

If a draw ran with `C+0x1B4` at 0.75 and no composite followed, the output
would be `0.75 * T / L`, 25 percent dark at `L = 1.0` (U whether that sequence
occurs). The instructions allow it, since `0x00A57AF0` does not read the
post-effect byte `+0x01` and `PostEffect::Draw` returns on that byte without
touching `R+0x1E4`.

### Render target formats (V, I)

The table at `0x00F637B8` maps the format enum to a Direct3D 9 format number.
The creation helpers `0x00431080` and `0x004312D0` index it. Enum 4 gives 21
(`A8R8G8B8`), enum 7 gives 113 (`A16B16G16R16F`), enum 8 gives 116 and enum 9
gives 114.

- All ten Glare scratch targets carry enum 4, so the Glare levels are 8-bit (I
  for the field meaning).
- The post-effect target setup `0x00A578F0` passes the global `0x012EFCEC` as
  the format of its requests to `0x00A5CB70`. The global holds the dword 4 in
  the image and has 11 read cross-references and no write cross-reference (V).
- No request for enum 7 was found among the requests read, so the scene colour
  target is taken to be 8-bit (I). The owner of the scene target slots
  post-effect `+0x54` and `+0x58` is not pinned.

## Worked arithmetic

The cases in this list follow from the formulas above and are not retail values.

- The constructor values (min 0.0, max 1.0, `C+0x1B4` 1.0) and the P defaults
  give `latitudeParam = (1.0, -0.0, 1.0, 1.0)`, so the stage leaves the colour
  unchanged.
- A Glare section with min 0.0, max 0.5 and the effect enabled gives
  `x = 2.0`, `y = -0.0` and `z = 0.75`, unless the `C+0x77C` clamp applies, in
  which case it gives `x = 1.0`, `y = 0.0` and `z = 0.75`.
- With Glare enabled, `z = 0.75` and `L = 1.0`, a pixel with `T = 0.8` is stored
  as 0.6 and the composite scene term is `0.6 * (1 / 0.75) * 1.0 = 0.8`. A pixel
  with `T = 1.2` is stored as 0.9 and returns 1.0 after the composite clamp.

### Character diffuse at noon

How the [character light copies](weather-light-curve-container-shape.md#character-and-effect-light-copies-v)
change the toned colour of a character. MEASURED from `data/29/B0/00/0F.DAT`,
lane `00`, phase 0.5. The values are evaluated from its curves and are computed
inputs, not observed pixels. LatitudeMin is 0.0153 and LatitudeMax 0.5000, so
`x` is 2.063. Lights are colour times intensity.

| Light | Base | Character copy |
|---|---|---|
| main | (1.509, 1.422, 1.612) | (0.604, 0.569, 0.645) |
| sub, per channel | 0.0006 | 0.188 |
| ambient | (0.044, 0.095, 0.092) | same |

INFERRED, for a surface that faces the main light with a full ramp value, the
[unscaled ambient](chara-engine-samplers-and-light-inputs.md#per-node-light-list-and-ambient-seed-v),
`modulateColor` and `glareLdrScale` at 1.0, the 0.75 scale divided
back out and no other term:

| Result | Base | Character copy |
|---|---|---|
| Toned value of a white albedo, before the 8-bit clamp | (3.17, 3.10, 3.48) | (1.30, 1.34, 1.49) |
| Lowest albedo that reaches 250 of 255 | (0.316, 0.323, 0.288) | (0.757, 0.739, 0.666) |

MEASURED. The third 128 by 256 DXT1 image of
`client/chara/pc/c001/kao/f001/fac_tex2/0000` has mean rgb
(0.604, 0.500, 0.438) and a largest blue of 144 of 255. 88.8 percent of its
texels pass all three base thresholds and none pass the character thresholds.
The same image of `f002`, `f005`, `f007` and `f008` gives 88.9, 85.1, 87.2 and
90.8 percent against 0.0. These are shares of texels, not of screen pixels.
INFERRED by order: this image is the face colour map `c001f001f_fac_d`, the
third texture name in the file.

INFERRED. With the character copy the brightest blue texel of `f001` reaches
about 0.83 from the main and ambient terms. The sub light, cube, specular
and point light terms and a colour factor above 1 add to that, so some pixels
can still reach white.

MEASURED. The copy matters in other weathers too. At phase 0.5, lane `00` of
`17.DAT` has a main light of (4.189, 4.116, 4.045) and a character copy of
(0.838, 0.823, 0.809).

## Weather dependence (V)

Method: a throwaway scan of the 16 weather DATs under `data/29/B0/00` (`0F` to
`17` and `1A` to `20`, the set in
[Weather fog parameters and fog mix](weather-fog-parameters.md#clip-record-census)).
Each DAT was split at its 12 `SEDBSCB` markers. The lane of an SCB is the
digits of its first `fog_NN` string, and an SCB counts as carrying the clip
when it contains the class string `LayRaptureScreenEnvGlareClip`.

- 113 of the 192 SCBs carry the clip. Each of those 113 holds exactly two
  `scev_NN` strings and `NN` equals its lane.
- In 15 DATs the clip lanes are `00 10 11 21 12 22 01`. In `17.DAT` the lanes
  also include `20`. Lane `20` of the other 15 DATs has a `scev_20` object name
  in the name table and no clip, so its Glare section is never written by a
  clip (I that it keeps the authored record values).
- Every DAT carries its own SCBs and curve containers, so Latitude Min and Max
  come from the weather layout and the lane. They are not constants of the lane
  or of the time of day alone. The curve values themselves are not recorded
  here.

The `Glare` group of the curve container has 7 properties of which 4 are type 2
curves (see the curve container page). Which of the seven handle names are the
four curves is U.

A second throwaway scan read the `lyb` node records of the same 16 DATs. A
node was located by a dword equal to the LYB offset of its name string at node
`+0x08`, with LYB offsets counted from the `SEDBlyb` frame plus its header
length at frame `+0x0E`. With `tools/scb_clip_scheduler.py` for the clips:

- Each DAT has nine `glare_NN` nodes, 144 in all. The eight lane nodes
  (`glare_00 10 20 11 21 12 22 01`) have bit 0 of `+0x25` set in all 128. The
  ninth, `glare_0001`, has it clear in all 16. Bit 1, the multi-direction
  latitude flag, is clear in all 144. Byte `+0x24` is 2 in all 144.
- A wider name search of `data/29` found glare nodes in 62 files of `B0/00` and
  `D9/00`. No well-formed node there has bit 1 set.
- Each lane `scev_NN` node holds the LYB offset of `glare_NN` at `+0x18`, and
  `scev_0000` holds that of `glare_0001`. Byte `+0x10` of all 144 `scev` nodes
  is 7, above the version 5 test of `0x00A73BE0`.
- All 113 `LayRaptureScreenEnvGlareClip` records are `0x60` bytes and carry 2
  at record `+0x5C`, the byte the clip writes to the section type each tick.

INFERRED. The runtime Glare section at ScreenEnv record `+0x18` is the
`glare_NN` node of the layout, read at the section getter offsets above. On
that reading every lane Glare section is enabled and every lane type is 2, so
the blur takes weight row 2. The multi-direction list count is then 0, and these
lanes use the plain Latitude Min and Max. The runtime binding of the record
pointer at `this+4` to the LYB node is not traced.

## Colour correction gate (V)

The ScreenEnv vftable `0x01061BAC` holds `0x00AB0600` at `+0x21C`,
`0x00AB0620` at `+0x224`, `0x00AB07E0` at `+0x244` and `0x00AB0830` at
`+0x24C`. Each first calls slot `+0x20` of the object.

- Fill. `0x00A73BE0` calls slot `+0x21C` and skips the colour correction
  fields when it answers zero (`0x00A73FCC..0x00A73FD8`). It then calls slot
  `+0x224`, stores the answer as the byte P `+0x160` and skips the remaining
  fields when it is zero (`0x00A73FE0..0x00A73FF2`).
- Reset. `0x00A5B6F0` stores 0 at P `+0x160` (`0x00A5B917`, from EBX).
- Apply. In `0x00A5AF60`, mask bit 3 (`0x00A5B0B6`) passes the byte P
  `+0x160` to `0x00A57B90` (`0x00A5B0BF..0x00A5B0C9`), which stores it at
  byte `+0x30` of the filter chain held at `[ECX+8]` (`0x00A57B90..0x00A57B97`),
  and then reads P `+0x170` onward for the setters that follow.
- Draw. `0x00C4D070` tests the chain byte `+0x30` (`0x00C4D785`) and only
  then calls `0x00C813C0` on the chain member `+0x14`, the
  `ColorCorrectionFilter` (`0x00C4D78B..0x00C4D794`).

I: a ScreenEnv without a colour correction section, or with that section
present and the slot `+0x224` answer zero, leaves the chain byte at 0 and
draws no colour correction. The slot bodies past their first call and the
filter programs are U.

## Unknowns

- The setter of bit 2 of DrawableObject byte `+0x2B0`, and so which pass kinds
  run with `C+0x77C` set. Slot 2 of the tag vftable does not set it.
- Whether any code writes `C+0x1C0` after the context constructor through a
  computed pointer or a block copy.
- The callers of the depth bright pass programs `G+0x90..+0x9C`. The pass
  sequence of `0x00C87F60` binds only `G+0x88/+0x8C`. The composite applies
  the one `s_blendFactor` to all six levels.
- Which target is bound to `sourceSampler`, the owner of the post-effect target slots `+0x54` and
  `+0x58`, and whether a cleared post-effect byte `+0x01` can leave `R+0x1E4`
  at 0.75 with no composite.
- The role of `0x00C88320`, called with `G+0x4C` and `G+0x5C` on ECX
  `G+0x12C`, and the writer of the `GlareFilter` byte `+0x44`.
- The unit of `elapsed` in controller slot 7 and so the duration of the lane
  fade, and the roles of controller `+0x30` and `+0x86`.
- The effect of record fields `+0x34` and `+0x38` (`sz` and `rx`) and the
  consumer of `P[0x4D]`.
- The Latitude section pointer in the ScreenEnv records of the weather DATs.
- The consumers of the globals written by `0x00BF7530`.

# Cut Plugins render clips

This page records how the retail 1.23b client reads and runs the
render-related clip classes of the `SQEX::CDev::Engine::Cut::Plugins`
namespace: CrossFadeClip, SwitchCameraClip, GlareClip, LatitudeClip, BlurClip,
ColorCorrectionClip, VolumetricLightClip, LUTColorCorrectionClip, FogClip and
IndividualShadowClip. It also records that the four plain light clips and
EnvMapClip are base classes without a key of their own, and that
CameraResourceNode is not a clip.

D is the serialized clip record of the
[clip layout](cut-scheduler-clip-layout.md#clip-records). Offsets are relative
to D unless a row says otherwise. P is the settings block at `u32(listener+4)`
of the post effect listener. Values are little-endian. Begin, update, end and
phase rules are those of the
[clip timing page](cut-scheduler-clip-timing.md).

## Evidence

Addresses are VAs in retail 1.23b `ffxivgame.exe`, PE32 x86, image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Capstone x86-32 disassembly of that image supplied every instruction cited.
Python standard-library reads of the PE sections supplied vtable cells, RTTI
names, strings and constants. Class names come from the RTTI in the image and
agree with the [vtable slot catalog](../../config/ffxivgame.vtable_slots.jsonl).
Installed records were parsed with `tools/scb_clip_scheduler.py`. These are
static observations without target execution. No byte checks for this page are
in a manifest.

STATIC means the cited instructions or tables show it. OBSERVED means a count
or value read from installed files. INFERRED means a role fits the static facts
but no instruction names it. UNPROVED means the path was not followed.

## Verdict

| Claim | Tier |
| --- | --- |
| Ten of the classes have a key and a factory in the base registrar | STATIC |
| Glare, Latitude, Blur, ColorCorrection, VolumetricLight, LUTColorCorrection and Fog write a section of P through a getter and setter pair of holder slot 6 | STATIC |
| At the end, a curve form of Glare, Blur, ColorCorrection, VolumetricLight and Fog hands its section back to the lower layer. The constant forms write nothing at the end | STATIC |
| LatitudeClip never hands its section back | STATIC |
| LUTColorCorrectionClip binds three curve channels and never evaluates them | STATIC |
| FogClip gates its curve channels with bits of the record flag word, and installed curve records leave the third channel group off | STATIC for the gate, OBSERVED for the records |
| CrossFadeClip starts a timed fade and restores nothing. Its camera form needs a LocalCameraClip or CameraClip target | STATIC |
| 28 of the 31 installed camera form CrossFadeClip records point at another class and take the plain form | OBSERVED for the records, STATIC for the fallback |
| IndividualShadowClip writes three floats on every model instance of an actor and sets them to 1.0 at the end | STATIC |
| PointLightClip, SpotLightClip, DirectionalLightClip, AmbientLightClip and EnvMapClip have no key literal and are built only as bases of `Lay` classes | STATIC |
| SwitchCameraClip, IndividualShadowClip, the four light clips and EnvMapClip have no record in the installed cut schedulers | OBSERVED |

## Tables and registration

STATIC. The registrar `0x00A4C2A0` inserts each key with its factory through
`0x0063F710`. Each constructor calls the clip base constructor `0x00A21260`,
then stores the primary table at object +0 and a second table at +8. Every
primary table here has 42 slots.

| Class | Key literal | Insert call | Factory | Object bytes | Constructor | Primary table | Table at +8 |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| CrossFadeClip | `0x0109B594` | `0x00A4C8B7` | `0x00A4EA60` | `0x38` | `0x00DEFDD0` | `0x01136EAC` | `0x01136EA0` |
| GlareClip | `0x0109B574` | `0x00A4C8F9` | `0x00A4EB40` | `0x50` | `0x00DF09D0` | `0x01137264` | `0x01137258` |
| LatitudeClip | `0x0109B564` | `0x00A4C91A` | `0x00A4EBB0` | `0x4C` | `0x00DF0DE0` | `0x011373DC` | `0x011373D0` |
| SwitchCameraClip | `0x0109B540` | `0x00A4C95C` | `0x00A4EC90` | `0x38` | `0x00DF1180` | `0x011376CC` | `0x011376C0` |
| BlurClip | `0x0109B4E4` | `0x00A4CA22` | `0x00A4EF30` | `0x64` | `0x00DF2800` | `0x01137F8C` | `0x01137F80` |
| ColorCorrectionClip | `0x0109B4D0` | `0x00A4CA43` | `0x00A4EFA0` | `0x6C` | `0x00DF2E10` | `0x0113810C` | `0x01138100` |
| VolumetricLightClip | `0x0109B4BC` | `0x00A4CA64` | `0x00A4F010` | `0x84` | `0x00DF35E0` | `0x0113829C` | `0x01138290` |
| IndividualShadowClip | `0x0109B4A4` | `0x00A4CA85` | `0x00A4F080` | `0x38` | `0x00DF3FD0` | `0x0113843C` | `0x01138430` |
| LUTColorCorrectionClip | `0x0109B39C` | `0x00A4CC53` | `0x00A4F6A0` | `0x50` | `0x00DF6D10` | `0x01139984` | `0x01139978` |
| FogClip | `0x0109B394` | `0x00A4CC74` | `0x00A4F710` | `0x1D8` | `0x00DF71F0` | `0x01139AFC` | `0x01139AF0` |

A dword scan of the image finds one reference to each key literal, so no other
registration that uses these literals exists.

Slot n is the cell at primary table + 4n. A dash is the base method.

| Class | 1 begin | 2 update | 3 exit | 4 end | 8 end tick | 29 record end |
| --- | --- | --- | --- | --- | --- | --- |
| CrossFadeClip | `0x00DEFE20` | - | - | - | `0x00DEFD90` | `0x00DEFC20`, D+`0x18` |
| GlareClip | `0x00DF0AB0` | `0x00DF0A30` | `0x00DF0810` | `0x00DF0890` | `0x00DF0800` | `0x00DF0C80`, D+`0x34` |
| LatitudeClip | `0x00DF0EB0` | `0x00DF0E40` | - | `0x00DF0CE0` | `0x00DF0CC0` | `0x00DF1040`, D+`0x24` |
| SwitchCameraClip | `0x00DF11D0` | - | - | - | - | `0x00823CE0`, D+`0x14` |
| BlurClip | `0x00DF2AC0` | `0x00DF2A40` | `0x00DF2860` | `0x00DF27A0` | `0x00DF2790` | `0x00DF2D40`, D+`0x3C` |
| ColorCorrectionClip | `0x00DF30B0` | `0x00DF3040` | `0x00DF2E60` | `0x00DF2DC0` | `0x00DF2DB0` | `0x00638390`, D+`0x44` |
| VolumetricLightClip | `0x00DF3950` | `0x00DF38E0` | `0x00DF3640` | `0x00DF3580` | `0x00DF3570` | `0x00DF3F90`, D+`0x68` |
| IndividualShadowClip | `0x00DF4020` | - | `0x00DF40D0` | - | `0x00DF40B0` | `0x00813000`, D+`0x28` |
| LUTColorCorrectionClip | `0x00DF6E70` | `0x00DF6D70` | `0x00DF6DF0` | `0x00DF6CB0` | `0x00DF6C90` | `0x00DF7080`, D+`0x328` |
| FogClip | `0x00DF7230` | `0x00DF77E0` | `0x00DF71A0` | `0x00DF7120` | `0x00DF7110` | `0x00DF7860`, D+`0x64` |

CrossFadeClip slots 2, 3 and 4 (`0x00DEFDA0`, `0x00DEFDB0`, `0x00DEFDC0`) and
LatitudeClip slot 3 (`0x00DF0CD0`) are jumps to the base methods. Except where
a section below says otherwise, slot 8 returns `u32(D+0x10)`, the end tick.
SwitchCameraClip keeps the base slot 8 `0x00A21080`, so its end is its start.
None of these bodies calls slot 12 or slot 18 on its own object, so none holds
a phase or aborts itself.

## Listener sections

STATIC. The clips take the listener in holder slot 6, which in a cut is
[RaptureCutPostEffectListener](cutscene-runtime-owners.md#clip-listener-set),
table `0x00FBE974`. A getter returns an address in P. A setter stores a block
there. `0x00A5AF60` receives P and a section mask and applies the marked
sections to the engine.

| Clip | Getter slot | Setter slot | P offset | Mask |
| --- | --- | --- | --- | ---: |
| LatitudeClip | 8 `0x0063E8E0` | 9 `0x0063EB90` | `+0x00` | `0x1` |
| GlareClip | 10 `0x0063E8F0` | 11 `0x0063EBE0` | `+0x120` | `0x2` |
| ColorCorrectionClip | 14 `0x0063E910` | 15 `0x0063ED00` | `+0x160` | `0x8` |
| LUTColorCorrectionClip | 22 `0x0063E950` | 23 `0x0063EF00` | `+0x1C0` | `0x10` |
| BlurClip | 16 `0x0063E920` | 17 `0x0063EDB0` | `+0x4F0` | `0x20` |
| VolumetricLightClip | 20 `0x0063E940` | 21 `0x0063EE90` | `+0x5B0` | `0x80` |
| FogClip | 24 `0x0063E960` | 25 `0x0063EF70` | `+0x630` | `0x200` |

The setters of Glare, ColorCorrection, LUTColorCorrection, Blur and
VolumetricLight share one rule. The block is always stored in P. The byte at
block +0 is the enable.

- Nonzero enable: the setter calls `0x00A5AF60` with the mask, copies the block
  to the [override layer](post-effect-chain.md#the-two-layers) of the scene and
  sets the mask bit at screen environment controller +`0x2C`.
- Zero enable: the setter does not apply P. It calls `0x00832B40`, which
  reaches `0x0060E3E0`. That routine clears the mask bit at controller +`0x2C`,
  sets the bit of value 8 in the byte at controller +`0x86` and clears the byte
  at +`0x83`.

A zero enable therefore releases the override instead of drawing with the
filter forced off. INFERRED: the weather layer then supplies the section again.

The Latitude setter has no enable. It always applies mask 1 and sets the
override bit, and no slot of LatitudeClip releases it.

## Curve form

STATIC. Glare, Latitude, Blur, ColorCorrection, VolumetricLight,
LUTColorCorrection and Fog can take values from a curve in place of the
constants. The index field is a u16. `0x00A20090` returns the scheduler
`@FCURVE` entry for it, whose size is at +`0x10` and data at +`0x20`.
`0x00A2D1B0` loads that data with the type literal `fcr` (`0x01135368`).
Begin finds a named group and takes channels of it by name through `0x00810FE0`.
The names are `tx`, `ty`, `tz`, `rx`, `ry` and `rz`, reached through the
pointers at `0x01097E24` to `0x01097E38`.

Update divides the elapsed ticks of slot 9 by the ticks per frame from
`0x00A1FFC0` and passes the quotient as a float to virtual +`0x0C` of each
channel. The result is not rounded to a whole frame. Slot 4 deletes the curve
object.

OBSERVED. All 277 installed curve records of Glare, Latitude, Blur,
ColorCorrection and Fog ([installed use](#installed-use)) name a valid `.fcr` entry with an `SEDBmtb`
body that contains every group name listed for the class below.

## GlareClip

STATIC. Begin `0x00DF0AB0`, curve update `0x00DF08F0`. The block has 0x1C bytes.
The fields join the threshold, brightness and saturation of the
[glare page](screen-env-glare-latitude.md).

| Offset | Width | Use |
| --- | --- | --- |
| `+0x10` | u32 | end tick |
| `+0x14` | u8 | enable |
| `+0x15` | u8 | nonzero selects the curve form |
| `+0x16`, `+0x17`, `+0x18` | u8 each | presence of threshold, brightness, saturation |
| `+0x19` | u8 | presence of the type |
| `+0x1A` | s8 | type, block +4 |
| `+0x20` | f32 | constant form: threshold, block +8 |
| `+0x24` | f32 | constant form: brightness, block +`0x0C` |
| `+0x28` | f32 | constant form: saturation, block +`0x10` |
| `+0x20` | u16 | curve form: index, group `Glare` (`0x0113730C`), `tx`, `ty`, `tz` for the same three |

Begin starts from the current block, so a field whose presence byte is zero
keeps its value. With enable zero, begin writes enable 0. Slot 3 writes the
current block back with enable 0 only when both `u8(D+0x14)` and `u8(D+0x15)`
are nonzero. A constant record leaves its values in force after it ends. The
two words at `+0x2C` and `+0x30` are not read by these methods.

## LatitudeClip

STATIC. Begin `0x00DF0EB0`, curve update `0x00DF0D40`.

| Offset | Width | Use |
| --- | --- | --- |
| `+0x10` | u32 | end tick |
| `+0x14` | u8 | nonzero selects the curve form |
| `+0x15`, `+0x16` | u8 each | presence of minimum and maximum |
| `+0x1C` | f32 | constant form: minimum, P+0 |
| `+0x20` | f32 | constant form: maximum, P+4 |
| `+0x1C` | u16 | curve form: index, group `Latitude` (`0x01137484`) |

The curve channels are `tz` for the minimum and `rx` for the maximum, not `tx`
and `ty`.

## BlurClip

STATIC. Begin `0x00DF2AC0`, curve update `0x00DF28E0`.

| Offset | Width | Use |
| --- | --- | --- |
| `+0x10` | u32 | end tick |
| `+0x14` | u8 | enable |
| `+0x15` | u8 | nonzero selects the curve form |
| `+0x16` to `+0x1C` | 7 u8 | presence of the seven values, in order |
| `+0x20`, `+0x24` | f32 | constant form: block +`0x10`, +`0x14` |
| `+0x28` | f32 | constant form: block +`0x20` |
| `+0x2C` to `+0x38` | 4 f32 | constant form: block +`0x30` to +`0x3C` |
| `+0x20` | u16 | curve form: index |

In the curve form group `BlurPos` (`0x01138040`) supplies `tx` and `ty` to
block +`0x10` and +`0x14` and `tz` to +`0x20`. Group `BlurColor`
(`0x01138034`) supplies `tx`, `ty`, `tz`, `rx` to +`0x30` to +`0x3C`. INFERRED
from those names: the first two are a position and the last four are a color.
Slot 3 writes enable 0 only when `u8(D+0x14)` and `u8(D+0x15)` are nonzero.

## ColorCorrectionClip

STATIC. Begin `0x00DF30B0`, curve update `0x00DF2ED0`. `u32(D+0x14)` holds
flags. Bit 0 is the enable and bit 1 selects the curve form.

| Offset | Width | Flag bit | Block |
| --- | --- | --- | --- |
| `+0x10` | u32 | none | end tick |
| `+0x14` | u32 | bit 11 is the value | byte +`0x30` |
| `+0x18` | s8 | none | dword +`0x34` |
| `+0x1C`, `+0x20`, `+0x24` | f32 | 4, 5, 6 | +`0x10`, +`0x14`, +`0x18` |
| `+0x28`, `+0x2C` | f32 | 7, 8 | +`0x20`, +`0x24` |
| `+0x30`, `+0x34` | f32 | 9, 10 | +`0x28`, +`0x2C` |
| `+0x38`, `+0x3C` | f32 | 12, 13 | +`0x40`, +`0x44` |
| `+0x40` | f32 | 14 | +`0x50` |
| `+0x1C` | u16 | curve form | index |

The byte at block +`0x30` and the dword at +`0x34` are written only when bit 0
is set. Apply passes them through `0x00A57710` and `0x00A576A0` to the filter
bytes at +`0x48` and dword at +`0x38` (`0x00C4CBD0`, `0x00C4CB60`).

The curve groups follow the same order.

| Group | Channels | Block |
| --- | --- | --- |
| `ColorBalance` (`0x011381C8`) | `tx`, `ty`, `tz`, `rx`, `ry` | +`0x10`, +`0x14`, +`0x18`, +`0x20`, +`0x24` |
| `Noise` (`0x011381C0`) | `tx`, `ty` | +`0x28`, +`0x2C` |
| `Vignetting` (`0x011381B4`) | `tx`, `ty`, `tz` | +`0x40`, +`0x44`, +`0x50` |

Slot 3 writes enable 0 only when flag bits 0 and 1 are both set.

## VolumetricLightClip

STATIC. Begin `0x00DF3950`, curve update `0x00DF36B0`. `u32(D+0x14)` holds
flags. Bit 0 is the enable, bit 1 selects the curve form and the bit in the
table is the presence of the field. The block fields are described under
[volumetric light](post-effect-chain.md#volumetric-light).

These five fields are read in both forms when the enable is set.

| Offset | Width | Bit | Block |
| --- | --- | ---: | --- |
| `+0x18` | s8 | 5 | dword +`0x60` |
| `+0x19` | s8 | 11 | +`0x64` |
| `+0x1C` | f32 | 8 | +`0x0C` |
| `+0x20` | f32 | 10 | +`0x14` |
| `+0x24` | f32 | 20 | +`0x20` |

The rest are f32 constants. In the curve form `u16(D+0x28)` is the index and
the channel in the last column supplies the field.

| Offset | Bit | Block | Curve group and channel |
| --- | ---: | --- | --- |
| `+0x28` | 4 | +`0x18` | `VolumetricLight` `tx` |
| `+0x2C` | 6 | +`0x04` | `VolumetricLight` `ty` |
| `+0x30` | 7 | +`0x08` | `VolumetricLight` `tz` |
| `+0x34` | 9 | +`0x10` | `VolumetricLight` `rx` |
| `+0x38` | 12 | +`0x68` | `VolumetricLight` `ry` |
| `+0x3C`, `+0x40`, `+0x44` | 13, 14, 15 | +`0x30`, +`0x34`, +`0x38` | `SunColor` `tx`, `ty`, `tz` |
| `+0x48`, `+0x4C`, `+0x50` | 16, 17, 18 | +`0x40`, +`0x44`, +`0x48` | `SunColor` `rx`, `ry`, `rz` |
| `+0x54` | 19 | +`0x1C` | `SunArea` `tx` |
| `+0x58` | 21 | +`0x24` | `SunArea` `ty` |
| `+0x5C`, `+0x60`, `+0x64` | 22, 23, 24 | +`0x50`, +`0x54`, +`0x58` | `SunPosition` `tx`, `ty`, `tz` |

The group literals are at `0x01138364`, `0x01138358`, `0x01138350` and
`0x01138344`. Slot 3 writes enable 0 only when flag bits 0 and 1 are both set.

## LUTColorCorrectionClip

STATIC. Begin `0x00DF6E70` tests the byte at class key entry +4, the
[key entry byte](cut-scheduler-clip-payloads.md#class-key-entry).

| Offset, key byte 1 or more | Offset, key byte 0 | Width | Use |
| --- | --- | --- | --- |
| `+0x10` | none | u32 | end tick. With key byte 0 slot 8 returns the start tick |
| `+0x14` | `+0x10` | u8 | enable |
| `+0x18` | `+0x14` | 0x300 bytes | table, copied to block +1 (P+`0x1C1`) when the enable is nonzero |
| `+0x318` | none | u8 | bit 0 selects the curve form |
| `+0x31C` | none | u16 | curve index, group `LutCC` (`0x01139A2C`), `tx`, `ty`, `tz` |

Begin stores the three channels at clip +`0x40` to +`0x48`. Update
`0x00DF6D70` calls slot 9 and `0x00A1FFC0` and drops both results. It then reads
the block and writes it back unchanged. It never calls a channel, so a curve
would have no visible effect. Slot 3 writes enable 0 only when the key byte is
at least 1, `u8(D+0x14)` is nonzero and bit 0 of `u8(D+0x318)` is set.

## FogClip

STATIC. Begin `0x00DF7230`. `u32(D+0x14)` holds flags. Bit 0 is the enable and
bit 1 selects the curve form.

| Offset | Width | Use |
| --- | --- | --- |
| `+0x10` | u32 | end tick |
| `+0x18` | s8 | layer count, block +0 |
| `+0x1C` to `+0x28` | 4 f32 | flag bits 2 to 5, block +4 to +`0x10` |
| `+0x34` | u16 | curve form: index |
| `+0x34` + `0x30` * i | 0x30 bytes | constant form: layer entry i |

The constant loop stops at eight layers (`0x00DF7400`). The curve update loop
(`0x00DF7532` to `0x00DF77A5`) has no such limit. The block has 0x194
bytes and its layer i starts at block +`0x14` + `0x30` * i. Meanings are those
of the [fog block](weather-fog-parameters.md#drawenv-fog-block-v), whose entry
order the layer shares.

| Layer entry offset | Entry flag bits | Block layer offset | Fog block role | Curve group |
| --- | --- | --- | --- | --- |
| `+0x00` | flags u32 | none | none | none |
| `+0x04` to `+0x0C` | 0 to 2 | +`0x10` to +`0x18` | start, end, exponent | first, `tx`, `ty`, `tz` |
| `+0x10` to `+0x1C` | 3 to 6 | +`0x00` to +`0x0C` | color and alpha | second, `tx`, `ty`, `tz`, `rx` |
| `+0x20` to `+0x2C` | 7 to 10 | +`0x20` to +`0x2C` | direction and angular weight | third, `tx`, `ty`, `tz`, `rx` |

The clip does not write block layer +`0x1C`.

The curve update `0x00DF74B0` starts from the current block. It finds the group
`Root` (`0x0109D2E0`), adds 2 to its index and then takes three groups per
layer and skips one. OBSERVED: the installed curves name them `FogDistance00`,
`FogColor00` and `FogDirection00`, after a group `FOG00`.

Two details of the curve form follow from the instructions.

- The update tests bits 0 to 10 of `u32(D+0x14)` as the channel gates (for
  example `0x00DF7716`, `0x00DF7748` and `0x00DF777A` for bits 8 to 10). That
  is the word whose bits 0 and 1 are the enable and the curve switch. All
  installed curve records hold `0x7F`, so the direction group is never
  evaluated.
- Begin passes slot 25 a stack block in which only the count and the four
  floats are stored. The layer fields are not initialised. The first update
  then replaces the distance and color fields. INFERRED: the direction fields
  keep the leftover values, without effect for one layer because the
  [layer blend](weather-fog-parameters.md#layer-blend-v) passes a single entry
  through.

Listener slot 25 copies the block to P+`0x630` with `0x0061F5E0` and calls
listener slot 7 with mask `0x200`. That path reaches `0x00C49E10`, which fills
the context block at +`0x34C`. With a nonzero enable it stores 0 in the
[fog block source byte](weather-fog-parameters.md#fog-block-source-byte)
`0x01308D28`. A positive count then copies the block to the override layer
through `0x00610950`, and a count of zero releases mask `0x200`. With a zero
enable it stores 1 in the byte and releases mask `0x200`.

When flag bit 0 is clear, begin calls slot 25 with count 0 and enable 0. Slot 3
calls slot 25 with enable 0 only when flag bits 0 and 1 are both set. The block
it passes is an uninitialised stack buffer (`0x00DF71A4` to `0x00DF71DE`), so P
keeps leftover bytes while the source byte selects the DrawEnv block.

Flag bit 6 goes to listener slot 26 (`0x00A098F0`) when bit 0 is set. It
reaches `0x00C483E0`, which stores the byte at context +`0x4E5`. The byte is
read through `0x00C483F0` at `0x00C22B0E`, `0x00C22EFA` and `0x00C2304F`. No
slot of the clip resets it.

## CrossFadeClip

STATIC. Begin `0x00DEFE20`. The fade length is slot 8 minus slot 7 in ticks.

| Offset | Width | Use |
| --- | --- | --- |
| `+0x03` | u8 | actor ordinal, passed on and not used by the listener |
| `+0x10` | u32 | end tick |
| `+0x14` | u8 | 1 selects the camera form |
| `+0x16` | s16 | camera form: index of the target clip, `0x00A1FFB0` |

The plain form calls listener slot 3 `0x00A09800`, which starts the
[cross fade object](post-effect-chain.md#cross-fade) through `0x00A5AC20` with
an empty camera name. The camera form accepts a target whose class name is
`LocalCameraClip` (`0x0109B804`, camera name at clip +`0x48`) or `CameraClip`
(`0x0109B7F8`, name at clip +`0x44`). It passes the name to listener slot 1
`0x00A09890`. Both reach `0x00A5AAD0`, which divides the ticks by 300,000.0
(`0x00F67020`) to get seconds and starts the alpha at 1.0 with a target of 0.0.
`0x00A5A2E0` then copies the values of the named camera, or of the current one
when the name is empty, into a camera called `CrossFadeCamera` (`0x012EFCE0`).

An index outside the clip list yields zero (`0x00A21430`). A missing target
logs the string at `0x01136F54` and a target of another class logs
`[WARNING] I get fake camera clip for crossfade` (`0x01136F88`). Both cases
then run the plain form. The clip restores nothing when it ends.

## SwitchCameraClip

STATIC. Begin `0x00DF11D0` reads `s16(D+0x10)` as a clip index and resolves it
with `0x00A1FFB0`. A LocalCameraClip target runs `0x00A0BED0` and a CameraClip
target runs `0x00A0A8A0`. Any other class or a missing clip does nothing.

Each routine takes holder slot 1, the RaptureCutCameraListener (table
`0x01037A2C`). It asks listener slot 3 (`0x00A05780`) for the camera by the name
the target clip holds. When a camera is returned it calls listener slot 13
(`0x00A06050`), which formats `[CAMERA ACTIVE] %s` (`0x01094670`) and hands the
camera name to virtual +`0x20` of the object that virtual +`0x0C` of its camera
manager returns. The clip has no update, writes no camera value itself and restores nothing.
INFERRED from the string: slot 13 makes the camera the active one.

## IndividualShadowClip

STATIC. Begin `0x00DF4020`. No curve form exists.

| Offset | Width | Use |
| --- | --- | --- |
| `+0x10` | u8 | nonzero makes slot 8 return the start tick |
| `+0x11`, `+0x14` | u8, f32 | listener slot 30 (`0x00A09960`) |
| `+0x12`, `+0x18` | u8, f32 | listener slot 31 (`0x00A099B0`) |
| `+0x13`, `+0x1C` | u8, f32 | listener slot 29 (`0x00A09910`) |
| `+0x20` | u32 | actor ordinal, resolved with `0x00A1FFA0` |
| `+0x24` | u32 | end tick when `u8(D+0x10)` is zero |

For each pair a nonzero byte sends 1.0 and a zero byte sends the float. The
listener takes the drawable of the bound actor and walks every model instance
(count at drawable +`0x368`, array at +`0x36C`, stride `0xB0`). The value ends
in one float per slot.

| Listener slot | Path | Final store |
| ---: | --- | --- |
| 30 | `0x00A096C0`, `0x00C3A7A0`, `0x00C33310` | `0x00C41690`, +`0x170` |
| 31 | `0x00A09710`, `0x00C3A830`, `0x00C33370` | `0x00C416B0`, +`0x174` |
| 29 | `0x00A09760`, `0x00C3A8C0`, `0x00C333D0` | `0x00C416D0`, +`0x178` |

Slot 3 `0x00DF40D0` sends 1.0 to all three. This is a fixed value and not the
value from before the clip. This path is separate from the shadow settings
section that the [light and shadow page](cut-scheduler-light-shadow-clips.md)
records for ShadowClip and ShadowDirectionClip.

## Base classes without a key

STATIC. No NUL-delimited literal `PointLightClip`, `SpotLightClip`,
`DirectionalLightClip`, `AmbientLightClip` or `EnvMapClip` exists in the image,
and none has a factory. Their constructors are called only by the `Lay`
classes.

| Class | Primary table | Constructor | Callers |
| --- | --- | --- | --- |
| PointLightClip | `0x0113A38C` | `0x00DFA730` | `0x00A8686F`, `0x00A86952` |
| SpotLightClip | `0x0113A2C4` | `0x00DFA700` | `0x00A8671F`, `0x00A86802` |
| DirectionalLightClip | `0x0113A454` | `0x00DFA760` | `0x00A869BF`, `0x00A86AA2` |
| AmbientLightClip | `0x0113A51C` | `0x00DFA7B0` | `0x00A86B0F`, `0x00A86BF2` |
| EnvMapClip | `0x0109650C` | `0x00A130E0` | `0x00A865B9` |

The four light constructors call the LightClip constructor `0x00A0CFB0`. Their
45-slot tables hold the same methods, except that AmbientLightClip slot 1
`0x00DFA7E0` is a jump to the shared begin `0x00A0D0B0`. The
[light curve page](weather-light-curve-container-shape.md) covers that begin.

EnvMapClip slot 8 (`0x00A862A0`) returns `u32(D+0x14)`. Its constructor reads a
target name at D+`0x18`, then directly after the terminator an s32 count and
that many pairs of an s32 key and a string, with no padding (`0x00A131CF` to
`0x00A1333C`). It keeps the pairs in the map at clip +`0x5C`. Begin
`0x00A12E80` rounds the clip end to a frame count and makes two map writes. It
first stores the first name at the first key plus that count (`0x00A12EFD` to
`0x00A12F0E`). Only then does it step back from the map end (`0x00A12F1F`,
`0x00A12F58`) and store the name of that last entry at its key minus the count.
When the first key plus the count is past the last authored key, the last entry
is the one just added, so the second write puts the first name back at the first
key and no entry before the first key is made. The update `0x00A13800` is described under
[cube object reference](zone-lighting-source-and-time-of-day.md#cube-object-reference).

## CameraResourceNode

STATIC. `CameraResourceNode` (table `0x010974DC`, 15 slots) does not call the
clip base constructor and has no factory in the clip registrar. It has two
constructors. `0x00A19890` allocates a buffer, copies the data and stores 0 at
+`0x50`. `0x00A19960` keeps a view of the caller data and stores 1 there. The
data pointer is at +`0x4C`. Its destructor is `0x00A197E0`. The camera resource
itself is covered by the [CCB page](cut-camera-ccb.md).

## Installed use

OBSERVED. The `client/cut` tree holds 689 schedulers with 222,491 clips. The
counts per class agree with the
[clip class census](cut-scheduler-clip-class-census.md).

| Class | Records | Bytes per record | Key byte | Form |
| --- | ---: | --- | ---: | --- |
| CrossFadeClip | 209 | 24 | 1 | 178 plain, 31 camera |
| GlareClip | 415 | 52 in 392, 36 in 23 | 1 | 392 constant, 23 curve |
| LatitudeClip | 291 | 36 in 267, 32 in 24 | 0 | 267 constant, 24 curve |
| BlurClip | 335 | 60 in 246, 36 in 89 | 0 | 246 constant, 89 curve |
| ColorCorrectionClip | 385 | 68 in 272, 32 in 113 | 0 | 272 constant, 113 curve |
| FogClip | 377 | 100 in 349, 56 in 28 | 0 | 349 constant, 28 curve |
| LUTColorCorrectionClip | 18 | 808 | 1 | no curve |
| VolumetricLightClip | 5 | 104 | 0 | no curve |
| SwitchCameraClip | 0 | none | none | none |
| IndividualShadowClip | 0 | none | none | none |

Record sizes agree with the code. Each constant size equals the end that slot
29 returns, and each curve size ends 4 bytes after the start of the index
field. In every constant record of Glare, Latitude, Blur, ColorCorrection, Fog,
LUTColorCorrection and VolumetricLight the end tick equals the start tick. In
every curve record and every CrossFadeClip it is later.

Further values:

- CrossFadeClip: of the 31 camera form records, 3 name a LocalCameraClip. The
  other 28 hold index 0, and clip 0 of their scheduler is a BindActorClip in 19,
  a RaptureBgSetupClip in 6 and one each of SetPosClip, RaptureGetPlatformClip
  and RaptureMapCollisionOnOffClip.
- GlareClip: the enable is 0 in 16. The type is 2 in 345, 0 in 37 and 1 in 33.
- LatitudeClip: constant minimums run from 0 to 0.15 and maximums from 0.35 to
  1.17.
- BlurClip: the enable is 1 in 142 of the 246 constant records and in 87 of the
  89 curve records.
- ColorCorrectionClip: the constant flags are `0x77F1` in 206, `0x77F0` in 60
  and `0x7FF1` in 6. The curve flags are `0x77F3` in 109 and `0x7FF3` in 4.
- FogClip: the constant flags are `0x7D` in 290 and `0x7C` in 59. Every record
  has one layer, and every constant layer has flags `0x7FF`.
- LUTColorCorrectionClip: the 15 enabled records hold the identity ramp, each
  value from 0 to 255 repeated for three channels. The 3 disabled records hold
  another table.
- VolumetricLightClip: 2 records are enabled and 3 are not.

A search of the `data` tree for the NUL-delimited names of these classes finds
no file. The same search of `client/chara`, `client/vfx`, `client/sqwt` and
`client/script` finds only ShadowOnOffClip, in 181 character action files with
one 20 byte record each. The [container layouts](acb-mcb-container-layouts.md)
and the [layout scheduler census](layout-scheduler-clips.md#installed-use) list
none of the ten keyed classes. A literal inside a compressed or encoded file
would not be found by this search.

## Open

- Which shader reads the floats at +`0x170`, +`0x174` and +`0x178` that
  IndividualShadowClip sets, and so what each one scales.
- The role of the block dword +`0x34` and byte +`0x30` of ColorCorrectionClip
  beyond the filter fields they reach.
- The visible effect of the fog byte at context +`0x4E5`.
- Which code samples the two cubes and the ratio that the EnvMapClip update
  stores.
- The meaning of the unread GlareClip words at `+0x2C` and `+0x30`. They hold
  1.0 and 1.0 in 391 installed records and 1.0 and 0.85 in one.
- Any live result. No target execution supports this page.

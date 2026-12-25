# Name plate layout and attachment

This note records what the retail 1.23b `NamePlate` class and its callers fix
about where a plate attaches, how the user offset enters, and which tests the
class holds. It answers four layout questions: text size, vertical anchor,
range and count, and overlap handling. Labels: STATIC means read from
instructions or data at the cited addresses. MEASURED means decoded from
identified installed carriers. INFERRED means a reading of static observations.
UNKNOWN marks unresolved questions.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, 1.23b `2012.09.19.0001`, 15996808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000` |
| Tools | Ghidra 12.1.4 disassembly, decompilation, string and cross-reference queries over the analyzed program, and raw byte reads of the cited data |
| Addresses | Absolute VAs at the image base |

Decompiler renderings are interpretations. Every claim below states the
instruction or data it rests on. The instruction ranges are `[0x006A28F0,
0x006A43F4)` for the `NamePlate` methods, `[0x005854E0, 0x0058563E)` for the
attachment selector and `[0x007F90BE, 0x007F91D2)` for the offset consumer.

The class is identified by RTTI. The vtable `0x00FCF98C` has 24 slots and the
dword before it, at `0x00FCF988`, points to the complete object locator
`0x0115B780`. Its type descriptor at `0x012BD7C8` names
`.?AVNamePlate@Char@Element@Main`. STATIC.

## Summary

| Question | Result | Tier |
|---|---|---|
| Text size | The form declares FontSize 24 on `TextBlock_PrimaryLabel`, in the [form attribute record](https://github.com/XIVLegacy/xivl-client-data/blob/758cf9ebf4edf6bbbf622cfe799b51c7eb99eabd/docs/sqwt-nameplate-primary-label.md). The [pointer hover setting](#pointer-hover-size) drives a transform on the whole standard form | Declared metadata (font size), STATIC and MEASURED (transform path) |
| Vertical anchor | The anchor is the model attachment point `EID_NAME`, or one of five state variants, selected by the state value | STATIC |
| User offset entry | The value `name_plate_offset / 100.0` enters the `+0x158` lane of a record that the producer combines with camera-derived vectors. Positive raises the plate, in world units, perpendicular to the line from the eye to the anchor. See [Offset setting](nameplate-range-and-overlap.md#offset-setting) | STATIC |
| Default offset | `name_plate_offset` defaults to 0 (`xivl-client-structs:docs/user-config-store-contract.md`, group 6 key 3) | STATIC |
| Attachment height in yalms | Two installed c001 providers give different local coordinates. The selected live position depends on the provider, current pose and skeleton placement | MEASURED (local coordinates), UNKNOWN (live height) |
| Range, count cap | No distance, depth or count test exists in the `NamePlate` methods | STATIC |
| Overlap handling | No overlap, collision or stacking test exists in the `NamePlate` methods | STATIC |
| Range, cap and overlap elsewhere | The plate is drawn as a child of its visible character and copies its fade alpha. No cap or overlap rule was found in the draw path. See [range, overlap and draw order](nameplate-range-and-overlap.md) | STATIC |
| Depth scaling of the glyph quads | The vertex program has no distance term. The matrix helper `0x007F9210` supplies the scale. See [Size on the screen](nameplate-range-and-overlap.md#size-on-the-screen) | STATIC |

## Attachment selector

The `CharaElement` state setter `0x00588BA0` stores the incoming state value at
`CharaElement+0xF4`. The first time `+0xF0` is `-1` it also stores the value
there and calls `0x005854E0`. The second call site `0x0058E395` is the arm of
local event `0x53`, whose
[senders](nameplate-range-and-overlap.md#state-value-91) supply the state byte.
`0x005854E0` bounds its argument by `cmp eax, 0x5B` at `0x00585508`, reads a
byte class from the 92-byte table at `0x00585658`, and jumps through the
six-entry table at `0x00585640`. Each live arm loads one string, builds a
selector record on the stack and calls `NamePlate` vtable slot 9 through
`[CharaElement+0xBA0]` and `[vtable+0x24]` at `0x00585608`.

| Class | Arm | String and VA | State values |
|---:|---|---|---|
| 0 | `0x00585546` | `EID_NAME` (`0x00FA71BC`) | 0, 2, 14, 50, 51, 70, 81 |
| 1 | `0x0058551F` | `EID_NAME_GRD` (`0x00FA71AC`) | 1, 3, 12, 13 |
| 2 | `0x0058556D` | `EID_NAME_SIT` (`0x00FA71C8`) | 11 |
| 3 | `0x005855B5` | `EID_NAME_GB` (`0x00FA71E8`) when byte `CharaElement+0x269` is nonzero, otherwise `EID_NAME_CHO` (`0x00FA71F4`) | 15, 91 |
| 4 | `0x00585591` | `EID_NAME_CFT` (`0x00FA71D8`) | 30, 31, 32 |
| 5 | `0x0058560D` | no string and no slot 9 call, the selector is left unchanged | every other value up to `0x5B`, and every value above it |

Every arm continues into the tail at `0x0058560D`, which class 5 enters
directly. The tail calls `0x004D7310` on `[CharaElement+0x7C]` and, when that
returns an object, calls `0x004D6750` and then `0x00561DC0`. That is not a name
plate call and its role was not traced. UNKNOWN.

The table and the values come from reading the 92 bytes at `0x00585658` and the
24 bytes at `0x00585640`. STATIC. The suffixes are labels in the data and their
meanings are INFERRED: `GRD` ground, `SIT` sitting, `CFT` crafting and `CHO`
chocobo. The `GB` meaning is UNKNOWN. The mapping from a state value to its
gameplay name is not established here. The posture code accepts 91 beside the
mounted state 15, as [State value 91](nameplate-range-and-overlap.md#state-value-91)
records.

`NamePlate` slot 9 at `0x006A2930` copies the string into `NamePlate+0x13C`
and forwards it through `0x00548450` to `DrawingToolContext` slot 47
(`0x0055A5A0`). That slot copies at most 15 bytes into record `+0x388`, sets
record byte `+0x5A` bit `0x08`, and the cached-record publisher `0x0054E890`
submits it as operation `0x1E` with length `0x10`. The `WindowActor` receiver
of that operation is owned by
[the anchor producer](window-actor-anchor-producer.md#construction-and-lifecycle),
which resolves the selector against the actor's attachment helper. That helper
can select an eligible auxiliary actor, resolve the model path or take the
fallback described below. STATIC for the path.

Damage plates substitute the same `EID_NAME` default for an empty string
([damage-plate-numeric-presentation.md](../resource/damage-plate-numeric-presentation.md), kind 1 anchor).

## EID_NAME model record and world position

STATIC. The nameplate's ordinary CharaActor path can resolve a named
ElementId record. The admitted model lookup reaches Drawable
`+0x334`, its CharacterSkeletonNode. Drawable name lookup
`0x008DD880` tries the node's ElementId provider at `+0x0C` first
(`0x008DD8B7 -> 0x00A3EC50`). A hit returns the provider index
tagged with `0x01000000` at `0x008DD8F6`. On a provider miss it
tries the ordinary skeleton name lookup at `0x008DD8CE`, then the
provider key `CDevDefault` at `0x008DD8EC` when that provider exists.
The CharaActor helper tries its eligible auxiliary actors first
(`0x00854FB2 -> 0x0065BD70 -> 0x00846E00`), so this model path
requires the auxiliary search to miss.

The factory registration at `0x00A3C732..0x00A3C75D` associates
RES type `0x00656C62` with ElementIdResourceNodeFactory table
`0x01099F8C`. The native ElementIdResourceNode initialization at
`0x00A4686B..0x00A468A3` passes its backing payload to
ElementIdBinaryParser `0x00A46E30` and retains the parser at
node `+0x50`. For the selected `SEDBelb` version-3, endian-byte-zero shape,
the count is a little-endian u16 at member `+0x30`. The fixed array
starts at member `+0x40` with stride `0x20`. Record `+0x00`
and `+0x04` are member-relative offsets to the NUL-terminated
joint and attachment names respectively (`0x00A46D90`,
`0x00A46DD0`). Slot 0 `0x00A46CF0` scans attachment names in
ordinal order for exact equality. Record `+0x08..+0x13` is the
local XYZ float32 triple (`0x00A46F90`). The separate rotation
triples start immediately after the fixed array and have stride 12
(`0x00A46F5E..0x00A46F6A`, `0x00A47000`). These reads apply no
unit conversion to the translation.

### Installed c001 example

MEASURED. The selected files are under `client/chara/`. Validate
PWIB framing and select the physical RES directory rows below, then
read their type dwords from the containing view's RESOURCE_TYPE
member using the [PWIB directory framing](https://github.com/XIVLegacy/xivl-tools/blob/fd4c97d89eab3bbbf657021297e3d78156c63319/docs/formats/gtex-pwib.md#directory-and-type-selection).
Keep each nested view within its parent extent and check the fixed and
rotation arrays and both name scans against the typed member's extent.
Offsets are absolute in the named carrier. The two members have the
same typed layout with one exact `EID_NAME` row each.

| Carrier | Bytes | Carrier SHA-256 | Physical path | Member | Type cell | Payload range |
| --- | ---: | --- | --- | --- | --- | --- |
| `pc/c001/skl/0001` | 54672 | `d90a756fc1cba6f03bb8dc102b367feb905b5e57a00d209ff4fccddaa17cd031` | `[3,1,0]` | `F00\elementId` | `0xD2C0` | `[0x5B10,0x7D56)` |
| `pc/cmn/0001` | 113264 | `3f71c608e46d616e78883acd262190366085ef2bc587b8ae48cc4538f573c929` | `[3]` | `template\elementid\template_pc` | `0x19C48` | `[0xD20,0x2AE7)` |

The c001 model member has 139 records. Row 42 at file `0x6090`
selects joint `n_root` and translation
`(0, 2.119999885559082, 0)` in local coordinate units, with zero
rotation components at `0x6EA8`. The common template has 121
records. Row 42 at file `0x12A0` selects `n_root` and translation
`(0, 1.850000023841858, 0)`, with zero rotation components at
`0x1E78`. The c001 model's paired SKL member is physical path
`[3,0]`. Its joint 0 is `n_root`, with parent `-1` and identity
constructor-pose inputs. This pins the authored starting pose only.

STATIC. The [appearance slots](appearance-resource-slots.md#bank-numbers)
request `cmn/0001` as bank 0 and model `skl/0001` as bank 1.
The [ordinary root pack](body-resource-inputs.md#packing-count-and-exact-model-call)
passes retained roots in bank order. The ResourceFinder walks that
array forward at `0x00C52532..0x00C52543` and appends accepted
ElementId nodes to its `+0x64` vector at `0x00C52688..0x00C52697`,
through metadata test `0x00C515F0` and append `0x00858140`.
The ordinary merge loader visits this vector backwards
(`0x00C50920..0x00C509DC`) and places each parser from
`0x00A468F0` in the first free compositor slot. The search at
`0x00C51C20` walks the contiguous provider slots forward and returns
the first nonnegative match, adding the row counts of preceding
providers. The compositor has 16 provider slots. Thus when both named providers are admitted into the
compositor with valid backing, the c001 model's row takes precedence
over the common row. An auxiliary actor or a later-collected provider
can supply an earlier match. Actual retained roots and the live winner
remain unresolved.

### Installed player rigs and m502

MEASURED. A bounded Python read of the installed skeleton carriers under
`client/chara/` applies the same PWIB and ElementId checks as the c001
example. The physical path selects `F00\elementId` by the `0x00656C62` type
word. The offsets in the table are absolute in the carrier. Local Y is
recorded as the exact binary32 word.

| Carrier | Bytes | Carrier SHA-256 | ELB path | Payload range | Type cell | Records | Exact row | Local Y bits | Rotation offset |
| --- | ---: | --- | --- | --- | --- | ---: | --- | --- | --- |
| `pc/c002/skl/0001` | 51280 | `527f5a0ef7453e1248ca2fd523fd5f6a1473ba23a3cf75800a073418fcfce599` | `[3,1,0]` | `[0x5b10,0x6cd0)` | `0xc580` | 71 | 42 at `0x6090` | `0x3ffae148` | `0x6628` |
| `pc/c003/skl/0001` | 51824 | `c24dd9910fb054095e26e980732b601ad54d3a01cabb964ef349950e990e8ef2` | `[3,1,0]` | `[0x5c80,0x6e40)` | `0xc7a0` | 71 | 42 at `0x6200` | `0x401851ec` | `0x6798` |
| `pc/c004/skl/0001` | 51392 | `d297880a92ac6d137be12baa1eeb3ceb94060b105731f4376731799a8f4ab5e3` | `[3,1,0]` | `[0x5c80,0x6e40)` | `0xc5f0` | 71 | 42 at `0x6200` | `0x40100000` | `0x6798` |
| `pc/c005/skl/0001` | 51424 | `04416e95fdec41ccb76ddf31f7b0dc598f44f53b9ccf0011033f669f73ef8793` | `[3,1,0]` | `[0x5c80,0x6e40)` | `0xc610` | 71 | 42 at `0x6200` | `0x3fa00000` | `0x6798` |
| `pc/c006/skl/0001` | 51424 | `3cd2cc48950a021f2a76543b687c70d26570b5f4f79142af411e54a08b0c354e` | `[3,1,0]` | `[0x5c80,0x6e40)` | `0xc610` | 71 | 42 at `0x6200` | `0x3fa00000` | `0x6798` |
| `pc/c007/skl/0001` | 51456 | `8558b8e65e778c6239146d78071fc847c0434b2f60ad8d88308bfbd87fccbf92` | `[3,1,0]` | `[0x5b10,0x6cd0)` | `0xc630` | 71 | 42 at `0x6090` | `0x402b851f` | `0x6628` |
| `pc/c008/skl/0001` | 53328 | `46d7a983e8be4215d2ea6d33cf7fa99d73ad61beda75df7c08a5c794d9826c06` | `[3,1,0]` | `[0x6310,0x74d0)` | `0xcd80` | 71 | 42 at `0x6890` | `0x3ff1eb85` | `0x6e28` |
| `pc/c009/skl/0001` | 50432 | `5a33c61b6acf8bb1ae54f2a5be2ff673e8f6c39965ce048fc86e6dcc6fb64e6f` | `[3,1,0]` | `[0x5b10,0x6cd0)` | `0xc230` | 71 | 42 at `0x6090` | `0x4007ae14` | `0x6628` |
| `pc/c010/skl/0001` | 50064 | `633736c748e1c53ececef77f93306ec7ea7d93d1b9034de40f02b26022bab70c` | `[0,1,0]` | `[0x4900,0x59c4)` | `0xb180` | 67 | 42 at `0x4e80` | `0x40100000` | `0x5398` |
| `mon/m502/skl/0001` | 15648 | `05e6f780e241329cdab0c17026f6dfc19e76e94679a63c0eb9880a8828e77c3e` | `[3,1,0]` | `[0x1b60,0x28ae)` | `0x2bd0` | 53 | 9 at `0x1cc0` | `0x3f266666` | `0x22ac` |

Each named member contains one exact `EID_NAME`. All ten player rows use
ordinal 42. The m502 row uses ordinal 9. Every measured row names `n_root`,
with zero local X and Z and zero rotation. The paired `SEDBSKL ` member
has `n_root` as joint 0 with parent -1. The SKL path is `[3,0]` for c002
through c009 and m502, and `[0,0]` for c010. The m502 SKL occupies
`[0x01c0,0x1acc)`. Its containing RES has no RESOURCE_TYPE member, and
its `SEDBSKL ` signature and joint table identify it directly.

These records establish the model-space input for the measured carriers.
Provider precedence, animated point placement, mounted states and the
first displayed position still depend on the active actor and context.

### From joint space to the nameplate input

STATIC. CharacterSkeletonNode construction retains the compositor
at `+0x0C` and stores the signed-short remap allocation at `+0x14`
(`0x00A3EAD0`, store and null check at `0x00A3EB34..0x00A3EB39`).
When allocation succeeds, it looks up each provider row's joint name
in the constructed skeleton at `0x00A3EB4A..0x00A3EB5F`, storing
joint zero on a name miss. The tagged matrix path at
`0x006693C9..0x006693DE` clears the tag. `0x00669340` checks the
node, provider and index against the provider count before calling
`0x00A3EC70`. The remap read at `0x00A3EC83..0x00A3EC86` requires
the populated allocation. With an initialized skeleton and populated
remap, this path performs three steps.

1. The remap selects the current joint output at
   `[skeleton+0x44] + 0xA0 * joint`. Call `0x00A3EC9F` composes
   that output with the skeleton matrix at its first four rows.
   The checked Drawable update paths `0x00C39B20` and `0x00C39B70`
   supply these rows from Drawable `+0x30` through `0x007DD5B0` at
   `0x00C39B46` and `0x00C39B96`.
2. Provider slots `+0x10` and `+0x14` at `0x00A3ECB2` and
   `0x00A3ECF7` supply the local translation and rotation. The
   rotation builder at `0x00A3ED38` and fourth-row replacement at
   `0x00A3ED6B` build the local matrix. Call `0x00A3ED70`
   composes it with the first result.
3. Scene actor method `0x007CCFF0` returns the resulting fourth
   row at `0x007CD03B..0x007CD043`. This is the raw primary target
   supplied to the [WindowActor producer](window-actor-anchor-producer.md#target-production).

INFERRED from the row-vector multiplication at `0x0061D050`.
The matrix product is `M_attachment * M_joint * M_skeleton`.
The raw target is its translation row. For an admitted c001 model
row with its authored identity root pose, a populated remap
and an initialized skeleton matrix, the corresponding point is
`(0, 2.119999885559082, 0, 1) * M_skeleton`. Live animation,
actor placement and scale can affect it through the matrix inputs.
A failed tagged matrix check returns the Drawable matrix through
`0x00669357`. A negative attachment lookup instead takes actor
slot `+0x88` at `0x007CD018`. The optional second-actor target,
retention filters and configured offset follow the raw primary target.
These observations establish the selected local coordinates and
native transform path. They leave the live selected model, pose,
filter and projected plate position unresolved.

## Offset setting

`NamePlate` slot 13 at `0x006A3560` ends with a cache test. At `0x006A39F0` it
calls `0x004B5230`, which pushes `(0, 3, 6)` into `0x00443E40`. That is user
config group 6 key 3, `name_plate_offset`, range -30 to 30, default 0
(`xivl-client-structs:docs/user-config-store-contract.md`). When the signed
byte differs from the cache at `NamePlate+0xF1` the slot stores the new value
and builds a four-float vector at `0x006A3A1F..0x006A3A4B`. Its x and z lanes are
zero, its y lane is the signed byte divided by 100.0 and narrowed to a float
(`cvtsd2ss` at `0x006A3A40`), and its w lane is 1.0f loaded at `0x006A3A38`.

The divisor is the double at `0x00F55AD0`, which reads `0x4059000000000000`,
that is 100.0. The `w` lane is the float at `0x00F54F70`, 1.0f. The vector goes
through `0x005484D0` to `DrawingToolContext` slot 48 (`0x0055A5F0`), which
copies 16 bytes into record `+0x398` and sets byte `+0x5A` bit `0x10`. The
publisher `0x0054E890` submits the 16 bytes at record `+0x398` as operation
`0x1F`, through the helper `0x0054B0D0`. The `WindowActor` receiver slot 157 (`0x007FA2B0`)
stores operation `0x1F` into `WindowActor+0x154..+0x163`.

In the producer `0x007F8D20`, the instructions at `0x007F90BE..0x007F90DC`
multiply the `+0x158` lane by one normalized four-lane vector, multiply the
`+0x154` lane by another, subtract the first product from the second and store
the result at `+0x164`. `0x007F9136..0x007F917A` then adds `+0x164` to the
filtered anchor at `+0x190`, as the anchor producer page records. Thus the value
`setting / 100.0` enters the `+0x158` lane before the camera-derived vectors are
applied. STATIC. The
[offset rule](nameplate-range-and-overlap.md#offset-setting) gives the two
vectors, the direction and the sign. The setting spans -0.30 to +0.30
world units, and the anchor producer page's capture saw `+0x164` equal to zero, which matches the
default 0.

## Pointer hover size

STATIC. In the [hover pick](../net/target-cycle-and-pick.md#hover),
`TargetElement` slot 6 stores predicate kind 2 at `0x0056435E` and
calls `0x004DA510` at `0x00564385` with the latest pointer coordinates.
This is the same actor pick used for a click. It tests the model rectangle
then the optional nameplate rectangle. A hit on either uses the model
rectangle's depth to rank the actor. The hover path applies its own gates after
the pick, including the final Boolean from `0x0090ED70` at `0x005643E0`.
When the gated identity changes, it stores it at `0x012BD77C`
(`0x00564401`) and `TargetElement+0xCC` (`0x00564410`). The cleared
identity is `0xC0000000`. A click or an existing selected target is not
required for this write.

NamePlate slot 13 `0x006A3560` calls `0x004B5380` at `0x006A35BD`.
The getter calls `0x00443E40` at `0x004B5386` with native group 6,
key 13 and fallback 0. It returns whether the value is nonzero.
This is `name_plate_target_mouse_over`, Lua group 7 key 14, default 0.
See the [user config store](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/user-config-store-contract.md#group-6-lua-group-7).
At `0x006A35CA..0x006A35E0` the update checks that the getter is
true and the identity returned by `0x004D6750` for the actor equals
`0x012BD77C`. It compares this Boolean with bit 1 of `NamePlate+0xC0`
at `0x006A35E2..0x006A35EF`. A change to true selects UTF-16 literal
`RaptureCommands.SizeUp` at `0x00FCF71C`. A change to false selects
`RaptureCommands.SizeNormal` at `0x00FCF6E4`. The call at `0x006A3628`
enters `0x006A2D50`, which requires a form in `NamePlate+0x194` and a
successful command lookup at `0x006A2D8C -> 0x00928280`. It then calls
the command virtual at `+0x08` on the form's `+0xB4` interface
(`0x006A2DC2..0x006A2DCD`). The update stores the new bit at
`0x006A364C` after the helper returns, regardless of its result.

The first shared form load in constructor `0x006A3C00` passes UTF-16
path `\system\ingame\NamePlateWidget.form` (`0x00FCF518`) through
`0x006A3D7B..0x006A3D9A`. The shared reader feeds `0x0096B3C0` at
`0x006A3E09`. The constructor then copies the instantiated form from
`NamePlate+0x120` to `+0x194` at `0x006A3E1A..0x006A3E29`.

### Standard form triggers

MEASURED. Preserve the exact basename and use the [SQEX form recipe](https://github.com/XIVLegacy/xivl-client-data/blob/758cf9ebf4edf6bbbf622cfe799b51c7eb99eabd/docs/sqwt-nameplate-primary-label.md#reproduction-recipe).
For each file verify the eight-byte SQEX signature, decrypt the body
with `xivl-tools:tools/blowfish.py`, require byte-exact re-encryption,
decode strict UTF-8 and parse the namespace-qualified XML. Paths below
are relative to `client/sqwt`.

| Path | Carrier bytes and SHA-256 | Decoded bytes and SHA-256 |
| --- | --- | --- |
| `system/ingame/NamePlateWidget.form` | 4048, `9ac30efaee82d7045a5dfda9f0044d6090cb16b092415ff88ce3b1dee64d5c81` | 4040, `de6ca8942674c3d8a8e66e442b4237b2d317dcff47cbe57caedf690505c2649f` |
| `system/ingame/NamePlateWidget.tpl` | 7416, `c125a4bef26fb1d4db5cd61ce5c4044f05529345fd2a0ea3a50057b7ebefddd0` | 7408, `7491577ba473171ccc99e235a8c86fb981693ce5187b6d0df49faa81617c9afa` |

The form's `Window_NamePlateWidget` declares `RenderTransformOrigin`
`0.5,0.5` on decoded line 1. The root merges the named template dictionary
at line 5, selects `ControlTemplate_Window` at line 10 and declares its
own empty `ScaleTransform` at lines 12-14. The [transform default and origin
rules](../resource/sqwt-render-transform.md#default-transform-of-an-element) supply
identity scale and a center at half of the rendered width and height.

Both commands occur in `ControlTemplate_Window`'s trigger collection
at decoded `.tpl` lines 84-105. Both storyboards address
`RenderTransform.ScaleX` and `RenderTransform.ScaleY`, with no
`Storyboard.TargetName` or `From` on any of the tracks.

| Command | Decoded lines | Tracks and actions in order |
| --- | --- | --- |
| `RaptureCommands.SizeUp` | 87-95 | Begin `SizeUp`, with both axes `To=1.6`, `Duration=0:0:0.2`, `FromAccelType=SpeedUp`, `ToAccelType=SlowDown`, and both strengths `0.8`. Stop `SizeNormal` |
| `RaptureCommands.SizeNormal` | 96-104 | Begin `SizeNormal`, with both axes `To=1` and omitted `Duration`. Stop `SizeUp` |

The [zero-span animation path](../resource/sqwt-keyframe-target-binding.md#storyboard-child-order-and-zero-span-writes)
supplies zero Duration when omitted. With successful setup and a resolved
target, its first admitted sample requests the endpoint on each axis.

INFERRED. When this template supplies the Window recipient and the
command and animation are admitted, hover scales the complete plate
about its center. Leaving the hovered actor or disabling the setting
requests identity scale. The separately decoded `NamePlateWidget.sd.form`
has neither the dictionary merge nor a Window transform or either
trigger. The result here concerns the standard form. The exact
first and last sampled visual frames remain UNKNOWN. The [cursor request
and result](../net/target-cycle-and-pick.md#cursor-request-and-result)
records the input producers and their remaining runtime conditions.

## What the NamePlate class does not test

The decoded range `[0x006A28F0, 0x006A43F4)` holds the 24 methods of the
vtable `0x00FCF98C` (slot 11 is `0x006A28F0`, the lowest) and the functions
around them, among them `0x006A2D50`,
`0x006A2E90`, `0x006A3380`, `0x006A3430`, `0x006A34B0`, `0x006A3C00` and
`0x006A4270`. In it:

- The floating-point arithmetic on geometry is one `divsd` at `0x006A3A23`, the
  offset division above. There is no `sqrtss`, `rsqrtss`, `mulss`, `addss`,
  `subss` or `divss`. No instruction forms a distance, a depth, an overlap or a
  screen extent. Three integer-to-float conversions remain. Two `cvtsi2ss` at
  `0x006A36A8` and `0x006A36C1` convert integers into the float argument of the
  setters `0x00967500` and `0x00966C00`, called on the object at `[ESI+0xC8]`,
  and a `cvttss2si` at `0x006A2E74` reads the float at `[owner+0x1AC]` back as
  an integer. They look like size or position setters of the label control and
  were not traced, so a layout role is UNKNOWN.
- The only float compares are the four `ucomisd` instructions at `0x006A393E`,
  `0x006A3968`, `0x006A3980` and `0x006A3998` between the four colour lanes
  at `NamePlate+0x78..+0x84` and their cache at `+0x98..+0xA4`.
- The float constants loaded from data are 36.0, 64.0 and 96.0 at `0x00FCF500`,
  `0x00FCF504` and `0x00FCF508` for the control-size slots `0x006A2C50` and
  `0x006A2E10`, the colour defaults 1.0f and 0.5f at `0x00F54F70` and
  `0x00F62F60` stored by `0x006A4150..0x006A4178`, the 100.0 above, and the
  1.0f at `0x00F54F70` loaded again at `0x006A3A38` (the vector w lane) and
  `0x006A3C3F` (the constructor `0x006A3C00`).
- The visibility selector `0x006A2E90` reads the per-kind switches through
  `0x004B5100..0x004B5360`. Those are config reads, not geometry. The kinds are
  the player, party, other, npc and enemy name and HP settings of the
  [user config store](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md).
  The [element selection page](nameplate-mode-selection.md) records which
  switches each actor takes.
- Slot 13 compares the owner `CharaElement` pointer with a lookup at
  `0x006A3823..0x006A3830`. The [hover comparison](#pointer-hover-size)
  tests one actor's identity. No method walks a list of plates or actors.
- Each plate is inline in its own `CharaElement` at `+0xBA0`, so the class has
  no pooled plate array that could carry a count cap.

The claim is limited to this range. The
[range and overlap page](nameplate-range-and-overlap.md) follows the scene actor
and the draw pass.

## Glyph submission

The accepted label consumer `0x00CA55A0` calls the quad builder `0x00CB9280`.
The decompiled body copies one three-float point, its first argument, into all
six vertices, derives the corner offsets of a rectangle from a second four-float
rect widened by the last float argument on the left and right, and derives
texture coordinates from a third rect divided by the texture extent. INFERRED
from the decompiler rendering: a glyph is a screen-sized rectangle around a
world point, which fits the anchor global `0x0130BBC4` of the anchor producer
page. The vertex program adds no distance term, and the depth scale comes from
the matrix helper, as [Size on the screen](nameplate-range-and-overlap.md#size-on-the-screen)
records.

## Boundaries

- The form attribute values are declared metadata of the extraction record and
  are not re-derived here.
- The selected local coordinates fix records in the measured carriers. Live height
  remains unresolved. Range, count, overlap and the offset unit are on the
  [range and overlap page](nameplate-range-and-overlap.md).
- A server cannot supply any of these values. They are client constants and
  model data.

## Reproduction

Open `ffxivgame.exe` and verify the size and hash above. Disassemble from
`0x005854E0`, `0x006A2930` and `0x006A3560` and follow the cited calls. Read the
byte tables `[0x00585640, 0x00585658)` as six little-endian dwords and
`[0x00585658, 0x005856B4)` as bytes, and read the strings at the listed VAs.
Read the double at `0x00F55AD0` and the float at `0x00F54F70`. Do not publish
executable bytes, decoded forms or instruction listings.

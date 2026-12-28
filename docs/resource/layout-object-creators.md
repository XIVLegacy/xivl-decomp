# Layout object creators, block tree and occluders

This page records which runtime class the layout engine builds for each
serialized object class, which fields of the remaining `lyb` classes the
client reads, how the block bounding-box tree is built, what the disable
lists refuse, and how layout occluders hide geometry.

## Binary and method

The input is retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
15996808 bytes, image base `0x00400000`. Addresses are VAs. Functions were read
as Capstone x86-32 disassembly of the file bytes. Vtables were named through
their RTTI locators. Slots count from 0. Node offsets are relative to the
serialized object. File counts come from all 287 installed MapLayout files,
parsed with Python `struct`. A node here is an entry of the payload's object
list, classed by the first path in its class chain.

Results are static. No statement here was observed in a running client. A
statement marked INFERRED combines observations. Everything else is a direct
reading of the cited instructions or data.

## Creators

The engine factory constructor `0x00A90FD0` registers 18 default creators
(`0x00A9116B..0x00A9171B`). The application constructor `0x00643800` calls it at
`0x00643832`, then replaces each entry. For every category it erases the old
creator through `0x00A90EF0` and inserts a `Rapture` creator through
`0x00A90F50`. It ends with 19 creators. The added one is Camera, which has no
engine default. The factory pointer is global `0x01365788`.

`0x00A90F50` keys the map by the category that creator slot 5 returns and
refuses a duplicate key. The category and class-path pairs are listed in
[creators and
categories](layout-named-points-and-instance-lookup.md#creators-and-categories).
The remaining columns are:

| Category | Class ID | Creator vtable | Create slot 1 | Allocation | Object constructor | Runtime class |
|---:|---:|---|---|---:|---|---|
| `0x01` | `0xB0B` | `0x0103C2B4` | `0x00837FB0` | `0x64` | `0x008D3E00` | `RaptureBGChipModelBaseObject` |
| `0x02` | `0xB91` | `0x0103C2E0` | `0x008381E0` | `0x64` | `0x008D3F20` | `RaptureBGPartsModelBaseObject` |
| `0x03` | `0xF8B` | `0x0103C3BC` | `0x00838BB0` | `0x4C` | `0x008D44A0` | `RaptureEnemyPathBaseObject` |
| `0x04` | `0xC65` | `0x0103C3E8` | `0x00838D50` | `0x4C` | `0x008D45A0` | `RaptureLightBaseObject` |
| `0x05` | `0x13E3` | `0x0103C46C` | `0x00839350` | `0x4C` | `0x008D48F0` | `RapturePositionMarkerBaseObject` |
| `0x06` | `0x9A5` | `0x0103C4C4` | `0x00839720` | `0x50` | `0x008D4AF0` | `RaptureSEBaseObject` |
| `0x07` | `0xEA3` | `0x0103C4F0` | `0x00839950` | `0x54` | `0x008D4BF0` | `RaptureTimeLineBaseObject` |
| `0x08` | `0x106F` | `0x0103C51C` | `0x00839B80` | `0x4C` | `0x008D4D40` | `RaptureTriggerBoxBaseObject` |
| `0x09` | `0x121F` | `0x0103C364` | `0x008387E0` | `0x4C` | `0x008D42A0` | `RaptureCollisionBoxBaseObject` |
| `0x0A` | `0x156F` | `0x0103C440` | `0x00839120` | `0x4C` | `0x008D47F0` | `RaptureOcclusionBaseObject` |
| `0x0B` | `0xFDD` | `0x0103C288` | `0x00837D80` | `0x54` | `0x008D3D00` | `RaptureAttributeBaseObject` |
| `0x0D` | `0xF87` | `0x0103C498` | `0x008394F0` | `0x4C` | `0x008D49F0` | `RaptureScreenEnvBaseObject` |
| `0x0E` | `0xF8F` | `0x0103C338` | `0x008385B0` | `0x64` | `0x008D41A0` | `RaptureCharacterBaseObject` |
| `0x0F` | `0xA5D` | `0x0103C574` | `0x00839F50` | `0x54` | `0x008D4EF0` | `RaptureVfxBaseObject` |
| `0x10` | `0xBAB` | `0x0103C414` | `0x00838F80` | `0x4C` | `0x008D46F0` | `RaptureNullBaseObject` |
| `0x11` | `0xD07` | `0x0103C30C` | `0x00838410` | `0x50` | `0x008D4090` | `RaptureCameraBaseObject` |
| `0x12` | `0xCFC` | `0x0103C548` | `0x00839DB0` | `0x4C` | `0x008D4E40` | `RaptureUnitTreeBaseObject` |
| `0x13` | `0x1149` | `0x0103C5A0` | `0x0083A180` | `0x70` | `0x008D5090` | `RaptureWindBaseObject` |
| `0x14` | `0x17CE` | `0x0103C390` | `0x00838A10` | `0x64` | `0x008D43A0` | `RaptureCubeMapBaseObject` |

`0x00A8B350` reads the class ID through `0x00A902B0`, resolves it to a category
through `0x00A90880`, and returns null when no creator accepts it
(`0x00A8B37A..0x00A8B384`). `0x00A90850` is the matching class-path lookup. What
happens to the created object is in [creation and
registration](draw-env-texture-binding-boundary.md#creation-registration-forwarding-and-loader-argument).

### Which nodes reach a creator

The definition walk `0x0064F490..0x0064F64B` tests each root child's class chain
with `0x00A90250`, in this order:

| Class in the chain | Site | Route |
|---|---|---|
| LaySettings | `0x0064F492` | Node kept at manager interface `+0x7C` |
| BaseObject | `0x0064F4BC` | Creator lookup by class ID |
| InstanceObject | `0x0064F4D4` | `0x00A8D0B0`, only when node byte `+0x14` bit 1 is set |
| UnitTree | `0x0064F547` | Creator lookup by class ID |
| DivideMap folder | `0x0064F580` | [Block registration](layout-block-activation.md#folder-registration) |
| BlockLink | `0x0064F5B8` | `0x0064E0A0` |
| SharedFolder | `0x0064F5D6` | `0x00A8D2B0` |
| DrawEnv | `0x0064F5FA` | Container at interface `+0xCC` |
| PRT binary array | `0x0064F621` | Sets bit `0x20` at interface `+0xD4` |

A chain that matches none of these has no branch.

An instance whose base object cannot be found or created is destroyed, and
`0x00A8D0B0` returns null (`0x00A8D106..0x00A8D123`).

## Fields of the remaining classes

The object constructors do not read the node. Base-object slot 8, `0x008D5570`,
returns the stored node pointer and later getters read through it.

### Wind

| Node field | Reader | Use |
|---|---|---|
| `+0x14` | `0x00AB5630`, `0x00AB5670`, `0x00AB56B0` | List of 12-byte entries |
| `+0x18` | `0x00AB5620` | Entry count |
| `+0x1C` | `0x00AB55F0` | Returned by slot 40. No caller was traced |
| `+0x20`, `+0x24` | `0x00AB5600`, `0x00AB5610` | Returned by slots 42 and 44. Used only when the entry count is 0 |

Entry dword 0 is a key into the layout's resource table, not a file name. Slot
9, `0x00AB5D50`, requests it with type token `btm` (`0x00AB5E14..0x00AB5E2A`,
token cell `0x010A2038`). Slots 41 and 43 return entry dwords `+4` and `+8`, the
payload offset and byte size of an embedded copy of the same `SEDBmtb` file.

`0x00AB58D0`, called by the resource setter `0x00AB5AA0` at `0x00AB5B44`, builds
the wind draw object from these fields. The object comes from slot 6 of the
[draw manager](#from-layout-object-to-occluder).

- For each entry it takes the loaded resource from wind slot 47 and passes it
  to draw object slot 3 (`0x00AB5970..0x00AB598B`).
- If that resource is null or refused, it passes entry dwords `+4` and `+8` to
  draw object slot 1. A null `+4` ends in a diagnostic
  (`0x00AB5991..0x00AB59BC`, `0x00AB59DA`).
- When the entry count is 0 it passes node `+0x20` and `+0x24` to draw object
  slot 2 instead. A null `+0x20` ends in the same diagnostic
  (`0x00AB5A07..0x00AB5A7D`).

The DrawEnv initializer looks up each wind reference and passes the DrawEnv
object to wind slot 51, `0x0061FF20`, which stores it at interface `+0x60`
(`0x00A822DD..0x00A82360`). A wind reference count above 1 takes a diagnostic
branch at `0x00A822E8`, and DrawEnv slot 29, `0x00A81A60`, asserts a count of at
most 1. That method sets the wind base vector to the instance rotation applied
to (0,0,1), times the instance scale (`0x00A817D0`).

All 197 retail nodes hold the string `0` at `+0x1C`, null at `+0x20` and 0 at
`+0x24`. The entry count is 4 on 171 nodes and 1 on 26. Every entry name has one
`btm` row in the layout's resource table. In 45 nodes, 162 of the 710 entries
also hold a nonzero `+4` and `+8`. Those embedded files are byte-identical to
the named resources. Example: the first entry of the node in layout `0x03E70009`
has offset 26064 and size 1067. The dwords are 0 in the other entries.

[Wind sway](wind-sway.md) owns the curve files and what the wind does to a
model.

### CubeMap

`RaptureCubeMapBaseObject` is built from the `EnvironmentMapDrawEnvObject`
class, not from the serialized `BaseObjects/CubeMap/CubeMapBaseObject`. The
latter has class ID `0xDAF`, which no registered creator accepts, and its class
path is absent from the executable. INFERRED: the 148 retail nodes of that
class produce no runtime object. Their `+0x0C` and `+0x10` are zero and their
`+0x14` string is empty.

### Light and LightSet

The light getters are described in
[zone lighting](zone-lighting-source-and-time-of-day.md). None of light slots
39 to 47 reads node `+0x0C`, `+0x14..+0x1F` or `+0x4C`. These are zero on all
5193 retail nodes. The slot 38 dump `0x00AAE600` prints the labels LightType,
Color, Intensity, DecayRate, ConeAngle and PenumbraAngle.

A LightSet derives from SharedFolder, so the walk treats it as a shared folder.
`0x00A8D2B0` reads its ID `+0x00`, name `+0x08`, member list `+0x10` and count
`+0x14`. It also stores the node pointer in the folder object through folder
slot 33, `0x00A9C4D0`. The DrawEnv helper `0x00A81C20` reads the same list,
accepts members whose base category is 4, and adds each light through
`0x00C30820`. Member byte `+0x0C` selects the direct instance for 0 and an
indirect reference for 1 (`0x00A81CD2..0x00A81DE1`). Neither function reads
LightSet `+0x18`, which is null on all 1561 retail nodes. Later reads through
the stored pointer were not enumerated. The LightSet path cell `0x012F5914` has
no direct code reference.

### CollisionBox

The classification bytes are described in [the CollisionBox
word](layout-shape-groups-and-flags.md#collisionbox-classification-word). Slot
39, `0x00AAC180`, returns byte `+0x0D`. Neither slot 39 nor the shape creator in
slot 40, `0x00AAC4B0`, reads the node dword at `+0x10`. It is zero on all 541
retail nodes.

### EnemyPath

Interface vtable `0x010617CC` slots 39 to 64 read a graph of points and links.
Byte `+0x10` is a version (`0x00AAD950`, `0x00A94B70`).

| Item | Version 0 | Version 1 and above |
|---|---|---|
| Point count | dword `+0x18` | word `+0x50` |
| Link count | dword `+0x20` | word `+0x52` |
| Points | `+0x14`, stride `0x30` | `+0x44`, stride `0x18` |
| Links | `+0x1C`, stride `0x10` | `+0x48`, stride `0x0C` |
| Point position | point `+0x00` | point `+0x04` |
| Point name index | point `+0x0C` | point `+0x00` |
| Link endpoints | dwords link `+0x04`, `+0x08` | words link `+0x04`, `+0x06` |
| Link flags, bits 0 and 1 | byte link `+0x0C` | byte link `+0x08` |

The strides are applied in `0x00AADEE0` and `0x00AADF00`. Version 0 keeps two
floats at point `+0x18` and `+0x1C`. Later versions keep one-byte codes at point
`+0x16` and `+0x17`, which `0x00AAD760` expands through a float table. Code
`0xFF` selects a binary search instead. No consumer of these slots was traced.

No retail layout holds an EnemyPath node. 54 of the 287 files declare the class
record, ID `0xF8B`, but no object in their object lists uses it.

### BlockLink

`0x0064E0A0` adds the node to a manager map at `+0x1D4`, keyed by node name
`+0x08`. An existing name is kept and the later node is ignored
(`0x0064E0DE`). After the walk, `0x0064DF50` resolves every string in the list at
`+0x10` with count `+0x14` through `0x0064A1B0` and stores the block records
(`0x0064DFF0..0x0064E06F`). It does so only when more than one block is
registered (`0x0064DF94`). The result feeds the group's list in
[block selection](layout-block-streaming.md).

### Classes with no reader

`ResourceReferenceObject` and `TargetViewerSettingsObject` derive only from the
root object class. Neither path string is in the executable and the definition
walk has no branch for them. INFERRED: retail does not consume either node. Each
class has 287 nodes across the 287 files. TargetViewerSettings `+0x0C` is
zero on all of them. The ResourceReference string at `+0x10` is empty on 212.

## Block bounding-box tree

`LayoutBlockAABBQuadTree` (vtable `0x00FBFA80`, constructor `0x0064AEC0`) sits
at manager `+0x100`. It holds the block records, their joined box and a root
`BlockAABBQuadTree` node (vtable `0x00FBFA78`, constructor `0x0064CC40`).
`0x0064AF50` adds one block's box to the vector and to the joined box.

`0x0064D200` builds the tree once after the definition walk (call
`0x0064DF69`). The root node takes the joined box at depth 0 and the records are
inserted in vector order. The joined box is expanded afterward, by 512.0
(`0x00FBFA60`) for manager type `0x1000` and otherwise by the radius from
manager slot `+0x188` (`0x0064D2D0..0x0064D341`). The root node box is not
expanded.

The split rule, child order and redistribution are in
[folder bounds and tree order](minimap-base-tiles.md#folder-bounds-and-tree-order).
In short, a leaf that already holds `0x10` records splits on the next insertion
while its depth is below 5 (`0x0064CD96`, `0x0064CD9F`). The split halves X and Z
and keeps the full Y range. INFERRED: a depth-5 leaf has no size limit, because
the depth test skips the split and the append at `0x0064D179` has no count test.
A record that overlaps several children is stored in each.

Two query families use the tree:

- Range walk `0x0064AC60` tests the box, then requires distance from
  `0x00640040` to be at most the radius. Mode 0 skips records with flag `0x08`
  in byte `+0x12`, mode 2 skips mask `0x28`, and mode 1 skips none. It appends
  without a duplicate check. `0x0064BF60` calls it with mode 0 for `0x0064C580`,
  which serves `0x0064E220`, `0x0064E550` and `0x00650020`. No direct caller was
  found for the wrapper `0x0064B030`.
- The area search is described in
  [finite spatial selection](minimap-base-tiles.md#finite-spatial-selection).

## Disable lists

The scene constructor `0x0062D520` allocates a `0x54`-byte object
(`0x0062D8D6..0x0062D8DE`), constructs it through `0x00805120` at `0x0062D8F5`
and stores it at scene `+0x350`. It holds five vectors of pointers to
`0x104`-byte `DisableObject` records (vtable `0x00FF3AF4`). `0x00803550` clears
them all.

The tests for vectors `+0x04`, `+0x14`, `+0x24` and `+0x34` consult the lists
only while scene `+0x1F0` is 3, the mode that the [cut background
setup](cut-background-setup-inputs.md#leading-word-and-request-tuple) requests.
In other modes the tests for `+0x04`, `+0x14` and `+0x34` accept. The category
test `0x00624D10` still has one refusal for category `0x0F` in other modes
(`0x00624D30..0x00624D59`), see [creation policy
inputs](../net/weather-transition-runtime.md#creation-policy-inputs). The
`+0x44` walk `0x00645D00` does not test the mode.

| Vector | Key | Added by | Effect of a match |
|---:|---|---|---|
| `+0x04` | Layout name, category, object name | `0x008051F0` through `0x00624C90`, no direct caller found | Instance start `0x007FE900` clears its two display flags through slots 38 and 51 and returns 0 (`0x007FE99B..0x007FE9BE`) |
| `+0x14` | Layout name, category, object name | `0x00805290` from the cut clip at `0x00816227` | The block resource pass skips the base object's resource requests (`0x0064FD74..0x0064FD7B`) |
| `+0x24` | Category | `0x00805330` from the clip's kind mask | No base object of that category is created (`0x00640293..0x006402AD`) |
| `+0x34` | Layout name | `0x008053D0` from the cut clip at `0x00816704` and `0x008167CE` | This is an allow list, see below |
| `+0x44` | Layout name, block name | `0x00805470` from `0x00629EEE` | Not a refusal. `0x00644A10` looks up each named entry and hands it to the manager's block object |

The kind mask for vector `+0x24` is described under those inputs. Its refusal comes
before creation. INFERRED from the instance rule above: the category's instances
get neither drawing nor collision. The same test with category `0x0B` also stops
the Attribute reader `0x007D8AF0` (`0x007D8B2E`). In `0x007DCDF0` a refusal
enables the fallback lookup `0x007DB940`, but only when the first lookup
`0x007DB9C0` returned nothing (`0x007DCE36..0x007DCE53`).

Vector `+0x34` works the other way. When it is not empty, a layout whose type is
neither 0 nor 1 and whose name is not listed goes straight to state `0xA`
without a resource request (`0x006430D2..0x00643105`, `0x006430C3`).

A `+0x04` match leaves the base object in place and stops only that instance. A
`+0x14` match skips the object's requests in that pass. INFERRED: the object then
has no model or effect resource unless another route requests it. Neither test
site removes an object that is already running.

## Occluders

Layout occluders use a CPU volume test. They do not use the GPU pixel query.

### From layout object to occluder

`RaptureOcclusionBaseObject` slot 40, `0x00AAF0F0`, asks the external manager at
`0x01365B08` for its slot 8 object. That slot, `0x00ABB970`, forwards to slot 5
of the installed connector (vtable `0x010A026C`), `0x00A841C0`, which returns
the draw manager held at `0x01365770` (`0x00A842C0`). The object is a
`LayDrawManager` (vtable `0x010A0408`, constructor `0x00A84750`).

| Draw manager slot | Routine | Operation |
|---:|---|---|
| 1 | `0x00A846C0` | Creates an occluder, kind 0 through `0x00C54920` or kind 1 through `0x00C54960` |
| 2 | `0x00A84610` | Releases it through `0x00C53D60` |
| 4 | `0x00A84530` | Sets its matrix through `0x00C53310` |

Node byte `+0x0D` (slot 39, `0x00AAEDD0`) selects the kind. Nonzero creates kind
0 and zero creates kind 1 (`0x00AAF171..0x00AAF18D`). The instance property
`RaptureOcclusionInstanceObjectProperty` (vtable `0x00FF2B54`) creates the
occluder in `0x00AA1230`, moves it in `0x00AA12F0` and releases it in
`0x00AA0FF0`.

The owner is the renderer's `OcclusionManager`, named by its diagnostic strings
at `0x010F57C8` and `0x010F5878`. This path never reaches the physics manager,
which is slot 7 of the same external manager. An occluder is therefore not a
collision shape.

### The visibility pass

The drawable collector `0x00C38920` uses the occlusion manager when it is
present and its byte `+0x5C` is set. The constructor `0x00C54710` sets that byte.

1. `0x00C53B10` gathers occluders for the view. `0x00C56490` keeps those that
   have bit 0 of byte `+0x64` set and whose box passes the view test, nearest
   first by squared distance, to a limit of `0x40` (`0x00C53CDC`). `0x00C550B0`
   prepares a volume for each.
2. `0x00C53EF0` and `0x00C53980` walk the drawables. `0x00C54000` does the same
   for the alternate tree. Each drawable must pass its mask and view tests.
3. When view byte `+0x184` is set, `0x00C560B0` tests the drawable's box
   against each prepared volume. It returns true as soon as one volume hides the whole box (`0x00C5633E`,
   `0x00C5644A`).
4. A hidden drawable is not appended to the view's drawable list
   (`0x00C53A74..0x00C53A92`, `0x00C541F1..0x00C5420F`). It is only counted at
   manager `+0x60`.
5. `0x00C545C0` runs `0x00C542D0` over the surviving list. For multi-part
   drawables with bit `0x80` in byte `+0xA0` it repeats the test per part and
   stores the result in bit 0 of part byte `+0x1B` (`0x00C544A7..0x00C544B7`).

A hidden result leaves that drawable out of that collected list. The pass writes nothing to the layout object, its instance or a collision shape.
With no selected occluders, a drawable that passes the mask and view tests is
kept while the list has room (`0x00C53A6B..0x00C53A84`).

The shadow map pass does not use occluders. `0x00C27970`, which opens with the
marker string `DrawManager::DrawShadow`, clears manager byte `+0x5C` around its
call to the [caster pass](projection-shadow-map.md#caster-selection)
`0x00C270C0` and restores it afterward (`0x00C279C7..0x00C279DC`). That pass
reaches the collector through `0x00C26580` (`0x00C278DB`, `0x00C26796`).

### Retail use

No file among the 287 installed MapLayout files contains the text
`OcclusionCulling`. INFERRED: retail layouts create no occluder. The only other
callers of the creation routine are in `0x00C24420`, which makes 100 occluders
from generated values and has no direct caller or data reference.

### GPU occlusion queries

`OcclusionQueryHandle` (constructor `0x00633D80`) is a separate mechanism. Its
direct constructor callers are the character helper `0x00857370` and the effect
controller `0x00D87870`. The character use is described in
[actor occlusion](../actor/actor-visibility.md#occlusion).

The effect controller is `AlphaOcclusionController` (vtable `0x01125950`). It
submits two queries in `0x00D87740` (`0x00D8778A`, `0x00D877C9`), one with an
`OcclusionBoundaryMatrixAABB` and one with an `OcclusionBoundaryLookAtAABB`. The
two integers that [the effect alpha
step](vfx-leaf-distance-ramps-and-cull.md#occlusion-alpha) divides are the dwords at
`+4` of these two query handles. The numerator is the handle at controller
`+0x08`, submitted with the matrix box at `+0x14`. The denominator is the handle
at `+0x78`, submitted with the look-at box at `+0x84`. Layout occluders feed
neither.

## Unknowns

- No caller was traced for Wind slot 40, which returns node `+0x1C`, or for the
  EnemyPath slots.
- The reader of part byte `+0x1B` bit 0 was not traced.
- The views of the other collector calls, and so whether reflection passes use
  occluders, were not separated.
- No direct caller was found for the writer of disable vector `+0x04`, or for
  `0x00645D00`, which walks the managers named by vector `+0x44`.
- Indirect calls and computed references were not enumerated.

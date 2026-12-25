# Layout named points, enemy paths and instance lookup

A `PositionMarker` is a placed, named object with no behaviour of its own.
The client can look one up by category and name, but no located caller does.
Map object addressing on the wire selects `UnitTree` instances and cannot
select a marker. The client registers an `EnemyPath` creator, while the
tracked retail layout census lists no `EnemyPath` instance.

## Input and method

STATIC. Retail `ffxivgame.exe`, image base VA `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs, read with Capstone from the PE bytes. RTTI names and
vtable addresses are from `config/ffxivgame.rtti.json`. No client was run.

## Creators and categories

The application factory constructor `0x00643800` registers application
creators by category, as the
[creator path](bgchip-model-binding.md#creator-and-attached-key) describes.
Among them are `0x008392A0` (vtable `0x0103C46C`,
`RapturePositionMarkerBaseObjectCreator`) and `0x00838B00` (vtable
`0x0103C3BC`, `RaptureEnemyPathBaseObjectCreator`).

Creator slot 5 returns the category, slot 6 compares the serialized class ID
and slot 7 compares the class path. All rows are `Rapture` creators.

| Category | Class path |
|---:|---|
| `0x01` | `BaseObjects/BG/BGChipBaseObject` |
| `0x02` | `BaseObjects/BG/BGPartsBaseObject` |
| `0x03` | `BaseObjects/EnemyPath/EnemyPathBaseObject` |
| `0x04` | `BaseObjects/Light/LightBaseObject` |
| `0x05` | `BaseObjects/PositionMarker/PositionMarkerBaseObject` |
| `0x06` | `BaseObjects/SE/SEBaseObject` |
| `0x07` | `BaseObjects/TimeLine/TimeLineBaseObject` |
| `0x08` | `BaseObjects/TriggerBox/TriggerBoxBaseObject` |
| `0x09` | `BaseObjects/CollisionBox/CollisionBoxBaseObject` |
| `0x0A` | `BaseObjects/OcclusionCulling/OcclusionCullingBaseObject` |
| `0x0B` | `BaseObjects/Attribute/AttributeBaseObject` |
| `0x0D` | `BaseObjects/ScreenEnv/ScreenEnvBaseObject` |
| `0x0E` | `BaseObjects/Character/CharacterBaseObject` |
| `0x0F` | `BaseObjects/VFX/VFXBaseObject` |
| `0x10` | `BaseObjects/Null/NullBaseObject` |
| `0x11` | `BaseObjects/Camera/CameraBaseObject` |
| `0x12` | `RefObjects/UnitTree/UnitTreeObject` |
| `0x13` | `BaseObjects/DrawEnvObjects/Wind/WindBaseObject` |
| `0x14` | `BaseObjects/EnvironmentMapDrawEnv/EnvironmentMapDrawEnvObject` |

The class ID compared by the marker creator is `0x13E3` (cell `0x010A2CB0`,
slot 6 `0x00AA6530`). The enemy path creator compares `0xF8B` (cell
`0x010A2CA8`, slot 6 `0x00AA5D50`).

## The marker object

`0x00839350`, marker creator slot 1, allocates `0x4C` bytes and constructs a
`RapturePositionMarkerBaseObject` with `0x008D48F0`. Its interface vtable
`0x01061B04` has 39 slots, the same count as `NullBaseObject`
(`0x010619AC`). Slot 1 returns category 5.

Slots 20 through 28 (`0x00AAF370..0x00AAF3F0`) each return without doing
work, returning zero, one or a constant. Slot 9 (`0x00AAF300`) is empty. The
object adds no method that yields a point, a radius or a facing.

The tracked census in
[xivl-tools world-layout](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/formats/world-layout.md)
reports 361 marker nodes of size `0x18`, with `+0x0C..+0x17` zero on all of
them, and 1764 `InstanceObject` references to them. A marker therefore
carries no data beyond its class and name. Its position is that of each
placement that references it.

## Instance records and lookup key

`0x00804D20` records one placed instance. It asks the instance object for its
base object (slot `0x4C`, field `+0x10`) and that object for its category
(slot 1). `0x00801140` then fills a `0x14` byte record.

| Offset | Content |
|---:|---|
| `+0x00` | Vtable `0x00FF3AFC`, `Instance::InstanceObject` |
| `+0x04` | Category |
| `+0x08` | Instance object |
| `+0x0C` | Owner, from instance slot `0xF4` then slot `0xB0` |
| `+0x10` | Key returned by the owner for this instance object (slots `0xE8`, `0x98`) |

The vector search `0x00801E50` matches `+0x04` against the category and then
compares the instance object name (slot `0x28`) byte for byte. `0x00801DB0`
compares the name alone. A lookup key is thus a category and an instance name
inside one manager or block. No route found here assigns a map-wide number to
a marker. The use of the `+0x10` key was not traced.

Block and manager objects also keep one list per category. Each getter is a
switch on the category. The category 5 lists at `+0x124` and `+0x250` are
`Instance::PositionMarker` containers (vtable `0x00FF3B94`, constructor
`0x00805B50`, calls `0x0064EC86`, `0x0064FA6C` and `0x00651E7E`). This class
is the container, not the placed marker.

| Getter | Category 5 list | Category 3 list |
|---|---|---|
| `0x006404D0`, jump table `0x00640554` | object `+0x124` | null |
| `0x00640400`, jump table `0x00640484` | object `+0x124` | null |
| `0x00640BD0`, jump table `0x00640C54` | object `+0x250` | null |
| `0x00640CA0`, jump table `0x00640D24` | object `+0x250` | null |
| `0x00640E40`, jump table `0x00640EC4` | object `+0x344` | null |

The lookups `0x006405A0` (block) and `0x006478C0` (manager) take a category
and a name. With a non-null category list they search that list and return
its result. With a null category list they search the all-instance vector,
and the manager lookup then walks its blocks if that misses. Both are reached
through vtable slot 1 and have no direct call.

## Who asks for a marker

| Route checked | Result |
|---|---|
| References to the class path cell `0x012F58DC` | One, the creator name match `0x00AA64E0` |
| Code references to the RTTI type descriptors of the marker classes | None, so no located dynamic cast selects a marker |
| Direct calls of `0x00640400` | Push categories 1, 2 and `0x0B` |
| Direct calls of `0x00640CA0` | One, `0x006277D4`, pushes category 7 |
| Direct calls of `0x006404D0` | Push 7, or forward a category held by the caller |
| Direct calls of `0x00640E40` | Four, in manager methods that forward the category of their caller |
| Direct calls of `0x00640BD0` | None found |
| Lua natives in `xivl-client-scripts:lua/napi_index.json` | No name identifies a layout marker lookup. `_setMapMarker` was not read |

NOT FOUND: a script native that names a marker, or a located caller that
passes category 5 to a lookup. No server record that names a marker was
identified, and the receive paths were not swept for one. These searches
cannot exclude a virtual call of the two lookups with a category held in
data. A linear `.text` scan for the bytes `6A 05` followed within 13
instructions by a call through vtable offset `+4` found three sites,
`0x00877146`, `0x008787AB` and `0x00878A88`. All three pass a state value to
an unrelated receiver.

## Map object addressing

The `0x00D8` binding formats the instance number as `isgrp_%06d`
(`0x00805790`) and looks that name up with category `0x12`
(`0x00806A6E`, deferred path `0x00806579`). The category is a constant in
the client, not a wire field. A number sent in `0x00D8` can therefore reach a
`UnitTree` instance only. See
[map object binding](../net/map-object-binding-requests.md) for the record
and the
[stock component bindings](stock-seasonal-component-bindings.md#native-binding-and-manual-dispatch)
for the path after the lookup.

## Enemy paths

`0x00838BB0`, enemy path creator slot 1, allocates `0x4C` bytes and calls
`0x008D44A0`. The `RaptureEnemyPathBaseObject` interface vtable `0x010617CC`
has 65 slots and returns category 3 from slot 1. The client can therefore
instance the class if a layout serializes it, on the conditions of the
[creator path](bgchip-model-binding.md#creator-and-attached-key).

Category 3 has no per-category list. The
[census](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/formats/world-layout.md)
of 287 retail layouts lists no `EnemyPathBaseObject` among the class paths
with instances. [EnemyPath](layout-object-creators.md#enemypath) records the
methods in slots 39 to 64. No consumer of them was traced.

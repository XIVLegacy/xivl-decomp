# Layout sound objects

A MapLayout places SE base objects, and each one names a sound object
record of the `SQEX::CDev::Engine::Sd::Layout` classes. This page records
the SE base object fields that the layout sound path reads, the layout
sound manager's copy of each record type, the record fields that the
class dumpers print, the distance rule of the point, line and poly line
classes, the point update that turns that rule into a gain, the class
that each type byte builds, the gain rules of the direction, ambient,
point direction, surface and obstruction classes, the per category voice
list, and the camera's read of the listener scale. The SE node shape is the
`BaseObjects/SE/SEBaseObject` row of `xivl-tools:docs/formats/world-layout.md`,
"Declared shapes".

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. All addresses are VA.

Producing tools are `ghidra` CLI driving Ghidra `12.1.4` cross-reference
queries, Capstone 5.0.7 x86-32 decodes of the cited ranges from the
file-backed PE sections, and reads of those sections for strings, tables
and constants. Class names come from the RTTI catalog
([ffxivgame.rtti.json](../../config/ffxivgame.rtti.json)). The field names
are the format strings of the dumpers. Everything native here is static.

## SE base object

STATIC. `SQEX::CDev::Engine::Lay::Stella::Layout::SEBaseObject` has table
`0x010A7AAC`, and `Application::Scene::Actor::Map::Layout::RaptureSEBaseObject`
has table `0x01062064`.

`0x00AB2F50` (cells `0x010A7B54` and `0x0106205C`) reads the base object's
node N through its virtual `+0x20`. It calls virtual `+0x30` of the object
that virtual `+0x18` of the manager at `0x01365B08` returns, with the type
byte N `+0x20`, its owner argument, itself and the reference N `+0x1C`
(`0x00AB2F5C..0x00AB2F8A`). A negative result returns false, and any other
result is stored through its first argument.

`0x00AB3020` (cell `0x010A7AD4`) tests bit 0 of byte `+0x21` of the node
it reads (`0x00AB312D`). When it is set it calls virtual `+0x84` of the
sound object with 0, and a false result prints
`[Lay][SEInstObjProp]Error: PlaySound failed.` (`0x010A7C20`).

## Layout sound manager copy

STATIC. `SQEX::CDev::Engine::Lay::Default::External::Sd::LaySoundManager`
has table `0x010A013C`, and its slot `+0x30` is `0x00A82C30`. It switches on
the type byte through table `0x00A83324` (types 1 to 11), copies the record
with `rep movsd`, passes each position through `0x0060CE50` with the
placement at owner `+0x10`, and hands the copy to its virtual `+0x34` with
owner `+0x00` and owner `+0x50`. Types 8, 9 and 10 take the resource from
the manager's virtual `+0x54`, and the others from virtual `+0xA4` of the
owner (`0x00A82C44..0x00A82C65`).

| Type | Arm | Dwords copied | Positions transformed | Class built (table, constructor) |
| ---: | --- | ---: | --- | --- |
| 1 | `0x00A82C98` | `0x14` | none | AmbientSound (`0x010AC31C`, `0x00B4D0A0`) |
| 2 | `0x00A82CD1` | `0x10` | none | DirectionSound (`0x010AC204`, `0x00B4C5F0`) |
| 3 | `0x00A82D0A` | `0x20` | 1 at `+0x20` | PointSound (`0x010AC09C`, `0x00B4B260`) |
| 4 | `0x00A82DB2` | `0x20` | 1 at `+0x20` | PointDirSound (`0x010ABE44`, `0x00B49170`) |
| 5 | `0x00A82DE3` | `0x1C` | 2 from `+0x20` | LineSound (`0x010ABBF4`, `0x00B46FB0`) |
| 6 | `0x00A82EB6` | `0x54` | the count at copy `+0x144` | PolyLineSound (`0x010AB9FC`, `0x00B44DE0`) |
| 7 | `0x00A82F9E` | `0x28` | 4 | SurfaceSound (`0x010AB7EC`, `0x00B42530`) |
| 8 | `0x00A83071` | `0x1C` | 4 | BoardObstruction (`0x010AB5EC`, `0x00B3F4A0`) |
| 9 | `0x00A8312F` | `0x20` | 4 | BoxObstruction (`0x010AB46C`, `0x00B3D8B0`) |
| 10 | `0x00A831FE` | none | none | none, returns -1 |
| 11 | `0x00A8320A` | `0x50` | 16 | none, the factory returns 0 |

Any other type, 0 included, prints the `[Lay][Sd]` error at `0x010A01A4` and
returns -1 (`0x00A832DD`).

STATIC. Virtual `+0x34` of the manager is `0x00A82950`. It takes a handle
from the object that `0x00B8E7C0` returns and calls `0x00B29140` with the
record and a running number, which calls the factory `0x00B30420`. The factory
jumps through the 13 cells at `0x00B30C8C` on record byte `+0x02`, indexed by
the type itself. Cells 1 to 9 are the constructors above, cell 10 is
PolyLineObstruction (`0x010AB29C`, `0x00B3ACB0`), cell 12 is BoxExtController
(`0x010AB0A4`, `0x00B37590`), and cells 0 and 11 return 0. Each constructor
copies as many dwords as the manager arm of the same type, except for types 10
and 11. The manager refuses type 10, and its type 11 arm copies `0x50` dwords,
the PolyLineObstruction size, to a factory cell that builds nothing. So a map
layout record cannot build a PolyLineObstruction or a BoxExtController on
this path.

STATIC. Before the call, the arms for types 1 to 7 replace `+0x08` of the
record copy with the bank object from virtual `+0xA4` of the owner. Types 8, 9 and 10 use
the manager's virtual `+0x54`, `0x007254A0`, which returns 1. When virtual
`+0x4C` (`0x00A83400`) finds the value 0, the manager returns -1
(`0x00A82C6B..0x00A82C7B`).

## Sound object record

STATIC. Every class dumper first calls the base dumper `0x00B2A9C0`, which
prints the record at object `+0x18`:

| Offset | Field |
| --- | --- |
| `+0x02` | u8 Type |
| `+0x03` | u8 Version |
| `+0x04` | flags: bit 1 PointExpansion, bit 2 3DFlag, bit 3 TopInfinity, bit 4 BottomInfinity, bit 7 UsefixedDirection |
| `+0x05` | u8 GroupNo |
| `+0x06` | u16 LocalID |
| `+0x08` | u32 BankID |
| `+0x0C` | flags: bit 1 IsFirstFixedDirection, bit 6 UseDistanceFilters |
| `+0x0E` | u16 ABGroupNo |

The class dumpers, slot `+0x68` of each table, read the record at object
`+0x110`. Height is two floats.

| Class (table, dumper) | Position | MaxRange | MinRange | Height | RangeVolume | Volume | Pitch | ReverbFac | DopplerFac | Other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PointSound (`0x010AC09C`, `0x00B49EB0`) | `+0x20` | `+0x30` | `+0x34` | `+0x38` | `+0x40` | `+0x44` | `+0x48` | `+0x4C` | `+0x50` | CenterFac `+0x54`, InteriorFac `+0x58`, Direction `+0x5C` |
| LineSound (`0x010ABBF4`, `0x00B45A80`) | 2 from `+0x20`, stride `0x10` | `+0x40` | `+0x44` | `+0x48` | `+0x50` | `+0x54` | `+0x58` | `+0x5C` | `+0x60` | |
| PolyLineSound (`0x010AB9FC`, `0x00B43240`) | VertexCount from `+0x20`, stride `0x10` | `+0x120` | `+0x124` | `+0x128` | `+0x130` | `+0x134` | `+0x138` | `+0x13C` | `+0x140` | VertexCount u8 `+0x144` |
| SurfaceSound (`0x010AB7EC`, `0x00B3FF40`) | 4 from `+0x20`, stride `0x10` | `+0x60` | `+0x64` | `+0x68` | `+0x70` | `+0x74` | `+0x78` | `+0x7C` | `+0x80` | |
| PointDirSound (`0x010ABE44`, `0x00B47FC0`) | `+0x20` | `+0x48` | `+0x4C` | `+0x50` | `+0x58` | `+0x5C` | `+0x60` | `+0x64` | `+0x68` | Direction `+0x30`, RangeX `+0x40`, RangeY `+0x44` |
| DirectionSound (`0x010AC204`, `0x00B4BF50`) | | | | | | `+0x20` | `+0x24` | `+0x28` | | Direction `+0x2C` |
| AmbientSound (`0x010AC31C`, `0x00B4CB40`) | | | | | | `+0x20` | `+0x24` | `+0x28` | | |

The PointSound constructor copies `0x20` dwords to object `+0x130` and
points `+0x110` at that copy when its byte argument is nonzero, or at the
source otherwise. The same argument sets bit 4 of object `+0xA4`. It stores
the record pointer at `+0x18` as well. For a copy with Version 0 it zeroes
floats `+0x60`, `+0x64` and `+0x68` and byte `+0x6C`, and clears bit 0 of
`+0x6D` (`0x00B4B2A1..0x00B4B32F`).

## Distance rule

STATIC. Slot `+0x70` of PointSound is `0x00B4AE30`, of LineSound
`0x00B467F0` and of PolyLineSound `0x00B44300`. Let R be the record.

- The method takes the listener object from virtual `+0x98` of the object
  at sound `+0x1C`, then `+0x0C`. Its virtual `+0x58` fills a block or
  returns false, and false is silence (`0x00B4AE40..0x00B4AE6D`).
- With bit 2 of R `+4` clear, the height gate `0x00B2A410` runs on the
  listener's virtual `+0x2C` output and R `+0x38`. A result other than 1
  is silence (`0x00B4AE95..0x00B4AED9`).
- `0x0042EC50` forms the listener-relative vector, and d is its length
  (`0x00B4AEE7..0x00B4AF97`). LineSound clamps the segment parameter to 0
  and 1 and takes the nearer end for a zero-length segment
  (`0x00B46B50..0x00B46BAF`).
- d at or past MinRange is silence (`0x00B4AFAA..0x00B4AFB4`).
- d below MaxRange: `(1 - d / MaxRange) * (1 - RangeVolume) + RangeVolume`
  (`0x00B4AFD1..0x00B4AFFB`).
- Otherwise: `(1 - (d - MaxRange) / (MinRange - MaxRange)) * RangeVolume`
  (`0x00B4B000..0x00B4B037`).
- PointSound with d below R `+0x60`: below R `+0x64` is silence, else the
  gain is multiplied by `(d - R[+0x64]) / (R[+0x60] - R[+0x64])`
  (`0x00B4B042..0x00B4B07B`).
- `0x00B2C950` follows with MinRange, MaxRange, RangeVolume and InteriorFac
  (`0x00B4B0B4`), the step under "Obstruction step and voice list".
- The gain is multiplied by Volume (`0x00B4B0BF`). With CenterFac not 1.0,
  `0x00B2A840` writes the value stored at sound `+0x88`, and with CenterFac
  1.0 that value is 0 (`0x00B4B0C6..0x00B4B13F`). The gain is stored at
  sound `+0x80`, and a gain of 0 returns false.

PolyLineSound applies the same rule to each segment with its own fields.
It keeps the loudest segment, and of two equal gains the one with the
shorter listener vector (`0x00B449A0..0x00B44AEF`).

## Height gate and range names

STATIC. In the dumpers MaxRange is the inner radius and MinRange the outer
one: the distance rule is silent at MinRange or past it and has its outer band
between MaxRange and MinRange. With RangeVolume 1.0 the gain is Volume inside
MaxRange and falls linearly to 0 at MinRange.

STATIC. The height gate `0x00B2A410` forms d as listener Y minus source Y.
With d above 0 it passes when bit 3 of R `+4` (TopInfinity) is set or d is at
most Height[0]. Otherwise it passes when bit 4 (BottomInfinity) is set or
Height[1] is at most d. A pass replaces the source Y with the listener Y, so
the distance that follows is horizontal (`0x00B2A410..0x00B2A485`).

## Obstruction step and voice list

STATIC. `0x00B2C950` reads virtual `+0x2C` of the layout manager, which
returns its `+0x28`. Value 1 calls `0x00B2C090`, value 2 calls `0x00B2C550`,
value 3 calls both and any other value calls neither
(`0x00B2C960..0x00B2CA12`). [Obstruction modes](sound-playback-rules.md#obstruction-modes)
records what the two routines do.

STATIC. The update (slot `+0x34`) of each of the seven sound classes calls
slot `+0x70` and, when that returns false, `0x00B2BEA0(0)`, which stops the
voice. PointSound does not stop on a false result when R `+0x70` is nonzero or
bit 6 of R `+4` is set (`0x00B4AB36..0x00B4AB56`), and with bit 3 of sound
`+0xA4` set it skips slot `+0x70` (`0x00B4AA08..0x00B4AA27`). A passing sound
is offered to `0x00B34030`, a list per category.

- The category is sound byte `+0x2C`, below 16, and its capacity is manager
  byte `+0x10` plus the category.
- `0x00B2B240` reads the category from bank entry LocalID (`0x00B56210`).
  When bit 3 of layout manager byte `+0x30` is set it also reads the priority
  (`+0x30`) from that entry (`0x00B56C40`). A LocalID of `0xFFFF` takes the bank
  and entry through virtual `+0x6C` of the object that virtual `+0x90` of the
  layout manager returns (`0x00B2A7E0`).
- Entries are ordered by priority, higher first, and then by gain
  (`0x00B34135..0x00B34157`). An entry pushed past the capacity is stopped
  (`0x00B341D2..0x00B34238`).
- A list holds one entry per nonzero ABGroupNo. A new sound of a listed group
  replaces it only when neither its priority nor its gain is lower
  (`0x00B34173..0x00B341C4`).

STATIC. `0x00B32500(g)` returns manager `+0x64` when g equals manager `+0x5C`,
`+0x68` when g equals `+0x60`, and 1.0 otherwise or while either group is 0.
The selector of the point update is manager byte `+0x20`, which slot `+0x14`
(`0x00B32360`) accepts below 4.

INFERRED. Looping is a property of the bank entry and not of the layout
record: no record field that the dumpers print names a loop, and the SSCF
stream header carries loop start and loop end
(`xivl-tools:docs/formats/sscf.md`, "Stream header").

## Ambient and direction sounds

STATIC. Neither class has a position or a range. AmbientSound slot `+0x70`
(`0x00B4CA30`) starts at 1.0, calls `0x00B2A7C0` and multiplies by Volume
(`+0x20`). `0x00B2A7C0` takes two outputs, the gain and a second value
at sound `+0x84`. With bit 2 of record `+0x0C` set it writes 1.0 to the second
and leaves the gain. Otherwise it tail calls `0x00B339B0`, which fills the
obstruction outputs at the listener.

STATIC. DirectionSound holds an angle at sound `+0x94`. Its update
`0x00B4B700`, with bit 7 of R `+4` (UsefixedDirection) clear and float R `+0x30`
nonzero, adds `R[+0x30] * t / 1000` to the angle, t being the update argument,
and wraps it by 2 pi (`0x00B4B73A..0x00B4B7B0`). The step is also skipped when
virtual `+0x10` of the layout manager, bit 1 of its byte `+0x30`, returns
true. Slot `+0x70` (`0x00B4B8D0`)
forms a vector of length 20.0 from the sine and cosine of the angle, applies
`0x00B2C950`, multiplies by Volume (`+0x20`) and calls `0x00B2A840`.

INFERRED. `+0x30` is a rotation speed in radians per second, and a
DirectionSound is a bearing around the listener that does not fade with
distance.

## Point direction rule

STATIC. PointDirSound slot `+0x70` is `0x00B48BD0`. After the height gate on
record `+0x50`, skipped with bit 2 of R `+4` set, it applies the two band
distance rule, without the PointSound `+0x60` step, with MaxRange `+0x48`, MinRange `+0x4C` and RangeVolume `+0x58`.
It then expresses the listener position in a frame built from Direction
(`+0x30`) through `0x007DF540` and `0x0042EC50`, giving components v.

- With bit 2 of R `+4` clear, `atan2(v[1], v[0])` must lie within half of
  RangeX (`+0x40`) on either side (`0x00B48EE2..0x00B48F2B`).
- `atan2(v[2], v[0])` must lie within half of RangeY (`+0x44`) on either side
  (`0x00B48F31..0x00B48F74`).
- Outside either angle the gain is 0, with no soft edge. Inside, `0x00B2C950`
  follows and the gain is multiplied by Volume (`+0x5C`).

## Surface rule

STATIC. SurfaceSound slot `+0x70` is `0x00B41730`. The record holds four
corners from `+0x20`.

- With bit 2 of R `+4` clear, the height gate runs on record `+0x68` with the
  Y of corner 0.
- With it set, `0x00B2A490` returns a height factor. With d as in the height
  gate, the overshoot e is `d - Height[0]` for a positive d and
  `-d - Height[1]` otherwise. An e of 0 or less gives 1.0. A larger e goes
  through the distance curve with MaxRange `+0x60`, MinRange `+0x64` and
  RangeVolume `+0x70`, and is silent at MinRange or past it. TopInfinity
  answers 1.0 for a positive d, and BottomInfinity for the other sign. A pass
  replaces the source Y with the listener Y (`0x00B2A490..0x00B2A5FF`).
- The corners take one common Y, then the quadrilateral is tested for the
  listener inside it (`0x00B41942..0x00B41BDE`). Inside, the gain is Volume
  (`+0x74`) times the height factor and the source vector is zero.
- Outside, each of the edges 0-1, 1-2, 2-3 and 3-0 is measured as a segment
  with a clamped parameter. The distance rule runs on each, and the loudest
  edge wins, ties to the nearer one (`0x00B41C35..0x00B421EB`). The result is
  multiplied by Volume and the height factor after the obstruction step
  (`0x00B422DF..0x00B422FF`).
- Byte `+0x8C` then selects the obstruction step: 0 runs `0x00B2C950`, 1 and 2
  run `0x00B2A7C0`, and other values run neither
  (`0x00B42218..0x00B422AB`).

## Obstruction records

STATIC. An obstruction plays no sound. Its dumper names these fields.

| Class (dumper) | ObstacleFac | HicutFac | Flag byte | Other |
| --- | --- | --- | --- | --- |
| BoardObstruction (`0x00B3E500`) | `+0x60` | `+0x64` | `+0x68` | |
| BoxObstruction (`0x00B3B940`) | `+0x68` | `+0x6C` | `+0x70` | FadeRange `+0x74` |
| PolyLineObstruction (`0x00B390D0`) | `+0x128` | `+0x12C` | `+0x130` | Width `+0x134`, FadeRange `+0x138`, VertexCount `+0x131` |

The low four bits of the flag byte are BlockadeFlag and bit 4 is
fUseHicutFac. BoardObstruction slot `+0x50` (`0x00B3E1B0`) reads a value x
from an interpolator at object `+0x144` and returns the gain
`1 - x * ObstacleFac`. With fUseHicutFac its second output is
`1 - x * HicutFac`, and otherwise it repeats the gain. `0x00B3E220` sets the
target of x to 0.0 for a nonzero argument with a time from u16 `+0x6C`, and to
1.0 otherwise from `+0x6E`, the time being `v * 1000 / 16`. A scan of `.text`
for rel32 calls and jumps and of the whole file for the address dword found no
direct call and no table cell naming `0x00B3E220`.

## Point update

STATIC. PointSound slot `+0x34` is `0x00B4A960`. Starting from the gain of
slot `+0x70`:

- It multiplies by R `+0x10 + 4 * s`, where s is the low byte that virtual
  `+0x18` of the object at sound `+0x1C`, then `+0x0C`, returns
  (`0x00B4AA9B..0x00B4AABB`).
- With nonzero ABGroupNo, it multiplies by `0x00B32500(ABGroupNo)`
  (`0x00B4AABF..0x00B4AAD7`).
- With nonzero R `+0x70`, a gain below R `+0x70` becomes R `+0x70`
  (`0x00B4AAEB..0x00B4AB0D`).
- With bit 3 of R `+0x0C`, the gain becomes Volume (`0x00B4AB75..0x00B4AB85`).
- It calls `0x00B34030` with the sound, byte `+0x2C`, dword `+0x30` and the
  gain (`0x00B4AC78`).

## Listener scale

STATIC. `0x004B51F0` returns `0x00443E40(3, 6, 0)`, group 3 key 6, which
`xivl-client-structs:docs/user-config-store-contract.md` names
`listener_position_scale`. Its only caller is `0x005624D0`, a cell of the
table at `0x00FA47B8`. That function converts the value to double, divides
it by 100.0 (`0x00F55AD0`), and on a change stores it at `+0x160` and sets
byte `+0x16C` (`0x005625D5..0x0056260F`). With that byte set it posts
message 7 through `0x004D7980` and clears the byte
(`0x005627C1..0x005627EB`). `CameraActor` receives it as
[camera command 7](../actor/camera-input-chain.md#pointer-path) and stores the
float at `+0x430` (`0x0061A87F..0x0061A881`).
[Listener source](sound-playback-rules.md#source) records where the
`SQEX::CDev::Engine::Sd::Layout::ListenerManager` (`0x010AC64C`) position comes
from.

## Install observation

MEASURED, Python standard-library read of MapLayout `0x29B00001`
(`data/29/B0/00/01.DAT`, 1300928 bytes, SHA-256
`abc13bd6f096b0fe9703b2092ca4a7f819ff2b88e4d08ae222a9db447f618312`).
Resource table rows are the 32-byte rows from file offset 64 that
`xivl inspect --as map-layout` lists. Payload references are offsets from
the payload start, file offset 54704, that the same inspection reports. One class node references the string
`BaseObjects/SE/SEBaseObject`. The 128 nodes that reference that class node
at `+0x04` form one run with a stride of `0x24` bytes.

- Every node's `+0x14` string equals the name of a row of the layout's
  resource table, and every such row has type tag `fcss`. The table holds 34
  `fcss` rows, naming 34 distinct resources from `0x5B130000` to
  `0x5B1300A3`.
- Every node has bit 0 of `+0x21` set.
- The type byte at record `+0x02` equals node `+0x20` in every node. The
  types are 3 (41 nodes, all Version 1), 5 (57), 6 (5), 8 (11) and 0 (14).
- Every record of types 3, 5, 6 and 8 has flag byte `+4` equal to `0x1C`,
  with the 3D bit set, and selector volumes 1.0, 1.0, 1.0 and 1.0.

INFERRED. The `+0x14` key names an SSCF file through the `fcss` resource
row of the same name. No traced reader joins the key to that row.

## Install census

MEASURED, Python standard-library read of the 287 MapLayout files under the
install `data` directory. SE nodes are those that reference a
`BaseObjects/SE/SEBaseObject` class node. The total of 5939 equals the class
count of `xivl-tools:docs/formats/world-layout.md`.

| Node type byte | Nodes | Result on the manager path |
| ---: | ---: | --- |
| 0 | 440 | error, -1 |
| 3 PointSound | 1291 | built |
| 5 LineSound | 1647 | built |
| 6 PolyLineSound | 135 | built |
| 7 SurfaceSound | 256 | built |
| 8 BoardObstruction | 1126 | built |
| 9 BoxObstruction | 13 | built |
| 10 | 1031 | -1 |

No node has type 1, 2, 4, 11 or 12, so no installed map layout places an
AmbientSound, DirectionSound or PointDirSound. For types 3, 5, 6, 7, 8 and 9
the record type byte equals the node byte. Every node has bit 0 of `+0x21`
set.

| Type | MaxRange min / median / max | MinRange min / median / max | Volume min / median / max | Flag byte `+4`, most common |
| --- | --- | --- | --- | --- |
| PointSound | 0 / 5 / 1200 | 0 / 30 / 5000 | 0 / 1 / 1 | `0x1C` in 1265 |
| LineSound | 0 / 0 / 73.563 | 7.131 / 50 / 863.41 | 0.3 / 1 / 1 | `0x1C` in 1270 |
| PolyLineSound | 0 / 0.075 / 30 | 8.996 / 40 / 196.402 | 0 / 1 / 1 | `0x1C` in 129 |
| SurfaceSound | 0 / 0 / 10 | 7.836 / 15 / 130 | 0.5 / 0.8 / 1 | `0x04` in 246 |

- Every record of those four types has RangeVolume 1.0, selector volumes 1.0,
  1.0, 1.0 and 1.0, ABGroupNo 0, Height[1] 0 and bit 2 of `+4` set.
- PointSound CenterFac is 0 in all 1291. InteriorFac is 1.0 in 1245, 0 in 44
  and 0.5 in 2. PointSound `+0x60` and `+0x64` are 0 in 1289 and 25 and 15 in
  2.
- SurfaceSound byte `+0x8C` is 0 in 252 records and 1 in 4.
- BoardObstruction records have ObstacleFac 1.0 in 1103 of 1126, HicutFac 1.0
  in 1106, flag byte 0 in all, and `+0x6C` and `+0x6E` 16 and 16 in all.
  BoxObstruction ObstacleFac takes 0.4, 0.5, 0.85 and 1.0.

## Open

- The body of `0x00B339B0`, and which candidate gain of `0x00B2C090` belongs to
  which path. [Sound playback rules](sound-playback-rules.md) covers the rest of
  obstruction and the panning angles.
- The writers of the selector and of the groups and their weights.
- When the obstruction interpolator target changes.
- Whether a finished one shot starts again.

Reproduce with decodes of `[0x00AB2F50,0x00AB2FA0]`,
`[0x00AB3020,0x00AB3181]`, `[0x00A82C30,0x00A8331F]` with the 11 dwords at
`0x00A83324`, `[0x00B2A9C0,0x00B2AAF0)`, the class dumpers from their table
cells at `+0x68`, `[0x00B4B2A1,0x00B4B332]`, `[0x00B4AE30,0x00B4B164]`,
`[0x00B46B50,0x00B46BB1]`, `[0x00B449A0,0x00B44AEF]`,
`[0x00B4AA9B,0x00B4AC78]`, `0x004B51F0` and `[0x005625C0,0x005627EB]`, plus
`ghidra x-ref to 0x004b51f0` and `ghidra x-ref to 0x00ab2f50`.

The later sections add decodes of `0x00A82950`, `0x00B29140`,
`[0x00B30420,0x00B30C8C]` with the 13 dwords at `0x00B30C8C`, the
constructors of the type table, `[0x00B2A410,0x00B2A600]`,
`[0x00B4A960,0x00B4AC90]`,
`[0x00B2C950,0x00B2CA12]`, `[0x00B2B240,0x00B2B395]`,
`[0x00B34030,0x00B342CB]`, `[0x00B4B700,0x00B4BACE]`,
`[0x00B4CA30,0x00B4CA78]`, `[0x00B48BD0,0x00B49059]`,
`[0x00B41730,0x00B42409]` and `[0x00B3E1B0,0x00B3E254]`.

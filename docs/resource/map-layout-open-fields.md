# MapLayout fields and the client code that reads them

This page follows eight MapLayout fields or record types from the file to the
client instructions that read them. The file layout itself is in
[world-layout.md](https://github.com/XIVLegacy/xivl-tools/blob/133cc5d5bf274788a7d0cd1c86a370a9d4c618f5/docs/formats/world-layout.md).
The acquisition path is in
[Map layout request boundary](map-layout-request-boundary.md).

## Evidence identity

- Binary: retail 1.23b `ffxivgame.exe`, image base `0x00400000`, 15996808
  bytes, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
- Tool: Capstone disassembly of the PE section bytes. All addresses are VAs.
- Exemplar: `data/29/D9/00/01.DAT`, resource `0x29D90001`, 1197104 bytes,
  SHA-256
  `bc40d7ff57ab8998978532cce4564e2488ed81d6d10b8f7ede3e1586b0b26523`. Python
  `struct` read it.
- Labels: STATIC is read from instructions or table cells. MEASURED is read
  from the exemplar. INFERRED joins static facts. UNKNOWN is not settled.
- No client was run. "No traced reader" covers only the functions named here.

## Summary

| Field | Result |
|---|---|
| Resource row `+0x18` | Not read by the row reader and not copied into its record |
| lyb payload `+0x08` (`unknownA`) | Two u16 values: node-type count, then object-list count |
| Nine-descriptor `0x30` node | Property record of a BGParts or BGChip instance |
| LaySettings `+0x3C` | Manager radius, [already documented](layout-block-residency.md#radius-scale) |
| BG node `+0x30`, `+0x34` | f32 near and far visibility ranges |
| BG node `+0x38`, `+0x39` | Layer selector byte, then a flag byte |
| CollisionBox `+0x0C..+0x0F` | [Already documented](layout-shape-groups-and-flags.md#collisionbox-classification-word). Byte `+0x0C` has no traced reader |
| Group `+0x28` | Group ID, returned and compared by the UnitInfo lookup |
| Group `+0x2C` | Bit 0 clears the initial child visibility byte. Bit 1 feeds the group admission check |

## Magic checks

STATIC. Two functions reference a `MapLayoutResourceData` literal. Both make
the same two comparisons through `0x009D5475`: `0x15` bytes at file `+0x00`
and 5 bytes, `1.1.0`, at file `+0x18`. The padding after each string is not
compared.

| Function | Literal use | Input | Result |
|---|---|---|---|
| `0x00640B10` | `0x00640B17` | Pointer argument | AL is 1 when both match (`0x00640B27..0x00640B44`) |
| `0x0079B9A0` | `0x0079BA0B` | First `0x40` bytes of the stream (`0x0079B9DC..0x0079B9EA`) | Loads the file when both match |

`0x00640B10` follows the row reader `0x00640A40`, which makes no magic check
itself. A scan of `.text` for relative calls and jumps, and of all sections
for its address, found no reference to `0x00640B10`. No caller is known.

`0x0079B9A0` fails with AL 0 if fewer than `0x40` bytes are read or if the
scene offset at `+0x20` is zero (`0x0079B9EA`, `0x0079BA3D..0x0079BA48`). It
reads the prefix `[0, sceneOffset)` into one buffer and the rest into another
(`0x0079BA62..0x0079BA80`, `0x0079BA92..0x0079BADB`). The function does not
test the row count at `+0x24` or the bytes at `+0x28..+0x3F`. The
[request boundary page](map-layout-request-boundary.md#registered-states-and-typed-view)
records the return value on a mismatch.

## Resource row `+0x18`

STATIC. `0x00640A40` receives the prefix buffer from `0x006483F1`. It takes
the row count from `+0x24` and the scene offset from `+0x20`, starts at
`+0x40` and steps `0x20` bytes (`0x00640A6B..0x00640A74`,
`0x00640AC2..0x00640AED`). It returns AL 0 if a row would start at or past the
scene offset (`0x00640AD1..0x00640AD5`, `0x00640B07`).

Each row goes to `0x0079D110`, which fills a `0x24`-byte record:

| Row bytes | Use | Site |
|---|---|---|
| `+0x14` | Zero selects the marker branch | `0x0079D116` |
| `+0x00..+0x0F` | Copied as the name of a resource row | `0x0079D175..0x0079D184` |
| `+0x10` | Type tag, stored at record `+0x1C` | `0x0079D16F..0x0079D172` |
| `+0x14` | Resource ID, stored at record `+0x18` | `0x0079D169..0x0079D16C` |
| `+0x18`, `+0x1C` | No read in either branch | `0x0079D110..0x0079D18A` |

The record does not retain the row pointer. After the build, `0x00648400`
calls `0x0079A910`, which can release the prefix buffer
(`0x0079A913..0x0079A940`). The values 2, `0x102` and `0x302` therefore have
no effect on this path. Their authored meaning is UNKNOWN.

## lyb payload `+0x08`

STATIC. The payload dispatcher `0x00C1F110` selects one of three relocation
routines by byte `+0x0E`. All three read the same two counts:

| Field | Use | Mode 0 `0x00C1EDF0` | Mode 1 `0x00C1EEC0` | Other modes `0x00C1EF90` |
|---|---|---|---|---|
| u16 `+0x08` | Node-type rows to relocate | `0x00C1EDF7` | `0x00C1EEC7` | `0x00C1EF99` |
| u16 `+0x0A` | Object-list entries to relocate | `0x00C1EE98` | `0x00C1EF68` | `0x00C1F05A` |

This is the payload header that the
[Qix blobs](vfx-qix-resource-container.md#payload-header) also use. None of the
three routines or the dispatcher reads bytes `+0x0C` or `+0x0F`.

MEASURED. The exemplar word `0x15000036` splits into 54 and 5376. Its
node-type table has 54 rows before the first field list, and its object list
has 5376 entries before the node-type table.

## Nine-descriptor node: BG instance property

STATIC. Instance slot 17, `0x00A99D10`, returns the pointer held in the first
dword of an instance's 12-byte descriptor. The
[BG caster bit source](projection-shadow-map.md#bg-caster-bit-source) section
traces that pointer to Instance `+0x10` or to a matched child descriptor.
Property tables `0x00FF242C` (BGChip) and `0x00FF2534` (BGParts) read the
pointed record through these getters:

| Record field | Property slot | BGParts getter | Traced use |
|---|---:|---|---|
| `+0x00` reference | 29 | `0x00A97820` | DrawEnv definition lookup |
| `+0x04`, `+0x05` bytes | 34, 35 | `0x00A97900`, `0x00A97930` | [Model setters](projection-shadow-map.md#bg-caster-bit-source) |
| `+0x06` bits 0 to 4 | 30 to 33, 36 | `0x00A97840..0x00A97987` | Same model setters |
| `+0x06` bit 5 | none | none | Instanced drawing |
| `+0x06` bit 6 | 40 | `0x00A97A20` | Drawable `+0x2A8` bit 3 |
| `+0x07` byte | 37 | `0x00A97990` | None traced |
| `+0x08`, `+0x0C` strings | 38, 39 | `0x00A979C0`, `0x00A979F0` | None traced |
| `+0x10` string | 45 | `0x00A97B10` | Batch name |
| `+0x14` list, `+0x18` count | none | none | Instance placements |
| `+0x1C..+0x28` strings | 41 to 44 | `0x00A97A50`, `0x00A97A80`, `0x00A97AB0`, `0x00A97AE0` | Collected in order by `0x0062BF30` |
| `+0x2C` | none | none | None traced |

The BGChip getters occupy the same slots at `0x00A96910..0x00A96C1C` and read
the same offsets.

MEASURED. All 993 exemplar Instances whose `+0x10` references this type have a
BGParts or BGChip base. Of the 3475 child descriptors whose first dword
references it, 3451 match a BGParts or BGChip child by ID. The other 24 match
Attribute or CollisionBox children. No reader was traced for those 24.

DrawEnv. The setup routines `0x00AA97C0` and `0x00AAA920` read slot 29 at
`0x00AA9891` and `0x00AAA9F1`. A nonnull reference is looked up through the
object that virtual `+0x1A0` of a setup-owned receiver returns
(`0x00AAA9FD..0x00AAAA1B`). The receiver's class was not traced.
When the lookup succeeds, virtual `+0xA0` of its result supplies the argument
for display model slot `+0x20` (`0x00AAAA25..0x00AAAA51`). The failure strings
at `0x010A5BA0` and `0x010A5BF0` name `DrawEnvObject` and `LayoutDrawEnvObject`.

Instanced drawing. `0x00623760` returns bit 5 of byte `+0x06`. Model
setup `0x00628B80` tests it only while the wrapper's batch index is -1
(`0x00628E72..0x00628E7A`). A set bit then leads to a call of `0x00625200`
(`0x00628E93..0x00628EB1`). The matrix update `0x00625B20` makes the same choice at `0x00625BF9`.
`0x00625200` passes count `+0x18` to `0x00C3B250` (`0x00625259..0x0062525D`),
which skips its instance-state allocation for a count outside 1 to `0xFFFF`
(`0x00C3B2A3..0x00C3B2AB`). `0x00625200` then walks list `+0x14` in
`0x20`-byte steps (`0x006252B4`, `0x00625861`) and stores one matrix per entry through `0x00C398A0` (`0x00625855`). For each entry
it reads a translation at `+0x00` and three floats through each of the
references at `+0x0C` and `+0x10` (`0x006252B7..0x0062533E`). The entry reads
in that loop do not touch `+0x14..+0x1F`.

Batch name. `0x007FBBA0` returns string `+0x10` for a BGParts instance, or null
when it is empty (`0x007FBBD2..0x007FBBE3`). This is the handle used by the
[block registration path](bgparts-display-flag.md#block-registration-and-indexed-model-reuse).

Drawable bit. `0x00628F57..0x00628F78` copies slot 40's result to bit 3 of
drawable byte `+0x2A8`, the
[vertical fog enable](vertical-fog-clip-and-enable.md#enable).

MEASURED. The exemplar has 1754 of these nodes. Bit 5 is set on 281 of them,
and the same 281 have a nonnull list and a nonzero count. The lists cover each
of the 1515 `0x20`-byte nodes of one declared type exactly once. String `+0x10`
is filled on 637 nodes, none of which has bit 5 set. The strings at `+0x24`
and `+0x28` are empty, and dword `+0x2C` is zero, on all 1754.

## BG node `+0x30..+0x3B`

STATIC. Slot 8 returns the serialized node. The BGChip table `0x0106126C` and
the BGParts table `0x0106137C` read it through these slots:

| Node field | Slot | BGChip | BGParts | Value |
|---|---:|---|---|---|
| `+0x30` | 48 | `0x00AA9670` | `0x00AAA7D0` | f32 near range |
| `+0x34` | 49 | `0x00AA9680` | `0x00AAA7E0` | f32 far range |
| `+0x38` | 45 | `0x00AA9620` | `0x00AAA780` | Layer byte |
| `+0x39` bit 0 | 50 | `0x00AA9AF0` | `0x00AAAC60` | Gates the read of the box at `+0x3C..+0x53` |
| `+0x39` bit 1 | 46 | `0x00AA9630` | `0x00AAA790` | Cull bit for manager type `0x1000` |
| `+0x39` bit 3 | 47 | `0x00AA9650` | `0x00AAA7B0` | No traced caller |

Ranges. For both classes, `0x006258A0` stores the far value at model actor
`+0x124` and the near value at `+0x128` (`0x00625902..0x0062598E`). It
multiplies far by scene `+0x338` unless the manager type at `+0x150` is 0, 1
or `0x1000`. `0x00628940` and `0x00628A30` replace a far or near value that is
zero or less, or above a limit, with that limit. The limit is scene `+0x1C8`
when scene byte `+0x1BC` is set. Otherwise it is the result of manager virtual
`+0x188`, or 128.0 with no manager
(`0x006289D2..0x006289EC`, `0x00628AA7..0x00628ABB`). BGParts also use the pair
in [distance culling](../actor/background-visibility.md).

Layer byte. `0x006237E0` maps the byte to a
[draw layer name](pram-packed-render-state.md) through the tables at
`0x00623884` and `0x00623894`:

| Byte | Layer |
|---|---|
| 2 to 5 | `SKY` |
| 6 to 9 | `BGLOW` |
| `0x0A` to `0x0D` | `BG` |
| `0x0E` to `0x11` | `WATER` |
| other | Manager type decides: `SKY` for 0 and 1, `BGLOW` for `0x1000`, otherwise `BG` |

Inside a group of four, it also outputs `3 - (byte - first)`
(`0x00623842..0x0062384E`). The default is 3 (`0x006237E9`). Model setup stores
this value at drawable `+0x395` (`0x00628E68..0x00628E6C`). Its meaning is
UNKNOWN.

Cull bit. The predicate `0x007FD2E0` returns AL 1 at once when bit 1 is set,
the manager type is `0x1000` and scene byte `+0x334` is zero
(`0x007FD34D..0x007FD37F`).

Bit 0 set lets slot 50 return the box. A clear bit returns AL 0 without reading
the box (`0x00AA9B03..0x00AA9B0E`). Bits 2 and 4 to 7 of byte `+0x39`, and
bytes `+0x3A` and `+0x3B`, have no getter among slots 45 to 50.

MEASURED. All 529 exemplar BG nodes have near 0. Far is 48 on 43 nodes, 32 on
4, 40 on 1 and 0 on the rest. The layer byte is 0 on 365 nodes and `0x0A` to
`0x0D` on 164. Byte `+0x39` is 1 on 528 nodes and 9 on one, so bit 0 is always
set and bit 1 is never set.

## Group `+0x28` and `+0x2C`

STATIC. The UnitInfo initializer `0x007FD830` accepts either a UnitTree node
plus `0x10` or a group record, as the
[group join](timeline-activation-context.md#parent-context-and-the-group-join)
describes. Group `+0x2C` and UnitTree `+0x3C` are therefore the same field to
this code. Its record pointer is saved at UnitInfo `+0x40` (`0x007FD865`).

- Bit 0. `0x007FDA90..0x007FDAA5` stores the inverse of this bit in the shared
  visible byte when that byte is nonzero. A byte that is already zero stays
  zero. A set bit therefore gives the direct children a zero initial value. The
  [BGChip page](bgchip-model-binding.md#unittree-child-creation-and-admission-source)
  covers the later calls.
- Bit 1. `0x007FBFF0` passes the inverse of this bit to `0x006462B0`, together
  with the group name saved at UnitInfo `+0x44` and a name from `+0x88` of the
  object that UnitInfo slot 47 leads to (`0x007FC02D..0x007FC050`).
  `0x006462B0` looks the two names up in a map at manager `+0x1F4`, which a
  [layout request](layout-scheduler-clips.md#layout-request-0x0064c000) fills. It returns
  the byte from a matching entry, or the passed value when there is no match
  (`0x00646305..0x00646371`, `0x00646391..0x006463B0`). A zero result makes
  `0x007FD830` return before it creates children or subgroups
  (`0x007FD8FC..0x007FD919`).

INFERRED. Bit 1 marks a group that is absent by default and that a named map
entry can admit. When UnitInfo slot 47 returns null, `0x007FBFF0` returns 1
without reading the bit (`0x007FC01B..0x007FC02C`).

Neither function reads group `+0x28`. The reader is UnitInfo slot 3 of table
`0x00FF298C`, `0x00A9D190`. It loads the record pointer from interface `+0x3C`,
which is the saved `+0x40` of the complete object, and returns dword `+0x28`.
It returns -1 for a null pointer. For the UnitTree's own UnitInfo the same read
reaches UnitTree `+0x38`. Slots 41 and 42 (`0x00A9D2D0`, `0x00A9D270`) compare
that value with their argument. They return the UnitInfo on a match and
otherwise search its subgroups. The field is therefore the key of a group
lookup by ID. The
[callback lookup page](timeline-weather-record-view.md#unitinfo-callback-lookup-boundary)
follows slot 42.

MEASURED. UnitTree `+0x38` is zero on all 342 exemplar trees. In each of the 70
trees with groups, the group `+0x28` values and the child IDs at child `+0x1C`
are all distinct. INFERRED: both draw on one ID space within a tree.

MEASURED. `+0x2C` is zero on all 191 exemplar groups and UnitTree `+0x3C` is
zero on all 342 trees. The exemplar does not exercise either bit.

## Unknowns

- The meaning of resource row `+0x18`, and any reader outside this path.
- The caller of `0x00640B10`.
- Uses of property bytes `+0x07` and `+0x2C` and strings `+0x08` and `+0x0C`.
- A caller of BG slot 47, and the meaning of drawable `+0x395`.
- Any reader of CollisionBox byte `+0x0C`.

## Reproduction

Hash both inputs. Disassemble the functions named above from the PE bytes and
read the slot cells of the five tables. For the exemplar, add `0x30` to the
scene offset at file `+0x20` to reach the payload at file `0x99D0`, then read
the word at file `0x99D8`. Walk the node-type rows with the declarations in
world-layout.md and compare the counts given here.

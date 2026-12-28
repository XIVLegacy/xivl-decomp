# PHB surface filter and query fields

This page records how the retail 1.23b client reads the PHB triangle surface
word, the surface aggregates, triangle winding, the GBD tail tables, and the
PHB version. The reviewed `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` and image
base `0x00400000`. All results are static. Addresses are VAs.

`G` is the GBD base. The tree walk, the vertex and triangle tables, and the
grid are described in [PHB branching tree](phb-branching-tree.md). Statements
are instruction observations unless marked as inference or unknown.

## Version gate

`0x00AC06E0` reads the version dword at file `+0x08` and the endian byte at
file `+0x0C`.

| Condition | Result | VA |
|---|---|---|
| Version above `0x120` | Returns 0 | `0x00AC071F..0x00AC0737` |
| Version below `0x118` | Returns 0 | `0x00AC0738..0x00AC0750` |
| Endian byte nonzero | Swaps the resource in place | `0x00AC0751..0x00AC0759` |
| Otherwise accepted | Returns the input pointer | `0x00AC075E` |

The function does not return the version. The bodies that hold its three known
direct calls, at `0x00AC02F5`, `0x00AC038E`, and `0x00AC0490`, do not compare
the outer version again. No layout difference between versions `0x118` and
`0x120` was found in these bodies.

GBD has a separate u16 version at `G+0x0C`. The endian-swap path compares it
with `0x211` at `0x00AC5BD8`. A lower value makes that path write zero to
`G+0x6C` at `0x00AC5BE0`. This write belongs to the swap path only.

The box, sphere, and capsule overlap paths also check two chunk versions.
`0x00B22113` compares `G+0x0C` with `0x212`, and `0x00B21E33` compares the u16
at TBC `+0x08` with `0x100`. A mismatch only calls `0x00E13390`, whose body is a
bare return, and the query continues.

## Surface filter

The filter is eight bytes: u16 mask, u16 expected value, and u32 relation. The
surface word is the u16 at triangle `+0x06`. The client compares
`surface & mask` with `expected & mask`.

| Relation | Triangle passes when |
|---:|---|
| 0 | Masked surface equals masked expected value |
| 1 | Masked surface is at least the masked expected value |
| 2 | Masked surface is at most the masked expected value |
| Other | Never |

The same comparison is in five leaf paths:

| Path | VA |
|---|---|
| Line | `0x00B0C701..0x00B0C752` |
| Radius sweep | `0x00B0D956..0x00B0D9B1` |
| Box overlap | `0x00B20154..0x00B2019B` |
| Sphere overlap | `0x00B20E44..0x00B20E8B` |
| Capsule overlap | `0x00B21898..0x00B218DD` |

The mesh-against-mesh path is different. The dispatch at
`0x00B21D2A..0x00B21D35` passes no filter to `0x00B1E440`, and that function
does not read the surface word.

## Surface aggregates

`0x00B0E7E0` takes the filter and two u16 halves of an aggregate, low then
high. It returns true to reject the whole group.

| Relation | Group is rejected when | VA |
|---:|---|---|
| 0 | `mask & expected & high` differs from `mask & expected` | `0x00B0E83A..0x00B0E84A` |
| 1 | `mask & high` differs from `mask` and is below `mask & expected` | `0x00B0E821..0x00B0E836` |
| 2 | `low & high` is nonzero and above `mask & expected` | `0x00B0E803..0x00B0E820` |
| Other | Never | `0x00B0E837` |

Relation 2 does not apply the mask to `low & high`. With relation 0 and
expected value 0, the helper never rejects a group. The per-triangle test then
does all the filtering.

The five leaf paths above read the GBD pair at `G+0x68` and `G+0x6A`:

| Path | GBD pair | TBD pair |
|---|---|---|
| Line | `0x00B0C436`, `0x00B0C43A` | `0x00B0C68A`, `0x00B0C68E` |
| Radius sweep | `0x00B0D692`, `0x00B0D696` | `0x00B0D8EA`, `0x00B0D8EE` |
| Box overlap | `0x00B2006B`, `0x00B2006F` | Not read |
| Sphere overlap | `0x00B20D7D`, `0x00B20D81` | Not read |
| Capsule overlap | `0x00B2176E`, `0x00B21772` | Not read |

The TBD pair is at TBD `+0x40` and `+0x42`. These paths do not read the TBC
word at `+0x3C`.

The low half is the bitwise AND of the group's surface words and the high half
is their bitwise OR. The helper's bit tests for relations 0 and 1 need that
form and are not valid range tests on a minimum and maximum. File data agrees.
All 5,203 top-level `SEDBPHB` files of a retail 1.23b install were read, and
each stored pair was compared with the surface words of the triangles that the
group references:

| Aggregate | Pairs with members | Equal to AND/OR | Equal to minimum/maximum |
|---|---:|---:|---:|
| GBD | 5,203 | 5,203 | 5,013 |
| TBC `+0x3C` | 236,758 | 236,758 | 232,002 |
| TBD | 236,758 | 236,758 | 232,002 |

The remainders, 190 GBD pairs and 4,756 TBC and TBD pairs each, are the pairs
that the
[PHB collision census](https://github.com/XIVLegacy/xivl-tools/blob/133cc5d5bf274788a7d0cd1c86a370a9d4c618f5/docs/formats/phb-collision.md)
counts as wider than the exact minimum and maximum.

## Masks passed by client queries

Every nonzero filter identified here uses expected value 0 and relation 0. Such
a filter rejects a triangle when any masked bit is set.

| Query | Mask | Rejects | VA |
|---|---:|---|---|
| Camera line | 1 | Bit 0 set | `0x00610E3F` |
| Camera radius | 1 | Bit 0 set | `0x006137A6` |
| [Shade test](../actor/actor-visibility.md#shade-test) line in `0x008426A0` | 1 | Bit 0 set | `0x00842940` |
| Character proxy settle | 2 | Bit 1 set | `0x007D7A96`, `0x007D7DD2` |
| Character proxy contact gather | 2 | Bit 1 set | `0x007D715A` |
| Actor placement line | 2 | Bit 1 set | `0x006611F9` |
| Downward actor lines in `0x007A9D70` | 2 | Bit 1 set | `0x007A9EAE`, `0x007AA167` |
| Ground material line, first probe | 1 | Bit 0 set | `0x007D5E47` |
| Ground material line, second probe | 2 | Bit 1 set | `0x007D5DA7` |
| Base proxy settle `0x00A69660` | None | Nothing | `0x00A69787`, `0x00A69AEE` |

The camera constant is at `0x0103DA28`. The character filter is at proxy
`+0x60`. Constructor `0x007D4560` writes mask 2 at `0x007D45B9`, expected value
0 at `0x007D459F`, and relation 0 at `0x007D45A3`. The
[camera](../actor/camera-collision-query-filter.md) and
[local actor](../actor/local-actor-collision-and-fall.md) pages describe those
queries.

The layout query backend turns the u16 at request `+0x28` into a mask with
expected value 0 and relation 0. A zero word gives no filter
(`0x00A73768..0x00A73785`). Requests are sent through `0x00A95240`:

| Request call | Word at `+0x28` | Word store |
|---|---|---|
| `0x007D4DFC` | Caller argument, 1 from `0x007D5DF0` and 2 from `0x007D5D50` | `0x007D4DF7` |
| `0x007DBB29`, `0x007DBB7D` | 0 | `0x007DBA6A` |
| `0x0080882C`, `0x0080889D` | 0 | `0x0080873E` |
| `0x00A6840B` | 0 | `0x00A6836F` |
| `0x00A95BC4` | 0 | `0x00A95B97` |
| `0x00D85A5D` | 0 | `0x00D859D8` |

The first row carries the two ground material probes. The
[footstep detector](footstep-detector-and-ground-material.md#ground-material)
page describes when the second probe runs.

For the camera and character masks, the two low surface bits give:

| Surface bits 1..0 | Camera | Character |
|---:|---|---|
| 0 | Can hit | Can hit |
| 1 | Rejected | Can hit |
| 2 | Can hit | Rejected |
| 3 | Rejected | Rejected |

No identified query tests bit 2 or a higher bit. This does not prove that those
bits are unused.

## Winding and normals

Line queries hit both faces. `0x00B0EF50` forms
`(v1 - v0) x (v2 - v0)` and its dot product with the query segment. It flips
the numerators by the sign of that product (`0x00B0F043..0x00B0F064`) and
divides by its magnitude (`0x00B0F0AF..0x00B0F0B6`). A zero product is a miss
(`0x00B0F08B..0x00B0F09B`).

The radius sweep is also two-sided. `0x00B0AD00` negates its working normal
when the start center is more than one radius behind the face plane
(`0x00B0AD17..0x00B0AD73`). It then requires the swept sphere to cross the plane
(`0x00B0AD76..0x00B0ADE3`), so neither face is culled. The sphere
overlap path tests distance without a side test (`0x00B20F65..0x00B20FB7`).

Winding still sets the reported normal. `0x00B0E730` returns the normalized
`(v1 - v0) x (v2 - v0)` (`0x00B0E736..0x00B0E7CA`). Bit `0x20` of shape byte
`+0x4B` selects the sign for line and radius hits:

| Bit `0x20` | Reported normal | Line VA | Radius VA |
|---|---|---|---|
| Clear | Winding normal, also on a back-face hit | `0x00B0C89F..0x00B0C8BE` | `0x00B0DC4D..0x00B0DC76` |
| Set | Negated when it points along the query direction | `0x00B0C829..0x00B0C89D` | `0x00B0DBC1..0x00B0DC4B` |

The shape initializer writes `+0x4B = 0x18` at `0x00AFCA2C`, which leaves the bit
clear. `0x00AFD520` can set it, but no caller was found.
[Capsule contact generators](../actor/capsule-contact-generators.md#sidedness)
covers the capsule normal and the vertex swap for mirrored scale.

## GBD tail tables

`G+0x6C` is the u16 entry count of an optional tail directory.

| Offset | Width | Reader-backed meaning | VA |
|---|---:|---|---|
| `G+0x6C` | 2 | Entry count | `0x00A73345` |
| `G+0x70` | 4 | Offset from `G` of a u16 id table | `0x00A73340` |
| `G+0x74` | 4 | No reader found | None |
| `G+0x78` | 4 | Offset from `G` of a u32 block-offset table | `0x00A734DE..0x00A734EB` |

`0x00A73340` searches the id table in order and returns an index or -1.
`0x00A734A0` returns `G` plus the matching block offset. `0x00A73590` does the
same for the fixed id `0x1E` (`0x00A7359F..0x00A735BA`).

The id `0x1E` block holds named attributes. Record offsets below are relative
to the block, and records are `0x20` bytes apart.

| Field | Meaning | Accessor |
|---|---|---|
| Block `+0x0C` | Record count | `0x00A733D0` |
| Block `+0x10` | Record table offset | `0x00A733F0` |
| Record `+0x00` | Data offset | `0x00A73450` |
| Record `+0x04` | Name offset | `0x00A733F0` |
| Record `+0x08` | Data size | `0x00A73410` |
| Record `+0x0C` | Unknown u32 | `0x00A73430` |
| Record `+0x10` | Bit 0 is returned as a flag, meaning unknown | `0x00A73470` |

`0x00AA75F0` finds a record by exact name. The name `RaptureAttribute` is used
at `0x007D420A`. The [footstep detector](footstep-detector-and-ground-material.md)
page describes that per-triangle array. The five filtered leaf paths do not
read the tail, so attribute words do not decide collision there.

The endian-swap path swaps the id and block-offset tables
(`0x00AC5BE6..0x00AC5C3D`). Its header step at `0x00AC4EF0` swaps `G+0x70` and
`G+0x78` but not `G+0x74`.

## Exemplar check

Resource `0x8991030D` is 102,352 bytes with SHA-256
`8afd547a478b95e28af46d687acd516ded01b725382bf593ab9efb0c96138eab`. A parser
that follows the rules above gave these results:

| Check | Result |
|---|---|
| Outer version, endian byte, GBD version | `0x120`, 0, `0x212` |
| Triangles, TBC count | 2,149 and 150 |
| Triangle references reached by the tree | Each triangle exactly once |
| Surface words | 1,537 of value 2 and 612 of value 0 |
| GBD aggregate | Low 0, high 2 |
| GBD, 150 TBC, and 150 TBD aggregates | All match both AND/OR and minimum/maximum |
| Camera mask 1 | Rejects 0 triangles |
| Character mask 2 | Rejects 1,537 triangles and admits 612 |
| Tail | One entry with id `0x1E` |
| Attribute | `RaptureAttribute`, `0x10CA` bytes, two per triangle |
| Shared edges | 3,002 vertex-position edges used once in each direction, none repeated in one direction |

The exemplar agrees with the reader rules. Its only surface words are 0 and 2,
so the install read above is what separates AND/OR from minimum/maximum. The
value at the
unread `G+0x74` table is `0x1150`, which equals the block size. The
[installed tails](footstep-detector-and-ground-material.md) show the same
equality in 4201 files. Its meaning as a size is an inference.

## Limits

- Only the aggregates were checked on every installed PHB. The other file checks
  cover the one exemplar.
- The filters of the solver line queries at `0x00B229BC` and `0x00B28B0A` are
  unknown.
- `0x00AD54A0` and `0x00AD3FA0` pass optional stored filters. Their values are
  unknown.
- The normal rule of the box overlap path is unknown.
- Whether an indirect route calls the shape bit `0x20` setter is unknown.
- The search for readers of `G+0x74` and TBC `+0x3C` covered the query, swap,
  and layout paths named here, not the whole executable.
- No live client run forms part of this finding.

## Reproduction

Check the SHA-256, then disassemble the named ranges from their function
entries at image base `0x00400000`. The tools are Capstone for instructions and
Ghidra or a direct branch scan for cross-references. Parse the exemplar as little-endian data.

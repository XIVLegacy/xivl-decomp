# Camera collision query filter and shape admission

The camera line worker `0x00610D60` and radius worker `0x00613710` query the
layout physics world with one fixed filter. The filter is a conjunction of
four shape-level tests and one triangle-level test. This page states each test
with its source field, then joins it to the layout shapes built by
[the shape creators](../resource/layout-shape-groups-and-flags.md).
The [query filters and mesh hits](camera-transform-inputs.md#camera-query-filters-and-mesh-hits)
section owns the call chain and the mesh hit arithmetic.

## Evidence identity

- Binary: `ffxivgame.exe`, image base `0x00400000`, 15,996,808 bytes, SHA256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
- Tools: ghidra-cli 12.1 disassembly of that image, with PE file bytes for
  constants. All addresses are VAs.
- Labels: STATIC is read from instructions or file bytes. INFERRED is a
  stated join of static facts. UNKNOWN is not resolved by static reading.

## Filter inputs

| Input | Value | Locator |
|---|---|---|
| Group mask, descriptor `+0x2C` | `0x00010006`, groups 1, 2 and 16 | Stores to globals `0x0133DE60` at `0x00610DDC` and `0x0133DE68` at `0x0061378C` |
| Exclusion byte | `3` | `PUSH 3` at `0x00AF9503` in `0x00AF94D0`, forwarded as the `B016E0` argument `[EBP+0x18]` at `0x00B01750` |
| Optional comparator | mask `1`, expected `0`, relation `0` (equal) | Bytes `0100 0000 00000000` at `0x0103DA28`, pushed at `0x00610E3F` |

The comparator bytes are `u16 mask`, `u16 expected` and `u32 relation`. The
comparison routine `0x00B06950` computes `(word & mask) == (expected & mask)`
for relation 0 (`0x00B06991..0x00B06994`).

## Shape-level admission

The line enumerator tests each candidate shape record in this order
(STATIC, `0x00B0CAF3..0x00B0CB38`):

1. `shape[+0x4B] & exclusion` must be zero (`0x00B0CAF6`). With exclusion 3,
   flag bits `0x01` and `0x02` must both be clear.
2. `shape[+0x4B]` must have bit `0x10` set (`0x00B0CAFE`).
3. Bit `shape[+0x4C]` of the group mask must be set (`0x00B0CB0C..0x00B0CB13`),
   so the group byte must be 1, 2 or 16.
4. When the comparator is supplied and `shape[+0x4A]` is not 8 (`0x00B0CB24`),
   `shape[+0x4E] & 1` must be zero (`0x00B0CB2A..0x00B0CB36`).

The radius enumerator repeats these tests at `0x00B0DF57..0x00B0DF9A`. The
exclusion reaches the line enumerator as its third argument: `0x00B006B0`
pushes it at `0x00B007A0` and `0x00B0CA00` reads it at `0x00B0CAE7`. Type-8 shapes skip test 4 and instead apply the comparator to
each triangle.

## Triangle-level admission

For a type-8 mesh the leaf reads the 16-bit word at triangle record `+0x06`
and applies the same comparator (`0x00B0C707..0x00B0C752` for the line,
`0x00B0D956..0x00B0D9B1` for the radius). The word is the PHB triangle
`surface`, read at `+0x06` of the eight-byte triangle record per
[phb-collision](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/formats/phb-collision.md).
A triangle is therefore ignored by both camera queries exactly when its
surface word is odd. The mask is the single bit `0x0001`. Surface 2, 4, 6 and
120 are admitted.

The retail PHB census of 3,494,118 triangles lists 301,550 odd-surface
triangles (surface 1: 86,084, 3: 16,600, 5: 185,721, 7: 13,145) and
3,192,568 even-surface triangles (0: 2,326,169, 2: 496,761, 4: 300,190, 6:
68,939, 120: 509). The counts come from the tracked phb-collision census.

## What the camera queries admit

| Source | Group | Flags `+0x4B` after setup | Admitted | Reason |
|---|---|---|---|---|
| Attribute mesh, group byte 1 (8405 nodes) | 1 | `0x18` | Yes, even-surface triangles only | Group 1 is bit `0x2` of the mask. The shape word is 0 and type 8 skips the shape comparator |
| Attribute mesh, group byte 16 (1212 nodes) | 16 | `0x18` | Yes, even-surface triangles only | Group 16 is bit `0x10000` of the mask |
| Attribute mesh, group byte 2 (321 nodes) | 2 | `0x18` | Yes, even-surface triangles only | Group 2 is bit `0x4` of the mask |
| CollisionBox, classification byte `+0x0F` bit 0 clear (525 of 541 nodes) | 2 | `0x18` | Yes | Group 2 passes and the shape word bit 0 is clear |
| CollisionBox, classification byte `+0x0F` bit 0 set (16 nodes) | 2 | `0x18` | No | Shape word bit 0 is set, which the comparator rejects (INFERRED from `0x00AAC6A2..0x00AAC6A6` and `0x00AFC7C3`) |
| TriggerBox | 5 | bit 0 set (INFERRED) | No | Group 5 is outside the mask and exclusion 3 rejects bit 0 |
| ScreenEnv box | 14 | bit 0 set (INFERRED) | No | Group 14 is outside the mask and exclusion 3 rejects bit 0 |
| Occlusion shape | 0 | `0x18` | No | Group 0 is outside the mask |
| Character bodies | 6, 7 or 31 | not applicable | No | None of 6, 7 or 31 is in `0x00010006` per the [matrix page](../resource/attribute-resource-and-scene-binding.md#character-group-index-and-collision-matrix) |

The counts in the Attribute rows are the census of
[xivl-tools world-layout](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/formats/world-layout.md).
The camera mask is bits 1, 2 and 16, and the three Attribute group values in
retail layouts are exactly 1, 16 and 2. The group test therefore removes no
Attribute shape. Only the shape flag bits, the shape word and the triangle
surface parity remove geometry.

Layout classes other than the five above (BGParts and BGChip render models,
Vfx, PositionMarker, ResourceReference) have no creator that reaches the
manipulator `+0x38` add-shape call in the trace behind this page. Whether a
prop, door or water surface blocks the camera is decided only by whether an
Attribute or CollisionBox instance covers it. No other source of camera
blocking is established (UNKNOWN for water and for scheduler-driven doors,
because their layout instances are not joined here).

## Retail behavior to reproduce

A consumer building the same query admits geometry as follows:

1. Keep one record per layout shape, not per triangle: shape kind (type 8 mesh
   or primitive), group (Attribute `+0x28` or CollisionBox `+0x0E`, masked to
   five bits), the shape word (0 for Attribute meshes, classification byte
   `+0x0F` low three bits for CollisionBox) and the flags byte (`0x18`).
2. Admit a shape only when its group is 1, 2 or 16. For retail layouts this
   admits every Attribute mesh and every CollisionBox.
3. For a primitive shape, also require `word & 1 == 0`, which drops the
   CollisionBox nodes whose `+0x0F` bit 0 is set.
4. For a mesh shape, skip every triangle whose surface word is odd. Surface
   parity is the retail leaf test and is unrelated to the exclusion byte 3.
5. Do not add character, TriggerBox, ScreenEnv or Occlusion bodies to the
   camera world.
6. Build non-box CollisionBox kinds from sphere, capsule or hemisphere
   primitives (classification byte `+0x0D` values 1, 2 and 4), and the thin
   slab for value 3, instead of a unit box. The radius query
   [never hits](#not-established) a hemisphere.

Exclusion byte 3 and the triangle mask 1 are distinct tests on distinct
fields. A face-level exclusion of `surface & 1` reproduces test 4's triangle
form for Attribute meshes and nothing else.

## Not established

The
[non-mesh query leaves](../resource/layout-shape-groups-and-flags.md#non-mesh-query-leaves)
identify the routines per shape type. The radius leaf `0x00B0B040` skips types
above 3, which includes the hemisphere CollisionBox kind. [Ray tests](convex-collision-primitives.md#ray-tests)
records the hit arithmetic of the line leaves. The arithmetic of the radius leaf
is not traced, so its hit points against boxes, spheres and capsules are
UNKNOWN. Line and radius queries hit both faces of a mesh
triangle, as [PHB winding and normals](../resource/phb-surface-and-query-fields.md#winding-and-normals)
records. No live camera position or hit was observed.

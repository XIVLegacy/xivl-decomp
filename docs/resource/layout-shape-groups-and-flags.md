# Layout physics shapes: creators, groups, flags and shape words

Four layout base-object classes build native rigid-body shapes through the
shared `LayRigidBodyManipulator`. This page lists what each creator writes to
the shape record bytes `+0x4B` (flags), `+0x4C` (group) and `+0x4E` (shape
word), and which serialized field supplies each value. The
[Attribute page](attribute-resource-and-scene-binding.md) owns the type-8 mesh
route. The [camera query filter](../actor/camera-collision-query-filter.md)
applies these values to the camera queries.

## Evidence identity

- Binary: `ffxivgame.exe`, image base `0x00400000`, 15,996,808 bytes, SHA256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
- Tools: ghidra-cli 12.1 disassembly and decompilation of that image, with the
  vtable catalog `config/ffxivgame.vtable_slots.jsonl`. Constants were read
  from the PE file bytes. All addresses are VAs.
- Labels: STATIC is read from instructions or file bytes. INFERRED is a
  stated join of static facts. UNKNOWN is not resolved by static reading.

## Shape record defaults

Every shape constructor calls the record initializer `0x00AFC9E0`. The
callers `0x00AFCA40`, `0x00AFCE20`, `0x00AFD140`, `0x00AFDF30`,
`0x00AFDC90`, `0x00AFE410`, `0x00AFE880`, `0x00B04C30` and `0x00B05770` all
reach it. It writes byte `+0x4B = 0x18` at `0x00AFCA2C`, byte `+0x4C = 0` at
`0x00AFCA30` and word `+0x4E = 0` at `0x00AFCA33` (STATIC). A shape therefore
starts with flag bit `0x10` set, bits `0x01` and `0x02` clear, group 0 and
shape word 0.

The manipulator setters write one field each (STATIC):

| Manipulator slot | Routine | Record write |
|---|---|---|
| 14, vtable `+0x38` | `0x00A78FE0` | Builds a shape from a descriptor, then calls `0x00AFC7B0` with descriptor word `+0x08` at `0x00A7929D` |
| 26, vtable `+0x68` | `0x00A79C80` | Group byte through `0x00AFA040`, `0x00AFC770` |
| 24, vtable `+0x60` | `0x00A79A50` | Inverts its argument, then flag bit `0x01` through `0x00AFC7F0` |
| 18, vtable `+0x48` | `0x00A799D0` | `RET 4` no-op |

`0x00AFC7B0` stores its argument to shape word `+0x4E` at `0x00AFC7C3`.
`0x00AFC770` stores the group byte to `+0x4C` at `0x00AFC782`. Values of
`0x20` or more are reduced to five bits by `0x00AFA040`. Slot 24 with a true
argument leaves flag bit `0x01` clear. Slot 24 with false sets it.

Descriptor types accepted by `0x00A78FE0` select constructors. Type 0 calls
`0x00AFC070`, which builds a BoxShape (vftable written by `0x00AFD140`). Type 1
calls `0x00AFC150` and a SphereShape (`0x00AFCA40`). Type 3 calls `0x00AFC1C0`
and a CapsuleShape (`0x00AFCE20`). Type 6 calls `0x00AFC330` and a
HemiSphereShape (`0x00AFDF30`). Type 8 is the triangle-mesh route of the
Attribute page, and type 9 reaches `0x00AC0350` for the placed PHB mesh.

## Creators and their values

| Creator class and slot | Routine | Shape | Group written | Slot 24 argument | Shape word |
|---|---|---|---|---|---|
| `RaptureAttributeBaseObject` 52 | `0x00AA8480` | Type-9 PHB mesh | `u8(data+0x28)` through slot 26 at `0x00AA85C8` | 1 (bit 0 clear) | 0 |
| `RaptureCollisionBoxBaseObject` 40 | `0x00AAC4B0` | Box, sphere, capsule or hemisphere by classification byte `+0x0D` | Classification byte `+0x0E` through slot 26 at `0x00AACA61` | 1 (bit 0 clear) | Classification byte `+0x0F` bits 0 to 2 |
| `RaptureTriggerBoxBaseObject` 41 | `0x00AB4320` | Box-like primitive | Constant 5 pushed at `0x00AB48C3` | 0 (bit 0 set) | Not traced |
| `RaptureScreenEnvBaseObject` 254 | `0x00AB16F0` | Box-like primitive | Constant `0x0E` pushed at `0x00AB1902` | 0 (bit 0 set) | Not traced |

`RaptureOcclusionBaseObject` slot 40, `0x00AAF0F0`, builds a shape through the
same manipulator but contains no call through manipulator vtable `+0x68`,
`+0x60` or `+0x48`, so its group stays at the default 0 (STATIC absence of
those calls). The Stella class vtables share every routine above.

The class data pointers come from base-object slot 8 (`0x008D5570`, returning
the stored node pointer at object `+0x04` of the subobject). The Attribute
group is the byte at node `+0x28` (`0x00AA85BC`). The CollisionBox accessors
read node `+0x0D` at `0x00AAC187` (slot 39), node `+0x0E` at `0x00AAC19B`
(called from `0x00AACA4E`) and node `+0x0F` at `0x00AAC69F`.

## CollisionBox classification word

The serialized word at CollisionBox node `+0x0C` is read as four bytes
(STATIC, `0x00AAC4B0`):

| Byte | Use |
|---|---|
| `+0x0C` | Not read by the creator |
| `+0x0D` | Shape kind, read through the `switch` at `0x00AAC6D3` |
| `+0x0E` | Shape group |
| `+0x0F` | Bit 0 to descriptor word bit 0, bit 1 to bit 1, bit 2 to bit 2 (`0x00AAC6A2..0x00AAC6B6`) |

Byte `+0x0D` selects the descriptor. A value above 4 skips shape creation at
`0x00AAC6CD` and returns null.

| `+0x0D` | Descriptor type | Extents written (all scaled by the placed axis lengths) |
|---|---|---|
| 0 | 0, box | Half extents `0.5` times each axis (`0x00F62F60` is binary32 `0.5`) |
| 1 | 1, sphere | Radius `0.5` times the first axis (`0x00F59898` is binary64 `0.5`) |
| 2 | 3, capsule | Radius `0.5` times the first axis, length the second axis unhalved |
| 3 | 0, box | Z half extent uses `0x010A64B0`, binary32 `0.005`, so a thin slab |
| 4 | 6, hemisphere | `(0.5, 1, 0.5)` times the three axes |

The shape transform is then offset by `0.5` of a vertical scale term
(`0x00AAC894`, `0x00F59898`), which is consistent with a unit box whose Y runs
from 0 to 1 (INFERRED). The per-axis factor comes from a call through
instance vtable `+0x70` at `0x00AAC555`, whose source is not traced here
(UNKNOWN).

Across all 541 CollisionBox nodes of the census in
[world-layout.md](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/formats/world-layout.md),
byte `+0x0E` is `0x02` on every node, so every CollisionBox shape gets group 2.
Byte `+0x0F` is 0 on 19, 2 on 45, 4 on 348, 5 on 16 and 6 on 113 nodes. Bit 0
of the shape word is therefore set on exactly the 16 nodes with value 5. The
[zone geometry census](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/formats/zone-geometry.md)
lists classification words `0x02020000` (689), `0x06020000` (133) and
`0x02020100` (10) for one export, so kind 0 dominates and kind 1 occurs.

## Attribute group census

The Attribute data byte `+0x28` is 1 on 8405 nodes, 16 on 1212 nodes and 2 on
321 nodes (census in the same world-layout page). Values `1`, `16` and `2`
are the only values, all below `0x20`.

## Shape type values

STATIC. Each shape constructor stores its kind in record byte `+0x4A`. The
class names come from the RTTI of the
`SQEX::CDev::Engine::Phieg::RigidDynamics` vtables. For kinds 0 to 7 the
constructor writes the vtable. For kind 8, `0x00AFD590` writes the
`TriangleMeshShape` vtable (store at `0x00AFD5BE`) and calls the record
constructor `0x00AFDC90`.

| `+0x4A` | Class | Constructor store |
|---|---|---|
| 0 | `BoxShape` | `0x00AFD1B7` |
| 1 | `SphereShape` | `0x00AFCA9A` |
| 2 | `PlaneShape` | `0x00B04CA7` |
| 3 | `CapsuleShape` | `0x00AFCE71` |
| 4 | `CylinderShape` | `0x00AFE8D1` |
| 5 | `EllipseShape` | `0x00AFE487` |
| 6 | `HemiSphereShape` | `0x00AFDFA7` |
| 7 | `ConvexShape` | `0x00B057C5` |
| 8 | `TriangleMeshShape` | `0x00AFDCB5` |

The CollisionBox kinds therefore give types 0, 1, 3, 0 (thin slab) and 6.

## Non-mesh query leaves

STATIC. Three query kinds dispatch on the candidate's `+0x4A`. Type 8 takes a
mesh routine in each.

Line query: `0x00B0C970` calls `0x00B09E10` for a non-mesh shape, which jumps
through the eight entry table at `0x00B0A488`.

| Type | Arm | Leaf calls |
|---|---|---|
| 0 box | `0x00B09E59` | `0x00E26100` |
| 1 sphere | `0x00B09F95` | `0x00E26640` |
| 2 plane | `0x00B09FD4` | `0x00E26590` |
| 3 capsule | `0x00B0A070` | `0x00E26EE0` |
| 4 cylinder | `0x00B0A18A` | `0x00E26740` |
| 5 ellipse | `0x00B0A29B` | `0x00B0EA70`, `0x00E26A00` |
| 6 hemisphere | `0x00B0A2D3` | `0x00B0EA70`, `0x00E26BD0` |
| 7 convex | `0x00B0A30B` | `0x00B04FF0`, `0x00E27010`, `0x00E2EE60`, `0x00B04F70` |

Radius query: the enumerator `0x00B0DD30` calls `0x00B0B040`, which jumps
through the four entry table at `0x00B0BE7C` for types 0 to 3 and returns with
its hit byte clear for any higher type (`0x00B0B068..0x00B0B072`). Cylinder,
ellipse, hemisphere and convex shapes are therefore never hit by this leaf.

Body overlap: `0x00B06240` sends types 4 to 7 to the pair dispatcher
`0x00B1D3A0` and other non-mesh types to `0x00B13D20`
(`0x00B063C6..0x00B063F7`). Type 8 goes to `0x00B21C10`. `0x00B13D20` indexes a
4 by 4 table at `0x010A9F00` by the two shape types. `0x00B1D3A0` switches on
both types. For a querying capsule the routine per candidate is:

| Candidate | Pair routine |
|---|---|
| Box | `0x00B17830` |
| Sphere | `0x00B181F0` |
| Plane | `0x00B18420` |
| Capsule | `0x00B187D0` |
| Cylinder | `0x00B1B200` |
| Ellipse | `0x00B1B8D0` |
| Hemisphere | `0x00B1C030` |
| Convex | `0x00B1CC10` |

[Convex collision primitives](../actor/convex-collision-primitives.md) records the ray tests of
the line leaves and the solver that the type 4 to 7 pairs use. The arithmetic
inside the radius leaf was not traced.

## Remaining conditions

The Attribute enable property can clear the mesh shape flag `0x10` and the
body bit `0x1000` through the Attribute path. No equivalent forward appears in
`0x00AAC4B0`, so the CollisionBox shape keeps `0x18` at creation (STATIC).
Later writers of the flag byte, the scale vector behind instance vtable
`+0x70` and the arithmetic of the non-mesh radius leaf are UNKNOWN.

Reproduce with disassembly of `0x00AAC4B0..0x00AACAE8`, `0x00AA8480..0x00AA85DD`,
`0x00AB4320`, `0x00AB16F0`, `0x00AFC7B0`, `0x00AFC770`, `0x00AFC7F0` and
`0x00AFC9E0..0x00AFCA3A`, plus the jump table at `0x00AACAEC`. For the query
leaves, disassemble `0x00B09E10`, `0x00B0B040`, `0x00B063A6..0x00B063FC`,
`0x00B13D20` and `0x00B1D3A0`, and read the tables at `0x00B0A488`,
`0x00B0BE7C`, `0x010A9F00` and `0x00B1D6CC`.

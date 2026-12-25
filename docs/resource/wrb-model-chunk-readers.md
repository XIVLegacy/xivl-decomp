# WRB model chunk readers and GTEX formats

This page records which functions read the WRB model chunks that had no
tracked reader, how a skinned vertex reaches its ENVD joint, how morph shapes
and hidden polygon groups change a mesh, and the full GTEX format table.

## Identity and method

The reviewed `ffxivgame.exe` is the retail 1.23b client, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. Instructions were read with
Capstone on the original PE bytes, and cross references with ghidra-cli.
RTTI names come from the complete object locators in the image. Installed
files were read with a bounded Python parser. All results are static. No
client execution or live rendering was observed.

Multi-byte chunk fields below are big-endian unless a row says otherwise. The
float at MINS HEAD `+0x10` is the one little-endian exception. Payload offsets
count from the end of the 16-byte chunk header. "Mesh" is the runtime object
that `0x00C8DC10` fills from one MESH chunk, and "tag" is its MeshDrawTag,
which holds the Mesh at `+0x1C`. An absent caller means that a scan of every
byte in `0x00401000..0x00F3D000` found no `E8` or `E9` branch to the function
and that the image holds no pointer to it. Computed calls are outside that
scan.

## Reader table

| Chunk | Reader | Result in this client |
|---|---|---|
| SHAP | `0x00C8F660`, called at `0x00C8EAF7` | Used, see morph shapes |
| PGRP | `0x00C8F620`, called at `0x00C8E928` | Used, see polygon groups |
| MIMS | `0x00C8F5C0`, called at `0x00C8EC89` | Used, see vertex animation |
| RSID | `0x00C8F990` | 16 bytes, stored at Mesh `+0x30` |
| PRID | `0x00C8FA90` | 16 bytes, stored at Mesh `+0x40` |
| RSTP | `0x00C8FA20` | Dword, stored at Mesh `+0x50` (`0x00C8DDE6`) |
| PRTP | `0x00C8FB20` | Dword, stored at Mesh `+0x54` (`0x00C8DE16`) |
| GXDL | `0x00C8FBD0` | Accessor exists, no caller, not used |
| STRM | none | Tag used only by a chunk writer, `0x00C93900`, which has no caller |
| PMSC, PMS, PSI, PSB | `0x00C926E0`, `0x00C926B0`, `0x00C92660`, `0x00C92700` | Belong to the PRT stream resource, not to a model |
| MDC2 | none | Not a chunk tag in this client |

The bytes `MDC2` occur twice in the image. The one at `0x00F6EB5C` is the tail
of `RSA-MDC2`, and the one at `0x00F6EB6C` is a string of its own. Both sit
among cipher and digest names such as `RC4-40`. INFERRED: they are digest names
from a third-party library.

`0x00C93AA0` writes a stream chunk with default tag STMS at `0x01107540`. Like
the STRM writer, it has no caller. The write-back helpers `0x00C8F540` (RSID),
`0x00C8F570` (PRID), `0x00C8FA60` (RSTP) and `0x00C8FB60` (PRTP) have none
either.

### Resource identifier chunks

`0x00C78050`, called at `0x00C7680B`, collects the four identifier chunks of
every mesh into parallel lists at model node `+0x44`. It skips a mesh whose
RSID is all zero (`0x00C7818D..0x00C7819B`), removes repeated RSIDs
(`0x00C78233..0x00C78264`), and reads PRTP only when PRID is nonzero
(`0x00C7828C..0x00C782A9`). The consumer of that list was not identified.
A nonzero RSID also selects identifier matching in the
[material binding](floor-model-render-path.md#selected-material-binding).
INFERRED: RSTP and PRTP hold the types of the RSID and PRID resources.

### PRT stream chunks

`0x00C7A450` constructs `PRTStreamResourceNode`, whose vtable is
`0x010FB514`. It checks `SEDBprt` and a version dword of at least 2 through
`0x00C7A920`. That function byte-swaps the version when file byte `+0x0C` is 1
but compares the unswapped dword (`0x00C7A954..0x00C7A967`). The constructor
then finds chunk `PRTC` from file `+0x30` (`0x00C7A5BA..0x00C7A5C2`)
and starts the reader `0x00C909A0`. `0x00C91370` then converts one PSI per
step and `0x00C91100` advances the PSI, PMS and PMSC counters.

| Chunk | Field | Use |
|---|---|---|
| PRTC HEAD | `+0x04` | PMSC count (`0x00C91318`) |
| PRTC HEAD | `+0x08` bit 8, bit 0 | Selects transforms `0x00C90450` and `0x00C90860` of the PSB data (`0x00C90A0F`, `0x00C90A5C`) |
| PRTC HEAD | `+0x0C` | PSB data byte size (`0x00C909D8`) |
| PMSC HEAD | `+0x14` | PMS count (`0x00C91245`) |
| PMSC NAME | `+0x00` | Name of the group (`0x00C913D2`) |
| PMS HEAD | `+0x04` | PSI count (`0x00C91176`) |
| PSI | `+0x00` | Byte offset into the PSB data (`0x00C914F0`) |
| PSI | `+0x04` | Byte size, copied as is, and kept divided by 4 (`0x00C91473..0x00C91495`) |
| PSI | `+0x08` | Dword kept beside the data pointer (`0x00C9145E`) |

`0x00C90860` walks dword tokens. A token with bit 0 set copies earlier output
through `0x00C90780`, with a 10-bit field from bit 1 and a 13-bit field from
bit 11 (`0x00C90786..0x00C9079A`). A companion class,
`PRTBlockSetResourceNode`, checks `SEDBpbs` with version at least 1 through
`0x00C7A980`, with the same unswapped compare (`0x00C7A9B4..0x00C7A9C7`). It is
built by `0x00C7A680`. No `SEDBprt` or `SEDBpbs` signature was found in the
installed sample below.

## MESH HEAD bytes

The HEAD payload is 16 bytes. The stream and envelope counts at `+0x02` and
`+0x03` are owned by [the ENVD producer](mesh-envelope-producer.md) and
[the vertex declaration page](wrb-vertex-declaration.md).

| Offset | Meaning | Evidence |
|---|---|---|
| `+0x00` bit 1 | Mesh `+0x132`, returned by MeshDrawTag slot 8 `0x00C452B0` | `0x00C8DF19..0x00C8DF20` |
| `+0x00` bit 2 | Mesh `+0x130`, admits the per-instance vertex stream | `0x00C8DF26..0x00C8DF32`, tested at `0x00C73141` |
| `+0x01` | PGRP count, Mesh `+0x100` | `0x00C8E909..0x00C8E90E` |
| `+0x08` | Vertex count, u16, Mesh `+0x7A` | `0x00C8DCD0..0x00C8DCF6` |
| `+0x0A` | Triangle count, u16, Mesh `+0x7C` | `0x00C8DCFA..0x00C8DD15` |
| `+0x0C` | SHAP count, Mesh `+0x102` | `0x00C8EA87` |
| `+0x0D` | MIMS count | `0x00C8EC56` |
| `+0x0E` | Draw order key, Mesh `+0x110` | `0x00C8DF0F..0x00C8DF13` |

For the order key, `0x00C4F6F0` puts every tag of a drawable into an ordered
map under Mesh `+0x110` (`0x00C4F77B..0x00C4F797`). The map compares keys as
signed values (`0x00C52050..0x00C52055`). The function then appends the tags
in map order to the tag list at drawable `+0x398`
(`0x00C4F7FF..0x00C4F843`). A lower byte therefore comes first in that list.

For bit 2, the route `0x00C3B342` to `0x00C44B30` creates an object at tag
`+0x114` and calls `0x00C73120`, which adds a vertex stream of stride `0x30`.
`0x00C44C00` sends the active byte of that object as shader bool 1.
INFERRED: this is hardware instancing.

The virtual caller of slot 8 was not identified, so the effect of bit 1 is
unknown. In the sample below, 60 of 1344 `data/` meshes had byte `+0x00` equal
to 2, and most of their material names contain `mizu`, `nami` or `wat`.
No read of `+0x04..+0x07` or `+0x0F` was seen in `0x00C8DC10`. Byte `+0x07` is
nonzero in many files and its meaning is unknown.

## Polygon groups

A PGRP payload is:

| Offset | Meaning |
|---|---|
| `+0x00` | Triangle count (`0x00C72BA4`) |
| `+0x04` | Payload offset of a u16 triangle ordinal array |
| `+0x08` | Payload offset of the NUL-terminated name (`0x00C42269`) |

A nonzero byte for the group in tag `+0x3C` hides the listed triangles. The
[attribute byte
finding](../actor/appearance-color-rows.md#effect-of-the-attribute-bytes-on-indices)
owns the name match, the byte write and the index rewrite, and labels the hiding
across an appearance change INFERRED.

## Morph shapes

A SHAP payload is a named sparse set of position deltas:

| Offset | Meaning | Evidence |
|---|---|---|
| `+0x00` | Pair count | `0x00C45164` |
| `+0x04` | Payload offset of pairs of u16 vertex index and u16 delta index | accessor `0x00C45160` |
| `+0x08` | Delta count | `0x00C451E4` |
| `+0x0C` | Payload offset of float triples, stride 12 | accessor `0x00C451E0` |
| `+0x10` | Payload offset of the NUL-terminated name | `0x00C43219` |
| `+0x14` | Initial weight, float32 | `0x00C3B52B..0x00C3B549` |

`0x00C42DE0` applies one shape to vertex stream 0. It writes to the private
buffer at tag `+0x13C` when present, otherwise to the shared Mesh buffer
(`0x00C42DEE..0x00C42E03`). Each delta is multiplied by the weight and added to
xyz of the addressed vertex. Only the position changes. Normals and tangents
are not updated by this function.

When Mesh `+0xD8` is set, positions are packed. The scaled delta is divided by
the vector at tag `+0x4C..+0x58`, multiplied by 32767.0 (`0x010B2FA8`) unless
Mesh `+0xDC` is 4, truncated, and added to three words
(`0x00C42F80..0x00C43049`). Otherwise it is added as float32
(`0x00C4313F..0x00C431AC`).

### Weight source

The drawable keeps a list of name and float weight records at `+0x370`. The
[weapon row
page](../actor/weapon-visual-row-attributes.md#named-shapeweight-update) owns
the setter `0x00C3B630`. `0x00C3B400` seeds the list with one record per SHAP,
holding its name and its initial weight (`0x00C3B52B..0x00C3B5B3`). It is
called from `0x00C5027E` and `0x00C50E2D`. `0x00C3AB40` applies the list:

1. It resets each tag through `0x00C41EC0`.
2. It compares each SHAP name with the list names exactly
   (`0x00C3ACA3..0x00C3ACDB`, `0x00C3CAC0`).
3. It skips a weight that is not greater than 0.00001, the float at
   `0x00FEE2B4` (`0x00C3AD01..0x00C3AD0E`).
4. When drawable `+0x396` bit 1 is set, it first makes the private vertex
   buffer through `0x00C42C80` (`0x00C3AD14..0x00C3AD21`).
5. It applies the shape through `0x00C431F0` (`0x00C3AD41`).

Three call sites reach `0x00C3AB40`:

- `0x006BE4AF`, near the end of mode 3 of the CharaVisual method `0x006BE3D0`.
- `0x008DBFBD`, the weapon appearance row, after its weight columns.
- `0x00852EA9`, the end of a per-update blend step. `0x00852D90` moves each
  active entry linearly from the float at `+0x28` to the float at `+0x2C` over
  the integer step count at `+0x24`. It stores the weight through `0x00C3B630`
  at `0x00852E57` and sets bit 1 at `0x00852E91` before applying.

So stored initial weights, appearance code and a timed blend supply the
weights. No per-frame skeletal animation source was found among these callers.

## Vertex animation

MIMS holds one more vertex stream per animation frame. The payload uses the
STMS header and descriptors. `0x00C8DC10` makes one vertex buffer per MIMS and
stores them in the vector at Mesh `+0x114`. It then moves the position element
to stream Mesh `+0x128` and adds a second position element, native usage 11,
on the next stream (`0x00C8EF9A..0x00C8F018`). A colour element is handled the
same way with native usage 10 (`0x00C8F01D..0x00C8F0B3`).

The input is the named value `mimePercent`. `ModelInstanceNode` slot 4,
`0x00C346C0`, compares the name and calls `0x00C343E0`. That function divides
the value by 100.0. The integer part modulo the frame count selects a frame,
and the fraction is the blend toward the next frame, which wraps
(`0x00C343F7..0x00C34447`, `0x00C344BB`). Two paths follow:

- With component `+0xA9` bit 1 set, `0x00C41CD0` binds both frames as vertex
  streams.
- Otherwise the CPU blends four 16-bit lanes per vertex into a component
  buffer (`0x00C34570..0x00C345C3`).

The sample below holds no MIMS chunk. The code is present, but use by an
installed model is not shown.

## Join from vertex to ENVD joint

An ENVD entry lists its own vertices and weights:

| Offset | Meaning |
|---|---|
| `+0x00` | u16 payload offset of the joint name |
| `+0x02` | u16 influence count `n` |
| `+0x04` | u16 payload offset of `n` u16 vertex indices |
| `+0x06` | u16 payload offset of `n` u8 weights |
| `+0x08..+0x0D` | Repeats `+0x02..+0x07` |
| `+0x0E` | u16, zero in the checked files |

Only the name offset has a known reader. The other fields are observed from
file data. The client gets its influences from the vertex stream instead:

- Native usage 15, `TEXCOORD7`, holds four byte indices. Index `i` is the
  ordinal of ENVD entry `i` inside the same MESH.
- Native usage 14, `TEXCOORD6`, holds four byte weights, with 255 as one.

This was checked by building, for every vertex, the set of joints and weights
from the ENVD lists and from the stream. In 107 meshes from a one in 80 sample
of `client/chara` models, all 63758 vertices matched in both joints and
weights. The reversed roles of the two elements did not match.

The runtime side agrees. `0x00C6C1F0` fills palette entry `i` from the name of
ENVD entry `i`, as described in
[palette initialization](skeleton-output-pointer-initialization.md).
`0x00C6C160` submits three float4 rows for entry `i` starting at vertex
register `21 + 3 * i` (`0x00C6C1A7`, `0x00C6C1BA..0x00C6C1CC`). Register 21 is
the base of `jointMatrices` in the
[constant tables](model-draw-context-matrix-registers.md). The
[lighting page](chara-lighting-model.md) records that the character vertex
shader multiplies its blend index by 3. INFERRED from these parts: the stream
index is multiplied by 3 and selects the joint matrix of that ENVD entry.

## MINS HEAD fields

The [component hierarchy
finding](floor-model-visibility.md#component-hierarchy-matrix) owns the node
index at `+0x00` and the mesh index at `+0x04`. The [MINS
transfers](floor-model-render-path.md#mins-head0x10-transfer) and the [material
finding](floor-material-alpha.md) own the bytes at `+0x08..+0x0B` and the list
at `+0x0C`. This page adds the consumer of the float at `+0x10`, which is
stored at component `+0x24`. The transfer copies the four bytes without a swap
(`0x00C5016D..0x00C50172`), so the stored float is little-endian.

The MeshDrawTag draw route `0x00C444E0` reads component `+0x24` at `0x00C44567`
when context byte `+0x77A` is set, and otherwise uses the 0.0 constant at
`0x00FB7A64`. It passes the value to `0x00C47D00`, which stores context
`+0x648`. The [shadow map page](projection-shadow-map.md) shows that the depth
drivers use `+0x648` in place of the general bias `+0x644` when it is not
negative. INFERRED from that join: the float is a per-component shadow depth
bias, and the stored value -1.0 selects the general bias.

## Installed models

The sample read every third model file under `client/chara` and every twentieth
file of `data/`. A chunk size includes its header.

| Item | `client/chara` | `data/` |
|---|---:|---:|
| Files read | 3318 | 7009 |
| WRB trees | 3229 | 495 |
| MESH | 3601 | 1344 |
| ENVD | 30163, 48 to 196648 bytes | 16, 64 to 4384 bytes |
| PGRP | 4533, 40 to 3272 bytes | 0 |
| SHAP | 4674, 68 to 16556 bytes | 0 |
| MIMS, GXDL, STRM | 0 | 0 |
| RSID, RSTP, PRID, PRTP | one each per MESH, all zero | one each per MESH, all zero |
| STMS | two per MESH | two per MESH |

In every sampled MESH the HEAD counts for PGRP, SHAP, ENVD and MIMS equal the
number of child chunks. Every PGRP triangle ordinal is below the triangle
count. Every SHAP vertex index is below the vertex count, and every SHAP delta
index is below its delta count. Common group names start with `atr_` and common
shape names with `shp_`.

The order byte `+0x0E` is 255 in 3450 of the 3601 `client/chara` meshes. The
MINS float is -1.0 in 2148 of 2188 `client/chara` components and in all 610
`data/` components. Of the other 40 values, 38 lie from 0.003 to 0.05 and two
are 100.0. The initial SHAP weight is 0.0 in 4657 shapes and 1.0 in 17.

## GTEX formats

The [GTEX loader page](gtex-pwib-loader.md) owns the header, the upload
arithmetic and the cube face order. The API table at `0x00F637B8` has 36
entries. The word after entry 35 no longer belongs to it.

| Index | Label | D3DFORMAT | Bits per pixel |
|---:|---|---|---:|
| 0 | `none` | 0 | 0 |
| 1 | `X1R5G5B5` | 24 `X1R5G5B5` | 16 |
| 2 | `R5G6B5` | 23 `R5G6B5` | 16 |
| 3 | `X8R8G8B8` | 22 `X8R8G8B8` | 32 |
| 4 | `A8R8G8B8` | 21 `A8R8G8B8` | 32 |
| 5 | `B8` | 50 `L8` | 8 |
| 6 | `G8B8` | 0 | 16 |
| 7 | `A16B16G16R16F` | 113 `A16B16G16R16F` | 64 |
| 8 | `A32B32G32R32F` | 116 `A32B32G32R32F` | 128 |
| 9 | `R32F` | 114 `R32F` | 32 |
| 10 | `X8B8G8R8` | 33 `X8B8G8R8` | 32 |
| 11 | `A8B8G8R8` | 32 `A8B8G8R8` | 32 |
| 12 | `D16` | 80 `D16` | 0 |
| 13 | `D16F` | 80 `D16` | 0 |
| 14 | `D24X8` | 77 `D24X8` | 0 |
| 15 | `D24S8` | 75 `D24S8` | 0 |
| 16 | `D24S8F` | 83 `D24FS8` | 0 |
| 17 | `R6G5B5` | 0 | 16 |
| 18 | `G16R16F` | 112 `G16R16F` | 32 |
| 19 | `G16R16` | 34 `G16R16` | 32 |
| 20 | `R16` | 0 | 16 |
| 21 | `A1R5G5B5` | 25 `A1R5G5B5` | 16 |
| 22 | `A4R4G4B4` | 26 `A4R4G4B4` | 16 |
| 23 | `R5G5B5A1` | 0 | 16 |
| 24 | `DXT1` | `DXT1` | 4 |
| 25 | `DXT3` | `DXT3` | 8 |
| 26 | `DXT5` | `DXT5` | 8 |
| 27 | `V8U8` | 51 `A8L8` | 16 |
| 28 | `X2R10G10B10` | 35 `A2R10G10B10` | 32 |
| 29 | `A2R10G10B10` | 35 `A2R10G10B10` | 32 |
| 30 | `X8R8G8B8_LE` | 33 `X8B8G8R8` | 32 |
| 31 | `A8R8G8B8_LE` | 32 `A8B8G8R8` | 32 |
| 32 | `X2R10G10B10_LE` | 31 `A2B10G10R10` | 32 |
| 33 | `A2R10G10B10_LE` | 31 `A2B10G10R10` | 32 |
| 34 | `DEPTH_INTZ` | `INTZ` | 32 |
| 35 | `D32F` | 82 `D32F_LOCKABLE` | 32 |

The names in the third column follow the Microsoft
[D3DFORMAT](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3dformat)
values. Indices 6, 17, 20 and 23 have a label but no API format.

The label pointer of index `i` is the dword at `0x00F63C38 + 0x28 * i`, just
before the bits-per-pixel dword. Read this way, the label of index 22 is
`A4R4G4B4` and agrees with its API format. The labels of 5 and 27 name other
channels than the API format. The pointer at
`0x00F63C3C + 0x28 * i + 0x24` is the label of index `i + 1`.

### Creation of cube and volume textures

Creation `0x004312D0` selects on the type at texture object `+0x0C`: 0 for 2D,
1 for volume and 2 for cube (`0x004312FF..0x0043131B`). For a volume it passes
width, height, depth and mip count to the D3DX volume call at `0x00431404`. For
a cube it passes one edge length and the mip count at `0x0043139B`. The cube
arm does not pass the header height. Index 34 is a special case of the 2D
arm. It calls the device method at slot `+0x5C` directly with one mip level and
usage 2 (`0x00431416..0x00431445`).

The usage argument comes from object `+0x10` through masks `0x3`, `0x100`,
`0x10000` and `0x20000` (`0x00431361..0x0043138F`). Header flag bit 2 becomes
the value 4 there (`0x00432034..0x00432039`), which none of these masks keep.
It has no effect on the usage argument at creation.

Uploader `0x00431080` handles a volume mip in one call. It gets the volume
level through slot `+0x48` (`0x004310AA..0x004310BD`), computes the slice pitch
as row pitch times height, or times a quarter of the height for block formats
(`0x00431201..0x00431207`), and calls the D3DX volume load at `0x0043122C`.

### DDX and DDS paths

`TextureResourceNodeDDX` is the node for `SEDBtxb` resources, whatever the
inner format is. Its factory, vtable `0x010F2C44`, is registered under type
`txb` (`0x00C4ACD5..0x00C4ACDF`). Its method `0x00C78A00` locates the payload
after the SEDB header. If the payload starts with `DDS `, it writes a marker
into DDS header `+0x7C` (`0x00C78B3E..0x00C78B4B`).

`0x00C787F0` puts a `TextureFactoryDDS` object, vtable `0x010D7B60`, on the
stack and calls `0x00C74660`, which reaches `0x004323D0` through `0x00418F90`.
`0x00C46433` is a second user of the same factory. The dispatcher selects by
the first four payload bytes, not by class: `DDS ` goes to `0x00431B50`
(`0x00432410..0x00432425`) and `GTEX` goes to `0x00431F30`
(`0x0043247E..0x00432497`).

The DDS loader parses the header with `0x0043B440`, tests the marker at
`0x00431B8A`, and maps its internal format code to a GTEX index in
`0x00431900`. That map can only return 3, 4, 5, 22, 24, 25, 26 and 27, or -1.
The loader then creates a cube, a volume or a 2D texture through the same
object classes.

### Installed textures

The first MiB of every third `data/` file was searched, 46727 files. It holds
1357 `SEDBtxb` resources. All hold GTEX and none holds DDS.

| Index | Flags | Count |
|---:|---:|---:|
| 24 | 0 | 1145 |
| 4 | 1, cube | 165 |
| 3 | 0 | 28 |
| 25 | 0 | 13 |
| 26 | 0 | 5 |
| 4 | 0 | 1 |

No volume texture occurred. The DDS branch is present in the client but was
not needed by this sample.

## Limits and unknowns

- The consumer of the RSID and PRID list at model node `+0x44` is unknown.
- The virtual caller of MeshDrawTag slot 8 is unknown.
- The transform at `0x00C90450` and the use of a loaded PRT stream were not
  traced.
- The sender of `mimePercent` was not traced.
- The samples do not prove that a missing chunk or format is absent from the
  whole install.
- Allocation failure, malformed files and device behavior were not examined.

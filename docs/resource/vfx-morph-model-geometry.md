# VFX morph-target model geometry

Forty-one version-4 models of the install carry a morph-frame vertex. Thirty-one have
stride 68 and ten declaration components, five have stride 72, two stride 52, two stride 36
and one stride 32.
Their extra components are raw SHORT4 streams that a retail vertex program reads as
additional position and normal frames. The program blends two selected frames by a float.
This page records the declarations, the semantic and storage maps, the program's use of
every stream, the material defaults of the three selector constants, and the cube-sampler
texture word that several materials carry. It extends the
[stride 28 selected geometry](vfx-modern-model-geometry.md) and the
[common declaration interpretation](vfx-modern-model-geometry.md#common-declaration-interpretation).

Labels. STATIC is a field read from the identified executable or an install resource.
INFERRED names a link that no instruction or field states. UNKNOWN is not established.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b ffxivgame.exe, build 2012.09.19.0001,
size 15996808 bytes, SHA-256
9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9. Addresses are VA
at PE32 image base 0x00400000.

Native observations come from ghidra-cli disassembly and bounded memory reads of the
analyzed program. Install observations come from byte reads of the resources below with
a short Python reader (the serialized fields of the
[model framing](vfx-modern-model-geometry.md#selected-frame), the shader token walk of
[the stride 28 shader profile](vfx-modern-model-geometry.md#selected-shader-input-profile)
and a CTAB reader). No client code runs. Offsets are file offsets in hexadecimal unless
stated.

The family is every vertex buffer of the 1,682 SEDBvmdl resources with mxfv version 4 or
later whose declaration holds a four-component storage 3 (SHORT4) element with semantic
15. Every other vertex buffer of those resources has stride 16, 20, 24, 28 or 32 and either
no semantic 15 or a FLOAT16_2 one. Each resource of the family has one
VertexBuffer, one IndexBuffer and one ModelBuffer and holds the define string
`-DVFX_MORPHING=1` in its kind 8 library. STATIC.

Columns: bytes, stride, vertices, indices, first 12 hex of the SHA-256 of the vertex
program (the first vs_3_0 token stream of the file, its length is the big-endian dword 0x10
bytes before it) and the `LIGHTING_TYPE` define.

| Resource | Bytes | Stride | Vertices | Indices | Vertex program | Lighting define |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| data/89/8A/00/40.DAT | 19980 | 32 | 393 | 558 | e71c1adfeabc | NO_LIGHTING |
| data/89/8A/00/01.DAT | 9688 | 36 | 45 | 192 | e71c1adfeabc | NO_LIGHTING |
| data/89/8A/00/67.DAT | 13520 | 36 | 97 | 465 | 35f244636fa1 | VERTEX_LIGHTING |
| data/89/8A/00/23.DAT | 8008 | 52 | 24 | 60 | e71c1adfeabc | NO_LIGHTING |
| data/89/8A/00/66.DAT | 16456 | 52 | 119 | 504 | 35f244636fa1 | VERTEX_LIGHTING |
| data/5D/1E/00/06.DAT | 16456 | 68 | 83 | 186 | c46d7a3c091b | VERTEX_LIGHTING |
| data/5D/1E/00/45.DAT | 22712 | 68 | 170 | 684 | 4803781332e4 | VERTEX_LIGHTING |
| data/5D/1E/00/47.DAT | 21180 | 68 | 142 | 492 | c46d7a3c091b | VERTEX_LIGHTING |
| data/5D/1E/00/A0.DAT | 21560 | 68 | 161 | 432 | 4803781332e4 | VERTEX_LIGHTING |
| data/89/87/00/01.DAT | 16320 | 68 | 95 | 276 | 35f244636fa1 | VERTEX_LIGHTING |
| data/89/87/00/02.DAT | 15236 | 68 | 72 | 144 | 35f244636fa1 | VERTEX_LIGHTING |
| data/89/87/00/03.DAT | 15236 | 68 | 72 | 144 | 35f244636fa1 | VERTEX_LIGHTING |
| data/89/87/00/04.DAT | 14960 | 68 | 72 | 144 | 35f244636fa1 | VERTEX_LIGHTING |
| data/89/8A/00/22.DAT | 33036 | 68 | 345 | 1296 | e71c1adfeabc | NO_LIGHTING |
| data/89/8A/00/5F.DAT | 16684 | 68 | 90 | 306 | 35f244636fa1 | VERTEX_LIGHTING |
| data/89/8A/00/61.DAT | 20908 | 68 | 180 | 642 | e71c1adfeabc | NO_LIGHTING |
| data/89/8A/00/62.DAT | 19140 | 68 | 163 | 606 | e71c1adfeabc | NO_LIGHTING |
| data/89/8A/00/63.DAT | 19720 | 68 | 172 | 624 | e71c1adfeabc | NO_LIGHTING |
| data/89/8A/00/64.DAT | 19024 | 68 | 162 | 588 | e71c1adfeabc | NO_LIGHTING |
| data/89/8A/00/7F.DAT | 12272 | 68 | 72 | 252 | d1747a3046cb | NO_LIGHTING |
| data/89/8A/00/80.DAT | 12272 | 68 | 72 | 252 | d1747a3046cb | NO_LIGHTING |
| data/89/8A/00/81.DAT | 10152 | 68 | 44 | 144 | d1747a3046cb | NO_LIGHTING |
| data/89/8A/00/82.DAT | 12952 | 68 | 81 | 288 | d1747a3046cb | NO_LIGHTING |
| data/89/8A/00/B6.DAT | 19132 | 68 | 163 | 606 | e71c1adfeabc | NO_LIGHTING |
| data/89/97/00/01.DAT | 14740 | 68 | 72 | 144 | 4803781332e4 | VERTEX_LIGHTING |
| data/89/97/00/02.DAT | 14740 | 68 | 72 | 144 | 4803781332e4 | VERTEX_LIGHTING |
| data/89/97/00/03.DAT | 14740 | 68 | 72 | 144 | 4803781332e4 | VERTEX_LIGHTING |
| data/89/97/00/04.DAT | 12964 | 68 | 83 | 186 | e71c1adfeabc | NO_LIGHTING |
| data/89/97/00/05.DAT | 12964 | 68 | 83 | 186 | e71c1adfeabc | NO_LIGHTING |
| data/89/97/00/45.DAT | 20612 | 68 | 142 | 492 | 35f244636fa1 | VERTEX_LIGHTING |
| data/89/F5/00/06.DAT | 16692 | 68 | 90 | 306 | e7d1d710c98f | VERTEX_LIGHTING |
| data/92/0E/00/03.DAT | 16692 | 68 | 90 | 306 | 4803781332e4 | VERTEX_LIGHTING |
| data/92/0E/00/10.DAT | 12264 | 68 | 72 | 252 | d1747a3046cb | NO_LIGHTING |
| data/92/0E/00/11.DAT | 12264 | 68 | 72 | 252 | d1747a3046cb | NO_LIGHTING |
| data/92/0E/00/12.DAT | 10144 | 68 | 44 | 144 | d1747a3046cb | NO_LIGHTING |
| data/92/0E/00/13.DAT | 12944 | 68 | 81 | 288 | d1747a3046cb | NO_LIGHTING |
| data/5D/1E/00/5B.DAT | 23000 | 72 | 170 | 684 | 35f244636fa1 | VERTEX_LIGHTING |
| data/5D/1E/00/94.DAT | 14588 | 72 | 60 | 162 | 4803781332e4 | VERTEX_LIGHTING |
| data/61/A0/00/0B.DAT | 23736 | 72 | 170 | 684 | e71c1adfeabc | none |
| data/61/A0/00/1E.DAT | 14580 | 72 | 60 | 162 | 35f244636fa1 | VERTEX_LIGHTING |
| data/89/97/00/3A.DAT | 23744 | 72 | 170 | 684 | e71c1adfeabc | none |

The six distinct vertex programs are e71c1adfeabc (13 resources, 3056 bytes),
35f244636fa1 (10, 5568), d1747a3046cb (8, 2980), 4803781332e4 (7, 5504), c46d7a3c091b
(2, 5972) and e7d1d710c98f (1, 5624). Full hashes of four of them:

| Prefix | SHA-256 |
| --- | --- |
| d1747a3046cb | d1747a3046cb071dea001f1f6bfd5c3e5cbe7190971ac93efa0839c326007479 |
| 4803781332e4 | 4803781332e442e8c2e2f56ada995b67e4e11ffb568665a7ec2f200d1c450353 |
| e7d1d710c98f | e7d1d710c98f13ae17dc8339877a0075bcacf71f4610f7c0ce095af1f2545b96 |
| 35f244636fa1 | 35f244636fa112513538844365f4024b6d93b5628947e2ef802018e445752688 |

The programs differ in their lighting arithmetic and constant register numbers only. All six
contain the morph block below, checked by token walk.

## Declaration

All 31 stride 68 resources share this component table (E=10). Fields are the DataTable
bytes of the [VertexBuffer dictionary](vfx-modern-model-geometry.md#vertexbuffer-dictionary).
The offset word low bytes are 0, 8, 12, 16, 20, 28, 36, 44, 52 and 60. STATIC.

| Element | Offset | Components | Storage | Semantic | Stream |
| ---: | ---: | ---: | ---: | ---: | --- |
| 0 | 0 | 4 | 3 | 10 | position, SHORT4 |
| 1 | 8 | 4 | 8 | 13 | normal, UBYTE4N |
| 2 | 12 | 4 | 8 | 25 | color, UBYTE4N |
| 3 | 16 | 2 | 7 | 14 | TEXCOORD0, FLOAT16_2 |
| 4 | 20 | 4 | 3 | 15 | SHORT4 |
| 5 | 28 | 4 | 3 | 16 | SHORT4 |
| 6 | 36 | 4 | 3 | 17 | SHORT4 |
| 7 | 44 | 4 | 3 | 18 | SHORT4 |
| 8 | 52 | 4 | 3 | 20 | SHORT4 |
| 9 | 60 | 4 | 3 | 21 | SHORT4 |

The first four elements equal the stride 28 prefix. The widths 8, 4, 4, 4 and six times
8 partition the stride 68.

The other three strides use the same element order with these differences. STATIC for the
tables of every resource.

| Stride | Resources | Elements | Offsets | Difference |
| ---: | ---: | --- | --- | --- |
| 32 | 1 | semantics 10, 13, 25, 15, 16 | 0, 8, 12, 16, 24 | no TEXCOORD0, frames 0 and 1 only |
| 36 | 2 | semantics 10, 13, 25, 14, 15, 16 | 0, 8, 12, 16, 20, 28 | frames 0 and 1 only |
| 52 | 2 | semantics 10, 13, 25, 14, 15, 16, 17, 18 | 0, 8, 12, 16, 20, 28, 36, 44 | frames 0 to 2 |
| 68 | 31 | the table above | 0, 8, 12, 16, 20, 28, 36, 44, 52, 60 | frames 0 to 3 |
| 72 | 5 | semantics as stride 68 | 0, 8, 12, 20, 24, 32, 40, 48, 56, 64 | color is FLOAT16_4 (storage 7, four components, 8 bytes) at 12 and TEXCOORD0 at 20 |

Storage 7 with four components is compact format 2, component 4, which the converter table
gives as FLOAT16_4 (type 16).

## Semantic, storage and usage maps

The modern declaration builder calls three native maps. The earlier page lists six of
the semantic entries. The complete tables follow. STATIC, bytes read with `ghidra memory
read` and the code at each entry disassembled.

Semantic map 0x00C1B980 (native semantic code to intermediate code). It subtracts 10
from the code and, when the result is 16 or less, jumps through the 17-entry table at
0x00C1B9F8. Any other code reaches the bare return at 0x00C1B9F6 with the code still in
EAX, so it comes back unchanged.

| Code | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Intermediate | 0 | 12 | 13 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 14 | 15 | 16 | 10 | 11 |

Usage map 0x00C1E260 (intermediate code to compact usage). A byte table at 0x00C1E314
selects one of nine arms of the jump table at 0x00C1E2F0. The bytes for intermediate
0..15 are 0,1,8,8,8,8,8,8,8,8,2,3,4,5,6,7. Arms 0..7 store the constants 0, 2, 3, 4, 1,
7, 0xD and 0xE and arm 8 stores the intermediate code plus 6, which covers 2 through 9.
An intermediate code above 15 stores -1.

| Intermediate | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Compact usage | 0 | 2 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 3 | 4 | 1 | 7 | 13 | 14 |

Storage map 0x00C1E1D0 (storage code to compact format, jump table 0x00C1E230). Codes
0, 3, 6, 7, 8, 9 give formats 1, 4, 6, 2, 3, 0 and codes 1, 2, 4, 5 and above 9 give
-1. Format 4 with four components is D3DDECLTYPE 7 (SHORT4) in the
[converter table](wrb-vertex-declaration.md#bounded-numeric-lookups) and compact usage
8 through 15 is D3DDECLUSAGE 5 (TEXCOORD) with index usage minus 8.

Combined result for the six streams. STATIC for every arrow, since each map is a table
read:

| Semantic | Intermediate | Compact usage | D3D usage and index | Type |
| ---: | ---: | ---: | --- | --- |
| 15 | 3 | 9 | TEXCOORD1 | SHORT4 |
| 16 | 4 | 10 | TEXCOORD2 | SHORT4 |
| 17 | 5 | 11 | TEXCOORD3 | SHORT4 |
| 18 | 6 | 12 | TEXCOORD4 | SHORT4 |
| 20 | 8 | 14 | TEXCOORD6 | SHORT4 |
| 21 | 9 | 15 | TEXCOORD7 | SHORT4 |

Semantic 19 (intermediate 7, usage 13) is TEXCOORD5, the stride 28 normal-map basis.
TEXCOORD5 is absent from this layout, which is the declared interface of the programs
below (TEXCOORD0 to 4, 6 and 7). The link from native usage to the TEXCOORD names of
the vertex program is the API conversion of the earlier page (STATIC conditional on its
inherited conditions).

## What the program does with each stream

Disassembled with a small SM3 token reader, one program per distinct hash (the programs
of data/92/0E/00/13.DAT, 92/0E/00/03.DAT, 89/F5/00/06.DAT and 89/87/00/01.DAT). STATIC
as a syntactic reading of the token stream. Arithmetic is not executed. All four contain
the same sequence below, with different constant register numbers that the CTAB names
fix.

Input declarations of the program of data/89/87/00/01.DAT: v0 POSITION0, v1 COLOR0,
v2 NORMAL0, v3 TEXCOORD0, v4 TEXCOORD1, v5 TEXCOORD2, v6 TEXCOORD3, v7 TEXCOORD4,
v8 TEXCOORD6, v9 TEXCOORD7. The three morph names are in the CTAB as set 2 Float4
constants of count 1 (below).

| Stream | Register | Use in the program |
| --- | --- | --- |
| position, semantic 10 | v0 | `v0 * ModelBBoxScale + ModelBBoxOffSet` (mad with c169 and c170), w copied from v0.w |
| normal, semantic 13 | v2 | `v2 * 2 - 1` (constants c7.x=2 and c7.y=-1) |
| TEXCOORD1, semantic 15 | v4 | `v4.xyz * ModelBBoxScale + ModelBBoxOffSet`, position frame 1 |
| TEXCOORD2, semantic 16 | v5 | `v5.xyz * c20.x`, normal frame 1 |
| TEXCOORD3, semantic 17 | v6 | `v6.xyz * ModelBBoxScale + ModelBBoxOffSet`, position frame 2 |
| TEXCOORD4, semantic 18 | v7 | `v7.xyz * c20.x`, normal frame 2 |
| TEXCOORD6, semantic 20 | v8 | `v8.xyz * ModelBBoxScale + ModelBBoxOffSet`, position frame 3 |
| TEXCOORD7, semantic 21 | v9 | `v9.xyz * c20.x`, normal frame 3 |

The constant c20 is a `def` inside the program with x equal to the binary32 value
3.0518509447574615e-05, which is 1/32767. The w lane of every SHORT4 stream is not
read by the morph block. The skinning block (below) reads all four lanes of v8 and v9.

Frame selection. The program computes `A = floor(SrcIndex.x)` and
`B = floor(TargetIndex.x)` with frc and subtract, then tests A and B for equality with 0,
1, 2 and 3 with `sge` of an absolute value against its negation. Each equality gives 0 or
1 and the selected value is the sum of frame times flag.

| Index | Position | Normal |
| ---: | --- | --- |
| 0 | base position (v0 decode) | base normal (v2 decode) |
| 1 | TEXCOORD1 | TEXCOORD2 |
| 2 | TEXCOORD3 | TEXCOORD4 |
| 3 | TEXCOORD6 | TEXCOORD7 |

An index outside 0 to 3 matches no flag and selects the zero vector for both position
and normal. The program does not clamp. The blend is `lrp` with `Blend.x`, so the final
position is `posA + Blend.x * (posB - posA)` and the final normal is the same blend of the
two selected normals (not renormalized before the program's later `nrm` or `rsq` steps).
The blended position then goes through the world, view and projection matrices. The
texcoord TEXCOORD0 runs through `textureMatrix0` (two mad steps and an add) like the stride
28 models. STATIC.

Constant registers by CTAB name (set 2, count 1 each):

| Program | ModelBBoxScale | ModelBBoxOffSet | vfxMorphingSrcIndex | vfxMorphingTargetIndex | vfxMorphingBlend |
| --- | ---: | ---: | ---: | ---: | ---: |
| d1747a3046cb and e71c1adfeabc | c169 | c170 | c182 | c183 | c184 |
| 4803781332e4, e7d1d710c98f and 35f244636fa1 | c169 | c170 | c203 | c204 | c205 |
| c46d7a3c091b | c169 | c170 | c204 | c205 | c206 |

The `isSkining` bool is b0 in the programs read for this page (one of each of the six). Its true branch uses v9 as joint indices
(multiplied by 3, rounded, `mova` into a0, indexing c21 to c23 of `jointMatrices`) and v8
as the four weights. The same registers v8 and v9 carry morph frame 3 data in these
models, so the skinning branch and morph frame 3 cannot both hold meaningful values.
INFERRED: the models draw with b0 false, because the data of v8 and v9 is
position-like and direction-like (below), not joint indices and weights.

## Stream data in the install

For the stride 68 and 72 models the six SHORT4 streams hold, per vertex:

- TEXCOORD1, 3 and 6 are position-like. Their xyz lanes sit within the signed 16-bit
  range and, for the same vertex, differ slightly from the base position lanes. For
  example the first vertex of data/89/87/00/01.DAT holds base position lanes
  (2565, 9607, -14649) and TEXCOORD1 (2565, 9693, -14657).
- TEXCOORD2, 4 and 7 are direction-like. Over all 4,692 vertices of the 41 files the xyz
  vector length of the normal streams present lies between 32461 and 32829, which is the
  1/32767 normal domain with quantization slack. A typical row of data/92/0E/00/10.DAT
  is (0, 32767, 0).
- The w lanes of the SHORT4 streams hold signed 16-bit values between -29434 and 29256.
  The morph block reads none of them. Their meaning is UNKNOWN.

STATIC for the files. The pairing of the streams as three position and three normal
frames is STATIC for the program's reads and INFERRED for authoring intent.

The w lane of the base position is 1 in every vertex of the 41 files. The ModelBuffer min and
max lanes (offsets +0x08 to +0x1C of the
[ModelBuffer record](vfx-modern-model-geometry.md#modelbuffer-and-declaration-selectors))
set the box. The native scale builder is on the
[seasonal page](seasonal-model-material-bindings.md#texcoord5-normal-map-basis):
scale is `(max - min) * 0.5 * max.w` with max.w the reciprocal of 32767 and the offset is
`(max + min) * 0.5`. The morph position streams use the same two constants as the base
position in the program, so frame lanes dequantize with the model's own box.

## Material defaults of the selector constants

Each of the 41 materials holds three eight-byte descriptors named vfxMorphingSrcIndex,
vfxMorphingTargetIndex and vfxMorphingBlend. Every descriptor has component count 4,
storage 0, classification byte 0x35 and length 16. The payload lanes are:

| Name | Lanes |
| --- | --- |
| vfxMorphingSrcIndex | 0, 0, 0, 0 |
| vfxMorphingTargetIndex | 1, 1, 1, 1 |
| vfxMorphingBlend | 0.5, 0.5, 0.5, 0.5 |

Classification 0x35 is also the byte of `controlColor` and `uvofs0` to `uvofs3` in the
same materials. The source copy path is the
[material value contract](vfx-model-material-values.md#serialized-components-versus-current-storage).
STATIC for the bytes and for the copy, INFERRED that the classification marks a value an
effect may replace.

The material stores no `isSkining` descriptor. Bool constants have no payload path in
that source copy.

Kind 5 of each model holds five name records. The first is a group or mesh name and the
other four are shape names, for example nami_sita_1 then a_gen_1 to a_gen_4, or m007 then
t1 to t4. Four named shapes equal the four selectable frames. INFERRED link, the names
are not read by any analyzed consumer.

## Writers of the selector constants

The three names occur in no string of ffxivgame.exe (`ghidra find string` for each full
name and for `Morph` returns no match). They are not among the 21 engine rows of
[predefined material constants](vfx-drawresource-and-shaders.md#engine-material-constants).
The same three names occur in the string tables of 48 SEDBveff and 66 SEDBvmdl resources
of the install. STATIC for the counts of resources holding the string.

The DrawResource binder 0x00D86010 reads a list of parameter records per part element
(the [material element](vfx-drawresource-and-shaders.md#material-element)). It switches
on the byte at record +2 through the jump table at 0x00D867C8 with 22 entries. Types 1 to
6 share target 0x00D8678C, which resolves a value from the reference at record +4 through
0x00E3A0A0 and stores it under the index at record +0. Type 17 (target 0x00D86248) copies
two qwords from record +0x10 and +0x18, rewrites them through an override callback when
its gate passes, then calls 0x00E3A8B0 with the signed 16-bit index at record +0. That
helper resolves the material constant slot from the model's index list and copies 16
bytes into it. STATIC for the path. INFERRED that a type 17 record writes each morph name,
because the Float4 default payloads of the three descriptors are 16 bytes. The records of
a veff that name them are not decoded, so their values and any per-tick animation are
UNKNOWN.

INFERRED: without a writer the draw uses the three descriptor defaults above, a fixed
pose midway between frames 0 and 1.

## Cube samplers and the 0xFFFF texture word

Across the 1,682 resources every material slot whose sampler name is `cubeLightDiffuseMap`
or `cubeReflectMap` holds the dependency word 0xFFFF in its first-T entries. That is 213
slots. No other slot holds a word of 0x8000 or above (2,261 slots do not). STATIC from the
files.

Native reading. The texture loop 0x00C16F40..0x00C17003 compares the zero-extended model
texture count D against the sign-extended word x with a signed `JLE`, so a negative x does
not skip. The [material page](seasonal-model-material-bindings.md#material-and-texture-joins)
owns the P[-1] consequence. The sampler record constructor sets byte +0x0B from the case-folded
compare 0x00C1D2E0 against the two names ([sampler records](vfx-model-material-values.md#sampler-names-generated-values-and-native-records)). In the bind routine 0x00C1D460, a record with that byte set, a nonnull
global at 0x01308478 and a nonnull result from 0x00C20480 takes a separate path. It reads
the first dword of the object at result +0x40 and calls 0x00C1D230, Core slot +0x50 and
0x00C1D410. This path does not read the material texture array. Without the global or the result the
record takes the ordinary path at 0x00C1D55E. STATIC for the branch shape. What object the
global names is UNKNOWN. INFERRED: the word 0xFFFF marks a sampler the engine binds from
its own cube, because the 213 words and the 213 flagged names coincide.

The native loop has no lower-bound guard. The only guard on this word is the special-name
flag of the sampler record.

## Models with several parts and materials with several samplers

ModelBuffer counts over the 1,682 resources: one part 1,668, two parts 6, zero parts 4,
three parts 2, eight parts 1, ten parts 1. STATIC. The ModelBuffer record holds its own
bounds and a vertex and index selector, so each part carries its own scale and offset
(the [ModelBuffer fields](vfx-modern-model-geometry.md#modelbuffer-and-declaration-selectors)).

Sampler name tuples over all materials (slot order) with the most materials: one sampler
`_sampler_00` 744, none 139, `_sampler_01`, `_sampler_00`, `_sampler_02` 135, `_sampler_00`,
`_sampler_02`, `_sampler_01` 92, `Texture_lookup_2d_1_texture`, `_sampler_00` 78,
`_sampler_00`, `_sampler_01` 64, `cubeLightDiffuseMap`, `_sampler_00` 64. Two-slot
materials with a cube sampler first therefore bind one engine cube and one ordinary
texture.

The data and the code do not say which two materials of layout 0x29D90002 the two-sampler
refusals and the two-part refusal are. That join of layout effects to model resources was
not run. INFERRED: a two-slot material in the first category pairs the engine cube with
`_sampler_00`.

## Build recipe for a renderer

1. Accept the five declarations of the Declaration section by exact component table
   (stride 32, 36, 52, 68 and 72) and refuse other tables. For stride 72 read the color as
   FLOAT16_4 at offset 12 and TEXCOORD0 at offset 20. A stride 32 or 36 resource has frames 0
   to 1 and a stride 52 resource frames 0 to 2. The stride 32 resource has no uv. Its program still declares all ten inputs, so a selected index above its
   last frame reads a stream the declaration lacks and its result is UNKNOWN. Refuse that
   index (AUTHORED).
2. Dequantize every position-like stream with `lane * scale + center` per axis, scale
   `(max - min) * 0.5 / 32767` and center `(max + min) * 0.5`, from the part's ModelBuffer
   bounds. Frames 0 to 3 are semantics 10, 15, 17 and 20.
3. Decode the base normal as `byte / 255 * 2 - 1` and frames 1 to 3 (semantics 16, 18, 21)
   as `lane / 32767`. Ignore all w lanes of the six streams.
4. Read `SrcIndex`, `TargetIndex` and `Blend` as the x lane of the three material
   parameters by name. Use the descriptor payload (0, 1, 0.5) unless an effect replaces
   them. Floor the two indices. For an index outside 0 to 3 retail yields the zero vector
   (STATIC for the program, with every stream declared). An authored guard may refuse or
   clamp it, label that guard AUTHORED.
5. Form `p = pA + Blend * (pB - pA)` and the same for the normal. Apply the model, view and
   projection matrices to p. Use the TEXCOORD0 path unchanged.
6. Treat b0 as false for these models (INFERRED). Skinning of the same registers does not
   apply.
7. A first slice can store the four position frames in the mesh and rebuild one blended
   position array whenever one of the three values changes. A GPU slice reads the four
   frames as vertex streams and takes the three values as constants.
8. A material word of 0xFFFF on a `cubeLightDiffuseMap` or `cubeReflectMap` slot is not a
   dependency row. Bind the engine cube (not identified) or leave that slot empty. Do not
   resolve it as a negative resource id. Any slot whose word is 0x8000 or above on another
   name stays refused.
9. Draw every ModelBuffer part of a resource, each with its own bounds and its own
   vertex and index selector, and share the material.
10. Verify against the resource table of this page: the vertex and index counts, the six
    vertex program prefixes and that each model's three descriptors read the defaults above.

## Reproduction

For the declaration maps, run `ghidra disasm 0x00c1b980 -n 40`, `ghidra disasm 0x00c1e260
-n 60` and `ghidra disasm 0x00c1e1d0 -n 30` on the analyzed program and read the tables with
`ghidra memory read 0x00c1b9f8 68`, `0x00c1e314 16`, `0x00c1e2f0 36` and `0x00c1e230 40`.
For the binder, `ghidra disasm 0x00d86010 -n 400` and `ghidra memory read 0x00d867c8 88`.
For the texture loop `ghidra disasm 0x00c16f40 -n 75` and for the bind routine
`ghidra disasm 0x00c1d460 -n 110`.

For the files, read the descriptor, the model base R, the 18 counts at R+0x10, the bases at
R+0x58 and the 51 offsets at R+0xA0 as the
[selected frame](vfx-modern-model-geometry.md#selected-frame) states. Walk the kind 11
record, then the kind 10 material descriptors and the kind 6, 7 and 8 name libraries. Find
the vs_3_0 token stream by its first dword 0xFFFE0300 and hash its declared length.

## Unknowns

- The writers and values of the three selector constants at run time.
- The identity of the engine cube that the flagged samplers bind.
- The meaning of the w lanes of the six streams.
- Which placed effects of layout 0x29D90002 use the two-part and two-sampler resources.
- The value of `isSkining` at draw time for the morph models.

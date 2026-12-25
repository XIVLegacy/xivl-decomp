# Shader container fields and program selection

This page records how the retail 1.23b client reads an `SEDBshd` container,
creates its vertex and pixel programs and selects one program of each kind for
a mesh draw. The reviewed `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, a size of
15,996,808 bytes and image base `0x00400000`. All locators are VAs. All results
are static.

The tiers are V for a fact read in the cited instructions or data, I for an
inference from such facts and U for an open point. Statements without a tier
are V.

Neighbouring pages own these parts:

- [PRAM packed render-state consumers](pram-packed-render-state.md#payload-handoff)
  covers the tag and version checks, the header byte-order conversion and the
  `PRAM` handoff.
- [Constant table construction and lookup](../model-pixel-shadow.md#parameter-table-construction-and-lookup)
  covers the CTAB reader, the name hash and the driver association.
- [Body shader constant join](../actor/body-shader-constant-join.md) covers one
  selected vertex program, its material parameters and its drivers.
- [Chara engine samplers](chara-engine-samplers-and-light-inputs.md#sampler-records-and-the-engine-bind-v)
  covers the texture side of the PRAM sampler record.

## Container layout

The container root is the container base plus the header size at `+0x0E`
(`0x00C8FF3F..0x00C8FF62`). The chunk walks start at root `+0x20`
(`0x00C69807`, `0x00C2CC5B`).

Chunk size and relative-next words are big-endian. `0x00C697E0` finds a chunk by
its tag. Both walks advance by the word at chunk `+0x0C` and stop when it is
zero (`0x00C6989C..0x00C698C9`, `0x00C2CF3B..0x00C2CF6B`). Neither walk uses the
chunk size to advance.

### FILE chunk

`0x00C2CAD0` walks the chunks in order. It handles each `FILE` chunk with these
fields, where F is the chunk address:

| Offset | Width | Use | Locator |
|---|---:|---|---|
| `+0x00` | 4 | Tag, compared with `FILE` | `0x00C2CC79..0x00C2CCB9` |
| `+0x0C` | 4 | Relative offset of the next chunk, zero for the last | `0x00C2CF3B..0x00C2CF6B` |
| `+0x14` | 4 | Name offset, relative to F `+0x10` | `0x00C2CDB2..0x00C2CDC7` |
| `+0x18` | 4 | Descriptor offset, relative to F `+0x10` | `0x00C2CCBF..0x00C2CCE1` |

All three words are big-endian. `0x00C2CAD0` does not read the words at
F `+0x04`, `+0x08` or `+0x10` of a `FILE` chunk.

The name selects the program kind. The loader searches the name for `.vpo`
first and then for `.fpo` (`0x00C2CDCB..0x00C2CDDF`,
`0x00C2CE81..0x00C2CE95`). The search at `0x009D6090` accepts the text at any
position. A name with neither text creates no program.

### Program descriptor

| Offset | Width | Use | Locator |
|---|---:|---|---|
| `+0x00` | 16 | Program key. Copied to the candidate at `+0x0C` and compared with external-table keys | `0x00C575C4..0x00C575DC`, `0x00C576A4..0x00C576BC`, `0x00C2D720..0x00C2D7A9` |
| `+0x10` | 4 | Program byte length, big-endian | `0x00C2CDE5..0x00C2CE04`, `0x00C2CE9B..0x00C2CEBA` |
| `+0x18` | 1 | Nonzero requests the external program source | `0x00C2CCEE` |
| `+0x20` | length | Inline program | `0x00C2CCE5` |

The loader and the two builders `0x00C2C4F0` and `0x00C2C790` do not read the
descriptor word at `+0x14` or the bytes at `+0x19..+0x1F`. The meaning of the
word at `+0x14` is U.

### External program source

The external branch needs a nonzero descriptor byte `+0x18` and a nonnull
program-data object. The caller `0x00C79440` looks for a `bcu` child of its
parent resource and passes that child, or zero when the parent or the child is
missing (`0x00C79474..0x00C794BD`, `0x00C79500..0x00C79513`).
`0x00C2CAFE..0x00C2CB0F` replaces a null argument with the global at
`0x0136EBE8`. With no object the loader uses the inline program even when the
byte is nonzero (`0x00C2CCDF..0x00C2CCF2`).

The object's handle at `+0x40` supplies a data base through its virtual slot
`+0x04` (`0x00C2CCF8..0x00C2CD03`). `0x00C2D6D0` reads this table:

| Location | Width | Use |
|---|---:|---|
| Base `+0x30` | 2 | Entry count, big-endian |
| Base `+0x34` | 4 | Table offset from the base, big-endian |
| Entry `+0x00` | 4 | Program offset from the base, big-endian |
| Entry `+0x10` | 16 | Program key |

Entries are `0x20` bytes apart. The search is linear and takes the first entry
whose 16-byte key equals the descriptor key (`0x00C2D6D3..0x00C2D7CB`). The
program is at the base plus the entry offset (`0x00C2CD13..0x00C2CD27`). Its
length still comes from the descriptor. `0x00C2C4A0` writes the global. Its
caller is described in
[Region auxiliary resource](region-auxiliary-resource.md).

## VCAP and PCAP

`VCAP` belongs to the vertex programs and `PCAP` to the pixel programs. After
the 16-byte chunk header each block is an array of 16-byte capability records.
The loader sizes the vertex and pixel arrays as `(chunk size - 16) / 16`
(`0x00C2CB9C..0x00C2CBC9`, `0x00C2CC05..0x00C2CC33`). Record `i` applies to
program `i` of that kind in `FILE` order (`0x00C2CF7D..0x00C2CFFD`,
`0x00C2D00B..0x00C2D09A`).

The record words are read in native little-endian order:

| Offset | Use |
|---|---|
| `+0x00` | First mask, the light mask below |
| `+0x04` | Second mask, the feature mask below |
| `+0x08` | Copied with the record. No reader is identified here |
| `+0x0C` | Rank base. The loader adds the number of set bits in both masks |

`0x00C2C370` counts the first mask. `0x00C2C3E0` adds that count and the bits of
the second mask to `+0x0C`. The result is stored in the candidate at
`+0x20..+0x2F` (`0x00C2CFD8..0x00C2CFEB`, `0x00C2D07C..0x00C2D092`).

One rule exists only for `PCAP`. When second-mask bit `0x10` is set, the loader
sets the low 12 bits of the first mask before it counts the bits
(`0x00C2D031..0x00C2D04F`).

## Program creation

`0x00C2C4F0` builds a vertex candidate and `0x00C2C790` builds a pixel
candidate. They pass the program pointer and length to `0x004194E0` and
`0x00419590` (`0x00C2C557..0x00C2C56E`, `0x00C2C7F8..0x00C2C80E`). Each of these
allocates a new wrapper, builds the constant name table at wrapper `+0x08` from
the program and stores the device shader at wrapper `+0x04`
(`0x00419540..0x00419562`, `0x004195F0..0x00419612`).

`0x0041B0F0` calls device slot `+0x16C`, `CreateVertexShader`, and `0x0041B210`
calls device slot `+0x1A8`, `CreatePixelShader`. The device call receives the
program pointer and an output pointer (`0x0041B1B8..0x0041B1CC`,
`0x0041B2D8..0x0041B2EC`). The length is not passed. The method names are
sourced in
[Bitmap font shader consumers](bitmap-font-shader-consumers.md).

### Device shader cache

For a nonzero length, both functions first look for an earlier device shader.
The vertex map is at `0x013298A0` and the pixel map at `0x013298AC`. A hit adds a
reference to the stored device shader and returns it
(`0x0041B119..0x0041B1B7`, `0x0041B239..0x0041B2D7`). A miss creates the shader
and inserts it (`0x0041B1B8..0x0041B1FF`, `0x0041B2D8..0x0041B31F`). The wrapper
is still separate for each candidate.

The map key is 64 bits. Its low 32 bits are the program length and its high 32
bits are a table-driven checksum from `0x00419850`. The table builder uses the reflected
polynomial `0xEDB88320` (`0x00420010..0x00420099`). The checksum starts at
`0xFFFFFFFF` and has no final inversion. It covers these bytes of a program of
length n:

| Length | Bytes covered | Locator |
|---|---|---|
| Below `0x400` | All | `0x00419858..0x00419890` |
| `0x400` to `0x5FF` | First `0x200` and last `0x200` | `0x004198B0..0x00419941` |
| `0x600` and above | First `0x200`, `0x200` centred on `n / 2`, last `0x200` | `0x00419942..0x00419A01` |

I: two programs of the same kind and length that differ only outside the covered
bytes would share one device shader. No such pair was searched for in the
installed files.

## Constant and sampler binding

The container stores no constant register map that the traced path reads. The
register of a named constant comes from the CTAB inside the program.
`0x00419F80` reads it through `D3DXGetShaderConstantTable` when the wrapper is
built. The [table page](../model-pixel-shadow.md#parameter-table-construction-and-lookup)
gives the record rules.

Samplers use the same table. The PRAM body names each sampler, and the program
table supplies the register.

1. At load, `0x00C57050` stores one eight-byte entry per PRAM sampler in the
   pixel candidate. The count is at candidate `+0x58` and the array pointer at
   `+0x5C`. An entry holds the register at `+0x00` and a name hash at `+0x04`.
   A name that the program table lacks keeps register `0xFFFFFFFF` and hash zero
   (`0x00C570D0..0x00C57157`).
2. The name hash in this array uses the multiply-then-XOR step of the constant
   table but starts from `0x01000193` instead of `0x811C9DC5`
   (`0x00C5712D..0x00C57137`, `0x00C3FF50..0x00C3FF7C`).
3. When the selected vertex or pixel wrapper differs from the bound one,
   `0x00C3D340` calls `0x00C40D00` (`0x00C3D340..0x00C3D36E`). A second path at
   `0x00C3D5D0` calls it when either selected candidate differs from the pair
   last recorded in the material object (`0x00C3D5D0..0x00C3D606`).
   `0x00C40D00` does nothing when the draw-context byte `+0x776` is zero
   (`0x00C40D08..0x00C40D0F`).
4. For a PRAM sampler record with flag bit `0x20` at `+0x03`, `0x00C40D00` passes
   the stored hash at record `+0x18` to `0x00C56E90`. That helper searches the
   selected pixel candidate's array and returns the register
   (`0x00C40D55..0x00C40D6C`, `0x00C56E90..0x00C56ECA`).
5. If the result's low byte is `0xFF`, the function looks the sampler name up in
   the program's constant table (`0x00C40D71..0x00C40DAB`).
6. The low byte of the register is written to PRAM record `+0x0C`
   (`0x00C40D73`, `0x00C40DAF`). The engine bind reads its sampler argument
   from that byte.
7. When both lookups fail, record `+0x0C` stays `0xFF` and record byte `+0x01`
   is cleared (`0x00C40D93..0x00C40D9D`).

I: the value stored in the file at record `+0x0C` does not choose the sampler
while this update runs, because the update overwrites it.

## Program selection

`0x00C3D790` builds one request for each program kind and runs two searches over
the loaded bundle. `0x00C66F50` searches the vertex programs and `0x00C67090`
the pixel programs (`0x00C3D7FB..0x00C3D862`).

### Request masks

Each request has two mask words that start at zero
(`0x00C3D7B6..0x00C3D7D2`).

`0x00C6A010` fills the first word from counts of attached lights. It groups the
lights by the value at light `+0xDC` and limits each count to 4
(`0x00C6A12F..0x00C6A155`, `0x00C6A1CB..0x00C6A1EF`). The tables at `0x0130A4A4`,
`0x0130A4B8` and `0x0130A4CC` turn the counts 0 to 4 into 0, 1, 3, 7 and `0x0F`.

| First-word bits | Light value at `+0xDC` | Locator |
|---|---:|---|
| 0 to 3 | 1 | `0x00C6A1FE..0x00C6A215`, `0x00C6A252..0x00C6A269` |
| 4 to 7 | 3 | `0x00C6A217..0x00C6A233`, `0x00C6A26B..0x00C6A287` |
| 8 to 11 | 2 | `0x00C6A235..0x00C6A250`, `0x00C6A289..0x00C6A2A4` |

The pixel request uses the counters at `+0x154..+0x156` and the vertex request
those at `+0x157..+0x159`. The counters are rebuilt only when byte `+0x153` is
nonzero (`0x00C6A016..0x00C6A01D`, `0x00C6A1F6`). The pixel counters also include
every light in the groups supplied by the function's third argument. The vertex
counters do not (`0x00C6A03E..0x00C6A0D1`). The byte array at `+0x148` assigns the entries of the
object's own light list. Value 1 excludes an entry from the pixel counters and
value 0 excludes it from the vertex counters (`0x00C6A0E4..0x00C6A0EC`,
`0x00C6A180..0x00C6A188`).

The second word receives these bits:

| Request | Bits | Source | Locator |
|---|---|---|---|
| Pixel | `0x01` | Draw-context byte `+0x770` is nonzero | `0x00C3D7DB..0x00C3D7E6`, `0x00C47A70` |
| Vertex | All bits of the draw node word `+0x134` | Caller argument | `0x00C3D7EB..0x00C3D7EF`, `0x00C419A5` |
| Pixel | All bits of the draw node word `+0x138` | Caller argument | `0x00C3D7F3..0x00C3D7F7`, `0x00C419AB` |

`0x00C3AA20` sets node bits `0x20` at `+0x134` and `0x04` at `+0x138` together,
or clears both (`0x00C3AADB..0x00C3AAFD`). I: this is the producer of the same
two node words. The visible feature that these two bits select is U.
The producers of byte `+0x770` are covered by
[Floor shadow context](floor-shadow-context.md).

### Match and rank

A candidate matches when both tests hold. R0 and R1 are the request words and C0
and C1 the candidate words.

| Kind | First word | Second word | Locator |
|---|---|---|---|
| Vertex | `(C0 & R0) == R0` | `((R1 \| 0x20) & C1) == R1` | `0x00C66FB0..0x00C66FCB` |
| Pixel | `(C0 & R0) == R0` | `((R1 \| 0x04) & C1) == R1` | `0x00C670F0..0x00C6710B` |

A match therefore needs every requested bit. Extra candidate bits are accepted,
except for vertex bit `0x20` and pixel bit `0x04`. A candidate that has that bit
is refused when the request lacks it.

Among the matches the lowest rank at candidate `+0x2C` wins. The comparison is
strict and starts from `0xFF`, so the first of two equal ranks stays selected
(`0x00C66FCD..0x00C66FDA`, `0x00C6710D..0x00C6711C`). With no match the search
returns program 0 (`0x00C66F5A..0x00C66F62`, `0x00C6709A..0x00C670A2`).

I: with a zero rank base, the rule picks the program with the fewest capability
bits that still covers the request.

`0x00C3D790` returns the vertex and pixel candidates and copies the winning
capability records to draw-context `+0xBC4` and `+0xBD4`
(`0x00C3D841..0x00C3D8A4`). Context overrides and the final bind are covered by
[Body shader constant join](../actor/body-shader-constant-join.md#resource-selection-and-final-binding).

## Exemplar check

The checked installed file is `data/89/95/01/CC.DAT`, 433,146 bytes, SHA-256
`ffb9df0e702a9eaf7c3e844cda2709b138954fd347a26d6489ffa2db49a51af0`. A Python 3
reader applied the rules above to its 14 `SEDBshd` children.

| Check | Result |
|---|---|
| Version, conversion byte, header size | 29, 0 and `0x30` in all 14 |
| Chunk order | Four `FILE`, then `VCAP`, `PCAP` and `PRAM` in all 14 |
| Program kinds | One `.vpo` and three `.fpo` per child, 56 programs |
| Capability records | One vertex and three pixel records in all 14 |
| External flag | 0 in all 56 |
| Program extent | Descriptor length ends exactly at the chunk size in all 56 |
| Program version | `vs_3_0` in 14 and `ps_3_0` in 42, each with a leading CTAB comment |
| Program key | Equal to the MD5 of the program bytes in all 56 |
| Device cache key | 36 distinct programs give 36 distinct keys |
| PRAM sampler hash | Record `+0x18` equals the hash from `0x01000193` in all 84 records |
| PRAM sampler record `+0x0C` | 0 in all 84 records, while the CTAB registers range from 0 to 8 |
| PRAM sampler names | Present as samplers in all three pixel CTABs, with one register, in all 84 records |

The MD5 relation is an observation about this file. The traced code compares the
key and does not compute it.

All 14 children carry the same capability records:

| Program | First mask | Second mask | Loaded rank | CTAB elements |
|---|---:|---:|---:|---|
| Vertex 0 | `0x30` | `0x100` | 3 | `PointLightPositions` 2 |
| Pixel 0 | `0x03` | `0x09` | 4 | `DirLightDirections` 2, no `PointLightPositions` |
| Pixel 1 | `0x13` | `0x09` | 5 | `DirLightDirections` 2, `PointLightPositions` 1 |
| Pixel 2 | `0x33` | `0x09` | 6 | `DirLightDirections` 2, `PointLightPositions` 2 |

The declared array sizes agree with the mask groups. I: value 1 at light `+0xDC`
is a directional light and value 3 is a point light. All 42 pixel programs
declare `shadowMap0` and `shadowColor`, which agrees with second-mask bit `0x01`.

Evaluating the selection rule with these records, pixel feature request `0x01`,
no value-2 lights and up to two value-1 lights give pixel program 0, 1 or 2 for
zero, one or two value-3 lights. Three or four value-3 lights match no record, so the rule returns
program 0. This is an evaluation of the static rule, not an observed draw.

## Limits

- U: the meaning of vertex second-mask bit `0x100` and pixel bit `0x08`. No
  request producer for them was identified.
- U: the meaning of descriptor word `+0x14`. The exemplar holds `0x805` for
  vertex programs and `0x31` or `0x4031` for pixel programs.
- U: the FILE word `+0x10`. In all 56 exemplar chunks it equals the fixed
  descriptor size `0x20` plus the program length.
- U: which installed containers set the external flag. The exemplar has none.
- Other writers of the node words `+0x134` and `+0x138` through different
  addressing were not excluded.
- The exemplar is one resource. Its counts are not a census.
- No client code ran and no device object was created.

## Reproduction

The instruction reads used Capstone x86-32 over the PE sections and ghidra-cli
for cross-references. The following commands show the main functions:

```text
ghidra disasm 0x00C2CAD0
ghidra disasm 0x00C2D6D0
ghidra disasm 0x00C2C3E0
ghidra disasm 0x00419850
ghidra disasm 0x0041B0F0
ghidra disasm 0x00C57050
ghidra disasm 0x00C40D00
ghidra disasm 0x00C3D790
ghidra disasm 0x00C6A010
ghidra disasm 0x00C66F50
ghidra disasm 0x00C67090
ghidra memory read 0x0130A4A4 60
```

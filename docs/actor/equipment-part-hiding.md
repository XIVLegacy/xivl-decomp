# Equipment part hiding and shape selection

A worn item can hide parts of another slot's model or select a morph shape on
it. The client reads one `EquipParam` row per gear slot, builds four lists of
short names, and applies the lists by name to the whole character model. This
page gives the rule as an ordered procedure, the columns it reads, and a check
of the names against installed models.

## Identity and method

The executable is the retail 1.23b `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instructions were read with Capstone on the
original PE bytes. Direct callers came from ghidra-cli and zword. Installed
files were read with bounded Python parsers. All results are static. No client
ran.

STATIC means read from instructions or image data. MEASURED means counted in
installed files. INFERRED marks a reading that joins several facts.

## When the rule runs

STATIC. The rule is part of `0x006BB080`, whose only direct call is
`0x006BE445` in mode 3 of `0x006BE3D0`. The
[mode stages](appearance-color-rows.md#live-path-of-mode-3-0x006be3d0) page
owns that route. The [cibf section](../resource/skeleton-record-and-cib-blocks.md#cibf)
owns the four conditions that skip the whole routine, among them a model
category other than 0.

STATIC. The gear rows are read only when both of these hold. Otherwise the code
continues at `0x006BD280` with the lists built so far:

- The virtual `+0x10` of the object at helper `+8` returns a resource for type
  `eqp` (`0x00657170`) and name `EquipParam` (`0x00FD2FD0`), at
  `0x006BB3B2..0x006BB3E3`.
- `cibb` byte `+0x15` is nonzero (`0x006BB1C5`, `0x006BB3E9`).

Before the gate, only the two `cibf` shape names can be in a list. The `cibh`
part also sits behind the gate.

## EquipParam block

STATIC. The block starts with four bytes. The first is a version byte, compared
with 2 at `0x006BB648`. The rest is read by `0x006B6B90`. Multi-byte fields are
big-endian:

| Offset | Meaning | Read at |
|---|---|---|
| `+0x04` | u16, equal to the row count in the installed file | not read here |
| `+0x06` | u16 row stride in bytes | `0x006B6B95..0x006B6BAC` |
| `+0x08` | u16 column count `n` | `0x006B6B91..0x006B6BA3` |
| `+0x0A` | `n` bytes, the bit width of each column | `0x006B6BE6` |
| `+0x0A + n` | rows | `0x006B6BBA` |

Each row is a bit stream, most significant bit first, without padding between
columns. The reader writes one byte per column (`0x006B6BE6..0x006B6C17`), so
the unpacked byte offset equals the column index.

STATIC. The row index is the model number `E` of the gear word minus 1
(`0x006BB454`). `E` is bits 19:10 (`0x006306B3..0x006306BE`). The caller does
not compare it with the row count. `E` equal to 0 selects a row of `0x128` zero
bytes (`0x006BB42B..0x006BB46F`). The words are helper `+0x98..+0xAC` in the
order `met`, `top`, `dwn`, `glv`, `sho`, `pch` (`0x006BB0D6..0x006BB11C`).

MEASURED. The block is a child of `client/chara/pc/cmn/0001`, 113264 bytes,
SHA-256 `3f71c608e46d616e78883acd262190366085ef2bc587b8ae48cc4538f573c929`. It
starts at file offset `0x2AE8` and has 94212 bytes. Version is 2, with 999
rows, stride 94 and 296 columns. 231 columns are 1 bit wide and 65 are 8 bits
wide. Header, widths and rows fill the block exactly. Columns 0 to 3 hold the
text `e001` to `e999`, and the row at index `i` carries number `i + 1` in every
row.

## Procedure

`T`, `D`, `G`, `F`, `P` and `M` are the unpacked rows for `top`, `dwn`, `glv`,
`sho`, `pch` and `met`. `T[0x25]` is column `0x25` of the `top` row. The lists
are A for attributes, S for shapes, O for objects and C for physics groups.
Comparisons are signed bytes. Every step is STATIC.

Inputs besides the six gear words are the model number `n` at helper `+0x58`
and the first accessory word at helper `+0xB0`.

1. Set `R` from `n`. The table at `0x00FD3FD0` gives 1 for `n` = 1, 2, 7, 9, 10
   and 12, 2 for 3 to 6, and 3 for 8 and 11. Any other `n` gives 1
   (`0x006BB3F4..0x006BB41A`).
2. Load `T`. Load the row of the worn `dwn` and set `bare` when its column
   `0x61` is 0 (`0x006BB421..0x006BB4A0`).
3. Let `top` replace covered slots. If `T[0x25]` is 0 the `dwn` number becomes
   the `top` number. `T[0x26]` does the same for `glv`, `T[0x27]` for `pch` and
   `T[0x28]` for `met` (`0x006BB4B2..0x006BB4E5`).
4. Load `D` with the resulting number. If `D[0x61]` is 0 the `sho` number
   becomes the `top` number (`0x006BB4EC..0x006BB522`). Then load `G`, `F`, `P`
   and `M` (`0x006BB532..0x006BB5D9`).
5. Set `sleeve`, `glove`, `inner` and `skirt` to 1 (`0x006BB5EB..0x006BB5FA`).
6. If the accessory word is nonzero, add A `cho` (`0x006BB5E4..0x006BB631`).
7. If `T[4]` is nonzero and the version byte is 2 (`0x006BB63A..0x006BB64B`):
   1. If `G[0x71]` and `G[0x72]` are nonzero and `G[0x76] <= T[8 + G[0x72]]`,
      add A `arm` and S `arm`, and clear `sleeve` and `glove`
      (`0x006BB651..0x006BB6E8`).
   2. If `M[0xC6]` and `M[0xC7]` are nonzero and `M[0xCB] <= T[0x0C]`, add A
      `inr` and S `inr`, and clear `inner` (`0x006BB6ED..0x006BB778`).
   3. If `D[0x4E]` and `D[0x4F]` are nonzero and `D[0x56] <= T[0x0D]`, add A
      `skd` and clear `skirt` (`0x006BB77D..0x006BB7CD`).
   4. For each nonzero `T[0x13..0x15]`, add S `pcb`, `pcr`, `pcl` in that order
      (`0x006BB7D2..0x006BB824`).
   5. If `T[0x16]` and `D[0x5C]` are nonzero, add S `blt`
      (`0x006BB83F..0x006BB85E`).
   6. For each zero `T[0x25..0x2C]`, add O `dwn`, `glv`, `pch`, `met`, `inr`,
      `nek`, `wrl`, `wrr` in that order (`0x006BB863..0x006BB8B7`).
   7. For each zero `T[0x35..0x39]`, add A `lpd`, `pcb`, `pcr`, `pcl`, `blt` in
      that order (`0x006BB8B9..0x006BB905`).
   8. By `T[5]`, 1 or 2 adds S `kos` and A `kod`. 3 adds S `kos`, `mom`, `sho`
      and A `kod` (`0x006BB907..0x006BBAFC`).
8. If `sleeve` is set, add C `b_top_sode`, `b_top_sode_l` and `b_top_sode_r`
   (`0x006BBB1F..0x006BBBA7`). This step also runs when step 7 was skipped.
9. Set `shin` to 1. If `D[0x4E]` is nonzero (`0x006BBBED..0x006BBBFD`):
   1. If `F[0x92]` is nonzero, let `k` be `F[0x93]`, with 4 read as 3. If
      `F[0x97] <= D[0x52 + k]`, add A `leg`, `lpd` and S `leg`, and clear
      `shin` (`0x006BBC03..0x006BBCEF`).
   2. If `bare` is set or `D[0x61]` is 0, add O `sho`
      (`0x006BBCF4..0x006BBD3D`).
   3. If `skirt` is set, `D[0x4F]` of 1 or 2 adds A `skt` and S `sso`. 3 adds A
      `skt`, `lpd` and S `sso`, `mom`, `sho` (`0x006BBD42..0x006BBF91`).
10. If `G[0x71]` is nonzero (`0x006BBF96..0x006BBFA1`):
    1. If `glove` is set, each zero `G[0x7F..0x80]` adds O `wrl`, `wrr`
       (`0x006BBFA7..0x006BC006`).
    2. Each zero `G[0x81..0x84]` adds O `idl`, `idr`, `ril`, `rir`
       (`0x006BC008..0x006BC091`).
    3. If `glove` is set, each zero `G[0x8D..0x8E]` adds C `b_top_sode_l`,
       `b_top_sode_r` (`0x006BC093..0x006BC12C`). `G[0x72]` of 1 adds S `hij`.
       2 adds A `hij` and S `ude`. 3 adds A `hij`, `ude` and S `kat`
       (`0x006BC12E..0x006BC3B1`).
11. If `F[0x92]` and `shin` are nonzero, `F[0x93]` of 1 adds S `sne`. 2 adds A
    `sne` and S `hiz`. 3 adds A `sne`, `hiz` and S `mom`. 4 adds A `sne`,
    `hiz`, `mom` and S `mom` (`0x006BC3B5..0x006BC640`, jump table
    `0x006BDAD4`).
12. If `P[0xAF]` is 1, add S `skd`, `sso`, `kos` and A `kos`, `kod`
    (`0x006BC645..0x006BC88A`).
13. If `M[0xC6]` is nonzero (`0x006BC8CA..0x006BC8D5`):
    1. If `M[0xD1]` is nonzero, add S `eri` (`0x006BC8DB..0x006BC921`).
    2. If `M[0xC8]` and `inner` are nonzero, add S `nek`
       (`0x006BC962..0x006BC991`).
    3. If `M[0xEC]` is 0, add O `nek` (`0x006BC9C3..0x006BCA10`).
    4. If `M[0xEB + 2 * R]` is 0, add O `eal`. If `M[0xEC + 2 * R]` is 0, add O
       `ear` (`0x006BCA51..0x006BCADC`).
    5. If `M[0xC8]` is nonzero, add A `nek` when `inner` is set, then A `cho`
       and `kub` (`0x006BCADE..0x006BCBAB`).
    6. If `R` is 2 and `M[0x104]` is 0, add A `mim`
       (`0x006BCBB0..0x006BCC00`). If `R` is 3 and `M[0x105]` is 0, add A `top`
       (`0x006BCC05..0x006BCC55`).
    7. Each zero `M[0x111..0x11E]` adds C `b_hir_ke_` plus `uf`, `ul`, `ur`,
       `ub`, `si`, `cf`, `cl`, `cr`, `cb`, `of`, `ol`, `or`, `ob`, `up` in that
       order (`0x006BCC5A..0x006BCCB7`, table `0x012BF374`).
    8. By `M[0xC7]`, 1 adds S `hia`. 2 adds A `kam` and S `hib`. 3 adds A
       `kam`, `lng` and S `hic`. 4 adds A `sta`, `kam` when `n` is 8, and O
       `hir` otherwise. 5 adds O `hir`, `fac` (`0x006BCCB9..0x006BCF7D`, jump
       table `0x006BDAE4`).
14. Add the [cibh names](../resource/skeleton-record-and-cib-blocks.md#cibh).
    Their mode byte is `M[0xC7]`, and this step runs even when `M[0xC6]` is 0
    (`0x006BCFA2..0x006BD1E0`).

The name tables for the loops are at `0x012BF400`, `0x012BF3E0`, `0x012BF3CC`,
`0x012BF3C4`, `0x012BF3B4` and `0x012BF3AC`.

The list names have no slot code, variant letter or number. The
[part row names](appearance-color-rows.md#attribute-cells) with a slot letter,
`v_` and a variant letter are a separate family from the `var_equip` rows.

## Applying the lists

STATIC. The lists are applied in this order. When virtual `+0x148` of the object
at `0x006BD289` returns null, O, A and S are skipped and only C is applied
(`0x006BD293..0x006BD29B`).

| List | Prefix | Reset first | Match | Effect |
|---|---|---|---|---|
| O | `o_` at `0x00FD3260` | none | Model instance name starts with prefix plus name (`0x006BD3AF..0x006BD3B6`) | `0x00C3B180` finds the instance and `0x0062E370` clears the visible bit of the instance and all its meshes (`0x006BD412..0x006BD41F`) |
| A | `atr_` at `0x00FD3264` | Every polygon group of the drawable gets flag 0 (`0x006BD4AF`, `0x006BD512`) | Group name starts with prefix plus name (`0x006BD630..0x006BD637`) | `0x00C3AE20(group, 1)` marks the polygon group hidden (`0x006BD666..0x006BD669`) |
| S | `shp_` at `0x00FD326C` | Every shape weight becomes 0.0 (`0x006BD6E0`, `0x006BD736..0x006BD73D`) | Shape name starts with prefix plus name (`0x006BD847..0x006BD84E`) | `0x00C3B630(shape, 1.0)` sets the weight (`0x006BD87A..0x006BD881`) |
| C | none | none | Physics group name equals the name (`0x00AC93A0`) | `0x00AC95D0(index, 0.0, 1)` disables the group (`0x006BD962..0x006BD97A`) |

The match for O, A and S is `0x006BE5E0`, a substring search from position 0.
The code accepts only a result of 0, so `shp_blt` also selects `shp_blt1`. The
search covers every name of one drawable. It does not test which slot a model
came from.

The [polygon group](../resource/wrb-model-chunk-readers.md#polygon-groups) and
[morph shape](../resource/wrb-model-chunk-readers.md#morph-shapes) sections own
what a hidden group and a weight do to a mesh. The face shape weights from
`cibf` are written after all four lists, at `0x006BD9F3..0x006BDA5C`. The new
state reaches the meshes at the end of mode 3, through `0x006BE4A0` and
`0x006BE4AF`.

`0x00C3B180` returns the first instance whose full name is equal
(`0x00C3B1DA..0x00C3B236`). If two instances share one name, each match clears
the first one again.

### Defaults and conflicts

- STATIC. A polygon group starts visible, because its byte starts at 0
  (`0x00C44945`). A mesh tag starts with its visible bit set (`0x00C44883`).
  The routine never sets a visible bit. It sets every shape it does not select
  to weight 0.
- STATIC. The lists only grow, and a repeated name has no further effect. If
  any row hides a part, no other row can show it. A row can stop another slot's
  later names only through `sleeve`, `glove`, `inner`, `skirt` and `shin`, or
  through the slot replacement in steps 3 and 4.
- STATIC. The `var_equip` part rows are applied after this routine, at
  `0x006BE46C`. They add hidden groups and write the weights of their own named
  shapes.
- INFERRED. The overlap tests compare layer heights. Columns `0x76`, `0x97`,
  `0xCB` and `0x56` give the height of a glove, boot, headgear and skirt. The
  `top` and `dwn` rows give the limit. A part at or below the limit is tucked
  in, so its own edge is hidden and shaped. A part above the limit instead
  changes the sleeve, trouser or collar.

INFERRED. A `top` with `E` = 0 selects zero rows for all six slots, because
`T[0x25..0x28]` and `D[0x61]` are then 0. Only `cho` from step 6 and the
`b_top_sode` names from step 8 remain, plus names from `cibf` and `cibh`.

### Example

With `n` = 1, no headgear, no necklace and model 1 in the other five slots, the
installed rows give S `blt`, `hij`, `sne`, C with the three `b_top_sode` names,
and empty A and O lists. Headgear 10 then adds A `kam`, S `hib` and the C names
`b_hir_ke_` with `uf`, `ul`, `ur`, `ub`, `cf`, `cl`, `cr`, `cb`, `of` and `ol`.
This is a computed result of the procedure without `cibf` and `cibh` names.

## Physics groups

STATIC. After the shapes, the routine calls virtual `+0x12C` of its first
argument (`0x006BD8ED..0x006BD8FC`). When that object exists, its virtual
`+0x40` supplies the group owner (`0x006BD906..0x006BD90D`). For each C name,
`0x00AC93A0` compares it with the name of every
[PHB group](../resource/cloth-chain-dynamics.md#group-kinds) and returns the
index of the first equal name or -1. The compare is exact. `0x00AC95D0` then
calls instance virtual `+8` with 0.0 and 1. These calls run in each mode 3
pass. The routine has no matching enable call.

So these names are physics groups, neither bones nor polygon groups. The hair
groups are switched off by headgear. The routine leaves the sleeve groups alone
only when step 7.1 clears `sleeve`.

MEASURED. In the file set below, `b_hir_ke_` names occur only in `hir_mdl`
files. All fourteen occur. No file in the set contains `b_top_sode`.

## Cibb bytes `+0x15` to `+0x17`

STATIC. The readers `0x00850E10`, `0x00850E40` and `0x00850E70` return bytes
`+0x15`, `+0x16` and `+0x17` of the `cibb` record. All return 0 without a record
or when bit 7 of byte `+3` is clear. The client
[sets that bit at load](cibb-pointer-and-record-flag.md#record-lookup-and-flag-write).
Each reader has one direct caller.

- `+0x15` gates the gear rules above.
- `+0x16` is read at `0x00664B81` in the actor setup. Its bit 0 becomes bit 21
  of actor dword `+0x2B70` (`0x00664B88..0x00664B9B`). The getter for that bit
  is `0x0065D080`. Its only direct caller, `0x0085388D`, is in the
  [look-at target resolver](chara-look-at-consumers.md). There it admits a
  lookup of node `EID_LOOK_AT1` on the target actor (`0x00853892..0x008538A6`).
  No effect on equipment was found.
- `+0x17` is read at `0x00664BB1` in the actor setup. A nonzero value gives the
  actor the
  [plain weather light and fog copies](../resource/chara-engine-samplers-and-light-inputs.md#which-actors-take-the-plain-copies).

MEASURED. All 316 files of the form `client/chara/<kind>/<model>/skl/0001` were
read. They hold 315 `cibb` records:

| Kind | Records | `+0x15` nonzero | `+0x16` nonzero | `+0x17` nonzero |
|---|---:|---|---|---|
| `pc` | 16 | 10, value 1, models `c001` to `c010` | 0 | 0 |
| `mon` | 96 | 1, value 1 | 11, value 1 | 0 |
| `wep` | 111 | 0 | 0 | 0 |
| `bgobj` | 92 | 0 | 0 | 92, value 1 |

The file without a record is that of `bgobj` model `b001`. The `skl/0000` files
hold 19 more records with the same split of `+0x17`: 1 in all 3 `bgobj` records,
0 in 10 `pc` and 6 `mon` records.

The one `mon` model with `+0x15` nonzero is `m917`. The six `pc` models with 0
are `c021` to `c025` and `c999`. With these records the gate skips the gear
rules for them.

## Columns read

The width is in bits. The bit offset counts from the start of the packed row.
Both come from the installed width table. The unpacked byte offset is the
column index. A range lists its first bit offset, and its columns are adjacent.

| Column | Index | Width | Bit offset | Slot row | Use |
|---|---:|---:|---:|---|---|
| `0x04` | 4 | 1 | 32 | `top` | Admits step 7 |
| `0x05` | 5 | 8 | 33 | `top` | Lower edge mode, 1 to 3 |
| `0x09..0x0B` | 9..11 | 8 | 65 | `top` | Limit for glove mode 1, 2, 3 |
| `0x0C` | 12 | 8 | 89 | `top` | Limit for headgear |
| `0x0D` | 13 | 8 | 97 | `top` | Limit for `dwn` skirt |
| `0x13..0x15` | 19..21 | 1 | 145 | `top` | Shapes `pcb`, `pcr`, `pcl` |
| `0x16` | 22 | 1 | 148 | `top` | Shape `blt`, with `0x5C` |
| `0x25..0x2C` | 37..44 | 1 | 163 | `top` | 0 hides object `dwn`, `glv`, `pch`, `met`, `inr`, `nek`, `wrl`, `wrr`. The first four also replace the slot's row |
| `0x35..0x39` | 53..57 | 1 | 179 | `top` | 0 hides attribute `lpd`, `pcb`, `pcr`, `pcl`, `blt` |
| `0x4E` | 78 | 1 | 204 | `dwn` | Admits steps 7.3 and 9 |
| `0x4F` | 79 | 8 | 205 | `dwn` | Skirt mode, 1 to 3 |
| `0x53..0x55` | 83..85 | 8 | 237 | `dwn` | Limit for boot mode 1, 2, and 3 or 4 |
| `0x56` | 86 | 8 | 261 | `dwn` | Skirt height |
| `0x5C` | 92 | 1 | 309 | `dwn` | Admits shape `blt` |
| `0x61` | 97 | 1 | 314 | `dwn` | 0 hides object `sho` and replaces the `sho` row |
| `0x71` | 113 | 1 | 330 | `glv` | Admits steps 7.1 and 10 |
| `0x72` | 114 | 8 | 331 | `glv` | Glove length mode, 1 to 3 |
| `0x76` | 118 | 8 | 363 | `glv` | Glove height |
| `0x7F..0x80` | 127..128 | 1 | 414 | `glv` | 0 hides object `wrl`, `wrr` |
| `0x81..0x84` | 129..132 | 1 | 416 | `glv` | 0 hides object `idl`, `idr`, `ril`, `rir` |
| `0x8D..0x8E` | 141..142 | 1 | 428 | `glv` | 0 disables `b_top_sode_l`, `b_top_sode_r` |
| `0x92` | 146 | 1 | 433 | `sho` | Admits steps 9.1 and 11 |
| `0x93` | 147 | 8 | 434 | `sho` | Boot length mode, 1 to 4 |
| `0x97` | 151 | 8 | 466 | `sho` | Boot height |
| `0xAF` | 175 | 1 | 532 | `pch` | Admits step 12 |
| `0xC6` | 198 | 1 | 583 | `met` | Admits steps 7.2 and 13 |
| `0xC7` | 199 | 8 | 584 | `met` | Hair mode, 1 to 5 |
| `0xC8` | 200 | 8 | 592 | `met` | Neck cover |
| `0xCB` | 203 | 8 | 616 | `met` | Headgear height |
| `0xD1` | 209 | 1 | 664 | `met` | Shape `eri` |
| `0xEC` | 236 | 1 | 691 | `met` | 0 hides object `nek` |
| `0xED..0xF2` | 237..242 | 1 | 692 | `met` | `eal`, `ear` pairs for `R` = 1, 2, 3. 0 hides |
| `0x104` | 260 | 1 | 715 | `met` | 0 hides `mim` when `R` is 2 |
| `0x105` | 261 | 1 | 716 | `met` | 0 hides `top` when `R` is 3 |
| `0x111..0x11E` | 273..286 | 1 | 728 | `met` | 0 disables a `b_hir_ke_` group |

The words mode, limit, height, edge and cover are INFERRED labels. The block
holds no column names. If a boot mode byte is 0, step 9.1 reads the limit at
column `0x52`, which is 0 in every installed row.

## Names in installed models

MEASURED. The set is every `0001` file in the `*_mdl` directories under `equ`,
`kao` and `acc` of `c001` to `c009`, 8746 files. The check compared the
generated names with PGRP, SHAP and model names by the same prefix rule. The
table lists the generated names found in each model directory.

| Model of | Attributes hidden | Shapes selected |
|---|---|---|
| `top` | `cho`, `skt`, `hij`, `ude`, `kos`, `nek` | `sso`, `hij`, `ude`, `kat`, `eri`, `nek`, `opi`, `opo` |
| `dwn` | `skd`, `lpd`, `kod`, `sne`, `hiz`, `mom` | `kos`, `mom`, `sne`, `hiz`, `sho` |
| `glv` | `arm` | `arm`, `ude` |
| `sho` | `lpd`, `leg` | `leg`, `sho` |
| `pch` | `pcb`, `pcr`, `pcl`, `blt`, `kod` | `pcb`, `pcr`, `pcl`, `blt` |
| `met` | `inr` | `inr`, `met` |
| `hir` | `kam`, `lng`, `sta`, `top` | `hib`, `hic` |
| `fac` | `kub`, `mim`, `top`, `nek` | none |

One `top` file also holds an `atr_leg` group. Every generated attribute name
occurs in the set. The shapes `skd`, `hia`, `huf`, `elm` and `elf` occur in no
file. Every object name except `o_inr` occurs, each only in the directory with
the same three letters. No step generates the object name `top`.

## Lane 14 of the face word

STATIC. Two readers cut the same face word lane to different widths.

- The accessor `0x006B8170` sends id 14 through table `0x006B828C` to
  `0x006B821B`. It shifts right by 27 and masks with 7, so it returns bits
  29:27 (`0x006B821B..0x006B821F`).
- `0x006BB080` first calls `0x00630660`, whose second output is the word
  shifted right by 14 and masked with `0x7FFF`, bits 28:14
  (`0x00630673..0x0063067E`). It then shifts by 13 and masks with 7
  (`0x006BD9E3..0x006BD9ED`). `0x006B9B50` therefore receives bits 28:27, and
  bit 2 of its argument is always 0.

## Limits

- The path from a loaded model file to an instance in the drawable was not
  retraced here. That all slot models share one drawable is INFERRED from the
  single drawable the routine searches and from the names above.
- No load that contains two instances with the same name was looked for.
- Columns outside the table are not read by this routine. Other readers of the
  block were not searched.
- What enables a disabled physics group again after a gear change was not
  traced. The [bone physics
  setting](../resource/cloth-chain-dynamics.md#the-bone-physics-setting) has an
  enable path of its own.
- The appearance of a character was not observed.

## Reproduction

Verify the executable hash. Disassemble `0x006BB080..0x006BDAD1`,
`0x006B6B90..0x006B6C22`, `0x006306A0..0x006306CB`, `0x00630660..0x00630699`,
`0x006BE5E0`, `0x0062E370`, `0x00C3AE20`, `0x00C3B180`, `0x00C3B630`,
`0x00AC93A0`, `0x00AC95D0`, `0x00850E10..0x00850E94` and
`0x00664B77..0x00664BC8`. Read the pointer tables at `0x012BF374..0x012BF40B`
and the dwords at `0x00FD3FD0`. For the data, unpack the block at the offset
above with its width table and run the steps in order.

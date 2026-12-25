# Goobbue mount appearance resolver

The pinned client's native mount resolver receives a family and grade, but
does not use the grade to select a Goobbue model. This is a retail-client
selection limit, not an absence of other `m048` model assets.

At `0x0065E040` (RVA `0x0025E040`), the resolver reads the family and
selects a table pointer. The branch at `0x0065E068` enters the grade-key
search only for family 0. Any nonzero family proceeds with the first table
record. The Goobbue family-1 table at `0x00FC0CA8` contains one record,
`(grade=0, model=48, A=0, B=2, C=0)`, followed by a sentinel with grade
`0xFFFFFFFF`. Its packed graphic is 2048. A supplied family-1 grade of 2
therefore cannot select a second retail Goobbue record through this
resolver; it selects the same first record.

A separate numeric-return helper at `0x007055E0` first tests receiver byte
`+0x15D`. When nonzero, it zero-extends that byte into a stack dword and
passes its address to `0x00584F70` (`0x007055E1`-`0x00705602`). When
`+0x15D` is zero, it tests receiver byte `+0x15F` against `1`; equality
passes the address of a stack dword containing `0x101` to `0x00584F70`
(`0x0070560B`-`0x0070562D`), while the other branch
calls `0x00748920` (`0x00705636`-`0x0070563B`). These instructions do not
map a `+0x15F` value of 2 to `0x102`, identify the latter call's return
semantics, or change the separate model resolver's table.

A static trace follows opcode `0x01A0` grade through actor
and scene fields into this resolver, and identifies `m048/e001`
and `e002` models sharing a skeleton and bone palette. Those facts support
a possible alternate model asset but not a stock grade-to-asset mapping.
No retail capture here proves a grade-2 Goobbue was displayed, and no
client hook, client-file edit, or runtime probe was performed.

The resolver branch and 20-byte table records were checked directly in
`ffxivgame.exe` (image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`).
The listed model resources and native branch establish the bounded asset
and grade observations; they do not establish a runtime model swap.

## Resolved carrier association

STATIC. Let `R` denote the source character and `M` the separately created carrier.
`0x006667F0` reads family `R+0x2B9C` and grade `R+0x2BA0` and calls
`0x0065E040` at `0x0066688A`. It requests an actor through `0x007C9110`
with type `0x11` and ID argument `0xC0000000` at `0x006668CF`-`0x006668D7`.
Only a nonnull result reaches `0x006627E0` at `0x006668E9`. The following
copy installs the resolver's 29 dwords at `M+0x13C8`, then calls
`0x0065D730` at `0x00666901`. The fixed family-1 record supplies
the separate carrier's appearance.

`0x006627E0` stores `R+0x2B94=M` at `0x006627FC` and, for a nonnull `M`,
stores `M+0x2B98=R` at `0x0066281E`. It invokes `M` virtual slot `+0xC0`
with `R`, selector 0 and pointers to two zero four-float vectors
(`0x00662806`-`0x0066282E`). The call direction is carrier to source.
Selector 0 is hierarchy record 0 and both local offsets are zero, see
[placement](mount-rider-attachment.md#placement).

The reciprocal getters check both sides. `0x00662880` returns `M` only
when it is nonnull and `M+0x2B98=R`. `0x0065E020` returns `R` only when
it is nonnull and `R+0x2B94=M`. A broken backlink returns null in either
direction. Replacement in `0x006667F0` first invokes the previous carrier's
virtual slot `+0xC4`, clears both links and submits that carrier to
`[R+0x118]` virtual slot `+0x08` (`0x00666832`-`0x0066686A`).
`0x00665FF0` performs the same detach, link clearing and owner call for
removal (`0x00665FF4`-`0x0066602E`). The dismount handler uses the twin
`0x00666040`, and [release](mount-rider-attachment.md#release) gives its time. The later flush of the
delete queue was not timed.

To reproduce this association, disassemble `0x006667F0`, `0x006627E0`,
`0x00662880`, `0x0065E020` and `0x00665FF0` from the executable identified
above. Follow the nonnull creation branch and compare the two getter
predicates with the writes and removal order. The tracked primary
`CharaActor` table at `0x00FC0D34` places `0x00A60620` at slot 48
(`+0xC0`) and `0x00A603D0` at slot 49 (`+0xC4`), as indexed in
[`ffxivgame.vtable_slots.jsonl`](../../config/ffxivgame.vtable_slots.jsonl).
The constraint update at `0x00A5FF60` and the source's matrix accessor
`0x0065D480` are the next trace points.
The [sustained mounted gait](#sustained-mounted-gait) section below owns the
qualified walk/run names and paired requests. [Reveal](mount-rider-attachment.md#reveal) records the
carrier readiness test. Attachment evaluation order and a captured mounted
frame remain open.

## Qualified hierarchy matrix and zero local placement

STATIC. For the retained primary CharaActor table, constraint update `0x00A5FF60`
reads selector `+0x24` from the constraint at `M+0x48`. A nonnegative
selector calls the source's slot 25 (`0x00A6008D`-`0x00A600A4`).
Selector 0 therefore reaches `0x0065D480 -> 0x00855070`. The predicate in
`0x0065BD60 -> 0x00846DC0` is `selector & 0x00FF8000 != 0`. Zero fails
and reaches `0x007CCF70 -> 0x00A5FEF0`, bypassing controller entries.

The standard CharaActor [constructor factory](chara-turn-and-field-consumers.md#model-draw-admission)
installs RaptureModelObject at actor `+0x0C`. Under that retained table,
`0x00A5FEF0` calls slot 5, `0x008DE780`, which tests model `+0xD8` for a
nonnull Drawable. True dispatches slot 71, `0x008DEE90`, with index 0.
That wrapper calls `0x006693C0`. With nonnull Drawable `+0x334`, its
pointed object `+8` supplying a positive u16 count at `+0x50`, index 0
selects the first `0xA0`-stride matrix record from `+0x44`
(`0x006693EC`-`0x00669411`). The result is that record multiplied by the
matrix at the start of the pointed object. The associated skeleton name remains open. A missing or empty hierarchy returns
Drawable `+0x30` instead. A null model Drawable takes the separate model
slot-25 matrix-copy fallback in `0x00A5FEF0`.

Constraint creation stores the first local vector at constraint `+0x00`
with W forced to 1 and the second at `+0x10` with W forced to 0
(`0x00A606FD`-`0x00A6073F`). The selected zero arguments therefore become
`(0,0,0,1)` and `(0,0,0,0)`. Primary slots 56/57 select
`0x00620C40/0x00620D00`, copying those respective vectors.
At `0x00A5FFB5`-`0x00A60088`, the second vector goes through
`0x00652200`; zero produces the identity rotation. The first vector
replaces its last row. Slots `+0x9C` supply source and carrier scales.
`DIVPS` at `0x00A6001A` computes carrier/source, and `0x00430350` builds
the XYZ ratio diagonal with bottom-right 1. Helper `0x00545670` copies it.

Use row-major storage with translation in the last row. Let `S` be the
ratio diagonal, `Q` the local rotation with its replaced last row, and
`H` the source hierarchy result. Calls `0x00A60088/0x00A600BA` produce
`(S * Q) * H`. The result goes to the carrier model's slot `+0x68` at
`0x00A600EF` and its last row to the carrier position setter at
`0x00A600FD`. With unchanged zero local vectors this is `S * H`, which
preserves H's translation. The ratio division follows the instruction's
floating-point behavior directly. A portable finite result requires finite,
representable ratios and products.

For the retained RaptureModelObject table, slot `+0x68` is `0x008DEC70`.
It copies the matrix into model `+0x50..+0x8F`, then tests diagonal XYZ
and translation XYZ against binary64 constants at `0x01065580/0x01065578`,
exactly negative/positive maximum finite binary32. An unordered comparison
or failure of a strict bound reaches `0x008DED5D`, whose returning path
replaces the stored matrix with identity (`0x008DED9F`-`0x008DEDCA`).
The guard covers those six lanes.

Helper `0x0061D050` receives the right matrix in ECX, output as stack
argument 1 and left matrix as stack argument 2. Each output row forms
four binary32 vector products and sums the Y and X contributions first,
then Z, then W (`0x0061D07D`-`0x0061D0BC` for row 0). This specifies operand order and ordinary binary32 accumulation.
Exceptional floating-point equivalence remains open.

## Selected idle request and update ownership

STATIC. Helper `0x00666090` tests family `+0x2B9C`. Nonzero copies the supplied
16-byte motion name and changes bytes 5/6 to `g`/`b`; zero returns the
supplied name (`0x00666090`-`0x006660C9`). The selected-state-`0x0F`
branch `0x007BC246`-`0x007BC275` passes `cbnm_ch_id0` through it and
calls `0x007B8D40` on `R+0x438`. Family 1 thus requests `cbnm_gb_id0`.
Subphase 5 first requires flag `0x400` clear. With a current carrier, it
also requires `0x007A71E0(M+0x590)` false and carrier slot `+0x2BC`
nonzero (`0x007BC15C`-`0x007BC1A3`). The winning [provider root](../resource/actor-motion-resource-provider.md#ordered-local-roots-and-fallback-graph) remains open.
The [bank census](locomotion-bank-census.md#the-walk-and-run-set-outside-emp_emp)
independently establishes the c001 `cmn/rid/base/0000` entry's existence.

Constructor `0x00A60BFB`-`0x00A60C2A` binds the actor to
`UPDATE_MODEL_TRANSFORM`, adapter `0x00A68EF0`, thunk `0x00A61180`
and group 170 from `0x010935B8`. The thunk selects actor slot 86,
`0x00A5FF60` for the primary table. Creation and update set the carrier
base task offset to the source's offset plus `0x32`
(`0x00A60744`-`0x00A60770`, `0x00A5FF87`-`0x00A5FFB3`).
Setter `0x00A60900` moves the actor record and forwards the effective
offset to the model at `0x00A609C9`-`0x00A609D9`. Model setter
`0x00A61BA0` moves matrix update/wait records using groups 190/192
from `0x010935E0/0x010935E8`.

With retained registrations, representable offsets and both additional
offset bytes `+0x45` still zero, source base offset `o` gives source
matrix update/wait at `190+o`/`192+o` before carrier transform at
`220+o` in the [ascending group walk](../resource/action-queue-scheduler-handoff.md#dispatch-and-argument-cleanup).
Matrix callback `0x00A62630` can run `0x00A61780` directly or submit it
through the selected backend. Wait callback
`0x00A612A0 -> 0x004233C0` dispatches backend slot `+0xA4`.
Worker completion and resource admission require separate evidence. Other
offsets, intervening record mutations, completed moving rider poses, later
nonzero local vectors and a mounted frame remain open.

Reproduce from the identified PE by disassembling `0x00855070`,
`0x00A5FEF0`, `0x006693C0` and `0x00A5FF60`, then checking the helper
operands and the primary actor/model table cells. A numeric order check
uses ratio `(2,3,4)` and an H translation `(7,11,13)`. The
AUTHORED check expects `S * H` to keep that translation.

## Current scale and carrier assignment

STATIC. The [type-0x11 factory](../resource/attribute-resource-and-scene-binding.md#character-factory-and-world-provider)
reaches CharaActor construction through `0x0079FB34 -> 0x0065F180`.
Under the [standard model factory](chara-turn-and-field-consumers.md#model-draw-admission),
the primary actor table `0x00FC0D34` selects `0x00660CD0` at slot
`+0x98` and `0x00A5F910` at `+0x9C`. The latter reads actor `+0x0C`,
calls model slot `+0x58` and copies the returned Float4 to its output.
RaptureModelObject table `0x010653A4` selects `0x008DDB90`, which returns
model `+0x20`. The constraint uses these current model scale lanes.

Actor setter `0x00660CD0` compares the requested and current four lanes.
Its positive distance branch at `0x00660D4C` calls `0x00A5F900`, which
forwards to model slot `+0x54`. The retained model target `0x008DDB50`
copies all four lanes to `+0x20` and updates the dirty byte at `+0x29C`.
Constructor `0x00A62CA0` initializes that Float4 to `(1,1,1,1)` at
`0x00A62CC7`-`0x00A62CF8`, using binary32 1 at `0x00F54F70`.
Subsequent setter calls can change those lanes.

The selected branch of controller update `0x008531C0` requires byte 0
mask `0x01` set. It obtains source R from controller `+0x34` and M through
`0x0065E000`, the raw `R+0x2B94` getter. With both nonnull, both virtual
`+0x268` calls must return zero at `0x0085333C/0x0085334C`.
`0x00853354` calls `0x006651C0` on R, stores the scalar as binary32,
then obtains R's current scale through `+0x9C` at `0x0085336C`.
The broadcast scalar multiplies that Float4 with `MULPS` at
`0x00853387`. Helper `0x0061CF60` preserves XYZ and forces W to 1.
The desired vector goes to `0x0065C0D0` with the other arguments
`0.0,0` at `0x008533AB`, then to M's virtual `+0x98` at `0x008533BF`.
The absent-carrier fallback is a different branch.

Consequently this reached branch requests carrier XYZ equal to binary32
products of the factor and current source XYZ. The constraint still reads
both current scale vectors and divides carrier by source. The observed result depends on both current vectors, including setter
admission, rounding, intervening writes and completion.

## Qualified Cibb query 9

STATIC. Factor reader `0x006651C0` starts with 1. An absent `R+0x2B10`
returns it. Family `R+0x2B9C` nonzero supplies query 9, while zero supplies
query 8. `R+0xE0 == 0x7FFFFFFF` selects `0x00852160`. Its unsigned
query bound is 7 at `0x00852189`, so query 9 returns 1. The other branch
calls `0x00852150 -> 0x00850C70` with mode 1.

The [Cibb installation and copied-input contract](cibb-pointer-and-record-flag.md#selected-copied-input-cibb-profile)
owns actor `+0x2B10`, the installed resource at Cibb `+4`, its interface
at resource `+0x40` and the virtual `+4` result P. Query 9 requires the
resource nonnull, P byte 3 bit `0x80` set, and P byte 0 equal to 1.
Its jump-table cell at `0x00850DBC` selects `0x00850D1B`, which
sign-extends `i16(P+0x40)`, converts to binary64 and divides by binary64
1000 at `0x00F91C48`. `0x00850D87` narrows to binary32. This returns the scaled signed field directly. An absent resource, clear flag or
different version leaves query 9 at 1. The interface and returned pointer still need to identify current records.

In the authenticated c001 skeleton below, physical row 1 is the published
typed `0x63696262` member at whole-input offset `0x13C8`, length `0x54`.
Its signed field `+0x40` is 1154. If the actual current actor lookup and
copied-input installer retain that same version-1 record, set its admission
flag and take the non-sentinel query-9 branch, the factor has binary32 bits
`0x3F93B646`. The m048 skeleton's own typed Cibb member, physical row 0
at offset `0xC0`, length `0x54`, instead has that field zero. The factor call reads R. The live lookup winner remains an input.

## Installed idle and root correspondence

The following read-only observations use the installed retail resources,
PWIB/RES directory offsets, SHA-256 and `xivl inspect` with the skeleton,
animation and WRB model parsers. Paths are relative to the installation.
Live resource selection and rendered output remain separate checks.

| Resource | Size | SHA-256 |
|---|---:|---|
| `client/chara/pc/c001/skl/0001` | 54672 | `d90a756fc1cba6f03bb8dc102b367feb905b5e57a00d209ff4fccddaa17cd031` |
| `client/chara/mon/m048/skl/0001` | 22736 | `23fbfd89c5d06285589f5b76f6f0c278468c757e6b8eda662a3013782eed1128` |
| `client/chara/pc/c001/act/cmn/rid/base/0000` | 127776 | `c40340015280ae3d402b01f41848d57f477d296deea7313c27d4877180aacb75` |
| `client/chara/mon/m048/act/cmn/rdd/base/0000` | 55920 | `35fda1f9bcd42dbc58fb208085d9d0c05b9457a267f9de5f696d35bc4d01842a` |
| `client/chara/mon/m048/equ/e001/top_mdl/0001` | 244868 | `61ae15fc45eaff08570c03335cf2b158b4783eafa6de3529bf966a5cda272721` |

Each skeleton has one parsed block at entry path `[3,0]`, one root and
`0xB0`-stride records. c001 has 95 records starting at whole-input offset
5376, and m048 has 68 starting at 528. Record 0 in each has self/name index
0, parent and next sibling `0xFFFFFFFF`, first child 1, and primary string
`n_root`. The respective string spans start at 22096 and 12496, length 7
including NUL.

INFERRED under the current hierarchy retaining this constructed skeleton.
The [constructor ordinal association](../resource/skeleton-joint-access.md#constructor-association)
joins construction ordinal i to output record `O_i` at stride `0xA0`.
The [local matrix producer](../resource/skeleton-output-float4-submission.md#local-output-matrix-production)
writes posed G into the first `0x40` bytes and `transpose(B * G)` into
the next `0x40`. Therefore the selected hierarchy record 0 is the G for
the installed `n_root` ordinal under that same-object condition. The H
accessor above multiplies G by the matrix at the hierarchy object's start,
before the separate inverse-bind output. A missing hierarchy still takes the documented Drawable fallback.

The rider bank's physical row 23 is the `cbnm_gb_id0` MTB member at offset
80852, length 8301, SHA-256
`dacb9e2c2c23ef4a894ff951f43fba51282df63c55be0e382bee20345fab1f9b`.
The carrier bank's row 0 is its `cbnm_gb_id0` MTB at offset 272, length
20247, SHA-256
`a01946978cad1b8d1bcebc02b191e5684f1bf2511502e03776b79382f068c4e2`.
These members establish installed clip availability for the selected idle
name. The current provider root, clip clock and successful pose update remain
conditions.

The model's first RES row covers `[144,244662)`. Inspecting that bounded
child as `wrb-model` yields 3 meshes, 6 streams and 1 resource. Its outer
PWIB declares total 244880, 12 beyond the file length at the next 16-byte
boundary. Outer loader acceptance and shader and texture presentation remain separate checks.

To reproduce, verify the identified PE and resource digests, disassemble the
scale getter/setter, constructor, `0x008531C0`, `0x006651C0` and both Cibb
reader arms with Ghidra CLI or LLVM i386 disassembly. Check the table cells,
binary32 1 and binary64 1000 directly. Inspect the skeletons and banks, then
compare the listed physical directory rows, typed Cibb words and field offsets.
Pass only the model's bounded first child to the WRB parser when checking its
structure. A private wrong-field check substituting query-8 offset `+0x32`
for query-9 offset `+0x40` changes the c001 result. The default-arm cases for version, flag and sentinel each expect 1.

Actual source/carrier current scales, the selected Cibb winner, retained
hierarchy identity and same-frame update completion remain runtime inputs.
A mounted frame remains to be verified.

## Resolver record and selected carrier appearance

STATIC. The mounted creator calls appearance initializer `0x005670D0`
at `0x00666870`, then passes that same local block to `0x0065E040` at
`0x0066688A`. The initializer clears dwords 0 through 27. At
`0x0056712A`-`0x00567133`, flag dword 28 becomes
`(previous & 0xFFFFFFFA) | 2`. Thus flag bits 0/1/2 are 0/1/0, while
higher bits are preserved. This does not establish the whole flag word as 2.

The family-1 table's model field 48 goes through `0x006B5520` at
`0x0065E08A`. Its add at `0x006B5524` is 10000. The store at
`0x0065E08F` therefore writes base-model dword 0 as 10048. Packer
`0x00630760`, called at `0x0065E0A2`, ignores its first numeric argument
and writes `((B & 0x3FF) << 10) | (C & 0x3FF)`. With the selected
table fields `(A,B,C)=(0,2,0)`, this is 2048, stored as dword 14 at
`0x0065E0AE`. Dword 1 is 2. Dwords 2..13 and 15..27 remain zero.
This is the generated 29-dword request under the retained local-storage
and successful carrier-creation conditions.

The copy at `0x006668EE`-`0x006668FD` transfers 29 dwords to
`M+0x13C8`. The subsequent `0x0065D730` backfills zero first-bank fields,
including `M+0x1400 -> M+0x138C` at `0x0065D85F/0x0065D865`, and arms
phase 1. The [appearance apply path](appearance-dirty-apply.md#event-to-renderer-handoff)
owns queue readiness and fallback. On its reached apply, `0x00665E40`
copies the selected 29 dwords at `0x00665EF0`-`0x00665EFB` and calls
the current helper's slot `+0x64` at `0x00665F0D`.
The helper constructed by `0x00664814 -> 0x006B7600`, retained at
`M+0x2B5C` by `0x00664827`, installs table `0x00FD3ED4` at
`0x006B764E`. Its `+0x64` cell is `0x006B7840`. The same requested
dword 14 goes from input `+0x38` to helper `+0x9C` at
`0x006B78F8/0x006B78FB`.

Under these current-record and helper conditions, the
[path decoder](appearance-path-decoder.md#base-model-split) splits 10048
as category 1 and model 48. Dword 14 is top gear slot 1, whose E lane is
`(2048 >> 10) & 0x3FF = 2`. The model pass consequently attempts
`/client/chara/mon/m048/equ/e002/top_mdl/0001`, not e001.
The [resource registration](appearance-resource-slots.md#bank-numbers)
uses model index 3, bank 5 and flag 2. Skeleton bank 1 still selects
`/client/chara/mon/m048/skl/0001`. File lookup success, current registrations
and resource completion remain conditions. The e001 inspection above is an
independent structural probe, not evidence that this resolver selects it.

## Selected texture row and startup override

STATIC plus installed row observation. For category 1, model 48, top kind
0, E=2, P=0 and Q=0, the
[row-key arithmetic](appearance-path-decoder.md#row-keys-requested-by-0x006b6850)
requests `var_equip` key 1048002000. In the authenticated installed sheet,
that row is enabled and occupies data span `[424,636)`. Its logical
columns `0x6C/0x6D` map to physical columns 108/109, both s32 zero,
at data offsets 624/628. The schema has 92 f16, 16 bool and 3 s32
columns, giving a 212-byte row with identity column mapping.

| Installed resource ID | Role | Size | SHA-256 |
|---|---|---:|---|
| `0x03A70001` | `var_equip` definition | 45854 | `4ae3ee1136256fa456c453a96d8bed853f74cc0824f61e24655ff202391bb547` |
| `0x03A7015B` | Data | 636 | `ad3b456219ecd95b5c69256e5bdc2476f58e756478a44714c476aeb3d412b0be` |
| `0x03A7015D` | Offsets | 4004 | `d89ee450a20fbc044586616271c02616d0a3bbc4ed9275e6e9e8b52a0c553ea8` |
| `0x03A7015C` | Enable ranges | 24 | `4086419bd33450df3b2c4fb6ea4f56582e81d0989a42eec404a7a74e4c03f86a` |

The block begins at key 1048001000 and covers 1001 slots. Column `0x6C=0`
takes `0x006B7BDB`, retaining model number 48 rather than looking up a
`var_tex_path` redirect. Column `0x6D=0` supplies texture entry 0000 at
`0x006B7C08`. The top texture registration is bank `0x12`, flag 0.

The initialized flag bit 0 alone does not settle its suffix. At
`0x00665E58`, apply calls `0x004181E0 -> 0x0041BD00`, reading global
`0x01329888`. The signed comparison at `0x00665E5D/0x00665E60` forces
input flag bit 0 to 1 for a result below 2, before copying and dispatching
the block. It restores the input bit at `0x00665F41`-`0x00665F4B` after
helper dispatch. Helper `0x006B7840` maps that effective bit to `+0x40`
bit 13. The [texture path builder](appearance-path-decoder.md#texture-directory-paths)
reads that bit at `0x006B7C30`, selecting `_tex2/` for 1 and `_tex1/`
for 0. With the unchanged generated record, the two cases are:

| Current signed startup value | Selected top texture path |
|---|---|
| Below 2 | `/client/chara/mon/m048/equ/e002/top_tex2//0000` |
| At least 2 | `/client/chara/mon/m048/equ/e002/top_tex1//0000` |

The doubled slash is the native formatter's result. The retained
[startup consumer](../input/system-configuration-consumers.md#reader-widths-and-consumer-defaults)
joins current `config.sys` block `C+0x3C` through `0x00403183`,
`0x004181D0` and `0x0041BCF4` to that global. The reader writes default
0 at `0x00405D2E` before opening the file. If no file replaces that
default and the startup publication remains current, this selected apply
uses tex2. A supplied current block must use its actual value. This is
separate from SystemConfig group 7 key 30 `character_texture_resolution`
and does not assign that setting's default to the mounted creator.

## Installed e002 inputs and reproduction

Read-only PWIB directory and bounded WRB model inspection identifies the
following resources relative to the installation. Both texture banks have
the selected numeric entry. Existence does not establish GPU admission.

| Resource | Size | SHA-256 |
|---|---:|---|
| `client/chara/mon/m048/equ/e002/top_mdl/0001` | 282016 | `1772e5378c9886d260b3a7f59fc8cb3042666cdf7051dc0617fd68377228518c` |
| `client/chara/mon/m048/equ/e002/top_tex1/0000` | 419312 | `4b564dbcefc6433d2fd00defed957340c255096a87e2d64f7756ccfb3005d88e` |
| `client/chara/mon/m048/equ/e002/top_tex2/0000` | 1672688 | `094cc71debba56b8f5d7eae599587dbdc84bd72f1d9c24d8e96371ad0bfe91d0` |

The model's physical RES row 0 covers `[144,281807)`, length 281663,
and identifies `m048e002`. Its bounded `wrb-model` parse yields 4 meshes,
8 streams and 1 resource. All three whole-file lengths equal their PWIB
declared totals. The common skeleton and mounted animation banks retain
their separately pinned identities above.

Reproduce with the identified PE, Ghidra CLI or LLVM i386 disassembly of
`0x005670D0`, `0x0065E040`, `0x006B5520`, `0x00630760`, the carrier copy,
`0x00665E40`, `0x006B7840` and both path builders. Check the helper table
cell, the effective flag before the copy and its later restoration. Decode
the pinned sheet definition in memory, walk offset and enable arrays for key
1048002000, then read its two mapped s32 columns. Hash the three installed
e002 resources and inspect the bounded model child. A wrong E shift of 12
must fail the expected model number 2. Startup values 1 and 2 must select
different suffixes without changing e002 or entry 0000.

This fixes the selected model and the conditional texture paths. It does not
prove current record preservation, the caller's current startup value,
successful asset publication, a completed mounted pose or a displayed frame.

## Sustained mounted gait

STATIC. This section qualifies the selected mounted machine and steady walk/run
names. `C` is the source CharaActor, `S=C+0x590` its posture object and
`H=C+0xBF0` its movement helper. For selected byte `S+0x5A8=0x0F`, installer
`0x007AC5A0` uses index table `0x007AC78C` and target table `0x007AC75C`
to reach `0x007AC6D3`. It calls `0x008C0AD0` on `S+0x1D0` at
`0x007AC6EE`. That installer builds a delegate for callback `0x008BF9D0` with
`0x008C4B50` and passes it to `0x007A78B0` at
`0x008C0B22..0x008C0B44`, retaining it at `H+0x298`.

Movement update `0x007AFD90` passes requested level `H+0x1A0` to that
delegate at `0x007B0136..0x007B0145`. The later applied-level store at
`0x007B0208` is separate. In the mounted callback, level 1 reaches walk
handler `0x008B71A0` at `0x008BFA7D`, level 2 reaches run handler
`0x008B95A0` at `0x008BFA63`, and level 0 reaches stop handler
`0x008B5C40` at `0x008BFA89`. This run rule applies to level 2. The [local selector and remote move-state paths](locomotion-selection.md)
own their distinct upstream admissions. The mounted callback itself uses
its retained actor and has no self/peer identity test in this level dispatch.

The primary motion completion callback `0x008ABF70` maps finished walk-start
states 6 through 11 to state `0xC` at `0x008AC03F..0x008AC04E`, and finished
run-start states 15 through 20 to state `0x15` at `0x008AC059..0x008AC068`.
Both call common transition `0x008B5840` with force 1, blend count 10 and
the supplied phase. The walk and run handlers also switch from the other
speed's loop to their own loop on the forward heading arm, at
`0x008B85D0..0x008B8624` and `0x008BA9D6..0x008BAA2A`. Reverse-heading,
start, stop, mounting and dismounting branches remain separate from this
sustained-only qualification.

Mounted name table `0x008AA6F0` selects a 16-byte row by state index.
State `0xC` selects `cbnm_ch_01f_lp0`, copied from `0x01059D80`, and
state `0x15` selects `cbnm_ch_02f_lp0`, copied from `0x01059E10`.
The table calls `0x00666090(C,name)` at `0x008AABE2` before consuming
the result through `0x007B1960`. With `C+0x2B9C` zero, the helper returns
the input pointer. With that family dword nonzero, it copies 16 bytes to
shared buffer `0x0133F074` and replaces bytes 5 and 6 with `g` and `b`
at `0x006660B6..0x006660BD`. Under the independently qualified family-1
resolver this yields `cbnm_gb_01f_lp0` and `cbnm_gb_02f_lp0`. The helper accepts any nonzero family. Its output lives in a shared buffer.

On the successful primary request branch, `0x008B5840` first requests the
selected motion through `0x007B9030` on `C+0x438` at `0x008B5A3A`.
It then calls the [reciprocal carrier getter](#resolved-carrier-association)
`0x00662880` at `0x008B5B1E`. A nonnull carrier receives the same name,
blend count, phase and loop flags through `0x007B9030` on carrier `+0x438`
at `0x008B5B4C`. Primary request failure takes a separate metadata fallback
before any paired retry. The branch proceeds independently of the carrier request result. Provider
resolution and completed poses require separate evidence. The transition marks states 1, `0xC` and `0x15`
with the loop flag at `0x008B59CA..0x008B59E3`, and marks a previous and new
`0xC/0x15` pair with the separate shared-phase flag at
`0x008B59E8..0x008B5A0B`. The [playback argument contract](locomotion-selection.md#playback-arguments-0x007b9030)
owns these flags and the still-unresolved role of the float argument 1.0.

### Installed two-role loop members

Read-only PWIB/RES and bounded MTB inspection of the two bank identities
[listed above](#installed-idle-and-root-correspondence) finds these
members. Rows are physical zero-based RES rows, and offsets count from the
whole bank input. The Header values below are payload `+0` and `+4`, using
[the MTB section and Header layouts](../resource/mtb-container-framing.md#header-and-tables).

| Role and bank | Motion | Row | Offset | Length | Header values | Member SHA-256 |
| --- | --- | ---: | ---: | ---: | --- | --- |
| c001 `act/cmn/rid/base/0000` | `cbnm_gb_01f_lp0` | 26 | 116260 | 5901 | 30.0, 40.0 | `d8feb651544f8d6e36a0d6be35b365842c4160d0ee3aaa5895542cfc9ed0525c` |
| m048 `act/cmn/rdd/base/0000` | `cbnm_gb_01f_lp0` | 2 | 21048 | 17655 | 30.0, 40.0 | `e18cc06e2c0764f223bc011891d78dd3f9ab298af439a2ca29b274e062888bdf` |
| c001 `act/cmn/rid/base/0000` | `cbnm_gb_02f_lp0` | 22 | 75220 | 5629 | 30.0, 26.0 | `5d63a77ea03a5aff73b9752ccac25d89b6024ef3a33548076375ea6a77fcbf2f` |
| m048 `act/cmn/rdd/base/0000` | `cbnm_gb_02f_lp0` | 4 | 39232 | 13943 | 30.0, 26.0 | `b5a13c513d3294d1136894a413a5c4e411dcccb43f46bce970e47fc8ea5ef1ed` |

The installed rider and carrier have the same selected walk/run names and
matching Header extents for each speed. The current bank lookup, travel speed,
wall-clock duration and synchronized rendered pose require independent evidence. Keep the [wire applied-level observations](locomotion-wire-move-states.md)
and displacement separate from these clip extents.

Reproduce from the identified PE with Ghidra CLI disassembly and section-backed
reads of the installer tables, `0x008BF9D0`, `0x008ABF70`, the two heading
handlers, `0x008AA6F0`, `0x00666090` and `0x008B5840`. Compare both requested
motion receivers and follow the successful primary branch. Hash both whole
banks, then use the [bank directory recipe](locomotion-bank-census.md#identity-and-method)
to select the four bounded members by row and full name suffix. Read their
Header section through the MTB tables rather than searching arbitrary floats.
A private in-memory mutation of the helper's `g` literal, the carrier getter
call target or the walk name must fail its corresponding assertion. Family
zero must leave `ch` unchanged, and family 1 must produce `gb` without changing
the selected loop suffix. A retail mounted walk/run requires a separate runtime
trace.

## Qualified mounted stop to idle

STATIC. Use C, S and H from [sustained mounted gait](#sustained-mounted-gait),
with mounted machine P at `S+0x1D0`. Requested level 0 reaches
`0x008B5C40` through `0x008BFA89`. This section qualifies a held forward
walk loop, `P+0x2C=0xC`, or run loop, `P+0x2C=0x15`, whose final motion
keys and effective current Cibm rows are the ones below. It does not qualify
start, reverse, mounting or dismounting transitions.

`0x007A4950` extracts an unsigned bound from bits 22..29 of current metadata
word `H+0x258`. A zero bound returns false before reading `H+0xE8`.
For a nonzero bound and finite scalar, it returns true only while
`H+0xE8 < bound` (`0x007A4951..0x007A4984`). Equality is false. The false
result at `0x008B5C88` selects `0x008B66F6`, whose tables
`0x008B7178/0x008B7184` route prior `0xC` to `0x008B6713` and prior
`0x15` to `0x008B6C37`. This arm uses neither a self/peer split nor the
heading arguments computed by the upstream mounted callback. The true
predicate takes a different branch and is outside this profile.

The untimed arm calls `0x007A4A10`, which uses `0x007D0B70` on
`C+0x2130`. Clear flag bit 1 at that component `+0x68` gives 0, and set
bit 1 gives 1 (`0x007A4A10..0x007A4A26`). It is not an alternating
counter. The arm copies current state to `P+0x30`, then stores the stop
state below at `P+0x2C`. The mounted name table and family helper produce
these compact keys before the separate name-override maps apply.

| Held state | Flag result | Stop state | Family-1 key | State store |
| --- | ---: | --- | --- | --- |
| `0xC` | 0 | `0xD` | `cbnm_gb_01fstpl` | `0x008B69DD` |
| `0xC` | 1 | `0xE` | `cbnm_gb_01fstpr` | `0x008B675B` |
| `0x15` | 0 | `0x16` | `cbnm_gb_02fstpl` | `0x008B6F01` |
| `0x15` | 1 | `0x17` | `cbnm_gb_02fstpr` | `0x008B6C7F` |

OBSERVED. The two [installed bank inputs](#installed-idle-and-root-correspondence)
contain these bounded metadata members. Whole-input offsets and physical RES
rows use the directory recipe above.

| Bank | RES name | Row | Offset | Length | SHA-256 |
| --- | --- | ---: | ---: | ---: | --- |
| c001 `act/cmn/rid/base/0000` | `cib\cibm\pc\c001\c001_gb_normal` | 32 | 123984 | 1246 | `5b7a8fd33b02473f054c2332dfbd4c902905d9bcffe27f6a69dff8e9b64f625e` |
| m048 `act/cmn/rdd/base/0000` | `cib\cibm\mon\m048\m048_gb_normal` | 9 | 53836 | 1246 | `fdeaf394c74695cbd978699877307975425608ca7d9344e1b106dc24cb9dc6c7` |
| c001 `act/cmn/rid/base/0000` | `cib\cibt\template\bt_small\cbnm_gb_id0` | 29 | 122212 | 84 | `51cdc73f7a30d604bc3c2a3a7fcc6aa91e05fac547be35f1ec5f106364b723ed` |
| m048 `act/cmn/rdd/base/0000` | `cib\cibt\template\bt_small\cbnm_gb_id0` | 6 | 53704 | 84 | `51cdc73f7a30d604bc3c2a3a7fcc6aa91e05fac547be35f1ec5f106364b723ed` |

Each Cibm has 27 rows under the [native Cibm loader and row layout](remote-actor-auto-move.md#cibm-metadata).
In both, rows 11 and 20 name the walk and run loops. Rows 12/13 name the
two walk stop keys and rows 23/24 the run stop keys. All six rows have
`cbnm_gb_id0` as their second name. Decoder `0x00851770` packs their
output word `V+0x24` as `0x80000000`, stored at current `H+0x258` by
`0x007B1D40`. In this effective map profile the held loop therefore has
bound 0. This arm does not depend on the producer or unit of `H+0xE8`.

Before installing the stop row, `0x007B1D40` copies the current 0x28-byte
metadata at `H+0x234` to previous metadata `H+0x25C`
(`0x007B1E0B..0x007B1EAB`). The stop arm reads that previous word's bit 30
through `0x007A4AA0`. Clear leaves its carried-phase field 0, and set would
copy bits 6..13 of the new current metadata through `0x007A4A90`
(`0x008B6A3E..0x008B6A6D` for walk result 0). The selected loop word has
bit 30 clear. All four stop states also clear the request's loop and shared
loop-phase flags because they are neither state 1 nor `0xC/0x15`.

The level-0 handler issues this stop request without waiting for a walk/run
completion callback. Playback request `0x007B9030` first probes an MCB key through
`0x00665F60` and retries a failed `cbnm` key as `cbbm`
(`0x007B90DE..0x007B913B`). Neither selected bank contains MCB or MTB
members for the four stop keys or their `cbbm` variants. Under that lookup
miss, the stop arm asks `0x007B1AA0` for the effective Cibm row's second
name. It requests the returned `cbnm_gb_id0` on source `C+0x438` before
requesting it on a nonnull reciprocal carrier `+0x438`.

For walk result 0, the primary stop, fallback lookup, source idle retry and
carrier idle retry calls are `0x008B6B08`, `0x008B6B27`, `0x008B6B60` and
`0x008B6B9E`. For run result 0 they are `0x008B702C`, `0x008B704B`,
`0x008B7084` and `0x008B70C2`. The two result-1 arms follow the same order
at `0x008B6886/0x008B68A5/0x008B68DE/0x008B691C` and
`0x008B6DAA/0x008B6DC9/0x008B6E02/0x008B6E40`. The idle retry passes
curve 1, default blend count 0, the selected stop state, carried phase 0
and scalar 1.0. Source success gates the carrier retry. Carrier success
is not checked before continuing.

The rider idle MCB is physical row 21 at offset 73588, length 1632,
SHA-256 `2f2ccb26ac3e501d69109e88384aeb5c59fb172dc967041a53f137565be89755`.
The carrier idle MCB is row 1 at offset 20520, length 528,
SHA-256 `ccafd6f77637060445719df5d15aa1be46905266ba32a832d840c445e0e271fc`.
Their `cbnm_gb_id0` MTB members are independently identified in the
[installed idle section](#installed-idle-and-root-correspondence).

The packed count is not the final selected blend. With these incoming-idle
CIBT members, a retained previous motion name of `cbnm_gb_01f_lp0` selects
count 15, curve 2 and flag 1, while `cbnm_gb_02f_lp0` selects count 20,
curve 2 and flag 1. These are CIBT rows 1 and 2 in both members. The
[existing CIBT and running-blend consumer](locomotion-selection.md#cibt-override)
applies those records, including retention of the outgoing motion. A running
blend can replace the curve. These counts do not establish seconds.

A delivered primary completion for any of the four stop states reaches
`0x008AC073..0x008AC07F` in `0x008ABF70`, requesting state 1 through
`0x008B5840` with force 1, default blend count 10 and phase 0. State 1
selects the idle loop and the existing paired-request path. If the stop
request and metadata retry both fail, the stop arm can invoke its nonnull
completion delegate immediately with phase 0 rather than wait for a clip.
A completion delivery is distinct from the fallback idle request succeeding.

This qualifies the stop-key fallback and selected blend under the stated
effective metadata and lookup conditions. The installed directory establishes
the idle MCB/MTB members and the absent stop members in these banks. It does
not exclude a different retained provider node or name override winning a
lookup. Current registrations, actual callbacks, completed poses and a retail
stop frame remain separate observations.

Reproduce with the identified PE, Ghidra CLI 0.2.2, LLVM objdump 21.0.0 and
section-backed reads. Read the gate, foot flag, dispatch tables, four arm
stores and retry call sites. Disassemble the untimed arm directly from
`0x008B66F6` through `0x008B7156`, independently of a function body's known
ranges. Decode both bounded Cibm members with the published 0x2E-byte layout,
then the idle CIBT members with the [20-byte blend layout](../resource/motion-resource-request.md#cibt-blend-records).
Changing a stop fallback, loop bound or carry bit in a private in-memory
copy must break the selected profile. Changing the carrier retry call target
must break its native join. Check bound 0, a finite value below a positive
bound and exact equality separately. No retail execution is part of this
static recipe.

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
The joint meaning and local offset remain open.

The reciprocal getters check both sides. `0x00662880` returns `M` only
when it is nonnull and `M+0x2B98=R`. `0x0065E020` returns `R` only when
it is nonnull and `R+0x2B94=M`. A broken backlink returns null in either
direction. Replacement in `0x006667F0` first invokes the previous carrier's
virtual slot `+0xC4`, clears both links and submits that carrier to
`[R+0x118]` virtual slot `+0x08` (`0x00666832`-`0x0066686A`).
`0x00665FF0` performs the same detach, link clearing and owner call for
removal (`0x00665FF4`-`0x0066602E`). The timing of deallocation remains open.

To reproduce this association, disassemble `0x006667F0`, `0x006627E0`,
`0x00662880`, `0x0065E020` and `0x00665FF0` from the executable identified
above. Follow the nonnull creation branch and compare the two getter
predicates with the writes and removal order. The tracked primary
`CharaActor` table at `0x00FC0D34` places `0x00A60620` at slot 48
(`+0xC0`) and `0x00A603D0` at slot 49 (`+0xC4`), as indexed in
[`ffxivgame.vtable_slots.jsonl`](../../config/ffxivgame.vtable_slots.jsonl).
The constraint update at `0x00A5FF60` and the source's matrix accessor
`0x0065D480` are the next trace points.
Visible mounted pose selection, attachment evaluation order, carrier readiness
and a captured mounted frame remain open.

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
offsets, intervening record mutations, moving rider clips, later nonzero
local vectors and a mounted frame remain open.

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

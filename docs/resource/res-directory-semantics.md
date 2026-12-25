# SEDBRES directory semantics

This page records how the retail 1.23b client treats four parts of a
`SEDBRES` directory: the fourth directory dword, the child names, the parent
type tag, and the `elb` and `bped` child keys. It also records which traced
code reads the second byte of the SEDB flags word.

The [native consumer boundary](gtex-pwib-loader.md#native-consumer-boundary)
owns the field table, accessors, metadata blocks and endian conversion. The
[packed resource construction](bgchip-instance-resource-setup.md#packed-resource-child-construction)
owns the dispatcher and node factory call contract. The
[registration page](resource-factory-registration.md) owns the key map.

## Binary and method

Addresses are VAs in retail 1.23b `ffxivgame.exe`, PE32 x86, image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Python 3.10.22 with Capstone 5.0.7 decoded the cited functions from the file
in x86-32 mode. The zword MCP reader returned the same instructions for the
windows it was asked for at `0x00E0C8D0`, `0x00A3E068` and `0x00A450E4`.
Class names come from the MSVC RTTI records reached through each cited vtable.
All results are static. No client ran.

`S` is the container start, `N` the entry count, `D = S + 0x40 + 16*N` the
payload base, and `V` the count without metadata blocks.

## Fourth directory dword

Observation. The reader never uses entry `+0x0C`.

- The endian converter `0x00E0CE20` swaps entry dwords `+0x00`, `+0x04` and
  `+0x08` at `0x00E0CFB0`, `0x00E0CFC6` and `0x00E0CFDE`. It then advances by
  16 bytes at `0x00E0CFFC`. A file with a nonzero endian byte would keep its
  fourth dword unswapped.
- The initializer `0x00E0D120` and the view constructor `0x00E0D4C0` read no
  entry dword at `+0x0C`.
- The `ResourceData` vtable `0x0113BA20` has eleven slots, `+0x00` through
  `+0x28`. Their targets are `0x00E0D6C0`, `0x00E0D6B0`, `0x00E0CAA0`,
  `0x00E0C9B0`, `0x00E0C9E0`, `0x00E0CA10`, `0x00E0CB40`, `0x00E0CCD0`,
  `0x00E0CD00`, `0x00E0C940` and `0x00E0CD50`. None reads the fourth dword and
  none returns an entry address.
- The dispatcher `0x00A3BF10` reaches entries only through those slots.

The alignment that `0x00E0D4C0` requests for a child view does not come from
this dword. The loop at `0x00E0D5D0..0x00E0D5E3` derives it from addresses, as
the native consumer boundary describes.

Inference. The dword is the base-2 logarithm of the payload alignment that the
file writer used. The basis is file data, not a client read. In both exemplars
below every payload offset is a multiple of `1 << kind`. That test is empty for
the metadata rows, where kind is 0. Between consecutive SEDB children, the gap
is exactly the smallest padding that reaches that multiple. The exemplars
contain the values 0, 2 and 4. They do not contain 1.

All 9,970 top-level `SEDBRES` files of a retail 1.23b install agree. Their
66,317 directory rows hold kind 0 in 19,938 rows, 1 in 5, 2 in 36,405 and 4 in
9,969. Every payload offset is a multiple of `1 << kind`, both relative to `D`
and from the start of the file.

## Child names

The initializer builds one pointer per name in table order. The walk at
`0x00E0D2E0..0x00E0D307` advances past each NUL byte. Entry dword `+0x00`
indexes that pointer array, so a name is not found by entry position.

Names are byte strings. The two lookups and the walk apply no length prefix,
hash, case folding or character conversion.

| Lookup | Range | Match | Result |
|---|---|---|---|
| `0x00E0C8D0` | All `N` entries, metadata blocks included | First equal name in entry order | Entry index, or -1 at `0x00E0C933` |
| `0x00E0CAA0` | The `V` exposed entries | Equal name whose zero-based occurrence equals the second argument, tested at `0x00E0CAFD` | `D + offset`, or zero at `0x00E0CB15` |

Both compare byte by byte up to and including the NUL, at
`0x00E0C900..0x00E0C91A` and `0x00E0CAD0..0x00E0CAEA`. The comparison is
exact and case-sensitive. Both compare the complete stored name. A prefix such
as `F00\` therefore belongs to the lookup key.

The node factory uses a different string. At `0x00A44530..0x00A44548` it
treats both `0x5C` and `0x2F` as separators and passes only the last component
to the factory callback.

The four direct calls to `0x00E0C8D0` pass only the two metadata names. The
calls are at `0x00E0C963`, `0x00E0CD1C`, `0x00E0D310` and `0x00E0D369`.
This is not a claim about indirect callers of `0x00E0CAA0`.

## Entries the dispatcher skips

`0x00A3BF10` creates no child for an entry when all three of these hold. The
length accessor returns zero at `0x00A3BFF1`. Both dwords of the first ID
qword are zero at `0x00A3C005`. Both dwords of the second ID qword are zero at
`0x00A3C015`. The branch at `0x00A3C017` then goes to the loop increment. A
zero-length entry with a nonzero ID still reaches the factory.

## Parent type tag

The header dword `+0x3C` holds the parent tag. The key for `bin` is
`0x0062696E`, stored as `nib` and a NUL. The key for `trb` is `0x00747262`,
stored as `brt` and a NUL.

Observation. The reader has no branch on this value. Reader slot `+0x28`,
`0x00E0CD50`, returns it unchanged. The dispatcher calls that slot at
`0x00A3BF2C` and passes the value only to the root creator, at `0x00A3BF72` or
`0x00A3BFB1`. The [root constructor](bgchip-instance-resource-setup.md#root-constructor-and-conditional-full-object-0x40)
stores it as the root node type. Both keys also register the same factory
vtable `0x00FB6E68`, at `0x00A3C5D7` and `0x00A3C64A`. In this path the two
parents parse identically and differ only in the stored root type.

Code outside the reader can still test the type. A byte search of `.text`
finds the `bin` key immediate at `0x006688E1` and `0x00668F2D` besides its
registration, and finds the `trb` key only at its registration `0x00A3C658`.
That search does not see computed keys. The two other `bin` sites do not
compare the key. Each stores it in a stack local, at `0x006688DD` and
`0x00668F29`, and passes the address of that local to a virtual call at slot
`+0x64`, at `0x0066895C` and `0x00668FA8`. The target of that call was not
resolved.

The separate function `0x00E0CD60` returns the tag straight from a buffer. It
returns zero for a null pointer or for a version below 4000, tested at
`0x00E0CD87`. It swaps version and tag only when header byte `+0x0C` equals 1,
at `0x00E0CD6D`. The main reader converts on any nonzero value. No direct
near call to `0x00E0CD60` was found.

## SEDB header byte +0x0D

Observation. None of the following functions reads header byte `+0x0D`. They
read the flags word only as the single byte `+0x0C`, or not at all.

| Resource | Functions decoded |
|---|---|
| RES | `0x00E0D120`, `0x00E0CE20`, `0x00E0D4C0`, `0x00E0CD60` |
| Generic SEDB dispatcher | `0x00A642F0` |
| `wrb` | `0x00C77270` |
| `txb` | `0x00C78E60` |
| `shd` | `0x00C902A0` |
| `PHB` | `0x00AC06E0` |
| `SKL ` | `0x00E0DD00`, converter `0x00E0D790` |
| `elb` | `0x00A46E30`, `0x00A46CA0` |
| `veff`, `vins`, `leaf`, `vmdl`, `vtex` clone | `0x00B93E60` |
| `SSCF` | `0x00B5EB70` |

The converters `0x00E0CE20` and `0x00E0D790` swap the words around the flags
and leave the flags word alone. This negative covers only the listed bodies.
It does not show that the whole client ignores the byte.

The [LYB relocation](bgchip-model-binding.md#lyb-relocation-and-attachment)
byte `+0x0D` read at `0x00C1F115` is relative to the payload at container
`+0x30`. It is a different byte.

Inference. Byte `+0x0D` records the same alignment exponent as the fourth
directory dword. In the 9,970 files above, all 46,374 `shd`, `wrb` and `SKL `
children carry a value equal to their directory row. This rests on file data
only. The equality is not universal, because the [RES census](https://github.com/XIVLegacy/xivl-tools/blob/133cc5d5bf274788a7d0cd1c86a370a9d4c618f5/docs/formats/sedb-res.md#complete-header-and-directory-census)
records nested RES rows with kind 1 while every RES header there has a high
byte of 2 or 4.

## Factories for elb and bped

| Key | Factory vtable and class | Raw slot `+0x04` | Context slot `+0x08` | View slot `+0x0C` | Size slot `+0x10` |
|---|---|---|---|---|---|
| `elb`, `0x00656C62` | `0x01099F8C`, `ElementIdResourceNodeFactory` | `0x00A44F60` | `0x0060D980` | `0x00A44E90` | `0x00A3CA80`, returns `0x58` |
| `bped`, `0x64657062` | `0x01099FAC`, `DependentResourceNode::Factory` | `0x00A453C0` | `0x0060D980` | `0x00A454C0` | `0x00A3CA90`, returns `0x48` |

The context slot is the [default context callback](bgchip-instance-resource-setup.md#default-context-callback).
It constructs a plain `ResourceNode` for both keys and reads no payload. The
raw and view slots construct the specific class.

### elb

The raw slot calls constructor `0x00A46A40` and the view slot calls
`0x00A46AC0`. Both install `ElementIdResourceNode` vtables `0x0109ABC4`,
`0x0109ABB4` and `0x0109ABA4` at `+0x00`, `+0x0C` and `+0x40`.

- The raw path `0x00A46900` requests a block with arguments
  payload length and 16, then copies the payload into it at `0x00A46934`. It sets
  byte `+0x44` to 1 at `0x00A46909`.
- The view path keeps the supplied view and clears byte `+0x44` at
  `0x00A46B0E`. The destructor `0x00A46960` releases the block only when that
  byte is nonzero, at `0x00A469AD`.
- Both reach `0x00A467F0`, which stores the block at `+0x48` and constructs
  an `ElementIdBinaryParser`, vtable `0x0109ACC8`, retained at `+0x50`.
- Callback `0x00A468D0` on the `+0x40` base obtains a payload pointer again
  and passes it to `0x00A46CA0`, which rewrites the parser's pointers.

The [ElementId record contract](../actor/nameplate-layout-and-attachment.md#eid_name-model-record-and-world-position)
owns the payload fields and their lookup.

### bped

The raw slot calls constructor `0x00A452B0` and the view slot calls
`0x00A45350`. Both install `DependentResourceNode` vtables `0x0109A83C` and
`0x0109A82C` at `+0x00` and `+0x0C`. The raw path copies the payload into a
new block at `0x00A45326`. Both paths keep the block or view at `+0x40`. Byte
`+0x44` is 1 for the copy at `0x00A45336` and 0 for the view at `0x00A453A7`.
Neither constructor parses the payload.

Two methods read it. `0x00A3DFC0` is slot `+0x24` of the base `ResourceNode`
vtable `0x00FB6EDC`. The local proxy class it uses, vtable `0x0109A208`,
has an RTTI name that identifies the method as
`ResourceNode::RequestReferenceResources`. `DependentResourceNode` overrides
that slot with `0x00A45230`.

The base method checks the payload of a dependent child for the eight bytes
`SEDBdepb` at `0x00A3E068..0x00A3E095`. The override applies no signature,
version or endian test. The payload `P` has this layout in the two readers:

| Offset | Width | Observed use |
|---|---:|---|
| `P+0x30` | 2 | Reference count `A`, read little-endian at `0x00A4524E` and `0x00A450E4` |
| `P+0x32` | 2 | Substitution count `B`, read little-endian at `0x00A3E4BB` |
| `P+0x38` | `0x28*A` | Reference records |
| `P+0x38+0x28*A` | `0x20*B` | Substitution records |

| Record | Offset | Width | Observed use |
|---|---:|---:|---|
| Reference | `+0x00` | 16 | First ID |
| Reference | `+0x10` | 4 | First type dword, always byte-swapped at `0x00A45137` |
| Reference | `+0x14` | 16 | Second ID |
| Reference | `+0x24` | 4 | Second type dword, always byte-swapped at `0x00A45185` |
| Substitution | `+0x00` | 16 | ID to match, compared at `0x00A3E4FE..0x00A3E53F` |
| Substitution | `+0x10` | 16 | Replacement ID, copied at `0x00A3E556..0x00A3E585` |

`ID` and `type` are interpretive names for these operands. The basis is the
separate first and second values and the 16-byte ID pair that the dispatcher
handles.

`0x00A45230` reads each reference record through `0x00A450D0` and calls the
supplied listener's slot `+0x04` with the first ID, first dword, second ID and
second dword, at `0x00A45277..0x00A45292`.

`0x00A3DFC0` walks the direct children of a node in two passes:

1. It calls slot `+0x24` on each `DependentResourceNode` child with the
   original listener. It stops at the first child whose payload starts with
   `SEDBdepb`.
2. It calls slot `+0x24` on each other `ResourceNode` child. If the first pass
   found such a payload, these children receive the proxy. Otherwise they
   receive the original listener.

Proxy method `0x00A3E140` passes the first and second IDs through
`0x00A3E490` with that payload. It forwards the results and both unchanged
dwords to the original listener. `0x00A3E490` copies the input ID, then
replaces it with the first matching substitution.

Inference. A `bped` child lists resource references and can redirect the IDs
that its sibling nodes request.
[When the layout requests a texture](scene-resource-nodes-and-budgets.md#when-the-layout-requests-a-texture)
records the listener that starts the load of a `txb` reference. The only other
direct calls to `0x00A3E490` are at `0x00C52A60` and `0x00C52A72`. Their payload
pointer is the `bped` payload address that `0x00C52560` stores at finder `+0x10`
(`0x00C526A9..0x00C526B5`).

## Exemplar check

Two installed files were parsed with the reader rules.

| Property | `data/89/94/05/54.DAT` | `data/89/95/01/CC.DAT` |
|---|---|---|
| Bytes | 113706 | 433146 |
| SHA-256 | `be885984f96538e217deb91e7c430def30c264a8b5831f42e16a98ee54ab3adf` | `ffb9df0e702a9eaf7c3e844cda2709b138954fd347a26d6489ffa2db49a51af0` |
| Version, endian byte, marker | 4000, 0, 0 | 4000, 0, 0 |
| Parent tag | `brt` and NUL | `brt` and NUL |
| `N`, name count, `V` | 7, 7, 5 | 18, 18, 16 |
| Name index equals entry position | All rows | All rows |
| Name walk ends at end of file | Yes | Yes |
| Names unique and printable ASCII | Yes | Yes |
| Exposed children | 3 `shd`, 1 `wrb`, 1 `SKL ` | 14 `shd`, 1 `wrb`, 1 `SKL ` |
| Kind of `shd` and `wrb`, `SKL `, metadata | 2, 4, 0 | 2, 4, 0 |
| Header byte `+0x0D` equals row kind | 5 of 5 | 16 of 16 |
| Offset is a multiple of `1 << kind` | 7 of 7 | 18 of 18 |
| Minimal padding between SEDB children | 4 of 4 | 15 of 15 |
| `RESOURCE_ID` table | All zero | All zero |

Both files agree with the reader rules above. In both, `RESOURCE_TYPE` and
`RESOURCE_ID` are the last two entries. The visible-count arithmetic needs
that order, because it hides the final rows by count and not by name.

The exemplars contain no `elb` or `bped` child, no `bin` parent, no nonzero
endian byte and no kind 1. They do not test those parts of this page.

## Limits

- The meaning of kind and byte `+0x0D` is an inference from file data. No client
  read supports it. Nested containers were not opened for the install count.
- No `SEDBdepb` payload was inspected. Its layout comes from code only, and
  `P+0x34..+0x37` has no observed reader here.
- Handlers of other child types were not searched for directory access.
- Factory selection and callback targets assume intact registration and
  vtable pointers. Live dispatch was not observed.

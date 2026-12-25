# Skeleton record fields and Cib block readers

This page records the parts of the 176-byte SKL record that the other skeleton
pages leave open, the way the client merges a primary skeleton with embedded
ones, and the readers of the `cibe`, `cibf` and `cibh` blocks. It also gives one
table for the `cibg`, `cibm`, `cibp`, `cibs` and `cibt` blocks, whose details
live on other pages.

## Identity and method

The executable is retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32 image
base `0x00400000`. All addresses are VAs. Capstone in 32-bit x86 mode decoded
the original PE bytes at each address below. `zword` read the class names from
the RTTI data. Results are static. No client was run.

STATIC marks a reading of instructions or image data. MEASURED marks a read of
installed files under `client/chara`. INFERRED marks an interpretation.

The [record framing](skeleton-bone-framing.md),
[constructor pose](skeleton-constructor-pose.md),
[parent encoding](skeleton-embedded-container-parents.md) and
[joint name lookup](skeleton-joint-access.md) pages own the string pool, the
transform equations, the parent rules and the hash table.

## Record fields

STATIC. The hierarchy container's vtable is `0x0113BD64`. Its getters read the
current record through container `+0x48`. The converter `0x00E0D790` reverses
the bytes of each four-byte field when header byte `+0x0C` is 1. It moves the
float fields through SSE registers and the others through general registers.
The skeleton constructor is `0x00A40AF0`, and a joint is its `0x1C`-byte runtime
entry.

| Record | Type | Getter slot | Use in the constructor |
|---|---|---|---|
| `+0x00` | string index | `+0x14` | Primary name |
| `+0x04` | string index | `+0x18` | [Node type name](#node-type-name) |
| `+0x08` | string index | `+0x1C` | Second name, copied to the string buffer and referenced at joint `+0x08` (`0x00A40E81..0x00A40ED5`) |
| `+0x0C` | dword | `+0x20` | Low 17 bits go to joint `+0x14` bits 15 to 31 (`0x00A40E10..0x00A40E27`) |
| `+0x10` | 3 floats | `+0x24`, `+0x28`, `+0x2C` | Rest translation |
| `+0x1C` | 4 floats | `+0x40`, or `+0x34`, `+0x38`, `+0x3C` | Rest rotation, two [encodings](#rotation-encodings) |
| `+0x2C` | 3 floats | `+0x44`, `+0x48`, `+0x4C` | Rest scale |
| `+0x38` | dword | `+0x54` | Parent |
| `+0x3C`, `+0x40`, `+0x44` | dwords | `+0x58`, `+0x5C`, `+0x10` | First child, next sibling, own index. Not called |
| `+0x48` | flags | `+0x60`, `+0x70`, `+0x64`, `+0x68` | [Flag bits](#flag-bits) |
| `+0x4C` | dword | `+0x74` | Low 10 bits go to joint `+0x14` bits 0 to 9 (`0x00A40E2A..0x00A40E42`) |
| `+0x50` | dword | `+0x78` | Compared with 1 by the getter (`0x00E11D80`). Not called |
| `+0x54` | float | `+0x80` | Not called (`0x00E11DA0`) |
| `+0x58` | 16 floats | `+0x7C` | Pointer getter (`0x00E11D90`). Not called |
| `+0x98` | 6 floats | `+0x84` | Pointer getter (`0x00E11DB0`). Not called |

The counts 16 and 6 come from the converter loops at `0x00E0DBF1` and
`0x00E0DBA4`. "Not called" covers the constructor body
`0x00A40AF0..0x00A4142B`, which contains no call through that slot.

### Matrix block

STATIC. The constructor does not take an inverse matrix from the record. It
passes each joint's first output matrix to `0x006522D0` at `0x00A41312` and
stores the returned matrix at pose `+0x40` (`0x00A41317..0x00A4134D`). The
[affine inverse finding](skeleton-constructor-affine-inverse.md) owns that
calculation.

MEASURED. All 16 floats at record `+0x58` are zero in every one of the 16429
records of the [file check](#installed-skeleton-check). The dword at `+0x50`
and the floats at `+0x54` and `+0x98..+0xAC` are also zero in all of them. So
the installed records hold no inverse matrix to compare with the rest pose.

INFERRED. The size of the block fits a serialized matrix. Its intended meaning
is not established, because no consumer was found and no installed value is
nonzero.

### Node type name

STATIC. `0x00A40CC0..0x00A40DC6` compares the string at record `+0x04` with
five literals, including the terminating NUL. It writes a code to joint `+0x14`
bits 10 to 14.

| String | Literal | Code |
|---|---|---:|
| `NullNode` | `0x0109A388` | 0 |
| `JointRootNode` | `0x0109A3A8` | 1 |
| `JointEffectorNode` | `0x0109A394` | 2 |
| `MODEL` | `0x0109A380` | 3 |
| `LightNode` | `0x0109A374` | 4 |
| any other | none | 5 |

`JointNode`, the most common installed string, therefore takes code 5. The
readers of this code were not found.

### Flag bits

| Bit | Getter | Observed use |
|---:|---|---|
| 0 | `+0x60`, `0x00E11D20` | Clear in record 0 marks the [primary container](#primary-and-embedded-skeletons) |
| 1 | `+0x70`, `0x00E11D60` | Set selects the quaternion encoding at `0x00A40F53..0x00A40F62` |
| 3 | `+0x64`, `0x00E11D30` | Not called in the constructor |
| 4 | `+0x68`, `0x00E11D40` | Set in any record sets skeleton `+0x52` bit 1 (`0x00A40DCD..0x00A40DDE`) |

### Rotation encodings

STATIC. With flag bit 1 set, the constructor copies the four floats as a
quaternion in `x, y, z, w` order. With the bit clear, it reads only three
floats, multiplies each by the binary64 0.5 at `0x00F59898` and takes the sine
(`0x009D63B0`) and cosine (`0x009D6280`) of each half angle
(`0x00A40F9E..0x00A41152`). The angles are in radians. With `s` and `c` for the
half-angle sine and cosine of the floats at `+0x1C` (X), `+0x20` (Y) and
`+0x24` (Z), the result is:

```text
x = sX*cY*cZ - cX*sY*sZ
y = cX*sY*cZ + sX*cY*sZ
z = cX*cY*sZ - sX*sY*cZ
w = cX*cY*cZ + sX*sY*sZ
```

This equals the Hamilton product `qZ * qY * qX`. The float at `+0x28` is not
read on this path. MEASURED. Bit 1 is set in all 16429 records checked, so no
checked file uses it.

## Names

STATIC. Names are byte strings ended by NUL. No character conversion occurs on
the paths here. The container search `0x00E0E3D0`, reached from vtable slot
`+0x08` (`0x00E0E830`), walks the records from the first. It compares the wanted
string with each primary name (`0x00E0E42C..0x00E0E4BB`), and the slot makes
the found record current. The merged skeleton uses the separate
[hash table](skeleton-joint-access.md), whose lookup returns the joint's global
ordinal.

MEASURED. Every primary name checked uses only bytes from `0x20` to `0x7F`, and
the primary names within each block are unique.

## Primary and embedded skeletons

STATIC. The object that holds the list is the resource finder built by
`0x00C524A0` or `0x00C523E0`. Finder `+0x54` and `+0x58` are the begin and end of
a vector of SkeletonResourceNode pointers. The
[floor model page](floor-model-visibility.md) traces the class test that fills
it. `0x00C524A0` calls the collector `0x00C52260` once per model root, in the
order of the caller's array (`0x00C52532..0x00C52543`). Each call walks the
resource tree under that root through `0x00A44BF0`. That walk visits a node,
then its first child at `+0x18` and that child's subtree, then its sibling at
`+0x1C` (`0x00A44C36..0x00A44C7C`). The list thus holds the skeleton nodes of all
the supplied model files, grouped by file.

STATIC. The merge function `0x00C502B0` then does the following:

1. A node whose container has no records is replaced by a null pointer in the
   list (`0x00C50375..0x00C50396`).
2. The one node whose first record has flag bit 0 clear becomes the primary
   (`0x00C503AF..0x00C503D1`). None, or more than one, ends the function with a
   null drawable. The debug text at `0x010F53F4` or `0x010F5330` is sent to
   the output call at `0x00C504F6` or `0x00C50450`.
3. The primary container is pushed first (`0x00C5056C..0x00C50581`).
4. Every other nonnull node is pushed in list order, unless an earlier one of
   these nodes had the same name (`0x00C505C0..0x00C50710`). The map
   lookup is `0x009FEFD0` and the insert is `0x00C52E30`. The key is the string
   from node vtable slot `+0x04`, target `0x00A3DA40`. The primary's own name
   is not inserted.
5. The vector goes to the skeleton constructor through `0x00E121A0`
   (`0x00C509E2..0x00C50A12`).

The duplicate test compares resource names, not joint names.

STATIC. The two callers `0x00C50EB0` and `0x00C50FE0` count the entries of the
finder vector at `+0x40..+0x44`. No entry gives a null drawable. One entry takes
the single-model path `0x00C4F8E0`, and more take the merge
(`0x00C50EFB..0x00C50F43`, `0x00C51033..0x00C5107B`). The third caller
`0x00C510F0` always merges.

STATIC. The single-model path `0x00C4F8E0` does not merge. Its selector
`0x00C4EC80` returns the only list entry when the list holds one. With several
entries it returns the first whose node name equals the supplied name, or null
(`0x00C4ECF7..0x00C4EE52`).

MEASURED. A search of 10402 files found no file with more than one
`SEDBSKL ` tag. It covered `client/chara` without the `act`, texture and sound
directories. A primary and an embedded skeleton therefore meet only across
files, for example a body `skl/0001` with a face `fac_mdl/0001`.

## Cib blocks

STATIC. A Cib block is a typed entry of the resource directory. Its type dword
is the four-letter tag, for example `0x63696265` for `cibe`. In each block the
first four bytes are a header, and bit 7 of byte 3 is a prepared mark that the
wrapper sets at load. Most wrappers check the payload length first, as
the dword at resource node `+0x34` masked with `0x7FFFFFFF`. The classes are
`Application::Scene::Actor::Chara::Cib::Cib?`, with a single virtual slot each.

| Tag | Vtable | Length rule | Records | Reading step |
|---|---|---|---|---|
| `cibe` | `0x010409FC` | at least `0x10` | [below](#cibe) | Stage 2 of the visual loader, `0x006B9490` |
| `cibf` | `0x01040A04` | none, `0xA0` read | [below](#cibf) | Stage 3 of the visual loader, `0x006BB080` |
| `cibg` | `0x01040A0C` | `(size - 4)` even | Two-byte pairs of slot and speed | [Gait speed loader](../actor/remote-actor-auto-move.md#authored-gait-speeds) `0x007B4A60` |
| `cibh` | `0x01040A14` | none, `0x14` read | [below](#cibh) | Stage 3 of the visual loader, `0x006BB080` |
| `cibm` | `0x01040A1C` | `(size - 4)` divides by `0x2E` | [`0x2E`-byte motion rows](../actor/locomotion-timing-and-turn-rate.md#cibm-row) | [Motion row loader](../actor/remote-actor-auto-move.md#cibm-metadata) `0x007B8460` |
| `cibp` | `0x01040A24` | at least `0x12A4` | 256 three-byte tags, then 1000 dwords | [Weapon tag arrays](../actor/weapon-slot-attach-and-sheathe.md#class-tag-arrays) `0x006B5770` |
| `cibs` | `0x01040A2C` | exactly `0x10` | Six 16-bit box values | [Selection box](../net/target-cycle-and-pick.md#cibs-resource-ownership-and-c001-member) `0x0065B440` |
| `cibt` | `0x01040A34` | `(size - 4)` divides by 20 | [20-byte blend records](motion-resource-request.md#cibt-blend-records) | Motion request, tag pushed at `0x007B91AC` and `0x007B9B2A`. Wrapper built at `0x007B7949` and `0x007B8888` |

The rules were read at `0x008522E1..0x008522F9` (`cibe`),
`0x00852338..0x00852358` (`cibg`), `0x008516FD..0x0085175C` (`cibm`),
`0x008523C1..0x008523DC` (`cibp`), `0x00851B9B..0x00851C2F` (`cibs`) and
`0x00851D1B..0x00851D70` (`cibt`). The `cibf` and `cibh` copies at `0x00851510`
and `0x00851690` test neither a length nor the prepared mark.

The stage numbers are those of the
[mode stages](../actor/appearance-color-rows.md#live-path-of-mode-3-0x006be3d0).

### Cibe

STATIC. The block is 16 bytes. `0x006B9490` looks for it in the model roots of
load records 2 to 5, whose numbers are at `0x00FD3FB4`
(`0x006B94C9..0x006B9533`).

| Offset | Type | Reader | Use |
|---|---|---|---|
| `+0x04` | 4 bytes | `0x008513E0` | Copied with an added NUL to helper `+0x361 + 5 * i` for the `i`th of the four records |
| `+0x08` | u16 | `0x00851410` | Divided by 1000. No direct caller found |
| `+0x0A` | u16 | `0x00851450` | Divided by 1000. No direct caller found |
| `+0x0C` | u16 | `0x00851490` | Divided by 1000. No direct caller found |

The divisor is the binary64 at `0x00F91C48`. The four characters are the bank
name in the [idle bank page](../actor/idle-bank-selection.md).

MEASURED. All 6587 `cibe` entries in the same search are 16 bytes. The name
is `null` in 6129 of them. The others start with `f`, `h` or `m` and three
digits. In the player gear files such names occur only in `met_mdl` files. The
u16 values are nonzero only in some `top_mdl` and `pch_mdl` files, for example
20, 20 and 20.

### Cibf

STATIC. `0x006BB080` skips all the `cibf` and `cibh` work when the category at
helper `+0x54` is not 0, when actor virtual `+0x11C` returns null, when bit 0 of
helper `+0x40` is set, or when the actor has no `cibb` block
(`0x006BB137..0x006BB1A5`). Otherwise it asks the CharaActor for tag
`0x63696266` through virtual `+0x188` (`0x006BB22F..0x006BB246`). It
copies the block to visual helper `+0xD4` through `0x00851510`. The helper's
constructor first fills all 38 entries with `xxx` (`0x006B765B`, `0x008514D0`).

The block holds 38 entries of four bytes from `+0x04`, then four bytes at
`+0x9C`. The copy takes three characters of an entry and adds a NUL. The first
character is a shape letter. The other two are a decimal number, read by
`0x009D6FDD`, and that number divided by 10 is the weight. The divisor is the
binary64 at `0x00F67848`.

Seven routines each serve one group of entries. The entry index is a lane of
the face word at helper `+0x68`. `0x006BB080` splits the word through
`0x00630660` and passes the lanes at `0x006BD9E3..0x006BDA5C`.

| Block offset | Entries | Shape prefix | Face word bits | Routine |
|---|---:|---|---|---|
| `+0x04` | 8 | `shp_brw_` | 28:27 | `0x006B9B50` |
| `+0x24` | 2 | `shp_irs_` | 26 | `0x006B9C50` |
| `+0x2C` | 8 | `shp_eye_` | 25:23 | `0x006B9D50` |
| `+0x4C` | 8 | `shp_nse_` | 22:20 | `0x006B9E50` |
| `+0x6C` | 4 | `shp_chk_` | 19:18 | `0x006B9F50` |
| `+0x7C` | 4 | `shp_mth_` | 17:16 | `0x006BA050` |
| `+0x8C` | 4 | `shp_etc_` | 15:14 | `0x006BA150` |

The first group masks its index with 7, but the lane helper has already cut the
word to bits 28:14. Only its first four entries can be selected on this path.
The [face word reader](../actor/face-word-lane-accessors.md) uses bits 29:27 for
its matching lane.

All seven call `0x006B96C0`. It sets the weight of every model shape whose name
contains the prefix to 0 (`0x006B97C0..0x006B9848`). If the letter is `a`, `b`,
`c`, `d` or `e`, it appends the letter to the prefix and sets the shapes
whose names contain the result to the entry's weight
(`0x006B9874..0x006B9A0B`). Any other letter leaves the group at 0. The weight
setter is `0x00C3B630`.

Two of the last four bytes add shape names that get weight 1:

| Byte | Value and name | Test |
|---|---|---|
| `+0x9C` | 1 `opi`, 2 `opo` | `0x006BB265..0x006BB2CD` |
| `+0x9D` | 1 `huf`, 2 `elm`, 3 `elf` | `0x006BB2ED..0x006BB399` |

The routine later joins each such name to `shp_`, sets every shape of the model
to 0 and sets the shapes that start with a listed name to 1
(`0x006BD700..0x006BD881`). The bytes at `+0x9E` and `+0x9F` are copied, but no
reader was found.

MEASURED. All 86 `cibf` entries found are 160 bytes and lie in player
`fac_mdl` files. The letters are `a` to `e`, `x` and `o`. `x` and `o`
entries carry no digits. Bytes `+0x9E` and `+0x9F` are always 0.

### Cibh

STATIC. The same routine asks for tag `0x63696268` at `0x006BCFA2..0x006BCFBE`
and copies 20 bytes with `0x00851690`. This part runs only when the `EquipParam`
table is present (`0x006BB3E1`) and the actor's `cibb` byte `+0x15` is nonzero
(`0x006BB1C5`, `0x006BB3E9`, reader `0x00850E10`).

The mode is byte `+0xC7` of the unpacked `EquipParam` row for the `met` slot
(`0x006BCFEC..0x006BD133`). The row number is the model number of that
gear word. The number of the `top` slot replaces it when byte `+0x28`
of the `top` row is 0 (`0x006BB4DF..0x006BB4E5`).

| Block byte | Condition | Effect |
|---|---|---|
| `+0x04` | nonzero, mode 1 | Adds shapes `hia` and `hib` |
| `+0x05` | nonzero, mode 1 | Adds shape `met` |
| `+0x06` | nonzero, mode 2 | Adds shape `met` |
| `+0x07` | nonzero, any mode | Adds shape `eri` |
| `+0x08`, `+0x09`, `+0x0A` | zero, any mode | Hides the model instances whose names start with `o_inr`, `o_eal` or `o_ear` |

The shape names go to the same `shp_` list as above. The hide names come from
the pointer table at `0x012BF368` (`0x006BD182..0x006BD1E0`). For each instance
that matches, the routine clears bit 0 of the instance byte `+0xA8` through
`0x0062E370` (`0x006BD2D0..0x006BD41F`). The nine bytes from `+0x0B` are copied,
but no reader was found.

INFERRED. The block tells the client which hair shapes and head parts one hair
model supports under headgear.

MEASURED. All 71 `cibh` entries found are 20 bytes and lie in player `hir_mdl`
files. Bytes `+0x0B..+0x13` are always 0.

## Installed skeleton check

MEASURED. The check covers every SKL block in the 10402 files searched above.
There are 9959 blocks, one per file. Of these, 816 hold records: 336 in `skl`
directories, 190 in `kao` models and 290 in `equ` models. They hold 13746, 2154
and 529 records, 16429 in all. Each record was read with the
[native record equation](skeleton-bone-framing.md#native-framing-observations).

| Check | Result |
|---|---|
| Header scalar and conversion byte | 7000 and 0 in all 9959 blocks |
| Own index at `+0x44` | Equals the record ordinal in every record |
| Local parents | Always smaller than the record's own ordinal |
| Absolute parents | Only in `kao` and `equ` blocks. The largest index is 75 |
| Missing parent (`0xFFFFFFFF`) | One per `skl` block, except two in `mon/m039/skl/0001`. None in `kao` or `equ` blocks |
| Rotation length | Within `1.3e-7` of 1 in every record |
| Scale | 1, 1, 1 except in 28 records of `bgobj/b924/skl/0001` and 2 of `mon/m704/skl/0001` |
| Flags at `+0x48` | `0x12` or `0x02` in `skl` blocks, `0x13` or `0x03` in the others |
| Dword at `+0x0C` | `0xFFFFFFFF` in all but one record, which is in `mon/m039/skl/0001` |
| Second name at `+0x08` | Empty in `skl` blocks. `fac`, `hir`, `met`, `dwn`, `glv` or `top` in the others |
| Dword at `+0x4C` | 0 to 13, 15 and 16 |
| Matrix at `+0x58` | All zero in every record |

MEASURED. The dword at `+0x4C` follows body regions. In `pc/c001/skl/0001` it is 4 for the
left arm names such as `j_ude_a_l`, 5 for the right arm names, 6 for
`j_sebo_a` to `j_sebo_c`, 3 for `j_kubi` and 7 for the hip and leg names.

STATIC. When the assembly routine `0x00E0E1B0` links a child to its parent, a
child value of 0 is replaced by the parent's value. This occurs for a first
child (`0x00E0E194..0x00E0E19D`) and for a later sibling
(`0x00E0E137..0x00E0E145`). Whether the packed files checked here reach that
routine was not traced.

INFERRED. The dword at `+0x4C` is a body part group. The consumer of the joint's ten-bit copy
(getter `0x00A41F00`) was not found.

| Input under `client/chara` | Bytes | SHA-256 |
|---|---:|---|
| `pc/c001/skl/0001` | 54672 | `d90a756fc1cba6f03bb8dc102b367feb905b5e57a00d209ff4fccddaa17cd031` |
| `pc/c001/kao/f001/fac_mdl/0001` | 150256 | `b194af2eaf833ae7ca52b9f555a99865a1212c2906b56f500866b7c73bc87312` |
| `pc/c001/kao/h001/hir_mdl/0001` | 65648 | `54cda1d77ccf2872d99cfff818ac010b5756415abd23fe718a23b7e7b88123e6` |

The second file holds a `cibe` entry at `0x24950` and a `cibf` entry at
`0x24960`. The third holds a `cibe` entry at `0xFF60` and a `cibh` entry at
`0xFF70`.

## Limits

- No consumer of record `+0x50..+0xAF` was found. The search covered the
  constructor and the direct callers of the container builder `0x00A45C20`. A
  call through a vtable elsewhere is not excluded.
- The meaning of flag bit 3, of record `+0x0C` and of the node type code is not
  established.
- The three `cibe` numbers have no direct caller. An inlined or indirect use is
  not excluded.
- Which retained model root answers the `cibf` and `cibh` queries when several
  hold the type is not settled. The query uses the type alone.
- The [installed model check](../actor/equipment-part-hiding.md#names-in-installed-models)
  covers `c001` to `c009` only. The shapes `hia`, `huf`, `elm` and `elf` and the
  model instance `o_inr` occur in none of its files.
- The file check read `cibe`, `cibf` and `cibh` payloads only. It did not test
  the layouts of the other blocks.

## Reproduction

Verify the executable hash. Disassemble `0x00A40AF0..0x00A4142B`,
`0x00E0D790..0x00E0DC48`, `0x00C502B0..0x00C50A20`, `0x00C524A0..0x00C5255A`,
`0x00851390..0x008516C3`, `0x006B9490..0x006B9533`, `0x006B96C0..0x006BA250` and
`0x006BB080..0x006BDAAE`. Read the getter targets from the vtable at
`0x0113BD64`. For the files, find each `SEDBSKL ` tag, apply the record
equation, and test the fields in the table above. For the Cib blocks, read the
type dwords of the top [resource directory](res-directory-semantics.md).

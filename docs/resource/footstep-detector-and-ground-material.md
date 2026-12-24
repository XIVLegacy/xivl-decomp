# Footstep detector and ground material

The [footstep pair](sound-effect-triggers.md#footsteps) `0x004B7790` plays one
sound from `data/08/07` and one from `data/1A/46`. This page records the
CharaActor member that calls it, the foot contact detector, the source of
each of its nine arguments, and the ground material word that selects the
first argument group.

## Inputs and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs at image base `0x00400000`. Ghidra CLI disassembly and
cross references supplied the instructions. Reads of the file-backed PE
sections supplied strings, pointer cells and float constants. The ground
material census reads every `SEDBPHB` file of the same install's `data/`
tree. No target process ran.

C is a CharaActor, H its movement helper at `C+0xBF0` and V its CharaVisual
at `C+0x2B5C`, as on the
[locomotion selection](../actor/locomotion-selection.md) page.

## Footstep member

STATIC. The member F sits at `C+0x2130`. Actor setup `0x00664890` calls its
resolver `0x007D0560` with ECX `C+0x2130` (`0x00664A6D..0x00664A73`). The
actor update `0x006679C0` (CharaActor slot 142) loads `C+0x2130` into EDI
(`0x006681F0`), passes the H getter `0x007A4A60` result to `0x007D0750`
(`0x00668201`) and calls the member update `0x007D0FF0` (`0x0066820F`).
The CharaSoundController update `0x008501A0` runs just before, with ECX
`C+0x21D4` (`0x006681DF..0x006681E5`).

Fields read by the routines below: nine element indices at F`+0x00..+0x20`
(negative when unresolved), nine signed side bytes at F`+0x24`, nine f32
timers at F`+0x30..+0x50`, the last foot at F`+0x54`, the H scalar at F`+0x70`,
the actor at F`+0x74` and the sound module at F`+0x78`.

The pointer cell `0x012C5DF8` begins nine name pointers: `EID_SE_FOOT_R`,
`EID_SE_FOOT_L`, `EID_SE_FOOT_R2`, `EID_SE_FOOT_L2`, `EID_SE_FOOT_R3`,
`EID_SE_FOOT_L3`, `EID_SE_FOOT_R4`, `EID_SE_FOOT_L4` and
`EID_SE_FOOT_BODY_DYN`. The cell `0x012C5DF0` begins two more,
`EID_MOT_FOOT_R` and `EID_MOT_FOOT_L`.

Direct callers:

| Callee | Callers |
| --- | --- |
| `0x007D0FF0` member update | `0x0066820F` |
| `0x007D0AB0` detector | `0x007D1150` in `0x007D0FF0` |
| `0x007D0D70` play | `0x007D11B5` in `0x007D0FF0`, `0x007D126E` in `0x007D11E0` |
| `0x007D11E0` explicit trigger | `0x0065F00E` in `0x0065EFE0` |
| `0x0065EFE0` | `0x0081C6C8` in `0x0081C650` |

`0x0081C650` is slot 1 of the `RaptureFootstepTriggerClip` table, cell
`0x0100EC50` ([slot catalog](../../config/ffxivgame.vtable_slots.jsonl)).
`0x007D0D70` is the only direct caller of `0x004B7790` (`0x007D0EA3`).

In `0x007D0FF0`, a detected foot plays through `0x007D0D70` with the kind from
`0x0065C190`, which forwards V to `0x006B6FA0`, unless that kind is 0 or `0x12`
or `0x0065C1F0`, the low three bits of V`+0x48`, is nonzero
(`0x007D1190..0x007D11B5`). Those cases take another path that was not read.

## System Dust Effects gate

The installed [System control](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/config-system-widget-contract.md#initialization-and-update)
requests control-work group 1/index 61 for `ToggleButton_FootSmoke`.
Conditional on the later control-work getter returning 61, the
[Desktop work map](../script/desktop-user-config-reads.md#work-index-map)
selects Lua GameConfig group 5/key 2, native group 4/key 1,
`chara_foot_effect`. The
[store contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md#group-4-lua-group-5)
owns its registration and normal/low-spec defaults. Control-work group 1 is
separate from either configuration group coordinate.

STATIC. Matching-store listener `0x004DB800` admits native group 4 or -1
with a nonnull receiver+0x28, as in the
[Shadow publication path](projection-shadow-map.md#system-shadow-configuration).
It reads `(4,1,0)` at `0x004DB9F9` and passes the result at
`0x004DBA01` to `0x00560F00`. That wrapper publishes source 17 and four
bytes through `0x004D7980`. The element path adds 21, giving internal
command 38 and GameManagerActor record 17. Switch-table cell
`0x0061408C` selects `0x00613F20`, whose store at `0x00613F22`
replaces dword `0x012C5DDC`. This listener branch is not key-1-only and
has no local equal-value suppression.

STATIC. `0x007D07F0` tests that global at entry. Zero returns before
constructing a visual action request. The ordinary member update calls it
at `0x007D11CD`, after the separate sound paths at `0x007D11B5` or
`0x007D11C0`. The option does not gate those preceding calls.
The explicit trigger calls it at `0x007D12C5` only with a nonzero low byte of the final trigger
argument, tested at `0x007D12B6`, and a nonnull ground object. Explicit-trigger admission
remains separate from ordinary contact detection.

On the ordinary path, F+0x68 bit 0 must be set. The output arm is suppressed
when C+0xE0 is `0x7FFFFFFF`, C+0x118's +0x68 pointer is nonnull and that
object's byte +0x4D8 is zero. It also requires
`0x007A3FD0(C+0x590)` true. The detector and timer predicates above must
produce a foot other than sentinel 9, and C virtual +0x130 must return a
nonnull ground object. Before the visual call, C virtual +0xAC must return
exactly 1 or the caller substitutes foot 9. The CharaActor table selects
`0x0061FF40` for that getter, which tests C+0xE8 equal to zero.
These are native predicates, without assigning additional meanings to the
untraced owner field. A cut writer of the byte is
[RaptureFootstepOnOffClip](cut-actor-utility-clips.md#rapturefootsteponoffclip),
under the link stated there.

STATIC. For an admitted ordinary foot i in 0..8, `0x007D07F0` also
requires positive material M at ground+0x9C and maps M=102 to 101.
It supplies family `0x7E`, middle lane zero and `500*(i&1)+M` to
`0x00798330` at `0x007D0844`. That arm masks the supplied low value
with `0xFFF` at `0x00798364`, so the resulting low lane is
`(500*(i&1)+M)&0xFFF`. Table
`0x00FEB18C` supplies action type 19 for even i and 18 for odd i.
`0x007D085D` invokes `0x0065A8F0` on C with that type, selector and
i shifted right once. That producer reaches the
[action queue wrapper](../actor/action-queue.md#proven-entry-population-and-insertion)
`0x00846050`. Allocation, actor/controller gates and subsequent consumption
remain necessary. A queued request is not a draw result.

The [name dispatch](../actor/cast-selector-schedulers.md#name-dispatch)
selects `0x00798780` for family `0x7E`. It formats `%1dvfx_%03d` from
`lane/500+1` and `lane%500`, and supplies an alternate name with the final
digit replaced by `a`. Thus an admitted remapped M=101 requests
`1vfx_101` or `2vfx_101` by side, independently of foot pair i>>1.
The alternate names are `1vfx_10a` and `2vfx_10a`.

MEASURED. The authenticated
[resident bank](../actor/hit-damage-schedulers.md#resident-id-list)
`data/15/D9/00/00.DAT` is 4973264 bytes, SHA-256
`10b8d7dc501a14a640e8338b0e17d2cc521756583fe4ed68859071d004b453e6`.
Its RES at file 0xA0 holds these exact scheduler entries. Each has a
ProxyActor and two clips, BindActorClip and ActionClip. Both clips start
at raw time 0.
The ActionClip's u32 field at +0x10 is 1.

| Entry | File start | Bytes | ActionClip end | SHA-256 |
| --- | --- | ---: | ---: | --- |
| `sch\system\1vfx_101\bin\1vfx_101` | `0x8520` | 1008 | 540000 | `6a15e545912a6bceb1f72f97c190f824a9b3bd74bccff260ae5ae3727acf37fd` |
| `sch\system\2vfx_101\bin\2vfx_101` | `0x8910` | 1008 | 520000 | `0a610fb5ee2e706b48053a1613d9b43344f28ac8ee17f3f3a28323369d79d869` |

This is an installed name match, not a proof that the current actor's lookup
resolves that bank. Ground selection, retained resources, queue delivery,
ActionClip resource resolution, scheduler clocks and visible particle output
remain open. No suppress-all effect policy or current setting is implied.

Reproduce with Ghidra CLI and LLVM i386 disassembly against the pinned PE.
Check `0x004DB9CE..0x004DBA06`, `0x00560F00`, switch-table cell
`0x0061408C`, `0x00613F20..0x00613F28`, `0x007D07F0..0x007D0868`,
`0x007D0FF0..0x007D11DD`, `0x007D11E0..0x007D12D2`, the actor table
cells and `0x00798780..0x007987EB`. For the installed rows, authenticate
the bank, walk it with `tools/vfx_qix_resource.py` and parse the selected
SCBs with `tools/scb_clip_scheduler.py`. No original process was run.

## Detector `0x007D0AB0`

STATIC. When the gate `0x0065B1A0` on the actor fails the detector returns 9,
no foot (`0x007D0AC8..0x007D0AD2`, `0x007D0B2A`). Otherwise, for slot i from 0
to 8 with a resolved index and a timer not above 12.0 (f32 `0x00FEB198`), it
calls the actor's virtual `+0x60` with the index for a 4 by 4 matrix and tests
its f32 at `+0x34` against 0 (`0x007D0AD6..0x007D0B04`):

- at or above 0, the side byte becomes 1 (`0x007D0B40`)
- below 0, with the side byte above 0 and either i different from the last
  foot or the timer at or below 0, the timer becomes 20.0 (f32 `0x00FEB194`),
  the side byte -1 and the last foot i, and i is returned
  (`0x007D0B47..0x007D0B62`)
- below 0 otherwise, the side byte becomes -1

INFERRED. The `+0x34` float is the y of the element's translation row, so a
contact is the first frame a foot element passes below the actor origin
after it was at or above it.

## Play arguments

STATIC. `0x007D0D70(ground, foot, kind)` pushes the nine arguments of
`0x004B7790` at `0x007D0E62..0x007D0EA2`. `0x007D09A0` returns without
popping its argument, which stays on the stack as A8.

| Arg | Source | Values |
| --- | --- | --- |
| A1 | `0x007D09F0` | position of the foot element |
| A2 | `u32(0x00FEA8D8 + 4 * (material / 10 - 1))` | 9, 1, 3, 7, 8, 2, 10, 5, 0, 11 |
| A3 | `0x006B82D0` on V | 0 for body class 1, 1 for body class 2 |
| A4 | `0x006B6E40`, byte V`+0x37E` | 0 when 1 or 4, else 1 |
| A5 | `0x007D0900(ground)` | 0 when the string at ground `+0x64` contains `_00` (`0x00FEB188`) and the dword at `0x012C5EC0` is 8005 or 8007 to 8010, else 1 |
| A6 | F`+0x70` against the binary64 0.1 at `0x00FBAD50` | 6 when below, else 3 |
| A7 | `0x007D09A0` | 0 to 4 |
| A8 | the same compare | 7 when below, else 4 |
| A9 | `0x007D0BB0(kind)` | f32, below |

- The material is the dword at ground `+0x9C`. A value whose `material / 10 - 1`
  is outside 0 to 9 returns before any play (`0x007D0D77..0x007D0D9E`).
- `0x006B82D0` returns 3 when V`+0x54` is nonzero, else `0x006B6F40` of V`+0x58`.
  That table gives class 1 for 1, 3, 5, 7, 9, 12, 21 and 24, class 2 for 2, 4, 6,
  8, 10, 11, 22, 23 and 25, and 0 otherwise. Any class other than 1 or 2 returns
  before any play (`0x007D0DAD..0x007D0DC4`).
- A7 maps the `0x006B6CD0` result through the table at `0x007D09D8`: 1 to 3,
  2 to 0, 3 to 1, 4 to 4, and every other value to 2.
- `0x006B6FA0` maps V`+0x58`, when V`+0x54` is 0, as 1 to 7 to themselves, 8, 9
  and 10 to 10, 11 and 12, 11 to 8, 12 to 9 and 21 to 25 to 13 to 17.
- `0x007D0BB0` loads entry `kind` of a 19-entry stack table built from 0.0,
  1.0 (`0x00F54F70`) and the f32 values 1.1, 0.73, 1.45, 1.38 and 0.87 at
  `0x00FEB19C..0x00FEB1AC`. By the unmapped V`+0x58` value, A9 is 1.0 for 1, 2,
  8, 9, 10 and 12, 0.87 for 3, 4 and 23, 1.38 for 5 and 21, 1.45 for 6 and 22,
  0.73 for 7 and 11 and 1.1 for 24 and 25.

With the sums on the [footstep pair](sound-effect-triggers.md#footsteps)
page, the first play is `0x08070002 + A6 + 8*A5 + 16*A4 + 32*A3 + 64*A2`
and the second `0x1A460000 + 9*A7 + A8`. INFERRED from the values: A9 follows
the body sizes of the player rigs and reads as a pitch.

## Ground material

STATIC. The ground object's probe `0x007D8840` calls `0x007D5DF0`, which
builds a ray from the f32 1.0 (`0x00F54F70`) and -30.0 (`0x00FEE2A8`) on the
up axis, and passes the hit to `0x007D4130` (`0x007D8924..0x007D8936`). When
the dword at object `+0x9C` is then 1 or `0x66` it probes again through
`0x007D5D50` and reads that hit the same way (`0x007D8941..0x007D8986`).

`0x007D4130(hit, out, ...)` asks the hit shape for the named data
`RaptureAttribute` (`0x00FED90C`) through its virtual `+0xC0`
(`0x007D41FC..0x007D4211`). It requires the data size to be at least twice
the hit's triangle index, read at hit `+0x20` (`0x007D4217..0x007D4220`). At
the u16 at data `+ 2 * index` it stores the low seven bits at out `+0x08`
(`0x007D4228..0x007D422E`) and bit 12 through a further output pointer
argument when it is nonnull (`0x007D4231..0x007D4242`),
and passes bits 7 to 11 to shape virtual `+0x198` and then `+0x1A0`
(`0x007D4244..0x007D426C`). The probe passes the record at object `+0x94` as
out, so the material lands at object `+0x9C`.

MEASURED over every file below `data/` that begins `SEDBPHB`. GBD offsets
follow `xivl-tools:docs/formats/phb-collision.md`, with GBD at file `0xC0`.

| Observation | Count |
| --- | ---: |
| PHB files | 5203 |
| GBD `+0x6C` equal to 1 | 4201 |
| GBD `+0x6C` equal to 0 | 1002 |
| files holding the string `RaptureAttribute` | 4201, exactly those with `+0x6C` equal to 1 |

In each of the 4201, let x be the dword at GBD `+0x78` and y the dword at GBD
`+x`. GBD `+y` begins a block tagged `LATB` whose dwords are the tag, the block
size, `0x101`, 1, `0x40`, `0x60` and `0x80`. At block `+0x40` four dwords give
the data offset `0x80`, the name offset `0x60`, the data size and 1. The name is
`RaptureAttribute` and the data size is twice the triangle count at GBD
`+0x64`. The dword that GBD `+0x74` points to equals the block size, and the
one GBD `+0x70` points to is 30.

Over the 3326695 u16 words, the low seven bits take only 0, 1, 2, 10, 14, 20,
24, 40, 42, 44, 50, 60, 64, 70, 74, 80, 84, 90, 100, 101 and 102. The most
frequent are 40 (1609063) and 0 (776323). Bits 7 to 11 take 0, 1, 10, 11, 13,
14, 20, 21 and 22. Bit 12 is set in 614855 words. Bits 13 to 15 are never set.

INFERRED. The low seven bits are the ground material of the footstep play, so
its tens digit less one indexes the A2 table and a word of 0 to 9 plays no
footstep.

## Surface record, ground name and weather id

STATIC. The array at ground object `+0x94` has a `0x30` byte stride and is
built by `0x007D49F0` (`ADD EAX,0x30` at `0x007D4AB2`). The probe
`0x007D4130` fills each record it is given: dword `+0x04` from the hit
(`0x007D41D0`), the low seven bits of the word at `+0x08` (`0x007D422B`),
bytes at `+0x0C` and `+0x0D` (`0x007D41B6`, `0x007D41C3`) and a name copied to
`+0x0E` (`LEA ECX,[EDI+0xE]` at `0x007D4183`). Bit 12 goes through the
output pointer argument. The caller `0x007D8840` forwards the record dword
at `+0x00` to the actor through `0x00662440` (`0x007D8A80`) and the two bytes
through `0x00662510` and `0x00662540` (`0x007D8A8F`, `0x007D8A9E`). Those
three setters store their value at actor `+0x2B88`, `+0x2B8C` and `+0x2B90`
when it changed and raise actor messages `0x5B`, `0x5D` and `0x5E` through
`0x007CE7B0` (`0x0066252C`, `0x00662554`). What the message handlers do with
the values is not traced.

The ground name read by A5 is written by `0x007D85D0`. It looks up the surface
entry at `[this+0x6D8]` through `0x007D3B70` (`0x007D86AA`, `0x007D86B3`),
reads a name through `0x00C1F430` (`0x007D8739`) and copies it into ground
`+0x64` with a sixteen byte bound (`0x007D8750..0x007D8753`). The same routine
copies the global at `0x012C5EB8` into ground `+0x74` with the same bound
(`0x007D8731`, `0x007D8744..0x007D8747`), and the use of that string is not
traced. INFERRED: the name is the DrawEnv name that the
[weather path](weather-sky-fog-environment-path.md) resolves from bits 7 to 11,
so which entries hold `_00` follows from the DrawEnv names.

The dword at `0x012C5EC0` is written at `0x007D8CE9` in `0x007D8AF0` from
`0x007E2480` on the weather manager returned by `0x007E02F0`, and at
`0x007D8375` in `0x007D8360` from a register value that is not traced.
`0x007E2480` divides the byte span `[manager+0x70, manager+0x74)` by 12 to get
an entry count. One entry answers the dword at entry `+0x04`. Two entries
answer that dword when the fraction returned by `0x007E2330` is below the f32
0.5 at `0x00F62F60` and the dword at entry `+0x10` otherwise. Any other count
answers -1. So the A5 test of `0x007D0900` compares the key of the current
weather resource entry, not a client-side weather name.

## Reproduction

```text
ghidra disasm 0x00664A60 -n 8
ghidra disasm 0x006681E0 -n 12
ghidra disasm 0x007D0AB0 -n 80
ghidra disasm 0x007D0D70 -n 100
ghidra disasm 0x007D09A0 -n 20
ghidra disasm 0x007D0900 -n 30
ghidra disasm 0x007D0BB0 -n 40
ghidra disasm 0x006B6FA0 -n 40
ghidra disasm 0x006B6F40 -n 10
ghidra disasm 0x007D1180 -n 20
ghidra disasm 0x007D4130 -n 120
ghidra disasm 0x007D8840 -n 120
ghidra disasm 0x007D85D0 -n 120
ghidra disasm 0x007E2480 -n 80
ghidra disasm 0x00662440 -n 14
ghidra x-ref to 0x012C5EC0
ghidra x-ref to 0x007D0D70
ghidra x-ref to 0x007D11E0
ghidra x-ref to 0x0065EFE0
ghidra x-ref to 0x00FED90C
```

Read the cells at `0x012C5DF0`, `0x012C5DF8`, `0x00FEA8D8`, `0x007D09D8`,
`0x006B7030` and `0x006B6F7C` and the floats at `0x00FEB194..0x00FEB1AC`. For
the census, walk `data/`, keep files whose first seven bytes are `SEDBPHB`,
read GBD `+0x6C`, follow GBD `+0x78` to the block, check the tag and the
record, and tally the words by mask.

## Open

- What handle slot `+0x40` does with A9, and the unit of the update argument.
- The writer of V`+0x37E` and the resource property behind it.
- The surface entry name field that `0x00C1F430` reads, and which names hold `_00`.
- The actor handlers of messages `0x5B`, `0x5D` and `0x5E` and the use of ground `+0x74`.
- The current query filter table, backend replacement and selected traversal/hit order.
- The gate `0x0065B1A0` and the path for kinds 0 and `0x12`.

## Selected dust ActionClip child requests

MEASURED. In the authenticated resident bank above, the selected ActionClips
at file `0x8784` and `0x8B74` have actor ordinal 0, signed action ID 1 at
record `+0x10`, and a zero flag byte at `+0x14`. Their indexed RIDTBL names differ
from the parent scheduler names:

| Parent SCB | Name row 1 | Type row 1 | Matching ACB entry in RES `0x24760` |
| --- | --- | --- | --- |
| `1vfx_101` | `0vfx_101` at `0x8820` | `acb`, raw `0x00616362`, at `0x8844` | `sch\system\1vfx_101\bin\0vfx_101` at `0xC84A0` |
| `2vfx_101` | `2vfx_101` at `0x8C10` | `acb`, raw `0x00616362`, at `0x8C34` | `sch\system\2vfx_101\bin\2vfx_101` at `0xC8D30` |

Both ACBs are 1,016-byte version-2 resources. Their SHA-256 values are
`3fd293e49aef97b958ddfe4f0c20db64d71a507bfc69de1d86400817702bd9da`
and `0cef865f07b416c5369512616dfac13196aeb2062f385056d46fe87f59b8b893`
in table order. Their legacy eight-byte chunk directories each contain
an `Effect` entry, distinct from the parent SCB's RIDTBL:

| ACB | `Effect` label | Value | Type cell | Matching VINS blob |
| --- | --- | --- | --- | --- |
| `0vfx_101` | `0xC87C0` | `3tNbTovleafinst` at `0xC87D0` | `vins`, raw `0x76696E73`, at `0xC87E0` | `0xC8010`, 1168 bytes |
| `2vfx_101` | `0xC9050` | `3fEgckvleafinst` at `0xC9060` | `vins`, raw `0x76696E73`, at `0xC9070` | `0xC88A0`, 1168 bytes |

The VINS hashes are
`7fe3bafa313569e7e5e5f8cc16620b82edd44b4758616b6df0f20277cc65f884`
and `3074566f5a61dc52792ac4f1337c85b6a270173ff13c5cfa89cff1fa8710bf9d`.
Their root names match those identifiers, both root versions are 8, and the
[Qix relocation checks](vfx-qix-resource-container.md#relocation-directory) report no
out-of-range pointer cells for these two blobs. These are bounded installed
declarations, not observations of a current provider hit.

STATIC. The clear-bit-3 ActionClip path obtains the current operation's
slot-9 and slot-12 receivers and requires both nonnull at
`0x00A181AE..0x00A181CA`. It resolves the record's actor ordinal at
`0x00A1823E`, obtains the current ResourceReference at `0x00A18249`, and
uses its slots 4 and 3 for the indexed type and normalized name. The latter
retains both selected names above unchanged. Dispatch `0x00A18298` passes
the clip, actor, ResourceReference, name and type to the slot-12 receiver's
virtual `+0x08`. A null result aborts this begin path.

The [listener and creator ownership](../actor/job-change-effect.md#paladin-listener-and-creator-ownership)
contract applies conditionally to this same native path. With the fallback
RaptureCutResourceListener at `0x00832F30`, the ordinary branch searches the
actor's virtual-`+0x5C` resource receiver first at `0x00833029`, then the
retained ResourceReference provider at `0x00833043`. A separate admitted
`vfx` branch changes the search order at `0x00832FA3..0x00833014`.
A class-key operation payload can supply a different listener. The matching
resident ACB name does not establish which receiver or resource wins.

On admitted child construction, `0x00A1C8A0` reads that child's own `Effect`
entry. At `0x00A1C915` it requests the typed VINS through the inherited
ResourceReference with a null explicit receiver. Slot 1 `0x00A27490`
therefore uses the retained provider at R`+0x0C`. Empty or absent `Effect`,
a null provider result, or allocation failure prevents this CutLeaf setup.
On success, `0x00A1C95A` installs CutLeaf at child S`+0xC0`,
`0x00A1C962` retains S at CutLeaf`+0x14`, and `0x00A1C96C` calls
`0x00B99D50` to retain the returned VINS.

This establishes the selected typed child requests and conditional CutLeaf
construction. The current actor/provider winner, ACB readiness, actual child
construction and VINS hit remain unobserved. No selected VINS row, leaf,
VEFF, active emitter, clock advance or visible submission follows from this
finding alone. The parent queue and root-resource qualifications remain in
force.

Reproduce by authenticating the bank, walking the named RES with
`tools/vfx_qix_resource.py`, and reading the two SCB RIDTBLs. For each ACB,
use its u16 header `+0x0E` directory, eight-byte chunk size and directory
count to locate `Effect`, whose value follows its 16-byte label. Verify the
native joins with LLVM i386 disassembly of `0x00A18170`, `0x00A27600`,
`0x00832F30`, `0x00A27490` and `0x00A1C8A0` in the identified executable.

### Selected VINS, leaf and effect carrier

MEASURED. The two selected ACBs each contain one legacy `EffectClip`,
at file `0xC8588` and `0xC8E18` respectively. Each record starts at child
tick 0 and stores effect key `0x00340000` at `+0x14`. The selected key is
scoped by that child's retained VINS, rather than a global effect number.

The authenticated bank's selected VINS and leaf roots use payload-relative
pointers. The table below translates them to absolute file offsets. For each
root, `+0x38/+0x3C` supplies the row pointer and count. VINS single rows have
stride `0x50`, while leaf rows have stride `0x54`. Each selected VINS has
one single and zero groups at root `+0x40/+0x44`.

| Root and row | Key at row `+0x24` | Typed identifier at row `+0x2C/+0x3C` | Next key |
| --- | --- | --- | --- |
| VINS `3tNbTovleafinst`, root `0xC8228`, row `0xC82C8` | `0x00340000` | `3E2OQc0vfx_101`, `leaf` (`0x6C656166`) | `0x00300000` at row `+0x4C` |
| VINS `3fEgckvleafinst`, root `0xC8AB8`, row `0xC8B58` | `0x00340000` | `3E2OQc0vfx_101`, `leaf` (`0x6C656166`) | `0x00300000` at row `+0x4C` |
| LEAF `3E2OQc0vfx_101`, root `0xC7DA4`, row `0xC7E3C` | `0x00300000` | `0HibDgfoot_aq0`, `veff` (`0x76656666`) | Not a VINS single |

Both VINS declarations therefore converge on the same serialized leaf row.
The two VINS objects and their parent ACBs remain distinct identities.
These exact typed leaf and effect names each have one matching blob in the
bounded RES `0x24760`:

| Entry | Start | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `sch\system\1vfx_101\bin\3E2OQc0vfx_101` | `0xC7B50` | 1214 | `a6e81838f1d824f3ccc98b664ecfbfda1cb49d2731a4f000aaad2015e92e595d` |
| `veff\system\foot_aq0\bin\0HibDgfoot_aq0` | `0xC6010` | 6972 | `ae0e64116c540add09a9f51249498e28b4406770645c1c03d104122e3e3a229d` |

The leaf root version is 8. The VEFF root at `0xC6A50` is version
`0x1D`. Both blobs pass the Qix relocation range checks. The
[effect body parser](../../tools/vfx_effect_body.py) reads this VEFF's
directories as one model, two textures, seven controls, seven links,
three units, three instances and twelve declarations. These counts describe
serialized arrays, not active emitter or draw counts.

STATIC. The VINS single path at `0x00BC0BDE..0x00BC0BF4` tests the key
under mask `0x000F0000` against `0x00040000`, then queries the single with
creation argument zero. The selected `0x00340000` takes that class.
VINS builder `0x00BBFB10` reads the row's leaf identifier at `+0x2C`
through `0x00BBFBCA -> 0x00BBEE50`. It uses row `+0x4C` for the leaf
key and passes creation argument zero at `0x00BBFBF0 -> 0x00BC9DA0`.
The leaf bulk walk `0x00BC9ED0` reads root `+0x38/+0x3C`, advances rows
by `0x54`, and resolves each row's VEFF identifier through
`0x00BC9EF6 -> 0x00BC8C30`. A null result or a null returned backend's
`+0x84` prevents the selected leaf construction on that pass.

The typed leaf and VEFF helpers use mode 1 of `0x00BBD220`. The
[dependency, cache and construction gates](limsa-rain-presentation.md#selected-vins-group-and-effect-child)
remain required, including current named cache fill, resource readiness,
backend flags and nonnull construction products. The
[VEFF version and compliance gates](vfx-effect-runtime.md#veff-version-gate-and-fallback)
remain separate from the observed version word.

This supplies a reproducible serialized ACB-to-VINS-to-leaf-to-VEFF carrier
for each selected child. It does not prove that the current actor or provider
returns these blobs, that the single or leaf cache is built, or that the
selected EffectClip begins. Emitter admission, current matrices, elapsed
time, visibility and rendered output remain open.

Reproduce from the authenticated bank with `tools/vfx_qix_resource.py` and
`tools/vfx_effect_body.py`. Retain parent resource identity, typed names and
full keys while translating the row pointers. Check the cited native calls
in the identified executable with LLVM i386 disassembly. No dependency
texture file or retail process is needed for these bounded observations.


### Selected EffectClip creation and Play gate

STATIC. The base EffectClip table `0x010969C4` and the RaptureEffectClip
primary table `0x01032B4C` both select `0x00A168D0` at virtual `+0x84`.
Their begin entries differ. Base begin `0x00A16F50` requires the current
operation's listener and the owning scheduler's CutLeaf at `+0xC0`.
It resolves the record's actor ordinal into clip `+0x48`, calls that
`+0x84` callback at `0x00A16FB6`, and only afterward calls listener
`+0x04` at `0x00A16FC9`. That later listener notification is not the
creation call.

In `0x00A168D0`, when clip `+0x40` is nonnull, the callback first invokes
clip virtual `+0x88`. At `0x00A1692B..0x00A16944`, the callback dispatches
listener slot 0 with the clip, its resolved actor, the owning child scheduler
and the full record `+0x14` key. The selected records above supply
`0x00340000`. The returned interface is retained at clip `+0x40` at
`0x00A16949`. A null result skips the following two calls. A nonnull result
first receives listener `+0x08` with the clip `+0x38` address, then listener
`+0x14` at `0x00A16972`.

With the CutEffectListener table `0x00FBE71C`, slot 0 is `0x00A06500`.
It requires the supplied owner's `+0xC0` and passes the key to
`0x00B99E40`. The retained VINS arm continues through `0x00B97D30` and
`0x00BC0BA0`. For the selected key, `0x00BC0BF4` calls `0x00BBFE30`
with creation argument zero. That reader requires backend `+0x64` bit 7
clear, bit 1 set and `+0x66` bit 0 set. It looks up the full key in the
current single cache at backend `+0xC4`. An absent entry with creation
argument zero returns null and status 3, without calling the builder.
A present entry must also contain a nonnull built object at node `+4`.
The serialized matching row alone is insufficient.

The nonnull built single reaches `0x00BDF6A0` at `0x00BC0C35`, still
subject to its readiness and factory gates. The returned single object is
adapted to IEffect by `0x00B95B60` on the `0x00B97D30` return path.
Kind 0 uses object `+0x204` and table `0x010B8394`. Kind 1 uses
object `+0x21C` and table `0x010B883C`. The selected legacy key takes
the single path, not the VINS group path.

CutEffectListener `+0x08` is `0x00A06560`, which calls the returned
IEffect virtual `+0x84` with the supplied clip field address. Listener
`+0x14` is `0x00A065C0`, which invokes IEffect virtual `+0x0C`.
The two single tables select `0x00B9C6D0` and `0x00B9D7D0` for that
call. They adjust the interface pointer by `-0x204` and `-0x21C`
respectively, then jump through `0x00B9BA90` or `0x00B9CBC0` to
`0x00BB42D0`.

This joins the selected clip's conditional creation callback to the existing
[Play and category-1 clock gates](vfx-effect-runtime.md#group-child-admission-to-context-updates).
Play requires object `+0x1C` bit 0 set, false slot 13 and object
`+0x18` bits 26 and 3 clear. Its accepted path sets bit 3 in both flag
words. It does not by itself establish category membership, a supplied delta,
a unit admission, an emitter or a draw submission. The later context walk
owns the elapsed seed and advancement. The selected record's start tick 0
is not proof that a current effect has begun or advanced.

The concrete begin remains a separate qualification. If the current clip
uses the RaptureEffectClip table, `0x0082EB70` reaches base begin only
on its admitted branch. It requires global byte `0x012CE478` nonzero,
nonnull results from `0x00A20030` and then `0x0060B360`, a true resolved
actor virtual `+0x1C`, a successful RaptureActor cast, a nonnull actor
`+0x9C` component and a nonnull component virtual-`+0x04` result retained
at clip `+0x7C`. The global-zero arm aborts without the creation callback.
The current concrete clip, provider winner, built-cache entry, actor context,
Play flags and later frame delivery remain unobserved. This is not a
visible Foot Smoke or active-emitter observation.

Reproduce with little-endian PE table reads at the four tables above and
LLVM i386 disassembly of `0x00A16F50`, `0x00A168D0`,
`0x00A06500..0x00A065CB`, `0x00BBFE30`, `0x00BC0BA0`,
`0x00B97D30`, `0x00B95B60`, both interface-adjustment thunks and
`0x00BB42D0`. Check the distinct Rapture begin at `0x0082EB70`.
Retain the executable identity and the selected bank identities above.
No original retail process was executed for these static observations.


### Current VINS backend build and readiness

STATIC. The [replacement entries and bulk single walk](limsa-rain-presentation.md#selected-vins-group-and-effect-child)
provide one cache population route. Ordinary LeafinsResourceSgnode
construction supplies another. Both node constructors `0x00B981E0` and
`0x00B98280` install primary table `0x010B6C84` and call
`0x00B97EF0`. That initializer constructs the backend through
`0x00BC16D0` and stores its result at node A`+0x54` at `0x00B97F73`.
After the initializer returns, each constructor loads its current A`+0x54`,
requires it nonnull and invokes that receiver's virtual `+0x38` at
`0x00B98268` or `0x00B982FE`. Thus the constructor has an explicit
build dispatch on its current backend before returning A. This does not
establish the effects of intervening dynamic calls or later preservation.

The backend constructor installs ExLeafinsResource table `0x010C2794`
at `0x00BC1702`. With this table retained, virtual `+0x38` selects
`0x00BC19A0`. That method conditionally calls `0x00BBC020` when
backend `+0x64` bit 5 is set, then calls `0x00BC1110` with argument
zero at `0x00BC19B6`.

`0x00BC1110` requires backend `+0x64` bit 1 set. A clear bit records
status 7 and returns true without populating rows. An already set bit 0
also skips the row loop. Otherwise the method calls the named dependency
fill `0x00BBC390`, gets the current root through `0x00BC96D0`, and
walks its single array at root `+0x38/+0x3C` with stride `0x50`.
With argument zero, the single index starts at zero and the budget-check
branch is skipped. Each row's full key at `+0x24` is supplied to
`0x00BBFE30` with creation argument one at `0x00BC1250`.
The selected installed roots each declare one single with key
`0x00340000` and zero groups. Applying that declaration here remains
conditional on the current backend exposing that same root.

For a missing single entry, the creation-enabled lookup can reach
`0x00BBFB10` at `0x00BBFED1`, then the
[selected leaf lookup and single construction](#selected-vins-leaf-and-effect-carrier).
The builder additionally requires the backend flags, a nonnull named LEAF,
a nonnull cache-only LEAF-key result, allocation and construction success,
and zero at `0x0136B604`. At `0x00BBFCEE..0x00BBFCF9`, it supplies
the row's full key and constructed object to `0x004174B0` using this
backend's `+0xC4` container. A returned Build value alone does not prove
that insertion or a current ready Data::Leafins object exists.

After the non-budgeted walk, `0x00BC1327` calls `0x00BC09B0`.
That checker first clears backend `+0x64` bit 0. For each declared single,
it requires bit 7 clear and bit 1 set at `+0x64`, bit 0 set at `+0x66`,
and a found `+0xC4` cache node with nonnull node `+4`. It checks the
group array when root `+0x1C` is at least 8, the `+0x40` pointer is
nonnull and the `+0x44` count is positive. It then sets `+0x64` bit 0
at `0x00BC0A72` on the admitted path.
Both selected roots have version 8 and declare zero groups. The checker
qualifies cache presence. The later `0x00BDF6A0` slot-2 check reads
the single object's readiness.

The CutLeaf creator does not perform this build. `0x00B99D50` retains
the current VINS node A at creator `+0x10` and snapshots A`+0x54`
through `0x00BC3280` into creator `+8`, clearing creator `+4`.
The later creation route `0x00B99E40 -> 0x00B97D30` instead reloads
current A`+0x54` for `0x00BC0BA0`. It does not use the snapshot at
creator `+8`. Relating the constructor's Build attempt to that later
lookup therefore requires the same current A and preserved A`+0x54`.

Cache lifetime remains separate. The backend virtual `+0x70` selects
`0x00BC0330`, which clears its `+0x64` bit 0 and calls
`0x00BBF220`. The latter frees and zeros the `+0xC4/+0xC8`
containers and clears `+0x66` bit 0. The replacement entries can then
set up and repopulate caches on their current backing. These static paths
do not prove a live replacement or retained cache value.

The constructor can reach the builder on the same backend. Current
readiness of the selected runtime entry remains unobserved. The
remaining selected inputs are the actual provider's
returned node, its current backend/root and flags, named LEAF and built
LEAF-key cache results, successful single construction and retention until
the clip lookup. Current Data::Leafins readiness, Play state, clock,
emitter admission and visibility remain separate.

Reproduce with little-endian reads of the two retained tables and LLVM
i386 disassembly of `0x00B981E0..0x00B98314`, `0x00B97EF0`,
`0x00BC16D0`, `0x00BC19A0`, `0x00BC1110`, `0x00BBFE30`,
`0x00BBFB10`, `0x00BC09B0`, `0x00B99D50`, `0x00BC3280`,
`0x00BC0330` and `0x00BBF220` in the identified executable.
Check the selected root counts and keys against the authenticated bank
above. No original retail process was executed for these static joins.


### Legacy EffectClip class and Rapture begin qualifier

MEASURED. The two authenticated ACBs use the legacy eight-byte chunk
format. Their `@CPT` chunks each contain one four-byte class entry. The
selected record's class ordinal is zero, distinct from the string token in
that class entry:

| ACB | Record | Class entry | String token | String table base | Resolved key |
| --- | --- | --- | ---: | --- | --- |
| `0vfx_101` | `0xC8588` | `0xC8528` | 1 | `0xC8858` | `EffectClip` at `0xC8868` |
| `2vfx_101` | `0xC8E18` | `0xC8DB8` | 1 | `0xC90E8` | `EffectClip` at `0xC90F8` |

Both class entries have byte 1 at entry `+2`. The selected signed
16-bit displacement is 16 for token 1 in each String table. The resolved
class key feeds the registry lookup.

STATIC. The legacy parser `0x00A23B30` constructs ChunkIterator8,
sets up the directory with unit 8, calls `0x00A27080` at
`0x00A23CEC` to retain its String reference, and calls `0x00A233D0`
at `0x00A23D03`. The latter recognizes `@CPT` at
`0x00A2348A`, obtains the chunk data and signed count, then calls the
[published class-key constructor](scb-clip-factory-composition.md#parsed-clip-key-table)
`0x00A27210` at `0x00A234AC`. That constructor resolves the string
token through parsed `+0x5C`, writes the eight-byte runtime key entry at
parsed `+0x58`, and copies serialized entry `+2` to runtime entry `+4`.

The ActionClip child factory calls the legacy parser at `0x00A1A4D8`
and pushes its return as scheduler argument 6 at `0x00A1A4DD`.
The AccScheduler constructor forwards it to the base Scheduler, which
retains that argument at `S+0x50`. On admitted initialization,
`0x00A1A1E0` calls `0x00A1C7B0`, reaching the shared
[class-key lookup and construction](scb-clip-factory-composition.md#class-key-and-registry-selection).
That lookup uses `u8(record+2)` to choose the parsed key and uses the
scheduler's current registry at `S+0x7C`.

The named factories are distinct:

| Factory | Arena bytes | Constructor | Final primary table | Begin |
| --- | ---: | --- | --- | --- |
| `0x00A4E6E0` | `0x78` | `0x00A165E0` | `0x010969C4` | `0x00A16F50` |
| `0x0063C0F0` | `0x84` | `0x0082E980` | `0x01032B4C` | `0x0082EB70` |

The base registrar's `0x00A4C79F..0x00A4C7AF` pairs the exact key
at `0x0109B61C` with `0x00A4E6E0`. On its continuing slot-3 path,
CDevSchedulerManager `0x00635760` obtains the registry through
`0x00A02360 -> 0x00A01540`, supplies the equal key at `0x00FBD204`
to erase helper `0x0063F920` at `0x00636C60`, then supplies
`(0x00FBD210,0x0063C0F0)` to insertion helper `0x0063F710` at
`0x00636C8E`. Each operation uses the freshly returned registry plus 8.
The [erase/insertion contract](attribute-resource-and-scene-binding.md#character-factory-and-world-provider)
requires completed erasure and successful insertion. An existing equal key
otherwise keeps its earlier factory.

The [ordinary actor queue handoff](action-queue-scheduler-handoff.md#context-and-embedded-dispatch)
qualifies `0x0080E070 -> 0x0080CC00` and the same singleton registry
role. The [ActionClip child delivery](scb-clip-factory-composition.md#actionclip-child-scheduler-delivery)
copies the parent's retained registry to its child factory. These relations
support RaptureEffectClip construction for the selected legacy record when
the queue, parent, child and accepted slot-3 replacement retain the same
registry and matching node through lookup. The live registry winner and
identity with the separately registered slot-5 global registry remain
unobserved.

MEASURED and STATIC. The file-backed byte at `0x012CE478` is 1.
Writer `0x0082EB50` copies its argument's low byte there at
`0x0082EB54`. Getter `0x0082EB60` reads it. Rapture begin tests the
current byte at `0x0082EB70`, retaining the previously described actor
and component gates on its nonzero branch. A whole-image LLVM linear
instruction scan found these three absolute references to the byte, no
direct CALL/JMP to the two accessors, and no little-endian accessor VA
or RVA literal in the file. The scan covers those static references.
Computed calls, aliases, external writes and the byte at begin remain
unobserved.

Cell `0x012CE7D4` separately points initially to `EffectClip` at
`0x010339DC`. Its reads at `0x0082FDED/0x0082FF4D` belong to
Rapture action clip walks.

Reproduce by checking the selected ACB directory unit and class/String
cells, then the cited original i386 instructions and table cells in the
identified executable. Follow the legacy parser and child argument 6,
separately from the manager's registry and the current byte at begin.
Reproduction used static reads. Current registry lookup, emitter admission
and visible effects remain unobserved.


### Selected effect unit schedule and model-draw family

MEASURED. The two selected VINS paths above converge on one shared
LEAF row and one VEFF, `0HibDgfoot_aq0` at file `0xC6010`. The
authenticated 6,972-byte carrier has
payload base `0xC6040`, root `0xC6A50`, lifetime 360000 ticks and
culling byte 1. Its three instance records select units 0, 1 and 2.

| Unit | File offset | Owned global control ordinals | End tick | Byte `+0x35` | Instance and flags `+0x0F` |
| --- | --- | --- | ---: | --- | --- |
| 0 | `0xC6EAC` | None | `0x7FFFFFFF` | `0x01` | `0xC74E8`, `0x00` |
| 1 | `0xC6EE4` | 0 | 345000 | `0x03` | `0xC7530`, `0x01` |
| 2 | `0xC6F1C` | 1 through 6 | 345000 | `0x03` | `0xC7578`, `0x01` |

Unit 0's child list at `0xC6F52` is `[1,2]`. Its two eight-byte
schedule records at `0xC6F64/0xC6F6C` each have start tick zero,
child-list indices 0 and 1 respectively, and zero pad. Units 1 and 2 have
no children or schedule records. Instance byte `+0x29` is zero for all
three. These fields supply the serialized inputs to the
[scheduled child and drawable gates](limsa-rain-presentation.md#draw-list-and-renderer-admission).

The control array starts at `0xC6BA4`, stride `0x24`. Its exact
serialized declaration selection is:

| Control ordinal | File offset | Declaration ordinal | Module |
| --- | --- | ---: | --- |
| 0 | `0xC6BA4` | 0 | `SceneTexture` |
| 1 | `0xC6BC8` | 1 | `ColorRGBARoot:CoordRoot` |
| 2 | `0xC6BEC` | 2 | `Position3D:CoordRoot` |
| 3 | `0xC6C10` | 3 | `Angle3D:CoordLocal` |
| 4 | `0xC6C34` | 4 | `Scale3D:CoordRoot` |
| 5 | `0xC6C58` | 5 | `MatrixLinkEx:MatrixLinkEx` |
| 6 | `0xC6C7C` | 10 | `DrawResource` |

The seven entries above are the complete serialized control array.
The [declaration compliance lookup](vfx-control-module-registry.md#declarations-and-the-compliance-check)
resolves these names and signatures in the current context. DrawResource's
selected declaration at `0xC76B0` has signature `030200000800`.
It matches Rapture source-table row 37, descriptor `0x01311670`.
SceneTexture's declaration at `0xC75C0` has signature `030000000100`
and matches source-table row 104, descriptor `0x01315328`.
Successful native build rewrites control `+0x1C` from the declaration
ordinal to the module index resolved in the current context.

DrawResource's parameter block at `0xC7A20` has kind 1 and points
to record `0xC7A28`. Record `+8` names `3FqjYYdst_ring0`, tag
`vmdl` (`0x766D646C`), with flags dword zero. The reference's unused
bit is therefore clear. Its link row at `0xC6E68` has exactly two
static codes, `0x00020000` and `0x00020004`. Under the
[unit-local link contract](vfx-effect-data-body.md#link-codes), these select
unit 2's local nodes 0 and 4, the ColorRGBARoot and MatrixLinkEx
controls. The [DrawResource callback](vfx-drawresource-and-shaders.md#the-drawresource-module)
reads them as color and matrix and requires positive color alpha before
continuing its resource and draw gates. Kind 1 takes the ordinary model arm.

The bounded RES contains one VMDL root matching that complete identifier.
Its blob starts at `0xC3B80`, spans 9352 bytes and has SHA-256
`397c0cd5b7bf46713367c649cc6d86999c6cd60a0443753a92d76e1c5101cfc0`.
Root `0xC3C20` selects model type 1, one shader set and one texture
reference, `34389ouv_dis0`. This identifies the model's serialized inputs.

SceneTexture uses a distinct direct parameter byte, 3 at `0xC79F0`.
STATIC. Its descriptor's construct and draw slots select
`0x00D7E680/0x00D7E790`. Construct copies that byte to work `+0x14`.
The construct's counter arm requires byte value 1.
The draw callback's byte-equals-3 branch calls `0x00D82FC0` at
`0x00D7E79F`. A nonnull result permits `0x00E39D60`. A nonnull
return there permits the callback loaded from returned object `+0xC80`
at `0x00D7E7B8..0x00D7E7BE`. The later call to `0x00C0F5C0`
has receiver `0x013083C8` and argument 1. The actual selected
objects, callback identity and presentation result remain untraced.

This establishes a scheduled model-draw family and its exact installed
inputs. Current root and child admission, descriptor retention, color and
matrix evaluation, the SceneTexture byte-3 continuation, model/texture
readiness and final rendering remain required. Visible Foot Smoke remains
unobserved.

Reproduce using the authenticated bank with `tools/vfx_qix_resource.py`,
`tools/vfx_effect_body.py` and `tools/vfx_emitter_body.py`. Resolve all
unit indices through the instance and link arrays. Compare declaration
signatures and descriptor cells with the identified PE, then inspect
`0x00BCE770`, `0x00D66690`, `0x00D667F0` and
`0x00D7E680..0x00D7E7CE` with LLVM i386 disassembly.

### SceneTexture byte-3 renderer callback and output

STATIC. Original i386 instructions distinguish two results used by
`0x00D7E790`. The result of `0x00D82FC0` is only tested for zero.
It is not the receiver or an argument of the later callback.
`0x00E39D60` separately follows work `W` through
`C=u32(W)`, `U=u32(C+8)`, `S=u32(U)`, `D=u32(S+0x10)`,
`M=u32(D+0x0C)` and `world=u32(M+0x13C)`, then tail-dispatches
world virtual `+0x18`. For the retained
[RaptureWorld renderer graph](floor-shadow-context.md#policy-receiver-and-value-producers),
this returns renderer R. Current identities and preservation of this graph
remain conditions.

The call at `0x00D7E7BE` loads R `+0xC80` into ECX and calls that
address without explicit arguments. It does not pass R as a `this`
receiver. It has no local zero test of the callback field after testing R.
The later `0x00C0F5C0` call therefore does not establish that a null
callback is a valid substitute. Two concrete writer paths are:

| Entry and retained condition | Renderer write | Resource publication |
| --- | --- | --- |
| `0x00A56B40`, receiver byte `+0` is nonzero | `0x00A56C4A` installs `0x00A570C0` | `0x00A56C77/0x00A56C9D` write `u32(B+0x50)/u32(B+0x54)` to the `+0x14` fields of records 0/64 (`P+0x14/+0x614`). |
| `0x00A5C430`, supplied current composite receiver | `0x00A5C497` installs `0x00A5C720` | `0x00A5C4C4/0x00A5C52D` write `u32(B+0x4C)` to the `+0x14` fields of records 12/16 (`P+0x134/+0x194`). |

Here B is the current global `u32(0x01365550)`. Each publication obtains
P afresh through `0x00A48A90` and `root+0x6C`, `context+0xC8`,
`resource manager+0x140`. The renderer writes separately call the current
`u32(0x01365528)` virtual `+0x18`, followed by its return's virtual
`+0x18`. Equality of those separately obtained renderers and contexts with
the effect's graph is not established by the existence of these writers.
In the first table row, the admitted condition is a nonzero byte at the
entry receiver, not an unconditional frame default.

`0x00A56E30` constructs B's nodes at `+0x88/+0xB0` with targets
`0x00A56B40/0x00A56860`. Their name cells
`0x01093474/0x0109349C` identify `DRAW_MSAA_BEGIN/END`.
`0x00A562F0` links those nodes into the framework event lists.
Its initialization obtains B `+0x40` through `0x00A5CB70` and copies
it to B `+0x50` at `0x00A56411`. That lookup requires a currently free
pool row matching the supplied size fields and type code, marks it used,
and can return zero. These are runtime resource objects, not another
installed texture name. Cleanup `0x00A56560` unlinks the nodes and clears
B `+0x50/+0x54` before its later cleanup calls.

Callback `0x00A570C0` reloads B from the global and passes
source `u32(B+0x30)` and destination `u32(u32(B+0x50)+0x3C)`
to `0x0041D600` at `0x00A570EF`. It restores the saved current target
cells `0x01328D98/0x01328DA8` afterward. The native diagnostic names
`0x0041D600` as `RenderInterface::GRC::ResolveMultiSampleAntiAlias`.
Its nonzero source/destination and format-dependent forwarding remain
necessary. The diagnostic for drawing inside a scene is not a proved safe
fallback. When the same writer's enabled receiver reaches
`0x00A56860`, it clears renderer `+0xC80` at `0x00A56890`.

The alternate constructor `0x00A5C580` names its begin/end nodes
`DRAW_COMPOSITE_MANAGER_BEGIN/END`, using cells
`0x010934DC/0x0109350C`, and links them into the event lists.
`0x00A5C720` tail-calls `0x00A5C3B0` on the current global
`u32(0x01365568)`. That method resolves source
`u32(u32(receiver)+0x3C)` into the first surface in the current
vector described at `u32(B+0x4C)+0x40` through `0x0041D600` at `0x00A5C3F7`.
The vector must be nonempty. `0x00A5BFA0` clears renderer `+0xC80`
at `0x00A5BFB6`. These named phase nodes establish conditional producers
and clears, not a measured frame schedule or selected phase for this effect.

The indexed record has a separate current source. `0x00D82FC0` returns
`P + 0x60*index`, a group stride of four 0x18-byte records, where index
is the low byte returned by
`0x00E3A890`. That helper reads `u8(u32(I+0x18)+2)` from
`I=u32(u32(u32(W)+8)+8)`. UnitInstance finalization at
`0x00BD192C..0x00BD194A` supplies I `+0x18` from
`0x00BD4F40` on the current context `+0xC4`, using the serialized
instance's signed byte `+8`. Let T be that context's draw-layer manager, base `u32(T)` and N the
raw dword `u32(T+4)`. The full selector at `0x00BD4F40..0x00BD4F66`
returns `base + 0x20*s` for signed selector s >= 0, or
`base + 0x20*(N-s-1)` for s < 0. In particular, -1 selects row N,
not ordinary row N-1.

`0x00BAC780` forwards context `+0xC4` to `0x00BD5080`.
At `0x00BD50BF..0x00BD50DB`, provider virtual `+0x18` supplies N,
which is stored at T `+4`, and the allocation size is `(N+1)*0x20`.
The loop at `0x00BD5144..0x00BD51C4` constructs ordinary rows.
The separate tail at `0x00BD51C6..0x00BD5288` constructs row N.
It uses provider virtual `+0x10` with the current global `0x01303F78`
to select a descriptor, obtains its inputs through provider virtual
`+0x14/+0x1C`, calls `0x00BE8730` with ordinal -1, and writes
row `+6` equal to 1. Allocation failure and negative descriptor lookup
have diagnostic branches. This description requires valid allocation,
provider returns and normal completion, rather than treating diagnostics
as safe empty-row fallbacks.

`0x00BE8744..0x00BE8763` reads the selected descriptor's dword `+0x14`
and sets row `+2` to its first set bit ordinal 0 through 7, or 8 if none
of those bits is set. The selected SceneTexture unit's instance at
`0xC7530` has byte `+8` equal to `0xFF` and therefore selects extra row N
under this constructed manager. Its effective texture index depends on
that row's current descriptor mask. Neither its actual mask nor its byte
`+2` is established by the VEFF's own byte `+2`. No array bound or record
readiness test is added by `0x00D82FC0` itself.

The resource publication has a concrete read side. Resource manager
construction at `0x00BBB909..0x00BBB95B` allocates 0x60 records of
0x18 bytes with constructor `0x00C142A0`, which installs the
VfxTexture table `0x010D2BF8` and zeros record `+0x14`.
For a selected texture record T, the
[current sampler consumer](vfx-model-material-values.md#current-value-records-handles-and-constant-counts)
`0x00C1D460` reads T `+0x14` at `0x00C1D49B`.
Sampler byte `+8` nonzero or byte `+9` equal to -1 selects the direct
T at sampler `+0`. Otherwise, signed byte `+9` selects from the current
node's texture vector only when that index is below node byte `+0x48`
and the vector at node `+0x2C` is nonnull. The native comparison has no
nonnegative lower check. The selected T is separately tested for zero
before reading `+0x14`, with a zero resource when these guards fail.
On the normal branch,
`0x00C1D5E3..0x00C1D60B` forwards the selected resource to
`0x00C0EFA0` or `0x00C0F330` according to the sampler stage byte.
Its separate special-resource branch can bypass that forwarding.
Thus an indexed record is not itself the underlying surface. A current
record, its published resource and the selected sampler branch all matter.

Reproduce with LLVM i386 disassembly of the cited intervals, original PE
pointer/string cells, and the authenticated selected VEFF above.
The native joins support conditional frame-resource preparation and
consumption. They do not identify the current context record, successful
pool allocation, retained callback/global pair, phase delivery, selected
sampler, resolved pixels or visible Foot Smoke. Those remain separate
runtime admission conditions.

### Model phase and the selected screenMap input

STATIC. The original phase cells give this bounded order:

| Cell | Group | Named phase |
| --- | ---: | --- |
| `0x01093470` | 28 | `DRAW_MSAA_BEGIN` |
| `0x01093480` | 32 | `DRAW_MODEL` |
| `0x01093498` | 38 | `DRAW_MSAA_END` |
| `0x010934D8` | 62 | `DRAW_COMPOSITE_MANAGER_BEGIN` |
| `0x010934E0` | 64 | `DRAW_COMPOSITE` |
| `0x01093508` | 74 | `DRAW_COMPOSITE_MANAGER_END` |

The [SceneThread dispatcher](action-queue-scheduler-handoff.md#framework-callback-entry)
qualifies the zero-AL branch into `0x00A49B10`. Within its additional
T `+0x3C == 0` branch, `0x00A49C23` calls `0x00A55C30` on
current B=`u32(0x01365550)`. That counts entries 0/1 whose two bytes at
B `+0x18+8*i/+0x19+8*i` are both nonzero. At
`0x00A49C50..0x00A49C71`, a positive count repeats the inclusive
20..59 dispatch. The following call at `0x00A49C8C` dispatches 60..74.
The current byte pair and count are not fixed by this static call path.
The previously qualified ascending group walker, node retention and
normal dispatcher returns apply to these ranges too.

FrameworkDrawManager constructor `0x00A53550` supplies the group-32
node at F `+0x68`, with receiver F, adapter `0x004EB9A0`, target
`0x00B24200` and zero adjustment. `0x00A523A0` enrolls it in the same
event lists and stores its supplied world at F `+8`, with that world's
virtual `+0x18` result at F `+0x0C`. The adapter obtains ECX from the
bound receiver plus adjustment, then tail-dispatches the target.
`0x00B24200` selects F virtual `+4`, table `0x0109BA7C` cell
`0x0109BA80 = 0x00A52720`. This closes the actual node-to-model-call
argument join, independently of the MSAA node's different adapter.

`0x00A52720` requires F byte `+0x28` nonzero. With a null world
virtual `+0x1C` return it calls `0x00C28B80` at `0x00A52883` on
F `+0x0C`. With a nonnull provider it instead requires its virtual `+8`
call with mask 1 to return true. The call at `0x00A52A3F` additionally
requires byte `u32(0x013654FC)+0x48` zero. These branches do not
establish the actual current provider or flags.

INFERRED, conditional. A retained group-32 invocation on the same renderer
as the retained group-28 writer lies after the MSAA callback publication
and before the group-38 clear, provided the begin receiver is enabled and
intervening callbacks do not replace the graph or field. Its byte-3
SceneTexture call therefore selects `0x00A570C0` under those conditions.
The effect's `0x00E39D60` graph must return that same renderer.
F `+8` and context M `+0x13C` must retain the matching world, and its
current renderer getter must match F `+0x0C`. Independent getter calls
do not prove those equalities. Group 62's composite writer is outside
that 20..59 iteration.
This is not an assertion that all selected units draw in group 32.
Composite entry `0x00A52C50` has a separate conditional
`0x00C28B80` call at `0x00A52E04`, and menu entry `0x00A52A90`
has another at `0x00A52B2D`. Actual layer admission remains necessary.

The extra draw-layer row also has a bounded standard-data source.
`0x00B9A89C..0x00B9A8A8` obtains the same retained world virtual
`+0x1C` provider before calling `0x00BAC780`. For the RaptureWorld
table, this slot selects `0x0060DE70`, returning world `+0x1C`.
The [standard configuration construction](pram-packed-render-state.md#selected-static-background-cutout-and-collection-mode)
passes `0x00FE6008` to DrawLayerManager initialization. That record's
layer pointer array `0x012C4C20` has nine entries. Entry 7 is
`0x00FE5FD0`, named `EFF`, with dword `+0x14` equal to 1.
The initial global `0x01303F78` points to `EFF` at `0x010BCF60`.

DrawLayerManager table `0x00FB6E38` slots `+0x10/+0x14/+0x18`
select `0x00A5E0C0/0x00A5E0D0/0x00A5E0F0`.
The first delegates name lookup to its retained renderer through
`0x00C269F0`. The latter two read the selected descriptor pointer and
count from its retained configuration. If that current name lookup
resolves entry 7 and this configuration, name and descriptor remain
selected, the extra row's bit-index writer produces zero. Then the
selected instance's -1 yields the P record whose `+0x14` is published
from B `+0x50`. Initial table bytes do not prove later lookup, ownership,
mask preservation or successful resource allocation.

MEASURED. The selected VEFF material element at `0xC7B20` has six
parameter pointers at `0xC7A50`. Its parameter `0xC7A68` has type
`0x0B` and byte `+0x2B` equal to 1. STATIC. Jump-table cell
`0x00D867F0` selects `0x00D8621B` for that type. The call at
`0x00D8621D` obtains `P+0x60*index` through `0x00D83080`'s
selector-1 branch. `0x00D874E0`, called at `0x00D86228`, writes that
texture record into the material's named screenMap sampler entries,
when their indices are not `0xFF`.

The name association is explicit. At `0x00C11F4C..0x00C11F8C`,
shader setup looks up `screenMap` through `0x00C0F8A0`, retains its
pixel entry index at shader `+0x48`, and sets that sampler record's
byte `+8` to 1. The corresponding vertex lookup uses
`0x00C0F830` and shader `+0x4B`. These helpers compare terminated
names and distinguish pixel stage bytes below `0x80` from vertex
stage bytes at least `0x80`. Under the retained selected entries,
`0x00D874E0` therefore supplies a direct T to the previously qualified
sampler consumer, rather than a source from the node texture vector.

The authenticated selected VMDL's 1072-byte pixel record starts at bank
`0xC5BD8`, with token stream at `0xC5BF8`. Its CTAB declares
`screenMap` at s0 and `distortionMap` at s1, each count 1. Static token
decoding finds 2D sampling from both s0 and s1. This proves the named
scene input is wired to pixel sampler 0 when reflection/build and current
material retention succeed. The sampler consumer's separate special-resource
branch remains a condition. It does not establish the current pixels.

A color copy alone is insufficient for the selected effect. The pixel
CTAB also declares `viewProjMatrix` at c171..c173,
`distortionRotMatrix` at c174..c176, `distortionParam` at c177,
`distortionNormalPower` at c178, `distortionModelCenter` at c179 and
`distortionPivot` at c180. Their current values are not established by
CTAB defaults. The other selected override types are `0x0D`, `0x0E`, `0x0F`,
`0x0A` and `0x08`. Their native value production is outside this section.
The unit also retains separate distortion-texture, color, matrix,
scheduling and attachment prerequisites. This qualifies the screen input
and one frame path, not those other runtime values or visible playback.
Reproduce the native intervals and original phase/configuration cells
with LLVM i386 disassembly and PE reads. Use the authenticated bank,
`tools/vfx_effect_body.py` and `tools/d3d9_shader_decode.py` for the
selected parameter, CTAB and token checks. No target process ran.

### Separate draw ordering of the two scheduled units

MEASURED. In the selected carrier above, both instance rows at
`0xC7530` and `0xC7578` have byte `+8 = 0xFF` and byte `+0x0E = 0`.
Under the retained `0x00BD192C..0x00BD194A` construction they share
extra draw-layer row N. The current row's effects on model submission
and on `screenMap` selection use different fields.

STATIC. `0x00BE873C..0x00BE8741` sets row `+1` from the descriptor's
byte `+4`. `0x00BE8771..0x00BE8779` sets row `+4` to the Boolean of
descriptor byte `+9`. For the standard EFF descriptor at `0x00FE5FD0`
these source bytes are 0 and 1. Unit draw construction reads row `+1`
at `0x00BCE284..0x00BCE291`, then reads signed row `+0` at
`0x00BCE2EB..0x00BCE2F2`. The extra row's `-1` takes the named EFF
lookup through `0x00C269F0` with `0x010BCF60`. A nonnegative result
updates the drawable's signed seven-bit layer at `0x00BCE32B ->
0x00C2DBD0`. `0x00C27A10` uses that field through `0x00C2DBF0` to
choose the layer at `0x00C27A85..0x00C27A93`. An unresolved name
leaves the preliminary layer value. Both draws require their own
allocation, registration and current layer enablement.

Fresh Qix tag construction `0x00BF74D0` initializes tag `+0x1A` to
`0x51` and tag float `+0x0C` to the file-backed `-1.0` at
`0x00F62F80`. On binding, `0x00BF70BC..0x00BF70C2` writes tag `+7`
from unit `+0xAA`, which `0x00BCE006..0x00BCE009` took from instance `+0x0E`.
`0x00BF70C8..0x00BF70D1` sets mask `0x02` in tag `+0x1A` when
row `+4` is nonzero. Thus the retained standard EFF row supplies
that mask to both fresh tags and both selected source priority bytes
are zero.

The standard EFF descriptor's sorting byte at `+5` is 7.
`0x00A5E199` reads that byte for layer setup. Its sorting
entry at `u32(0x012C4BFC+7*4) = 0x012C4BE4` specifies mode 0. With
the [standard layer setup](pram-packed-render-state.md#selected-static-background-cutout-and-collection-mode)
and a matching current layer, admitted tags reach `0x00C59480`.
Its set-mask branch requires scheduler byte `+0` nonzero. The ordinary
DrawManager path writes that byte at `0x00C29350..0x00C29356` before
collecting layer drawables. The alternate record at
`0x00C59615..0x00C59646` has an integer group, a float, a dword
`(0x2000 - schedulerOrdinal) | (u8(tag+7) << 13)` and the tag pointer.
This arm appends 16-byte records with `0x00C5AFE0`. The draw consumer
sorts them at `0x00C58485`, obtains the tag at `0x00C58D57` and calls
its slot 1 at `0x00C58FAB`. Its loop visits sorted records from the end
and subtracts `0x10` per entry at `0x00C5901D`.

The two schedule records specify the order of creation requests. The renderer obtains
its collection order separately. The collection helper reads each
admitted drawable's current `+0x2A4` through `0x00C2DC60`, selects a
bucket and prepends the drawable to its head through `0x00C59AD0 ->
0x00C2DC70`. `0x00C57FD0` scans those buckets and uses the next pointer
from `0x00C2DC80`. Actual draw-list membership, bucket values,
current tag fields, sorter state and the callback order of this pair
remain conditions. The two tick-zero schedule rows cannot by themselves
establish which renderer callback samples or updates the scene first.

### Selected material override inputs

MEASURED and STATIC. These observations use the executable, bank and selected
VEFF/VMDL identities above. Ghidra decompilation was checked against focused
LLVM disassembly and the file-backed instruction/data bytes. File offsets are
bank offsets. The selected element at `0xC7B20` points through `0xC7A50` to
these records. Their serialized keys associate with hint index
`(key >> 4) & 0xFF`. The root hint count at `0xC6A50 + 0x100` is 12,
with 32-byte rows at `0xC77EC`. Only the selected type-`0x0A` and
`0x0F` branches actually pass their signed keys to `0x00E3A930`,
at `0x00D863B6..0x00D863C3` and `0x00D86473..0x00D86480`.
Types `0x0D/0x0E` and `0x08` instead use the named stores below.

| Record | Type | Key | Selected hint name and size |
| --- | ---: | ---: | --- |
| `0xC7A94` | `0x0D` | `0x0030` | `fogParam`, 12 |
| `0xC7A9C` | `0x0E` | `0x0040` | `fogColor`, 16 |
| `0xC7AA4` | `0x0F` | `0x0050` | `depthOffSetWVPMatrix`, 64 |
| `0xC7AB0` | `0x0A` | `0x0060` | `textureMatrix0`, 64 |
| `0xC7AD4` | `0x08` | `0x0070` | `distortionParam`, 16 |

The hint name-to-metadata construction and shared store retain the
[texture-matrix lookup conditions](limsa-rain-presentation.md#drawresource-texture-matrix).
The binder's type-`0x0D` and `0x0E` branches at `0x00D863E6` and
`0x00D863D5` call `0x00BE32B0` and `0x00BD8380`, respectively. These
write through the named `fogParam` and `fogColor` metadata bytes initialized
at `0x00C13628..0x00C13673`. They use the current color-query result from
`0x00E39F80`, with their separate null/default branches. The serialized
records do not supply current fog values or the selected pixel distortion
constants.

The type-`0x0A` pivot at record `+0x10` is `(0.5, 0.5)`. Its selectors
at `+0x18`, `+0x1C` and `+0x20` are `(-3,0)`, `(4,0)` and `(3,1)`.
They choose unit-2 random graph B2 binding 0 and standard graph A4 binding 0
and A3 binding 1. Their modules are `RandomPolynomialFloat32X2`,
`StandardPolynomialFloat32` and `StandardPolynomialFloat32X2`. The first
two serialized bindings are constant `(0.5,0.5)` and `0`. The last has three
segments. The admitted `0x00D863AA -> 0x00D83990 -> 0x00D82A70`
branch builds the named `textureMatrix0` using the existing pivot/product
contract. Current sampled values and the separate override-callback branch
remain conditions.

The type-`0x0F` selector at `+4` is `(1,3)`, unit-2 graph A1 binding 3,
`StandardPolynomialFloat32X3`, whose serialized constant is `(0,0,0.1)`
with the final lane represented as binary32. At `0x00D863F7..0x00D86485`,
the binder scales the sampled XYZ by the current `0x00E3A770` result and
`0x00E3A7F0` result before `0x00D82E90` and the keyed store. The latter
getter reads the current single effect `+0x1C8`. The matrix helper reads the
current block at `0x01308520` and has a further branch on byte
`0x0137A824`. This selects a named depth-offset matrix producer, not a
fixed WVP or an admission of its current scalars.

#### Distortion package and conditional shared writes

STATIC. The type-`0x08` branch at `0x00D86182..0x00D861C8` prepares a
package through `0x00D84DC0 -> 0x00D846E0` and applies it through
`0x00BE3360` only when the helper returns success. `0x00D84DC0` scans
the current element's pointer array/count at `+0x20/+0x24` for type `0x0B`.
For a found record, `0x00D84DF2` calls `0x00D83080` and passes its result
to `0x00D846E0`. No matching record returns false at
`0x00D84E20..0x00D84E27`, suppressing package application. This differs
from a present type-`0x0B` whose texture-record result is null. That case
can enter the package routine with its two default dimension factors of 1. Let P be record `+4`, at file `0xC7AD8`. The following
pairs are the exact signed graph/binding selectors read by `0x00E3A0A0`.
A nonnegative graph index selects the standard list. A negative index selects
random graph `-index-1`. A current binding can select its alternate value
area using bit 0 of its byte `+0x1F`, as read at `0x00E3A0A0`.

| P offset | Selector | Unit-2 module and serialized binding shape | Package use |
| --- | --- | --- | --- |
| `+0x28` | `(3,2)` | A3, `StandardPolynomialFloat32X2`, constant `(0,0)` | First offset XY |
| `+0x2C` | `(4,0)` | A4, `StandardPolynomialFloat32`, constant `0` | Rotation angle |
| `+0x30` | `(5,0)` | A5, `StandardPolynomialFloat32`, constant `0` | Final `distortionParam` lane |
| `+0x34` | `(5,1)` | A5, `StandardPolynomialFloat32`, one degree-1 segment | First `distortionParam` lane |
| `+0x38` | `(5,2)` | A5, `StandardPolynomialFloat32`, constant `1` | Normal-power pair input |
| `+0x3C` | `(3,2)` | A3, `StandardPolynomialFloat32X2`, constant `(0,0)` | Pivot XY |

The graph shape is reproducible with `tools/vfx_emitter_body.py`'s
`unit_graphs` for unit 2 of the selected VEFF and the module names in
`config/vfx_effect_runtime.json`. Constants in the asset do not establish
that their current graph work or time is initialized.

`0x00D846E0` resolves the P texture reference only when flags at P `+0x14`
do not contain bit 1 and `0x00E3A650` returns a resource. The selected flags
are `0x10` and the reference is `4vM8Oruva_dis1`. Its unique VTEX carrier in
the identified bank is `[0x538D0,0x53984)`, 180 bytes, SHA-256
`74ca660d347b39d81e8698176f1ea242a0d3cceafd8d46ba8de2a205808fa07b`.
This differs from the VMDL's `34389ouv_dis0` reference. The carrier alone
does not establish an image, a current provider winner or a valid sampler.
The named sampler join is explicit. `0x00C11F5A/0x00C11FCF` resolve
`distortionMap` at `0x010D2560`, retaining pixel/vertex indices at shader
`+0x49/+0x4C`. `0x00C11FA4/0x00C12019` set the selected records' byte
`+8` to 1. With indices other than `0xFF`, `0x00BE35DC..0x00BE360A`
writes the package's `+0x3C` texture pointer to those records' first dword.
This supplies a direct T to the existing sampler consumer under retained
lookup, record and resource conditions, without establishing the current
`0x00E3A650` provider result.

If the resolved distortion texture is null, a nonnull model's virtual
`+0x40(0)` can supply the first material texture when its count byte `+0x48`
is nonzero.

Let X and Y be the sampled two-lane values at P `+0x28` and `+0x3C`,
R the sampled scalar at `+0x2C`, Z the scalar at `+0x30`, A the scalar at
`+0x34`, and N the scalar at `+0x38`. Let w and h each be 1 when the scene texture
record is null. Otherwise they are the reciprocal width and height queried
from its nonzero resource `+0x14`, or from the current renderer when that
resource is zero. Each dimension is converted as unsigned before its
reciprocal is stored in binary32 at `0x00D847B0..0x00D84808`. The routine
does not introduce a zero-dimension guard. File-backed float
`0x00F62FA0` is negative zero, so the offsets use subtraction from negative
zero, not subtraction from one. For finite sampled lanes and finite reciprocal dimensions, the package
supplies these writes in `0x00BE3360`, in the stated order:

| Named metadata | Value supplied to its current block |
| --- | --- |
| `distortionParam` | `(A, -X.x*w, -X.y*h, Z)` |
| `distortionPivot` | `(-Y.x*w, -Y.y*h, 0, 1)` |
| `distortionNormalPower` | `(f32(double(N)*0.009999999776482582), N, 0, 1)` |
| `distortionModelCenter` | Result of `0x00D83130` |
| `distortionRotMatrix` | Z rotation from `0x0042FEB0` using R |

The exact native operations subtract from the negative-zero constant and
round each subtraction to binary32, multiply its converted result by the
converted binary32 reciprocal in binary64, then round to binary32 at
`0x00D84857..0x00D848D6`, preserving the signed-zero behavior.
The normal-power scale is the binary64 constant at `0x00FBF9D0`.
`0x00BE3517..0x00BE35A5` forms the rotation with the existing cosine and
sine helpers, then passes its matrix through `0x00BBB990`.

Each named block write requires its metadata byte to differ from `0xFF`
and uses the current `0x0136E740` metadata/value areas. A separate write
at `0x00BE3490..0x00BE34E6` tests the `distortionScreenTexSize` byte
`0x0130869C` but uses `0x0130869B`, the `distortionNormalPower` index,
for its destination. When admitted, it writes `(w,h,0,1)` there after the
normal-power write. The reload of byte `0x0130869B` at `0x00BE348B`
and its reuse at `0x00BE34CA` confirm that distinction. This conditional
write must not be silently retargeted to the name tested by the guard.
Metadata construction, current shared-store order and later writers remain
conditions on the final shader value.

`0x00D83130` starts with `(0,0,0,1)`. With a nonnull supplied model it
calls that model's virtual `+0x70`, copies the returned vector and forces
W to 1. It then calls `0x00D81630`, which forms the supplied matrix product
with the current derived view/projection block, transforms the vector, and
scales all four output lanes by the binary32 reciprocal of the transformed
W. Its divide has no zero-W guard. The dirty-bit rebuilding and matrix
product order retain the [current matrix contract](vfx-model-material-values.md#matrix-and-system-producers).
No current model center, matrix or camera is supplied by the override record.

#### Pixel view/projection and skinning boundary

STATIC. The selected pixel `viewProjMatrix` input uses a separate producer.
Shader builder `0x00C11230` looks up `viewProjMatrix[0]` through `[3]`
at `0x00C11AF9..0x00C11B89` and retains their handles at shader `+0xA0`
through `0x00C11D09..0x00C11D23` and `0x00C11F0E..0x00C11F45`.
This is distinct from `pixworldViewMatrix[0..2]` at shader `+0x9C`.
In the normal branch of `0x00C10F80`, the call at `0x00C1121B`
passes final flag 1 to `0x00C10670`. With that flag and a nonzero
`+0xA0` array, `0x00C10AB0` obtains the current derived block through
`0x00BD8300`. Calls at `0x00C10B32`, `0x00C10B4D` and `0x00C10B68`
request its first three Float4s through the corresponding pixel handles.
A fourth request at `0x00C10B8A` requires a nonzero fourth handle. The
selected pixel CTAB consumes only the first three vectors at c171..c173.
The separate fast branch calls the same matrix routine with final flag 0
at `0x00C10FBA` and does not take this `+0xA0` branch. Current branch,
valid handles, current matrix storage and backend/cache conditions remain
required.

The selected VS CTAB declares `isSkining` at b0. The already established
[skinning Bool consumer](limsa-rain-presentation.md#selected-rain-shader-and-texture-inputs)
reads shader `+0x4E`, not a VMDL skinning default. `0x00C13990` allocates
a shader wrapper and invokes `0x00C0FAA0` on both successful allocation
branches before `0x00C0FCD0` and `0x00C123F0`. The constructor zeros
`+0x4E`. When its final flag is 1, initialization copies two 32-byte headers to
`+4..+0x43`, which does not cover it. This proves the fresh constructor value only. It does
not establish that the selected current shader still has that value at
`0x00C10FD1`, exclude alias writers, or establish the current fast branch.
The material and sampler contracts therefore do not yet admit a fixed b0,
an active graph age or an uninstrumented visible Foot Smoke draw.

### Selected sound-foot locator and conditional placement

MEASURED and STATIC. These observations use the executable and selected
SCB/ACB/VINS/LEAF/VEFF identities above. Ghidra decompilation was checked
against focused LLVM i386 disassembly and original PE data. File offsets
below are offsets in the authenticated resident bank. This qualifies the
selected names and conditional matrix readers, not an observed effect pose.

The ordinary request carries foot pair i>>1 independently of its side/name.
`0x00846050..0x0084607A` stores its low three bits in queue Q `+0x0C`
bits 5..7. After the qualified name lookup and wrapper return,
`0x00844780` calls `0x00843F40`. With a nonnull wrapper `+0xC8` result,
its virtual `+0x6C` supplies a cell whose nonzero pointee K receives those
bits in byte `K+9` low three bits at `0x00843F86..0x00843F97`.
RaptureEffectClip's surviving begin branch copies those bits to the returned
VFX actor's `+0x54` bits 9..11 at `0x0082ECC2..0x0082ECD8`.
The [conditional legacy factory](#legacy-effectclip-class-and-rapture-begin-qualifier)
and wrapper/context/actor readiness predicates remain necessary.

Both VINS single rows select `LeafMatrixCib` as declaration 0. Its eight-byte
control entries are at `0xC8318` and `0xC8BA8`, pointing to parameters at
`0xC8330` and `0xC8BC0`. The shared LEAF's matching entry at `0xC7E90`
points to `0xC7EB0`.

| Carrier | Element/locator bytes P `+0x2C/+0x2D` | Translation/rotation bytes P `+0x2E/+0x2F` | Signed P `+0x1C` |
| --- | --- | --- | ---: |
| First VINS | `0/0` | `0x10/0x10` | 30000 |
| Second VINS | `0/0` | `0x10/0x10` | 30000 |
| Shared LEAF | `0/0` | `0x10/0x10` | -5000 |

The first VINS root's locator table is at `0xC82C0`, with one eight-byte
row. Its payload-relative pointer names `EID_SE_FOOT_R` at `0xC8492`.
The second's table at `0xC8B50` similarly names `EID_SE_FOOT_L` at
`0xC8D22`. Both single rows select locator row 0 through the u16 at
`base + u32(row+0x18)`. The shared LEAF's locator row is empty.
The prefixes match sound-foot names, but that does not make the detector's
posed-element matrix the effect's matrix.

The [leaf constructor](vfx-leaf-matrix-scale.md#element-and-locator-bytes)
uses P `+0x2C/+0x2D` through `0x00E3A3E0/0x00E3A420` and stores the
resolved locator ID at N `+0x110`. BaseLeaf's successful object-ID header
construction at `0x00BDEE60 -> 0x00BDED10` maps the selected signed 16-bit
row index to its original locator table. The string reader
`0x00BDE370` returns the mapped slot's pointer when index is below its
retained count, otherwise null. `0x00BB3AB0` forwards through the current
data object's virtual `+0x38`. These are retained table/row conditions,
not a fallback guessed from the locator name.

#### Rapture actor adapter and sound-foot matrix

STATIC. For a retained RaptureVfxActor primary interface, table
`0x00FF54FC` slot `+0x50` selects `0x0080A390`. It forwards the string
to the secondary interface at object `+0x1C`, whose table `0x00FF543C`
slot `+0x4C` selects `0x0080A540`. This distinguishes the two interfaces.
The secondary receiver's `+0x34` is the bound actor at object `+0x50`.
`0x0080A540` passes the name, its current four-bit selector and current
three-bit pair to that actor's virtual `+0x168`. With the CharaActor table,
this reaches `0x0065D4C0 -> 0x00854F10` on actor `+0x143C`.
That resolver adds a pair suffix only to exact `EID_L_FOOT` or
`EID_R_FOOT` when pair is nonzero. It does not rewrite either selected
`EID_SE_FOOT` name. Normal guarded helper/model name resolution and the
resulting retained element ID remain required.

The corresponding primary matrix slot `+0x5C` selects `0x00B98C20`,
forwarding to secondary slot `+0x54`, `0x0080B270`. On its surviving
actor-relative branch that calls actor virtual `+0x174`, the CharaActor
target is `0x0065D4D0 -> 0x00855790`. Its established ID-table match
at indices 39/40 reaches `0x00855610`, as distinct from indices 1..8
and `0x008552D0`. Let A be the CharaActor cast result of the first actor lookup in
`0x0080B270`, from secondary `+0x3C`, equivalently primary `+0x58`.
The second lookup uses secondary `+0x40`, equivalently primary `+0x5C`.
`0x0080B2B9..0x0080B2D9` takes the actor-relative dispatch when either
lookup is nonnull. `0x008557A8` casts the first and `0x008557C2` casts the
second. The SE arm at `0x0085585B..0x00855864` passes those cast results
in their original order. A null first result can therefore reach that arm
when the second lookup succeeds, then take `0x00855610`'s identity return.
A is not unconditionally the actor retained at the VFX object's `+0x50`.
The current lookups, casts and alternate branches remain predicates. A
matching name does not establish those runtime inputs.

`0x00855610` does not read a posed foot matrix. With nonnull A it obtains
P through `0x0065D370` and a vector through `0x0065D3E0`. Each asks A's
virtual `+0x130` for G. A nonnull G supplies its vectors at `+0x140` and
`+0x150`, respectively. A null G supplies `(0,1,0,0)` for either getter.
Under the CharaActor table, the virtual target `0x007CD4E0` returns
A `+0x18`, the same ground-object coordinate used by the ordinary foot path.

For finite nondegenerate inputs, let n be G `+0x150` with W forced to
zero, and z=`(0,0,1,0)`. The instructions at
`0x008556A7..0x00855777` form r=normalize(n cross z), then write rows
r, n, r cross n and P to the output. The normalization helper
`0x007D8DC0` uses RSQRTPS with one refinement step for XYZ and preserves
W. The routine does not add a degenerate-axis fallback. It does not
replace P's Y with actor height or use the ordinary foot arm's posed axes.
For the ideal finite example n=`(0,1,0,0)`, r points along positive X
and row 2 points along positive Z, distinguishing the cross-product order.
With A null, `0x00855636..0x0085568C` returns the four identity rows.
The actual ground vectors and their preceding writers are separate inputs.

#### Basis refresh and child matrix boundary

The [LeafMatrixCib basis](vfx-leaf-matrix-scale.md#basis-0x00d5c0a0)
constructor calls the basis helper, and calc `0x00D5C9D0` calls the basis helper
again through `0x00D5C9EF`. It does not imply one matrix query per rendered
frame. With nonnegative N `+0x114`, the signed comparison at
`0x00D5C0BF..0x00D5C0F1` skips rebuilding once the current owner `+0xC4`
value is strictly greater. Equality still rebuilds. `0x00BB3BD0` is the
reader behind `0x00E3A210`. The skipped path still performs the final
N `+0x90` product at `0x00D5C98D`. Under a retained selected VINS parameter
this gives threshold 30000. The raw shared LEAF threshold is negative and
has no such skip. Which parameter survives current Leafins composition and
the current owner age must be established before applying either policy.

In the selected VEFF, unit 2's `MatrixLinkEx:MatrixLinkEx` control at
`0xC6C58` points to parameter `0xC7A00`, whose first two bytes are `0,4`.
Calc wrapper `0x00BA7220` forwards work and parameter to `0x00BA7030`.
The helper reads those two bytes, current links at work `+0x60..+0x6C`
and the current `0x00E39F40` matrix before `0x00BA9D30`. The latter
selects its mode-0 dispatcher with getter-backed G as the final provider
operand, after its conditional coordinate-dependent scale/angle/vector
preparation. The [matrix contracts](vfx-matrix-camera-modes.md#callers-and-operands)
own that preparation and the getter-backed storage limits. The already
qualified DrawResource links its matrix to this control. No identity
provider, fixed current axes or shortcut from a skeleton foot is implied.

The next surviving placement inputs are the current element-0 producer and
retained primary interface, actual ground vectors and their publication
before begin, effective Leafins parameter composition, root-matrix delivery
and current graph/coordinate values. These are independent of the selected
material producer and scene-texture contracts. No original process ran.

## Conditional foot owner construction and parameter composition

STATIC. The retained primary P acquired by the Rapture EffectClip start has a
concrete construction path for the CharaActor table, without proving the current
Single effect's element 0. RaptureActor construction stores `actor+0x9C` as
`&actor+0xA0` at `0x007CEFF2` and initializes that listener with table
`0x00FB7AF4`. Its virtual +4 selects `0x007CCA80`, which dispatches the
supplied nonnull actor's virtual +0xF8. The CharaActor table cell
`0x00FC0E2C` selects `0x007CD2C0`. That helper supplies the same actor to
`0x0080CD40` with the container at `actor+0xA4`. On successful allocation and
construction, `0x0080CDBA` binds P+0x50 to that actor. This qualifies the
previously traced `0x0082EB70` owner acquisition only while those current
listener and actor tables remain selected. It does not prove that an arbitrary
actor or replacement listener takes the same branch.

STATIC. The Single current element setter is `0x00BB6C70`. It requires Single
+0x1C bit 0, grows the slot array if needed, then calls `0x00BB5CC0` with
index, element pointer and rebuild flag 1. That helper removes the old element's
listener before storing the new pointer in Single+0xEC[index], attaches the new
listener when nonnull and rebuilds. The two secondary IEffect virtual +0x80
adapters `0x00B9BCC0` and `0x00B9CDF0` adjust by -0x204 and -0x21C and
reverse the two incoming operands before that call. Their interface is distinct
from the primary Single interface.

`0x0080A8E0` supplies a separate, concrete producer. After casting a created
IEffect back to the primary effect interface, it calls primary virtual +0x80
with index 0 and the GraphResource's embedded actor at +0x1C. That GraphResource
path is not yet joined to the selected Foot Smoke EffectClip. The EffectClip
start calls its listener virtual +4 at `0x00A16FC9`, after creation. The default
listener `0x00A06520` gets the resolved SCB actor's virtual +0x5C, requires a
nonnull returned actor and a nonnull actor virtual +0x138 result, reloads that
result and calls its virtual 0 with the IEffect. For the CharaActor table,
virtual +0x138 selects `0x00C4BAE0`, which reads actor+0x14. The current value,
concrete listener target and its link to Single element 0 remain unproved.
The alternative fallback used by `0x00BB3A70` also remains a current input.

STATIC. Raw VINS and LEAF parameters alone do not settle the effective runtime
LeafMatrixCib. BaseLeaf setup `0x00BDEEE0` calls virtual +0x58 when the parent
at +0xC is nonnull. The selected Data::Leafins table +0x58 selects
`0x00BDEE50`, which calls `0x00BDEA00`. The latter follows +0xC parents and
runs `0x00BDDE30` from oldest parent to current child. For a matching control
ID with a nonnull merge callback, the call passes the preceding parameter block
as operand 3 and the current child's block as operand 5. The LeafMatrixCib
callback at `0x00D5BCB0`, descriptor cell `0x0130FCE0`, copies signed +0x1C
and bytes +0x2E/+0x2F from operand 5 into the output at
`0x00D5BD27..0x00D5BD38`. Thus that admitted callback preserves the child
age and translation/rotation bytes, rather than choosing the parent's age.
The matching-descriptor fast return in `0x00BDF5C0` does not by itself prove
that earlier composition was skipped. The current parent chain, callback
success and eventual parameter block consumed by the selected Single remain
necessary before assigning either raw age to its running control.

Reproduce against the identified PE with i386 disassembly at
`0x007CEFEC..0x007CF00E`, `0x007CCA80..0x007CCA9A`, `0x007CD2C0`,
`0x0080CD40..0x0080CE00`, `0x0080A958..0x0080A98D`,
`0x00A16F99..0x00A16FCB`, `0x00A06520..0x00A0655F`,
`0x00BB5CC0`, `0x00BB6C70`, `0x00BDEEE0`, `0x00BDEA00`,
`0x00BDDE30` and `0x00D5BCB0`. Check the exact table cells above and the
ordered merge-call operands. These are static interface and composition rules.
No current element winner, current ground matrix, visible placement or original
execution is established.

#### Ground probe publication

The [controller constructor](chara-engine-samplers-and-light-inputs.md#common-actor-input-at-construction)
installs table `0x00FEE17C` and publishes its result at actor `+0x18`.
Its slot `+0x8C` supplies the conditional `0x007D8AF0` route, which calls
`0x007D8840` at `0x007D8C71` on the same controller.

The first query `0x007D5DF0`, called at `0x007D8924`, supplies the result
record at stack `+0x64`. Its successful path reads the hit through
`0x007D4130` using the surface record at G `+0x94`. When that material at
G `+0x9C` is 1 or 102, `0x007D8954..0x007D896D` copies the first
result's vectors at `+0/+0x10` into G `+0x140/+0x150`. The second query
`0x007D5D50` reuses the result record at `0x007D8974` after both copies.
Its successful material read at `0x007D8986` can replace the surface
record. A final material value alone leaves the provenance of the
ground vectors open.

The queries share `0x007D4CD0` and pass u16 values 1 and 2, respectively,
through `0x007D4DDF` to the descriptor used by `0x00A95240`. Its successful
copy of the first two result vectors is at `0x00A953A4/0x00A953AC`.
The separate actor adapters `0x0065D340` and `0x0065D3B0` obtain G through
virtual `+0x130` and write supplied vectors at `0x0065D35A` and
`0x0065D3CA`. Their current callers and alias writers remain open.
Direct constructor writes were checked around these fields. The initial
vectors for a nonnull G and the scheduler's realized sample remain open.

#### Primary query inputs and scheduling boundary

STATIC. The primary wrapper `0x007D5DF0` passes query word 1 and
filter index 0x1E to `0x007D4CD0` at `0x007D5E72`. Its two local
vectors have XYZ=(0,1,0) and (0,-30,0). The constants are binary32 1
at `0x00F54F70` and -30 at `0x00FEE2A8`. The shared helper keeps
controller G in EBX and actor C in EDI. It requires nonnull C and
the world virtual +0x40 result at `0x007D4D10/18`. At
`0x007D4D20..0x007D4D31`
it calls G virtual +0x74, loads that result's +0x2C and passes it to
`0x00AFA220`. Under the installed controller table, +0x74 selects
`0x008D5570`, reading G+4. Let p be the Float4 that this current
proxy-coordinate reader returns. Its backing and current values remain
inputs, separate from a posed foot or a network position.

`0x007D4D41..0x007D4D92` constructs descriptor D with two Float4s:
D+0 is p.xyz+(0,1,0), D+0x10 is p.xyz+(0,-30,0), and both W lanes
are forced to 1 after the binary32 additions. `0x00A95292..0x00A952DA`
subtracts the first from the second, computes its four-lane squared length
and square root, then normalizes that delta through `0x0062DFC0`.
Its distance is computed from the rounded endpoints. Ideal p=(0,0,0,1)
gives distance 31. The helper sets the direction W lane to zero at
`0x00A952EE` before calling the backend.

The filter input remains a table read. Actor virtual +0x13C, followed by
virtual +0x18 and +0x14, supplies Q at `0x007D4D97..0x007D4DA9`.
The helper requires nonnull Q and u32(Q). It passes u32(Q) and byte
0x1E to `0x00AF90C0` at `0x007D4DC4`. That reader obtains collection
R=u32(receiver+4), then returns u32(R+0x250+4*index) through its output.
The primary path copies this word unchanged to D+0x20. The
[retained RaptureWorld matrix](attribute-resource-and-scene-binding.md#character-group-index-and-collision-matrix)
has row 30=`0x00010002`. Applying that value here additionally requires
this current query collection to retain that constructed matrix.

D+0x24 receives the virtual +0x164 result of the current layout returned
by the global LayoutWorld's virtual +0x38 with argument 0. D+0x28 is
the supplied u16 query word 1, and D+0x2A/+0x2B are zero.
`0x00A95275..0x00A95280` uses D+0x24 in a layout lookup, requiring a
nonnull result. At `0x00A95301..0x00A95363`, the query forwards origin,
normalized delta, computed distance, D+0x20 and D+0x28 to the current
physics manager's +8 callback. Current layout and physics-manager
identity, accepted geometry and hit ordering remain conditions.

The helper checks the hit owner after a backend hit. Let S be the hit
object's virtual +0x9C result. At `0x00A953F6..0x00A9541C`, S must be
nonnull, and the virtual +4 of the object from S virtual +0x4C must
return 0xB. The object from S virtual +0xBC passes to `0x00A95F10`,
which returns that object when its own virtual +4 returns 0xB. Both
callee directions require valid objects for those calls. Once `0x00A95F10`
returns a nonnull pointer and the remaining virtual calls complete,
`0x00A95464` sets the success byte.
The existing publication requires that success and first material 1 or 102.
The second query begins after G+0x140/+0x150 have received the first hit.
Misses and other first materials bypass those two vector writes in this
method. The first material supplies this condition.

STATIC. Base controller construction `0x00A68CB0` registers its callback
when actor virtual +0x38 first returns a value other than 3 and a
second call returns a value other than 2. The initial priority
is 166, from `0x010935B0`, and the name is
`UPDATE_CHARACTER_CONTROLLER`, pointer cell `0x010935B4`.
Callback `0x00A68500` invokes current controller virtual +0x8C at
`0x00A6854C`, selecting `0x007D8AF0` under table `0x00FEE17C`.
Its admitted countdown branch calls the probe at `0x007D8C71`.
The ordinary foot detector instead runs from SceneThreadImpl callback
`0x004E9700` through `0x0060C170 -> 0x007C9000 -> 0x007D25D0 ->
0x007CDE40`, actor virtual +0x238 and `0x006679C0 -> 0x007D0FF0`.
The conditional common-dispatch order below bounds retained initial
memberships. Sample freshness, alternate writers and controller replacement
remain current inputs.

Reproduce from the identified PE with Ghidra CLI and LLVM i386 disassembly
of `0x007D5DF0`, `0x007D4CD0`, `0x00A95240`, `0x00AF90C0`,
`0x007D8840` and `0x00A68500`. Check the endpoint construction,
row-index argument, two category checks and publication-before-reprobe
ordering.

#### Second query and final material

STATIC. The outer route requires the current C virtual +0x13C result's
+0x78 pointer to be nonnull at `0x007D8880..0x007D889A`, before its
surface reset and queries. After the first-hit publication above, `0x007D8974` calls
`0x007D5D50` with the same controller G in ECX, actor C from EBX and
same result-record address. Its complete wrapper through `0x007D5DE9`
constructs the same two local offsets as the primary query, passes index
0x1E and supplies query word 2 at `0x007D5DA7` to `0x007D4CD0`.
The second query starts from the recomputed endpoints. The published
vectors are outputs of the first query.

The shared helper executes the
[primary input readers](#primary-query-inputs-and-scheduling-boundary)
again. It rereads G's proxy coordinate, actor C's current Q and the filter
word at index 30, plus the current layout input. Equal coordinates, table
pointers or table contents across the two calls require retained state.
The same endpoint arithmetic and current-object guards apply. D+0x28 is
now 2. At `0x00A95307/0x00A95333`, that u16 is copied unchanged into
the backend request, whose callback is obtained from current
`u32(0x01365B08)` virtual +0x1C and then returned object virtual +8
(`0x00A95344..0x00A95363`). The default backend filtering below is conditional on its retained
delegate and tables. Current hit ordering remains open. The matching ray
and filter index alone do not establish the same hit as word 1.

STATIC. The branch at `0x007D8979..0x007D897B` tests the second query's
AL result. On false, it skips the second surface reader. This includes a
backend miss or failure of the category/owner admission already described
for `0x00A95240`. A backend hit can overwrite the local result before
that admission fails. The caller still skips the reader in that case.
It does not copy those second result vectors to G+0x140/G+0x150.
The wrapper preserves AL through its ordinary cookie-check return.

On true, `0x007D897D..0x007D898E` invokes `0x007D4130` on the second
result and the same surface record G+0x94, then replaces G+0x130 with
that reader's EAX. Material replacement has its own guard. The reader's
hit+0x2C pointer must be nonnull, and its virtual +0x18 result must be
nonnull and differ from 4, as checked through the adjusted pointer at
`0x007D4156..0x007D415F`. The object at hit+0x2C must return nonzero
from virtual +0xBC, and the named `RaptureAttribute`
lookup must return nonnull with its reported byte size at least twice the
triangle index (`0x007D4135..0x007D4167`, `0x007D41E7..0x007D4220`).
With that admitted backing, `0x007D4228..0x007D422E` writes the word's
low seven bits to surface+8, which is G+0x9C. This write is independent
of the reader's later nonzero return. Its return can be zero after a
successful material write. Earlier surface fields can change before a
failed attribute lookup, so a failed material decode does not establish
that the entire surface record was preserved.

INFERRED from these ordered stores. In the admitted first-material 1/102
case, a false second query or a second reader that never reaches its
material write leaves that first material at G+0x9C. A successful second
material write replaces it, including when the new low-seven-bit value is
zero. Neither case changes the first vectors already published by this
method. The [ordinary Dust selector](#system-dust-effects-gate) reads the
then-current positive G+0x9C and applies its existing 102-to-101 remap.
That final material and the retained first vectors therefore have separate
provenance. Later writers, controller lifetime, the backend word-2
semantics and the retained update-order conditions remain inputs.

Reproduce with the identified PE using Ghidra CLI and contiguous LLVM
i386 disassembly of `0x007D5D50..0x007D5DE9`,
`0x007D8840..0x007D8994`, `0x007D4CD0..0x007D4E2E`,
`0x00A95240..0x00A9558C` and `0x007D4130..0x007D4290`.
Check both AL branches, the first-vector stores before the second call,
the reused surface pointer and the separate low-seven-bit write. The
normal cookie-check path at `0x009D20F4..0x009D20FE` leaves EAX intact.
No original process, current hit or final material was observed.

#### Default query backend and triangle mask

STATIC. The
[published default manager construction](bgchip-instance-resource-setup.md#separate-attribute-physics-path)
qualifies the following selected dispatch. `0x00A95350` calls global
`u32(0x01365B08)` virtual +0x1C. Its LayExternalObjectManager table
`0x010A8AC0` selects `0x00ABB960`, which loads its retained delegate from
interface+4 and tail-jumps delegate virtual +0x10. The constructed
LayExternalManagerConnector table `0x010A026C` selects `0x00A841B0`.
That helper calls `0x00A733C0`, reading global `0x0136568C`, and returns
that full object+4 when nonnull. Under LayPhysicsManager table
`0x0109EA3C`, the next virtual +8 call at `0x00A95363` selects
`0x00A73740`. Successful initialization, the same tables and retained
delegate/global objects qualify this route. The wrapper's setter
`0x00ABB900` can replace the delegate and its ownership bit.

STATIC. This selected backend reads global LayoutWorld virtual +0x5C at
`0x00A7374D..0x00A73758`, then the returned W's virtual +0x14 at
`0x00A7375A..0x00A73761`. The
[published world/provider construction](attribute-resource-and-scene-binding.md#native-body-registration)
identifies those results as W and O=u32(W+0x14). The load at
`0x00A73763` supplies X=u32(O) as the receiver of `0x00AF93D0`.
That helper loads collection Q=u32(X+4) at `0x00AF9429` before calling
`0x00B016E0`. The backend does not receive or retain actor C as a query
argument. The actor-derived filter reader is separate. CharaActor table
cell `0x00FC0E70` selects `0x0061FF10` for virtual +0x13C, reading C+0x40.
The backend call does not establish equality between that reader's current
collection and Q. Current world, actor context, tables and lifetimes remain
conditions.

STATIC. For nonzero query word m, `0x00A73768..0x00A73781` builds an
eight-byte filter F with u16 mask=m at +0, u16 comparison value 0 at +2
and u32 comparison mode 0 at +4. A zero query word instead supplies a null
filter. Both Foot Smoke words 1 and 2 take the nonnull branch. The call
at `0x00A737A1` forwards this filter, origin, direction, distance and group
mask to `0x00AF93D0`. It reaches the
[published single-result wrapper](attribute-resource-and-scene-binding.md#query-descriptor-construction)
`0x00B016E0`, which copies F to descriptor +0x24/+0x28 and sets its
optional-filter flag. `0x00B006B0` calls `0x00B0CA00` at `0x00B007C5`.

The single-result path retains the
[shape/group admission](attribute-resource-and-scene-binding.md#query-shape-flags-and-groups).
For shape byte +0x4A equal to 8, `0x00B0C970` calls the mesh reader
`0x00B0BE90` at `0x00B0C9C8`. That reader keeps the same F at
`0x00B0C423`. Its aggregate filter helper `0x00B0E7E0` returns a clear
low byte for this comparison mode/value, so the selected F does not reject
those aggregate summaries. The per-triangle gate at
`0x00B0C701..0x00B0C752` reads u16 at triangle base+8*index+6,
ANDs that word and F's comparison value with F's mask, and compares them
for equality when mode is zero. A false comparison advances past the
triangle before vertex expansion at `0x00B0C77E`.

INFERRED from those selected stores and branches. Word 1 requires
`(triangleWord & 1) == 0`. Word 2 requires `(triangleWord & 2) == 0`.
These are bits of the GBD triangle record's word +6, separate from the
`RaptureAttribute` word that later supplies material. Triangle words
0, 1, 2 and 3 respectively pass both masks, only mask 2, only mask 1,
and neither. Equal rays and group masks can therefore admit different
triangles. They do not guarantee different current hits.

STATIC. After its per-shape call returns, `0x00B0CBA1..0x00B0CBD3`
updates the retained candidate only when the returned distance is nonnegative
and strictly below the current limit. An equal distance does not replace it.
The loop's budget, shape traversal and the mesh reader's own accepted
result order still qualify the winner. This does not establish a nearest
triangle over all installed geometry or a current actor hit. Selected
geometry, transforms, group table, delegate/world lifetime and the later
category/attribute checks remain necessary.

Reproduce against the identified PE with the cited original table cells and
contiguous LLVM i386 disassembly of `0x00ABB900..0x00ABB930`,
`0x00ABB960..0x00ABB96A`, `0x00A841B0..0x00A841C0`,
`0x00A733C0..0x00A733C6`, `0x0061FF10..0x0061FF14`,
`0x00A73740..0x00A73805`,
`0x00AF93D0..0x00AF9465`, `0x00B016E0..0x00B0176E`,
`0x00B0CA00..0x00B0CC75`, `0x00B0C970..0x00B0C9FF`,
`0x00B0BE90..0x00B0C970` and `0x00B0E7E0..0x00B0E84B`.
Check the eight-byte filter through each call, both summary consumers,
the indexed triangle word and the strict candidate comparison. No original
process, current backend or accepted Foot Smoke hit was observed.

#### Ordinary mesh result reduction

STATIC. In the selected single-result route, `0x00B0CA00` supplies the
mesh-dispatch call at `0x00B0CB99` with capacity 1, record-all byte 0 and
wrap byte 1. The immediate pushes are at `0x00B0CB6D/6F/71`.
`0x00B0C970` admits shape byte +0x4A equal to 8 and forwards those
operands to `0x00B0BE90` at `0x00B0C9C8`. In the latter's frame,
capacity is `[EBP+0x1C]`, record-all is `[EBP+0x20]` and wrap is
`[EBP+0x24]`. The output rows have stride 0x20, with normal at +0,
triangle index at +0x10 and binary32 distance at +0x14.

The mesh reader obtains candidate distances from `0x00B0EF50` at
`0x00B0C7B2`. It stores the x87 result as binary32 under the current floating-point control
at `0x00B0C7B7`
and rejects a result below zero or unordered at `0x00B0C7C5..C9`.
For finite candidates, `0x00B0C7D3..0x00B0C815` maintains the lowest
rounded distance and only replaces the selected output when that value is
strictly below the previous selected limit. That limit starts as the
supplied maximum distance. Record-all zero takes the no-write branch at
`0x00B0C805` for an equal or farther candidate. A distance equal to the
supplied maximum therefore does not produce this selected output.

STATIC. After a selected output, `0x00B0C8C1..0x00B0C8D1` increments
the output count and next output index. With capacity 1, wrap 1 takes
`0x00B0C8E2`, resetting the next index to zero, rather than the separate
overflow/stop branch. The normal path then advances the packed triangle
cursor through `0x00A7C550` at `0x00B0C8F6` and continues its enclosing
walks. At `0x00B0C953..0x00B0C962`, a wrapped result sets the final count
to capacity and returns the saved row index. In this route the result is
row 0/count 1 after any selected hit, or index -1/count 0 without one.
The capacity of one does not stop after the first admitted triangle.

INFERRED for finite distances and normally completed traversal. This route
selects the smallest admitted binary32 distance strictly below the supplied
limit among the triangles actually visited. The first visited candidate at
that minimum is retained on a tie. A unique minimum is independent of
encounter order when the admitted candidate set is the same. This does not
establish that an arbitrary linear scan has the same candidate set or tie
winner as the native cursor. The outer per-shape strict comparison above
also retains its earlier candidate on equal distance.

STATIC. Triangle orientation is a separate input. The mesh reader loads
shape+0x70 at `0x00B0C567` and XORs the first three `MOVMSKPS` bits
at `0x00B0C592..0x00B0C5A5`. Thus it uses raw XYZ sign-bit parity,
including any negative-zero sign bits, without assigning current lane
values. `0x00A7CB20`, called at `0x00B0C77E`, expands three vertices
with W=1. Its stores at `0x00A7CB95`, `0x00A7CBC7` and `0x00A7CC05`
keep the middle vertex and swap the first/third positions when that parity
is 1. The intersection helper receives the separately transformed triangle
and its supplied tolerance at `0x00B0C799..0x00B0C7B2`.

The stored normal has another shape-flag branch. Shape byte +0x4B bit 0x20
selects `0x00B0C829..0x00B0C89D`, which can negate the normal when its
four-lane dot with the query direction is positive. The clear-bit branch at
`0x00B0C89F..0x00B0C8BE` stores the other computed normal directly.
This records the choice, not a current flag, transform or exact normal
approximation. Raw triangle masks, group/shape admission, orientation,
intersection tolerance and current transforms qualify every candidate.

The cursor starts with `0x00A7D940` at `0x00B0C5C3` and advances through
nested cell/block and packed-reference walks. Their coverage, order on
coincident triangles and exact intersection predicate remain separate from
the closed reduction above. No nearest-hit claim over all installed
geometry, current actor input or visible Foot Smoke follows from it.

Reproduce against the identified PE with contiguous LLVM i386 disassembly
of `0x00B0CA00..0x00B0CC75`, `0x00B0C970..0x00B0C9FF`,
`0x00B0BE90..0x00B0C970` and `0x00A7CB20..0x00A7CC10`.
Check the ordinary caller's three immediate operands, x87-to-binary32 store,
strict selection branch, wrap without early stop, output count/index and
raw sign-bit calculation. The intersection method `0x00B0EF50` remains outside this reduction contract.
No original process, current geometry or accepted triangle was observed.

#### Retained ordinary update order

STATIC. SceneThreadImpl construction `0x004EA870` supplies another ordinary
UpdateTask record B=T+0x490. At `0x004EA9F5..0x004EAA15` it calls
`0x004EC000` with bound receiver T, target `0x004E9700`, zero adjustment,
group u32(`0x01093588`)+1, name `UPDATE_AI_RAPTURE` at `0x00F92124`
and zero sublist. The original group cell is 144. The complete constructor
`[0x004EC000,0x004EC07F)` writes self-links, adapter `0x00A68EF0`,
receiver, target, adjustment, group, sublist and name at the same offsets as
the [framework record](action-queue-scheduler-handoff.md#constructed-record-and-group-membership).

Initialization `0x004E9E60`, at `0x004EA042..0x004EA074`, inserts this B
into the shared UpdateTask rings using its current +0x18/+0x1C. Under the
retained construction fields, the two records have these initial memberships.
L is the same nested global manager pointer defined by the linked contract.

| Record | Receiver and target | Group/sublist | Ring head |
| --- | --- | --- | --- |
| T+0x490 | T, `0x004E9700` | 145/0 | L+8+16*145 |
| G+0x28 | G, `0x00A68500` | 166/0 | L+8+16*166 |

The controller construction `0x00A68CB0` also writes adapter `0x00A68EF0`
and zero adjustment. Its enrollment retains the actor-type exclusions
above. Current membership follows the live ring linkage.

STATIC. The normal zero-AL
[framework dispatch](action-queue-scheduler-handoff.md#framework-callback-entry)
visits the inclusive group range 100..499 in ascending order. In the default
dispatch branch, `0x00A00E82` calls `0x00A4B200`, which tail-jumps the
record's adapter with its bound receiver and callable pair. Adapter
`0x00A68EF0` synchronously calls the recorded target at `0x00A68F02`.
The walker advances its group stride only at `0x00A00E9B`, after the
callback has returned and that group's work ring has emptied. Thus these
two enrolled records enter the same synchronous dispatch path. The profiling
alternative retains its separately published normal-return and record
preservation conditions.

INFERRED. On that normal dispatcher path, with both initial memberships
retained and visited, normal returns and unchanged receivers/tables, the
AI callback's admitted ordinary footfall precedes the group-166 controller
probe. If an earlier admitted primary probe has published its vectors on
the same current G, with no intervening overwrite, reset, replacement or
concurrent/reentrant mutation, the earlier retained sample is available to
that footfall. The group-166 refresh serves later work. Initial vectors,
probe success on each pass and effect admission remain open. Sample
authority requires the same current actor and controller objects.

STATIC. Controller helper `0x00A687D0` can change the actual membership.
After the actor virtual +0x38 exclusions for values 3 and 2, it relinks
G+0x28 to group 166+supplied offset with the current G+0x44 sublist.
The unlink/insert stores are at `0x00A68819..0x00A68832`. This complete
helper leaves the original group field at G+0x40. After a relink, current
membership and inclusion in the visited range depend on the actual ring. Removed records, other dispatcher branches and changed
sublist/owner state remain outside the initial-membership result.

Reproduce against the identified PE with contiguous i386 disassembly of
`0x004EA870..0x004EAA1A`, `0x004EC000..0x004EC07F`, the enrollment
excerpt `0x004EA042..0x004EA077`, `0x00A68CB0..0x00A68E18` and
`0x00A687D0..0x00A68839`. Check the original group/name cells,
`0x00A4B200..0x00A4B217`, `0x00A68EF0..0x00A68F05` and the
call-before-stride ordering in `0x00A00DD0..0x00A00EB0`. Preserve the
linked dispatcher guards.

## Selected Single construction actor provider

STATIC. The later `0x00A06520` notification is not the selected element setter.
For the CharaActor table, actor+0x14 is populated by virtual +0x118,
`0x00A5FCF0`. It first tests current virtual +0x138, allocates 0x3C bytes only
when that is null, calls `0x00A6BC40` with the actor and stores the returned
object+4 at `0x00A5FD57`. Allocation or construction failure stores zero.
The constructor retains the actor at primary +0xC and installs secondary
IVfxContainer table `0x0109DD50` at object+4. Its virtual 0,
`0x00A6BCC0`, gives IEffect virtual +0x84 the container primary address,
invokes IEffect +0x0C and retains the IEffect in a critical-section-protected
vector. It does not itself assign a Single element. Invocation of actor
virtual +0x118 and continued container lifetime remain separate conditions.

STATIC. The selected single instead has an element producer during
construction. `0x00B99E40` passes its creator as the final creation operand
through the VINS arm `0x00B97D30 -> 0x00BC0BA0 -> 0x00BDF6A0`.
The existing factory carries it through either accepted single kind into
`0x00BB6D20`. At `0x00BB7011..0x00BB7097`, that constructor obtains the
selected DataLeafins element count from virtual +0x24, allocates its table,
gets each element-info pointer from virtual +0x28 and calls the nonnull
creator's virtual +4 with that pointer and zero. It passes the returned
actor to `0x00BB5CC0(index, actor, 0)` at `0x00BB70E6`, before root-unit
construction and leaf control initialization. A null provider leaves the
slots null. A null returned actor is stored as null and does not prove a
usable element.

The CutLeaf constructed by `0x00A1C8A0` stores its scheduler at +0x14 and
selects table `0x01097864`. Its virtual +4 is `0x00A28960`. For an input
word without bit 30, the low 12 bits select the scheduler actor ordinal
through `0x00A1B730`. The high-bit alternative has additional scheduler and
actor predicates and is not the selected case below. For a resolved actor,
it queries `0x00A21680` with the byte-string `Leaf` at `0x01098714`,
then requires a nonnull result and its virtual +0x0C listener. The published
[operation lookup](uldah-halloween-material.md#initializer-operation-result)
can return a named entry or its configured fallback, so this query does not
prove a particular current operation or listener type. It calls that listener
+0x28 at `0x00A28A53`. If the current listener selects CutEffectListener table
`0x00FBE71C`, that slot is `0x00A06780`. That helper tests the resolved
SCB actor's virtual +0x5C, reloads it when nonnull and calls the second
returned actor's virtual +0x120. The separate null-return ProxyActor branch reads +0xE0
and is not equivalent to the CharaActor path.

MEASURED. In the authenticated VINS at file 0xC8010 and 0xC88A0, each
selected row maps exactly one element, source index 0. Their eight-byte
source entries are at 0xC82B8 and 0xC8B48. Both entries have length 4 and
point to a zero u32, at 0xC848E and 0xC8D1E respectively. Thus this provider
request selects scheduler actor ordinal 0 without the bit-30 alternative.
The shared LEAF has a zero-length element entry. This is distinct from its
selected locator string and from a nonempty VINS element-info value.

STATIC. CharaActor table cell `0x00FC0E54` selects `0x007CD4D0` for
virtual +0x120. It delegates to `0x0080BDE0` on actor+0xA4. For a nonempty
current container, that helper examines the last primary P and its +0x54
bit 1. If clear, it clears bit 2, sets bit 1 and returns that last P. If
already set, it returns the first primary instead. The fresh constructor
`0x0080A2B0` clears bit 1 with the mask at `0x0080A2EB` and the insertion
from `0x0080CDDB -> 0x00813050` appends the newly constructed primary.
These are current-container selection rules, not unconditional newest-owner
semantics. If the same actor and container remain current, the last primary
is the clip's retained P, its bit 1 is clear and the named listener remains
selected, this path supplies that P as Single element 0. A competing append,
previous selection, substituted listener or changed actor can break that join.

The resource fallback from `0x00BB3A70` is not this owner-selection path.
The base Data::Leaf +8 initially carries the context supplied by
`0x00BC2C40 -> 0x00BD7B40/0x00BD7AD0`. DataLeafins inherits that pointer.
Context construction `0x00BAD5D0` stores its manager at +0xBC. Manager
initialization `0x00BABC10` initially puts a BaseActor from `0x00BB8D30`
at manager+0x1C. This identifies the initial fallback object, not the current
winner or a substitution of the retained RaptureVfxActor. Current fields and
later writes still qualify fallback use.

Reproduce against the identified PE with the cited call intervals, the exact
table cells and the selected authenticated bank. Distinguish the
constructor's provider call from the later IVfxContainer notification. No
original process, current winner, current pose, emitter or visible Foot Smoke
was observed.

## Selected effective Cib age and modes

MEASURED. The authenticated VEFF root at file 0xC6A50 has an embedded
leaf declaration root at 0xC6AE4 and selected row at 0xC7728. Its control
ID -1 selects `MatrixLeaf`, signature `030000000000`, kind 256. The shared
LEAF and both selected VINS instead select `LeafMatrixCib`, the same
signature and kind 271, for ID -1. Their three declaration names, signatures,
revisions and ordered control IDs match between shared LEAF and VINS. The
VEFF control parameter is at 0xC77A0, shared Cib at 0xC7EB0 and the two VINS
Cib parameters at 0xC8330/0xC8BC0. These identities do not make the
VEFF MatrixLeaf parameter block a Cib parameter block.

STATIC. In the successful selected construction chain, `0x00BC2C40`
constructs the VEFF's base Data::Leaf with `0x00BD7B40`. The shared LEAF
builder `0x00BC9BB0 -> 0x00BD7BC0` supplies that base as parent. The VINS
builder `0x00BBFB10 -> 0x00BDF810` supplies the shared Data::Leaf as its
parent. The inherited +0xC chain therefore has these three levels when
those exact nonnull builder results remain selected.

The merge context initializer `0x00BCB4B0` sets its byte +0x1C by comparing
the parent descriptor pointer with the child descriptor pointer. Cib's
`0x00D5BCB0` refuses when that byte is zero. `0x00BDDE30` retains the
current child's parameter pointer when this callback returns false. For
successful direct registered-name resolution of the selected declarations,
the VEFF MatrixLeaf and shared Cib descriptors differ, so this first Cib
callback refuses and retains the raw shared Cib parameter. The next shared
Cib to VINS Cib comparison uses the same descriptor and admits the callback.
The ordered merge walk is the one established above, not a comparison of
just the serialized kind word.

For the admitted same-descriptor merge, Cib's age and translation/rotation
bytes come from the VINS child at `0x00D5BD27..0x00D5BD38`. Element and
locator bytes pass through `0x00BCB4F0/0x00BCB510` to DataLeafins virtual
+0x50/+0x54, `0x00BDE9A0/0x00BDE9D0`, then `0x00BDE620`.
The selected VINS element and locator entries have nonzero lengths 4 and 14.
Map construction `0x00BDED10` marks both occupied with flag 1. For such a
current child entry, `0x00BDE620` returns the child's supplied index before
its parent remapping branch. Both selected child indices are zero.

INFERRED from those authenticated inputs and static merge branches. With the
same direct module lookup, successful maps and admitted same-descriptor
callback, the effective Cib age is signed 30000 and the bytes at
+0x2C/+0x2D/+0x2E/+0x2F are 0/0/16/16. The shared raw age -5000 is
replaced. This does not declare the entire merged parameter block equal to
raw VINS. Other transform lanes pass through `0x00BCB890` and component
products and are outside this bounded field result.

STATIC. These parameters have a running-control consumer. After root-unit
creation, `0x00BB6D20` calls current DataLeafins virtual +0x58 and hands its
merged records to `0x00BCD7F0`. That walk matches each leaf control's signed
ID, then calls `0x00BDC760` with the matching parameter pointer. The latter
invokes the control descriptor's +0x98 callback with that pointer. Under the
selected Cib descriptor that callback is `0x00D5CA00`, which stores these
fields at N+0x114, N+0x118/N+0x11A and N+0x11C/N+0x11D. The descriptor
must be current in the constructed unit. The fresh unit-data build
`0x00BD3010` gathers names and signed IDs through `0x00BE7580` at `0x00BD302E`,
then calls `0x00BD2F00` at `0x00BD3046`. On a cache miss, its `0x00BD1C20 ->
0x00BD13B0` route resolves names and builds the replacement control/link records. The
same-descriptor VINS fast path inherits the parent's compiled unit through
`0x00BDF7F0` when its own +0x24 is null. Current cache hits, replacement
registrations and failed constructors remain separate admission conditions.

The owner selector also has a bounded single-entry case. Empty construction
`0x0080C720` initializes the container vector empty. If the same current
container has exactly one retained primary P after the admitted append,
`0x0080BDE0` returns P in both its first and last branches, regardless of
prior bit 1. This is a conditional identity result, not a claim that an
ordinary current actor always has one primary or that no competing mutation
occurs before its query.

Reproduce from the identified PE, selected bank identities and file offsets,
checking the descriptor comparison at `0x00BCB4B0`, Cib refusal/copy at
`0x00D5BCB0`, child-map early return at `0x00BDE620`, the parent builder
arguments and the final +0x98 dispatch. Preserve the current descriptor,
map, owner and lifetime conditions. No original process, visible pose or
active emitter was observed.

## Selected Cib transform lanes and constructed matrices

MEASURED. The authenticated shared LEAF and two VINS Cib parameters
identified above have XYZ=(0,0,0) at +0 and +0x10 and XYZ=(1,1,1) at
+0x20. All three have XYZ=(1,1,1) at +0x30. The shared parameter has
XYZ=(1,1,1) at +0x40 and byte +0x3C=2. Both VINS parameters have
XYZ=(0x3F333333,0x3F333333,0x3F333333), as binary32 bits, at +0x40
and byte +0x3C=4. The three +0x40 lanes are approximately 0.7.

STATIC. With the admitted same-descriptor callback above, the call at
`0x00D5BCF6` supplies parent, child and output triples to `0x00BCB890`.
That helper multiplies the +0x20 vectors at `0x00BCBB2B` and adds the
+0 vectors at `0x00BCBBDC`. It converts the two +0x10 triples through
`0x0062DDC0`, calls matrix product `0x0042EDB0` at `0x00BCBA35`, then
passes the resulting matrix to `0x00823740` at `0x00BCBAAC` and stores
that helper's returned vector as output +0x10. The helpers produce the merged
rotation triple. `0x0062DDC0` takes
[radians in X, Y, Z order](rotation-basis-and-camera-quake.md#euler-order), and
the composition of the other two helpers remains open.

The Cib callback separately multiplies parent and child +0x40 vectors at
`0x00D5BD9D` and +0x30 vectors at `0x00D5BE4D`. It copies child
byte +0x3C at `0x00D5BE9B..0x00D5BE9F`, after those products, and
copies child dword +0x0C at `0x00D5BEA2..0x00D5BEA5`. For the selected
shared/VINS merge, the resulting XYZ coefficients are therefore unit at
+0x30 and binary32 `0x3F333333` at +0x40, with flags byte 4.

STATIC. `0x00D5CA00` consumes the effective parameter. Its
[character-size factors](vfx-leaf-matrix-scale.md#size-factor) form each
coefficient lane f as `f * (s - 1) + 1`, with the documented intermediate
precision. The selected flags leave the optional bit-0 clamp and bit-1
size publication branches untaken. Bit 2 becomes node N+0x11E bit 0.
The resulting scale depends on the current size vector s.

The construction calls `0x0042FCF0` at `0x00D5D0B8` and copies all
64 returned bytes into N+0x90 at `0x00D5D0C1..0x00D5D11C`. The
[complete initializer](vfx-model-material-values.md#value-area-construction-reset-and-predefined-conditions)
produces the four identity rows. At `0x00D5D124..0x00D5D2E5`, the
routine multiplies parameter +0x20 by the +0x40-derived factor and
parameter +0 by the +0x30-derived factor. It passes the former vector
to the diagonal builder `0x00430350` at `0x00D5D345` and copies its
64-byte output to N+0x50. It passes parameter +0x10 to `0x0062DDC0`
at `0x00D5D3B8`, then transforms the four N+0x50 rows through that
returned matrix using `0x0042EC50` at `0x00D5D3D3/3ED/404/417`.
Finally `0x00D5D485..0x00D5D4B5` replaces row 3 with the separately
scaled translation XYZ and W=1. The subsequent `0x00D5D4DD` call
enters the already qualified Cib basis. These stores establish the
constructed matrix inputs, with current effective parameters, s and
successful helper completion as conditions. MatrixLinkEx output and
model draw admission remain open.

MEASURED. Installed `client/chara/pc/c001/skl/0001` has 54672 bytes and
SHA-256 `d90a756fc1cba6f03bb8dc102b367feb905b5e57a00d209ff4fccddaa17cd031`.
Its PWIB first RES starts at file 0x10, with payload base 0xB0 and six
directory rows. Row 1 names `cib\cibb\pc\info_c001`. Its typed entry
from RESOURCE_TYPE is `0x63696262` at file 0xD480. Its data starts at
file 0x13C8 with length 0x54 and SHA-256
`5119e83d55d97384fba85eccbf74461b2801168683f27ee744a0481211ba2401`.
Serialized byte 0 is 1, byte 3 is 0 and signed 16-bit lanes
+0x18/+0x1A are 300/300. The flag helper conditionally sets bit 7
of byte 3 in the current record.

The [Cibb pointer and flag contract](../actor/cibb-pointer-and-record-flag.md)
records the native `0x63696262` lookup and nominal resource route.
Joining that installed record to the actual Cibb-held node's +0x40
interface and virtual +4 result remains conditional on the actual factory,
node identity, backing and lifetime. The current size, ground vectors,
root/control matrices and owned effect occurrence remain render inputs.

Reproduce with the identified PE using contiguous i386 disassembly of
`0x00BCB890..0x00BCBC2E`, `0x00D5BCB0..0x00D5BEB1` and
`0x00D5CA00..0x00D5D4E8`. Check the selected parameter offsets and
installed skeleton's PWIB directory, RESOURCE_TYPE word and bounded row.

#### Controller, filter and backend collection profile

STATIC. The
[world-owned character constructor profile](action-queue-findvins-input.md#constructor-input-identity)
supplies container T to C+0x40, and its
[factory/provider route](attribute-resource-and-scene-binding.md#character-factory-and-world-provider)
supplies W to C+0x114, with u32(T+0xA0)=W. These are conditional
construction relations for the type-0x11 CharaActor factory. They do not
classify an arbitrary inherited getter result or identify the current player.

CharaActor slot 68, `0x007CD360`, uses C+0x114 virtual +0x14 at
`0x007CD3D1..0x007CD3DC` as the input to RaptureCharacterProxy
construction `0x007D4560`. Under the retained RaptureWorld table that
input is O=u32(W+0x14). The base proxy constructor `0x00A69E30`
stores O at proxy+0x24 and X=u32(O) at proxy+0x28, then clears
proxy+0x2C. At `0x007CD415..0x007CD419`, successful proxy and
controller allocations supply `(C,proxy)` to `0x007D49F0`.
Its base constructor `0x00A68CB0` stores proxy at G+4 and C at G+8.
The derived store at `0x007D4BC7` also writes C to G+0x1494.
Allocation, initialization and later retained fields remain conditions.
In particular, retaining X does not prove that proxy+0x2C is a usable
current coordinate body.

On the published admitted callback branch, `0x007D8C55..0x007D8C71`
loads G+0x1494 and passes it as the actor argument to `0x007D8840`.
That method forwards the same argument to both query wrappers at
`0x007D8924` and `0x007D8974`. Their compiler-mapped inputs are:

| Entry | ECX | Stack formals, in increasing address order |
| --- | --- | --- |
| `0x007D5DF0` / `0x007D5D50` | G | C, result pointer |
| `0x007D4CD0` | G | C, result pointer, query word, filter index, upper-offset pointer, lower-offset pointer |

The primary call at `0x007D5E72` supplies query word 1 and filter index
30. The second call at `0x007D5DD2` supplies word 2 and the same index.
The helper reads the word as u16 from `[EBP+0x10]` at `0x007D4DDF`
and the index as u8 from `[EBP+0x14]` at `0x007D4DB6`.
The offset pointers are `[EBP+0x18]` and `[EBP+0x1C]`.
The fixed index 30 is separate from the controller body's group 6, 7 or
31 used by the other
[character query](attribute-resource-and-scene-binding.md#character-group-index-and-collision-matrix).

STATIC. On the retained world-owned profile, the primary filter chain is:

| Call or read | Original cell or instruction | Result |
| --- | --- | --- |
| C virtual +0x13C | `0x00FC0E70 -> 0x0061FF10` | T=u32(C+0x40) |
| T virtual +0x18 | `0x00FE8AD4 -> 0x007C8FF0` | Wa=u32(T+0xA0) |
| Wa virtual +0x14 | `0x00FB6F58 -> 0x00C4BAE0` | Oa=u32(Wa+0x14) |
| Pointer load before `0x00AF90C0` | `0x007D4DAF` | Xa=u32(Oa) |
| Filter reader | `0x00AF90C5..0x00AF90D3` | Qa=u32(Xa+4), row=u32(Qa+0x250+4*index) |

The helper requires nonzero Oa and Xa before the filter read. This does
not add null checks for each preceding virtual-call receiver or for Qa.
For index 30, the row address is Qa+0x2C8.

The [default backend](#default-query-backend-and-triangle-mask) obtains
Wb from the global LayoutWorld's virtual +0x5C. Under table
`0x010A3044`, cell `0x010A30A0` selects `0x00657330`, reading
the LayoutWorld interface+0x2C. It then obtains Ob=u32(Wb+0x14),
Xb=u32(Ob) and Qb=u32(Xb+4). The
[native body registration](attribute-resource-and-scene-binding.md#native-body-registration)
owns the startup tuple that publishes a SceneThread world to this
LayoutWorld field.

INFERRED. If C retains the container of that same published world, the
listed tables remain installed and the O/X/Q fields remain unchanged
across the two reads, then Wa=Wb and Qa=Qb. The actor filter and the
backend query use the same constructed collection on that profile.
This does not follow merely from equal row values. The constructed
row-30 value `0x00010002` applies only while that matrix remains retained.
Current container/world identity and lifetime, proxy coordinate body,
scheduling, layout admission, shape/triangle gates and the separate
[category-0x0B owner checks](attribute-resource-and-scene-binding.md#placed-instance-returned-as-query-owner)
still qualify a ground sample. No current player, contact or visible effect
is established.

Reproduce using the identified PE, original cells above and contiguous LLVM
i386 disassembly of `0x007CD360..0x007CD442`,
`0x007D4560..0x007D45E6`, `0x00A69E30..0x00A69E88`,
`0x00A68CB0..0x00A68D38`, `0x007D49F0..0x007D4C5A`,
`0x007D8AF0..0x007D8C76`, `0x007D8840..0x007D8994`,
`0x007D5D50..0x007D5DE9`, `0x007D5DF0..0x007D5E89`,
`0x007D4CD0..0x007D4E2E`, `0x00AF90C0..0x00AF90D8`,
`0x0061FF10..0x0061FF14`, `0x007C8FF0..0x007C8FF7`,
`0x00C4BAE0..0x00C4BAE4` and `0x00657330..0x00657334`.
Check constructor argument order, both actor forwards, the two low-width
reads and the distinct Wa/Wb sources. No original process ran.

#### Proxy coordinate body construction and readback

STATIC. The [controller construction profile](#controller-filter-and-backend-collection-profile)
leaves P+0x2C zero, where P=u32(G+4) is the retained proxy.
The [character activation route](attribute-resource-and-scene-binding.md#group-flag-setters)
provides a concrete producer. `0x00664890` calls character virtual
+0x110 at `0x00664981`, checks the returned G for zero, then calls
G virtual +0x0C at `0x00664990`. Under table `0x00FEE17C`, cell
`0x00FEE188` selects `0x007D5B00`.

That method obtains C through G virtual +0x70. Cell `0x00FEE1EC`
selects `0x007143E0`, reading G+8. It requires C virtual +0x11C
to return nonzero at `0x007D5B2E..0x007D5B32`. Under the retained
CharaActor table, cell `0x00FC0E50 -> 0x00CB1C80` reads C+0x0C.
The admitted branch calls `0x00A681C0` at `0x007D5BDF`.
That helper replaces ECX=G with P=u32(G+4) at `0x00A6820C`
and calls `0x00A692B0` at `0x00A6825F`.

STATIC. With an existing P+0x2C, `0x00A692D1..0x00A692E7`
requests its virtual +0 deletion with argument 1, then clears P+0x2C
and P+0x20. The construction branch requests 0x48 bytes and passes
Xc=u32(u32(P+0x24)) to `0x00AFA070` at `0x00A69310`.
It rereads the context through retained P+0x24 rather than using the
proxy's cached P+0x28. Store `0x00A69325` publishes the returned native
body N at P+0x2C. This is a conditional nonzero producer after successful
allocation and normal constructor return. There is no immediate nonnull-N
guard between that store and the shape construction call at `0x00A6935A`.

The [native body constructor](attribute-resource-and-scene-binding.md#native-body-registration)
stores Xc at N+8 and Qc=u32(Xc+4) at N+0x0C, and registers its
0x70-stride body record. Its stores at `0x00AFA11F..0x00AFA130`
initialize the first two record Float4s to `(0,0,0,1)`, read from
`0x00FBF760`. This is constructor state, not a sampled ground position.
The later `0x00A693B5 -> 0x00AFC700` transform call uses the shape
returned by `0x00AFC1C0`, writing its separate 0x90-stride record.
That shape transform is not the first Float4 of N's body record.

STATIC. Activation also supplies a subsequent body-coordinate write.
Before creating G, `0x006648DD..0x00664965` saves a Float4: it reads
C virtual +0x88 when C virtual +0x2EC returns nonzero, otherwise
C+0x11F0..+0x11FC. After the G+0x0C call and intervening setup calls,
`0x006649BE..0x00664A04` supplies that saved value by pointer to G
virtual +0x24. The G+0x0C Boolean return is not tested on this route.
Normal returns and retention of G/P/N and their tables remain conditions.

| Selected dispatch | Effect |
| --- | --- |
| G+0x24, `0x00FEE1A0 -> 0x00A67FD0` | Sets G+0x0C=3, copies the supplied Float4 to G+0x10 and calls G virtual +0x28 |
| G+0x28, `0x00FEE1A4 -> 0x00A68000` | Mode 3 passes G+0x10 to G virtual +0x88 |
| G+0x88, `0x00FEE204 -> 0x00A680D0` | Tail-dispatches P virtual +8 |
| P+8, `0x00FEE218 -> 0x007D8E90` | With P+0x2C nonzero, tail-dispatches N to `0x00AFA160` |

`0x00AFA160` writes the supplied XYZ and forces W=1 at
`0x00AFA18D`, then clears body record word +0x64. Its record address is
u32(u32(N+0x14)) + 0x70*u32(N+0x10). The primary Foot helper reads
P through G virtual +0x74, cell `0x00FEE1F0 -> 0x008D5570`, then
loads N=u32(P+0x2C) at `0x007D4D2E`. Its `0x00AFA220` call copies the
first Float4 from that same record at `0x00AFA234..0x00AFA237`.
Thus the checked activation write can supply the later query's coordinate
input while the same N and record value remain retained.

The checked Rapture proxy destructor `0x007D45F0 -> 0x00A69E90`
also requests deletion of a nonnull P+0x2C and clears that field at
`0x00A69ECA`. Other replacement writers and lifetime changes are not
excluded. Matching Qc to the filter/backend collections still requires the
retained world and field relations of the preceding profile across body
construction and query. No current coordinate, network-position equality,
frame freshness, accepted Attribute hit, sampled material or visible effect
is established by the constructor or this initial placement request.

Reproduce with the identified PE, the listed table cells and contiguous LLVM
i386 disassembly of `0x00664890..0x00664A06`,
`0x007D5B00..0x007D5C29`, `0x00A681C0..0x00A6826A`,
`0x00A692B0..0x00A693EF`, `0x00AFA070..0x00AFA158`,
`0x00AFC1C0..0x00AFC23F`, `0x00AFC700..0x00AFC73B`,
`0x00A67FD0..0x00A68060`, `0x00A680D0..0x00A680DA`,
`0x007D8E90..0x007D8E9F`, `0x00AFA160..0x00AFA1A8`,
`0x00AFA220..0x00AFA240`, `0x007D45F0..0x007D4638`
and `0x00A69E90..0x00A69EF8`. Check the context reread, proxy-pointer
store, captured activation input, separate body/shape records and the direct
readback. Ghidra CLI supplied focused leads. No original process ran.

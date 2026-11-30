# Work arrays of nesting members

A work declaration can make an array whose elements are nested work objects.
The third operand of such an element gives its capacity in bytes, and each
element takes its own field layout through `_nesting`. The shipped
`CompanyGroup` and `RetainerGroup` classes declare their member tables this way
inside the `_onInit` chain. This page records the declaration, the native
layout, the storage an unwritten numeric leaf reads, the construction of a
group control, and the route of a group name into text row 33626.

One link is not established: that a control returned by a later getter carries
the declarations `_onInit` made. See [Open](#open). The declaration storage
statements below hold for a control that carries them.

Labels: STATIC means read from instructions or data in the pinned executable.
LEAD means read from decompiled output only. SHIPPED means read from installed
script bytecode or sheet data. MEASURED means counted from a tracked capture
study. INFERRED is a reading that joins these, with the join stated.

## Inputs

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, 1.23b `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000`. Addresses below are VAs |
| Native tools | ghidra-cli 0.2.2 over Ghidra 12.1.4. Each instruction listing was compared with the file bytes through the PE section table. Capstone 5.0.7 read the ranges `0x006C611E..0x006C6190` and `0x006C4AE5..0x006C4B08`. Table cells and RTTI names are file reads |

The scripts below were decoded with
`xivl-client-scripts:tools/retail_script.py` and its vendored unluac. Each
decompiled output has the SHA-256 of its row in
`xivl-client-scripts:manifests/scripts.json` at commit
`318bdde9b757326fbe44902d2d94e7fcfd33782c`.

| Decoded path | File under `client/script/3svpu/` | Bytes | SHA-256 |
|---|---|---:|---|
| `group/groupbaseclass` | `3svpu89r57y9rr.le.lpb` | 823 | `59e9ef4b0d50f61e94beb95301b8f1fcb34b6ff16c01f8f7bf66e953aa0aafe6` |
| `group/communitygroup/communitygroupbaseclass` | `7vxxpw1ql3svpu/7vxxpw1ql3svpu89r57y9rr.le.lpb` | 530 | `806c8b3fd3ee2d4aee5312bdce6a9c4fba5b0beee5b2e6ed9e26dc892820e85f` |
| `group/communitygroup/companygroup` | `7vxxpw1ql3svpu/7vxu9wl3svpu.le.lpb` | 4477 | `d4a2402ce8e687848e10ccf3dc5d1a1a03daedafab3886f760764173e23b0b4c` |
| `group/communitygroup/retainergroup` | `7vxxpw1ql3svpu/s5q91w5s3svpu.le.lpb` | 4257 | `c8b76bb14a8a03c7bbece7882d3ade8a21f7c88927308778b29058e33d9acb1e` |

## Declarations

SHIPPED. `GroupBaseClass._onInit` calls the superclass `_onInit`, assigns
`_assignForChild` lists to `groupWork._temp` and `groupWork._sync`, and calls
`self:init()`. `CommunityGroupBaseClass.init` does the same for
`communityGroupWork` and calls `self:initAsCommunityGroup()`. These two bodies
and the two declaring bodies contain no yield call of their own.

Both declaring classes assign `work._sync`. N is the result of
`self:_getProperty(0)`. A later loop assigns `_nesting` to each element
`work._memberSave[i]` for `i` from 1 to N.

| Class | `work._sync` entries | Element fields, in order |
|---|---|---|
| `CompanyGroup` | `_globalSave`, `nesting`, 32. `_memberSave`, `array`, N, `nesting`, 1 | `rank` `integer8` |
| `RetainerGroup` | `_memberSave`, `array`, N, `nesting`, 6 | `cdIDOffset` `integer16`, `placeName` `integer16`, `conditions` `integer8`, `level` `integer8` |

`CompanyGroup` also assigns `work._globalSave._nesting` with `master` `member`,
`crestIcon` `array` 4 `integer16` and `rank` `integer8`. It tags the
`_globalSave` fields and `work._memberSave[*].rank`, and then calls
`_bindWorkNestingArray`. The
[bootstrap chunk](lua-bootstrap-chunks.md) owns that function. The declared
element fields total 1 and 6 bytes, which matches the element operands.

## Native layout

### Operand

STATIC. The array element factory `0x00D26030` reads item 5 of the entry
(`PUSH 5` at `0x00D2605B`), converts it to an integer, passes it to
constructor `0x00D23DA0` and installs vtable `0x0110F974`
(`0x00D260AA`). The constructor stores it at `+0x10`
(`0x00D23DDE..0x00D23DEC`). The registration at `0x00D26306..0x00D2631B` binds
the factory to the name that `0x00D21510` builds from the pointer at
`0x0130D848`, the string `nesting`.

Width slot 3, `0x00D25960`, returns `+0x10` times 8. So the operand counts
bytes and the width counts bits. The array width `0x00D259E0` passes the count
at `+0x10` to a multiplication over the child's width slot.

The array factory also hands its count to the element factory. It reads item 3
(`0x00D244D8..0x00D244EB`), wraps it, and passes it as argument 5 of the
dispatcher `0x00D25D20` (`0x00D2453A..0x00D2456A`). The dispatcher forwards its
eight arguments in order to the matched factory
(`0x00D25D76..0x00D25D9D`). `0x00D26030` pushes its argument 5 as the last
constructor argument (`0x00D26098`), and the constructor stores the value it
points to at `+0x14` (`0x00D23DF7`).

### Element records

STATIC. Declaration slot 4 of the element, `0x00D23E30`, compares `+0x14` with
the sentinel at `0x0130D788`. The sentinel arm makes one record. Otherwise the
loop `0x00D23F86..0x00D24069` runs for `i` from 0 to count minus 1:

| Step | Sites |
|---|---|
| Passes `i + 1` to `0x00D1A620`, which decrements a positive value, so the index cell holds `i` | `0x00D23F90..0x00D23F9B` |
| Computes the capacity in bits, `+0x10` times 8 | `0x00D23EA2..0x00D23EC1` |
| Computes the origin as the descriptor start plus `i` times that stride | `0x00D258E0` multiply and `0x00D1F520` add, called at `0x00D23FC2` and `0x00D23FDD` |
| Calls virtual `+0x74`, here `0x00D236E0` to `0x00D20FD0` to the record constructor `0x00D1C100` with flag 1 | `0x00D2400A` |
| Appends the record to the vector at descriptor `+0x18` | `0x00D2404B` |

The record holds its origin at `+0x40`, its capacity at `+0x44` and the flag at
`+0x4E`. The constructor sets the index word `+0x4C` to the value at
`0x0130D420`, whose low word is `0xFFFE`.

### Element read

STATIC. The array `__index` `0x00D2E0A0` admits a key from 1 through the count
at `+0x58`. Another key takes the arm at `0x00D2E14E`, which calls
`0x00CF33A0`, the call the work readers use to push nil. An admitted key passes
through `0x00D1A620`, so the child reader slot `+0x1C` receives the key minus 1
(`0x00D2E101..0x00D2E12B`). The element reader `0x00D217D0` takes vector entry
0 for the sentinel index at `0x0130D78C` and entry `index` otherwise
(`0x00D21854..0x00D21879`).

The push `0x00D20A40` looks up a cached value keyed by the record pointer and
creates a userdata with the nested metatable `0x00D207A0` when that value is
nil. INFERRED: repeated reads of one element give one object, and Lua element
`i` is native element `i - 1`.

### Element `_nesting`

STATIC. The nested `__newindex` `0x00D2F600` reaches `0x00D1C810`. A declared
field is written first. Otherwise the key is compared with `_nesting` when
byte `+0x4E` is set. For that key, `0x00D1C948..0x00D1C953` calls
`0x00CF3760` on the value. That helper returns true only when the Lua type is
0, nil (`0x00CF3768..0x00CF3774`).

| Value | Sites | Observed effect |
|---|---|---|
| nil | `0x00D1C959..0x00D1C9EA` | When a layout exists, calls `0x00D1D910` and `0x00D16120(0)`. Calls `0x00D12760` and exits. No declaration walker runs |
| not nil | `0x00D1C9EF..0x00D1CA4A` | Allocates `0x14` bytes, installs them through `0x00D16120` and calls the declaration walker `0x00D1E0F0` with the origin at record `+0x40` |

So each element declares its own layout, with offsets that start at the element
origin. The [nested member contract](widget-work-members.md#nested-members)
owns the read of `_nesting`. Whether a second non-nil assignment releases an
earlier layout is not established.

## Storage read by an unwritten numeric leaf

These are storage statements for a record that has a Group `SharedWork`
backing. They say which bytes a reader reaches and how those bytes were filled.

STATIC index route. When the flag that `0x00D11AA0` returns is set
(`0x00D1D83D`), the layout walker `0x00D1D830` calls `0x00D12330` for each
declared name and calls descriptor slot `+0x58` unless the answer is `0xFFFE`
(`0x00D1D8CF..0x00D1D8E8`). LEAD: the flag reports a `SharedWork` backing,
and `0x00D12330` answers `0xFFFF` for the global
tables, 0 for the member tables and `0xFFFE` for other names. For the nesting
element, slot `+0x58` is `0x00D23650`. A scalar record takes the passed index.
Element `i` of an array takes `i`
(`0x00D2367F` and `0x00D2368C..0x00D236C6`, through `0x00D1C0F0`). For a record
with byte `+0x4E` set, the nested `__index` passes `+0x4C` to `0x00D11B60`
before the leaf reader (`0x00D1C30E..0x00D1C33D`). That call reaches
container slot `+0x34` (`0x00CCB9F3..0x00CCBA03`), and container body
`0x00CFD2B0` jumps to access slot 9. For `SharedSyncAccess` that slot is
`0x00CFEBE0`, which stores the word at access `+0x0C`. LEAD: the integer8
reader `0x00D28D10` reaches the access read through `0x00D11C70`,
`0x00CE4550`, `0x00CCB430` and container read `0x00CFD4E0`.

STATIC read. `0x00CFCF00`, access slot 2, tests the stored word. For a value
other than `0xFFFE` it calls access slot 11 and, on true, slot 12. The
[SyncWriter page](../net/sync-writer.md#shared-sync-staging) joins those slots
to Group `SharedWork` slots 21 and 24. Otherwise it copies from a byte vector
of its own.

| Arm | Zero fill | Applies to |
|---|---|---|
| `SharedWork` slot 24, `0x006C9A30` | `0x006C97A0` selects the record by position in the member vector at payload `+0x84` through `0x006C8AC0`, then reaches `0x006C49B0`, which grows record buffers with fill 0 (`0x006C49CB..0x006C49D0` and `0x006C49F0..0x006C49F3`) | A member index that slot 21 reports as covered |
| Local byte vector | Allocation `0x00CFE5F0` passes fill 0 on its null provider arm (`0x00CFE62A`). See the [storage contract](https://github.com/XIVLegacy/xivl-client-structs/blob/91bc906a46aba2c394b2c0ce24a7ee1e4a7fffcb/docs/work-binder-native-contract.md) | The `0xFFFE` index and every case slot 21 rejects |

Slot 21, `0x006C2E20`, returns false for index `0xFFFF`
(`0x006C2E27..0x006C2E33`). So a `_globalSave` leaf takes the local vector.

INFERRED: an unwritten numeric leaf of an element whose position exists in the
member vector reads storage that holds zero, in either arm. So does an
unwritten `_globalSave` numeric leaf. This covers `rank`, `cdIDOffset`,
`placeName`, `conditions`, `level` and `crestIcon`. It also places element `i`
with the member at position `i` of the vector on the `SharedWork` arm.

Limits: the caller that fills the coverage tables behind slot 21 was not
traced. For a position past the member vector, `0x006C8AC0` returns 0 and
slot 24 copies nothing, so the result is not established. The integer8 reader
`0x00D28D10` pushes nil when no storage is installed
(`0x00D28D18..0x00D28D21`). The `member` leaf `master` is not covered.

## Group control construction

### Class require

STATIC. Before the add path runs, `0x006CDD20` takes the kind of each side of
the front request pair through payload virtual `+4` and calls `0x006C1870`
(`0x006CDD75` and `0x006CDDBE`), which returns the `_group` node plus `0x3C`.
It copies that string to the processor at `+0x40` or `+0x94`. For a pending
side it sets busy byte `+0xEA` and calls `0x00CC76F0` (`0x006CDDED` and
`0x006CDE0C`). LEAD: completion `0x006CDE30` requests the second stored string
after the first, and with both completion bytes set calls `0x006CDA80`.

`0x00CC76F0` jumps to `0x00CD7DA0`, the
[deferred require route](../actor/zone-initialization-inputs.md). The string at
node `+0x3C` is identified on the
[group control name page](group-control-name-selection.md). INFERRED: the
class of the kind's `_group` row is required before the control is built. That
the require succeeds, and its exact module text, are not established.

### Order

STATIC. `0x006CDA80` reaches `0x006CD8E0` (`0x006CDCC1`). Inside it,
`0x006DB050` (`0x006CDA2E`) passes the new payload to the registry upsert
`0x006CBAC0` (`0x006DB0AB`, and `0x006DB148` for the second slot) before the
delivery call `0x006DB9A0` (`0x006CDA49`). `0x006DB1D0` and `0x006DACD0` run
between them. So the payload is in the registry before its control is built,
and both slots of a two slot pair are upserted before the first add.

`0x006DB9A0` handles two slots (`0x006DB9C9..0x006DBA2E`):

| New payload | Old payload | Call |
|---|---|---|
| present | absent | add `0x006CBC90` (`0x006DB9EE` and `0x006DBA2E`, its two direct callers) |
| present | present | update `0x006CD7D0` |
| absent | present | removal `0x006C04E0` |

`0x006CBC90` builds a `0x48` byte `SharedWork` through `0x006CB4C0` when a
`_group` node dword at `+0x14`, `+0x18`, `+0x1C` or `+0x20` is positive
(`0x006CBD02..0x006CBD35`). On both arms it calls `0x006C8CF0`
(`0x006CBD6A`). `0x006C8CF0` builds the Group `WorkSync` at payload `+0xA0`
(`0x006C8D45`) and the operator at payload `+0x9C`
(`0x006C8D6F..0x006C8D8F`), then calls `0x006F6D60` (`0x006C8DE6`). Each of
`0x006C8CF0` and `0x006F6D60` has that one direct caller. No kind literal or
self membership test appears on the cited instructions of this path. Computed
calls and earlier admission tests are outside that statement.

`0x006F6D60` builds the control through `0x006E2510` (`0x006F6DCF`) and invokes
the method named by the string at `0x00FD48B8`, `_onInit`
(`0x006F6E2E`), on it through `0x00CC7A90` (`0x006F6E66`).
INFERRED: the method runs inside the add up to its end or first yield. The
invoker has a resume arm, `0x00CD00AB` to `0x00CF4230` to
`0x00DCFD30`, and a second arm at `0x00CD009C`.

After the call, `0x006C8CF0` sets WorkSync byte `+0x50`
(`0x006C8DF4`) and reads dword `+0x18`, the size of the tree at `+0x10` that
property registration `0x006C4200` fills (`0x006C425C..0x006C4263`). Zero sets
state `+0x4C` to 2 with no request. Nonzero sets state 1 and calls
`0x006C72E0` with the target at `0x0134C4B0` (`0x006C8E0C..0x006C8E1C`), the
`/_init` [group header request](../net/group-header-request.md).

LEAD: the update arm `0x006CD7D0` moves WorkSync `+0xA0` and operator `+0x9C`
from the old payload to the new one, moves member records through
`0x006C8E40` and `0x006CCD00`, and raises change notifications only in state
2. It has no call to `0x006C8CF0`. INFERRED: a resent header keeps the
operator and its storage and does not run the add again.

### Gates on the invocation

STATIC. `0x00CCF7D0` runs these tests before `0x00CCECB0`.

| Gate | Sites | State on the add path |
|---|---|---|
| Byte `+8` of the object at `[[this+0x0C]+0x1CC]` is zero | `0x00CCF7F9..0x00CCF807` | Not traced. It is not a per control byte |
| Control byte `+0x7F` is nonzero, else `0x00CCA8A0` runs | `0x00CCF811..0x00CCF81A` | The control constructor stores 1 (`0x00CE2C71`). This covers a newly built control. A recycled control and other writers of the byte are not established |
| `0x00CCCD80` | `0x00CCF851..0x00CCF862` | See below. A false result from `0x00CE1BB0` leaves the tentative arm (`0x00CCCDBC..0x00CCCDCA`) |

`0x00CE1BB0` tests byte `+0x7E` (`0x00CE1BD5`). The factory's new and recycle
arm clears it through `0x00CE1DD0` with argument 1
(`0x00CD988A..0x00CD988F`, store `0x00CE1E14`). LEAD: for the control category
at `0x0130D500` it then calls the tentative control interface. `GroupBase` has
that vtable at `0x00FD53AC`, at offset 96 in the object. Its slot `+0x0C`,
`0x006DD230`, applies `0x006CB950` to the group handle at control `+0x68`,
which `0x006E2510` writes at `0x006E263B`. `0x006CB950` calls readiness
`0x006CB5F0` on a nonnull payload.

`0x006CB5F0` returns true when byte `+0xF6` is set
(`0x006CB5F6..0x006CB5FF`). Otherwise the member count must equal word `+0xF4`
(`0x006CB628..0x006CB631`), the member entries must pass their tag tests, and
byte `+0x61` must be nonzero (`0x006CB730`) before `+0xF6` is set
(`0x006CB745`). Request staging calls request slot `+0x20` before it queues a
pair (`0x006C612A`, `0x006C6190`, `0x006C4AEB` and `0x006C4B06`). For
EntryBuilder that slot is `0x006CB7E0`, which jumps to `0x006CB5F0`. LEAD: the
EntryLinkShellBuilder slot `0x006CD690` also ends in that call, and the payload
the add receives is the one that was tested.

## Release of the `_onInit` holder and factory reuse

STATIC. The `_onInit` builder reaches the control factory `0x00CD9360` through
`0x00CC8440`, with mode 2 (`0x00CC8478`). Getter builder `0x006E2240` uses
`0x00CC80A0` or `0x00CC8140` for modes 0 and 1. Both builders take the operator
from payload `+0x9C` through `0x006C02C0` (`0x006E22EA` and `0x006E25DE`).

`0x00CC8440` fills a holder through `0x00CD2920` (`0x00CC84B7`). The holder
keeps the engine at `+0`, the control at `+4` and sets byte `+8` to 1.
`0x006E2510` passes its own first argument to that wrapper as the holder
(`0x006E2619..0x006E2623`). None of the direct callers of the release of
ownership routine `0x00CD2990` is in `0x006E2510` or `0x006F6D60`.
`0x006F6D60` destroys the holder after the method call
(`0x006F6E94..0x006F6E98`). `0x00CD2960` calls `0x00CD8210` when byte `+8` is
set and the engine is nonzero.

`0x00CD8210` asks `0x00D033A0` whether the control id count equals 1
(`0x00D03401..0x00D03407`), then decrements it through `0x00D03490`. On the
true arm it also calls `0x00CE1920`, assigns a new name through `0x00CE15C0`
(`0x00CD829D`) and assigns a base id through `0x00CE1CC0` (`0x00CD82CE`).
`0x00CE1CC0` sets byte `+0x7E` for a base id. LEAD: the new name is empty, and
a new id of this category starts with count 1 (`0x00D038C0`). Mode 2 adds no
scope reference. `0x00CD7850` calls `0x00CCCD40` only for modes 0 and 1
(`0x00CD7850..0x00CD7895`).

The direct callers of the increment `0x00D037A0` are `0x00CCE0F0`,
`0x00CD80D6`, `0x00CD968A` and `0x00D2C95E`. INFERRED: unless one of these
routes, or a count change outside them, raises the count during `_onInit`, the
count falls from 1 to 0 when the holder is destroyed and the control is
released. The count at that moment was not observed.

The factory then has these arms:

| Arm | Sites | Observed effect |
|---|---|---|
| Reuse by name | `0x00CD94A0..0x00CD9528`, match to `0x00CD9672` | Skips a control with a base id (`0x00CD94D5..0x00CD94DC`). Requires the id tag test `0x00D03360` and an equal name word at `+0x54` (`0x00CD94F7..0x00CD94FE`). A match increments the count (`0x00CD968A`) and applies the mode (`0x00CD96A8`) |
| Recycle a released control | `0x00CD9577..0x00CD9667`, then `0x00CD9705` | Requires a base id (`0x00CD95B0..0x00CD95B7`) and the tag test, then a class test through `0x00CE1620` and a name compare. A selected control skips the new instance block (`0x00CD976A..0x00CD976C`) and gets the new name and a new id (`0x00CD984C..0x00CD986F`) |
| Build a new instance | `0x00CD9772..0x00CD9845` | Runs when no control was selected |

INFERRED: a released `_onInit` control cannot match a later getter by name. The
getter may recycle that object, another released object, or build a new
instance.

## Group name in text row 33626

STATIC. `_setProperty` builds formatting operands through `0x007702C0`. See
[property entry](widget-property-entry.md#entry-and-value-dispatch) and
[target caption text](target-caption-text.md#native-arguments-and-target-name)
for the entry and the actor case. For a group operand:

| Step | Sites |
|---|---|
| The control operand calls virtual `+0x84` (`0x007703EE` to `0x006DBF90`). On `GroupBase`, vtable `0x00FD53CC`, it is `0x006DD160`, which stores the group handle id from control `+0x68` at builder `+8` and `+0x0C` and sets byte `+0x1B` | `0x006DD160..0x006DD176` |
| With that flag, and neither earlier flag, the id goes to parameter object `+0x18` and `+0x1C` | `0x007703F3..0x00770433` |
| The record copy keeps both dwords | `0x00744726..0x0074472F` |
| `0x007898E0` takes its group branch for a nonzero pair at record `+0x18`. It looks up the group through `0x006C2090` and tests it with `0x006CB950`. Failure clears record byte `+0x141` | `0x00789A68..0x00789AA6` |
| Success copies the group name structure through `0x006BFD40` and assigns its string to record `+0xEC` | `0x00789AAE..0x00789ACF` |
| `0x00785120` stores the string at record `+0xEC` into global string element 48 | `0x00785157..0x00785167`, see [BL-07](../resource/battle-log-line-path.md#bl-07-global-context-elements) |

SHIPPED. In `worldMaster` definition `0x03A20027` (3489 bytes, SHA-256
`a33911281966c41711fc272fdbf070ab03cae717d47ce0a45a0b72acc0e74917`), the whole
cell of row 33626 in each of the `ja`, `en`, `de`, `fr` and `chs` sheets is one
token `0x29`. Its operand uses the string lead `0xEB` with decoded index 49,
and the sequential column decode consumes each row exactly. The
[handler vector](../resource/rich-text-sheet-and-case-handlers.md#rt-01-handler-vector)
and [operand leads](../resource/rich-text-colour-tokens.md#ct-02-operand-leads)
own handler `0x00C9FAB0` and the one based index. So the row reads zero based
element 48, with the vector identity as bounded there.

The actor name elements do not carry a group name. With a null target the name
B defaults of
[BL-07](../resource/battle-log-line-path.md#bl-07-global-context-elements)
apply. The installed `widget/ask/linkshelllistwidget` passes a group object to
`setTextWorldMaster` with row 33626.

LEAD. The `0x017C` request builder `0x006CC070` forms the name structure from
the name id at body `+0x40` and the string at body `+0x44`. A zero id gives id
`-1` with ready byte `+0x59` set. A nonzero id keeps the id with that byte
clear. The structure is stored at payload `+8` (`0x006CBE0A..0x006CBE0D`), so
the ready byte is payload byte `+0x61`, which readiness requires. What later
readies a nonzero id, and the string such a group then holds, are not
established.

## Member property paths of group kind 80001

MEASURED. In
[`studies/group-combat-wire-contracts`](https://github.com/XIVLegacy/xivl-captures/tree/2cec032a65662f983d7464138c56080d49c3ddce/studies/group-combat-wire-contracts),
the headers of group type 80001 carry one distinct group id.
`derived/group-work-properties.csv` holds 78 property rows for that id. Every
row matches one of these six paths, 13 rows each, under
`murmur_hash2_backward(path, 0)` of
[`tools/validate_murmur2.py`](../../tools/validate_murmur2.py).

| Path | Width | Value |
|---|---:|---:|
| `work._memberSave[0].conditions` | 1 | 127 |
| `work._memberSave[0].level` | 1 | 1 |
| `work._memberSave[1].cdIDOffset` | 2 | 2012 |
| `work._memberSave[1].placeName` | 2 | 2094 |
| `work._memberSave[1].conditions` | 1 | 2 |
| `work._memberSave[1].level` | 1 | 1 |

INFERRED: the hashed path writes the zero based element index in brackets, and
its widths agree with the declared leaf types. The native routine that builds
the path string was not traced.

## Open

- That a control returned by a later getter carries the declarations `_onInit`
  made is NOT established. It is open for every group of a kind, including a
  second live group of the same class. The shared operator and the reuse arms
  do not settle it. Where the declarations live (instance table, class or
  per operator storage) was not traced.
- The `0x017A` property paths of group type 20002 have no retail capture. The
  study's 365 group headers include no type 20002, and none of the hashes of
  `work._memberSave[0].rank`, `work._memberSave[1].rank`,
  `work._globalSave.master`, `work._globalSave.crestIcon[0]` and
  `work._globalSave.rank` occurs among its property rows. Reading those paths
  by analogy with type 80001 is INFERRED. The study does not exclude traffic
  outside its corpus.
- The count of the `_onInit` control while `_onInit` runs, and count changes
  outside the listed increment callers.
- The engine byte gate, and byte `+0x7F` on a recycled control.
- The caller that fills the `SharedWork` coverage tables, and a read for a
  position past the member vector.
- The layout and value of the `member` leaf `master`.
- The factory of a scalar `nesting` entry outside an array.
- The `_group` row values, including the `_getProperty(0)` capacity.
- Client execution of these paths. All native statements here are static.

## Reproduction

Verify the executable identity. Disassemble the cited ranges and compare the
instruction bytes with the file. Read vtable cells at `0x0110F974`,
`0x0110EDC0`, `0x00FD4334`, `0x00FD53AC`, `0x00FD53CC`, `0x00FD442C` and
`0x00FD447C`, and the jump table at `0x006C6284`, as little endian dwords.

For the declarations, decode the four listed scripts and compare each output
hash with the script manifest. For row 33626, decode the definition with
`decode_document` of
`xivl-tools:tools/research/census_sheet_stack.py`, select each block that
covers the row, take the row's byte range from the offset array of cumulative
row ends, and walk the declared columns. For the path table, select the
property rows whose `group_pair_0` equals the `group_pair_28` of a type 80001
row in `derived/group-headers.csv`, and compare `property_id` with the six
hashes. Keep executable bytes, listings, script bodies and sheet text outside
published artifacts.

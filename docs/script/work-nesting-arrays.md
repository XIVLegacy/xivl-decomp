# Work arrays of nesting members

A work declaration can make an array whose elements are nested work objects.
The third operand of such an element gives its capacity in bytes, and each
element takes its own field layout through `_nesting`. The shipped
`CompanyGroup` and `RetainerGroup` classes declare their member tables this way
inside the `_onInit` chain. This page records the declaration, the native
layout, the storage an unwritten numeric leaf reads, the construction of a
group control, the route of a group name into text row 33626 and the property
path strings of the element leaves.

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
| Native tools | ghidra-cli 0.2.2 over Ghidra 12.1.4. Each instruction listing was compared with the file bytes through the PE section table. Capstone 5.0.7 read the ranges `0x006C611E..0x006C6190` and `0x006C4AE5..0x006C4B08`, and the ranges for element records, storage destinations, listener calls, the update arm, name elements and the path string. Table cells and RTTI names are file reads |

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

STATIC. The loop appends records in the order of `i`. `0x00D1FFF0` stores at
the vector end and advances it (`0x00D20019..0x00D20027`), or inserts at the
end through `0x00D1FF60` (`0x00D20032..0x00D2004C`). The descriptor
constructor clears the vector (`0x00D23DFA..0x00D23E04`). So Lua
element `i` reads vector entry `i - 1`, the record whose origin is the start
plus `i - 1` strides and whose index cell holds `i - 1`.

STATIC. The push `0x00D20A40` indexes the table at upvalue 1 of the running
closure with the record pointer as a light userdata
(`0x00D20A43..0x00D20A66`). When that value is nil it creates a four byte
userdata that holds the pointer and calls `0x00D207A0`
(`0x00D20A6F..0x00D20A87`). `0x00D207A0` stores the userdata in the same
table under that pointer (`0x00D2087E..0x00D20896`) and passes the table on
as upvalue 1 of the closures it makes (`0x00D207BA..0x00D207E9`), as does the
array form `0x00D208A0`. The declaration loop stores each element this way
when it makes the record (`0x00D20FAE` and `0x00D2106E`). So reads through one
array value give the same userdata while an earlier read of it is still
referenced. Whether the table holds its values weakly was not read, and does
not change that statement. A light userdata key is not collectable.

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
origin. The layout is a field of the record, not of the userdata. The record
constructor clears `+0x48` (`0x00D1C15D`), and `__newindex` passes the address
of that field to `0x00D16120` (`0x00D1C8C7` and `0x00D1CA2A..0x00D1CA34`). A
second non-nil assignment therefore replaces the layout, and `0x00D16120`
destroys the earlier one (`0x00D1612B..0x00D16143`). The
[nested member contract](widget-work-members.md#nested-members) owns the read
of `_nesting`.

## Storage read by an unwritten numeric leaf

These statements cover the `integer8` and `integer16` readers of a record that
has a Group `SharedWork` backing. Every arm that returns leaves an unwritten
leaf reading 0.

### Index route

STATIC. When the flag that `0x00D11AA0` returns is set (`0x00D1D83D`), the
layout walker `0x00D1D830` calls `0x00D12330` for each declared name and calls
descriptor slot `+0x58` unless the answer is `0xFFFE`
(`0x00D1D8CF..0x00D1D8E8`). LEAD: the flag reports a `SharedWork` backing,
and `0x00D12330` answers `0xFFFF` for the global tables, 0 for the member
tables and `0xFFFE` for other names. For the nesting element, slot `+0x58` is
`0x00D23650`. A scalar record takes the passed index. Element `i` of an array
takes `i` (`0x00D2367F` and `0x00D2368C..0x00D236C6`, through `0x00D1C0F0`).
For a record with byte `+0x4E` set, the nested `__index` passes `+0x4C` to
`0x00D11B60` before the leaf reader (`0x00D1C30E..0x00D1C33D`). That call
reaches container slot `+0x34` (`0x00CCB9F3..0x00CCBA03`), and container body
`0x00CFD2B0` jumps to access slot 9. For `SharedSyncAccess` that slot is
`0x00CFEBE0`, which stores the word at access `+0x0C`.

### The destination starts at zero

STATIC. Reader slot `+0x1C` is `0x00D28D10` for `Integer8Information` (vtable
`0x0110FC3C`) and `0x00D291B0` for `Integer16Information` (vtable
`0x0110FCB4`). They call `0x00D11C70` (`0x00D28D7B`) and `0x00D11CF0`
(`0x00D2921B`). Each helper clears its local destination (`0x00D11C82`, and
the dword at `0x00D11D02`) and passes that address down:

| Step | Sites | Passes |
|---|---|---|
| `0x00CE4550` | `0x00CE459E..0x00CE45B5` | The destination, a pool offset and the size to `0x00CCB430` |
| `0x00CCB430` | `0x00CCB453..0x00CCB46D` | The same three to container slot `+0x08` of the selected container |
| `0x00CFD4E0`, the `SyncContainer` slot ([sync writer](../net/sync-writer.md#string-value-apply-and-lua-read)) | `0x00CFD4E0..0x00CFD4FE` | The same three to access slot 2 |

The readers then push the local as a signed integer (`0x00D28D80..0x00D28D98`
and `0x00D29220..0x00D29238`).

### Arms of access slot 2

STATIC. `0x00CFCF00` tests the stored index word. For a value other than
`0xFFFE` it calls access slot 11 and, on true, slot 12. The
[SyncWriter page](../net/sync-writer.md#shared-sync-staging) joins those slots
to Group `SharedWork` slots 21 and 24. Otherwise it copies from a byte vector
of its own.

| Arm | Destination after the call | Applies to |
|---|---|---|
| `SharedWork` slot 24, `0x006C9A30`, record found | Bytes of the record buffer. `0x006C97A0` selects the record by position in the member vector at payload `+0x84` through `0x006C8AC0`, then reaches `0x006C49B0`, which grows record buffers with fill 0 (`0x006C49CB..0x006C49D0` and `0x006C49F0..0x006C49F3`) | A member index that slot 21 reports as covered |
| `SharedWork` slot 24, no record | Not written, so 0. `0x006C8AC0` returns 0 for a position past the vector (`0x006C8AE9..0x006C8B08`), `0x006C97A0` with argument 0 returns 0 (`0x006C98AE..0x006C98B4`), and slot 24 leaves through `0x006C9AA3` (`0x006C9A44..0x006C9A48`) | The same, past the member vector |
| Local byte vector | Bytes of a vector sized with fill 0. Allocation `0x00CFE5F0` passes fill 0 on its null provider arm (`0x00CFE62A`) and on its other arm (`0x00CFE60B..0x00CFE619`, where `0x00CFF830` pops the size and the fill with `ret 8`). See the [storage contract](https://github.com/XIVLegacy/xivl-client-structs/blob/91bc906a46aba2c394b2c0ce24a7ee1e4a7fffcb/docs/work-binder-native-contract.md) | The `0xFFFE` index and every case slot 21 rejects |

Slot 21, `0x006C2E20`, returns false for index `0xFFFF`
(`0x006C2E27..0x006C2E33`). So a `_globalSave` leaf takes the local vector.

So an unwritten `integer8` or `integer16` leaf of an element or of
`_globalSave` reads 0 on each arm, whatever slot 21 answers for it. This
covers `rank`, `cdIDOffset`, `placeName`, `conditions` and `level`, and a
`crestIcon` element read through the `integer16` reader. Element `i` of an
array takes the record of the member at position `i` of the vector on the
`SharedWork` arm. A record buffer holds what was written for that member, so
"unwritten" is a statement about that storage and not about the element number.

Limits. LEAD: `SharedWork` slots 16 to 18 (`0x006C5500`, `0x006C5560` and
`0x006C55C0`) add ranges to the per member coverage tables behind slot 21.
Their callers were not traced. Slots 21 and 24 call `0x009D22B4`, the invalid
parameter routine, for an index outside a table. That is not a value, and
whether any shipped read reaches it was not tested. The route of an
`integer16` array element from the array `__index` to `0x00D291B0` was not
traced separately. The readers push nil when no storage is installed
(`0x00D28D18..0x00D28D21`). The `member` leaf `master` is not covered.

## Group control construction

### Class require

STATIC. Before the add path runs, `0x006CDD20` takes the kind of each side of
the front request pair through payload virtual `+4` and calls `0x006C1870`
(`0x006CDD75` and `0x006CDDBE`), which returns the `_group` node plus `0x3C`.
It sets a done byte `+0xE8` or `+0xE9` for each side. For a side with a payload
and a nonzero kind it copies that string to the processor at `+0x40` or
`+0x94` and clears the byte. For a side that is not done it sets busy byte
`+0xEA` and calls `0x00CC76F0` with the processor as listener, then
returns (`0x006CDDD2..0x006CDDF7` and `0x006CDDFA..0x006CDE16`). It calls
`0x006CDA80` itself only when neither side is left (`0x006CDE19..0x006CDE23`).

The listener vtable is `PacketProcessor`, `0x00FD42F4`. Slot `+4` is
`0x006CDE30`. It matches the completed name with the first stored string, sets
that byte and requests the second string when it is not empty, or else matches
the second (`0x006CDE39..0x006CDE8C`). With both bytes set it calls
`0x006CDA80` (`0x006CDE93..0x006CDEB2`). These two sites are the direct
callers of `0x006CDA80`. So for a side that names a class, the control is not
built before the listener call for that name.

`0x00CC76F0` jumps to `0x00CD7DA0`, the
[deferred require route](../actor/zone-initialization-inputs.md). STATIC, the
listener calls:

| Outcome of the load | Sites | Listener slot |
|---|---|---|
| The name is already recorded | `0x00D0D014..0x00D0D020`, and the second test in `0x00D0CA50` | `+4`. The recorded chunk may be unfinished ([require re-entry](require-reentry.md#self-require-and-same-thread-cycles)) |
| The chunk ran and left no error record | Protected run `0x00D0CD32`, then `0x00D0CE90..0x00D0CE9F` | `+4`, after the run returns |
| The run left an error record | The same selection | `+8` |

`PacketProcessor` slot `+8` is `0x006BFE70`. With byte `+0xEB` zero it jumps
to slot `+4` (`0x006BFE70..0x006BFE7E`), and otherwise it returns. So the add
waits for the load to end, and with that byte zero a failed run also lets it
proceed. The writer of `+0xEB` was not traced. LEAD: the compile error branch
of `0x00D0CA50` also calls slot `+8`.

The string at node `+0x3C` is identified on the
[group control name page](group-control-name-selection.md). That a retail
require succeeds, that the class is defined when the add runs, and the exact
module text are not established.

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

STATIC. The invoker runs the method before it returns, when the
[gates](#gates-on-the-invocation) pass. It goes through `0x00CCF7D0` and
`0x00CCECB0` to `0x00CCFFE0`, which selects protected call `0x00CF4010` or
resume `0x00CF4230` (`0x00CD0087`, `0x00CD00AB`). Both are direct calls into
the Lua VM, the resume arm on a fiber included, as
[the delegate command page](delegate-command-producer.md) records for the two
wrappers. So the method runs inside the add up to its end, an error or its
first yield.

After the call, `0x006C8CF0` sets WorkSync byte `+0x50`
(`0x006C8DF4`) and reads dword `+0x18`, the size of the tree at `+0x10` that
property registration `0x006C4200` fills (`0x006C425C..0x006C4263`). Zero sets
state `+0x4C` to 2 with no request. Nonzero sets state 1 and calls
`0x006C72E0` with the target at `0x0134C4B0` (`0x006C8E0C..0x006C8E1C`), the
`/_init` [group header request](../net/group-header-request.md).

### A header for a group already held

STATIC. For a group id that is already present, the upsert `0x006CBAC0` takes
the earlier payload from the node (`0x006CBC1A..0x006CBC1D`) and returns it.
`0x006DB050` stores it as the old payload (`0x006DB0B5..0x006DB0D4`). The
delivery call takes the update arm for a new and an old payload together
(`0x006DB9D0..0x006DB9E5` and `0x006DBA10..0x006DBA25`). The update arm is
`0x006CD7D0..0x006CD8D5`:

| Step | Sites |
|---|---|
| Moves WorkSync `+0xA0` from the old payload to the new one and clears the old field | `0x006CD7DB..0x006CD7EB` |
| Moves operator `+0x9C` the same way, destroying a different operator that the new payload held | `0x006CD7F1..0x006CD813` |
| Compares two payload fields | `0x006CD819..0x006CD856` |
| Calls `0x006C8E40` and `0x006CCD00` | `0x006CD87C` and `0x006CD88B` |
| Calls notification routines `0x00709CA0` and `0x006CD160` only when WorkSync state `+0x4C` is 2 | `0x006CD861..0x006CD8C9` |

Its direct calls do not include `0x006C8CF0`, `0x006CBC90` or `0x006F6D60`.
The one direct caller of `0x006F6D60` is `0x006C8CF0`, the one direct caller of
`0x006C8CF0` is `0x006CBC90`, and the add arm holds the two direct callers of
`0x006CBC90`. So the update arm keeps the operator and WorkSync and does not
run the add or `_onInit` again. The
`_globalSave` bytes of the local vector belong to the operator's container, so
they stay with it (INFERRED from that ownership, see the
[SyncWriter page](../net/sync-writer.md#shared-sync-staging)). LEAD:
`0x006C8E40` and `0x006CCD00` move member record pointers by member key from
the old payload, so a member record follows its member. What happens to the
record of a member that is absent from the new rows is not established. A
removal followed by a new header takes the add arm.

### Gates on the invocation

STATIC. `0x00CCF7D0` runs these tests before `0x00CCECB0`.

| Gate | Sites | State on the add path |
|---|---|---|
| Byte `+8` of the object at `[[this+0x0C]+0x1CC]` is zero | `0x00CCF7F9..0x00CCF807` | The object is the engine's error handler ([define-class page](define-class-repeat-definition.md#failure-reports)), and each error reporter sets the byte ([delegate command page](delegate-command-producer.md)). Its value on a retail add is not established |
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

### Name elements of a group operand

The actor name elements do not carry a group name. STATIC, for a call whose one
formatting operand is a group control:

| Step | Sites |
|---|---|
| The builder sets its actor handle `+0x14` to the null handle `[0x0130C778]` through `0x00CC9310` | `0x007702FF..0x00770302` |
| The temporary operand record starts with a null handle and zero flag bytes `+0x18` to `+0x1B` | `0x00776048..0x00776068` |
| The group virtual sets flag `+0x1B` and the id pair only. Slot cell `0x00FD5450` holds `0x006DD160` | `0x006DD160..0x006DD176` |
| With flags `+0x19` and `+0x1A` clear, the builder writes `+0x18` and `+0x1C` and not `+0x14` | `0x007703F3..0x00770408`, `0x00770421..0x00770433` |
| The record copy keeps the handle | `0x0074471B..0x0074471E` |
| `0x007898E0` finds the null handle and jumps past the name B fill | `0x00789972..0x00789978` to `0x00789A68` |
| Name B, record `+0x8C`, keeps its constructor state from `0x006BF420`. `0x00785120` passes it to `0x00769B90` | `0x00789C77..0x00789C7D`, [BL-07](../resource/battle-log-line-path.md#bl-07-global-context-elements) |
| Name A, record `+0x30`, is copied from the second argument of `0x007898E0`. On the `_setProperty` entry that is a structure constructed by `0x006BF420` and passed to `0x00771C20` | `0x006EA272..0x006EA279`, `0x006EA2B3..0x006EA2C5`, `0x0078991C..0x00789944` |

`0x00771C20` calls `0x007898E0` and, past its owner tests, `0x00785120`
(`0x00771DE7`). So with the BL-07 table, element 7 is 0, element 2 is the
empty string and element 5 is 0. Name A is also in its constructed state, so
element 1 is the empty string and elements 4 and 6 are 0.

SHIPPED. The installed `widget/ask/linkshelllistwidget` passes one group object
and no other formatting operand to `setTextWorldMaster` with row 33626. The
row's one token reads element 48 only, so the name elements do not change its
text.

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

### Path string

STATIC. `0x00D278D0` builds the path that a sync writer registers, from a
declaration context and the leaf:

| Part | Source | Sites |
|---|---|---|
| First name | Context string `+4` | `0x00D2791F..0x00D2794C` |
| `.` and the nesting member name, when that string is not empty | Context string `+0x18` | `0x00D27951..0x00D2797F` |
| `[n]`, when `n` is not the sentinel `0xFFFFFFFF` | Context dword `+0x28`, written only with the member name | `0x00D27984..0x00D279C0` |
| `.` and the leaf name | Argument 4 | `0x00D279C3..0x00D279EC` |
| Up to two more bracketed indices | Arguments 5 and 6, each against its sentinel | `0x00D279F1..0x00D27A6A` |

The separators are the one byte strings at `0x0110FA54..0x0110FA70`. The
finished string goes to `0x00D31540` (`0x00D27A78..0x00D27A7D`), which calls
the [MurmurHash2 body](../resource/murmur2.md) `0x00D31490`. The sync lane
factories of the `integer8` and `integer16` Information classes (vtable slot
`+0x20`, `0x00D2BDB0` and `0x00D2BF40`) pass context `+4`, `+0x18` and `+0x28`
(`0x00D2BE35..0x00D2BE4E` and `0x00D2BFC5..0x00D2BFDE`).

STATIC. The context `+0x28` of an element is the element index. The element
loop `0x00D23E30` keeps a local copy of the declaration context. It stores the
sentinel at the copy's `+0x28` (`0x00D23EBD`), assigns the member name at its
`+0x18` (`0x00D23E91..0x00D23E9D`), and in the array arm stores the
decremented value, `i` from 0, at `+0x28` (`0x00D23F93..0x00D23FA9`). That copy
is the third argument of virtual `+0x74` (`0x00D23FF5..0x00D2400A`). It reaches
the record constructor `0x00D1C100`, whose base copy `0x00D16080` copies `+4`,
`+0x18` and `+0x28` (`0x00D160AF..0x00D160E0`). The element `_nesting` arm
passes the record to the walker `0x00D1E0F0` as its context
(`0x00D1CA39..0x00D1CA4A`).

So the bracket is the zero based element: the `[i]` of
`work._memberSave[i].level` names the record that Lua reads as element
`i + 1`, with origin `i` strides from the array start. The six measured hashes
agree, and the rows with index 0 could not come from a one based bracket.

### Paths of the CompanyGroup declarations

STATIC, by the same builder: the element leaf `rank` of `CompanyGroup`
registers `work._memberSave[i].rank` with `i` from 0. INFERRED: the
`_globalSave` leaves register `work._globalSave.rank` and
`work._globalSave.master`, because the sentinel arm leaves `+0x28` at
`0xFFFFFFFF`. The factory route of a scalar `nesting` entry was not traced. The
string that registers `crestIcon` is not established. These are the strings the
client registers. They do not show that retail sent any of them.

## Shipped reads of the two windows

SHIPPED. These readers were decoded as in [Inputs](#inputs). Each output hash
is in the same script manifest.

| Decoded path | File under `client/script/` | Bytes | SHA-256 |
|---|---|---:|---|
| `widget/ask/linkshelllistwidget` | `n1635q/9rz/y1wzr25yyy1rqn1635q.le.lpb` | 3292 | `12e80352377edb49a0b4b00aa2558b5f0c1633143852c3e11d7a6c1c57a22a7f` |
| `widget/retainerlistwidget` | `n1635q/s5q91w5sy1rqn1635q.le.lpb` | 7004 | `d7c9313319b1d9a1f9a9b8a9e595ee8e8280050bd249456881c12d97d2f4ea84` |
| `widget/desktopwidget_connector` | `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | 213487 | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` |

- The linkshell list reads, for each group, `getMemberRank` of the player and
  `getCrestIcon`. `getMemberRank` takes an index that `getMemberIndex` finds
  from 1 through `_countMember`, tests it against `#work._memberSave` and reads
  `rank` through a new element read. `getCrestIcon` reads the four
  `crestIcon` values, and `getLinkshellIconID` returns 0 for 0 and does
  arithmetic on any other value. `createList` calls no reader of `master`.
- `countRetainerMember` is `_countMember`. For each index from 1 through it,
  `getRetainerMemberInfo` calls the `RetainerGroup` readers of `cdIDOffset`,
  `conditions`, `placeName` and `level`. They do arithmetic or an order
  comparison on `cdIDOffset`, `level` and `placeName`. The list omits a row
  whose returned condition is 127.
- `initAsCommunityGroup` declares each element through one read and the
  readers use later reads. None of these bodies compares two element objects.

## Open

- That a control returned by a later getter carries the declarations `_onInit`
  made is NOT established. It is open for every group of a kind, including a
  second live group of the same class. The shared operator and the reuse arms
  do not settle it. An element layout is a field of its record. Where the
  records and their descriptors live (instance table, class or per operator
  storage) was not traced.
- No retail capture holds a `0x017A` property of group type 20002. The study's
  365 group headers include no type 20002, and none of the hashes of
  `work._memberSave[0].rank`, `work._memberSave[1].rank`,
  `work._globalSave.master`, `work._globalSave.crestIcon[0]` and
  `work._globalSave.rank` occurs among its property rows. The study does not
  exclude traffic outside its corpus.
- Whether a retail class require succeeds, and the writer of processor byte
  `+0xEB`.
- The count of the `_onInit` control while `_onInit` runs, and count changes
  outside the listed increment callers.
- The value of the error handler byte on a retail add, and byte `+0x7F` on a
  recycled control.
- Member records of a resent header whose rows change.
- The callers that fill the `SharedWork` coverage tables.
- The layout and value of the `member` leaf `master`.
- The factory route of a scalar `nesting` entry outside an array, and the path
  that registers `crestIcon`.
- The `_group` row values, including the `_getProperty(0)` capacity.
- Client execution of these paths. All native statements here are static.

## Reproduction

Verify the executable identity. Disassemble the cited ranges and compare the
instruction bytes with the file. Read vtable cells at `0x0110F974`,
`0x0110EDC0`, `0x0110FC3C`, `0x0110FCB4`, `0x00FD42F4`, `0x00FD4334`,
`0x00FD53AC`, `0x00FD53CC`, `0x00FD442C` and `0x00FD447C`, and the jump table
at `0x006C6284`, as little endian dwords.

For the declarations and the window reads, decode the listed scripts and
compare each output hash with the script manifest. For row 33626, decode the
definition with
`decode_document` of
`xivl-tools:tools/research/census_sheet_stack.py`, select each block that
covers the row, take the row's byte range from the offset array of cumulative
row ends, and walk the declared columns. For the path table, select the
property rows whose `group_pair_0` equals the `group_pair_28` of a type 80001
row in `derived/group-headers.csv`, and compare `property_id` with the six
hashes. Keep executable bytes, listings, script bodies and sheet text outside
published artifacts.

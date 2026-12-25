# Group shared work table names and client-only tables

Group `SharedWork` slots 1 to 8 each return one table name. This page records
which slot returns which name, the two native routines that call them, how a
name and a pool selector byte together pick an access class and an index
word, and which of the eight tables can reach a wire route or a file.

It adds to these pages and does not repeat them:

- [Group and SharedWork system](group-shared-work-system.md) for the class
  list and the slot 13 to 27 bodies
- [SyncWriter class remainder](../net/sync-writer-classes.md#access-classes)
  for the three access classes, their cells 11 to 13 and the index word
- [Sync writer](../net/sync-writer.md#shared-sync-staging) for the sync lane
  staging and the member record vectors
- [Group store internals](../net/group-store-internals.md) for the member
  record resolver `0x006C97A0`
- [Work type descriptors](../script/work-type-descriptors.md) for the
  descriptor slot table
- [Work nesting and arrays](../script/work-nesting-arrays.md#index-route) for
  the index route of a nesting element
- [Widget work members](../script/widget-work-members.md) for the `_save`,
  `_temp` and `_sync` keys of the work metatable

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs.

- Instructions were read with `llvm-objdump -d -M intel` over the PE.
- Vtable cells, string literals and the selector bytes were read with Python
  through the PE section table.
- Direct caller sets come from a Python scan of `.text` for `E8` and `E9`
  rel32 operands. Stored addresses come from a Python scan of the whole file
  for the little endian dword. "No reference was found" means both scans
  returned nothing. A computed call is not excluded by that.
- Indirect callers of slots 1 to 8 were searched with a pattern scan of the
  `llvm-objdump` listing for a load of vtable offset `+0x04` to `+0x20`
  followed by a call of the loaded register.
- Class names and slot counts come from `config/ffxivgame.rtti.json`.
- Script name counts come from `xivl-client-scripts:lua/napi_index.json`.
- A zword caller listing for `0x00CCB920` served as a lead.

No client code ran.

- STATIC: read from instructions or data at the cited address.
- INFERRED: a reading that the instructions do not state by themselves.
- UNPROVED: not established.

"Record" below is the `0x4C` byte work record that `0x00CE64A0` constructs.
The size is the `push 0x4C` at `0x00CEAFA7` ahead of the call at
`0x00CEAFD6`. Its `+0x04` holds the first constructor argument, the Operator
on the linked pages, and its `+0x08` holds the second constructor argument
(`0x00CE64CB..0x00CE64E0`). "Pool owner" is the object whose `__newindex` is
`0x00D175B0` on the [widget work page](../script/widget-work-members.md).

## Verdict

| Claim | Tier |
| --- | --- |
| Slots 1 to 8 of vtable `0x00FD4334` return `_globalClientSave`, `_memberClientSave`, `_globalClientTemp`, `_memberClientTemp`, `_globalSave`, `_globalTemp`, `_memberSave`, `_memberTemp` in that order | STATIC |
| The same eight cells of `SharedWorkInterface` `0x00FD404C` hold `0x009D364D` | STATIC |
| `0x00CE47E0` calls slots 1, 3, 5 and 6. `0x00CE4850` calls slots 2, 4, 7 and 8. Both read the vtable from record `+0x08` | STATIC |
| The save selector picks the two `ClientSave` names, the temporary selector picks the two `ClientTemp` names and any other selector picks the four remaining names | STATIC |
| Inside the sync lane a flag argument picks `Save` or `Temp`. The matcher `0x00D12330` tries both and returns the same index word for either | STATIC |
| `0x00D12330` returns the word at `0x0130D41C` (file value `0xFFFF`) for a global table name, 0 for a member table name and the word at `0x0130D420` (file value `0xFFFE`) for any other name or for a record without a `+0x08` object | STATIC |
| The name test runs on the top level names of a pool declared under `_save`, `_temp` or `_sync`, with the selector byte of that pool | STATIC |
| `ClientSave` tables are served by `SharedSaveAccess`, `ClientTemp` tables by `SharedTempAccess`, and `_globalSave`, `_globalTemp`, `_memberSave` and `_memberTemp` by `SharedSyncAccess` | STATIC |
| A global table keeps its bytes in the local vector of the access object. A member table keeps them in the member record, at `+0x04` for `ClientSave`, `+0x14` for `ClientTemp` and `+0x24` for the sync lane | STATIC |
| `SharedWork` slots 22, 23, 25 and 26 call only `0x006C97A0`, `0x006C1DD0`, `0x009D4600` and, on a failed range check, `0x009D22B4` | STATIC |
| `0x00D2C0D0` constructs its `0x14` byte object only when key record byte `+0x2C` equals the byte at `0x0130D423`. Eight sibling sites make the same compare | STATIC |
| No `ClientSave` or `ClientTemp` member receives a property writer | INFERRED |
| No `ClientSave` or `ClientTemp` table reaches a c2s writer or an s2c apply | INFERRED |
| After a store that returned true, to a key record whose byte `+0x2C` equals the byte at `0x01377FB9` and whose first dword is zero, `0x00D272D0` calls cell 1 of the storing object. In 16 vtables that cell is `0x00D27400 -> 0x00D11A20 -> 0x00CE4250`, which calls cell 2 of the object at engine `+0x218` unless that pointer equals `0x0130D028` | STATIC |
| `0x0130D028` holds the `DefaultExecuteTransaction` vtable `0x0110EA1C`, whose address is stored nowhere else in the file. Its cell 2 is `ret 0x10`. `0x00CD7BF0`, which stores its argument at `+0x218`, has one caller in a routine with no reference | STATIC |
| The five engine routines listed under whole container routines, and the tail jump routine `0x00CC7FB0`, have no reference | STATIC |
| No `ClientSave` table is written to a local file | INFERRED |
| All 40 literal references to `0x01377FB9` read the byte, compare with it or take its address. Eight take the address. The four direct callees of the seven pushes only read through the pointer. The eighth, `0x00CCB947`, passes it to a container cell `+0x30` whose bodies were not read | STATIC |
| The table name test is skipped for a record whose `+0x08` is null | STATIC |
| An actor work record has a null `+0x08`, so its `_save` and `_temp` pools carry no table name split | INFERRED |
| The shipped scripts use `_globalSave`, `_globalTemp` and `_memberSave` and none of the other five names | INFERRED |

## Slot to name map

STATIC. The eight bodies share one shape. Each pushes the dword at
`0x00F67298` (file value `0xFFFFFFFF`) and one literal, calls `0x00447260` on
the caller's buffer and returns the buffer with `ret 4`
(`0x006DA2BA..0x006DA2F2` for slot 1). That `0x00447260` constructs a string
from the literal is INFERRED from the compare at `0x00445D20` that consumes
the result. Each literal has exactly one reference in the file, the push in
its own body.

| Slot | Cell | Body | Literal | Literal VA | Push site |
| ---: | --- | --- | --- | --- | --- |
| 1 | `0x00FD4338` | `0x006DA290` | `_globalClientSave` | `0x00FD43A4` | `0x006DA2C4` |
| 2 | `0x00FD433C` | `0x006DA300` | `_memberClientSave` | `0x00FD43B8` | `0x006DA334` |
| 3 | `0x00FD4340` | `0x006DA370` | `_globalClientTemp` | `0x00FD43CC` | `0x006DA3A4` |
| 4 | `0x00FD4344` | `0x006DA3E0` | `_memberClientTemp` | `0x00FD43E0` | `0x006DA414` |
| 5 | `0x00FD4348` | `0x006DA450` | `_globalSave` | `0x00FD43F4` | `0x006DA484` |
| 6 | `0x00FD434C` | `0x006DA4C0` | `_globalTemp` | `0x00FD4400` | `0x006DA4F4` |
| 7 | `0x00FD4350` | `0x006DA530` | `_memberSave` | `0x00FD440C` | `0x006DA564` |
| 8 | `0x00FD4354` | `0x006DA5A0` | `_memberTemp` | `0x00FD4418` | `0x006DA5D4` |

Each body address is stored once in the file, in its vtable cell, and has no
direct caller. The vtable address `0x00FD4334` is stored at `0x006CB503`, in
the routine `0x006CB4C0`, and at `0x006CB59A`, in the routine `0x006CB570`.
`0x006CB4C0` first stores `0x00FD404C` (`0x006CB4EA`), so it is read as the
constructor and `0x006CB570`, which slot 0 `0x006DAB60` calls, as the
destructor. `0x00FD404C` is stored at four places in the file, those two
routines and `0x006BF082` and `0x006BF09A` beside its own slot 0. Cells 1 to
11 of `0x00FD404C` hold `0x009D364D`. That this is the pure call stub is
the reading the
[descriptor page](../script/work-type-descriptors.md) gives for the same
value.

This replaces the candidate roles that the [Group and SharedWork
page](group-shared-work-system.md#groupsharedwork---the-work-table-api) lists
for slots 1 to 8.

## Callers

STATIC. Two adjacent routines call the slots. Each takes an output string, a
pointer to a selector byte and a flag byte, loads record `+0x08` and its
vtable, and returns the output pointer with `ret 0xC`.

| Selector byte equals | Flag | `0x00CE47E0` calls | `0x00CE4850` calls |
| --- | --- | --- | --- |
| the byte at `0x01377FB9` | any | slot 1 (`0x00CE4801..0x00CE4805`) | slot 2 (`0x00CE4871..0x00CE4875`) |
| the byte at `0x0130D422` | any | slot 3 (`0x00CE481A..0x00CE481E`) | slot 4 (`0x00CE488A..0x00CE488E`) |
| neither | nonzero | slot 5 (`0x00CE4832..0x00CE4836`) | slot 7 (`0x00CE48A2..0x00CE48A6`) |
| neither | zero | slot 6 (`0x00CE4843..0x00CE4847`) | slot 8 (`0x00CE48B3..0x00CE48B7`) |

`0x00CE47E0` has three direct callers and `0x00CE4850` has three. All six are
in `0x00D12330` (`0x00D1238D`, `0x00D123E9`, `0x00D124C0`, `0x00D12433`,
`0x00D12494`, `0x00D12514`). Neither address is stored in the file.

The pattern scan found no other body that calls all eight offsets through one
vtable pointer. That scan was not repeated for this page's check. An indirect
caller that the scan cannot see is not excluded.

## Name matcher

STATIC. `0x00D12330` takes a pointer to an output word, a key name and a
pointer to a selector byte, and returns with `ret 0xC`. Its `this` is a
wrapper whose first dword is the record. It compares the key string from
`0x00CD2A30` with each returned name through `0x00445D20` and treats a nonzero
byte as a match.

| Step | Sites | Result word |
| --- | --- | --- |
| `0x00CE4070` reports record `+0x08` as null | `0x00D1235F..0x00D12368`, `0x00D12566` | the word at `0x0130D420`, `0xFFFE` |
| Selector equals the byte at `0x0130D423`. Global name with flag 1, then with flag 0 | `0x00D12375..0x00D12427` | the word at `0x0130D41C`, `0xFFFF`, on either match |
| Same selector. Member name with flag 1, then with flag 0 | `0x00D12429..0x00D1255F` | 0 through `0x00D12C30`, on either match |
| Other selector. Global name, flag 1 pushed | `0x00D124BB..0x00D12504` | `0xFFFF` on a match |
| Other selector. Member name, flag 1 pushed | `0x00D1250A..0x00D1255F` | 0 on a match |
| No match | `0x00D12566..0x00D12574` | `0xFFFE` |

So the sync lane accepts `_globalSave`, `_globalTemp`, `_memberSave` and
`_memberTemp`, and the result does not record which of a `Save` and `Temp`
pair matched. This settles the LEAD on the
[index route](../script/work-nesting-arrays.md#index-route).

The file bytes at `0x0130D422` and `0x0130D423` are 1 and 2. No literal
reference to either address, or to `0x0130D41C` or `0x0130D420`, is a direct
store. Six sites take the address of `0x0130D420` and their callees were not
read.
`0x01377FB9` lies past the raw data of `.data`.

## Where the matcher runs

STATIC. `0x00D12330` has two callers, the walkers `0x00D1D830` (`0x00D1D8CF`)
and `0x00D1D990` (`0x00D1D9FE`). Both iterate the declared names of one pool
layout. Three declaration routines call both walkers. `0x00D175B0` compares
the assigned key with three literals through `0x00445D60` and picks the
routine:

| Key literal | Routine | Selector stored at owner `+0x30` | Walker calls | Selector passed to `0x00D1D990` |
| --- | --- | --- | --- | --- |
| `_save` `0x0110F234` (`0x00D176C2`) | `0x00D163A0` | the byte at `0x01377FB9` (`0x00D163C9..0x00D163D3`) | `0x00D1658E`, `0x00D165B8` | `0x01377FB9` (`0x00D165B1`) |
| `_temp` `0x0110F240` (`0x00D176EB`) | `0x00D16610` | the byte at `0x0130D422` (`0x00D16639`) | `0x00D16801`, `0x00D16823` | `0x0130D422` (`0x00D1681C`) |
| `_sync` `0x0110F24C` (`0x00D17711`) | `0x00D16840` | the byte at `0x0130D423` (`0x00D16869`) | `0x00D16A31`, `0x00D16A53` | `0x0130D423` (`0x00D16A4C`) |

`0x00D1D830` passes its first argument plus `0x2C` as the selector
(`0x00D1D8C1`). The three declaration routines pass owner `+0x04`
(`0x00D1658A`, `0x00D167FD`, `0x00D16A2D`), so the selector is owner `+0x30`.
Its fourth caller, `0x00D1CA5E`, is the nesting element path that the
[nesting page](../script/work-nesting-arrays.md#index-route) records.

So a Group table name is a top level name inside a pool, and the pool key
fixes the lane:

| Pool key | Table names that match |
| --- | --- |
| `_save` | `_globalClientSave`, `_memberClientSave` |
| `_temp` | `_globalClientTemp`, `_memberClientTemp` |
| `_sync` | `_globalSave`, `_globalTemp`, `_memberSave`, `_memberTemp` |

The [invitation relation page](../script/group-invitation-relation.md)
records a shipped `_sync` list whose one entry is `_globalTemp`, which agrees.

### What each walker does with the result

STATIC.

- `0x00D1D830` runs the test only when `0x00D11AA0` reports record `+0x08` as
  set (`0x00D1D83D`, `0x00D1D8BA..0x00D1D8BF`). For a result other than
  `0xFFFE` it calls descriptor slot `+0x58` with a pointer to the word
  (`0x00D1D8D4..0x00D1D8E8`).
- `0x00D1D990` is called only under the same test (`0x00D1659D..0x00D165A4`
  in the save routine). For `0xFFFF` it takes the width from descriptor slot
  `+0x0C` and the dword at descriptor `+0x08` through `0x00CDE4C0`, and calls
  `0x00D11AB0 -> 0x00CE48C0` (`0x00D1DA08..0x00D1DA32`). For a result from 0
  to `0x7FFF` (`test ax, ax` and `jl`) it calls descriptor slot `+0x5C` with
  the record wrapper, the selector pointer and its fourth argument
  (`0x00D1DA39..0x00D1DA4C`).
- `ArrayInformation` (vtable `0x0110F804`) slot 23 is `0x00D22CC0`. It calls
  `0x00D11B00 -> 0x00CE4980` with its element count at `+0x10`, then for each
  element `0x00D11B10 -> 0x00CE49D0` with the element number, a running
  offset that starts at the dword at `+0x08` and the value that slot `+0x0C`
  of the object at `+0x14` returns (`0x00D22CCE..0x00D22D25`). `0x00D11B10`
  rounds both up from bits to bytes (`0x00D11B1F..0x00D11B41`). The slot
  `+0x5C` bodies of the other descriptor classes were not read.

### Lane dispatch into SharedWork

STATIC. Three routines beside the name callers select a `SharedWork` slot by
the same selector test and call it on record `+0x08`. The slot bodies belong
to the [Group and SharedWork page](group-shared-work-system.md).

| Routine | Save selector | Temporary selector | Other | Reached from |
| --- | --- | --- | --- | --- |
| `0x00CE48C0` | slot 10 `+0x28` | slot 11 `+0x2C` | slot 12 `+0x30` | a global table, `0x00D1DA32` |
| `0x00CE4980` | slot 13 `+0x34` | slot 14 `+0x38` | slot 15 `+0x3C` | a member table array, `0x00D22CD5` |
| `0x00CE49D0` | slot 16 `+0x40` | slot 17 `+0x44` | slot 18 `+0x48` | each element of that array, `0x00D22D12` |

Slots 10 to 12 of `0x00FD4334` are `ret 8` (`0x006BFFC0`, `0x006BFFD0`,
`0x006BFFE0`), so a global table registers nothing in `SharedWork`. Slots 13
to 15 add `0x10`, `0x20` or `0x30` to `this` and jump to `0x006DAB80`, which
calls `0x006DA660`. That routine reads `+0x04` and `+0x08` of the adjusted
pointer (`0x006DA68F..0x006DA69A`). With the dispatch above, slot 13 is the
save lane and works on the table whose bounds are at `SharedWork +0x14` and
`+0x18`, slot 14 is the temporary lane (`+0x24`) and slot 15 is the sync lane
(`+0x34`). These calls are the callers of slots 16 to 18 that the
nesting page lists as not traced.

## Access class, storage and wire reach

STATIC. The access class follows the selector byte alone
(`0x00CFD1EF..0x00CFD289`, on the
[access class page](../net/sync-writer-classes.md#access-classes)). Joined
with the name test:

| Table | Selector | Access class | Index word | Coverage cell answer | Bytes held in |
| --- | --- | --- | --- | --- | --- |
| `_globalClientSave` | save | `SharedSaveAccess` `0x0110ED48` | `0xFFFF` | false (`0x006C2D87..0x006C2D93`) | the access object's local vector |
| `_memberClientSave` | save | `SharedSaveAccess` | member position | from the table at `+0x14` | member record `+0x04`, slots 22 and 25 |
| `_globalClientTemp` | temporary | `SharedTempAccess` `0x0110ED84` | `0xFFFF` | false (`0x006C2DD7..0x006C2DE3`) | the local vector |
| `_memberClientTemp` | temporary | `SharedTempAccess` | member position | from the table at `+0x24` | member record `+0x14`, slots 23 and 26 |
| `_globalSave`, `_globalTemp` | sync | `SharedSyncAccess` `0x0110EDC0` | `0xFFFF` | false (`0x006C2E27..0x006C2E33`) | the local vector |
| `_memberSave`, `_memberTemp` | sync | `SharedSyncAccess` | member position | from the table at `+0x34` | member record `+0x24`, slots 24 and 27 |

The local path for a false coverage answer is access cell 3 on the access
class page. The member position comes from descriptor slot `+0x58`, which
the nesting page records.

Three of the member bodies, read from the instructions:

| Slot | Body | Table indexed | Record vector | Direction | Calls |
| ---: | --- | --- | --- | --- | --- |
| 23 | `0x006C99B0` | `+0x24` (`0x006C99CA..0x006C99E9`) | `+0x14` (`0x006C99F6..0x006C9A0F`) | record to caller buffer | `0x006C97A0`, `0x006C1DD0`, `0x009D4600` |
| 25 | `0x006C9AB0` | `+0x14` (`0x006C9ACA..0x006C9AE9`) | `+0x04` (`0x006C9AF6..0x006C9B13`) | caller buffer to record | the same three |
| 26 | `0x006C9B30` | `+0x24` (`0x006C9B4A..0x006C9B69`) | `+0x14` (`0x006C9B76..0x006C9B93`) | caller buffer to record | the same three |

Each returns without a copy when `0x006C97A0` returns null. The only other
call in each is `0x009D22B4` on a failed range check. That `0x009D4600` is a
byte copy with destination first is the reading of the access class page.
Slot 22 `0x006C9930` has the same shape as slot 23 with table `+0x14` and
record vector `+0x04` (`0x006C994A..0x006C999B`).

### s2c apply and c2s write

STATIC. `0x00D2C0D0` allocates and constructs a `0x14` byte object through
`0x00D2FC50` only when key record byte `+0x2C` equals the byte at `0x0130D423`
(`0x00D2C173..0x00D2C19E`). That this object is the property writer is the
reading of the descriptor page. The same compare is at `0x00D2BCD7`,
`0x00D2BE56`, `0x00D2BFE6`, `0x00D2C306`, `0x00D2C496`, `0x00D2C626`,
`0x00D2CAE6` and `0x00D2CD16`. The [descriptor
page](../script/work-type-descriptors.md) owns those bodies. The other branch
calls a cell of a loaded vtable (`0x00D2C1E5`), `0x00CCAF80` and `0x00D120B0`.
`0x00D120B0` forwards to `0x00CE46A0` (`0x00D120E9`), which indexes the record
vector at `+0x2C` by the selector byte and calls `0x00CCB720` (`0x00CE4713`).
The body of `0x00CCB720` is not recorded here.

INFERRED. A `ClientSave` or `ClientTemp` member carries the save or the
temporary selector. The temporary selector is 1 in the file and the save
selector has no file value, so the reading rests on the save byte differing
from 2 at run time. Such a member then has no property writer, the other
branch registers no property, and the s2c property apply and the group work
apply on the [sync writer
page](../net/sync-writer.md#group-updater-apply-and-notification) cannot
address it. Its store path ends in slot 25 or 26 or in the local vector. No
c2s writer was found on either path. The sync lane tables are the ones those
pages already cover.

## Save lane store hook and file reach

STATIC. `0x00D272D0` calls cell `+0x6C` of the storing object (`0x00D27353`).
When that returns true, key record byte `+0x2C` equals the byte at
`0x01377FB9` and the key record's first dword is zero, it calls cell 1 of the
same object (`0x00D27355..0x00D273A2`, on the descriptor page). When the first
dword is set it calls cell 1 of the object that dword points to
(`0x00D273A6..0x00D273D3`). Cell 1 is `0x00D27400` in the 16
`Work::*Information` vtables that the RTTI catalog lists in
`0x0110F78C..0x0110FFFC`, among them `ArrayInformation`. `0x00D27400` forwards
to `0x00D11A20 -> 0x00CE4250` (`0x00D27423`), and that is the only route to
`0x00CE4250` the rel32 scan finds. That routine:

1. Takes the engine object from the Lua state through `0x00CF3CE0` and calls
   `0x00CD7C70`, which returns true when engine `+0x218` equals `0x0130D028`
   (`0x00CE4277..0x00CE428B`, `0x00CD7C70..0x00CD7C7F`).
2. On false it resolves an entry for record `+0x0C` and calls cell 2 of the
   object at engine `+0x218` (`0x00CE428D..0x00CE42E6`). The entry comes from
   `0x00CD8190` or `0x00CD8160`, picked by the byte `0x00D03540` returns.
3. Then, when record `+0x14` is set, it calls `0x00D1A900` on it with its own
   arguments (`0x00CE42F9..0x00CE4320`).

The file dword at `0x0130D028` is `0x0110EA1C`, the vtable of
`_anon_DAD46F4B::DefaultExecuteTransaction`. Its cells 1 and 2 are
`0x00A72A30`, `ret 0x10`. `0x0110EA1C` is stored nowhere else in the file.
The RTTI catalog lists that class and `ExecuteTransactionInterface`
(`0x0110EA08`, cells 1 to 3 `0x009D364D`) and no other class with
`ExecuteTransaction` in its name. One routine stores `0x0130D028` at `+0x218`
as an immediate (`0x00CDC71A`). That it is the engine constructor is
INFERRED from the read at `0x00CE42C4`.

Within `0x00CC0000..0x00D40000` the stores to a `+0x218` field are
`0x00CC05FE` and `0x00CDC07B`, which store zero, `0x00CDB75A`, which stores
`0x0130D028`, the immediate store above, and `0x00CD7C26` and `0x00CD7C4A`
in `0x00CD7BF0`. `0x00CD7BF0` is the one that stores an argument
(`0x00CD7C2C..0x00CD7C4A`). Its one direct caller is `0x00CC9AD0`, inside
`0x00CC9A90`, and no reference to `0x00CC9A90` was found. Stores to a
`+0x218` field outside that range were not attributed to a class.

Within `0x00CE4000..0x00CE6600`, record `+0x14` is filled only by
`0x00CE41C0` (`0x00CE4237`). The three record constructors clear it
(`0x00CE63F6`, `0x00CE64F3`, `0x00CE65F6`). The one caller of `0x00CE41C0` is
`0x00CC9A46`, inside `0x00CC99E0`, and no reference to `0x00CC99E0` was
found.

### Whole container routines

STATIC. Five routines in `0x00CC89D0..0x00CC8F40` call the block routines
below. That they are engine routines and that the block is a whole container
is the reading of the prologue that four of them share, which loads `+0x214`
of the object at `[this]` and calls `0x00CEB490` (`0x00CC89FB..0x00CC8A08`).
`0x00CC8BD0` calls `0x00CDCF40` on `[this]` instead.

| Routine | Calls | Selector | Reference found |
| --- | --- | --- | --- |
| `0x00CC8AD0` | `0x00CE5EA0`, then the pool walk `0x00CE4D40` | save, pushed at `0x00CE5FD7` and `0x00CE4DBB` | none |
| `0x00CC89D0` | `0x00CE5D10`, then the pool walk `0x00CE4E30` | temporary, pushed at `0x00CE5E47` and `0x00CE4EAB` | none |
| `0x00CC8BD0` | `0x00CDCF40`, then `0x008CFD10` | not read | none |
| `0x00CC8D00` | `0x00CE6030`, then `0x008CFD10` | temporary, pushed at `0x00CE606D` | none |
| `0x00CC8E40` | `0x00CE61F0`, then `0x008CFD10` | save, pushed at `0x00CE622D` | none |

The pool walk `0x00CE4D40` has a second direct caller, the tail jump at
`0x00CC7FCE` in `0x00CC7FB0`, and no reference to `0x00CC7FB0` was found.

`0x00CE5D10` passes the block after its first dword to `0x00D3AB60` on a
local object, then compares the first dword with that object's `+0x04`, which
`0x00D3AAE0` returns (`0x00CE5DB9..0x00CE5DF2`). On a mismatch it does not
reach the container call. `0x00CE5EA0` makes the same two calls at
`0x00CE5F6D` and `0x00CE5F7B`. On a match each calls `0x00CCB5F0`
(`0x00CE5E4C`, `0x00CE5FDC`), which reads the selector byte as the container
index and calls cell 8 of that container (`0x00CCB5FD..0x00CCB623`). That the
compared value is a checksum is INFERRED.

A second route feeds a save pool at declaration. `0x00D163A0` calls
`0x00D11B80 -> 0x00CE4120` and, when record `+0x10` is set,
`0x00D11B90 -> 0x00CE4AB0` (`0x00D165BD..0x00D165E8`). Within
`0x00CE4000..0x00CE6600`, record `+0x10` receives a pointer only in
`0x00CE40A0` (`0x00CE40E5`). The constructors and `0x00CE4100` clear it.
`0x00CEB720` looks its key up in the container at its `+0x38` and calls
`0x00CE40A0` with the found value, and skips the call when the lookup fails
(`0x00CEB758..0x00CEB7B2`). `0x00CEB720` has two callers, `0x00CC9A6B` in
`0x00CC99E0` and `0x00CC87F8` in `0x00CC8760`, and `0x00CC8760` has direct
callers at `0x0076DD79` and `0x0076DE48`. So this route is closed only by the
container being empty. One routine that inserts into it was found,
`0x00CEB5E0` (`0x00CEB63E..0x00CEB65B`). It is called from `0x00CC886B`
inside `0x00CC8820`, and no reference to `0x00CC8820` was found. A search
for another insert into that container was not made.

INFERRED. Every route found that could carry save lane bytes out of the work
store, or bring them in, starts at a routine without a reference, depends on
an insert that only such a routine makes, or ends in the default transaction
object. No file open, read or write call was
found on a path from a `ClientSave` table. That reading holds for the paths
traced here and does not cover a computed call.

## The save selector byte

STATIC. `0x01377FB9` has 40 literal references in the `llvm-objdump` listing,
and the dword scan of the file finds the same 40. None is a store. Seven push
the address and one loads it into a register:

| Push site | Callee | Use of the pointer |
| --- | --- | --- |
| `0x00CE4B3D`, `0x00CE4DBB` | `0x00D16220` | compares the pointed byte with the two selectors (`0x00D1624E..0x00D162A8`) |
| `0x00CE5FD7` | `0x00CCB5F0` | reads the byte as an index |
| `0x00CE622D` | `0x00CCB5B0` | reads the byte as an index (`0x00CCB5BD`) |
| `0x00D165B1` | `0x00D1D990` | passes it to `0x00D12330`, `0x00D11AB0` and descriptor slot `+0x5C` |
| `0x00D174E8`, `0x00D1AB29` | `0x00D15F70` | copies the byte to key record `+0x2C` (`0x00D15FD4..0x00D15FDD`) |
| `0x00CCB947` (`mov ebp`) | cell `+0x30` of a container, called at `0x00CCB97C` in `0x00CCB920` | not read |

This narrows the open item on the
[access class page](../net/sync-writer-classes.md#open) to the slot `+0x5C`
bodies other than `ArrayInformation` and the container cell `+0x30` bodies.
The value 0 stays INFERRED there.

On this page the three bytes select the pool (`_save`, `_temp`, `_sync`),
the container index (`0x00CCB5B0`, `0x00CCB5F0`), the access class, the pair
of table names, and the `SharedWork` slot in each of the triples 10 to 12, 13
to 15 and 16 to 18. The triples 19 to 21, 22 to 24 and 25 to 27 follow the
access class and are on the access class page.

## Actor work

STATIC. The literals `_save` (`0x0110F234`, file offset `0xD0F234`), `_temp`
(`0x0110F240`) and `_sync` (`0x0110F24C`) are the pool keys themselves. The
same three declaration routines serve every work record. The table name test
is skipped when record `+0x08` is null (`0x00D1D8BA..0x00D1D8BF`,
`0x00D1659D..0x00D165A4`), and `0x00D12330` answers `0xFFFE` in that case.

INFERRED. Record `+0x08` is null for a record that is not a Group work. The
`SharedWorkInterface` vtable address is stored only beside its own slot 0 and
in the two `Group::SharedWork` routines above, so no second implementing
class was found. Which constructor arguments reach `0x00CE64A0` for an actor
was not traced.

On that reading actor work has no `ClientSave` or `ClientTemp` table name. Its
client-only storage is the `_save` pool and the `_temp` pool as a whole. A
Group work splits each pool by table name into a global part and a per member
part.

## Script use

INFERRED. `xivl-client-scripts:lua/napi_index.json` has entries for
`_globalSave`, `_globalTemp` and `_memberSave` and none for `_memberTemp`,
`_globalClientSave`, `_memberClientSave`, `_globalClientTemp` or
`_memberClientTemp`. The reading that no shipped script declares those five
rests on that index being complete for table keys.

## Leads for a server

These are consequences of the static reading. None was observed at run time.

- `_globalSave` and `_memberSave` are sync lane tables. The word `Save` in
  the name does not make them client storage, and the native code gives a
  `Save` table and its `Temp` twin the same lane, index word and storage.
- A property hash that names a `_globalClientSave`, `_memberClientSave`,
  `_globalClientTemp` or `_memberClientTemp` member has no registered writer
  on the client.
- A global table value lives in the access object and not in any member
  record. A member table value lives in the record at that member's position.

## Open

- Whether a computed call reaches `0x00CC9A90`, `0x00CC99E0`, `0x00CC8820`,
  `0x00CC7FB0` or the five whole container routines.
- Whether any routine other than `0x00CEB5E0` inserts into the container at
  `+0x38` that `0x00CEB720` searches.
- The class of the object stored at record `+0x10` and what its cell 2,
  loaded at `0x00CE4B09`, does.
- What the object at record `+0x14`, built by `0x00D1AD60`, is for and what
  `0x00D1A900` does with it.
- The container cell `+0x30` bodies that receive the address `0x01377FB9`
  from `0x00CCB97C`, and whether any stores through it.
- The body of `0x00CCB720` on the branch that constructs no `0x14` byte
  object.
- Whether a store to a `+0x218` field outside `0x00CC0000..0x00D40000`
  targets the same object.
- The other hits of the indirect call scan at single offsets, which were not
  matched to this vtable.
- Whether any caller passes a selector byte other than the three values, and
  a run-time read of `0x01377FB9`.
- The descriptor slot `+0x5C` bodies other than `0x00D22CC0`, and whether a
  member table can be declared with a descriptor that is not an array.
- An indirect caller of slots 1 to 8 outside `0x00CE47E0` and `0x00CE4850`.
- What `0x006DAB80` does to the lane table through `0x006DA660`.
- Whether `0x00445D20` compares case or length in a way that admits a name
  other than the exact literal.
- Which constructor path gives an actor work record a null `+0x08`.
- Why `0x00D12330` pushes flag 1 for the save and temporary selectors, where
  the flag has no effect.

## Reproduction

```text
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x006DA290 --stop-address=0x006DA610 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00CE47E0 --stop-address=0x00CE4A90 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00D12330 --stop-address=0x00D12593 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00D1D830 --stop-address=0x00D1DA70 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00D163A0 --stop-address=0x00D16A70 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00D22CC0 --stop-address=0x00D22D2E ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x006C9930 --stop-address=0x006C9BB0 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00CE4250 --stop-address=0x00CE4340 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00CC7FB0 --stop-address=0x00CC7FD3 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00CC89D0 --stop-address=0x00CC8F40 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00CCB920 --stop-address=0x00CCB9CA ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x00CE5D10 --stop-address=0x00CE6240 ffxivgame.exe
```

Read the 28 cells at `0x00FD4334`, the 12 cells at `0x00FD404C`, the eight
literals at `0x00FD43A4..0x00FD4418`, the literals at `0x0110F234`,
`0x0110F240` and `0x0110F24C`, the dword at `0x0130D028`, the cells at
`0x0110EA1C` and `0x0110F804`, and the bytes at `0x0130D422` and `0x0130D423`
from the file with the PE section table. Repeat the rel32 and stored dword
scans for each routine listed as having no reference, and search the listing
for `0x1377fb9`.

# Item transaction internals

This page settles six points that
[item transaction failure and ordering](item-transaction-failure-and-ordering.md#not-established)
and the [item modifier block](../script/item-modifier-work.md#limits) leave
open in the retail 1.23b client: what the three record appenders test, what the
set at request queue `+0x30` holds, which call sets loader byte `+0x0B`, when a
control's finalize slot runs, what the `_item` row lookup does with an id it
cannot resolve, and whether a storage provider is installed on an item
Operator. It does not restate the frame, the queues or the publication path of
those pages.

Labels: STATIC means read from instructions or data in the pinned executable.
INFERRED means a consequence that the cited instructions do not state and that
was not run. UNPROVED means the trace did not reach an answer.

## Inputs

`ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs.

| Tool | Use |
|---|---|
| llvm-objdump 21.0.0, linear disassembly of `.text` | Every instruction range cited below |
| Text search of that listing for a direct `call` or `jmp` target | Every "callers" statement. It does not see a call through a register or a table |
| Direct PE section reads | Vtable cells, the dwords at `0x0130D4F4..0x0130D508`, the bytes at `0x0130D422` and `0x0130D423`, type descriptor names |
| `config/ffxivgame.vtable_slots.jsonl` and `config/ffxivgame.rtti.json` | Class names of vtables |
| zword `decompile` | A first reading of `0x006EF710` only. No claim rests on it |

No client was run.

## Verdict

| Question | Answer | Tier |
|---|---|---|
| What the appenders `0x00764A30`, `0x00764B30` and `0x00764C30` test | The class of the last command of the building batch, through one predicate slot each. A match appends to that command. Any other class starts a new command. An empty list reaches the invalid parameter handler | STATIC |
| Members of the set at request queue `+0x30` | Catalog ids that `_bindSpreadSheetData` recorded for an item outside package key `0xFF` | STATIC |
| What `0x006ED9E0` waits for | For each id, that no bound sheet still holds it as requested and uncached. A satisfied id is erased from the set | STATIC |
| Effect on End | A bound sheet key that is requested and never cached holds publication the same way an unfinished load does | INFERRED |
| What sets loader byte `+0x0B` | Listener slot `+0x08`, `0x006DD900`. The script queue body `0x00D0C070` calls that slot when `0x00CF0AA0` returns null for the Lua state handle of the queue entry. The slot has no direct caller, so other indirect callers are not excluded | STATIC for the site, UNPROVED for completeness |
| When control slot `+0x14` runs | From the engine destroy routine `0x00CDAEB0` when the script entry state dword is `0x10008` or `0x1000A`, and from the walk `0x00CDB5C0`. State `0x10009` takes the `0x00CD5D20` branch and returns without running the slot on that call | STATIC |
| How a server removal reaches it | The element destructor calls slot `+0x14` of the object held at element `+0x80`. `LuaActorImpl` slot 5 calls control slot `+0x74` | STATIC for each link, INFERRED that the held object is a `LuaActorImpl` |
| Unknown catalog id | On the `0x00CAF6B0` route the lookup returns null on every call and records no failed state. An id that no block range holds changes nothing. An id inside a block range but outside its key pairs is appended to a pending vector on each call | STATIC for the route, INFERRED that `_item` takes it |
| Whether that null is permanent | No instruction in the lookup turns a repeated null into a row or into a failure | INFERRED |
| Storage provider on an item Operator | `ItemBase` control slot 6 passes the static object at `0x0134C010` to the `_sync` container when a control with a work record is made. The first dword of that object points to a `WorkMemoryAllocator::Impl<64,800>` | STATIC |
| Behavior when that allocator has no free block | Not traced | UNPROVED |
| Row entry byte `+0x0C` of the action equip widget | Cleared when the entry is appended. Its setter was not reached | UNPROVED |

## Record appenders

STATIC. The ten item command classes share one vtable layout. `ItemCommandBase`
is `0x010570AC`. Slots `+0x04` to `+0x0C` and `+0x1C` are predicates. In the
base they are `0x005C5C80`, which returns 0. A class answers 1 through
`0x00B73290` in exactly one of them.

| Vtable | Class | Slot answering 1 | Append slot |
|---|---|---|---|
| `0x0105715C` | `ItemUpdateCommand` | `+0x04` | `+0x10` is `0x0089B530` |
| `0x01057104` | `ItemLinkUpdateCommand` | `+0x08` | `+0x14` is `0x0089B310` |
| `0x010570D8` | `ItemClearCommand` | `+0x0C` | `+0x18` is `0x0089B260` |
| `0x01057130` | `ItemPackageUpdateStartCommand` | `+0x1C` | none |
| `0x010571B4`, `0x01057188`, `0x0105720C`, `0x01057238`, `0x010571E0` | `UpdateStartCommand`, `UpdateEndCommand`, `UpdateWorkCommand`, `ServerOrderUpdateWorkCommand`, `ServerOrderUpdateWorkEndCommand` | none | none |

In the base and in every class without an entry above, the three append slots
are `0x00776340`, which returns without reading its argument.

Each appender takes the building batch from its receiver and reads the list
head at batch `+0x04` and the last node at head `+0x04`. The command is the
pointer at node `+0x08`.

| Appender | Predicate called on the last command | On 1 | On 0 |
|---|---|---|---|
| `0x00764A30` (item) | `+0x04` at `0x00764A76..0x00764A79` | Calls slot `+0x10` of that command with the appender's stack argument (`0x00764B15..0x00764B19`) | Allocates `0x14` bytes, constructs an `ItemUpdateCommand` through `0x0089BE00` and appends it through `0x0089BCA0` |
| `0x00764B30` (link) | `+0x08` at `0x00764B76..0x00764B79` | Slot `+0x14` (`0x00764C15..0x00764C19`) | Constructor `0x0089BD90` |
| `0x00764C30` (removal) | `+0x0C` at `0x00764C76..0x00764C79` | Slot `+0x18` (`0x00764D15..0x00764D19`) | Constructor `0x0089BD20` |

The compare at `0x00764A5E`, and its twins at `0x00764B5E` and `0x00764C5E`,
tests the last node against the head. Equality means an empty list and calls
`0x009D22B4`. The same test repeats before the append call
(`0x00764AF9`, `0x00764BF9`, `0x00764CF9`).

So the merge of adjacent records is a test of the last command only. A record
of one family that follows a record of another family, a package start or an
update start always makes a new command. Two item records separated by a link
record become two `ItemUpdateCommand` objects.

## The set at request queue `+0x30`

STATIC. The request queue is manager `+0x24`, so the set is manager `+0x54`.
The inserter is the non `0xFF` path `0x006F5380` of the `_bindSpreadSheetData`
native, as recorded in
[item reference natives](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/nameplate-group-native-contract.md#item-reference-natives).
The instructions are `0x006F53B2..0x006F53CB`: the owner's manager comes from
`0x006F51A0`, the key is the catalog id at item `+0x24`, and the insert is
`0x007213F0` on manager `+0x54`. The insert happens only when `0x006DFFC0`
finds the id inside a key range of the sheet (`0x006F53A9..0x006F53B0`).

A text search finds two direct callers of `0x006ED9E0`: the load pass at
`0x006EFA79`, and `0x006F6C57`, which belongs to the resume checker of the
[virtual item page](../script/virtual-item-creation.md#completion-predicate).

`0x006ED9E0` returns 1 at once for an empty set (`0x006ED9EE..0x006ED9F2`).
Otherwise it walks the set. For each node it passes the id at node `+0x0C` to
`0x00763240` on the object at `[[R]+0x04]+0x118`, where `R` is the result of
`0x00CC7510` (`0x006ED9FB..0x006EDA55`).

`0x00763240` walks the container at that object `+0x04`, which `0x00767120`
fills with the sheet argument of `0x006F5380` (`0x00767131..0x00767134`).
For each sheet it calls the
key classifier `0x006EB5A0` and returns 0 as soon as one sheet answers 1
(`0x00763284..0x00763294`). It returns 1 when no sheet answers 1. The
classifier results are in
[asynchronous completion](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/spreadsheet-native-contract.md#asynchronous-completion):
0 for a key in the row map, 1 for a key in the requested set at sheet `+0xB8`
and absent from the row map, 2 for a key in neither.

Back in `0x006ED9E0`, a result of 1 erases the node through `0x007203A0` and
continues (`0x006EDA5E..0x006EDA7D`). A result of 0 returns 0 at once
(`0x006EDA7F`). The walk returns 1 when it reaches the end.

So an id leaves the set on the first pass at which every bound sheet either
holds its row or no longer lists it as requested. The update start
`0x006DD8C0` writes only manager `+0x61`, `+0x64` and `+0x68`, so it does not
clear the set. Its other writers were not enumerated.

INFERRED. A script that binds a sheet for an item, with a key that the sheet
requests and never caches, holds the terminator of every later deferred End of
that manager. This is a third stall condition beside the two in
[defer flag and stalls](item-transaction-failure-and-ordering.md#defer-flag-and-stalls).
How a requested key becomes a cached row is open in the spreadsheet contracts.

## Loader byte `+0x0B`

STATIC. `ItemSheetLoader` (vtable `0x00FD5A30`) derives from
`Component::Lua::GameEngine::ExecuteScriptListenerInterface` (vtable
`0x00FD403C`, written first at `0x006DFA17`). Its slot `+0x04` is `0x006E0EF0`
and its slot `+0x08` is `0x006DD900`. `0x006DD900` writes 1 to byte `+0x0B`,
and when byte `+0x0D` is not 0 it tail calls slot 0 with 1
(`0x006DD900..0x006DD916`). Slot 0 is `0x0071B5A0`, which runs the destructor
`0x006DFA60` and then calls `0x009D1B17`. `0x006E0EF0` has the same `+0x0D` test after
its own work (`0x006E0EFD..0x006E0F0F`).

One reader of `+0x0B` was found. `0x006DD8E0` takes a loader as its stack
argument. When byte `+0x0A` or byte `+0x0B` is 1 it calls slot 0 with 1.
Otherwise it writes 1 to byte `+0x0D` (`0x006DD8E0..0x006DD8FC`). A scan of
`.text` for a rel32 `call` or `jmp` to `0x006DD8E0`, and of the whole file for
that dword, finds nothing, so how it is reached is UNPROVED. No other writer
of `+0x0D` was looked for.

The submission route is in
[first-stage submission](../script/virtual-item-creation.md#first-stage-submission).
The queue body `0x00D0C070` reads the head entry: a Lua state handle, the path
string at entry `+0x08`, the listener at `+0x5C` and a byte at `+0x60`
(`0x00D0C0D4..0x00D0C126`).

| Step | Site | Effect |
|---|---|---|
| The state's status byte equals 1 | `0x00D0C12A..0x00D0C131`, through `0x00CF39C0` and `0x00DCEAB0`, which returns the byte at state `+0x06` | The entry stays queued and the body returns |
| Thread record lookup | `0x00D0C137..0x00D0C14B`, `0x00CF0AA0` with the state handle, on the object at `+0x1C0` of the engine pointer that the queue owner holds | A null result takes the next row |
| Null record | `0x00D0C14D..0x00D0C161` | A non null listener gets slot `+0x08` with the path string. The entry is then popped through `0x00D0DF60` |
| Record found, `0x00CCD340` answers nonzero | `0x00D0C16B..0x00D0C174` | The entry stays queued and the body returns |
| Record found, `0x00CCD340` answers 0 | `0x00D0C1F8..0x00D0C259` | The entry is popped through `0x00D0DF60`. The global named by the string `require` at `0x0110F174` is called with three arguments: the path, the listener as a light userdata (`0x00CF32C0 -> 0x00DCE380`, type tag 2) and the byte |

So byte `+0x0B` records that the entry was popped without the `require` call
because `0x00CF0AA0` found no record for the entry's state handle. That this
means the submitting Lua state was no longer registered as a thread, and that
a status byte of 1 is the Lua yield status, are INFERRED.

The load pass `0x006EF710` does not read `+0x0B`. The loader reset
`0x006DFAD0` clears bytes `+0x08` to `+0x0C` (`0x006DFB19..0x006DFB25`), and
the null record row does not call slot `+0x04`, the one writer of `+0x0A` read
here. With `+0x0A` clear the pass keeps the request (`0x006EF9AB..0x006EF9AF`).
INFERRED: a held item request dropped this way never retires and holds
publication.

The call of listener slot `+0x04` is made from inside the `require` call and was
not traced. A text search cannot enumerate indirect calls of slot `+0x08`, so
other callers are not excluded.

## When the finalize slot runs

STATIC. Two sites dispatch control slot `+0x14` through the thunk
`0x00CCC9E0`: `0x00CE252F` in `0x00CE24C0`, and `0x00CDB6AC` in `0x00CDB5C0`.
Those are its only direct callers.

`0x00CE24C0` has one direct caller, `0x00CDAF72` in the engine destroy routine
`0x00CDAEB0`. Let S be the dword at script entry `+0x08`. The cells
`0x0130D4FC`, `0x0130D500` and `0x0130D504` hold `0x10008`, `0x10009` and
`0x1000A` in the file.

| S | `0x00CDAEB0` | Slot `+0x14` |
|---|---|---|
| `0x10009` | `0x00CE16F0` answers 1 and `0x00CE1710` answers 0. The routine calls `0x00CD5D20` on engine `+0x1CC` and returns (`0x00CDAEDE..0x00CDAEF2`, `0x00CDB090..0x00CDB0DA`) | Not called on this call |
| `0x1000A` | Both answer 1. The routine runs `0x00CDAEF8..0x00CDAF46` and continues | Called (`0x00CE24E3..0x00CE252F`) |
| `0x10008` | `0x00CE16F0` answers 0. The routine continues | Called |
| Any other value | Continues | Not called. `0x00CE24C0` returns at `0x00CE2545` |

The names of the three states were not established. `0x00CDB0B2` is the only
direct caller of `0x00CD5D20`. `0x00CD5D20` queues nothing. It is a report
that calls handler slot `+0xAC` (`0x00CD5D5D..0x00CD5D6F`), which is the
`ret 8` stub `0x00CD2FA0` in the three handler vtables, and `0x00CDAEB0` then
returns at `0x00CDB0DA` with the entry unchanged. The trace is on the
[control lifecycle page](../script/control-lifecycle-and-key-allocation.md#state-0x10009-a-report-and-a-return).

`0x00CDAEB0` has six direct callers: `0x00CC7382`, `0x00CDB16E`, `0x00CDB21B`,
`0x00CE278A`, `0x00CE27DF` and `0x00CE290E`. The first is the wrapper
`0x00CC7370`, which resolves the script entry of a control through
`0x00CD7A30`. Control slot `+0x74` is `0x006DBEA0` in `ActorBase`, `CharaBase`,
`PlayerBase`, `NpcBase`, `MyPlayer`, `ItemBase` and `WidgetBase`, and it only
calls that wrapper (`0x006DBEA0..0x006DBEAA`).

The route from a server removal:

1. Opcode `0x00CB`, and the element deletes of `0x0007`, reach the element
   destructor `0x004DB6A0`, as listed in
   [release](../actor/client-actor-pools-and-release.md#release).
2. With a holder at element `+0x80` (`0x004DB700..0x004DB708`), `0x004DB70C`
   calls `0x00574900`. That calls slot `+0x14` of the object the holder points
   to (`0x00574930..0x0057493B`), then slot 0 of the same object with 1
   (`0x00574945..0x00574951`). The wrapper `0x00574A60` makes the same slot
   `+0x14` call earlier for the callers listed in
   [single area removal](../actor/current-area-master-list.md#single-area-removal).
3. For `LuaActorImpl` (vtable `0x00FDFB2C`) that slot is `0x00763480`. It calls
   `0x006E11B0` and then slot `+0x74` of the control at its `+0x08` through
   `0x006DBE10` (`0x0076349B..0x007634A4`). That the held object is a
   `LuaActorImpl` is INFERRED, as on the linked page.
4. `0x006DBEA0 -> 0x00CC7370 -> 0x00CDAEB0`, and with S at `0x10008` or
   `0x1000A`, `0x00CE24C0 -> 0x00CCC9E0`.
5. For `CharaBase`, `PlayerBase` and `NpcBase` the slot is `0x006FA7E0`. With
   Y as the object at `[[R]+0x04]`, where `R` is the result of `0x00CC7510`,
   it calls `0x0076F010` on Y `+0xEC`, erases the actor's ended batches
   through `0x00766B30` on Y `+0xE8`, calls `0x006F6900`, and with a manager
   at control `+0xD8` calls `0x006F9040` (`0x006FA7FA..0x006FA827`).
   `MyPlayer` reaches the same body through `0x00706A96`.

The second site, `0x00CDB5C0`, sets engine byte `+0x225`, walks a table of the
Lua state and calls slot `+0x14` on each control it finds, with no test of S
(`0x00CDB5FD`, `0x00CDB660..0x00CDB6AC`). The key it pushes for that table is
the cell `0x0130D4FC`, which holds `0x10008` (`0x00CDB615`), so a `0x10009`
entry is reached only if it sits in that table. That the helper calls on engine
`+0x04` form a table walk is a reading of their order and was not traced
into the helpers. Its direct callers are `0x00CC965A`,
`0x00CC9B77` and `0x00CDC074`. They were not traced. INFERRED: it is the engine
wide teardown.

INFERRED. A character control whose entry is in state `0x10009` when its
element is destroyed keeps its item manager, its load requests and its ended
batches past that call, because `0x00CDAEB0` returns before the slot `+0x14`
dispatch and no later destroy is queued. The entry itself is released through
`0x00CD8210`, as on the
[control lifecycle page](../script/control-lifecycle-and-key-allocation.md#release-of-a-tentative-record).
Whether that release runs slot `+0x14` was not traced here. The
[delivery pass](item-transaction-failure-and-ordering.md#receipt-queue-and-execution)
can still erase the ended batches earlier, because it tests the Lua control and
the actor map and not the manager.

## Unknown catalog id

STATIC. The row lookup of the `_item` loader is slot 6 of the sheet,
`0x00CAF760` on `ExcelSheet` (vtable `0x0110C6D4`), and the busy test before it
is slot 1, `0x00CAF650`. The route selection and the cache mode are in
[unresolved rows](../script/item-sheet-record-fields.md#unresolved-rows). The
points below add the block side of `0x00CAF6B0`. Slot 6 reaches it only when
sheet `+0x3C` is not 0 (`0x00CAF760..0x00CAF764`, `0x00CAF7A9`). That `_item`
takes this route is INFERRED on the linked page, and the rest of this section
depends on it.

A block answers for an id when block `+0x14 <= id < +0x18` (`0x00CC26C0`).
`0x00CAF6B0` walks the block vector at sheet `+0x2C` and stops at the first
block that answers (`0x00CAF72C..0x00CAF747`).

| Id | Path | State change |
|---|---|---|
| Outside every block range | The walk ends at `0x00CAF720` and the function returns 0 | None |
| Inside a block range, outside every key pair of that block | `0x00CC3A90` calls `0x00CC3730`. `0x00CC2700` scans the pairs of a start key and a count at block `+0x44` and returns -1. `0x00CC2790` branches at `0x00CC27A0` to return 0, and `0x00CC37D0` appends the id to the vector that block `+0x24` points to, through `0x00559540` (`0x00CC3AA2..0x00CC3AA5`, `0x00CC382C..0x00CC3834`) | One dword appended on each call |
| Inside a key pair, null at block `+0x5C`, string at block `+0x54` | `0x00CC2640` issues a request with -1 among its arguments, stores its result at block `+0x50`, frees the string and adds 1 to block `+0x20` (`0x00CC28D1..0x00CC28D9`, `0x00CC26A0`). The id is appended to the same vector | Block `+0x20` is 1 higher until `0x00CC39F0` lowers it |
| Inside a key pair, `0x00CC2790` answers 1 | `0x00CC3730` issues the row request, records it at block `+0x28` and adds 1 to block `+0x20` (`0x00CC3751..0x00CC37B2`) | Block `+0x20` is 1 higher until `0x00CC39F0` lowers it |

Every row returns null on that call (`0x00CAF751..0x00CAF757`). Block `+0x20`
is what the busy test reads (`0x00CC26B0`). `0x00CC39F0`
subtracts 1 from it at five sites (`0x00CC3A0F` to `0x00CC3A77`). Its callers
were not read. The table does not list every arm of
`0x00CC2790`. With null at block `+0x5C` and at `+0x54` it returns 0 when
block `+0x50` is not 0 (`0x00CC28E5..0x00CC28E9`), and that id is also
appended.

The one reader found for the vector at block `+0x24` is `0x00CC3850`, which
`0x00CC39F0` calls when its third stack argument is -1
(`0x00CC3A00..0x00CC3A0A`). It calls
`0x00CC3730` again for each stored id, ignores the result, and frees the
vector (`0x00CC392B..0x00CC39D8`).

INFERRED. For an id that the installed `_item` sheet does not hold, each call
of `0x006DFB50` returns 0 and the load pass repeats it on its next run. Nothing
in the lookup marks the id as failed, so the null is permanent for as long as
the block ranges and key pairs do not change. The second row of the table
also grows the pending vector by four bytes on each pass. Which of the first
two rows a given absent id takes depends on the block ranges and key pairs of
the installed sheet, which were not read here.

## Storage provider on an item Operator

STATIC. Neither `0x0076BAD0` nor `0x006F7880` installs one. `0x0076BAD0` only
gets the building batch through `0x0076B950` and appends the update start
through `0x0075F720`. `0x006F7880` moves staged packages into the committed map.
Its own body makes only direct calls, none through an Operator vtable. Its
callees were not followed.

The install comes from control construction.

1. The control factory `0x00CD9360` attaches the work record to the new script
   entry through `0x00CE1EC0` at `0x00CD9945`, when entry `+0x14` holds no
   wrapper yet (`0x00CD9902..0x00CD9907`). The wrapper is a 4 byte object made
   around the record by `0x00D12230`. An earlier call at `0x00CD9740` passes a
   null wrapper.
2. With a non null wrapper, `0x00CE1EC0` stores it at entry `+0x14` and calls
   `0x00D11A40` (`0x00CE1F14..0x00CE1F23`), which jumps to `0x00CE3FF0`. That
   passes the dword at record `+0x04` to `0x00CE1F40`.
3. Record `+0x04` is the first constructor argument (`0x00CE64CB..0x00CE64CF`).
   The maker `0x00CEAF60` produces it by a dynamic cast of the Operator from
   `WorkOperatorInterface` to `Work::Memory::Operator` (`0x00CEAF91..0x00CEAFA2`,
   type descriptors `0x0130CE20` and `0x0130CE60`).
4. `0x00CE1F40` calls control slot `+0x18` through the thunk `0x00CCC9F0` with
   that Operator (`0x00CE1F71..0x00CE1F85`). This is the thunk's only direct
   caller.
5. `ItemBase` (vtable `0x00FD5484`) slot 6 is `0x006DD540`. It calls Operator
   slot `+0x38` with `0x0134BFD0`, slot `+0x34` with `0x0134BFF0` and slot
   `+0x3C` with `0x0134C010` (`0x006DD545..0x006DD56D`).
6. Operator slots `+0x34`, `+0x38` and `+0x3C` are `0x00CCBB30`, `0x00CCBB70`
   and `0x00CCBBB0`. Each selects one container from the vector at Operator
   `+0x0C` by an index byte (`0x01377FB9`, `0x0130D422` and `0x0130D423`) and
   jumps to container slot `+0x38`. `0x00CCBBB0` returns instead when that
   container pointer is null (`0x00CCBBD6..0x00CCBBDA`). The file bytes at
   `0x0130D422` and `0x0130D423` are 1 and 2. `0x01377FB9` lies past the raw
   data of `.data`, so the file gives it no value. For `SyncContainer`
   (vtable `0x0110EF34`) slot `+0x38` is `0x00CFE640`. That index 2 is the
   `_sync` container is recorded on the
   [modifier block page](../script/item-modifier-work.md#applying-the-block).
7. `0x00CFE640` returns when the dword its argument points to is 0, or when
   container `+0x0C` is already set (`0x00CFE669..0x00CFE67D`). Otherwise it
   stores the argument at container `+0x0C` (`0x00CFE6F6`). When the container
   buffer is not empty it calls slot `+0x18` of the object at container `+0x08`
   before the store, and when the temporary that call fills is not empty it
   calls slot `+0x1C` of the same object after the store
   (`0x00CFE6A8..0x00CFE6B6`, `0x00CFE6FF..0x00CFE70E`).

The object at `0x0134C010` is built by the static initializer `0x00F19080`
through `0x0077D420 -> 0x0077C2E0`. That allocates `0xC814` bytes, constructs
them through `0x0077B2F0` and stores the pointer in the first dword
(`0x0077C30A..0x0077C33F`). `0x0077B2F0` writes vtable `0x00FE0164`, cataloged
as `Component::Lua::GameEngine::WorkMemoryAllocator::Impl<64,800>`
(`0x0077B330`). It then links a chain of pointers from object `+0x09` to
`+0xC809` in steps of `0x40` bytes and stores the two bounds at `+0xC80C` and
`+0xC810` (`0x0077B325..0x0077B351`). That span is `0xC800` bytes, which is
800 steps of 64 bytes. The initializers of `0x0134BFD0` and `0x0134BFF0` construct
only the member at `+0x04` (`0x00F18FE0..0x00F18FE7`, `0x00F19040..0x00F19047`),
and a scan of the file for either address as a dword finds only the push in
slot 6 and the exit handlers `0x00F33070` and `0x00F33080`. Both addresses lie
past the raw data of `.data`, so the image loads them as 0.

So the `_sync` container of an item Operator gets a provider on the first
control built with that Operator's work record, and the other two containers
do not, because the first dword of their static objects stays 0. The last
clause is INFERRED from the absence of another reference.

The same slot exists per class with its own static objects: `0x006DE3E0`
(`MyPlayer`), `0x006DE610` (`NpcBase`), `0x006DEAC0` (`PlayerBase`),
`0x006DECE0` (`SpreadSheet`), `0x006DEE90` (`WidgetBase`) and `0x006DD1F0`
(`GroupBase`). In `ActorBase`, `CharaBase` and the classes that share
`0x006DBE80`, slot 6 returns at once.

INFERRED consequences for the
[modifier block](../script/item-modifier-work.md#applying-the-block). The
order of the two events was not traced.

- A block applied before any control exists takes the branch with no provider,
  as that page describes. The provider is then installed with a buffer that is
  not empty, through the access calls of step 7.
- A block applied after a control exists takes the provider branch of
  `0x00CFE800`.

INFERRED. The template arguments are a block size of 64 bytes and a count of
800, which fits the chain the constructor builds. `0xC814` is 51,200 bytes
plus 20. The item `_sync` storage of all held controls would then come from
one pool of 800 blocks. The allocator bodies (slots `0x0077B390`,
`0x0077B3C0`, `0x0077B370`, `0x0077AD90`) were not read.

## Action equip row byte `+0x0C`

STATIC. `0x0051B490` builds a row entry of its first stack argument at `+0x00`,
its second at `+0x04`, a zero dword at `+0x08`, and zero bytes at `+0x0C` and `+0x0D`
(`0x0051B4BE..0x0051B4CE`), and appends it to the vector at widget `+0x4FC`
through `0x005308A0`. After the append it releases a non null temporary at
`+0x08` through slot `+0x04` of that object (`0x0051B4EE..0x0051B4FB`), the
same release form as the row handle helper `0x0078E260`.

The [action equip widget page](../script/native-action-equip-widget.md) names
the two arguments as a sheet and an id.

UNPROVED. The writer that sets `+0x0C` was not reached from the item trace.
That the dword at `+0x08` is a sheet row handle is INFERRED from the release
form only. `0x00500310` and `0x004F5BC0` were not read for this page.

## Open

- Other writers and erasers of the set at manager `+0x54`, and whether
  anything clears it when a control is finalized.
- How a key in the requested set of a `SpreadSheet` becomes a cached row or
  leaves the set without one.
- The caller of listener slot `+0x04`, and any caller of slot `+0x08` beside
  `0x00D0C15D`.
- How `0x006DD8E0` is reached, and what else writes loader byte `+0x0D`.
- Whether the object held at element `+0x80` is always a `LuaActorImpl`, and
  whether its slot `+0x14` runs both from `0x00574A60` and from `0x00574900`
  for one element.
- Whether `_item` takes the `0x00CAF6B0` route at run time.
- The names of script entry states `0x10008`, `0x10009` and `0x1000A`, the
  writer of entry `+0x08`, and what runs slot `+0x14` for a `0x10009` entry
  after `0x00CDAEB0` returns.
- The callers of `0x00CDB5C0`.
- The source of the block ranges and key pairs of `_item`, and so which path
  a given absent id takes.
- Any reader of block `+0x24` other than `0x00CC3850`.
- The allocator's behavior with no free block, and what the two access calls
  of `0x00CFE640` do with an existing buffer.
- The setter of the action equip row entry byte `+0x0C`.
- Recovery after the invalid parameter call, the null read or a subscript
  exception, which the failure page also leaves open.
- Run-time behavior. No client was run.

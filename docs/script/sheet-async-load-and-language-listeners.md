# Multi-key async sheet load and Excel language listeners

This page covers two parts of the sheet runtime. The first is the path behind
the natives `_loadMultiKeyAsync` and `_onLoadMultiKeyAsync`: what moves a
requested key into the row map of a `SpreadSheet` control, which is the
condition the completion poll waits for, and what the file side does while a
key waits. The second is the `ExcelLanguageEvent` listener set of
`ExcelModule`: the add, remove and notify slots, what each of the three
listener classes does when notified, and what `ExcelSheetKeeper` and
`ExcelSheetWaiter` still hold after a language change.

Existing records own the neighbouring facts and are linked, not repeated:

- The request native, the pending node and the poll of the multi-key load are
  in the `xivl-client-structs` record of the `SpreadSheet` natives,
  [asynchronous loads](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/spreadsheet-native-contract.md#asynchronous-loads)
  and
  [asynchronous completion](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/spreadsheet-native-contract.md#asynchronous-completion).
- The single key contract is in
  [fire contracts of state callbacks](state-callback-fire-contracts.md#_onloadkeyasync).
- The block side of a row lookup is in
  [item transaction internals](../net/item-transaction-internals.md#unknown-catalog-id).
- Cache modes and the sheet teardown on a language change are in
  [sheet cache load modes](../resource/sheet-cache-load-modes.md).
- The `ExcelLanguageEvent` class table and the body of the
  `Application::Rapture` override are in
  [session control opcodes](../net/session-control-opcodes.md#the-second-sender-and-its-owner).
- The list at `+0x18C` that `0x00CC73E0` maintains, and the walk that calls
  control slot 4 from it, are in
  [enrolling the control before the install](../net/item-registry-residual-callers.md#enrolling-the-control-before-the-install)
  and
  [upstream control slot 4](../resource/sqwt-command-parameter-consumer.md#upstream-control-slot-4).

## Input and method

The input is retail 1.23b `ffxivgame.exe`, PE32 x86, image base `0x00400000`,
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs.

Instructions were read with `llvm-objdump -d` over the cited ranges. Strings,
vtable cells and RTTI type descriptor names were read from the file with
python3, using the PE section table for the VA to file offset map. Reference
sets come from a python3 scan of the file: every `E8` or `E9` rel32 in `.text`
that resolves to the target, and every absolute dword equal to the target. A
scan of that kind does not find a call made through a register or a vtable
slot. Class names for vtables were checked against `config/ffxivgame.rtti.json`.
No client code ran.

## Verdict

| Claim | Tier |
| --- | --- |
| `_loadMultiKeyAsync` (`0x00FD7838`) is pushed only at `0x007476EA`. Its registrar loads the native `0x006E6910` at `0x00747637`. `_onLoadMultiKeyAsync` (`0x00FD4DF8`) is pushed only at `0x0070A651` in `0x0070A580`, whose only direct caller is `0x0076A5EF` in the poll `0x0076A490` | STATIC |
| The poll fires `_onLoadMultiKeyAsync` on a `WidgetBase` control with the sheet as an object and the two range bounds as ints, when every key kept in the node classifies 0 through `0x006EB5A0` | STATIC, linked record |
| A node whose key vector is empty completes on the first poll that reaches it. The request keeps only keys inside a key range of the backing sheet | STATIC |
| The poll does not test the `SpreadSheet` cast for null before it classifies a key | STATIC |
| A requested key moves from the requested list at `SpreadSheet +0xB8` to the row map at `+0xC4` only in `0x006F8880`, slot 4 of the `SpreadSheet` vtable `0x00FD7744` | STATIC for the body, INFERRED that no other routine does it |
| `0x006F8880` asks slot 6 of the `ExcelSheet` at `+0xB4` once on each call for each listed key that is not yet in the row map, and keeps the key listed while that slot returns null | STATIC |
| The request calls `0x00CC73E0` with the control and the flag 1, and `0x006F8880` calls it with the flag 0 when the requested list is empty. What the two flags do to the list at `+0x18C` of the object behind the call context is in the linked record | STATIC for the two calls, linked record for the list |
| The walk of that list that calls control slot 4 | linked record, not read again here |
| On a sheet with a nonzero cache value, a slot 6 call for a key with no cache entry reaches `0x00CC3730`. That routine issues a row request with no test for an outstanding request for the same key. The row response `0x00CC3240` inserts a cache entry for the key when the cache has none | STATIC |
| `0x00CC37D0` appends one dword to the vector at block `+0x24` on each call with no duplicate test. Its one direct caller is `0x00CC3AA5` and the one direct caller of the drain `0x00CC3850` is `0x00CC3A0A`, the arm for callback id -1 | STATIC |
| While the offset file of a block is outstanding, each slot 6 call for a key of that block appends the key again, and the offset response issues one row request for each stored copy | STATIC for each step, INFERRED for the chain |
| The block callback `0x00CC39F0` is slot 1 of the `ExcelSubSheet` vtable `0x0110DC94` | STATIC |
| `ExcelModule` vtable `0x01108C00` slot 7 `0x00C98900` adds a listener pointer to the deque at module `+0x18` when it is absent. Slot 8 `0x00C98830` removes it. Slot 5 `0x00C983E0` notifies | STATIC |
| Slot 5 calls slot 1 of each listener in deque order, then destroys every sheet, then requests the master document again | STATIC |
| Notify order equals insertion order | STATIC, from the append in slot 7 and the forward walk in slot 5 |
| The call sites of slots 5, 7 and 8, and so which listeners are registered and in which order | UNPROVED |
| `Application::Rapture` holds its `ExcelModule` at `+0x5C`. The object at `+0x58` that its listener calls is the result of `0x004B2B80`, which the linked font record names `RaptureFontModule`, and the three cells of `0x00D34DC0` are the line-break delimiter strings of the linked text record | STATIC for the stores, linked record for the two names |
| The `CompletionModule` listener `0x00C9C540` runs the reset `0x00C9C350` on the whole module. The `Text::Localize` listener `0x00CB8AE0` destroys every per sheet object in its map through `0x00CB8A40` | STATIC |
| Neither of those two listeners makes a direct call to a request routine. `Localize` builds an entry on a lookup miss in `0x00CB8AF0`, choosing a class by the dword that slot `+0x18` of the object at `Localize +0x04` points to | STATIC for the lookup, INFERRED that this is the reload and that the dword is the module language |
| `ExcelSheetKeeper` holds a raw pointer at `+0x04`, used as the receiver of `ExcelSheet` slot 6, and, for each key, a count, the row object that slot 6 returned and its data pointer. `ExcelSheetWaiter` holds a key, a row object and a data pointer for each slot, and no sheet pointer | STATIC |
| Neither class is an `ExcelLanguageEvent`. The `ExcelSheet` destructor erases its waiter map at `+0x54` without calling a waiter | STATIC |
| A keeper built before a language change keeps the pointer to the destroyed sheet, because `0x0056D890` builds a keeper only for a null slot | INFERRED |

## Multi-key request and callback

The linked `xivl-client-structs` record states the request, the node layout
and the poll. The points below were confirmed here against the instructions
and add what that record leaves open.

STATIC. The name literal `0x00FD7838` has one reference, the push at
`0x007476EA` in the registrar `0x00747600`. The registrar loads `0x006E6910`
into `ESI` at `0x00747637` and passes it to the closure builder `0x00746D60` at
`0x0074767A`. `0x006E6910` has no other reference. The callback literal
`0x00FD4DF8` has one reference, the push at `0x0070A651`. `0x0070A580` has one
direct reference, the call at `0x0076A5EF`. `0x0076A490` has one, the call at
`0x0076DAC1`, and `0x0076E620` has one, the call at `0x006E6A11`.

STATIC. `0x006E6910` reads argument 0 and argument 1 as ints through
`0x005819A0` (`0x006E6962`, `0x006E699C`) and argument 2 through `0x0071C190`
(`0x006E69D2`). It converts argument 2 to an identity through `0x00CC73B0`
(`0x006E69EF`) and calls `0x0076E620` on the pointer at `+0xFC` of the object
that `0x00CC7510` leads to (`0x006E69DC..0x006E6A11`). That is the same
pointer chain the single key native `0x006E68B0` uses.

STATIC. `0x0076A490` and `0x0075CEA0` receive the same `ECX` from `0x0076DAB0`
(`0x0076DAB7..0x0076DAC1`). The single key routine reads a 12 byte record at
`+0x00` and the multi-key routine walks a list whose header is at `+0x0C` and
whose count is at `+0x14` (`0x0076A4B7..0x0076A4C6`). This supports the join
that [fire contracts of state callbacks](state-callback-fire-contracts.md#request-side)
marks INFERRED: one object carries both pending structures.

### Operands

STATIC. `0x0070A580` receives the call context, the sheet and the two bounds
as stack arguments and the cast control in `ECX`. It appends the sheet through
`0x00748F20` (`0x0070A60B..0x0070A623`) and each bound through `0x00585020`
(`0x0070A628..0x0070A645`), builds the name at `0x0070A64A..0x0070A659` and
calls `0x00CC7A90` with the call context in `ECX`, the control as the receiver
and the three entry list (`0x0070A666..0x0070A678`). `0x00748F20` is the
object appender and `0x00585020` an int appender of
[the operator vector](../event/event-base-callback-arguments.md#operator-vector).

| Position | Lua type | Source |
| --- | --- | --- |
| receiver | object | The control whose identity argument 2 of the request gave, cast from `LuaControl` (`0x01270B4C`) to `WidgetBase` (`0x012C1964`) at `0x0076A5C4..0x0076A5D3` |
| 1 | object | The `SpreadSheet` the request was made on |
| 2 | number | Node `+0x10`, argument 0 of the request |
| 3 | number | Node `+0x14`, argument 1 of the request |

The bounds are the requested ones. They are not narrowed to the keys that the
node kept.

### Completion condition

STATIC. For each node the poll classifies the keys of the node vector from the
cursor at node `+0x28` through `0x006EB5A0` and advances the cursor while the
result is 0 (`0x0076A532..0x0076A57F`). The node completes when the cursor
equals the vector length and no node completed earlier in the same call
(`0x0076A585..0x0076A5A6`). The byte at `ESP+0x17` that enforces the second
condition is set at `0x0076A5B6` and never cleared in the call. Later nodes
still advance their cursors in that call.

STATIC. Three cases follow from that range and from the request loop
`0x0076E7C7..0x0076E83E`:

- The request keeps a key only when `0x006DFFC0` answers true, which is a
  test against the pairs of a start key and a length that slot 14 of the
  `ExcelSheet` at `SpreadSheet +0xB4` returns (`0x006DFFC0..0x006E0056`). A
  range with no such key leaves the vector empty, and the node completes on
  the first poll that reaches it with no load at all.
- A result of 1 or 2 from the classifier stops the cursor. Result 2 means the
  key is in neither the row map nor the requested list. The poll has no
  branch that drops such a node, so it stays pending until its keys are loaded
  by some other request or the node is replaced by a new request with the
  same sheet and control.
- The cast of the sheet identity at `0x0076A50A..0x0076A52E` is stored without
  a null test, and `0x006EB5A0` is entered with it as `ECX` at `0x0076A56E`
  when the vector is not empty. The single key routine tests the same cast
  (`0x0075CED0..0x0075CEE5`). What happens when the sheet control is gone
  while a multi-key node with keys is pending was not established.

STATIC. When the control identity at node `+0x0C` does not resolve
(`0x0076A5BB..0x0076A5C2`), no script call is made. The keys are released
through `0x006F63A0` and the node, a `0x30` byte allocation, is unlinked and
freed either way (`0x0076A5F4..0x0076A6AF`).

## From the requested list to the row map

### Request

STATIC. `0x006F0D80` takes the call context and a key. It scans the pairs from
slot `+0x38` of the object at sheet `+0xB4` (`0x006F0D86..0x006F0E26`). The
vtable of that object class is `0x0110C6D4`, `ExcelSheet`, where slot 14 is
`0x00CAF350`.

| Key | Range | Effect |
| --- | --- | --- |
| In a pair, present in the row map at `+0xC4` | `0x006F0E6E..0x006F0EC0` | Adds 1 to the counter at row node `+0x10` |
| In a pair, absent from the row map | `0x006F0ECA..0x006F0F01` | Appends the key to the list at `+0xB8` with no test for a copy already listed, then calls `0x00CC73E0` on the call context with the sheet and the value 1 |
| In no pair | `0x006F0E2C..0x006F0E62` | No list change. Runs only the notifier test on `+0xCC`, `+0xD0` and `+0xD4` |

`0x00CC73E0` and the list routine `0x00CDAA30` behind it are recorded in
[enrolling the control before the install](../net/item-registry-residual-callers.md#enrolling-the-control-before-the-install):
a nonzero flag links the record of the control into the list at `+0x18C`
when it is absent, and flag 0 takes it out, at once or through the container
at `+0x198` while the walk is running. The instructions
`0x00CC73E0..0x00CC73FD` and `0x00CDAA37..0x00CDAB0F` were read again here and
agree with that table. The call at `0x006F0F01` passes the flag 1.

### Drain

STATIC. `0x006F8880` has no rel32 reference and one data reference, the cell
`0x00FD7754`, which is slot 4 of the `SpreadSheet` vtable `0x00FD7744`. It
walks the list at `+0xB8` from the head (`0x006F88AD..0x006F88DE`).

| Step | Locator | Observation |
| --- | --- | --- |
| Already a row | `0x006F88F7..0x006F899B` | Looks the key up in the row map through `0x0071CAC0`. A hit adds 1 to the row counter at node `+0x10` and unlinks the list entry, a `0x0C` byte allocation |
| Row probe | `0x006F89A0..0x006F89C8` | Otherwise calls slot `+0x18` of the object at `+0xB4` with the key, through the wrapper `0x0078E220`. `0x0078E270` tests the result for null |
| Not ready | `0x006F89CC..0x006F89DC` | A null result leaves the entry listed and moves to the next one |
| Build | `0x006F89E1..0x006F8BD0` | A nonnull result is read column by column. The column count comes from slot `+0x44`, the presence test from slot `+0x40` and the column type from slot `+0x08`, which selects a typed reader through the ten entry jump table at `0x006F8C88` |
| Insert | `0x006F8BD6..0x006F8C39` | Inserts the built row under the key through `0x00747ED0` on the map at `+0xC4` and unlinks the list entry |
| Stand down | `0x006F8C5C..0x006F8C6C` | When the list count at `+0xC0` is 0 after the walk, calls `0x00CC73E0` with the sheet and the value 0 |

So on this path the classifier result 0 that the poll waits for is produced
by this routine, on the first call at which `ExcelSheet` slot 6 returns the
row. The insert at `0x006F8BE6` is the one row map insert found on this path.
A census of every writer of the map was not made. `0x006F8880` ends in
`ret 8` (`0x006F8C84`) and reads its first stack argument as the receiver of
`0x00CC73E0` (`0x006F8C65`). Its caller is the walk recorded under
[upstream control slot 4](../resource/sqwt-command-parameter-consumer.md#upstream-control-slot-4),
which was not read again here.

### What a waiting key costs on the file side

STATIC. Slot 6 of `ExcelSheet` is `0x00CAF760`. With sheet `+0x3C` equal to 0
it only asks the cache at `+0x40` through slot `+0x18`. It returns null on a
miss, and also when slot `+0x08` of the cached object returns null or a
pointer that fails `0x00C9A5F0`, after calling slot `+0x04` of that object
(`0x00CAF760..0x00CAF7A6`). With a nonzero value it jumps to `0x00CAF6B0`,
which asks the cache first, with the same `0x00C9A5F0` test on a hit
(`0x00CAF6B9..0x00CAF6F4`), and on a miss walks the
blocks and calls `0x00CC3A90` on the first block whose range holds the key
(`0x00CAF6F7..0x00CAF74C`). After a cache miss it returns null on that call in
every case (`0x00CAF751..0x00CAF757`).

STATIC. `0x00CC3A90` calls `0x00CC3730` and, when that returns 0, calls
`0x00CC37D0` (`0x00CC3A99..0x00CC3AA5`). The cases of `0x00CC2790`, which
decides the result of `0x00CC3730`, are in
[item transaction internals](../net/item-transaction-internals.md#unknown-catalog-id).
Three points were confirmed here and bear on a key that slot 4 retries:

- `0x00CC37D0` allocates the vector on first use and then calls `0x00559540`
  with the key (`0x00CC37F4..0x00CC3834`). `0x00559540` writes the dword at the
  end pointer and adds 4 to it, or grows the storage, with no search for an
  equal element (`0x00559546..0x0055959C`). So each call appends 4 bytes. The
  retried id outside every key pair of its block is one such case. A key
  inside a pair whose offset file is outstanding is another, because
  `0x00CC2790` returns 0 while block `+0x5C` and `+0x54` are null and block
  `+0x50` is nonzero (`0x00CC27A6..0x00CC27AB`, `0x00CC28D1..0x00CC28E9`).
  `0x00CC2640` stores its request result at `+0x50` (`0x00CC2684`) and
  `0x00CC3850` zeroes it (`0x00CC3928`).
- The vector is read only by `0x00CC3850`, which calls `0x00CC3730` once for
  each stored dword and then frees the vector (`0x00CC392B..0x00CC39D8`). Its
  one direct caller is `0x00CC3A0A` in `0x00CC39F0`, on the arm for a true
  success byte and callback id -1 (`0x00CC39F1..0x00CC3A0A`). The arm for a
  false success byte calls only `0x00CC2E40` (`0x00CC3A66..0x00CC3A72`) and
  does not read the vector.
- When `0x00CC2790` answers 1, `0x00CC3730` issues the row request through
  slot `+0x04` or `+0x08` of the object at block `+0x04`, appends the pair of
  the key and the request result to the container at block `+0x28` through
  `0x00CC40F0` and adds 1 to block `+0x20` (`0x00CC3751..0x00CC37B2`). Neither
  routine tests for an earlier request for the same key. The row response
  `0x00CC3240` asks the cache of the sheet at block `+0x08` for the key and
  inserts a new entry only on a miss (`0x00CC3279..0x00CC32CA`). Other
  writers of the cache were not searched for.

INFERRED. For a sheet with a nonzero cache value, a key that stays in the
requested list is requested again on each run of slot 4 until its first row
response has filled the cache, and each copy stored while the offset file was
outstanding becomes one more row request when that file arrives. Whether the
resource layer behind block `+0x04` joins equal requests was not read, and
neither was the walk that sets how often slot 4 runs.

STATIC. `0x00CC39F0` has one data reference, cell `0x0110DC98`, slot 1 of the
vtable `0x0110DC94` whose locator names
`.?AVExcelSubSheet@Excel@Component@@`. The block passes itself as the callback
argument of the requests (`0x00CC3769`, `0x00CC3789`, `0x00CC2662`).
INFERRED: the block of the linked page is an `ExcelSubSheet`.

## Excel language listeners

### The three slots

STATIC. The vtable `0x01108C00` has eleven slots and its locator names
`.?AVExcelModule@Excel@Component@@` at offset 0. The cells read: slot 5
`0x00C983E0`, slot 7 `0x00C98900`, slot 8 `0x00C98830`. Each of the three has
no rel32 reference and one data reference, its cell. The second vtable
`0x01108BF0`, at object offset 4, holds `0x00C98DE0` in slot 0 and
the resource response `0x00C98A90` in slot 1, which
[player movement command origin](../input/player-movement-command-origin.md#named-source-result-and-row-blocks)
records. It takes no part in the listener calls.

The listener container is the deque at module `+0x18`, with the map pointer at
`+0x1C`, the start offset at `+0x24` and the count at `+0x28`. The constructor
`0x00C98C30` zeroes those fields and sets the language dword at `+0x14` to -1
(`0x00C98C81..0x00C98C91`).

| Slot | Routine | Observation |
| --- | --- | --- |
| 7 | `0x00C98900` | Searches the deque for the pointer argument through `0x00C98D80`, whose loop `0x00C98D20..0x00C98D65` compares each element with the argument by value. When the search ends at the deque end it appends the pointer through `0x004571F0` and returns 1 (`0x00C98992..0x00C989A4`). A pointer already present returns 0 with no change |
| 8 | `0x00C98830` | Same search. A hit erases the element through `0x005985A0` and returns 1 (`0x00C988C2..0x00C988E7`). A miss returns 0 |
| 5 | `0x00C983E0` | Notify and reload, below |

STATIC. `0x004571F0` writes at index start plus count (`0x00457214..0x0045724C`),
so slot 7 appends at the back. Slot 5 walks from the start offset to start
plus count (`0x00C983FB..0x00C98483`). Listeners are therefore called in the
order in which slot 7 added them.

### Notify and reload order

STATIC. `0x00C983E0` takes a pointer to a language dword.

| Step | Locator | Observation |
| --- | --- | --- |
| Same value | `0x00C983E1..0x00C983ED` | Returns 1 when the pointed value equals module `+0x14`. No listener is called |
| Store | `0x00C983F8` | Stores the new value at `+0x14` |
| Notify | `0x00C98458..0x00C9846F` | For each deque element calls its vtable slot `+0x04` with the address of module `+0x14` and the caller's pointer |
| Destroy | `0x00C98485..0x00C98487` | Calls `0x00C98340`, which walks the name map at `+0x2C`, calls slot 0 with the value 1 on the sheet at each node `+0x60` and empties the map (`0x00C98340..0x00C983D6`) |
| Request by name | `0x00C9848C..0x00C984A1` | When module `+0x10` is nonnull, calls `0x00C98010` with that name, the mode at `+0x38` and the caller's pointer. It requests the name through slot `+0x08` of the object at `+0x08` with module `+0x04` as the response target (`0x00C9808F..0x00C980B3`) |
| Request by key | `0x00C984AE..0x00C984D8` | Otherwise zeroes `+0x3C`, requests the key at `+0x0C` through slot `+0x04` of the object at `+0x08` with module `+0x04` as the response target, and adds 1 to `+0x40` |

So a listener runs while the old sheets still exist and before the new master
document has been requested. New sheets appear only when the response
`0x00C98A90` runs. The destroy step and the reload are already stated in
[sheet cache load modes](../resource/sheet-cache-load-modes.md#sc-05-repeated-names-and-language-change).
The order of the three steps is the addition here.

### What each listener does

The base vtable `0x00F8CBF4` has two slots: the deleting destructor
`0x004B2CE0` and the pure call stub `0x009D364D`. Each listener replaces
slot 1.

#### Application::Rapture, 0x004B37F0

The body is in
[session control opcodes](../net/session-control-opcodes.md#the-second-sender-and-its-owner).
Two of its open points are settled here.

STATIC. The `Rapture` constructor `0x004B3B50` stores vtable `0x00F8CC30` at
`+0x00` and `0x00F8CC1C` at `+0x04` (`0x004B3B96..0x004B3B9C`). The startup
routine `0x004B2DF0` has one reference, cell `0x00F8CC1C`, so it is slot 0 of
the subobject at `+0x04` and runs with `ECX` equal to `Rapture +0x04`. Its
stores at `0x004B351A` and `0x004B33FC` therefore land at `Rapture +0x58` and
`Rapture +0x5C`.

| `Rapture` field | Written at | Content |
| --- | --- | --- |
| `+0x3C` | `0x004B2E66` | Language dword |
| `+0x58` | `0x004B351A` | Result of `0x004B2B80`. Its constructor installs vtable `0x00F8CBD0` (`0x004B2C06`), whose locator names `.?AVRaptureFontModule@Misc@Application@@`, as [constructor-selected module dispatch](../resource/sqwt-font-size-property-bridge.md#cf-03-constructor-selected-module-dispatch) records |
| `+0x5C` | `0x004B33FC` | The `ExcelModule` built by `0x00C98C30` at `0x004B33EC` |

STATIC. The listener therefore does not call the `ExcelModule`. It passes the
string that `0x00D34DC0` selects for the dword behind its second argument to
slot `+0x0C` of the object at `+0x58` (`0x004B37F8..0x004B380C`), the same
slot the startup routine calls at `0x004B3524..0x004B3532`, and then calls
`0x004E0290` with the same pointer. The only absolute references to the three
cells `0x0130E7A0`, `0x0130E7A4` and `0x0130E7A8` are the three loads in
`0x00D34DC0`, so the scan shows no writer. They hold the pointers that
[line-break delimiters](../resource/text-processor-tokens.md#tp-05-line-break-delimiters)
lists. The listener makes no other call.

#### CompletionModule, 0x00C9C540

STATIC. The override subtracts 8 from `ECX` and calls `0x00C9C350`
(`0x00C9C540..0x00C9C548`). The constructor `0x00C9CFA0` puts vtable
`0x01108E20` at `+0x08` (`0x00C9CFF3`), so the adjusted pointer is the module.
`0x00C9C350` does this:

- Calls slot 0 with the value 1 on each nonnull element of the pointer vector
  whose begin and end pointers are at `+0x1C` and `+0x20`, and sets the end
  to the begin (`0x00C9C358..0x00C9C3E3`).
- Does the same end reset for the vectors with begin pointers at `+0x2C` and
  `+0x4C`, and erases the range of the container at `+0x38` through
  `0x0084BBB0` (`0x00C9C3E6..0x00C9C48C`).
- Clears the byte at `+0x15` and calls slot `+0x20` of the object at `+0x10`
  with the value 0 (`0x00C9C48F..0x00C9C49D`).
- Erases the range of the container at `+0xDC` through `0x00C9E310` and
  empties the tree at `+0x58` (`0x00C9C49F..0x00C9C51F`).
- Calls `0x00445530` on `+0x84` and clears the byte at `+0x14`
  (`0x00C9C519..0x00C9C528`).

It reads no member at `+0x0C` and its one virtual call apart from the element
destructors is the slot `+0x20` call. What that slot of the object at `+0x10`
does with the value 0 was not read. The constructor stores
its second argument there (`0x00C9CFFD`), and the one construction site passes
the `TextModule` address for it (`0x004DC05F..0x004DC080`).

`0x00C9C350` has three other direct callers: the
destructor at `0x00C9C918`, `0x00C9D8D5` and `0x004D9BCA`. INFERRED: a
language change discards the completion data and a later routine rebuilds it.
The rebuild was not traced.

#### Text::Localize, 0x00CB8AE0

STATIC. The override calls `0x00CB8A40` and returns
(`0x00CB8AE0..0x00CB8AE5`). `0x00CB8A40` walks the map at `+0x0C`, calls
slot 0 with the value 1 on the object at each node `+0x60` and empties the map
(`0x00CB8A43..0x00CB8AD6`). Its one other caller is the destructor, at
`0x00CB8D89`.

STATIC. The map is filled by `0x00CB8AF0`, called at `0x00CA0153` and
`0x00CA1272`. On a miss it asks slot `+0x04` of the object at `Localize +0x04`
for the sheet of the given name (`0x00CB8B82..0x00CB8B92`), reads the dword
that slot `+0x18` of that object returns (`0x00CB8BAD..0x00CB8BB9`), and
selects one of five constructors by that value through the five entry jump
table at `0x00CB8D38` (`0x00CB8BB9..0x00CB8BC5`). It returns 0 with no entry
when the sheet lookup returns null or `0x00CB89A0` answers false
(`0x00CB8B94..0x00CB8BA7`).

| Value | Constructor | Allocation |
| ---: | --- | ---: |
| 1 | `0x00CC5A50` | `0x14` |
| 2 | `0x00CC5460` | `0x20` |
| 3 | `0x00CC4D00` | `0x14` |
| 4, 5 | `0x00CC47B0` | `0x14` |
| other | `0x00CC4380` | `0x14` |

Each constructor receives the sheet and `Localize +0x08`. The new object is
stored under the name (`0x00CB8CC2..0x00CB8CF5`) and its slot 1 is called with
the two arguments of the lookup (`0x00CB8D0A..0x00CB8D1A`). On a hit the same
slot of the stored object at node `+0x60` is called
(`0x00CB8B63..0x00CB8B7B`).

INFERRED. The object at `Localize +0x04` is the `ExcelModule`: slot 1 of
`0x01108C00` is the sheet by name lookup `0x00C981D0` and slot 6 `0x00C98150`
returns the address of the language dword at `+0x14`. The single construction
site is `0x004DC068`, where the `TextModule` constructor `0x00CA0390` receives
the same register value that the `CompletionModule` constructor receives at
`0x004DC080`, and passes it on to the `Localize` constructor at `0x00CA03EE`.
So each map entry is bound to one sheet object and to the language value
read when it was built, and the listener drops entries that point at sheets
about to be destroyed. The classes behind the five constructors were not
identified.

### Registration

UNPROVED. No call site of slot 7, slot 8 or slot 5 was found. The search
covered these forms, each read from a full `llvm-objdump` listing of `.text`:

- A load of vtable offset `0x1C`, `0x20` or `0x14` followed within a few
  instructions by a call through the loaded register, in the code of
  `Rapture` (`0x004B2DF0..0x004B4400`), `CompletionModule` and `TextModule`
  (`0x00C9B000..0x00CA2000`), `Localize` (`0x00CB8A40..0x00CB8E90`) and the
  second module owner (`0x004E8000..0x004EB000`).
- Every use of the stored module pointer at `+0x174F8` of the object that
  [player movement command origin](../input/player-movement-command-origin.md#named-source-result-and-row-blocks)
  calls W, and every direct caller of its getter `0x004D74C0`.
- Every site that takes the address of the `Localize` subobject at
  `TextModule +0x34`. Those found are the constructor, the destructor and
  the two lookup calls, at `0x00CA0149` and `0x00CA1267`.

None of them was found to reach the three slots. The load and call pairs
with those offsets inside the listed ranges were not each resolved to a
receiver class, so this is a search result and not a proof of absence. The
constructors `0x00CB8DE0`,
`0x00C9CFA0` and `0x004B3B50` and the destructors `0x00CB8D50`, `0x00C9C8D0`
and `0x004B3AA0` make no call through a module slot. So the registration
order, and whether any of the three listeners is registered at all in a
running client, stay open. If the deque is empty, slot 5 still destroys and
reloads the sheets and none of the three overrides runs.

## What survives a language change

### ExcelSheetKeeper

STATIC. Vtable `0x0110B850` has one slot, the deleting destructor
`0x00CA7AF0`. The constructor `0x00CA72D0` stores its argument at `+0x04` and
builds an empty ordered map at `+0x08` (`0x00CA72D0..0x00CA730B`). Its one
caller is `0x0056D951`, which passes the sheet that slot `+0x04` of the
provider returned for the name (`0x0056D910..0x0056D951`).

| Member | Content | Evidence |
| --- | --- | --- |
| `+0x04` | Constructor argument, used as the receiver of slot `+0x18` | `0x00CA6DD1..0x00CA6DDE`, `0x00CA6E80..0x00CA6E89` |
| map node `+0x0C` | Key | `0x00CA6E75` |
| map node `+0x10` | Count, raised by `0x00CA71A0` and lowered by `0x00CA7120` | `0x00CA722D`, `0x00CA716A` |
| map node `+0x14` | Row object from slot `+0x18`, released through its slot `+0x04` | `0x00CA6E8B`, `0x00CA717A..0x00CA7182` |
| map node `+0x18` | Data pointer from slot `+0x08` of the row object | `0x00CA6E9E` |

STATIC. For each node whose data pointer is 0, `0x00CA6E20` calls slot 6 of
the sheet at `+0x04` again when the row object is also 0, then reads the data
pointer through slot `+0x08` of the row object. A data pointer that is null
or fails `0x00C9A5F0` makes it call slot `+0x04` of the row object
(`0x00CA6E71..0x00CA6EB6`). `0x00CA6EE0` calls slot `+0x04` of the row object
of each node whose data pointer is not 0 and empties the map
(`0x00CA6F24..0x00CA6F5B`). The owner routine `0x0056D890`
calls `0x00CA6E20` for a keeper that exists and builds one only for a null
slot (`0x0056D903..0x0056D962`). The lifecycle around those calls is in
[the text command parser](../input/text-command-parser.md#item-word-sheets).

STATIC. `0x0056D890` also fills two sheet pointers at `0x01337CF4` only when
the cell is 0 (`0x0056D8C2..0x0056D8F7`).

INFERRED. No write of keeper `+0x04` other than the constructor store at
`0x00CA72E3` was found in the keeper routines read here, in `0x0056D890` or in
the three listeners, and no write of the two cells other than the fill above.
A census of the writers of those cells was not made. A keeper built before a
language change would call slot 6 through
the destroyed sheet on its next `0x00CA6E20`. Whether a running client can
change language after the keepers exist is the open registration question
above plus the open caller of slot 5.

### ExcelSheetWaiter

STATIC. Vtable `0x0110B858` has two slots, the deleting destructor
`0x00CA8000` and a pure slot. The constructor `0x00CA7F50` takes a slot count
and a user value (`0x00CA7F7B..0x00CA7FDB`).

| Member | Content |
| --- | --- |
| `+0x04` | Slot count |
| `+0x08` | User value, passed to slot 1 |
| `+0x0C` | Vector of wanted keys, filled with -1 |
| `+0x1C` | Vector of row objects, filled with 0 |
| `+0x2C` | Vector of row data pointers, filled with 0 |

STATIC. `0x00CA7D70` sets the key of one slot. A changed key releases the row
object of that slot through its slot `+0x04` and zeroes both pointers
(`0x00CA7D91..0x00CA7E40`). `0x00CA7B40` takes a key and a sheet. For each
slot that wants the key and has no row object it stores the result of sheet
slot `+0x18` and the data pointer of that result
(`0x00CA7B60..0x00CA7C28`). When no slot with a key of 0 or more lacks a row
object it calls its own slot 1 with the count, the data pointer array and the
user value (`0x00CA7C7D..0x00CA7CAF`). `0x00CA7CD0` makes the same completion
test with no load.

STATIC. The waiter stores no sheet pointer. The sheet keeps the waiter:
`ExcelSheet` slot 10 `0x00CAF890` probes each wanted key and calls
`0x00CA7B40` at `0x00CAF995` for a key whose row is present, slot 11
`0x00CAF820` lowers a count in the map at sheet `+0x54` and erases the entry
at 0 (`0x00CAF86A..0x00CAF87D`), and the row response reaches `0x00CA7B40`
through `0x00CB03A0`, which walks that map (`0x00CC32D0`, `0x00CB03DB`,
`0x00CB042D`). The `ExcelSheet` destructor `0x00CAFFB0` erases the map at
`+0x54` through `0x00927700` and frees its head with no call into a waiter
(`0x00CB0097..0x00CB00B3`).

INFERRED. Across a language change a waiter keeps its keys and any row
objects and data pointers it already holds, and loses its place in the sheet
that was destroyed. A waiter that was still waiting is not called again unless
its owner attaches it to the new sheet. Whether a held row object stays valid
after the cache of its sheet is destroyed (`0x00CB005A..0x00CB0069`) was not
read. The one waiter subclass recorded so far is in
[the appearance path decoder](../actor/appearance-path-decoder.md).

### Pending multi-key nodes

STATIC. A pending node holds two identities, two bounds and a key vector, and
no sheet pointer (`0x00784FB0..0x00785035`). The poll resolves the sheet
control on each call. The `SpreadSheet` control keeps a raw pointer to its
`ExcelSheet` at `+0xB4`, which `0x006F8880`, `0x006F0D80` and `0x006DFFC0`
dereference. No write of `+0xB4` on a language change was looked for.

## Leads for a server

These are leads, not established server contracts.

- No packet takes part in the multi-key load. The request is a script call,
  the completion is a poll and the condition is local file data. A server
  cannot complete or fail it.
- At most one multi-key node completes on each pass of the poll, so a script
  that asks for several ranges receives its callbacks on successive passes in
  list order, not together.
- A requested range in which the sheet has no key completes at once with the
  requested bounds. A script that treats the callback as proof that rows exist
  for those bounds would be wrong, and a server that sends ids outside the
  installed key ranges gets no client side error from this path.
- A node stays pending while a key of it classifies 2. No static path to that
  state was established.
- The `Rapture` listener sends c2s opcode 6 through `0x004E0290`, as the
  linked session control page records. Since the registration of that
  listener is unproved, a server should not rely on receiving it from a
  language change.

## Open

- The call sites of `ExcelModule` slots 5, 7 and 8. With them: which
  listeners are registered, their order, and what makes the client change
  language after startup.
- How often the walk recorded under
  [upstream control slot 4](../resource/sqwt-command-parameter-consumer.md#upstream-control-slot-4)
  reaches `SpreadSheet` slot 4 `0x006F8880` for an enrolled control, and
  whether its gates can hold a requested key back.
- What slot `+0x20` of the object at `CompletionModule +0x10` does when
  `0x00C9C350` calls it with the value 0.
- Whether any load and call pair at vtable offset `0x14`, `0x1C` or `0x20`
  in the ranges of the registration search has an `ExcelModule` receiver.
- Whether the resource object at block `+0x04` joins repeated requests for
  one row, and what `0x00CC2E40` does with the deque at block `+0x28` when the
  same key has several entries.
- Whether a key that passes the sheet level range test of `0x006DFFC0` can
  still fall outside every key pair of its block. The two tables were not
  compared.
- The result of a multi-key poll whose sheet identity no longer resolves
  while the node vector is not empty.
- A census of the writers of the row map at `SpreadSheet +0xC4` and of
  `SpreadSheet +0xB4`.
- The classes behind the five constructors that `0x00CB8AF0` selects and the
  rebuild of the `CompletionModule` data after `0x00C9C350`.
- Whether row objects held by a keeper or a waiter stay valid after their
  sheet and its cache are destroyed.
- The callers of `0x00CA7D70` at `0x008DB3D5`, `0x008DB44D` and `0x008DB62C`
  and the waiter subclasses behind them. The six callers from `0x006B68E4` to
  `0x006B6B61` are in
  [the appearance path decoder](../actor/appearance-path-decoder.md).

## Reproduction

Disassemble the cited ranges with
`llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=<va> --stop-address=<va>`
on the executable. Read each literal as a C string at its VA and each vtable
cell as a little endian dword, after mapping the VA through the PE section
table. The class of a vtable is the type descriptor name reached from the
locator pointer in the dword before the vtable. For a reference set, scan
`.text` for `E8` and `E9` instructions whose rel32 resolves to the target and
scan the whole file for the target as an absolute dword.

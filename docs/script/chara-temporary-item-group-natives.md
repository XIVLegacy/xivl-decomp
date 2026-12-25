# Temporary item and group lookup natives

Eight Lua natives of the retail client look an item or a group up and answer
with a bool, a control or a list of controls. Five carry `ExtendedTemporary`
in their name and share a body with a sibling that is already recorded. Two
take an `ItemBase` argument on a chara instead of running on the item. This
page records the call contract of each: receiver, arguments, returns, the
store that is read, the lookup key and the result for a missing entry.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. Addresses are VAs. No client code ran.

| Tool | Use |
| --- | --- |
| llvm-objdump 21.0.0, `-d --no-show-raw-insn`, Intel syntax, over the original file | Every instruction range cited below |
| Python 3 reads of the original file through the PE section table | Name literals, constant dwords and bytes, RTTI names, and a scan of `.text` for `E8 rel32` calls and 4-byte immediates |
| zword decompile | Leads for the callback thunks. Each claim taken from it was checked against the instruction listing |
| `xivl-client-scripts:lua/napi_index.json` | Script call sites |

Tiers: STATIC is read from instructions or data at the cited address.
INFERRED is a join or a consequence that no single instruction states.
UNPROVED has a lead and no closing evidence.

The sibling natives and the shared helpers are recorded in
`xivl-client-structs`. This page links to those records and does not restate
them.

- [item natives](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/item-native-contract.md#lock-and-dealing-queries):
  `_isDealing`, `_isLocking`, `_getDealingAttached` and the control builder
  modes
- [trophy and group natives](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/trophy-group-native-contract.md#group-natives):
  `_getGroupByDisplayName` and `_getTradingItem`
- [scheduler and item contracts](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/scheduler-item-native-contract.md#item-packages):
  `_getEquippingItem`
- [chara and world natives](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/chara-world-native-contract.md#group-list):
  `_getAllGroup`
- [work binder natives](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/work-binder-native-contract.md):
  `_getOccupancyGroup`

In this page `EP` is the `ExecuteParameters` object a callback receives as
its stack argument. `EP +0x04` is the engine handle, `EP +0x0C` the receiver
identity dword, `EP +0x10` the argument cell list and `EP +0x1C` the return
list. `Y` is the world object at `[[0x00CC7510(EP +0x04)] +0x04]`, read the
same way in every body below.

## Verdict

| Claim | Tier |
| --- | --- |
| Each of the nine registrars loads the callback and the name literal listed in [registration](#registration), and each callback and name immediate occurs once in the file, except the name of `_getExtendedTemporaryGroupByDisplayName`, which two registrars push | STATIC |
| `_isItemDealing` and `_isLockingItem` never read their receiver. They take one `ItemBase` control and answer one bool from the tag vector at item record `+0x8C` | STATIC |
| Both resolve the item record in the committed package map only, whatever the variant byte at `ItemBase +0x70` holds, and neither tests the record for 0 before reading it | STATIC |
| `_isLockingItem` omits the OR of record byte `+0x89` that `_isLocking` applies for package key `0xFF` | STATIC |
| `_getExtendedTemporaryTradingItem` and `_getExtendedTemporaryEquippingItem` run the bodies of `_getTradingItem` and `_getEquippingItem` with flag 1. The flag is passed only to the control builder `0x006E2770` | STATIC |
| When `EP +0x0C` differs from the dword at `Y +0x10`, the trading body reads package key `0xFC` of the manager of the control at `Y +0x0C` and does not read the receiver's manager | STATIC |
| The dword at `Y +0x10` is the local character identity | INFERRED, by [player trade item publication](../net/player-trade-item-publication.md) |
| The two `_getExtendedTemporaryGroupByDisplayName` callbacks and `_getExtendedTemporaryAllGroup` and `_getExtendedTemporaryOccupancyGroup` run the bodies of their siblings with flag 1. The flag is passed only to the group control builder `0x006E2240` | STATIC |
| The display name lookup walks the group map from its first node with the successor `0x0067B180` and returns the first group whose name matches and that passes the membership test `0x006C3B30` for the receiver identity. A string matches the name text by length and bytes. An int matches the name id, with -1 read as 0 on both sides | STATIC |
| That walk visits groups in ascending map key order | INFERRED |
| An int of -1 is routed to the text comparison against a copy of the static string object at `0x01266B10`, whose file bytes are an empty string | STATIC for the route and the file bytes, INFERRED that the object is unchanged at run time |
| The flag selects the control factory mode: 1 or 3 for an item, 1 for a group, in place of 0 | STATIC, by the linked records |
| What factory modes 1 and 3 change for the script that holds the control | UNPROVED |
| A 0 item record at `_isItemDealing` or `_isLockingItem` leads to reads at addresses `0x90` and `0x94` | INFERRED, not run |
| The registrar `0x0074ECF0` binds `_getDealingAttached` to `0x00701F20`, and the steps of that callback listed [below](#_getdealingattached) agree with the published contract | STATIC |
| `_getDealingAttached` is registered on `ItemBase` | INFERRED, by the linked record |

## Registration

STATIC. Each registrar loads the callback into `ESI`, builds the return list
first and the argument list second, hands both with the callback to a binder
and then builds the name from the literal. The rows give the instruction that
loads the callback, the instruction that pushes the name, the two list
builders in call order, the binder and the one `E8 rel32` call of the
registrar found by the `.text` scan.

| Name literal | Registrar | Callback load | Name push | Return list, argument list | Binder | Called from |
| --- | --- | --- | --- | --- | --- | --- |
| `_isItemDealing`, `0x00FD84F8` | `0x007564E0` | `0x00756517`, `0x00708C90` | `0x007565C9` | `0x00728B70`, `0x0072C260` | `0x00726460` | `0x00757AA4` |
| `_isLockingItem`, `0x00FD84E8` | `0x00756390` | `0x007563C7`, `0x00708C00` | `0x00756479` | `0x00728B70`, `0x0072C260` | `0x00726460` | `0x00757A8F` |
| `_getExtendedTemporaryTradingItem`, `0x00FD8518` | `0x00756780` | `0x007567B7`, `0x00708DC0` | `0x00756869` | `0x0072C260`, `0x00728C20` | `0x00726510` | `0x00757ACE` |
| `_getExtendedTemporaryEquippingItem`, `0x00FD8480` | `0x00755E50` | `0x00755E87`, `0x00708980` | `0x00755F39` | `0x0072C260`, `0x00728C20` | `0x00726510` | `0x00757A26` |
| `_getExtendedTemporaryGroupByDisplayName`, `0x00FD8428` | `0x00755910` | `0x00755947`, `0x00708490` | `0x007559F9` | `0x0072C260`, `0x00741EC0` | `0x00726460` | `0x00757882` |
| `_getExtendedTemporaryGroupByDisplayName`, `0x00FD8428` | `0x00757200` | `0x00757237`, `0x00709620` | `0x007572E9` | `0x0072C260`, `0x00741EC0` | `0x00726D50` | `0x007582BB` |
| `_getExtendedTemporaryAllGroup`, `0x00FD83F0` | `0x00755670` | `0x007556A7`, `0x00708450` | `0x00755759` | `0x0072B870`, `0x00728C20` | `0x00726460` | `0x00757843` |
| `_getExtendedTemporaryOccupancyGroup`, `0x00FD8588` | `0x00756CC0` | `0x00756CF7`, `0x00709C90` | `0x00756DA9` | `0x0072C260`, `0x0072B440` | `0x007265C0` | `0x00757C1F` |
| `_getDealingAttached`, `0x00FD7ED0` | `0x0074ECF0` | `0x0074ED27`, `0x00701F20` | `0x0074EDD9` | `0x00742AE0`, `0x0072B440` | `0x00726670` | `0x00753F27` |

The file scan finds each callback address as a 4-byte immediate only at its
load instruction, and each name literal address only at its push, with two
pushes for `0x00FD8428`.

The list builders append entries of the operator table that `0x00CCA210`
returns. `0x00728B70` appends entry `+0x08` (`0x00728BE9`), a bool.
`0x00728C20` appends the first entry (`0x00728C93`), an int. `0x0072C260`
appends entry `+0x10` (`0x0072C2D9`), a `LuaControl*`. `0x0072B870` appends
entry `+0x28` (`0x0072B8E9`), which is entry 10, the
`StackOperator<LuaControlArray>` of the
[operator table](luacontrol-list-userdata.md#operator-and-push-path).
`0x0072B440` appends nothing. `0x00741EC0` reserves two entries
(`0x00741F06`), appends an int and then one entry through `0x0072C4C0`. The
published group record reads that second entry as a choice of `Utf8String` or
int, which agrees with the two reads of cell 1 in the body below.

INFERRED. The switchboards that hold the call sites are those the linked
records name: `0x007574A0` for `CharaBase` (the six sites from `0x00757843`
to `0x00757ACE`), `0x00757B70` for `GroupBase` (`0x00757C1F`), `0x00758260`
for `DirectorBase` (`0x007582BB`) and `0x00753DD0` for `ItemBase`
(`0x00753F27`). The class of each switchboard was not derived again here.

`xivl-client-scripts:lua/napi_index.json` lists eight call sites of
`_getDealingAttached` and has no entry for the other seven names. It has an
entry `_getAllExtendedTemporaryGroup`, a different spelling from the literal
`_getExtendedTemporaryAllGroup` at `0x00FD83F0`, with one call site in
`chara/charabaseclass` and no binding. The byte string
`_getAllExtendedTemporaryGroup` does not occur in the executable file.

UNPROVED. That the script call `_getAllExtendedTemporaryGroup` reaches the
native registered as `_getExtendedTemporaryAllGroup`.

## Item predicates that take the item as an argument

STATIC. `0x00708C90` and `0x00708C00` build a stack object through
`0x006DD450`, call `0x007029A0` and `0x00702920` with `EP`
(`0x00708CE2`, `0x00708C52`) and destroy the object through `0x006DD4D0`.
Neither callback reads `ECX`, and neither body reads the stack object, so the
receiver has no part in the answer.

The two bodies differ in one call. Each does the following.

| Step | `_isItemDealing`, `0x007029A0` | `_isLockingItem`, `0x00702920` |
| --- | --- | --- |
| Size test of the cell list, `0x009D22B4` when it is empty | `0x007029AD..0x007029BE` | `0x0070292D..0x0070293E` |
| Cell 0 through the cast reader `0x0071A050` | `0x007029D0` | `0x00702950` |
| Item manager of the control at `ItemBase +0x64` through `0x006F51A0` | `0x007029D7..0x007029DA` | `0x00702957..0x0070295A` |
| Record lookup `0x006EE3E0` with the key address `ItemBase +0x68` and the slot dword at `+0x6C` | `0x007029DF..0x007029E9` | `0x0070295F..0x00702969` |
| Predicate on record `+0x8C` | `0x00764DC0` at `0x007029F5` | `0x00763360` at `0x00702975` |
| Bool pushed through `0x00748870` on `EP +0x1C` | `0x00702A0B` | `0x0070298B` |

`0x0071A050` accepts a cell of tag 4 and casts the control from
`.?AVLuaControl@GameEngine@Lua@Component@@` (`0x01270B4C`) to
`.?AVItemBase@Control@Client@Script@Lua@Application@@` (`0x012C0864`)
through `0x009DA6CC` (`0x0071A0A5..0x0071A0C7`). Its failure arms are in
[typed cell readers](native-argument-failure-routes.md#typed-cell-readers-and-0x00cca730).

`0x00764DC0` searches the byte range `[+0x04, +0x08)` of the object at record
`+0x8C` for the byte `0xC9` through `0x009D6BC0` and answers whether it was
found (`0x00764DF5..0x00764E21`). `0x00763360` walks the same range and
answers true at the first byte that is not 0, `0xC9` or `0xCA`
(`0x0076338D..0x007633C1`), and false for an empty or exhausted range. These
are the predicates of `_isDealing` and `_isLocking`.

Differences from the receiver forms, STATIC:

- `_isDealing` (`0x00701DD0`) and `_isLocking` (`0x00701C40`) read the
  variant byte at `ItemBase +0x70` and call `0x006EE480` when it is 1
  (`0x00701DE5..0x00701DF5`, `0x00701C55..0x00701C65`). The argument forms
  always call `0x006EE3E0`. The two lookups and the byte are in
  [which lookups use which map](item-package-client-model.md#which-lookups-use-which-map).
- `_isLocking` ORs record byte `+0x89` into its answer when the package key
  equals the dword at `0x00FE0508`, which is `0xFF`
  (`0x00701C77..0x00701C8B`). `_isLockingItem` has no such step.

Absent results:

| Input | Result | Tier |
| --- | --- | --- |
| Empty tag range | false | STATIC |
| The record lookup answers 0 (absent package, empty slot, or an unresolved [link](item-package-client-model.md#how-a-link-is-read)) | Both bodies add `0x8C` to the result with no test (`0x007029EE`, `0x0070296E`) and the predicate then loads `[ECX +0x04]` and `[ECX +0x08]`, addresses `0x90` and `0x94` (`0x00764DC8..0x00764DCB`, `0x00763365..0x00763368`) | STATIC for the instructions, INFERRED as a fault |
| A tag 4 cell whose payload points to a 0 control pointer | `0x0071A050` returns the cell payload without a cast (`0x0071A0AB..0x0071A0B2`, `0x0071A14A`). The body loads the control pointer through it (`0x007029D5`, `0x00702955`) and then reads `[0 +0x64]` | STATIC for the instructions, INFERRED as a fault |
| A cell 0 of any tag other than 4 | Fails the tag test (`0x0071A0A5..0x0071A0A9`) and reaches `0x00CCA730` (`0x0071A12C`) | STATIC |
| nil or an omitted argument | Arrives as such a cell | INFERRED, by [which argument shapes reach it](native-argument-failure-routes.md#which-argument-shapes-reach-it) |
| A slot at or past the package capacity | The vector index check inside `0x006EE3E0` | STATIC, by [keys and capacities](item-package-client-model.md#keys-and-capacities) |

## Extended temporary item lookups

STATIC. `0x00708DC0` and `0x00708980` build the same stack object, push 1,
their own `ECX` and `EP`, and call `0x007025F0` (`0x00708E18`) and
`0x00702510` (`0x007089D8`). The bodies read the three stack arguments as
`EP`, the receiver and the flag. The sibling callbacks `0x00708D20` and
`0x007088E0` reach the same bodies with flag 0, as the linked records state.

| | `_getExtendedTemporaryEquippingItem` | `_getExtendedTemporaryTradingItem` |
| --- | --- | --- |
| Argument | One int, read from cell 0 through `0x005819A0` and reduced by 1 through `0x0078BCD0` (`0x00702543..0x0070254F`) | The same (`0x00702648..0x00702654`) |
| Store | Item manager of the receiver, `0x006F51A0` (`0x00702561`) | Item manager of the receiver when `EP +0x0C` equals the dword at `Y +0x10`, which `0x0057AB60` copies out (`0x0057AB87`). Otherwise the manager of the control at `Y +0x0C` (`0x0070266F..0x007026BC`) |
| Package key | The dword at `0x00FE050C`, `0xFE` | The dword at `0x00FE0510`, `0xFD`, on the equal arm and the dword at `0x00FE0514`, `0xFC`, on the other |
| Lookup | Package find `0x006E5BA0`, then record lookup `0x006EE3E0` with the reduced slot (`0x00702568`, `0x00702599`) | The same (`0x007026C3`, `0x007026DB`) |
| Not found | A missing package or a 0 record pushes nil through `0x00748920` (`0x0070257E`, `0x007025AF`) | The same (`0x007026F1`) |
| Found | `0x006E2770` with `EP +0x04`, the record and the flag, pushed through `0x00748B30` (`0x007025BB..0x007025DD`) | The same (`0x007026F8..0x0070271C`) |

The flag byte is read at one place in each body, as the last argument of
`0x006E2770` (`0x007025BB`, `0x007026F8`). Store, key and nil results are
therefore the same as for the siblings. Both bodies call only `0x006EE3E0`,
the committed map lookup of the linked page. Each passes the callback's stack
object in `ECX` to `0x006E2770`, which does not read `ECX`.

`0x006E2770` tests the flag at `0x006E280D`. For 0 it creates the control
through `0x00CC80A0`. For a nonzero flag it calls `0x00758EC0` on `Y`
(`0x006E2827`) and creates the control through `0x00CC81E0` for a true
answer and `0x00CC8140` otherwise. `0x00758EC0` loads `[Y +0x0C]` and jumps
to `0x006E1180`, which loads `+0xF8` of that object and jumps to
`0x00893940`. All three arms then cast to `ItemBase` (`0x006E28E5..0x006E28F4`)
and write four fields at `+0x64`, `+0x68`, `+0x6C` and `+0x70`
(`0x006E2912..0x006E291B`), which the linked pages name the owner, key, slot
and variant byte. The published item record gives the three wrappers factory
modes 0, 3 and 1.

INFERRED. The dword at `Y +0x10` is the local character identity, as
[player trade item publication](../net/player-trade-item-publication.md)
reads the same accessor. A receiver that is not the local identity then
reads the same `0xFC` package whichever chara it is, because that arm takes
the manager from `Y` and not from the receiver. The origin of key `0xFC` is in
[keys and capacities](item-package-client-model.md#keys-and-capacities).

## Extended temporary group lookups

The group store is the registry object at `Y +0xE4`, whose first dword
points to the container `C` that holds the group map. Its writers are in
[one registry](../net/group-occupancy-apply.md#one-registry). The display
name and occupancy bodies end in the same pair of calls: the test
`0x006CB950` on a 16-byte group handle, and the control builder `0x006E2240`
with `EP +0x04`, the handle and the flag. The all groups body calls only the
builder. `0x006CB950` answers false for a
handle whose first dword is 0 and otherwise forwards to the readiness test
`0x006CB5F0` (`0x006CB950..0x006CB96E`).

`0x006E2240` reads the flag at `0x006E22EF`. Flag 0 reaches `0x00CC80A0` and
a nonzero flag `0x00CC8140` (`0x006E230B..0x006E2332`). Both arms cast the
control to `.?AVGroupBase@Control@Client@Script@Lua@Application@@`
(`0x012C07E8`) and copy the handle to control `+0x68..+0x77`
(`0x006E2343`, `0x006E2350`). The further effect of mode 1 inside the factory
is in
[extended group lookup and factory mode](group-control-name-selection.md#extended-group-lookup-and-factory-mode).

### By display name

STATIC. `0x00708490` (`CharaBase`) and `0x00709620` (`DirectorBase`) push 1
and `EP` and call `0x00701430`. The siblings `0x00708470` and `0x00709600`
push 0. The body does not read a receiver object. It passes the address
of the receiver identity at `EP +0x0C` to the lookup (`0x007015B0`,
`0x0070160E`).

Arguments. The body requires more than one cell (`0x0070149F..0x007014A4`).

| Cell | Tag | Read |
| --- | --- | --- |
| 1 | 0 | An int through `0x005819A0` (`0x007014E1`). The key text is a copy of the static string object at `0x01266B10` |
| 1 | other | A string through `0x0071CE70` (`0x0070152F`). The key int is -1 |
| 0 | 6 | No group type. Lookup `0x006C4580` (`0x007015BB`) |
| 0 | other | An int group type through `0x005819A0` (`0x007015F3`). Lookup `0x006C45A0` (`0x00701617`) |

The key object holds the int at `+0x00`, the text at `+0x04`, the byte at
`0x00FD865E`, whose file value is 0, at `+0x58`, and at `+0x59` a byte that
is 1 when the int is -1 (`0x00701551..0x0070155E`).

Lookup. `0x006C4580` and `0x006C45A0` load `C` from the registry
(`0x006C4588`, `0x006C45A8`) and call `0x006C3F30` and `0x006C4050` on it.
Both start at the first dword of the head node at `C +0x18`, advance with
the tree successor `0x0067B180`, stop at the head node and take the group
record at node `+0x18`. The typed walk first requires record `+0x04` to equal the group
type (`0x006C40A4..0x006C40B0`). Then each applies the same name test
(`0x006C3F82..0x006C3FBF`, `0x006C40BC..0x006C40F9`).

| Key byte `+0x59` | Test |
| --- | --- |
| 1 | `0x00445D20` on the key text and the string at record `+0x0C`. The [name comparison](../net/set-event-status.md) requires equal lengths and equal bytes. A failed comparison skips the record |
| 0 | The key int and the dword at record `+0x08` are compared after each is replaced by 0 when it is -1 |

A record that passes is then given to the membership test `0x006C3B30` with
`C` and the address of `EP +0x0C` (`0x006C3FD8`, `0x006C4112`). What that
test requires of a matching member entry is in
[extended group lookup and factory mode](group-control-name-selection.md#extended-group-lookup-and-factory-mode).
The first record that passes both tests fills the handle: the record pointer
at `+0x00` and the two dwords of node `+0x10` and `+0x14` at `+0x08` and
`+0x0C` (`0x006C400F..0x006C4024`, `0x006C4149..0x006C415E`). An exhausted
walk zeroes the same three dwords (`0x006C402E..0x006C4042`,
`0x006C4168..0x006C4176`). Neither walk writes handle `+0x04`.

The named group apply `0x006C0080` writes the name id to record `+0x08`, the
name text to `+0x0C` and two flag bytes to `+0x60` and `+0x61`
(`0x006C00D3..0x006C00F4`). INFERRED: the key repeats that layout 8 bytes
lower, at `+0x00`, `+0x04`, `+0x58` and `+0x59`. The wire source of those fields and the default
name id of -1 are in
[named group apply](../net/named-group-apply-and-chat-type.md#record-fields-the-client-reads).
The walks read key byte `+0x59` and never record byte `+0x61`.

Result. A handle that fails `0x006CB950` pushes nil through `0x00748920`
(`0x0070166A`). Otherwise the control from `0x006E2240` is pushed through
`0x00748B30` (`0x00701697..0x007016AF`).

Consequences, INFERRED from the tests above:

- An int key of 0 matches a group whose name id is 0 or still -1.
- A group that fails the membership test for the receiver identity is never
  returned, so the `DirectorBase` form finds only groups that pass it for
  the identity at `EP +0x0C` of that call.
- When two groups pass, the one with the lower map key is returned, given
  that the successor walk is in ascending key order.

### All groups

STATIC. `0x00708450` pushes 1 and `EP` and calls `0x00701250`. The sibling
`_getAllGroup` pushes 0. The body, the two list calls `0x006C5840` and
`0x006C5850` and the element layout are in the linked chara and world record
and in [list order](../net/named-group-apply-and-chat-type.md#list-order).
Confirmed here for the flag 1 entry:

| Item | Observation |
| --- | --- |
| Receiver | Not read as an object. The identity at `EP +0x0C` is passed by address to both list calls (`0x007012DA`, `0x00701325`) |
| Argument | Cell 0 of tag 6 lists every group that holds the identity. Tag 0 is read as an int group type through `0x00581AE0` (`0x00701310`). Any other tag makes no call and leaves the list empty (`0x00701306..0x0070130A`) |
| Return | The element count is pushed first through `0x00584F70` (`0x00701358`), then one control per `0x10` byte element from `0x006E2240` with the flag, through `0x00748B30` (`0x0070139C..0x007013B2`) |
| Flag | Read once, at `0x0070137F`, and passed to `0x006E2240` |
| Not found | A count of 0 and no control cells |

The return descriptor is a `LuaControlArray`, entry 10 of the operator table,
and not the `LuaManyTentativeControlArray` of entry 11. The linked record
traces its push slot to one Lua table. This body applies no `0x006CB950` test
to an element before it builds the control.

### Occupancy group

STATIC. `0x00709C90` pushes 1 and `EP` and calls `0x00700680` without
changing `ECX`. The sibling `0x00709C80` pushes 0.

| Item | Observation |
| --- | --- |
| Receiver | The `GroupBase` control in `ECX`. `0x006BFD30` loads the pointer at control `+0x68`, the first dword of the handle that `0x006E2240` copied there, and returns the dwords at `+0x68` and `+0x6C` of that record (`0x007006A4..0x007006A7`, `0x006BFD30..0x006BFD38`) |
| Arguments | None. The body does not read `EP +0x10` |
| Store and key | The registry at `Y +0xE4`, searched for that pair through `0x006C2090`, which calls `0x006C1510` and fills a handle with the result and the pair (`0x007006C5..0x007006D7`, `0x006C2090..0x006C20AB`) |
| Not found | A handle that fails `0x006CB950` pushes nil (`0x007006EC..0x00700702`) |
| Found | `0x006E2240` with `EP +0x04`, the handle and the flag (`0x00700709..0x0070071B`), pushed through `0x00748B30` |

The pair and its writers are in
[group occupancy apply](../net/group-occupancy-apply.md).

## `_getDealingAttached`

STATIC. The literal at `0x00FD7ED0` is pushed only at `0x0074EDD9` in the
registrar `0x0074ECF0`, which loads the callback `0x00701F20` at
`0x0074ED27`. The callback reads its `ECX` as an object with the `ItemBase`
fields `+0x64` to `+0x70` and does not read `EP +0x10`.

The instructions agree with the published
[lock and dealing queries](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/item-native-contract.md#lock-and-dealing-queries)
record at each step checked here.

| Step | Sites |
| --- | --- |
| Record lookup by the receiver owner, key and slot, in the map the variant byte selects | `0x00701F28..0x00701F4A` |
| `0x00764EA0` on record `+0x8C`. It answers 0 without `0xC9` in the tag range and otherwise copies the byte at `+0x20`, the dword at `+0x24`, the byte at `+0x21` and the dword at `+0x28` | `0x00701F7D`, `0x00764EA0..0x00764ED4` |
| Mode byte, the copy of `+0x20`, compared with the bytes at `0x00FE049D`, `0x00FE049F` and `0x00FE049E`, file values 0, 2 and 1 | `0x00701FCA..0x00702039` |
| Mode 2 pushes three ints through `0x00584F70`: the dword from `+0x24`, the byte from `+0x21` and the dword from `+0x28` | `0x00701FDE..0x00702024` |
| Mode 1 takes the low word of the dword from `+0x24` as the slot and its next byte as the package key, looks the record up in the receiver owner's manager, in the map the variant byte selects, and pushes a control from `0x006E2770` with flag 0 and two nils. A 0 record gives three nils | `0x0070203F..0x007020C4` |
| Every other case pushes three nils through `0x00748920` | `0x00701F86..0x00701FBB`, `0x007020D3..0x00702108` |

This native does not test the first record for 0 before `0x00764EA0` reads
it, the same shape as the two predicates above.

## Leads for a server

These follow from the instructions above and were not run.

- An item control passed to `_isItemDealing` or `_isLockingItem` must still
  resolve to a record. A slot that was cleared, or a link whose source slot
  is empty, between the creation of the control and the call reaches the
  unguarded read.
- A control built while its package was staged keeps the variant byte 1.
  The argument forms look such a control up in the committed map, so they
  can answer for a different record than `_isDealing` on the same control,
  or reach the unguarded read when the committed map has no such slot.
- Trade item lookups on any chara whose identity differs from the dword at
  `Y +0x10` answer from the one `0xFC` package of the manager at `Y +0x0C`.
- A display name lookup by text needs the stored name text to match byte for
  byte, and the group must pass the membership test for the receiver
  identity.

## Open

- What factory modes 1 and 3 change in the control a script receives, and
  therefore what `ExtendedTemporary` means to a caller.
- The predicate `0x00893940` that chooses mode 3 over mode 1 for an item.
- Whether any shipped script calls the seven names that have no entry in
  the call site index. The index may not cover every chunk.
- Whether the script name `_getAllExtendedTemporaryGroup`, which the index
  lists and the executable does not contain, reaches the native registered
  as `_getExtendedTemporaryAllGroup`, and by what route.
- Whether a 0 record can reach the two argument predicates or
  `_getDealingAttached` in a retail session, and what the process does at
  the read.
- Whether the static string object at `0x01266B10` is ever written, which
  decides what an int of -1 matches.
- The use of key byte `+0x58` in the display name key. The two walks traced
  here do not read it.
- The identity that `EP +0x0C` carries for a `DirectorBase` receiver, and
  whether any group lists it.
- The class of each switchboard and the argument that each binder passes in
  `ECX` were taken from the linked records and not derived again.
- Run-time behavior. No client was run.

## Reproduction

```text
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel \
  --start-address=0x00702920 --stop-address=0x00702A20 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel \
  --start-address=0x00702510 --stop-address=0x00702740 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel \
  --start-address=0x00701250 --stop-address=0x00701710 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel \
  --start-address=0x006C3F30 --stop-address=0x006C4180 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel \
  --start-address=0x00700680 --stop-address=0x00700740 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel \
  --start-address=0x00701F20 --stop-address=0x00702120 ffxivgame.exe
```

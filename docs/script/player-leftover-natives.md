# PlayerBase leftover natives

Call contracts of the `PlayerBase` natives `_hasAchievementItem`,
`_cancelJobQuestCompleteTriple`, `_breakCommand` and the four entrust natives
`_getEntrustItem`, `_getEnableEntrustItem`, `_countEntrustItem` and
`_countEnableEntrustItem` in the retail 1.23b client. The four entrust natives
are registered with a bare return as their callback, so they read nothing and
push nothing for any receiver. The other three do work only on the `MyPlayer`
control. `_hasAchievementTitle` and `_getJob` appear here only for their
declared type lists, because their bodies are recorded elsewhere.

Binary: `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`, all locators VA). Instructions were read with
`llvm-objdump -d` on the file. Name strings, vtable cells, the three bytes at
`0x00776340`, the switch tables of `0x007101E0` and the scan of `.text` for
immediate operands and relative call targets were done with Python on the file
bytes. Class names and slot numbers come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`, and each cited cell was read again from
the file. No client ran.

STATIC is read from instructions or data. INFERRED joins STATIC items.
UNPROVED is not established.

Already recorded elsewhere and not repeated here:

- The `_hasAchievementTitle` thunk, slot and `MyPlayer` body, on the
  [achievement titles page](player-achievement-titles.md#_hasachievementtitle-argument-boundary).
- The `_getJob` thunk, slot, body and its bare return on non-player actors, on
  the [profile accessors page](../event/player-profile-work-accessors.md#title-and-job-readers).
- The item parent helper `0x007101E0` and its 33 pairs, on the
  [reward parents page](achievement-reward-parents-and-list-steps.md#reward-parents).
- The presenter that `_cancelJobQuestCompleteTriple` tears down, and the
  cancel routine `0x006F7CD0`, on the
  [JobQuestComplete page](../event/job-quest-triple-receiver.md#cancellation).
- The thread selection inside `0x00894520` and the effect of the cancel, on the
  [NpcBase break natives page](../event/npc-break-natives.md#what-the-natives-do).
- `EntrustItemReceiver`, its 32-byte input, the cache worker `0x006EFBD0` and
  the readers `_canStoreItem`, `_countStoredItem` and `_getStoredItem`, on the
  [armoire page](../net/armoire-storage-state.md#receiver-and-cache).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The four entrust registrars each load `0x00776340` as the member pointer, and `0x00776340` is `c2 04 00`, a bare `ret 4` | STATIC | [Entrust natives](#entrust-natives) |
| The entrust natives read no argument, read no player state and push no result, for `PlayerBase` and `MyPlayer` alike | STATIC | [Entrust natives](#entrust-natives) |
| No vtable slot stands between an entrust native and the bare return, so no subclass can override it | STATIC | [Entrust natives](#entrust-natives) |
| The state that `EntrustItemReceiver` fills is read by `_countStoredItem` and `_getStoredItem`, not by an entrust native | STATIC | [EntrustItemReceiver](#entrustitemreceiver) |
| `_hasAchievementItem` on `MyPlayer` reads one int, maps it through `0x007101E0` and returns the completion bit of the mapped row as a Boolean | STATIC | [`_hasAchievementItem`](#_hasachievementitem) |
| `_hasAchievementItem` returns false for every input outside the 33 listed IDs | STATIC | [`_hasAchievementItem`](#_hasachievementitem) |
| `_cancelJobQuestCompleteTriple` binds to vtable slot 122, whose `MyPlayer` cell is `0x006F95F0` | STATIC | [`_cancelJobQuestCompleteTriple`](#_canceljobquestcompletetriple) |
| `_breakCommand` on `MyPlayer` passes the receiver, the address of a copy of the caller's thread word and the address `0x0134C3FF` to `0x00894520`, with `this` set to the dword at receiver `+0xF8` | STATIC | [`_breakCommand`](#_breakcommand) |
| `_breakCommand` selects a thread of the receiver by the caller's thread word and cancels it the way the `NpcBase` break natives do. It is the calling thread only when the receiver owns that thread | INFERRED | [`_breakCommand`](#_breakcommand) |
| On a control whose vtable is the `PlayerBase` vtable `0x00FD5E04`, `_hasAchievementItem`, `_cancelJobQuestCompleteTriple` and `_breakCommand` reach a bare `ret 4` | STATIC | [Receiver](#receiver) |
| A receiver that fails the cast to `PlayerBase` is never passed to the callback | STATIC | [Receiver](#receiver) |
| The public names of the entrust natives and of `_cancelJobQuestCompleteTriple` are never installed, because `playerbaseclass_u` carries no descriptor for them | INFERRED | [Script side](#script-side) |
| The Lua value a caller sees when a native declares an int result and pushes none | UNPROVED | [Open](#open) |

## Registration

STATIC. Each native has one registrar. The name string of each is referenced
by an immediate operand at exactly one place in `.text`, inside its registrar.
Each registrar is the target of exactly one relative call. For every row but
`_getJob` that call sits between `0x007540BD` and `0x00754723`, in the routine
that starts at `0x00753F90` and returns at `0x007547C2`. The `_getJob`
registrar is called at `0x00757B65`, in a different routine.

| Native | Name string | Registrar | Member pointer, load site | Return list | Argument list |
|---|---|---|---|---|---|
| `_hasAchievementItem` | `0x00FD6264` | `0x00729E00` | `0x0071E5B0`, `0x00729E37` | bool | int |
| `_hasAchievementTitle` | `0x00FD624C` | `0x00729CB0` | `0x0071E5A0`, `0x00729CE7` | bool | int |
| `_cancelJobQuestCompleteTriple` | `0x00FD6CD4` | `0x00735430` | `0x0071E6A0`, `0x00735467` | empty | empty |
| `_breakCommand` | `0x00FD68E8` | `0x00731680` | `0x006DE720`, `0x007316B7` | empty | empty |
| `_getJob` | `0x00FD6818` | `0x00730570` | `0x0071E020`, `0x007305A7` | int | empty |
| `_getEntrustItem` | `0x00FD63B0` | `0x0072AF10` | `0x00776340`, `0x0072AF47` | int | int |
| `_getEnableEntrustItem` | `0x00FD6398` | `0x0072ADC0` | `0x00776340`, `0x0072ADF7` | int | int |
| `_countEntrustItem` | `0x00FD6D0C` | `0x007356D0` | `0x00776340`, `0x00735707` | int | empty |
| `_countEnableEntrustItem` | `0x00FD6CF4` | `0x00735580` | `0x00776340`, `0x007355B7` | int | empty |

The type columns come from the two list builders each registrar calls.
`0x00728C20` appends the entry at offset 0 of the type registry vector
(`0x00728C93..0x00728CA7`), which is index 0. `0x00728B70` appends the entry
at offset 8 (`0x00728BE6..0x00728BFB`), which is index 2. `0x0072B440` appends
no entry, as the
[repeat definition page](define-class-repeat-definition.md#entry-points)
records. Index 0 is `int` and index 2 is `bool` in the registry order of
`xivl-client-structs:docs/widget-native-call-contract.md`, section
Registration.

Each registrar pushes the result of its first builder call as the fifth
argument of the functor wrapper and the result of its second as the fourth
(`0x0072AF7B..0x0072AF8A` for `_getEntrustItem`). The functor constructor
`0x007248D0` copies its fourth argument to functor `+0x14`
(`0x007248F8..0x00724907`) and its fifth to `+0x24` (`0x00724914..0x0072491C`).
The same framework section gives `+0x14` as the argument list and `+0x24` as
the return list for the sibling constructor `0x00724C10`. INFERRED: the first
builder is the return list and the second is the argument list here too. The
`_hasAchievementItem` body agrees with that order, since it reads one int and
pushes one Boolean.

Two functor wrappers are in use. `0x007267D0` reaches `0x007248D0` and the
holder constructor `0x0071E880`, which installs vtable `0x00FD6028`. Its RTTI
name is `MemberFunctionHolder<PlayerBase, void (PlayerBase::*)(ExecuteParameters const&) const>`.
`_cancelJobQuestCompleteTriple` alone uses `0x00726720`, which reaches
`0x00724800` and the holder constructor `0x0071E760` with vtable `0x00FD601C`,
the same name with no trailing `const`. `_getJob` uses a third wrapper,
`0x00726460`, which was not followed here. Both holder constructors store the
member pointer at holder `+0x08` and a zero adjustment at `+0x0C`.

## Receiver

STATIC. Slot 1 of both holder vtables is `0x0071E7D0`. It casts its first
argument from `LuaControl` (`0x01270B4C`) to `PlayerBase` (`0x012BFA48`)
through `0x009DA6CC`. On a null result it returns false and makes no call
(`0x0071E7EE..0x0071E7F5`). Otherwise it calls the pointer at holder `+0x08`
with the cast object plus holder `+0x0C` as `this` and the
`ExecuteParameters` address as the one stack argument, then returns true
(`0x0071E7F8..0x0071E80A`). The executor's handling of a false return is on
the [argument failure page](native-argument-failure-routes.md#0x00cf38a0-and-its-call-sites),
report `Execute`.

The member pointers of the first five rows are thunks that jump through the
receiver's vtable. The cells below were read from the file.

| Native | Thunk offset, slot | `PlayerBase` vtable `0x00FD5E04` | `MyPlayer` vtable `0x00FD785C` |
|---|---|---|---|
| `_breakCommand` | `+0xDC`, 55 | cell `0x00FD5EE0`: `0x006DE970` | cell `0x00FD7938`: `0x006E1220` |
| `_hasAchievementItem` | `+0x1AC`, 107 | cell `0x00FD5FB0`: `0x00776340` | cell `0x00FD7A08`: `0x00705C70` |
| `_cancelJobQuestCompleteTriple` | `+0x1E8`, 122 | cell `0x00FD5FEC`: `0x00776340` | cell `0x00FD7A44`: `0x006F95F0` |

`0x006DE970` and `0x00776340` are both `c2 04 00`. A control with the
`PlayerBase` vtable therefore takes the call, reads nothing and pushes nothing
for these three natives. Of the vtables in `config/ffxivgame.rtti.json`, only
`0x00FD5E04` and `0x00FD785C` have the `PlayerBase` type descriptor
`0x012BFA48` in their RTTI hierarchy, so `MyPlayer` is the only class in the
catalog with a working body.

Each body takes one stack argument, the `ExecuteParameters` address P. The
bodies on this page use three of its fields: the call context pointer at
P `+0x08`, the argument cell container at P `+0x10` and the return list at
P `+0x1C`. The field names follow the
[NpcBase break natives page](../event/npc-break-natives.md#what-the-natives-do)
and are not established here.

## `_hasAchievementItem`

STATIC, `MyPlayer` body `0x00705C70`.

- Argument: cell 0, read as an int through `0x005819A0` (`0x00705C9E..0x00705CA8`).
- The value goes to the item parent helper `0x007101E0` (`0x00705CAB`). A zero
  result stores false (`0x00705CB3..0x00705CBB`).
- A nonzero result goes to `0x0070AB40` (`0x00705CC4`). The
  [titles page](player-achievement-titles.md#_hasachievementtitle-argument-boundary)
  records that routine as the map from an achievement row to its completion
  ordinal. The body tests the bit with that number in the dword array at the
  pointer `MyPlayer+0x114`, loaded at `0x00705CBD`
  (`0x00705CDA..0x00705CEF`).
- Result: one Boolean, pushed through `0x00748870` on the list at P `+0x1C`
  (`0x00705CF3..0x00705D00`).

The body has the shape of the `_hasAchievementTitle` body `0x00705BD0` and
differs only in the helper it calls, `0x007101E0` in place of `0x0070F910`.
`MyPlayer+0x114` is the achievement state whose first `0x80` bytes are the
1024 completion bits, as the
[titles page](player-achievement-titles.md#available-title-storage-and-ordering)
records. The body does not test the pointer for null.

The helper is nonzero for 33 inputs only, so every other int returns false
without reading player state. The argument is an achievement row ID from the
left side of a pair on the reward parents page, and the bit tested belongs to
the right side. For example an argument of 107 tests the bit of row 199. It is
not an item ID. All 33 right side rows carry a `proven` ordinal below 1024 in
[the completion ordinal artifact](../../config/achievement_completion_ordinals.json),
so the bound arm at `0x00705CCC..0x00705CD5`, which calls the
`invalid bitset<N> position` routine `0x006B4AF0`, is not reached through this
helper.

INFERRED: the predicate reports whether the row that holds the item reward is
complete. Earning the listed row alone does not make it true unless the bit of
the parent row is also set.

## `_cancelJobQuestCompleteTriple`

STATIC. The registrar loads the thunk `0x0071E6A0` at `0x00735467`, and the
thunk jumps through vtable offset `+0x1E8`, slot 122. The JobQuestComplete
page records the same binding as an inference.

`MyPlayer` body `0x006F95F0`:

- Arguments: none read. Result: none pushed.
- State: the presenter pointer at `MyPlayer+0x110` (`0x006F95F4`).
- When the pointer is nonzero the body calls the cancel routine `0x006F7CD0`
  on the presenter and then passes the pointer to `0x009D1B17`
  (`0x006F95FE..0x006F960B`), which the JobQuestComplete page reads as the
  free of the presenter.
- The body then writes zero to `+0x110` on both paths (`0x006F960E`).

With no presenter the call only rewrites the zero. The body has no caller by
relative call, so it is reached through the vtable cell only.

## `_breakCommand`

STATIC, `MyPlayer` body `0x006E1220`.

- Arguments: none read. Result: none pushed.
- It calls `0x00CD2660` with `this` set to the dword at P `+0x08` and the
  address of a stack slot as the argument (`0x006E1243..0x006E124F`).
  `0x00CD2660` returns that address. The NpcBase break natives page records
  this routine as the copy of the caller's thread word.
- It calls `0x00894520` with `this` set to the dword at receiver `+0xF8`, and
  with the receiver, the address returned by `0x00CD2660` and the address
  `0x0134C3FF` as arguments (`0x006E125C..0x006E1269`).
- It calls `0x00CD0A30` on the stack slot afterwards (`0x006E1276..0x006E127A`).

`0x0134C3FF` is the cell the Command condition getter returns, as the
[event update producers page](../event/event-update-producers.md) records.
The NpcBase break natives page records that `0x00894520` never reads its
third argument and selects a thread of its first argument by the thread word
alone.

The one difference from the `NpcBase` break thunks is the first argument.
They pass the owner of the calling thread, read through `0x00CD2820`, and use
the dword at that owner `+0xF8` as `this`. This body passes its own receiver
and uses the dword at receiver `+0xF8`.

INFERRED: `_breakCommand` installs the cancel checker on the thread of the
receiver that `0x00894520` selects by the caller's thread word, with the
[effects recorded for the NpcBase natives](../event/npc-break-natives.md#effect-of-the-cancel).
That thread is the calling thread only when the receiver owns the calling
thread. The body reads no Lua argument, so it selects no command by ID.

## Entrust natives

STATIC. Each of the four registrars loads the immediate `0x00776340` into the
register that becomes the member pointer argument of `0x007267D0`. The bytes
at `0x00776340` are `c2 04 00`. The holder invoke `0x0071E7D0` calls that
address directly with the cast receiver as `this`. There is no thunk and no
vtable read on the path, so the receiver's class does not change the target.

The contract of all four is therefore the same:

| Item | Observation |
|---|---|
| Receiver | Any control that casts to `PlayerBase`. The receiver is not read |
| Arguments | Declared as one int for the two `_get` natives and none for the two `_count` natives. No cell is read by the callback |
| Result | Declared as one int. None is pushed |
| State read | None |
| Receiver that fails the cast | Not called, as for every native on this page |

The declared lists still take part in argument marshalling before the call,
as the
[argument failure page](native-argument-failure-routes.md#call-chain)
describes for every native.

The `.text` scan finds the four name strings only in their registrars.
`0x00776340` appears as an immediate at 14 places in `.text`, four of them
the registrar loads above, and fills many vtable cells in `.rdata`, so its
other references say nothing about these natives.

## EntrustItemReceiver

STATIC. Vtable `0x01057470` has two slots. Slot 0, `0x008A1620`, is the
deleting destructor. It runs `0x0089E5E0`, which frees the byte buffer held at
receiver `+0x08..+0x10` (`0x0089E615..0x0089E633`). Slot 1, `0x0089CB90`, is
the apply step. It casts the target to `MyPlayer` and passes receiver `+0x04`
to `0x006EFBD0` (`0x0089CBA6..0x0089CBB4`). The vtable address is referenced
by immediate operand at `0x0089E609`, in that destructor, and at `0x0089F156`,
in the constructor range the armoire page lists. `0x006EFBD0` has one relative
caller, `0x0089CBB4`.

The armoire page records what the worker does with the record: it rebuilds
the categorized catalog ID container at `MyPlayer+0x144` from the 32 received
bytes. It also records the readers. `_countStoredItem` (`0x00706580`) and
`_getStoredItem` (`0x00706620`) read that container through
`+0x148/+0x14C`. Their registrars `0x0072AB20` and `0x0072AC70` load the
thunks `0x0071E6C0` and `0x0071E6D0` (`0x0072AB57`, `0x0072ACA7`), and
`_canStoreItem` (`0x0072A9D0`) loads `0x0071E6B0` (`0x0072AA07`). Those three
calls sit directly before the four entrust registrar calls in the registration
run (`0x007546A5..0x00754723`).

So the received record is read by the client, through the stored item
natives. The entrust natives share only the receiver's name. They do not
read the container.

## Script side

STATIC for the indexes named, with their limits.

- `xivl-client-scripts:lua/registry.json`, script
  `chara/player/playerbaseclass_u`, lists the descriptors `_breakCommand_inl`,
  `_hasAchievementItem_inl` and `_hasAchievementTitle_inl`. It lists no
  descriptor for the four entrust names or for
  `_cancelJobQuestCompleteTriple`. `chara/charabaseclass_u` lists
  `_getJob_inl`.
- `xivl-client-scripts:lua/napi_index.json` holds only names with at least one
  indexed call site. It has no entry for `_breakCommand`,
  `_hasAchievementItem`, `_hasAchievementTitle`,
  `_cancelJobQuestCompleteTriple` or any entrust name. It does hold
  `_canStoreItem`, `_countStoredItem` and `_getStoredItem`, called from
  `widget/ask/itemstorageputwidget` and `widget/ask/itemstoragegetwidget`.

INFERRED from the
[descriptor resolver](lua-call-function-bridge.md#descriptor-resolution-and-alias-installation)
and the `_cpp` suffix recorded on the
[NpcBase break natives page](../event/npc-break-natives.md#registration): a
registered name gets its public alias only through an `_inl` descriptor. The
entrust natives and `_cancelJobQuestCompleteTriple` have none, so their public
names do not exist in the shipped class table.

## Consumer notes

- The data of `EntrustItemReceiver` reaches scripts only through
  `_countStoredItem` and `_getStoredItem`. A model that answers the entrust
  names with a count or an item departs from the client, which returns
  nothing there.
- `_hasAchievementItem` takes a listed achievement row ID and tests the parent
  row's bit. A model keyed on item IDs, or on the listed row's own bit, gives
  different answers.
- `_breakCommand`, `_hasAchievementItem` and `_cancelJobQuestCompleteTriple`
  do nothing on a control that has the `PlayerBase` vtable.

## Open

- UNPROVED: what the Lua caller receives from a native that declares one int
  result and pushes none. The return marshalling after the holder invoke at
  `0x00D19D3B` was not read.
- UNPROVED: any call to the seven natives. No indexed script calls them by
  literal name. A server could name `_breakCommand` or `_hasAchievementItem`
  in a request that looks a method up by name, as the NpcBase break natives
  page infers for its natives. Whether the `_cpp` names of the entrust natives
  and of `_cancelJobQuestCompleteTriple` are reachable that way was not
  traced.
- Each registrar call in the routine at `0x00753F90` is guarded by the byte
  at `+0x0E` of that routine's one stack argument, which is also passed on as
  the registrar's second argument. When the byte is nonzero the routine adds
  1 to the word at `+0x0C` and skips the registrar
  (`0x00754713..0x0075471D`). The meaning of that pass was not traced.
- Whether a thread that the receiver does not own can call `_breakCommand`,
  and which thread `0x00894520` then selects, was not traced.
- [The opcode translation page](../net/opcode-translation-table.md) describes
  `0x0070AB40` as an opcode table. This page follows the titles page. The
  two readings were not reconciled here.
- The functor wrapper `0x00726460` that `_getJob` uses, and its holder class,
  were not followed. The profile accessors page gives the binding class from
  the script side.
- Readers of the container at `MyPlayer+0x144` other than the two stored item
  natives were not searched by displacement.
- Whether a server sets the parent row's completion bit when a listed row is
  earned, which the reward parents page also leaves open.
- `_hasAchievementItem` on a `MyPlayer` whose `+0x114` pointer is null. The
  body does not test it.
- Any live behavior.

## Reproduction

Check the digest. Disassemble the registrars in the registration table, the
builders `0x00728B70`, `0x00728C20` and `0x0072B440`, the wrappers
`0x007267D0`, `0x00726720`, `0x007248D0` and `0x00724800`, the holder
constructors `0x0071E880` and `0x0071E760`, the invoke `0x0071E7D0`, the
thunks `0x0071E5B0`, `0x0071E6A0` and `0x006DE720`, and the bodies
`0x00705C70`, `0x006F95F0`, `0x006E1220`, `0x008A1620`, `0x0089E5E0` and
`0x0089CB90`. Read the three bytes at `0x00776340` and at `0x006DE970`, the
vtable cells in the receiver table and the two cells at `0x01057470`. Search
`.text` for the nine name string addresses as immediates and for relative
calls to each registrar.

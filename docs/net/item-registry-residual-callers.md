# Item registry and command list residual callers

This page closes leads that the item data-flow pages of the retail 1.23b
client leave open: the three other callers of the item control creator
`0x006E2970`, the consumer of the registry count test `0x00764EE0`, the second
command list constructor and the remaining callers of the list destructor, the
call that `0x0075F6A0` makes before it installs a list, the objects behind two
receiver chains, the record that the package lookups return, the predicate
that picks control factory mode 3, and the unreferenced copy of the manager
step.

It does not restate what these pages own. They are linked where a claim
depends on them.

- [Item command queue from wire to Lua](item-command-queue.md): the command
  classes, the list, the drain and the execution slots.
- [s2c 0x0176 and 0x0190 lookup entry](s2c-0176-0190-lookup-entry.md): the item
  work registry, its map, and the `_onUpdateWork` call through `0x006E2970`.
- [Item transaction internals](item-transaction-internals.md) and
  [item transaction failure and ordering](item-transaction-failure-and-ordering.md).
- [Item modifier block and normalItemWork](../script/item-modifier-work.md),
  [item package client model](../script/item-package-client-model.md) and
  [virtual-item creation completion](../script/virtual-item-creation.md).

Labels: STATIC means read from instructions or data in the pinned executable.
INFERRED means a conclusion drawn from STATIC items and named in the text.
UNPROVED means the trace did not reach an answer.

## Inputs

`ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. No client was run.

| Tool | Use |
|---|---|
| llvm-objdump 21.0.0, linear disassembly of `.text` | Every instruction range cited below |
| Python 3 byte scan of `.text` for a rel32 `call`, `jmp` or conditional jump to a target | Every "callers" statement. It does not see a call through a register or a table |
| Python 3 scan of the file for a 32 bit literal | Every "stored address" statement and every vtable membership |
| Direct PE section reads | Vtable cells, the strings at `0x00FD4974`, `0x00FD4984`, `0x00FD498C` and `0x00FD4C24`, the dwords at `0x00FE0508..0x00FE0514`, RTTI locators `0x0115D740` and `0x0115D754` with their base class arrays |
| `config/ffxivgame.vtable_slots.jsonl` and `config/ffxivgame.rtti.json` | Class names of vtables |
| zword `instructions_at` | The body `0x006F8CB0`, which follows inline data that the linear listing decodes wrongly |
| zword `xrefs` | A second check of the two "no reference" results. It reports its index as partial |

Range hashes for the bodies that carry a new claim:

| Range | Bytes | SHA-256 |
|---|---:|---|
| `[0x006F5510,0x006F5639)` | 297 | `69070e4ce7162f0b90d0031ac1dd5d0c2e9244a14f0f7f5db910b5d5619fcec5` |
| `[0x006F5E70,0x006F5F2D)` | 189 | `b0b333286676b8bf59b0c9685ec531dc21e0670b9bb9a4702d3f67522f98be41` |
| `[0x006F71A0,0x006F7335)` | 405 | `5174335661ec2ca5bfcb6bf55f1bef567f9fd486f035decd57347628416467ec` |
| `[0x006F7530,0x006F75CF)` | 159 | `ff731375e9f9face78b9f494341fa3480b9df40ee101a5953635de779a86e2dc` |
| `[0x006F75D0,0x006F76B7)` | 231 | `c90ff9fe339e642d80fc8450e5f11fbb74958c3170ceae34756ae6e300107ad5` |
| `[0x006F76C0,0x006F77F2)` | 306 | `1744fa1e6ffc392e648695de6ca34f9da28bd2a4ac21fa1960311ef5db94c6cf` |
| `[0x006F7800,0x006F787E)` | 126 | `136e7518cdd87f167edd3665be87f2213c476db5d76403f7307df1e0984e89f0` |
| `[0x006F8CB0,0x006F8CD6)` | 38 | `9c43fcde6c2097426c0f26b2c2b445a300e3f6cb60909e56a055ffca6f1733d2` |
| `[0x00764EE0,0x00764F35)` | 85 | `832c036230f7c3c9889da20a3ff8ac46e98b7879ab8aba7a69537e135c8f0490` |
| `[0x0089BA10,0x0089BA61)` | 81 | `91887af8d791b0ceb7910514f2e6bbe6219c6676ac2fa01848f290fa72d5e152` |
| `[0x006E0E00,0x006E0E4E)` | 78 | `031558a4b00a25f10cfd0e78dd7b85da4000d4d3df3473b1b7e0a9b7563acb56` |
| `[0x0075F6A0,0x0075F717)` | 119 | `4e94145e8ada3d2a858998704a4638a30118b3bdc5dbfc0f1fead8a68f398ca9` |
| `[0x00CDAA30,0x00CDAB1E)` | 238 | `f9799c48473f56653742a0bb829619dc46e06e0cfc04809f7cb3c77f2ee0ec9e` |
| `[0x00CD7850,0x00CD7896)` | 70 | `7f4810845fcc86a990a0df77cdea178576b1065d59d66395bee3659bd6cf3f65` |

Names used below. CoreWork is the object at `[[R]+0x04]`, with `R` the result
of `0x00CC7510`, as on the linked pages. An item object is an instance of
`Item` or of a class derived from it, the record that a package slot holds. An
item control is the `ItemBase` script control built for an item object.

## Verdict

| Claim | Tier |
|---|---|
| `0x006E2970` has four direct callers and no stored address. `0x006F7416` raises `_onUpdateWork`, `0x006F7066` raises `_onInit`, `0x006F7206` raises `_onFinalize`, and `0x006F55F6` raises no callback | STATIC |
| `0x006E2970` does not read its `ECX`. Each caller passes a stack `ItemBase` built through `0x006DD450` as the receiver | STATIC for the body and the callers, INFERRED that the object exists only to make the call |
| The output object of item virtual `+0x10` in `0x006E2970` is the instance name string, `_item%llX` of the item id for a `NormalItem` | STATIC |
| `_onFinalize` is dispatched with an empty operand list on a control built from the item object, the same shape as `_onUpdateWork` | STATIC for the calls, INFERRED for the empty list |
| `_onFinalize` has five call sites. They cover the last object of a family 0 or family 1 item id, a family 2 item in a discarded or replaced package, and a family 2 item of key `0xFF` whose control record is released | STATIC |
| `0x006F55F6` belongs to slot 20 of `CommandEventRelationItemBase`, which turns a stored actor, package key and slot back into an item control or nil | STATIC |
| The relation object is built by `ItemBase` control slot 32 from a control parameter of a command record | STATIC for the two bodies, INFERRED for the join |
| `0x00764EE0` is called only by `NormalItem` slot 3. The one call of slot 3 that was found is the `_onInit` admission in `0x006F7800` | STATIC for the sites, UNPROVED that no other site calls slot 3 |
| `_onInit` of a family 0 or family 1 item is raised only when slot 3 of the item answers 1. For a `NormalItem` that is a registry list count of 1 under the item id | STATIC |
| `0x0089BA10` has no direct caller and no stored address | STATIC for the scans, UNPROVED for a computed call |
| The four remaining callers of `0x0089BAD0` are the `ItemManager` destructor, an unwind helper, the actor queue destructor and the receive manager teardown | STATIC |
| A list destroyed there deletes its commands without executing them | STATIC |
| `0x006DC340` appends the control's script record to the engine list at `+0x18C` when it is not already there. This is the list whose members get control slot 4 on each engine update | STATIC for the append, linked page for the walk |
| When the manager step answers 1, slot 4 calls control slot `+0x8C`. For `CharaBase` and `PlayerBase` that slot asks for removal from the list. For `NpcBase` it does so only while control `+0x144` is 0. For `MyPlayer` it is an empty body | STATIC for the slot bodies. Other routes off the list are not excluded |
| The lookup owner at CoreWork `+0x11C` and the object at wrapper receiver `+0x24` have no vtable and so no RTTI class | STATIC |
| The CoreWork constructor stores its seventh stack argument at CoreWork `+0xE8`, and the initializer passes the dword at its `+0x24` in that position | STATIC |
| CoreWork `+0xE8` holds the same pointer as wrapper receiver `+0x24` | INFERRED from the row above and the shared offset `+0x24` |
| `0x006EE480` and `0x006EE3E0` return the item object. Its qword at `+0x10` is the 64-bit item id | STATIC for the fields, INFERRED for the name of the qword |
| `0x00893940` answers true only while a delegated command function of the local player is running, as the linked pages record. Mode 3 is chosen then | STATIC for the chain, linked pages for the meaning |
| Mode 3 appends the new control record to the vector at `+0x10C` of the object passed to `0x00CD7850`. Modes 0 and 1 put it in the container at `+0xD4`. Mode 2 does neither | STATIC |
| `0x006E0E00` has no direct caller and no stored address | STATIC for the scans, UNPROVED for a computed call |

## Callers of the item control creator

STATIC. The byte scan finds four calls of `0x006E2970`: `0x006F55F6`,
`0x006F7066`, `0x006F7206` and `0x006F7416`. The file holds no copy of the
address. The last one is the `_onUpdateWork` builder `0x006F73B0` of the
[lookup entry page](s2c-0176-0190-lookup-entry.md#the-_onupdatework-call).

`0x006E2970` takes three stack arguments: the address of a handle, the engine
cell and the item object (`0x006E29B4..0x006E29C2`). It loads no value from
`ECX`. The first use of `ECX` is a write at `0x006E29D3`. Every caller passes
the address of a stack object that it constructs with `0x006DD450` and
destroys with `0x006DD4D0`. `0x006DD450` writes the `ItemBase` vtables
`0x00FD5484` and `0x00FD5464` (`0x006DD494`, `0x006DD49A`). INFERRED: the
creator is a member function of `ItemBase` that does not use its object, and
the stack object exists only to make the call.

The creator calls item virtual `+0x10` with the engine cell and a local
output object (`0x006E29CD..0x006E29DE`), and destroys that object with the
string destructor `0x00446F50` at `0x006E2AB8`. The slot bodies write a
formatted string into it:

| Class | Vtable | Slot `+0x10` | Format |
|---|---|---|---|
| `NormalItem` | `0x00FD5C84` | `0x006DE430` | The literal `_item%llX` at `0x00FD4C24` with item `+0x10` and `+0x14` (`0x006DE46D..0x006DE49B`) |
| `ImportantItem` | `0x00FD5C40` | `0x006DD360` | The literal `_itemI%llX%08X` at `0x00FD4974` with item `+0x10`, `+0x14` and `+0x24` (`0x006DD39D..0x006DD3D5`) |
| `MoneyItem` | `0x00FD5A54` | `0x006DE080` | Not read past its first call |
| `Item` | `0x00FD5A14` | `__purecall` `0x009D364D` | none |

This is the instance name that the control constructor `0x00CC8280` receives
as its second argument (`0x006E2A3D..0x006E2A48`). `0x00CC8280` passes mode 2
to the factory `0x00CD9360` (`0x00CC82B3`, `0x00CC82EF`) and wraps the result
in the caller's handle through `0x00CD2920` (`0x00CC8318`).

### `_onInit` and `_onFinalize`

STATIC. `0x006F7000` and `0x006F71A0` are the same instruction sequence. A
byte compare of the two 405 byte bodies differs only in the pushed name
literal, the exception handler address and the rel32 call displacements. Each
takes the item object in `ECX` and the engine
cell on the stack, calls `0x006E2970`, casts the handle's control from
`LuaControl` (`0x01270B4C`) to `ItemBase` (`0x012C0864`), builds an operand
list from a zeroed vector through `0x00584E10`, and calls the dispatcher
`0x00CC7A90` on the engine cell with the control, the name and the operand
list. The handle is released through `0x00CD2960`.

| Body | Name literal | Dispatch |
|---|---|---|
| `0x006F7000` | `0x00FD4984`, `_onInit` (`0x006F70EF`) | `0x006F711E` |
| `0x006F71A0` | `0x00FD498C`, `_onFinalize` (`0x006F728F`) | `0x006F72BE` |

No call between `0x00584E10` and the dispatch takes the operand list. INFERRED:
both callbacks receive no operand, only the control as receiver, as the lookup
entry page infers for `_onUpdateWork`. The control fields `+0x64`, `+0x68`,
`+0x6C` and `+0x70` come from the item object's wrapper, as that page lists.
See [the dispatcher page](../script/lua-callback-dispatcher.md) for a handler
that is missing, fails or yields.

The `_onInit` side is recorded on
[held item script class](../script/virtual-item-creation.md#held-item-script-class).
What this page adds to it is under
[the registry count test](#the-registry-count-test).

### Where `_onFinalize` is raised

STATIC. `0x006F71A0` has five direct callers. Each is followed by a call of
`0x007631C0` on CoreWork `+0x118` with the engine cell and the catalog
id at item `+0x24`. `0x007631C0` walks the container at that object `+0x04`
and calls `0x006F63A0` on each member with the two values
(`0x007631C0..0x0076321D`). The object at CoreWork `+0x118` is built by
`0x0076B700`, which writes vtable `0x00FE042C`, cataloged as
`Application::Lua::Script::Client::ItemBindSpreadSheetContainer`
(`0x0076B739`, store to CoreWork at `0x00773513`).

| Site | In | Condition | Item families |
|---|---|---|---|
| `0x006F7389` | `0x006F7380`, the pair of `_onFinalize` and `0x007631C0` | See its three callers below | 0, 1, 2 |
| `0x006F756F` | `0x006F7530` | The item in the control's own slot has family 2 (`0x006F755F`) | 2 |
| `0x006F767D` | `0x006F75D0` | A slot of the package argument holds a family 2 item. With a nonzero third argument the item byte `+0xB8` must also be 1 (`0x006F7661..0x006F7678`) | 2 |
| `0x006F776A` | `0x006F76C0` | A family 2 item of the old package sits at a slot index not below the dword at new package `+0x08` (`0x006F7755..0x006F7765`) | 2 |
| `0x006F77B8` | `0x006F76C0` | A family 2 item of the old package sits at a slot that is empty in the new package (`0x006F7787..0x006F779B`) | 2 |

The family dword is item `+0x84`. The linked pages name family 0 `Normal`,
family 1 `Important` and family 2 `Money`.

Callers of `0x006F7380`:

| Site | In | Condition |
|---|---|---|
| `0x00769F3D` | `0x00769EE0`, the registry removal that the `NormalItem` destructor body calls at `0x006E946E` | The entry list count at node `+0x24` is 1 (`0x00769F2C`). The call comes before the Operator is destroyed |
| `0x00766351` | `0x007662F0`, called by the `ImportantItem` destructor body `0x006E07F0` at `0x006E084E` | The count byte at node `+0x20` is 1 (`0x00766343`). Otherwise the byte is decremented (`0x00766378`) |
| `0x006F77AE` | `0x006F76C0` | The new package holds an item in the same slot and item virtual `+0x08` of the old item answers 0 for it (`0x006F779D..0x006F77A9`) |

The engine cell of the first two is the registry `+0x10`
(`0x00769F39..0x00769F3C`, `0x0076634D..0x00766350`).

So a family 0 or family 1 item raises `_onFinalize` when the last item object
of its id is destroyed, and not when an earlier copy goes. The lookup entry
page describes the count 1 arm of `0x00769EE0` without this call.

The package slot setter `0x006EE0F0` and the slot clear `0x006EE220` delete
the old item object through its slot 0 before they free its wrapper
(`0x006EE162..0x006EE172`, `0x006EE285..0x006EE295`). The wrapper pointer at
item `+0x08` is therefore still valid while the destructor builds the
`_onFinalize` control.

The callers one level up, for the family 2 sites:

| Routine | Caller | Role |
|---|---|---|
| `0x006F76C0` | `0x006F7943` in the publication `0x006F7880` | Called with the committed package and the staged package of the same key, before the committed one is destroyed (`0x006F7932..0x006F795B`) |
| `0x006F75D0` | `0x006F8D4F` in `0x006F8CE0`, `0x006F8DFF` in `0x006F8D90` | One package by key, from the committed map with third argument 0 and from the staged map with 1 |
| `0x006F75D0` | `0x006F8EA6` in `0x006F8E40`, `0x006F8FA6` in `0x006F8F40` | Every package of the committed map with 0 and of the staged map with 1 |
| `0x006F7530` | `0x006F8CC6` in `0x006F8CB0` | See below |

`0x006F8E40` and `0x006F8F40` are called by the manager discard `0x006F9040`
(`0x006F9106`, `0x006F90FE`), which the
[failure and ordering page](item-transaction-failure-and-ordering.md) reaches
from the `CharaBase` finalize slot. `0x006F8CE0` and `0x006F8D90` are called
from the same routine at `0x006F90C5` and `0x006F90B8` with the key dword
`0x00FE0514`, value `0xFC`. That branch was read only as far as the call
sites.

Item virtual `+0x08` is `0x006DE030` for `MoneyItem`. It answers 1 when item
`+0x10`, `+0x14`, `+0x24` and `+0x84` of the two objects are equal and
`0x00765B00` answers nonzero for the two blocks at `+0x8C`
(`0x006DE030..0x006DE071`). For `NormalItem`, `ImportantItem` and `Item` the
slot is `0x006DD420`, which returns 0.

INFERRED. A family 2 item that a publication replaces with an equal item in
the same slot raises neither `_onFinalize` nor, by the test recorded on the
held item page, `_onInit`. Any other replacement or removal raises
`_onFinalize`.

### Release of a key `0xFF` item control

STATIC. `0x006F8CB0` is slot 2 of the `ItemBase` vtable `0x00FD5464`. The RTTI
locator of that vtable, `0x0115D740`, gives offset `0x60` and a base
`Component::Lua::GameEngine::LuaTentativeControl` at displacement `0x60`. The
receiver is therefore control `+0x60`.

`0x006F8CB0` compares the dword at receiver `+0x08`, which is control `+0x68`,
with the dword at `0x00FE0508`, value `0xFF`. On equality it calls `0x006F7530`
with the control and its stack argument. On either branch it then writes 0 to
receiver `+0x04`, which is control `+0x64` (`0x006F8CB3..0x006F8CCB`).

`0x006F7530` finds the package of control `+0x68` in the manager of the
control at `+0x64` (`0x006F7538..0x006F7547`) and the item in slot `+0x6C`
(`0x006F754E..0x006F755C`). For a family 2 item it raises `_onFinalize` and
calls `0x007631C0`. For every family it then clears the slot through
`0x006EE220` and calls `0x00758E20` on CoreWork `+0x128` with the item id
(`0x006F7590..0x006F75C0`). `0x00758E20` adds `0x80` to the first id dword
and jumps to the release `0x00D35B30` on that object `+0x04`. The object is
`0x1C` bytes, built by `0x0075D400` with a call of `0x00D35990` and the
argument `0x20` (`0x0075D428..0x0075D42D`, store to CoreWork at `0x007735DD`).
The [actor pool page](../actor/client-actor-pools-and-release.md#release)
describes that pair as a bitmap id pool.

The [control lifecycle page](../script/control-lifecycle-and-key-allocation.md#release-of-a-tentative-record)
records that the record release `0x00CD8210` calls tentative slot `+0x08`
through `0x00CE1920` only when the record id has a count of exactly 1.
INFERRED: an item of package key `0xFF` is removed from its package, and its
id index returned to the pool, when the last reference to its control record
is released. The virtual item page owns the creation side.

### The relation resolver

STATIC. `0x006F55F6` is in `0x006F5510`, whose one caller is `0x006F5EA5` in
`0x006F5E70`. The file holds one copy of `0x006F5E70`, the cell `0x00FD5564`,
slot 20 of vtable `0x00FD5514`. The catalog names that vtable
`Application::Lua::Script::Client::Control::CommandEventRelationItemBase`, and
its RTTI locator `0x0115D754` lists the bases
`CommandEventRelationControlBase` and `LuaControl`. Slot 20 is `__purecall`
`0x009D364D` in `CommandEventRelationControlBase` (vtable `0x00FD4F6C`, cell
`0x00FD4FBC`) and `0x006F3EF0` in `CommandEventRelationActorBase` (vtable
`0x00FD507C`, cell `0x00FD50CC`).

The constructor `0x006DD5B0` writes the vtable and three fields
(`0x006DD5E9..0x006DD606`):

| Relation offset | Content |
|---|---|
| `+0x08` | Dword behind the first argument |
| `+0x0C` | Dword behind the second argument |
| `+0x10` | Third argument |

Its one caller is `0x006E0DAD` in `0x006E0D30`, slot 32 of the `ItemBase`
vtable `0x00FD5484` (cell `0x00FD5504`). That slot allocates `0x14` bytes and
passes the result of `0x00CC73B0` for control `+0x64`, the address of control
`+0x68` and the dword at control `+0x6C` (`0x006E0D62..0x006E0DAD`). The
linked pages name those fields owner, package key and slot. INFERRED:
relation `+0x08` is the owner's actor id.

`0x006F5510` resolves a relation:

1. It looks relation `+0x08` up through `0x00CC7A50` on its engine argument.
   A null result stores a zero handle and returns
   (`0x006F5558..0x006F5589`).
2. It casts the result from `LuaControl` to `CharaBase` (`0x012709A4`), takes
   the item manager through `0x006F51A0` and calls the committed map lookup
   `0x006EE3E0` with the address of relation `+0x0C` and the dword at `+0x10`
   (`0x006F558E..0x006F55B4`). The cast result is not tested.
3. A null item stores a zero handle. Otherwise it calls `0x006E2970` with the
   handle, the engine argument and the item (`0x006F55BB..0x006F55F6`).

`0x006F5E70` then fills its output cell. With a zero handle it calls
`0x00583F70`, which the
[delegate command page](../script/delegate-command-producer.md) records as
the nil cell builder. Otherwise it takes the control through `0x00CD2990` and
calls `0x0073DE70` (`0x006F5EB2..0x006F5EFD`). It releases the handle through
`0x00CD2960`. No name literal is pushed and `0x00CC7A90` is not called on this
route.

One direct use of control slot `+0x80` was found: `0x006E0230`
(`0x006E0260..0x006E026E`), whose one caller is `0x00896A3E` in the record
start `0x00896950` that the
[command admission page](../script/command-admission-state.md) describes. The
call is made for a cell whose byte `+0x0C` is 4 (`0x00896A2B`). INFERRED: an
item control passed as a command parameter is stored as owner, package key
and slot, and slot 20 rebuilds a control from the committed package when the
parameter is read back. The call site of slot 20 was not found by the direct
scan.

## The registry count test

STATIC. `0x00764EE0` takes an item object, finds the registry node of item
`+0x10` and `+0x14` through `0x00CEFB70` on registry `+0x04`, and returns 1
when the list count at node `+0x24` equals 1 (`0x00764EE3..0x00764F2B`). A
missing node reaches the call of `0x009D22B4` at `0x00764F1F`.

Its one caller is `0x006DE420`, which passes the registry pointer at item
`+0xC0` and the item (`0x006DE420..0x006DE427`). The file holds one copy of
`0x006DE420`, the cell `0x00FD5C90`, slot 3 of the `NormalItem` vtable.

| Class | Slot `+0x0C` | Answer |
|---|---|---|
| `NormalItem` | `0x006DE420` | 1 when the item work registry lists one object under the item id |
| `ImportantItem` | `0x006DD330` | 1 when the count byte at node `+0x20` of its own registry is 1. The key is the item id and the catalog id at item `+0x24`, the find is `0x0077C710` (`0x006DD333..0x006DD356`, `0x00764940..0x00764994`) |
| `MoneyItem`, `Item` | `0x006DD430` | 0 |

The slot is called at `0x006F7863..0x006F7868` in `0x006F7800`, for an item
whose family is 0 or 1. A result of 1 admits `0x006F7340`, which raises
`_onInit` through `0x006F7000`, calls `0x007591E0` on CoreWork `+0x118` and
writes 1 to item byte `+0xB8` (`0x006F7349..0x006F736A`). `0x006F7000` has one
other direct caller, `0x006F7820` in the family 2 arm of the same routine. `0x007591E0` is a bare `ret 4`. The
linked held item page records the branch. What this adds is the meaning of
the answer: `_onInit` of a family 0 or family 1 item runs only when the object
being installed is the only one registered for its id. The scan for an
indirect call of slot `+0x0C` was not made, so other call sites are not
excluded.

The two registries differ. `NormalItem` objects are built by `0x006F1830`
with the pointer at CoreWork `+0x11C` (`0x006F1862`, `0x006F1890`).
`ImportantItem` objects are built by `0x006E2BA0` with the pointer at CoreWork
`+0x120` (`0x006E2BD2`, `0x006E2BF9`), which the constructor `0x006E0760`
stores at item `+0xC0` and registers through `0x00766E30`
(`0x006E07C5..0x006E07CB`). `0x00766E30` inserts a node with count byte 1 or
increments the byte of an existing node (`0x00766EC1`, `0x00766EF0`).
`MoneyItem` objects are built by `0x006DFE60` (`0x006F1916..0x006F1936`),
which calls only the base constructor `0x006DF6A0` and writes the vtable, so
it registers nothing (`0x006DFE8D..0x006DFE9A`). The object at
CoreWork `+0x120` is `0x14` bytes, built by `0x0076B6A0`, with a container at
`+0x04` and the engine cell at `+0x10` (`0x0076B6C8..0x0076B6DE`, store at
`0x00773579`).

INFERRED. A staged package copy registers a second object for the same id, as
the [item work page](../script/item-modifier-work.md#order-of-construction-and-destruction)
records, so the copy does not rerun `_onInit`. Together with the
`_onFinalize` sites above, a family 0 or family 1 id gets one `_onInit` when
its first object is installed and one `_onFinalize` when its last object is
destroyed.

## Command list constructors and destructor

STATIC. `0x0089BA10` calls the list base constructor `0x0077C850` and writes
0 to `+0x0C` (`0x0089BA38..0x0089BA43`). It takes no argument. The byte scan
finds no rel32 transfer to it and the file holds no copy of its address. zword
`xrefs` lists no reference. The sibling `0x0089BA70` differs only in storing
its argument. UNPROVED: whether a computed call reaches it. Nothing found
builds a list with limit 0, so the unlimited drain of the
[command queue page](item-command-queue.md#drain) has no producer in the
scans.

`0x0089BAD0` has nine direct callers. Five are on the command queue page:
`0x006E0E1D`, `0x006E0EB6`, `0x006F1A61`, `0x006F90E6` and `0x0075F676`. The
other four:

| Site | In | Role |
|---|---|---|
| `0x006F50AA` | `0x006F5050` | The destructor body of `ItemManager`. It writes vtable `0x00FD7618` at `0x006F5079`, then destroys the list at manager `+0x20` when the pointer is not null (`0x006F50A1..0x006F50B0`). Direct callers: the scalar deleting destructor `0x00743400` (slot 0, `0x00743403`), `0x006F7C89` and two unwind stubs |
| `0x00719649` | `0x00719640` | Destroys and frees the list that `[ECX]` points to. Its eight callers are all jumps from unwind stubs in `0x00E96B70..0x00EA1F8C` |
| `0x0076605E` | `0x00766000` | Walks a list of batches. For each it destroys the command list at batch `+0x00` and frees the batch (`0x00766046..0x0076606D`). Callers `0x00766AAD`, `0x00766B89` and `0x0076944B` |
| `0x007693AF` | `0x00769320` | Walks the map at receive manager `+0x10`, destroys the command list of each building batch and frees the batch (`0x00769397..0x007693BE`), then walks the map at `+0x04` and calls `0x00766000` for each queue (`0x0076944B`) |

`0x00766B89` is in `0x00766B30`, the erase of one actor's ended batches that
the [transaction internals page](item-transaction-internals.md#when-the-finalize-slot-runs)
cites. `0x00769320` is the teardown that the
[0x0190 consumer page](s2c-0190-persistent-consumer.md#owner-and-lifetime)
names.

The call at `0x006F7C89` destroys a stack `ItemManager` that the held item
callback `0x006F7A60` constructs through `0x006F5100` (`0x006F7BB8`,
`0x006F7C64`) as the receiver of `0x006F7800`, which does not read `ECX`. The
constructor writes 0 to `+0x20` (`0x006F5155`). INFERRED: that destructor
call never reaches `0x0089BAD0`.

`0x0089BAD0` deletes each remaining command through slot 0 with argument 1
and frees its node (`0x0089BB15..0x0089BB53`). It does not call slot 9. So a
batch that is still queued, building or installed when one of these four
routes runs is dropped without effect. For an installed list this includes a
partly drained batch.

## Enrolling the control before the install

STATIC. `0x0075F6A0` takes the engine handle and the control. Before it moves
the list out of the batch it calls `0x006DC340` with the control as receiver
and the engine handle as argument (`0x0075F6C4..0x0075F6CF`). This is the
only direct call of `0x006DC340`.

`0x006DC340` pushes 1 and the control and calls `0x00CC73E0` on the engine
handle (`0x006DC340..0x006DC347`). `0x00CC73E0` resolves the control's script
record through `0x00CD7A30` and calls `0x00CDAA30` on the engine with the
record and the flag (`0x00CC73E0..0x00CC73F7`).

`0x00CDAA30` searches the list at engine `+0x18C` for a node whose `+0x08`
equals the record (`0x00CDAA37..0x00CDAA60`).

| Flag | Record | Action |
|---|---|---|
| Nonzero | Absent | A node is built by `0x00D05A30` and linked before the head, at the tail (`0x00CDAA8A..0x00CDAAB2`) |
| Nonzero | Present | None |
| 0 | Present, engine byte `+0x226` is 0 | The node is erased through `0x00D05AB0` (`0x00CDAB06..0x00CDAB0F`) |
| 0 | Present, engine byte `+0x226` is not 0 | The record is added to the container at engine `+0x198` through `0x00D11940` (`0x00CDAAE8..0x00CDAAF7`) |
| 0 | Absent | None |

The list at engine `+0x18C` is the one that the engine update walks, calling
control slot 4 for each record that passes `0x00CE2410`. That walk, its gates
and its place in the frame are recorded under
[upstream control slot 4](../resource/sqwt-command-parameter-consumer.md#upstream-control-slot-4).
The walk sets engine byte `+0x226` for its duration (`0x00CDA3B0`,
`0x00CDA473`), which is why a removal during the walk is deferred.

Slot 4 of `CharaBase` and `PlayerBase` is `0x006F3000`. When the manager step
`0x006F1A40` returns 1 it calls control slot `+0x8C` with its first argument
(`0x006F3014..0x006F3028`). The `MyPlayer` slot 4 `0x0070A350` and the
`NpcBase` slot 4 `0x006F3110` make the same call (`0x0070A391..0x0070A3A5`,
`0x006F3147..0x006F315B`).

| Class | Slot `+0x8C` | Effect |
|---|---|---|
| `CharaBase` (`0x00FD5CAC`), `PlayerBase` (`0x00FD5E04`) | `0x006DC350` | `0x00CC73E0` with the control and flag 0 |
| `NpcBase` (`0x00FD647C`) | `0x006DE4F0` | The same call, only when the dword at control `+0x144` is 0 |
| `MyPlayer` (`0x00FD785C`) | `0x00776340` | None |

So the install is also what makes the drain run. A character control is put
on the update list when a batch is installed, its slot 4 drains up to 16
commands per update, and it leaves the list on the first update at which the
list is absent or empty and manager byte `+0x60` is set. The command queue
page gives the return value of `0x006F1A40`. `0x00CC73E0` has nine other
direct callers, which were not read, so other routes onto the list are not
excluded.

INFERRED. For a character other than the local player, no item command runs
between updates in which the control is off the list, and the control returns
to it only through `0x0075F6A0` or one of those other callers. The load pass
`0x006EF710` inside `0x006F1A40` stops with it. A deferred End that waits on a
load keeps byte `+0x60` at 0, so the control stays on the list until
publication.

## Receiver objects

STATIC. The object at CoreWork `+0x11C` is the `0x14` byte registry that the
[lookup entry page](s2c-0176-0190-lookup-entry.md#the-registry) records. Its
constructor `0x0076E210` writes no vtable, so it has no RTTI class. The same
holds for its neighbours:

| CoreWork offset | Size | Constructor | Vtable | Store |
|---|---:|---|---|---|
| `+0x118` | `0x10` | `0x0076B700` | `0x00FE042C`, `ItemBindSpreadSheetContainer` | `0x00773513` |
| `+0x11C` | `0x14` | `0x0076E210` | none | `0x00773546` |
| `+0x120` | `0x14` | `0x0076B6A0` | none | `0x00773579` |
| `+0x128` | `0x1C` | `0x0075D400` | none | `0x007735DD` |

The wrappers `0x005763C0` to `0x00576D40` load the dword at their receiver
`+0x24` as the receiver of a holder function. The initializer stores that
pointer at `0x0057A830` after `0x0076B8F0` constructs a `0x1C` byte allocation
(`0x0057A7E4..0x0057A800`). `0x0076B8F0` calls `0x00785510` on `+0x04` and on
`+0x10` and writes no vtable (`0x0076B918..0x0076B92B`). The object has no
RTTI class. This page calls it the receive manager, as the linked pages do.

The same initializer pushes the dword at its `+0x24` for the CoreWork
constructor `0x00773270` (`0x0057A996..0x0057A999`, call at `0x0057A9E9`). Six
more dwords are on the stack above it at the call: one slot reserved at
`0x0057A99A` and five pushes at `0x0057A9D3..0x0057A9DB`. The push at
`0x0057A9B7` is the one argument of `0x00CC9500`, which removes it
(`ret 4` at `0x00CC951C`). The value is therefore the seventh of the twelve
stack arguments (`ret 0x30` at `0x00773651`). The constructor loads
`[ESP+0x40]`, its seventh stack argument under a `0x24` byte frame, and stores
it at CoreWork `+0xE8` (`0x00773376..0x0077337C`). INFERRED from the shared
offset `+0x24`: the initializer's object is the wrapper receiver, so CoreWork
`+0xE8` is the receive manager, which is why `0x006FA7E0` reaches the ended
batches through it.

`0x00CC9320` stores its argument in a one dword holder. In `0x00576430`
(`0x016E`) and `0x005764C0` (`0x0146`) the wrapper also copies the engine
handle from its receiver `+0x00` through `0x00CC9500` and passes it as the
first argument (`0x0057646F..0x00576485`, `0x005764FF..0x0057651A`), then
releases the copy through `0x00CC77F0`. Both holders use it for one thing:
`0x00CC7510`, CoreWork, and `0x0057AB60` to get the local identity for the
compare with the packet's actor key (`0x0076BB48..0x0076BB6B`,
`0x0076BC6D..0x0076BC9A`). The results of those compares are on
[examine equipment](../script/examine-equipment.md#remote-gear-cache-and-publication)
and on the command queue page.

## The record that the package lookups return

STATIC. `0x006EE3E0` and `0x006EE480` return the dword at wrapper `+0x08`, as
the [package model page](../script/item-package-client-model.md#slot-wrappers-and-links)
records. That dword is an item object. The base constructor `0x006DF6A0`
writes the `Item` vtable `0x00FD5A14` and copies the fields below from a
source object (`0x006DF6CD..0x006DF728`).

| Item offset | Content | Locator |
|---|---|---|
| `+0x00` | Vtable. Six slots: deleting destructor, copy, equality, single object test, instance name, apply | `0x00FD5A14`, `0x00FD5C84`, `0x00FD5C40`, `0x00FD5A54` |
| `+0x08` | Wrapper pointer. Wrapper `+0x00` points to the package, `+0x04` is the slot | `0x006E2A66..0x006E2A74`, `0x006EE1CA..0x006EE1CD` |
| `+0x10`, `+0x14` | Item id, low and high dword. The registry key and the `%llX` argument of the instance name | `0x006DE46D..0x006DE474`, `0x00764EE7..0x00764EEA` |
| `+0x18`, `+0x1C`, `+0x20` | Three dwords copied as they are. Not named here | `0x006DF6E5..0x006DF6F7` |
| `+0x24` | Catalog id | `0x006DF6FA..0x006DF701`, linked pages |
| `+0x28` | Sub-object copied by `0x006DD7B0`. The class name string is at its start and the family dword is at item `+0x84` | `0x006DF6F4..0x006DF704`, `0x006E29EB` |
| `+0x8C` | Sub-object copied by `0x007698E0`, compared by `0x00765B00` in the `MoneyItem` equality slot | `0x006DF711..0x006DF71E`, `0x006DE05A..0x006DE066` |
| `+0xB8` | Byte. 0 from the constructor, 1 after `_onInit` was raised | `0x006DF728`, `0x006F736A`, `0x006F7841` |
| `+0xC0` | `NormalItem` and `ImportantItem` only. The registry pointer | `0x006E07C5`, `0x006DE421` |

Allocation sizes: `0xD8` for `NormalItem` (`0x006F1868`), `0xC8` for
`ImportantItem` (`0x006E2BD8`) and `0xC0` for `MoneyItem` (`0x006F1916`).

So the qword that the
[parameter packer](lua-parameter-packers.md#item-records) copies from `+0x10`
of the looked up record is the item id, the same value that keys the item
work registry and that `0x0176` and `0x0190` carry in their first two dwords.
The slot names in the `+0x00` row are readings of the bodies cited on this
page. Slot `+0x14` is on the item work page.

## The mode 3 predicate

STATIC. `0x006E2770` reads its flag argument at `0x006E280D`. For a nonzero
flag it calls `0x00758EC0` on CoreWork (`0x006E281B..0x006E2827`).
`0x00758EC0` loads CoreWork `+0x0C` and jumps to `0x006E1180`, which loads
`+0xF8` of that object and jumps to `0x00893940`. This is the only route to
`0x00893940` in the scan: one jump, no call, no stored address.

`0x00893940` returns 0 when the dword at its receiver `+0x08` is null or the
byte at `+0x20` of the object it points to is 0. Otherwise it reads a byte
through `0x00892550` and returns 1 when it equals the byte at `0x0134C3FF`
(`0x00893941..0x00893967`). The
[command admission records page](../script/command-admission-records.md#record-byte-0x20)
names the receiver the `PlayerManager` at `MyPlayer` `+0xF8`, the pointer at
`+0x08` the active execution record, and the compared byte the kind of the
record's descriptor against the command kind. The
[cancel routes page](../event/event-cancel-routes.md#record-bytes) records
byte `+0x20` as set while a delegated function is running.

INFERRED from those pages. With a nonzero flag, an item control is built in
mode 3 while a command of the local player is inside its delegated function,
and in mode 1 at any other time. The test does not depend on the item, its
owner or the calling control.

What the mode changes is visible in the factory helper `0x00CD7850`, called at
`0x00CD96A8` and `0x00CD989F` with the mode cell as its third argument:

| Mode | Wrapper | `0x00CD7850` |
|---|---|---|
| 0 | `0x00CC80A0` | `0x00CCCD40` with flag 0 (`0x00CD7885..0x00CD7890`) |
| 1 | `0x00CC8140` | `0x00CCCD40` with flag 1 (`0x00CD7874..0x00CD787F`) |
| 2 | `0x00CC8280` | Returns at once (`0x00CD7863`, `0x00CD7895`) |
| 3 | `0x00CC81E0` | `0x00CCDE00` (`0x00CD7865..0x00CD786E`) |

`0x00CCCD40` forwards to `0x00D00920` on its receiver `+0xD4`. The
[group control page](../script/group-control-name-selection.md#extended-group-lookup-and-factory-mode)
records the flag there. `0x00CCDE00` appends its argument to the vector at
its receiver `+0x10C`, reserving `0x40` entries when the vector is empty
(`0x00CCDE01..0x00CCDE2C`). Three routines read that vector, pass each entry
to the record release `0x00CD8210` and empty it: `0x00CCD780`
(`0x00CCD790..0x00CCD84E`), `0x00CCD860` and the body around `0x00CCDAE9`.
`0x00CCD780` first calls `0x00D00770` on receiver `+0xD4`.

INFERRED. A mode 3 control record is held in a separate release vector of the
object that also owns the `+0xD4` container, and is released in bulk by those
three routines. A mode 2 record is held by nothing but the caller's handle,
which fits the callback builders that release the handle after the dispatch.
The identity of the owning object and the events that run the three
routines were not traced.

## The unreferenced manager step

STATIC. `0x006E0E00` tests manager `+0x20`, destroys and frees an empty list,
or calls the drain `0x0089BBA0` with its two arguments, and returns 1 for an
absent or emptied list and 0 after a drain (`0x006E0E03..0x006E0E4B`). It does
not call the load pass and does not read manager `+0x60`.

The byte scan of `.text` finds no rel32 `call`, `jmp` or conditional jump to
`0x006E0E00`. The file holds no copy of the address in any section. zword
`xrefs` lists no reference. The `ItemManager` vtable `0x00FD7618` has two
slots, `0x00743400` and `0x007036E0`, and neither is this body. The next
body, `0x006E0E50`, tests manager byte `+0x60` and the list at `+0x20`
(`0x006E0E50..0x006E0E6A`). It has two direct callers, `0x0075D4A3` and
`0x007695FA`. The
[failure and ordering page](item-transaction-failure-and-ordering.md) names it
the manager readiness test.

UNPROVED: reachability. No static reference of any kind was found, and the
only remaining route would be an address computed at run time. INFERRED: the
body is an unused out of line copy that the linker kept.

## Leads for a sender

These follow from the rows above, INFERRED ones included. None was observed in
retail traffic.

- Item commands for a character other than the local player are drained only
  while that character's control is on the update list. The install puts it
  there, so a batch needs no other trigger.
- An item record whose id already has an object on the client does not raise
  `_onInit` again for a `Normal` or `Important` item. A script state that
  `_onInit` sets up follows the first object of the id, not each resend.
- `_onFinalize` for such an item comes when the last object of the id is
  destroyed. Replacing a package through a staged copy keeps the id alive
  across the publication when the new package holds the same id.
- A `Money` item is compared by id, catalog id, family and the block at
  `+0x8C`. A resend that changes any of them in the same slot raises
  `_onFinalize` on the old object and `_onInit` on the new one. An equal
  resend raises neither.
- Teardown of the receive manager, of an actor queue or of a manager drops
  queued commands without running them, End commands included. No
  `_onUpdateItemPackage` follows for a batch dropped that way.

## Open

- The call site of slot 20 of the `CommandEventRelation` classes, and what
  the cell built by `0x0073DE70` is used for. The join to the command record
  start rests on the one caller `0x00896A3E` of the slot 32 helper.
- Whether item virtual `+0x0C` or `+0x08` has an indirect call site beside
  `0x006F7863` and `0x006F77A5`, `0x006F7852`.
- What the `MoneyItem` instance name slot `0x006DE080` formats, and what
  `0x00765B00` compares in the block at `+0x8C`.
- The `0xFC` branch of `0x006F9040` and the object that `0x00758E70` returns
  there.
- In `0x006F75D0` and `0x006F76C0`, a wrapper whose `+0x08` is 0 and whose
  `+0x0C` or `+0x10` is -1 passes the link test and its null item pointer is
  dereferenced at `0x006F7661` or `0x006F7755`. Whether such a wrapper can
  exist was not established.
- The nine other direct callers of `0x00CC73E0` and the flags they pass, and
  so every route onto and off the engine list at `+0x18C`. The consumer of
  the deferred container at engine `+0x198`.
- What control `+0x144` of an `NpcBase` holds.
- Whether a computed call reaches `0x0089BA10` or `0x006E0E00`.
- The object that owns the `+0xD4` container and the `+0x10C` vector, and
  when `0x00CCD780`, `0x00CCD860` and the body at `0x00CCDAE9` run.
- The item fields at `+0x18`, `+0x1C` and `+0x20`.
- Whether the unwind stubs that jump to `0x00719640` can run in practice.
- Run-time behavior. No client was run.

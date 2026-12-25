# Item command queue from wire to Lua

This page records the ten classes of
`Application::Lua::Script::Client::Command::Item` in the retail 1.23b client:
which received opcode constructs each one, the shared virtual interface, the
list they are appended to, how that list is drained and what each execution
slot calls.

It does not repeat facts that other pages own. The three queue stages, the
delivery pass, the defer flag, malformed counts and missing frame messages are
in [item transaction failure and ordering](item-transaction-failure-and-ordering.md).
Package creation, keys and links are in the
[item package client model](../script/item-package-client-model.md).
Publication and `_onUpdateItemPackage` are in
[retainer item storage](retainer-item-storage.md#refresh-and-packet-ordering)
and
[player trade item publication](player-trade-item-publication.md#dirty-slot-publication).
The work commands are in [s2c 0x00E4, 0x0135 and 0x0176](s2c-00e4-0135-0176.md)
and the [0x0190 consumer](s2c-0190-persistent-consumer.md).

Labels: STATIC means read from instructions or data in the pinned executable.
INFERRED means a consequence that the cited instructions do not state and that
was not run. UNPROVED means a candidate with no supporting instruction found.

## Inputs

`ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs.

The tools were `llvm-objdump -d` over the stated ranges, a linear
`llvm-objdump` scan of `.text` for direct `call` and `jmp` targets, and direct
PE reads of vtable cells, jump tables and constant dwords. Class names and
vtable addresses come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`. A caller census below is the result of
that linear scan. It does not cover a computed call.

## Verdict

| Claim | Tier |
|---|---|
| All ten classes share one ten slot interface. Slot 9 is execution and is pure in the base | STATIC |
| Each of the opcodes `0x0146`, `0x0148` to `0x0156`, `0x016D`, `0x016E`, `0x0176`, `0x018F`, `0x0190` and `0x0191` constructs the classes in the table below, through the append helpers listed there | STATIC |
| Commands are appended at the tail of one list per building batch and executed from the head | STATIC |
| A record of the item, link or removal family is merged only into the command immediately before it | STATIC |
| The drain executes a command, unlinks it, and deletes it, and stops after 16 commands per call | STATIC |
| `ServerOrderUpdateWorkEndCommand` execution is an empty function | STATIC |
| No command class calls a Lua callback from its own execution slot. Callbacks come from the callees of End and of the two work commands | STATIC for the slots, linked pages for the callees |
| The two work commands execute only when the actor has a ready `CharaBase` control, although their execution slots do not read that control | INFERRED |
| The drain runs once per rendered frame | UNPROVED |

## Classes and constructors

STATIC. Vtable cells were read from the file. Sizes are the argument of the
allocation call that precedes each constructor call.

| Class | Vtable | Constructor | Size | Payload held |
|---|---|---|---|---|
| `ItemCommandBase` | `0x010570AC` | set inline by every derived constructor | none | none |
| `ItemClearCommand` | `0x010570D8` | `0x0089BD20` | `0x14` | vector of slot numbers at `+4`, copied by `0x0089C370` |
| `ItemLinkUpdateCommand` | `0x01057104` | `0x0089BD90` | `0x14` | vector of link entries at `+4`, copied by `0x0089C3C0` |
| `ItemPackageUpdateStartCommand` | `0x01057130` | `0x0089B320` | `0x0C` | two dwords at `+4` and `+8` |
| `ItemUpdateCommand` | `0x0105715C` | `0x0089BE00` | `0x14` | vector of item records at `+4`, copied by `0x0089C410` |
| `UpdateEndCommand` | `0x01057188` | `0x0089B540` | `4` | none |
| `UpdateStartCommand` | `0x010571B4` | `0x0089B630` | `8` | mode byte at `+4` |
| `ServerOrderUpdateWorkEndCommand` | `0x010571E0` | `0x0089B730` | `4` | none |
| `UpdateWorkCommand` | `0x0105720C` | `0x0089B7F0` | `8` | owned record pointer at `+4` |
| `ServerOrderUpdateWorkCommand` | `0x01057238` | `0x0089B8D0` | `8` | owned record pointer at `+4` |

The eight bytes of the package start command are the decoded `0x0146` record:
actor dword at `+0`, capacity u16 at `+4`, package key u8 at `+6` and a derived
byte at `+7`. The holder `0x0076BC20` builds that record on its stack
(`0x0076BC4C` to `0x0076BC71`) and the constructor copies it as two dwords
(`0x0089B35F` to `0x0089B367`). The derived byte is the result of comparing
the key with the dword at `0x00FE0520`. Their use is in [examine equipment](../script/examine-equipment.md#remote-gear-cache-and-publication).

The vtable `0x010571E0` is written at three sites: the constructor
`0x0089B730` (`0x0089B765`), the destructor body `0x0089B790` (`0x0089B7B5`)
and the scalar deleting destructor `0x0089BFA0` (`0x0089BFC8`), which is its
slot 0. A raw dword search of the file finds no other copy. The string at
`0x012D7E88` is the RTTI type name
`.?AVServerOrderUpdateWorkEndCommand@Item@Command@Client@Script@Lua@Application@@`
of the type descriptor at `0x012D7E80`. It is not a log or script string.

Each constructor has exactly one direct caller, listed under
[wire to class](#wire-to-class).

## Virtual interface

STATIC. Slot contents were read from the ten vtables. The three shared leaf
bodies are `0x005C5C80` (returns 0 in `al`), `0x00B73290` (returns 1 in `al`)
and `0x00776340` (returns at once and pops one argument).

| Slot | Offset | Base | Overrides | Observed use |
|---|---|---|---|---|
| 0 | `+0x00` | `0x0089B1A0` | one per class | Scalar deleting destructor. Called with 1 by the drain and by the list destructor `0x0089BAD0` |
| 1 | `+0x04` | returns 0 | `ItemUpdateCommand` returns 1 | Tested by the item appender at `0x00764A76` |
| 2 | `+0x08` | returns 0 | `ItemLinkUpdateCommand` returns 1 | Tested by the link appender at `0x00764B76` |
| 3 | `+0x0C` | returns 0 | `ItemClearCommand` returns 1 | Tested by the removal appender at `0x00764C76` |
| 4 | `+0x10` | no effect | `ItemUpdateCommand` `0x0089B530`, tail call to `0x00770260` | Appends the entries of another record vector (`0x00764B15`) |
| 5 | `+0x14` | no effect | `ItemLinkUpdateCommand` `0x0089B310`, tail call to `0x00767170` | Same for link entries (`0x00764C15`) |
| 6 | `+0x18` | no effect | `ItemClearCommand` `0x0089B260`, tail call to `0x007671D0` | Same for slot numbers (`0x00764D15`) |
| 7 | `+0x1C` | returns 0 | `ItemPackageUpdateStartCommand` returns 1 | Tested by `0x0089B450` |
| 8 | `+0x20` | `0x00AB7340`, returns 0 | `ItemPackageUpdateStartCommand` `0x005B1A60`, returns the address of its record at `+4` | Read by `0x0089B450` |
| 9 | `+0x24` | `__purecall` `0x009D364D` | one per derived class | Execution. Called by the drain at `0x0089BC04` with two stack arguments |

The interface has no type tag. A consumer asks a command what it is through
slots 1, 2, 3 and 7. The use of slots 7 and 8 by `0x0089B450` is the `0xFD`
key rewrite in
[received package keys](player-trade-item-publication.md#received-package-keys).

## Wire to class

STATIC. The receive function `0x004DC690` selects a case through the byte table
at `0x004DD5B4`, indexed by opcode minus `0x143`, and the jump table at
`0x004DD4F8`. The case addresses below were computed from those two tables.
Each case calls one wrapper in the range `0x005763C0` to `0x00576D40`. The
wrapper passes the manager pointer at its receiver `+0x24`, whose owner and
lifetime are in the
[0x0190 consumer](s2c-0190-persistent-consumer.md#owner-and-lifetime).

| Opcode | Case | Wrapper | Holder function | Append helper | Class appended |
|---|---|---|---|---|---|
| `0x016D` | `0x004DD30A` | `0x005763C0` | `0x0076BAD0` | `0x0075F720` | `UpdateStartCommand`, mode from payload byte `+0` |
| `0x0146` | `0x004DD1CA` | `0x005764C0` | `0x0076BC20` | `0x0075F860` | `ItemPackageUpdateStartCommand` |
| `0x0148` to `0x014C` | `0x004DD1DE` to `0x004DD22E` | `0x00576560` to `0x00576720` | `0x00580E70` to `0x00581070` | `0x00764A30` | `ItemUpdateCommand` |
| `0x014D` to `0x0151` | `0x004DD242` to `0x004DD292` | `0x00576790` to `0x00576950` | `0x005810F0` to `0x005812F0` | `0x00764B30` | `ItemLinkUpdateCommand` |
| `0x0152` to `0x0156` | `0x004DD2A6` to `0x004DD2F6` | `0x005769C0` to `0x00576B80` | `0x00581370` to `0x00581570` | `0x00764C30` | `ItemClearCommand` |
| `0x016E` | `0x004DD31E` | `0x00576430` | `0x0076BB00` | `0x0075F7C0` | `UpdateEndCommand` |
| `0x0176` | `0x004DD32B` | `0x00576BF0` | `0x0076BD00` | `0x0075F720`, `0x00766840`, `0x0075F7C0` | `UpdateStartCommand` with mode `0xFF`, `UpdateWorkCommand`, `UpdateEndCommand`, in that order, in a batch of its own |
| `0x018F` | `0x004DD33C` | `0x00576C60` | `0x0076BE30` | `0x0075F720` | `UpdateStartCommand` with mode `0xFF` (`0x00759220`) |
| `0x0190` | `0x004DD34D` | `0x00576CD0` | `0x0076BE60` | `0x00766920` | `ServerOrderUpdateWorkCommand` |
| `0x0191` | `0x004DD35E` | `0x00576D40` | `0x0076BF10` | `0x0075F910`, then `0x0075F7C0` | `ServerOrderUpdateWorkEndCommand`, then `UpdateEndCommand` |

The fifteen holder functions of the three record families each call
`0x0076B950` to get the actor's building batch, one decoder, and the family
appender. The decoders in opcode order are `0x00771350`, `0x007713E0`,
`0x00771490`, `0x00771540` and `0x007715F0` for items, `0x00768CF0`,
`0x00768D80`, `0x00768E40`, `0x00768EF0` and `0x00768FA0` for links, and
`0x00769050`, `0x007690D0`, `0x00769170`, `0x00769200` and `0x00769290` for
removals. Entry layouts and counts are in
[payloads and record counts](item-transaction-failure-and-ordering.md#payloads-and-record-counts).

The opcode `0x0147` has no case of its own. Its table entry is the common exit
`0x004DD3A9`.

Constructor callers, one each: `0x0075F765` (`UpdateStartCommand`),
`0x0075F8B6` (`ItemPackageUpdateStartCommand`), `0x00764A9E`
(`ItemUpdateCommand`), `0x00764B9E` (`ItemLinkUpdateCommand`), `0x00764C9E`
(`ItemClearCommand`), `0x0075F802` (`UpdateEndCommand`), `0x0075F952`
(`ServerOrderUpdateWorkEndCommand`), `0x007668A5` (`UpdateWorkCommand`) and
`0x00766985` (`ServerOrderUpdateWorkCommand`). No command of this namespace is
therefore built outside the ten receive paths above.

## The command list

STATIC. A building batch is an 8 byte object built by `0x0075F5B0`.

| Batch offset | Content | Written by |
|---|---|---|
| `+0` | Pointer to a `0x10` byte command list | `0x0075F60D` |
| `+4` | Ended byte | 0 at construction. Set to 1 by the End append `0x0075F841` |
| `+5` | Trade key byte | 0 at construction. Set to 1 by the package start append when the record key equals the dword at `0x00FE0510`, value `0xFD` (`0x0075F889` to `0x0075F895`) |

The command list is a doubly linked list with its head node pointer at `+4`,
its node count at `+8` and a per call limit at `+0xC`. The constructor
`0x0089BA70` stores its argument as the limit. Its one caller passes the dword
at `0x00FD49C4`, value `0x10` (`0x0075F5F4`). A second constructor,
`0x0089BA10`, stores limit 0 and has no direct caller.

`0x0089BCA0` is the insertion routine. It allocates a node through
`0x00778580` with the head as next and the head's previous node as previous,
and links it in (`0x0089BCDB` to `0x0089BCFD`). Its nine direct callers are
the nine append helpers in the table above. A command appended by a helper
therefore goes to the tail, and the list order is the order of receipt for
that actor key.

### Merging

STATIC. The appenders `0x00764A30`, `0x00764B30` and `0x00764C30` read the
last node of the list and call slot 1, 2 or 3 of its command. On a true result
they call slot 4, 5 or 6 of that same command with the new entries and build
nothing. On a false result they build a new command and append it.

Only the last command is tested. Two records of one family separated by a
record of another family, by a package start or by a start become separate
commands, and their relative order is kept. The empty list case of this test is
in [missing frame messages](item-transaction-failure-and-ordering.md#missing-frame-messages).

The start, package start, End and work end helpers (`0x0075F720`, `0x0075F860`,
`0x0075F7C0`, `0x0075F910`) and the two work helpers (`0x00766840`,
`0x00766920`) append without reading the list.

### Leaving the building stage

STATIC. Three holder functions move a batch to the actor queue
(`0x0076BA10`, `0x00768B10`): `0x0076BB00` for `0x016E`, `0x0076BF10` for
`0x0191` and `0x0076BD00` for `0x0176`. No other direct caller of `0x00768B10`
was found. Of the three, only `0x0076BB00` and `0x0076BF10` take their batch
from the building map, so no path was found that queues a building batch
without `0x016E` or `0x0191`.

`0x0076BB00` and `0x0076BF10` then erase the building entry for that key
(`0x007840D0` at `0x0076BBF0` and `0x0076BF83`). The next record for the actor
creates a new batch. `0x0076BD00` builds a batch that is never in the building
map (`0x0076BD46`).

Only `0x0076BB00` reads the trade key byte, through `0x007649A0`
(`0x0076BB87`). `0x0191` and `0x0176` queue under the actor key they were
given.

## Drain

STATIC. The delivery pass `0x007694D0` hands the front batch of an actor to
that actor's item manager through `0x0075F6A0`, which moves the command list
pointer out of the batch (`0x0075F6D5` to `0x0075F6E3`) and stores it at
manager `+0x20` through `0x006E0E70`. That function destroys a different list
already held there (`0x006E0EA4` to `0x006E0EBC`) and writes 0 to manager
`+0x60`. The gates of that pass are in
[receipt, queue and execution](item-transaction-failure-and-ordering.md#receipt-queue-and-execution).

`0x006F1A40` is the per call step of a manager. Its three direct callers are
`0x006F3014`, `0x006F3147` and `0x0070A391`.

| Manager `+0x20` | Action in `0x006F1A40` |
|---|---|
| Null | No command work |
| List with count 0 | The list is destroyed by `0x0089BAD0`, freed, and `+0x20` is set to null (`0x006F1A54` to `0x006F1A6F`) |
| List with commands | `0x0089BBA0` is called with the two arguments of `0x006F1A40` (`0x006F1A7B` to `0x006F1A81`) |

In every case the load pass `0x006EF710` runs next (`0x006F1A8D`). The return
value is 1 only when the list was absent or empty on entry and manager byte
`+0x60` is not 0.

`0x0089BBA0` loops while the count is not 0:

1. It takes the command of the first node (`0x0089BBD2` to `0x0089BBE0`).
2. If the pointer is not null it calls slot 9 with the two arguments
   (`0x0089BBF3` to `0x0089BC04`).
3. It unlinks and frees the node and decrements the count (`0x0089BC19` to
   `0x0089BC38`).
4. It increments a local counter. When the limit is above 0 and the counter has
   reached it, the command is deleted through slot 0 and the function returns
   (`0x0089BC40` to `0x0089BC7C`).
5. Otherwise the command is deleted through slot 0 and the loop continues
   (`0x0089BC52` to `0x0089BC64`).

A command is executed exactly once and does not survive its execution. With
the limit of `0x10`, a batch of more than 16 commands spans several calls, and
the emptied list object is released by the call after the last one. A limit of
0 would mean no limit (`0x0089BC46`).

A function at `0x006E0E00` repeats the list handling of `0x006F1A40` without
the load pass. The linear scan found no direct call or jump to it, and a raw
dword search found no stored pointer to it.

No end marker is tested by the drain. The End command is an ordinary list
member. What makes a batch executable is its move to the actor queue, which
the three opcodes above perform at receipt.

## Execution slots

STATIC. Slot 9 takes two stack arguments. Six of the nine bodies cast the
second argument from `ActorBase` to `CharaBase` with `__RTDynamicCast`
(`0x009DA6CC`, type descriptors `0x01270964` and `0x012709A4`), obtain the
item manager of that control through `0x006F51A0`, and call one manager
function. None of the six tests the cast result.

| Class | Slot 9 | Manager function | Arguments beyond the manager |
|---|---|---|---|
| `UpdateStartCommand` | `0x0089B6F0` | `0x006DD8C0` | Address of the mode byte |
| `ItemPackageUpdateStartCommand` | `0x0089B3F0` | `0x006F41A0` | The cast control, and the record |
| `ItemUpdateCommand` | `0x0089B4F0` | `0x006F4490` | The first slot 9 argument, and the record vector |
| `ItemLinkUpdateCommand` | `0x0089B2D0` | `0x006F46C0` | The entry vector |
| `ItemClearCommand` | `0x0089B220` | `0x006F4800` | The slot vector |
| `UpdateEndCommand` | `0x0089B5F0` | `0x00703700` | The first slot 9 argument |
| `ServerOrderUpdateWorkEndCommand` | `0x0089B7E0` | none | The body is a single `ret 8` |
| `UpdateWorkCommand` | `0x0089B9B0` | none. Calls `0x00765C40` | Record `+8` and record `+0x10` |
| `ServerOrderUpdateWorkCommand` | `0x0089B9E0` | none. Calls `0x00765CF0` | Record `+8` and record `+0x10` |

The two work bodies do not read the second argument. They resolve the first
argument through `0x00CC7510` and take the receiver of the lookup from `+0x11C`
of the object that it leads to (`0x0089B9B8` to `0x0089B9C6`, `0x0089B9E8` to
`0x0089B9F6`).

What each callee commits is recorded elsewhere:

| Callee | State changed | Page |
|---|---|---|
| `0x006DD8C0` | Manager `+0x68` gets the mode, `+0x61` and `+0x64` are cleared | [update mode](item-transaction-failure-and-ordering.md#update-mode) |
| `0x006F41A0` | A staged package is created, copied or reused and becomes manager `+0x64` | [package start](../script/item-package-client-model.md#package-start) |
| `0x006F4490` | Each entry marks its slot dirty and queues a load request. Manager `+0x61` is set | [applying removals and links](item-transaction-failure-and-ordering.md#applying-removals-and-links) |
| `0x006F46C0` | Link wrappers are written, under keys `0xFD` and `0xFE` only | [who writes a link](../script/item-package-client-model.md#who-writes-a-link) |
| `0x006F4800` | Slots of the current staged package are cleared | [applying removals and links](item-transaction-failure-and-ordering.md#applying-removals-and-links) |
| `0x00703700` | With `+0x61` clear, staged packages are published (`0x006F7880`), the callback publisher `0x007034E0` runs and `+0x60` is set to 1. With `+0x61` set, a terminator is queued behind the load requests | [defer flag and stalls](item-transaction-failure-and-ordering.md#defer-flag-and-stalls) |
| `0x00765C40` | The record values go to the virtual `+0x2C` of the looked up entry (`0x00765C95`), then `0x006F73B0` is called (`0x00765CD3`). The linked page identifies that call as the `_onUpdateWork` dispatch | [s2c 0x0176](s2c-00e4-0135-0176.md) |
| `0x00765CF0` | The record values go to the virtual `+0x2C` of the looked up entry (`0x00765D45`). The body has no call to `0x006F73B0` | [0x0190 consumer](s2c-0190-persistent-consumer.md#static-reader-census-and-runtime-boundary) |

### Lua callbacks

STATIC for the slot bodies. No slot 9 body names a script method or calls a
Lua dispatch function itself. The callbacks that a drained batch can raise are
reached one or more calls below a slot:

- `_onUpdateItemPackage`, from the End callee, at publication. See
  [retainer item storage](retainer-item-storage.md#refresh-and-packet-ordering).
- `_onInit` of an item, from the load completion that an item update queued.
  See the
  [staged map](../script/item-package-client-model.md#the-staged-map-and-the-itembase-variant-byte).
- `_onUpdateWork`, from the `UpdateWorkCommand` callee.

The start, package start, link, removal, work end and server order work
commands raise none in the traced bodies.

## Ordering

STATIC unless marked.

- Within one actor key, commands execute in the order of receipt, except that
  an adjacent run of one record family is one command.
- A start, a package start and an End are never merged. Each `0x0146` is its
  own command and sets the current package for the commands that follow it,
  until the next package start or start.
- The End command is the last command of a batch that `0x016E` closed. For
  `0x0191` the last two commands are work end and End. For `0x0176` the batch
  is always start, work, End.
- `0x016D` and `0x018F` both append an `UpdateStartCommand` to the same
  building batch. They differ only in the mode byte.
- INFERRED. Since the work end command does nothing, the visible effect of
  `0x0191` is that of `0x016E` without the trade key test: the batch is closed,
  and its End command publishes whatever item records the batch also holds.
- A batch is executed only after it left the building stage, so no command of
  an open transaction can run before its closing opcode arrived. Commands of
  later batches of the same actor wait for the manager gate at `+0x60`.

The failure cases for a record with no start, a start with no package start
and a transaction with no End are in
[missing frame messages](item-transaction-failure-and-ordering.md#missing-frame-messages)
and are not repeated here. Two additions from the class layer:

- A package start, a start or an End as the first command of a new batch is
  accepted, because their helpers do not read the list. Only the three record
  appenders require a preceding command.
- INFERRED. A `0x0190` record needs no preceding `0x018F`. Its helper appends
  to whatever batch `0x0076B950` returns, creating one when none exists. The
  batch still needs `0x0191` or `0x016E` to leave the building stage. Without
  one of them the command never executes.

## Work commands and the control gate

INFERRED. The delivery pass installs a batch only for an actor whose Lua
control casts to `CharaBase`, has byte `+0x5C` set and has a ready item
manager. A batch made only of work commands (`0x0176`, or `0x018F` to
`0x0191`) passes through the same pass, and its start and End commands use the
item manager. The work values of such a batch are therefore applied only for an
actor that satisfies the item gates, and later than receipt by at least one
delivery pass and one drain. For an actor that has a map entry but no
`CharaBase` control the batch is kept and not executed. This was not run.

## Open

- Whether the three callers of `0x006F1A40` run once per rendered frame. The
  cited pages place them under the regular update `0x00578970`. Its rate was
  not traced here.
- The identity of the first slot 9 argument. It is passed through `0x00CC7510`
  by the work commands and forwarded to `0x006F4490` and `0x00703700`.
- What follows a null result of the `CharaBase` cast in the six casting
  bodies. The delivery pass tests the same cast before it installs a batch, so
  the case needs a control that changes between installation and execution.
- Whether a command that raises a C++ exception in slot 9 is unlinked and
  deleted. The unwind handler at `0x00EBEE87` was not read.
- Why `ServerOrderUpdateWorkEndCommand` exists with an empty body, and whether
  any consumer distinguishes it. No slot other than 0 and 9 is overridden.
- Whether `0x006E0E00` is reachable through a computed call.
- The receiver class behind the lookups of `0x00765C40` and `0x00765CF0`.
- Run-time behavior. No client was run.

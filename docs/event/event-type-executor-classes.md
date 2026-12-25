# Event type to executor class selection

The client keeps two object families under
`Application::Lua::Script::Client::Event`. A condition object (a class derived
from `Event::Base`) describes one registered event of an actor. An execution
record (a class derived from `ExecutionEventBase`) tracks one running event in
the local player's `PlayerManager`. This page joins the wire event type byte
to the condition class, the condition class to the execution record class, and
records the slot contract of the record bases and of the stand-in condition
`OwnerAbsence`. It also answers which EndEvent type bytes select which end
routine for a talk event, the row left open in
[NpcSay window chain](npcsay-window-chain.md#endevent-and-the-client-reply).

## Evidence identity and method

Static observations from retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instructions were read with `llvm-objdump -d`
(Intel syntax) over the cited ranges. Vtable cells, jump tables, byte tables
and data cells were read from the file with a Python PE section mapper. Direct
callers were found by scanning `.text` for `E8` and `E9` displacements that
resolve to the target, and data references by scanning `.text` for the 4-byte
address. Class names are the RTTI names in `config/ffxivgame.rtti.json`. No
client ran.

STATIC is read from instructions or data. INFERRED joins STATIC items and
names them. UNPROVED is not established. A cell in the zero-fill part of
`.data` has no image value, and its run-time value is not claimed. N is a
condition object, Rec an execution record, G the `PlayerManager` at MyPlayer
`+0xF8`.

## Verdict

| Claim | Tier |
| --- | --- |
| Each leaf constructor is called only from the factory of its family, and no factory compares the event type. In the Kick apply the type byte picks a condition vector, the registered object in that vector fixes the family, and its slot 7 fixes Block or NonBlock | STATIC |
| A registration packet builds the Block leaf when its leaf selector byte equals `byte[0x0134C3FE]` and the NonBlock leaf otherwise, in each of the seven factories | STATIC |
| An admitted client-started Block condition runs in `ExecutionClientSideBlockEvent`, an admitted kicked Block condition in `ExecutionServerSideBlockEvent`, a client-started NonBlock condition in `ExecutionClientSideNonBlockEvent`, and a kicked NonBlock condition in no record | STATIC |
| Type 4 has a cell and a server-order counterpart but no condition class and no Kick branch | STATIC |
| The EndEvent type bytes 0 to 5 reach six identical case bodies. The selector byte, not the type, picks the end routine. Routines 0, 1 and 4 receive the event name and not the type, and routine 5 receives a pointer to the type byte that it does not read | STATIC |
| `ExecutionEventBase` has two slots after the destructor, both `0x009D364D` in the base. `ExecutionBlockEventBase` adds six `0x009D364D` slots and one `RET 8` slot. Neither vtable has a further slot | STATIC |
| Record slot 1 is cancel, slot 2 is complete and slot 9 is a rejected hook | INFERRED |
| A delegated function request is refused while G has no active record or record slot 4 returns 0 | STATIC |
| A Block record is "waiting" from the EventStart send of its callback until an EndEvent selector 0 or 1 | INFERRED |
| EndEvent selector 0 with a matching name deletes a server-side record at once and leaves a client-side record in G `+0x08` | STATIC |
| `OwnerAbsence` is built only by `0x00892FF0`, as a copy of the type, priority and Block flag of the condition that routine is called on | STATIC |
| `OwnerAbsence` exists so a running record survives the release of the actor that owns its condition | INFERRED |
| The lifetime of the original condition that `OwnerAbsence` `+0x5C` still points to | UNPROVED |

## Condition classes

STATIC. The base constructor `0x00891FB0` is called by the family
constructors and by `OwnerAbsence` (`0x008928AD`, `0x0089908D`, `0x0089925D`,
`0x0089959D`, `0x0089976D`, `0x00899BCD`). Each leaf vtable is stored by one
constructor, two for the Push leaves, and by one destructor.

| Family | Type cell (slot 5) | Block leaf, vtable, constructor | NonBlock leaf, vtable, constructor | Factory and compare site |
| --- | --- | --- | --- | --- |
| Command | `0x0134C3FF`, zero fill | `CommandBlock` `0x01056CC4`, `0x00892080` | `CommandNonBlock` `0x01056CF8`, `0x008921A0` | `0x006F1C20`, `0x006F1C55` |
| Talk | `0x012C3F7A`, image 1 | `TalkBlock` `0x01056F44`, `0x00892D00` | `TalkNonBlock` `0x01056F78`, `0x00892E30` | `0x006F29B0`, `0x006F29E5` |
| Push | `0x012C3F7B`, image 2 | `PushBlock` `0x01056EDC`, `0x00892980` and `0x00892A00` | `PushNonBlock` `0x01056F10`, `0x00892B40` and `0x00892BC0` | `0x006F2310`, `0x006F2342` and `0x006F2D00`, `0x006F2D2D` |
| Emote | `0x012C3F7C`, image 3 | `EmoteBlock` `0x01056D60`, `0x008922B0` | `EmoteNonBlock` `0x01056D94`, `0x008923E0` | `0x006F2A90`, `0x006F2AC5` |
| Notice | `0x012C3F7E`, image 5 | `NoticeBlock` `0x01056E0C`, `0x00892770` | `NoticeNonBlock` `0x01056E40`, `0x008927F0` | `0x006F1380`, `0x006F13B5` and `0x006F2E80`, `0x006F2EB5` |

Each factory compares the supplied leaf selector byte with
`byte[0x0134C3FE]`, a zero-fill cell. Equality allocates the Block leaf,
inequality the NonBlock leaf. The two Notice constructors have two direct
callers each, one per factory. Every other leaf constructor has one. The per-kind pages own the packet fields and the rest of each
factory: [talk](talk-condition-receiver.md),
[push](push-condition-receivers.md),
[trigger box](trigger-box-reactions.md),
[emote](npc-emote-event-dispatch.md),
[notice](status-condition-receivers.md) and
[command](../input/chara-selection-producers.md).

STATIC. The intermediate vtables `Command` `0x01056C90`, `Emote` `0x01056D2C`,
`Notice` `0x01056DD8`, `Talk` `0x01056E74` and `Push` `0x01056EA8` hold the
cell `0x009D364D` in slots 7, 8, 10 and 11, and `Base` `0x01056C5C` holds it
in slots 5 to 8, 10 and 11. Each intermediate vtable address occurs twice in
`.text`, once in the family constructor that a leaf constructor calls and once
in the family destructor. INFERRED: `0x009D364D` is the pure-call handler, and
no object of an intermediate class is used.

STATIC. The 12 condition slots, read from the leaf vtables:

| Slot | Role | Block leaf | NonBlock leaf |
| --- | --- | --- | --- |
| 1 | Start wrapper that builds the operator vector and calls slot 10 | `0x00897570`, Command `0x00897910` | Same |
| 2 | Rejected hook | `0x00712B40` (`RET 8`), Command `0x00897A20` | Same |
| 3, 4 | Pre and post callbacks | `0x00897660` and `0x008977B0`, Command `0x00897B40` and `0x00897C60` | Same cells. The NonBlock record cells do not call them (record slot 1 `0x00892720` calls only N slot 11, record slot 2 is `RET 8`) |
| 5 | Returns the address of the type cell | Table above | Same |
| 6 | True when the byte at the argument pointer equals the type cell | `0x00899130`, `0x00899810`, `0x008998C0`, `0x00899310`, `0x00899640` | Same |
| 7 | Block predicate | `0x00B73290` (`MOV AL,1`) | `0x005C5C80` (`XOR AL,AL`) |
| 8 | Priority byte, stored through the argument pointer | Object byte `+0x5C`, Emote `+0x60`, Push `+0x64` | `byte[0x01355296]`, zero fill |
| 9 | Status apply | `0x00899050`, Push `0x00894D30` | Same |
| 10 | Leaf Lua callback | Per leaf | Per leaf |
| 11 | Cancel callback | Per leaf | Per leaf |

The callback literals and operators of slots 1, 3, 4, 10 and 11 are in
[callback vectors](event-base-callback-arguments.md#callback-vectors).

STATIC. Notice differs from the other families in two cells. `NoticeBlock`
slot 10 is `0x008927E0` (`RET 0x18`), `NoticeNonBlock` slot 10 is `0x00892850`
(`RET 0x18`) and `NoticeNonBlock` slot 11 is `0x00892860` (`RET 0x10`). A
Notice start therefore calls no leaf Lua callback, and a cancelled
`NoticeNonBlock` calls none either. `NoticeBlock` slot 11 `0x00898310` and the
inherited slots 3 and 4 are real, so a Notice in a Block record still gets
`_onPreEvent`, `_onPostEvent` and `_onEventCancel`.

## Wire type to condition

STATIC. The type cells sit in one run of 17 image bytes at `0x012C3F7A`:
`01 02 03 04 05 32 33 34 35 36 37 4B 4C 4D 4E 4F 50`, followed by zero bytes.
The first five are the direct types, the next six the server-order types 50
to 55 of [server-order type values](server-order-type-values.md).

STATIC. The Kick apply `0x006EE680` tests the type byte in this order.

| Test | Site | Lookup | Vector |
| --- | --- | --- | --- |
| Equals `byte[0x0134C3FF]` | `0x006EE6B0` | By name, `0x0071CA50` at `0x006EE789` | `this` of `0x006EE680` `+0xFC`, command |
| Equals `byte[0x012C3F7A]` (1) | `0x006EE855` | Newest enabled, `0x00720730` at `0x006EE868` | Owner `+0xE8`, talk |
| Equals `byte[0x012C3F7E]` (5) | `0x006EE86F` | By name, `0x006EE89A` or `0x006EE8AC` | Owner `+0x60` when it casts to `DirectorBase`, else `+0x118`, notice |
| Equals `byte[0x012C3F7C]` (3) | `0x006EE8B3` | By name, `0x006EE8C6` | Owner `+0xF8`, emote |
| Equals `byte[0x012C3F7B]` (2) | `0x006EE8CD` | By name, `0x006EE8E4` | Owner `+0x108`, push |
| None of these | `0x006EE8D3` | Jumps to the epilogue at `0x006EE98D` | None |

The lookup result goes to `0x00895D20` (`0x006EE79C`, `0x006EE8F7`) with no
null test. The lookup rules and the null read are recorded in
[set event status readers](../net/set-event-status.md#readers) and
[KickEvent begin path](event-base-callback-arguments.md#kickevent-begin-path).

STATIC. `0x00895D20` calls N slot 7 (`0x00895D27..0x00895D2F`). AL equal to 1
enters `0x00895A30`, which builds an `ExecutionServerSideBlockEvent` on its
active arm (`0x00895B85`) or its pending arm (`0x00895CA6`) and builds none
on the arms that return 0 through `0x00895B37`. Any other value calls
`0x00893B50` (`0x00895D57`) and returns 1. No record is built on that arm.

STATIC. The address `0x012C3F7D` (image 4) occurs once in `.text`, at
`0x0078DF21`, in the arm `0x0078DF1F` of `0x0078DEE0` that converts type 54
back to kind 4.
No slot 5 getter returns it and `0x006EE680` does not compare against it. A
type 4 Kick whose owner resolves, casts and has byte `+0x5C` set takes the
last row. That arm builds no record and calls no outgoing builder.

## Condition to execution record

STATIC. Record constructors and their only direct callers:

| Record class | Vtable | Constructor | Called from |
| --- | --- | --- | --- |
| `ExecutionEventBase` | `0x01056FF4` | `0x00895860` | `0x008958E0` (`0x00895914`), `0x008959C0` (`0x008959F4`) |
| `ExecutionBlockEventBase` | `0x01057004` | `0x008958E0` | `0x00895950` (`0x00895984`), `0x00896680` (`0x008966B4`) |
| `ExecutionServerSideBlockEvent` | `0x01057030` | `0x00895950` | `0x00895A30`, active arm `0x00895B85` and pending arm `0x00895CA6` |
| `ExecutionClientSideBlockEvent` | `0x01057080` | `0x00896680` | Block manager `0x00897310`, activate `0x0089739A` and stage `0x0089749C` |
| `ExecutionClientSideNonBlockEvent` | `0x0105705C` | `0x008959C0` | NonBlock manager `0x00896510` (`0x0089657D`) |

The joined selection:

| Start route | N slot 7 | Record | Held in |
| --- | --- | --- | --- |
| Script natives through the wrappers of the [dispatch spine](event-base-callback-arguments.md#dispatch-spine) | 1 | `ExecutionClientSideBlockEvent` | G `+0x08` active or G `+0x0C` pending |
| Same | 0 | `ExecutionClientSideNonBlockEvent` | List at G `+0x10` |
| Kick `0x012F` through `0x00895D20` | 1 | `ExecutionServerSideBlockEvent` | G `+0x08` or G `+0x0C` |
| Same | 0 | None. `0x00893B50` sends the EventStart and nothing tracks it | Nowhere |

What a Block record holds back is the arbiter rule in
[manager admission](event-base-callback-arguments.md#manager-admission-and-replacement)
and [command admission state](../script/command-admission-state.md): one
active record, one pending record, strictly greater priority to stage, and
the gate byte G `+0x1E`. The NonBlock manager applies none of these.

## Record layout and slots

STATIC, from the constructors.

| Offset | Class | Content | Site |
| --- | --- | --- | --- |
| `+0x04` | Base | N | `0x00895897` |
| `+0x08` | Base | Dword read through the second constructor argument, the owner key | `0x0089589A..0x0089589C` |
| `+0x0C..+0x18` | Base | Container. The dwords at `+0x10`, `+0x14` and `+0x18` are zeroed, `+0x0C` is not written | `0x008958A9..0x008958AF` |
| `+0x1C` | Base | Set once the complete slot has run | Cleared `0x008958B7` |
| `+0x1D` | Base | Set once the cancel slot has run | Cleared `0x008958BA` |
| `+0x1E` | Base | The record owns N and deletes it | Cleared `0x008958BD`, read `0x008953B6` |
| `+0x20`, `+0x21`, `+0x22` | Block base | See [record bytes](event-cancel-routes.md#record-bytes) | `0x00895925..0x0089592B` |
| `+0x24`, `+0x28` | Server Block | Dword, then the waiting byte | `0x00895995`, `0x0089599D` |
| `+0x24`, `+0x28` | Client Block | Dword, then the waiting checker pointer | Zeroed `0x008966C5`, `0x008966CD`. Read by slot 4 `0x00892680` |
| `+0x20` | Client NonBlock | 16-bit thread token | `0x00895A0E` |

The names of `+0x1C` and `+0x1D` are INFERRED from every caller below setting
the byte immediately before the slot call and skipping the call when it is
already 1.

STATIC. Slot cells:

| Slot | `ExecutionEventBase` | `ExecutionBlockEventBase` | Server Block | Client Block | Client NonBlock |
| --- | --- | --- | --- | --- | --- |
| 0 | `0x0089AA00` | `0x0089AA20` | `0x0089AA80` | `0x0089B110` | `0x0089AAA0` |
| 1 | `0x009D364D` | `0x009D364D` | `0x00893DE0` | `0x00893C80` | `0x00892720` |
| 2 | `0x009D364D` | `0x009D364D` | `0x00893E70` | `0x00893D00` | `0x00892750` |
| 3 | | `0x009D364D` | `0x008926E0` | `0x00892670` | |
| 4 | | `0x009D364D` | `0x008926F0` | `0x00892680` | |
| 5 | | `0x009D364D` | `0x00893210` | `0x00893160` | |
| 6 | | `0x009D364D` | `0x00892700` | `0x00892690` | |
| 7 | | `0x009D364D` | `0x00892710` | `0x008926A0` | |
| 8 | | `0x009D364D` | `0x00893DA0` | `0x00896950` | |
| 9 | | `0x00712B40` | `0x00712B40` | `0x008926D0` | |

Contract of each slot, with the caller that fixes it:

| Slot | Contract | Callers read |
| --- | --- | --- |
| 1 | Cancel. Arguments `(G+4, context, reason byte pointer)`. Runs N slot 11 and, for a Block record with `+0x21` set, N slot 4 with false. The server Block cell runs N slot 11 only when the reason byte equals `byte[0x01355294]`, see [the cancel boolean](event-cancel-routes.md#the-cancel-boolean) | `0x00893B23`, `0x0089356A`, `0x0089571A`, `0x00895ECF`, guarded by `+0x1D` |
| 2 | Complete. Arguments `(G+4, context)`. A Block record with `+0x21` set runs N slot 4 with true. The NonBlock cell is `RET 8` | `0x00893ACE`, `0x008934E5`, `0x00895E3A`, guarded by `+0x1C` |
| 3 | Class predicate. Server Block returns 1, client Block 0 | `0x008934EF`, `0x00893574`, `0x00897161` on the active record. `0x00895C2D` and `0x0089742F` on the pending record |
| 4 | Waiting predicate. Client: dword `+0x28` nonzero. Server: byte `+0x28` | `0x00893700`, `0x00896FF0` |
| 5 | Checker factory. Client: allocates `0xC` bytes, constructs a `ClientOrderEventWaitingResumeChecker` (vtable `0x01056DC8`) over the record through `0x00899490` and stores it through the argument pointer. Server: stores null | `0x008933B9` in `0x00893380` |
| 6 | Enter waiting. Client: stores the argument at `+0x28`. Server: writes 1 to byte `+0x28` | `0x00893400` (tail jump), `0x00895BCA`, `0x00893DC1` |
| 7 | Leave waiting with a result byte. Client, when record `+0x28` is not null: writes 1 to checker `+8`, the argument to checker `+9`, clears checker `+4` and record `+0x28`. Server: clears byte `+0x28` | `0x008934C8` with 0, `0x00893548` with 1 |
| 8 | Start after promotion from pending, returning a success byte | `0x00893468` in `0x00893410` |
| 9 | Rejected hook, run when slot 8 returns 0. Client Block forwards to N slot 2. The base and server cells are `RET 8` | `0x00893478` in `0x00893410` |

Slots 1 to 4 and 8 are described further in
[pre, post and cancel timing](event-base-callback-arguments.md#pre-post-and-cancel-timing),
[readiness check](server-order-type-values.md#readiness-check-on-the-prior-block)
and [promotion](../script/command-admission-state.md#promotion-of-a-staged-command).
The rows for slots 5, 6, 7 and 9 and the slot 3 callers add to those pages.

STATIC. Neither base vtable has a slot beyond those listed. The record slots
are called from the manager routines and from the routines reached through
`PlayerManager` vtable `0x0105706C` slot 1 `0x00896090` and slot 2
`0x00896260`. Slot 1 compares a 16-bit token. A token equal to the word at
`0x0134BC18` reaches `0x00893AB0`, one equal to the word at `0x0134BC1C`
reaches `0x00894AB0`, and one between the words at `0x0134BC20` and
`0x0134BC3C` reaches `0x00895DD0`. Slot 2 reaches `0x00893B00`, `0x00894BC0`
and `0x00895E60` for the same three tests. INFERRED from the complete and
cancel slots those routines call: slot 1 is the finished-thread listener and
slot 2 the cancelled-thread listener. `0x00895DD0` and
`0x00895E60` walk the list at G `+0x10`, match the token at node `+0x28`
(record `+0x20`), run slot 2 or slot 1 once and erase the node through
`0x0089AE10`.

### Waiting state

STATIC. `0x00893380` (slot 5 on the active record) has two callers,
`0x006E5C45` in `0x006E5C00` and `0x006E8C09` in `0x006E8B30`. Each caller
first calls an EventStart request sender (`0x006E2E40` at `0x006E5C35`,
`0x006E2FB0` at `0x006E8BF9`, see
[parameter packers](../net/lua-parameter-packers.md)) and then passes the
returned checker to `0x00893400` (`0x006E5C7C`, `0x006E8C3B`), which tail
jumps to slot 6 of the active record. `0x00893380` reads the vtable of G
`+0x08` with no null test (`0x008933AC..0x008933B1`).

STATIC. The delegated function request `0x00896F70` reads the active record
and calls slot 4 (`0x00896FE0..0x00896FF4`). A null record or a zero result
jumps to the refusal arm at `0x008971B4`. After admission it sets record
`+0x20`, and when slot 3 returns 1 it runs `0x00892F60`, the pre callback of a
server-side record (`0x00897155..0x0089716C`).

STATIC. Checker slot 1 `0x00899DB0` stores through its first argument the
dword at `0x0130CECC` (image 1) while checker `+8` is zero. Once it is set,
it stores the dword at `0x0130CED0` (image 2) when checker `+9` is 1 and the
dword at `0x01377ECC` (zero fill) otherwise.

INFERRED from these three items. A client-side Block record waits from the
request send made by its own Lua callback until an EndEvent with selector 0
or 1. A server-side record waits from its start (`0x00895BCA` or
`0x00893DC1`) until the same EndEvent. A `0x0130` function request that
arrives for a client-side record before the callback has sent its request, or
after the EndEvent, is refused.

## EndEvent type bytes for a talk event

STATIC. `0x008A13A0` reads the type byte, bounds it at `0x65` and indexes the
byte table `0x008A149C`. The table holds case 0 to 5 for types 0 to 5, cases 6
to 11 for types 50 to 55, case 12 for types 75 to 80, 100 and 101, and case 13
for every other value. The jump table `0x008A1464` sends cases 0 to 5 to
`0x008A13DA`, `0x008A13BA`, `0x008A13CA`, `0x008A13EA`, `0x008A13FA` and
`0x008A140A`. Those six bodies are the same four instructions: load the
staging pointer, load its `+0x18` into ECX, store the pointer back and jump
to `0x008A09E0`. Cases 12 and 13 are the bare return at `0x008A145F`.

STATIC. `0x008A09E0` switches on the selector byte through `0x008A0A3C`. A
selector above 5 returns at `0x008A0A38`.

| Selector | Thunk | Routine | Type byte passed |
| --- | --- | --- | --- |
| 0 | `0x006E1080` | `0x008934A0` | No |
| 1 | `0x006E10A0` | `0x00893520` | No |
| 2, 3 | Return at `0x008A0A38` | None | |
| 4 | `0x006E10C0` | `0x008935B0` | No |
| 5 | `0x006E10E0` | `0x00893800` | The dword at staging `+0x08`, which `0x0089E2D0` fills with the address of the type byte. `0x00893800` reads neither it nor the name |

So for a talk event the type byte 1 selects nothing that types 0, 2, 3, 4 and
5 do not also select. Routines `0x008934A0`, `0x00893520` and `0x008935B0`
compare the event name with the name of the active record's condition
(`0x008934B5`, `0x00893535`, `0x008935E9`) and receive no type. The server-order type 51 takes case 7, whose selectors are in
[EndEvent selector](server-order-talk-admission.md#endevent-selector). The
selector rows repeat
[s2c 0x0131](npc-emote-condition-wire.md#s2c-0x0131). The identical case
bodies are the addition here.

STATIC. After the complete slot, `0x008934A0` calls record slot 3
(`0x008934EF`). A result of 1 deletes the record, clears G `+0x08` and turns
latch G `+0x1C` into G `+0x1D` (`0x008934F5..0x00893515`). Any other result
returns with the record still active. `0x00893520` does the same after the
cancel slot (`0x00893574..0x0089359A`). A client-side record therefore
outlives its EndEvent and is removed by the thread listeners `0x00893AB0` or
`0x00893B00`, which skip the slot call because `+0x1C` or `+0x1D` is already
set.

## OwnerAbsence

STATIC. `OwnerAbsence` (vtable `0x01056FAC`) has one constructor,
`0x00899BA0`, with one direct caller, `0x00893071` in `0x00892FF0`.
`0x00892FF0` is a method of a condition N. It allocates `0x64` bytes and
passes the constructor N, the address of the name at N `+0x04`, the result of
N slot 5, the result of N slot 8 and the result of N slot 7
(`0x0089301A..0x00893071`). The constructor stores:

| Offset | Content | Site |
| --- | --- | --- |
| `+0x04` | Name, through the base constructor | `0x00899BCD` |
| `+0x58` | `byte[0x0134C3FD]`, as the base constructor does | `0x00899C01..0x00899C07` |
| `+0x5C` | Pointer to the original N | `0x00899BE2` |
| `+0x60` | Type byte, copied from the cell N slot 5 returned | `0x00899BEF..0x00899BF2` |
| `+0x61` | Priority byte from N slot 8 | `0x00899BF5..0x00899BFB` |
| `+0x62` | Block flag from N slot 7 | `0x00899BF7..0x00899BFE` |

STATIC. Its slots:

| Slot | Cell | Behavior |
| --- | --- | --- |
| 1 | `0x00CCAF50` | `RET 0x18`. Start does nothing |
| 2 | `0x00712B40` | `RET 8` |
| 3 | `0x00A72A20` | `RET 0xC`. No pre callback |
| 4 | `0x00899C30` | When `+0x5C` is not null, calls slot 4 of the original with the same four arguments and clears `+0x5C` |
| 5 | `0x00899C60` | Returns the address of its own `+0x60` |
| 6 | `0x00899C70` | Compares its own `+0x60` with the byte at the argument pointer |
| 7 | `0x00899C80` | Returns `+0x62` |
| 8 | `0x00899C90` | Stores `+0x61` through the argument pointer |
| 9 | `0x00A72A20` | `RET 0xC`. Status apply does nothing |
| 10 | `0x00CCAF50` | `RET 0x18` |
| 11 | `0x00899D00` | When `+0x5C` is not null, tail jumps to slot 11 of the original. It does not clear `+0x5C` |

STATIC. `0x008930E0`, a record method, is the only caller of `0x00892FF0`
(`0x0089310C`). It replaces record `+0x04` with the new object and writes 1 to
record `+0x1E` (`0x00893121`, `0x0089313C`). The record destructor
`0x00895380` deletes record `+0x04` when `+0x1E` is set
(`0x008953B6..0x008953C9`), and the copy routine at `0x0089AB24` carries the
byte over. `0x008930E0` does not delete the object it replaces.

STATIC. `0x008930E0` has two callers, both in `0x008955C0`. That routine
converts its second argument to a key through `0x00CC73B0` and then:

1. Deletes the pending record at G `+0x0C` and clears G `+0x1C` and `+0x1D`
   when the record's `+0x08` equals the key (`0x0089560F..0x00895675`). Only
   record slot 0 runs.
2. Tests the active record with `0x00895400`, which is true when record
   `+0x08` equals the key or the key is found in the container at record
   `+0x0C`. On a match it calls `0x008930E0` and then `0x00894630`
   (`0x00895679..0x0089569C`), the ending routine recorded under
   [gate byte](../script/command-admission-state.md#gate-byte).
3. Applies the same test to every NonBlock record in the list at G `+0x10`.
   On a match it calls `0x008930E0`, runs slot 1 once with the reason address
   `0x012D7C38`, passes the address of record `+0x20` to `0x006DE2D0` and
   calls `0x00CD09A0` on the result (`0x008956CD..0x00895753`). INFERRED:
   this cancels the thread of the record's token. The loop does not erase the
   node.

STATIC. `0x008955C0` is reached only through the thunk `0x006E11B0`, whose
callers are `0x00762C96` in `0x00762C80` and `0x0076349B` in `0x00763480`.
`0x00763480` is slot 5 of the `LuaActorImpl` vtable, recorded in
[current area master list](../actor/current-area-master-list.md). No direct
call or address reference to `0x00762C80` was found in `.text`.

INFERRED from the callers and the copied fields. When an actor's Lua
implementation is released while one of the local player's records belongs to
it, the record's condition is swapped for an `OwnerAbsence` copy. The copy
keeps the EventUpdate type byte (through slot 5, which `0x00892550` reads),
the priority and the Block flag valid for the end of the record. It drops the
leaf callback and the pre callback, forwards one post callback and any cancel
callback to the original, and is freed with the record.

## Server-facing observations

These follow from the STATIC rows above and were not exercised in a client.

- A Kick names a family through its type byte, but the Block or NonBlock
  outcome was fixed earlier by the registration packet's leaf selector. A Kick
  for a NonBlock condition creates no record, so a later `0x0130` function
  request has no active record from it, and an EndEvent finds no record from
  it to match.
- A Kick with type 4, or any value other than the command cell, 1, 2, 3 and 5,
  is consumed silently on the ready-owner path.
- The EndEvent type byte is not validated for types 0 to 5. Only the selector
  and, for selectors 0, 1 and 4, the event name matter.
- A `0x0130` function request is admitted only while the active record is
  waiting. For a client-started talk that is after the client's own
  EventStart and before the EndEvent.
- EndEvent selector 0 does not free a client-side record. The record leaves G
  `+0x08` when its Lua thread finishes or is cancelled.

## Open

- The lifetime of the original condition after `0x008930E0`. `OwnerAbsence`
  slots 4 and 11 call through `+0x5C`, and whether the original is still
  allocated at that time was not traced.
- The caller of `0x00762C80`, the second route into `0x008955C0`.
- What fills the container at record `+0x0C` that `0x00895400` searches, and
  what `0x0077E7C0` does to it on a match.
- The meaning of the three result dwords `0x0130CECC`, `0x0130CED0` and
  `0x01377ECC` that the waiting checker returns, beyond the cancellation
  reading of `0x0130CED0` in
  [server-order talk admission](server-order-talk-admission.md#endevent-selector).
- The run-time writers of `byte[0x0134C3FE]`, `byte[0x0134C3FF]` and
  `byte[0x01355296]`. Every Block or NonBlock and command-type statement here
  is relative to those cells.
- The bytes `0x4B` to `0x50` at `0x012C3F85..0x012C3F8A` and the EndEvent
  case 12 types 75 to 80, 100 and 101. Their case is a bare return, and the
  readers of those bytes were not traced.
- Whether `0x009D364D` is the pure-call handler. Its callee `0x009DF187` was
  not read.
- The record slot 0 destructors, the dword at server record `+0x24`, which
  slot 8 `0x00893DA0` passes to `0x0089EB40`, and the dword at client Block
  record `+0x24`.
- Whether any routine other than the EndEvent routines `0x008934A0` and
  `0x00893520` calls record slot 7. The waiting interval above rests on those
  two callers.
- Whether any caller outside the record cells invokes condition slots 3 and 4
  for a NonBlock condition.

## Reproduction

Disassemble `0x00891FB0..0x0089B200`, `0x006EE680..0x006EEA00`,
`0x008A09E0..0x008A0A3C`, `0x008A13A0..0x008A1464`, `0x006E1080..0x006E11C4`
and the factory compare sites with `llvm-objdump -d` on the identified
executable. Read the vtable cells at the listed addresses, the byte table
`0x008A149C` (102 bytes), the jump tables `0x008A1464` and `0x008A0A3C`, and
the 17 bytes at `0x012C3F7A` through the PE section table. Scan `.text` for
relative calls and jumps to each constructor and to `0x00892FF0`,
`0x008930E0`, `0x008955C0`, `0x006E11B0`, `0x00893380` and `0x00893400`. No
instruction body or decompiled body is needed in a published artifact.

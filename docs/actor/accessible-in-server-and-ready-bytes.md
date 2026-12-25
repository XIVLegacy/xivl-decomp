# Accessible-in-server and ready bytes

Three bytes gate most actor consumers in the script control layer: control
`+0x5C`, control `+0x5D` and byte `+0x59` of the name structure at `CharaBase
+0x60`. This page records a store census for the three offsets, the native
caller of the Lua hook `_onChangeAccessibleInServer`, and the contract of the
getter `_isAccessibleInServer`.

The main result is a polarity. Byte `+0x5D` is the stored shadow flag of Map
`0x017B`. The script layer reports an actor as accessible in the server while
that byte is zero. A control is constructed accessible, and a server makes it
inaccessible by sending a nonzero flag.

Facts owned by other pages are linked and not repeated:

- [Shadow flag state](../net/shadow-flag-state.md) owns the `0x017B` wire byte,
  the `0x004D8860` case and the store in `0x006DBE50`.
- [Low-opcode pair staging](../net/low-opcode-pair-staging.md#flag-effect) owns
  the `0x0007` sweep that reaches the same slot, and the thunk `0x005752B0`.
- [Lua-control ready-byte writer](kick-gate-writer.md) owns the `+0x5C` writer
  `0x00767028` and its conditions.
- [SetActorName display-name id](../resource/display-name-id-zero.md#the-name-structure)
  owns the name structure and its byte `+0x59`.
- [Receiver dispatch](../net/actorimpl-receiver-dispatch.md#native-extra-stat-dispatch-and-mutable-holder)
  owns the NullActorImpl pending record and command queue handoffs.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32
image base `0x00400000`. Addresses are VAs.

Instructions were read with `llvm-objdump -d --x86-asm-syntax=intel` (LLVM
21.0.0). The store census is a text scan of one linear llvm-objdump
disassembly of the whole `.text` section. Direct callers come from the `call`
and `jmp` rel32 targets of the same listing. Vtable words, pointer cells and
strings were read from the file-backed sections with Python. Class names come
from `config/ffxivgame.rtti.json`. Script-side names come from the index files
of `xivl-client-scripts` (`lua/registry.json`, `lua/napi_index.json`). A
decompiler was not used for any claim below. No client code ran.

STATIC means read from instructions or data. INFERRED means concluded from
STATIC reads without tracing every link. UNPROVED means the instructions do not
settle it.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| `0x006FB430`, the only code reference to the string `_onChangeAccessibleInServer` at `0x00FD45B8`, is vtable slot 31 (offset `0x7C`) of `CharaBase`, `NpcBase`, `PlayerBase` and `MyPlayer`. Every other control class in the catalog holds the stub `0x00712B40` there | STATIC | [The slot](#the-slot) |
| The only dispatch of slot 31 found in the script control and receiver code is the tail jump at `0x006DBE71`, taken only when the stored `+0x5D` byte changes | STATIC | [The slot](#the-slot) |
| The hook is called with two values after the control: `(+0x5D == 0)` for the new byte, then `(+0x5D == 0)` for the previous byte | STATIC | [Hook arguments](#hook-arguments) |
| Those two values reach Lua as booleans | INFERRED | [Hook arguments](#hook-arguments) |
| `_isAccessibleInServer` (callback `0x006FA3A0`) returns one value, true when control `+0x5D` is zero. It reads no other field | STATIC | [Getter](#getter) |
| On the three routes that enter `0x005752B0`, the value delivered to a bound control is 0 or 1, because that thunk normalizes the byte before the slot-89 jump | STATIC | [Trigger](#trigger) |
| No other code dispatches implementation slot 89 | UNPROVED | [Open](#open) |
| Control `+0x5D` has three literal byte stores on the control hierarchy: constructor clear `0x006DBBBC`, changed-value setter `0x006DBE5D` and the initialization seed `0x006E0184` | STATIC | [Store census](#store-census) |
| The seed `0x006E0184` copies pending-record byte `+0xC9` and does not call slot 31 | STATIC | [Unbound actors](#unbound-actors) |
| A flag that arrives before the control exists is applied without the hook on the pending-record arm, and with the hook on the queued-receiver arm | INFERRED | [Unbound actors](#unbound-actors) |
| Control `+0x5C` has two literal byte stores on the control hierarchy: constructor clear `0x006DBBB8` and `0x00767028`. No literal store clears it after it is set | STATIC | [Store census](#store-census) |
| No packet field writes control `+0x5C` directly | INFERRED | [Store census](#store-census) |
| Name-structure byte `+0x59` on a `CharaBase` is written by the structure constructors and copies and by `0x006FB0CC`, `0x006FB226` and `0x006FB2D8` | STATIC | [Name structure byte](#name-structure-byte) |
| A server sets the inaccessible state with a nonzero `0x017B` byte and restores the accessible state with a zero byte | INFERRED | [What a server sends](#what-a-server-sends) |
| The visible effect of the hook in a running client | UNPROVED | [Open](#open) |

## The slot

STATIC. The string `_onChangeAccessibleInServer` is at `0x00FD45B8`. One
instruction references it, the `push 0xfd45b8` at `0x006FB50A` in the function
that starts at `0x006FB430`. That function has no direct caller. Its address
appears in four cells of the file-backed image:

| Cell | Vtable | Class (RTTI catalog) | Slot |
|---|---|---|---|
| `0x00FD5D28` | `0x00FD5CAC` | `Application::Lua::Script::Client::Control::CharaBase` | 31 |
| `0x00FD64F8` | `0x00FD647C` | `...::Control::NpcBase` | 31 |
| `0x00FD5E80` | `0x00FD5E04` | `...::Control::PlayerBase` | 31 |
| `0x00FD78D8` | `0x00FD785C` | `...::Control::MyPlayer` | 31 |

Each cell is `0x7C` past its vtable. `ActorBase` (`0x00FD4FE4`) and the other
control classes of the catalog (`WidgetBase`, `DesktopWidget`, `DirectorBase`,
`AreaBase`, `PrivateAreaBase`, `GroupBase`, `ItemBase`, `CommandBase`,
`StatusBase`, `QuestBase`, `JudgeBase`, `SpreadSheet`, `WorldMaster`,
`CutScene`, `Global` and the utility classes) hold `0x00712B40` at offset
`0x7C`. That routine is a bare `ret 0x8`.

STATIC. `0x006DBE50` is the only routine found that dispatches the slot. It
takes the control in `ECX` and two stack arguments, a context word and the new
byte. It loads the old byte from `[ECX+0x5D]` (`0x006DBE51`), stores the new
byte (`0x006DBE5D`) and, when the two differ, replaces its second stack
argument with the old byte (`0x006DBE6A`) and tail-jumps through `[vtable+0x7C]`
(`0x006DBE6E..0x006DBE71`). Equal bytes return through `ret 0x8` at
`0x006DBE74`. A scan of the listing for a load or call through `+0x7C` with a
non-stack base in `0x006B0000..0x007A0000` and `0x00890000..0x008A0000` gives
this site plus `0x006B2D82`, `0x006CB40A` and `0x0070189A`. All three read
data fields. `0x006B2D82` passes the loaded dword to `0x009D1BE9` and the
routine then overwrites the field at `0x006B2D92`. `0x006CB40A` subtracts a
pointer at `+0x74` from it. `0x0070189A` reads the result of `0x006EE3E0` or
`0x006EE480`. The object types at the three sites were not established.

The single direct caller of `0x006DBE50` is `0x0089CC7E` in `0x0089CC70`, slot
1 of the `ChangeShadowActorFlagReceiver` vtable `0x0105730C`. It passes its own
byte `+4` as the new value, its first argument as the context word and its
second argument as the control.

## Hook arguments

STATIC. `0x006FB430` reads the current byte from `[control+0x5D]` at
`0x006FB45D` and builds an argument vector. Two cells are appended through
`0x00748BF0`:

1. The result of `sete` on the current byte compared with zero
   (`0x006FB4C2..0x006FB4E2`).
2. The result of `sete` on the second stack argument compared with zero
   (`0x006FB4E7..0x006FB4FE`). `0x006DBE50` put the previous byte there.

It then wraps the name `0x00FD45B8` through `0x00447260` and calls `0x00CC7A90`
with the control, the name and the vector, using the first stack argument as
`ECX` (`0x006FB503..0x006FB532`). The routine returns with `ret 0x8`.

So the hook receives the control, whether the actor is accessible now and
whether it was accessible before. The two values always differ, because the
only dispatcher skips the slot for an unchanged byte.

INFERRED. The cells are booleans. `0x00748BF0` takes a pointer to one byte and
tags the cell with entry 2 of the type table returned by `0x00CCA210`
(`0x00748C21..0x00748C44`). The tag value was not joined to the Lua boolean
type. The reading rests on the 0 or 1 source bytes and on the getter below,
which uses the sibling routine for an `_is` predicate.

Script side, from the index only: `lua/registry.json` lists
`_onChangeAccessibleInServer` among the methods of `chara/charabaseclass`, and
`lua/napi_index.json` records one site for the name in that script. The method
body was not read for this page.

## Getter

STATIC. The string `_isAccessibleInServer` is at `0x00FD7C64`. The
registration routine `0x0074BB10` (one caller, `0x00757675`) loads the callback
address `0x006FA3A0` at `0x0074BB47` and the name at `0x0074BBF9`. The callback
address occurs nowhere else in the image.

`0x006FA3A0` takes the control in `ECX` and one stack argument. It computes
`sete` on `[ECX+0x5D]` compared with zero (`0x006FA3A1..0x006FA3AC`) and passes
a pointer to that byte to `0x00748870` on the object at `[argument+0x1C]`
(`0x006FA3B0..0x006FA3BD`). It reads neither `+0x5C` nor the name structure and
performs no cast.

Contract: one result, true when the shadow byte is zero, false otherwise. A
control that was never told anything answers true, including a control whose
`+0x5C` is still zero. `lua/napi_index.json` binds the name to `CharaBaseClass`
in `chara/charabaseclass_u` and records three call sites, two in
`judge/depictionjudge` and one in `commanddebugger/commanddebuggerdev`. The
[map-marker page](map-marker-lanes.md) records one of the `depictionjudge`
branches.

## Trigger

STATIC. Three instructions enter the normalizing thunk `0x005752B0`:

| Site | Route |
|---|---|
| `0x004D8B14` | The `0x017B` case of `0x004D8860`. It pushes the byte at game-message `+0x10` (`0x004D8B0F`) for the element whose `+0x80` holder is nonnull ([shadow flag state](../net/shadow-flag-state.md)) |
| `0x004DCA1B` | The `0x0007` sweep ([flag effect](../net/low-opcode-pair-staging.md#flag-effect)) |
| `0x004D881A` | The tail of `0x004D8810`, which forwards its one stack argument for an element with a nonnull `+0x80` holder. No direct call to `0x004D8810` and no pointer cell in the data sections was found |

`0x005752B0` compares the low byte of its stack argument with zero
(`0x005752B0`), overwrites the argument dword with `EDX` after a `setne dl`
(`0x005752BF..0x005752C2`) and jumps through offset `0x164` of the installed
actor implementation, slot 89. Only the low byte of the overwritten argument
is defined by the thunk. The receiver constructor reads only that byte
(`0x0089CBF5`).

`LuaActorImpl` slot 89 (cell `0x00FDFC90`) is `0x0075AAA0`. It builds a
`ChangeShadowActorFlagReceiver` on the stack through `0x0089CBC0`, which stores
the byte at receiver `+4` (`0x0089CBFF`), and calls `0x0089CC70` with the
implementation `+4` as context and the dword at implementation `+8` as the
control (`0x0075AADC..0x0075AAE8`).

Two consequences follow for the stored byte:

- Control `+0x5D` only ever holds 0 or 1 on these routes. The store in
  `0x006DBE50` itself copies any byte. The statement on the
  [shadow flag state](../net/shadow-flag-state.md) page that the native
  contract does not restrict the field to boolean values holds for that
  store, not for the value that reaches it through the thunk.
- A repeat of the same flag stores the byte again and fires nothing.

The two non-constructor literal stores take their value from a slot-89
argument: `0x006DBE5D` through the receiver, whose constructor `0x0089CBC0`
has two direct callers (`0x0075AACF` and `0x0076D58B`, both slot-89 bodies),
and `0x006E0184` through the pending-record byte that the clear arm below
writes. Dispatch sites of slot 89 other than `0x005752B0` were not enumerated,
so a local caller of that slot is not excluded.

## Unbound actors

STATIC. `NullActorImpl` slot 89 is `0x0076D540`. Its byte `+0x50` selects one
of two arms (`0x0076D564`):

- Set: it allocates an 8-byte receiver, constructs it through `0x0089CBC0` and
  appends it to the queue at `+0x20` through `0x007945A0`
  (`0x0076D56A..0x0076D5C6`).
- Clear: it obtains the pending record through `0x0076A3F0` and stores the
  byte at record `+0xC9` (`0x0076D5E6..0x0076D5EF`). `0x0076A3F0` returns the
  record at implementation `+0x48` and allocates a `0xCC`-byte one through the
  constructor `0x00767730` when none exists (`0x0076A416..0x0076A46E`). That
  constructor stores zero at `+0xC9` (`0x0076783D`).

STATIC. `0x006E0150` takes the control in `ECX` and two stack arguments. It
copies the byte at `[second argument+0xC9]` to control `+0x5D`
(`0x006E0179..0x006E0184`) and then calls control slot 30, offset `0x78`,
with its first argument and that second argument (`0x006E019C..0x006E01AB`).
It does not load or call slot 31. Its single direct caller is `0x0078189C` in
`0x00781850`, slot 1 of the
vtable `0x00FE029C`, which the RTTI catalog names `s_ActorInitializer`. That
routine passes its own `+4` as the first argument and the object it holds at
`+8` as the second, and uses its first stack argument as the control
(`0x00781871..0x0078189C`).

INFERRED. The object passed by the initializer is the pending record of the
clear arm. Both sides use offset `0xC9`, `CharaBase` slot 30 (`0x006EECD0`)
reads other fields of the same argument that the
[receiver dispatch page](../net/actorimpl-receiver-dispatch.md#native-extra-stat-dispatch-and-mutable-holder)
records as pending-record fields, and that page records the move of the record
from NullActorImpl `+0x48` into initialization. The pointer assignment from
`+0x48` into the initializer `+8` was not read here.

INFERRED order for a flag that arrives before the control is bound:

- On the clear arm the value waits in the record and is copied into the
  control during initialization. The hook does not fire, even when the copy
  changes the byte from 0 to 1.
- On the set arm the receiver waits in the `+0x20` queue. The
  [replay at bind](../net/actor-work-apply-gate.md#replay-at-bind) calls slot 1
  of each queued receiver with the context holder and the control, which is
  `0x0089CC70`. The hook then fires when the value differs from the byte the
  control holds at that moment.

What sets NullActorImpl byte `+0x50` was not traced here.

## Store census

The scan lists every instruction of the linear listing whose destination is a
byte operand `[reg+disp]` with a base of `EAX`, `EBX`, `ECX`, `EDX`, `ESI`,
`EDI` or `EBP`, the displacement `0x5D`, `0x5C` or `0x59`, and a writing
mnemonic (`mov`, `or`, `and`, `xor`, `add`, `sub`, `inc`, `dec`, `setcc`,
shifts and rotates). It finds 24 sites for `+0x5D`, 133 for `+0x5C` and 61 for
`+0x59` in `.text`. One `adc` to `+0x59` at `0x00E53CEF` is outside that
mnemonic list and was not typed. The limits of the method are listed under
[Open](#open).

### Control `+0x5D`

| Site | Routine | Object and value | Tier |
|---|---|---|---|
| `0x006DBBBC` | `ActorBase` constructor `0x006DBB70` | Stores 0. The routine installs vtable `0x00FD4FE4` at `0x006DBBA8`. The `CharaBase` constructor calls it at `0x006ECDA9` | STATIC |
| `0x006DBE5D` | `0x006DBE50` | The new shadow byte, see [The slot](#the-slot) | STATIC |
| `0x006E0184` | `0x006E0150` | Pending-record byte `+0xC9`, see [Unbound actors](#unbound-actors) | STATIC |

The other sites are not control stores or were not typed:

- `0x007922B7` is in `0x00792250`, which installs the `ResourceEvent` and
  `ResourceReadEvent` vtables `0x00F670A8` and `0x00FE1130` on the same
  register. STATIC.
- `0x005481DC` is slot 1 of `RapturePadDevice` (`0x00FA2B28`), and `0x00548134`
  is in the routine that installs that vtable. STATIC.
- `0x0045B2F9`, `0x0054821D`, `0x00548322`, `0x007B2089`, `0x007BF2B6`,
  `0x0084A8DE`, `0x0084A8F7` and the eleven sites from `0x00AC42BE` to
  `0x00E4947B` lie outside the control code and have no caller inside it
  (their direct callers are at `0x0045B330`, `0x004D65B3`, `0x0065F351`,
  `0x006638AF`, `0x00660C7E` and `0x0084AD70` for the low group). Their object
  types were not established.

### Control `+0x5C`

| Site | Routine | Object and value | Tier |
|---|---|---|---|
| `0x006DBBB8` | `ActorBase` constructor `0x006DBB70` | Stores 0 | STATIC |
| `0x00767028` | `0x00766F00` | Stores 1, see the [ready-byte writer](kick-gate-writer.md) | STATIC |

No other literal byte store to `+0x5C` lies in `0x006B0000..0x00790000`. The
byte has no literal clear after the constructor, so a control keeps a set
`+0x5C` until it is destroyed, as far as the scan reaches.

INFERRED. A server cannot write `+0x5C` with a field. The one setter is the
waiting-container pass, whose conditions are the container state and the
record byte `+0x7D` that the ready-byte page records.

Typed sites on other classes, all STATIC by the vtable the routine installs on
the same register:

| Sites | Class |
|---|---|
| `0x00559E84..0x0055AC5C` (34 sites) | Slots of `DrawingToolContext` (`0x00FA28E4`) |
| `0x0056D30C` | `ShellCommandModule` (`0x00FA5EC4`) |
| `0x007922B4` | `ResourceReadEvent` (`0x00FE1130`) |
| `0x008920C6`, `0x008927B6`, `0x00892D46` | Event conditions `CommandBlock` (`0x01056CC4`), `NoticeBlock` (`0x01056E0C`), `TalkBlock` (`0x01056F44`) |
| `0x0089D590` | `SetDisplayNameReceiver` (`0x01057388`) |
| `0x008F49C6` | An object that installs vtable `0x01112814` (`LargeFile` in the catalog) and then `0x01066EE4` |

The remaining sites were not typed: `0x0045B2F5`, `0x004E4AB4`, `0x004E502C`,
the groups at `0x00546ACC..0x00546DF4`, `0x00548131..0x00548224`,
`0x00549C9D..0x00549FF1` and `0x0054D37B..0x0054F22C`, then `0x007B2086`,
`0x007B441F`, `0x0084A8DA`, `0x008F4A58`, `0x008F4AE6`, `0x008F4C09`,
`0x009016A2..0x00901938` and the 35 sites from `0x00A42C99` to `0x00D80AE2`.
None of them is in the control code band.

### Name structure byte

The object at `CharaBase +0x60` is the name structure of the
[display-name page](../resource/display-name-id-zero.md#the-name-structure),
which records its byte `+0x59` as set while the stored string is usable: set
for id `0xFFFFFFFF`, cleared by `0x006FAFF0` for any other id and set again by
`0x006FB280` when the lookup result arrives. That answers the open item of the
[member rows page](../net/content-group-member-rows.md#what-one-row-becomes)
about what sets the byte.

Sites that write the byte of a structure a `CharaBase` owns, all STATIC:

| Site | Routine | Value |
|---|---|---|
| `0x006BF45F` | Default constructor `0x006BF420` | 1 |
| `0x006BF54E` | Copy constructor `0x006BF500` | Source byte `+0x59` |
| `0x006BF951` | Assignment at `0x006BF930` | Source byte `+0x59` |
| `0x006FB0CC` | `0x006FAFF0`, id `0xFFFFFFFF` arm | 1 (the `sete` of the stored id against `-1`) |
| `0x006FB226` | `0x006FAFF0`, other ids | 0 by the same `sete` |
| `0x006FB2D8` | `0x006FB280` | 1 |

One creation path is not on the display-name page. `CharaBase` slot 30
(`0x006EECD0`, also `NpcBase` slot 30, and reached from `PlayerBase` slot 30 at
`0x006F029C`) allocates `0x5C` bytes, copy-constructs the structure from its
argument `+0x54` through `0x006BF500` and stores the pointer at control `+0x60`
through `0x007195D0` (`0x006EED22..0x006EED54`). The pending-record constructor
`0x00767730` builds a default structure at record `+0x54` (`0x007677C7..0x007677CD`).
So a control initialized from a pending record starts with the name the record
held, including its byte `+0x59`.

`0x006FAFF0` has two direct callers, `0x0089D649` in slot 1 of
`SetDisplayNameReceiver` (`0x0089D610`, after a cast from `ActorBase` to
`CharaBase`) and `0x007083B0` in the routine at `0x00708200`. `0x006FB280` has
one, `0x00759027` in `0x00758F30`.

Other `+0x59` stores in the control band copy a name structure into another
record and do not touch the `CharaBase` one: `0x006C3D61`, `0x006D7C83` and
`0x006D7D6F` (the last reads its source bytes from `+0x60` and `+0x61` of a
record that holds the id at `+0x08` and the string at `+0x0C`). The eight sites
`0x0089D463..0x0089DED3` are in the receiver constructor band and were not
typed. The 23 sites `0x00546AF4..0x0055A401` are `or` and `and` bit
operations. The seven from `0x00559F99` on are in slots of
`DrawingToolContext` (`0x00FA28E4`) and the sixteen below were not typed.
`0x00925A87` and `0x00925A8B` decode from a run of dword cells of the form
`0x009259xx`, table data that the linear listing reads as instructions. The
eighteen sites from `0x00AC42A4` to `0x00E494EE` and `0x0045B2DE` were not
typed.

## Readers of the two control bytes together

STATIC. These routines test `+0x5C` nonzero and `+0x5D` zero on one object
and take a reject branch otherwise. That the object is a control is INFERRED
from the offsets and, for `0x0075B050`, from the lookup `0x00CC7A50`:

| Site | Routine |
|---|---|
| `0x007048DC..0x007048E6` | `MyPlayer` slot 43, `0x00704860` |
| `0x007049E9..0x007049EF` | `MyPlayer` slot 44, `0x00704990` |
| `0x00704BC5..0x00704BCF`, `0x00704CE5..0x00704CEF` | `_canExecuteTalk` and `_canExecuteEmote`, see [SetEventStatus](../net/set-event-status.md#_canexecutetalk-and-_canexecuteemote) |
| `0x0070A228..0x0070A230` | `MyPlayer` slot 42, `0x0070A010`. The test is skipped when `0x00CC7190` or `0x00CC70B0` answers true for the key |
| `0x0075B0E7..0x0075B0EF` | `0x0075B050`, a control lookup by key through `0x00CC7A50` that returns null unless one of the same two predicates answers true or the control has `+0x5C` set and `+0x5D` clear. Its callers are `0x00793502`, `0x007939F2` and `0x00793D62` |

INFERRED. An actor with the shadow byte set is therefore not a valid target
for these paths even though its control is initialized. What each routine
does with an accepted control is outside this page.

## What a server sends

INFERRED from the sections above.

- To leave an actor accessible, nothing is needed. The constructor value of
  `+0x5D` is 0 and the pending-record default is 0.
- To make an actor inaccessible, send Map `0x017B` to that actor with a nonzero
  byte at application offset 0. On a bound control this stores 1 and calls
  `_onChangeAccessibleInServer(self, false, true)`.
- To make it accessible again, send `0x017B` with a zero byte. This stores 0
  and calls the hook with `(self, true, false)`.
- The `0x0007` sweep delivers the same call for every listed element, as the
  [low-opcode page](../net/low-opcode-pair-staging.md#flag-effect) records.
- Control `+0x5C` cannot be set by a packet field. It follows script
  initialization through the [waiting container](kick-gate-writer.md).
- Name byte `+0x59` follows `0x013D` as the
  [display-name page](../resource/display-name-id-zero.md) records.

Leads where the client differs from a naive reading:

- The method name suggests a flag that a server raises to grant access. The
  stored byte is the inverse. A server that sends 1 expecting to enable an
  actor disables talk and emote admission for it and the paths in the reader
  table.
- The catalog label for `0x017B` relates the packet to zoning. The receiver
  class name and these consumers show a per-actor state with script-visible
  effects that persists until a zero byte arrives.
- A flag sent before the control is bound can be applied silently, with no
  hook, on the pending-record arm.

## Open

- The body of `CharaBaseClass._onChangeAccessibleInServer` and what it changes
  on screen. No client run exercised the hook.
- The join of the cell tag written by `0x00748BF0` and `0x00748870` to the Lua
  boolean type.
- What sets NullActorImpl byte `+0x50`, which selects the queue arm, and the
  pointer assignment that hands the pending record to the `s_ActorInitializer`
  object.
- Any caller of `0x004D8810`. No direct call and no pointer cell in the data
  sections was found.
- Dispatch sites of implementation slot 89 (offset `0x164`) other than
  `0x005752B0`. The listing holds many `+0x164` loads and they were not
  typed, so the 0 or 1 bound holds for the three traced routes only.
- The object types at the three `+0x7C` data loads in the scanned bands, and
  any slot-31 dispatch outside those bands.
- The object types of the store sites listed as not typed. They lie outside
  the control code, which does not prove that none of them can be handed a
  control pointer.
- Stores the scan cannot see: a computed address, a `[base+index]` operand, a
  wider store that overlaps the byte, a block copy over the control, and code
  that the linear listing decodes out of alignment. Dword stores to `+0x5C`
  exist in the control band (for example `0x006DD73C`, `0x006E2D11`,
  `0x00713B3C`) and their object types were not checked.
- What the routine at `0x00708200` is, the second caller of `0x006FAFF0`.
- What `MyPlayer` slots 42 to 44 and the callers of `0x0075B050` do with an
  admitted control.

## Reproduction

```text
llvm-objdump -d --x86-asm-syntax=intel --section=.text ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006DBB70 --stop-address=0x006DBBD0 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006DBE50 --stop-address=0x006DBE77 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006E0150 --stop-address=0x006E01C7 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006FA3A0 --stop-address=0x006FA3C6 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006FB430 --stop-address=0x006FB576 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0074BB10 --stop-address=0x0074BC13 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x005752B0 --stop-address=0x005752C8 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0075AAA0 --stop-address=0x0075AB11 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0076D540 --stop-address=0x0076D608 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00781850 --stop-address=0x007818B0 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0089CC70 --stop-address=0x0089CC86 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006EECD0 --stop-address=0x006EED60 ffxivgame.exe
```

The census pattern over the first listing is a destination operand
`byte ptr [e?? + 0x5d]`, `+ 0x5c` or `+ 0x59` on a writing mnemonic. The vtable
cells are the dwords at `0x00FD5D28`, `0x00FD64F8`, `0x00FD5E80` and
`0x00FD78D8`.

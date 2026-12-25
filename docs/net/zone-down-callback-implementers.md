# 1.23b Zone Down callback implementers

Retail 1.23b `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
15996808 bytes, PE32, image base `0x00400000`). All addresses are VAs.

The observations come from static analysis with the Ghidra 12.1.4 decompiler
and disassembly listing, checked against a Capstone x86-32 decode of the
executable bytes and against whole-file scans for 4-byte pointer values and
`E8`/`E9` rel32 targets. The results are static. Nothing here was checked in a
running client.

## What this page covers

[Opcode handling bounds](opcode-handling-bounds.md) lists twelve Zone Down
opcodes that have a dedicated callback slot and no consumer found:
`0x00D2`, `0x012C`, `0x0147`, `0x0171`, `0x0172`, `0x0173`, `0x0174`,
`0x018C`, `0x01C2`, `0x01F4`, `0x01F5` and `0x01F6`. It also leaves the
switch inside `0x0089F5B0` as an open item.

This page answers three questions.

- Does any class other than `ZoneProtoDownDummyCallback` implement
  `Application::Network::ZoneProtoChannel::ZoneProtoDownCallbackInterface`?
- Where does each of the twelve opcodes end up on every receive path found?
- What is `0x0089F5B0`, and is it a second network dispatcher?

## Static evidence

### RTTI hierarchy

| Class | Type descriptor | Base class descriptor | Complete object locator | Vtable |
|---|---|---|---|---|
| `Application::Network::ZoneClient::ZoneProtoDownDummyCallback` | `0x0131B190` | `0x011A1F7C` | `0x011A1F48` | `0x01128B4C` |
| `Application::Network::ZoneProtoChannel::ZoneProtoDownCallbackInterface` | `0x0131B1D8` | `0x011A1F98` | `0x011A300C` | `0x0112979C` |
| `Component::Network::IpcChannel::RecvCallbackInterface<ZoneProtoUp,ZoneProtoDown>` | `0x0131B230` | `0x011A1FD0` | not read | `0x0112978C` |

A whole-file scan for each type descriptor address as a 4-byte value, at any
alignment, finds two references each.

- `0x0131B190` appears at `0x011A1F54` (inside the locator `0x011A1F48`) and
  at `0x011A1F7C` (its base class descriptor).
- `0x0131B1D8` appears at `0x011A1F98` (its base class descriptor) and at
  `0x011A3018` (inside the locator `0x011A300C`).

The base class descriptors sit in these base arrays and no others.

| Descriptor | Cells that hold it |
|---|---|
| Dummy `0x011A1F7C` | `0x011A1F6C`, the first cell of the Dummy array (3 bases) |
| Interface `0x011A1F98` | `0x011A1F70` in the Dummy array and `0x011A1FC4`, the first cell of the Interface array (2 bases) |
| Root `0x011A1FD0` | `0x011A1F74` (Dummy), `0x011A1FC8` (Interface) and `0x011A1FFC` (its own) |

The hierarchy therefore has three classes and one concrete leaf. No other
class that emits RTTI names either descriptor as a base.

### Vtables

The Dummy locator `0x011A1F48` is referenced once, at `0x01128B48`, so the
Dummy has one vtable at `0x01128B4C`. The Interface locator `0x011A300C` is
referenced once, at `0x01129798`, so the Interface has one vtable at
`0x0112979C`. Each table has 199 code slots, numbered 0 through 198.

| Slot | Dummy `0x01128B4C` | Interface `0x0112979C` |
|---|---|---|
| 0 | `0x00DAE6D0` | `0x00DC1B70` |
| 1 | `0x00DBFD10` | `0x00DBFD10` |
| 2..198 | 197 distinct stubs, `0x00DB84F0..0x00DB9130` | The same 197 pointers |

Every one of the 197 stubs is the three bytes `C2 0C 00` (`ret 0Ch`).

The root vtable `0x0112978C` has two slots: `0x00DC1B70` and `0x009D364D`.
It is referenced at `0x00DBFCF2` and `0x00DC1B7A` only. `0x009D364D` begins
`push dword [0x01364654]`, `call 0x009DF187`, `test eax, eax`.

### Dispatcher cases for the twelve opcodes

The dispatcher `0x00DBFD10` takes the record holder as its second stack
argument. It loads the record pointer through `[holder+8]` and `[+24h]`
(`0x00DBFD14`, `0x00DBFD17`), reads the opcode with
`movzx esi, word [eax+2]` at `0x00DBFD1B`, subtracts 1, compares with `0x1F5`
(`0x00DBFD22`), and selects a case through the byte table `0x00DC1274` and the
dword table `0x00DC0F5C`.

Each of the twelve opcodes has its own case. Every case loads the vtable from
`[ecx]`, pushes the record pointer plus `0x10` as the payload, and calls the
slot at the listed offset.

| Opcode | Case | Vtable offset (slot) | Target in both vtables | Cells holding the target |
|---|---|---|---|---|
| `0x00D2` | `0x00DBFF34` | `+0x68` (26) | `0x00DB8670` | `0x01128BB4`, `0x01129804` |
| `0x012C` | `0x00DC0102` | `+0xB8` (46) | `0x00DB87B0` | `0x01128C04`, `0x01129854` |
| `0x0147` | `0x00DC02FA` | `+0x10C` (67) | `0x00DB8900` | `0x01128C58`, `0x011298A8` |
| `0x0171` | `0x00DC06EA` | `+0x1B4` (109) | `0x00DB8BA0` | `0x01128D00`, `0x01129950` |
| `0x0172` | `0x00DC0702` | `+0x1B8` (110) | `0x00DB8BB0` | `0x01128D04`, `0x01129954` |
| `0x0173` | `0x00DC071A` | `+0x1BC` (111) | `0x00DB8BC0` | `0x01128D08`, `0x01129958` |
| `0x0174` | `0x00DC0732` | `+0x1C0` (112) | `0x00DB8BD0` | `0x01128D0C`, `0x0112995C` |
| `0x018C` | `0x00DC095A` | `+0x21C` (135) | `0x00DB8D40` | `0x01128D68`, `0x011299B8` |
| `0x01C2` | `0x00DC0C12` | `+0x290` (164) | `0x00DB8F10` | `0x01128DDC`, `0x01129A2C` |
| `0x01F4` | `0x00DC0F12` | `+0x310` (196) | `0x00DB9110` | `0x01128E5C`, `0x01129AAC` |
| `0x01F5` | `0x00DC0F2A` | `+0x314` (197) | `0x00DB9120` | `0x01128E60`, `0x01129AB0` |
| `0x01F6` | `0x00DC0F42` | `+0x318` (198) | `0x00DB9130` | `0x01128E64`, `0x01129AB4` |

For each of the twelve targets, the whole-file scan finds the two listed cells
and no other 4-byte reference. A scan of every `E8` and `E9` rel32 in `.text`
finds no call or jump into `0x00DB84F0..0x00DB9130`.

### The callback object

`0x00DAE520` builds the callback as a 4-byte stack temporary.

| Instruction | Observation |
|---|---|
| `0x00DAE554` | `lea ecx, [esp+1Ch]` addresses the temporary. |
| `0x00DAE558` | Calls `0x00DBFD00`, which stores `0x0112979C` at `[ecx]` and returns. |
| `0x00DAE55D` | `mov dword [esp+1Ch], 0x01128B4C` overwrites the same cell. |
| `0x00DAE568` | `lea ecx, [esp+24h]` addresses the same cell after two pushes. |
| `0x00DAE574` | Calls `0x00DBFD10` with stack arguments `(0, holder)`. |
| `0x00DAE587` | `cmp word [esi+2], 2`. On a match `0x00DAE58E` stores 3 at `[edi+8Ch]`. |
| `0x00DAE5A4` | Calls `0x00DBFCF0`, which stores the root vtable `0x0112978C` at `[ecx]`. |

At the dispatcher call the vtable value in the cell is `0x01128B4C`. The
function reads no heap field or member to choose a callback. The compare at
`0x00DAE587` is the only opcode test in the function.

Reference counts from the whole-file pointer scan and the `.text` rel32 scan:

| Target | References |
|---|---|
| Vtable `0x01128B4C` | One, the immediate at `0x00DAE561` in instruction `0x00DAE55D` |
| Vtable `0x0112979C` | One, the immediate at `0x00DBFD04` in `0x00DBFD00` |
| `0x00DBFD00` | One rel32 caller, `0x00DAE558`. No absolute reference. |
| `0x00DBFD10` | One rel32 caller, `0x00DAE574`. Two absolute references, the slot 1 cells `0x01128B50` and `0x011297A0`. |
| `0x00DAE520` | A call at `0x004E2168` in the pump `0x004E20A0`, and a tail jump at `0x004E0177` in the wrapper `0x004E0170`. |
| Wrapper `0x004E0170` | No rel32 and no absolute reference. |

The call sequence inside `0x00DAE520` is also recorded in
[Network dispatch paths](network-dispatch-paths.md).

### The application path

The pump `0x004E20A0` calls `0x004DC690` once, at `0x004E221D`. That is the
only rel32 reference to `0x004DC690`. The pump's own control switch reads the
opcode at `0x004E2233`, subtracts 1, compares with `0x10`, and uses the byte
table `0x004E2654` and the dword table `0x004E2644`. The byte table gives a
non-default arm to four opcodes only: `0x0001` (`0x004E2251`), `0x0002`
(`0x004E22BF`), and `0x000E` and `0x0011` (`0x004E2311`). Out of range values
and the other table entries go to `0x004E237D`.

In `0x004DC690`, two gates precede the switch. Each tests
`cmp word [esi+2], 4` (`0x004DC6DF`, `0x004DC6FB`) and sends every other
opcode to the common exit `0x004DD3A9` when its condition holds. The gate
conditions are described in
[Opcode handling bounds](opcode-handling-bounds.md). The pre-switch
`0x004CE190` is called at `0x004DC715`. It adds `-0x1C3` to the opcode and
compares with `0x1E` (`0x004CE198`, `0x004CE19E`), so only `0x01C3..0x01E1`
reach its table. All twelve opcodes take the `ja` to `0x004CE388`.

The main switch reads the opcode at `0x004DC71A`.

| Opcodes | Route in `0x004DC690` | Result |
|---|---|---|
| `0x00D2` | Low byte table `0x004DD414` and dword table `0x004DD3D0` | `0x004DD3A9` |
| `0x012C` | Below `0x012E`, then fails the `0xE3` bound after `sub eax, 2` (`ja` at `0x004DC73C`) | `0x004DD3A9` |
| `0x0147`, `0x0171..0x0174`, `0x018C` | `sub eax, 143h`, bound `0x65`, high byte table `0x004DD5B4` and dword table `0x004DD4F8` | `0x004DD3A9` |
| `0x01C2`, `0x01F4..0x01F6` | Fail the `0x65` bound (`ja` at `0x004DCFEB`) | `0x004DD3A9` |

The range tables for this switch are in
[Receive dispatcher ranges](receive-dispatch-ranges.md).

### Element receivers

Three receivers reached through element vtables were read for the eight
opcodes that fall inside their ranges.

| Receiver | Switch | Result for `0x00D2`, `0x012C`, `0x0147`, `0x0171..0x0174`, `0x018C` |
|---|---|---|
| `0x004D8860` | Byte table `0x004D8C24`, dword table `0x004D8BC0`, index opcode minus `0xCC` | All eight select `0x004D8BBB`, the default. |
| `0x0058CCA0` | First stage at `0x0058CCEE`, tables `0x0058D6B0`/`0x0058D6A4` and `0x0058D8C4`/`0x0058D8BC` | All eight select the exit `0x0058D67D`. The second stage at `0x0058CD21` is not reached. |
| `0x0059CED0` | `add eax, -5`, bound `0xD4`, byte table `0x0059CFF4`, dword table `0x0059CFE0` | `0x00D2` selects `0x0059CFD4`. The other seven are out of range and reach `0x0059CFD4`. That block calls `0x004D8860`. |

`0x0058CCA0` is referenced by one cell (`0x00FA7C74`) and `0x0059CED0` by one
cell (`0x00FAADAC`). `0x004D8860` is referenced by 25 absolute cells. The
second stage of `0x0058CCA0` has a default at `0x0058D675` that pushes the
record and calls `0x004D8860`.

### Opcode compare scan

Two instruction forms were enumerated across `.text`.

- `movzx r32, word [reg+2]` has 182 sites, 155 without a SIB byte and 27 with
  one. Among the sites that feed a switch or compare chain on a zone record,
  only the dispatcher site `0x00DBFD1B` gives any of the twelve opcodes a
  non-default target.
- `cmp word [reg+2], imm16` has 60 sites. Nine carry one of the twelve values.

| Site | Value | Location |
|---|---|---|
| `0x004E2BDE` | `0x01F5` | Lobby pump `0x004E2850` |
| `0x00DA445E`, `0x00DA447E`, `0x00DA449E` | `0x01F4`, `0x01F5`, `0x01F6` | Lobby accessors |
| `0x00DC163E` | `0x012C` | Accessor family described below |
| `0x00DC177E` | `0x01C2` | Accessor family described below |
| `0x00DC1B3E`, `0x00DC1B5E` | `0x01F4`, `0x01F5` | Accessor family described below |
| `0x00E4092E` | `0x012C` | Unreferenced accessor beside the chat dispatcher `0x00E40630` |

The lobby code also tests `cmp eax, 0x1F5` at `0x00DA9ED7`. No compare of
either form carries `0x00D2`, `0x0147`, `0x0171`, `0x0172`, `0x0173`,
`0x0174` or `0x018C`.

### The typed accessor family

The 56 functions at `0x00DC1470..0x00DC1B50`, at stride `0x20`, share one
body shape. Each loads `[ecx+0Ch]`, then `[+24h]`, compares the word at `+2`
with one opcode value, and returns the pointer plus `0x10` on a match. In
address order the opcode values are `1..7`, `0xC9`, `0xCA`, `0xCC..0xD0`,
`0x12C..0x135`, `0x1C2..0x1DF`, `0x1F4` and `0x1F5`. There is no member for
`0x00D2`, `0x0147`, `0x0171..0x0174`, `0x018C` or `0x01F6`.

None of the 56 has an absolute reference. The only rel32 reference into the
block is the call at `0x00DAE288` to `0x00DC1490`, the opcode 2 member, in
`0x00DAE1E0`.

At that call the object is a packet builder for the client-to-server
direction.

- `0x00DAE25D..0x00DAE267` push `0`, `28h` and `2` and call `0x00DC1CF0`.
- `0x00DC1CF0` stores three vtables. By RTTI they are
  `PacketDataBuilder<ZoneProtoUp>` (`0x01129AD4`),
  `PacketBufferTmpl<ZoneProtoUp>` (`0x01129ACC`, at `+4`) and finally
  `ZoneProtoChannel::ClientPacketBuilder` (`0x01129AE8`).
- `0x00DAE288` calls `0x00DC1490` on that object.
- The returned pointer is written through: `0x00DAE298` stores `0x3C6B` at
  `[esi]` and `0x00DAE29E` stores a zero byte at `[esi+4]`.
- The object is then handed to `0x00DB06A0` and logged with the string at
  `0x01128A84`, which reads `Send Packet : `.
- `0x00DAE2D3` stores 2 at `[ebp+8Ch]`.

### 0x0089F5B0

`0x0089F5B0` stores the vtable `0x00FDF980` at `0x0089F5E3` and then
`0x010574E0` at `0x0089F5FD`. By RTTI these are
`Application::Lua::Script::Client::Command::CommandInterface` and
`Application::Lua::Script::Client::Command::Network::SendLogReceiver`. The
function is the `SendLogReceiver` constructor.

Its switch is at these instructions.

| Instruction | Observation |
|---|---|
| `0x0089F652` | `mov esi, [esp+1E8h]` loads the record pointer. |
| `0x0089F659` | `movzx edx, word [esi+2]` |
| `0x0089F65D` | `add edx, -157h` |
| `0x0089F663` | `cmp edx, 13h`, with `ja 0x0089FAC9` at `0x0089F666` |
| `0x0089F66C` | `jmp [edx*4+0x0089FAF4]` |

The jump table is at `0x0089FAF4` and has 20 distinct targets starting at
`0x0089F673`. `0x0089F66C` is the address of the jump instruction, not of the
table. The switch covers opcodes `0x0157..0x016A`.

The links between the application switch and this constructor are these.

| Link | Observation |
|---|---|
| `0x004DC690` | Opcodes `0x0157..0x016A` select `0x004DCFFF` through the high tables. That block calls the lookup `0x004D9910` and then `call [vtbl+24h]` on the result (`0x004DD016..0x004DD01A`). |
| `0x004D8860` | Opcodes `0x0157..0x016A` select case `0x004D8A6E`, which calls `0x00575E30` at `0x004D8A87`. |
| `0x00575E30` | Loads slot `+0xFC` of its target object (`0x00575E3B`) and calls it with the record (`0x00575E49`). Its only rel32 caller is `0x004D8A87`. |
| Slot 63 (`+0xFC`) | `LuaActorImpl` vtable `0x00FDFB2C` holds `0x00759FD0` in cell `0x00FDFC28`. `NullActorImpl` vtable `0x00FE02AC` holds `0x00762460` in cell `0x00FE03A8`. |
| `0x0089F5B0` callers | `0x0075A00F` in `0x00759FD0` and `0x007624AC` in `0x00762460`. No other rel32 caller and no absolute reference. |

The per-arm payload handling is described in
[SendLog sink chain](../script/sendlog-sink-chain.md).

## Interpretation

These statements are inferences from the observations above.

- **One implementer.** `ZoneProtoDownDummyCallback` is the only class that
  implements `ZoneProtoDownCallbackInterface`. This is exhaustive for classes
  that emit RTTI.
- **One vtable at the dispatcher.** The only static writers of the two
  vtables are in `0x00DAE520` and the constructor it calls. The dispatcher
  `0x00DBFD10` therefore only runs with vtable `0x01128B4C`, on a stack
  temporary. Nothing is selected at run time.
- **Pure root slot.** `0x009D364D` is the CRT pure-call handler, so slot 1 is
  pure in `RecvCallbackInterface` and first defined in the Interface.
- **Stub ownership.** The Interface defines the 197 empty handler bodies and
  the Dummy inherits them, adding only its slot 0 function. The Interface's
  own vtable already holds the stubs and the concrete dispatcher. The Dummy
  table differs in slot 0 only. The stubs are distinct functions with
  identical bytes, so identical bodies are not folded in this block. The
  Dummy has no out-of-line constructor. The source form of the bodies is not
  observable.
- **Twelve inert opcodes.** `0x00D2`, `0x012C`, `0x0147`, `0x0171`, `0x0172`,
  `0x0173`, `0x0174`, `0x018C`, `0x01C2`, `0x01F4`, `0x01F5` and `0x01F6` are
  inert on Zone Down in this client. Each reaches a `ret 0Ch` stub in the
  dispatcher, the common exit in `0x004DC690`, the reject path in
  `0x004CE190`, and the default in each element receiver read. No payload
  byte of such a record is read on any path found.
- **Lobby namespace.** The compares for `0x01F4`, `0x01F5` and `0x01F6` at
  `0x004E2BDE`, `0x00DA445E..0x00DA449E` and `0x00DA9ED7` belong to lobby
  code. That is a different opcode namespace and says nothing about Zone
  Down.
- **Accessor direction.** The one live accessor, `0x00DC1490`, is a view of
  a Zone Up packet under construction. The 55 uncalled siblings share its
  body shape and are read the same way. The accessors for `0x012C`, `0x01C2`,
  `0x01F4` and `0x01F5` therefore do not indicate a Zone Down consumer.
- **Role of 0x0089F5B0.** Records `0x0157..0x016A` are Zone Down records
  that the application switch delivers to the target element. `0x0089F5B0`
  is a third-level payload demux for the SendLog family, after `0x004DC690`
  and `0x004D8860`. It is not a second network dispatcher. The hop at
  `0x004DD01A` is a virtual call resolved by the run-time element class, so
  the chain is assembled from tables and single static callers and not from a
  traced object.

## Consequences for a server or client implementation

- A server gains no client-side effect by sending any of the twelve opcodes
  on the zone channel. No client state can depend on their payload, order or
  count on the paths found.
- A server must not use one of the twelve as a required terminator, commit or
  acknowledgement trigger for client behavior. `0x00D2` and `0x0147` are the
  two with a common role in list-style sequences. Their arrival changes
  nothing in this client.
- The payload layouts of `0x00D2` and `0x0147` cannot be recovered from this
  client by static reading, because no instruction reads them. A layout for
  either needs capture evidence.
- A client reimplementation can accept and discard the twelve opcodes. It
  does not need a callback registration mechanism for Zone Down. A single
  fixed opcode-to-slot dispatch with empty handlers reproduces the observed
  structure, and the working consumers hang off the `0x004DC690` path.
- The Zone Down acceptance range is set by `0x004DC690`, `0x004CE190` and the
  pump control switch, not by the dispatcher's slot range.
- A server that sends `0x0157..0x016A` should treat them as records addressed
  to a target actor. They are consumed only when the lookup `0x004D9910`
  resolves the target.

## Unknowns and limits

- All results are static. No client run, capture or hook backs them.
- The implementer enumeration covers classes with RTTI and static writers of
  the two vtable addresses. It does not cover a vtable pointer computed at
  run time.
- The opcode scans cover the `movzx r32, word [reg+2]` and
  `cmp word [reg+2], imm16` forms. A consumer that tests the opcode in
  another instruction form, or after copying it elsewhere, would not appear.
  The inert verdict is a static lower bound in that respect.
- A receive path that bypasses the pump `0x004E20A0` is not excluded. The
  wrapper `0x004E0170` has no static reference, and how it is reached, if at
  all, is unknown.
- Of the `movzx` sites, the switch-feeding ones were traced for the twelve
  opcodes. The remaining sites were classified by shape and not traced one by
  one.
- The class names of the element vtables that hold `0x0058CCA0` and
  `0x0059CED0` were not confirmed here. The second-stage table indices of
  `0x0058CCA0` were not derived.
- The meaning, payload layout and intended use of the twelve opcodes are
  unknown. Whether the retail server sent `0x012C`, `0x0171..0x0174`,
  `0x018C`, `0x01C2` or `0x01F4..0x01F6` on the zone channel is a capture
  question.
- The purpose of the Dummy's slot 0 function `0x00DAE6D0` and of
  `0x00DC1B70` was not read. Their position suggests destructors.
- The generic handling that the pump applies to every zone record before and
  after `0x00DAE520` was not traced for these opcodes beyond the control
  switch.

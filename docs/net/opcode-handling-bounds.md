# Client opcode handling bounds

This page records which opcodes the retail 1.23b client accepts on each
network channel and direction, and where each one is handled. The executable is
`ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`). All addresses are VAs in that image.

Evidence tiers are `STATIC-DISASM` (bytes read from the PE and disassembled)
and `INFERRED` (instruction shape only). Nothing here comes from a capture or a
running client. The machine-readable twin is
[`net_opcode_bounds.json`](../../config/net_opcode_bounds.json), checked by
`tools/test_net_opcode_bounds.py`. Tools were zword `search_constants`,
`instructions_at`, `xrefs`, `callers` and `function_at`, the Ghidra CLI
`disasm` command, and Python capstone reads of the PE tables.

## Coverage limit

The zword index leaves 7992065 executable bytes in 16020 ranges unreached, and
a whole-binary sweep did not change that. A raw scan of every `E8` and `E9`
rel32 and every abs32 covers all executable bytes but cannot see computed,
vtable or register transfers, `jcc rel32` tail jumps or unaligned pointers.
Every statement below of the form "no consumer", "no caller", "no sender" or a
count of sites or opcodes is therefore a lower bound from static references.

## Architecture

1. The client has three connections, each with a Down direction (server to
   client) and an Up direction (client to server): Lobby, Zone (the map
   server) and Chat. The wire catalogs file chat under the world service.
2. Transport framing is a different namespace from the game opcode. The lobby
   reader at `0x00DA2330` reads a transport subpacket type at `[+0xA]`. The game
   opcode is the u16 at record header offset `+2`. The RUDP and Blowfish layers
   below this were not traced for this page. The socket kinds are on
   [Socket kind selection](socket-kind-selection.md) and the lobby cipher
   ranges on [Lobby crypt engine](lobby-crypt-engine.md).
3. Down opcodes reach their consumers through direct switches, not through the
   `DownCallback` classes. The consumers are:
   - Zone: the switch at `0x004DC690`, preceded by the pre-switch at
     `0x004CE190`, plus the control opcodes in the pump at `0x004E20A0`.
   - Chat: the router at `0x004D8D10` plus the chat pump at `0x00DB4460`.
   - Lobby: the per-operation `onRecv` handlers reached through the Reply
     Handler map (`0x00DA6690` leading to `0x00DA87C0`).
4. Each `DownCallback` dispatcher (zone `0x00DBFD10`, lobby `0x00DA4160`, chat
   `0x00E40630`) drives only `DummyCallback` vtables whose slots all consist of
   `C2 0C 00` (`RET 0Ch`). They fix slot bounds and opcode-to-slot assignment.
   They carry no behavior. A dispatcher opcode range is therefore not an
   acceptance range for the client as a whole.
5. Zone Up sends do not all pass through one function. The sink at `0x00DAE010`
   has six direct call sites (`0x4E01B2`, `0x4E026E`, `0x4E02EC`, `0x4E048B`,
   `0x4E230A`, `0x4E235E`). Other routes are `0x4E0240` (34 raw callers), the
   thunk `0x4DD660` (callers `0x4E24E7` and `0x4E3348`), `0x4D6CF0` (2 callers),
   `0x4D6D10` (12), `0x4D6D30` (15) and `0x4C7150` (3). The helpers `0x4B6340`,
   `0x4D6D50`, `0x4E0190`, `0x75BD40` and `0x75BD60` have no static reference.
   The handshake send at `0xDAE267` goes through constructor `0xDC1CF0`, not
   the sink. The opcode is an immediate at every site found.
6. Lobby Up builds through the builder vtable `0x01127754` family via
   constructor `0x00DA2BE0`. The builders at `0x4E2850` sit in the zone code
   region but are lobby Up. Chat Up uses constructor `0x00E40A60` and sender
   `0x00DB3E30`.

## Bounds per channel and direction

| Channel and direction | Accepted by the dispatcher | Dedicated slots | Consumers found | Unknown opcode |
|---|---|---:|---|---|
| Zone Down, dispatcher `0x00DBFD10` | `0x0001..0x01F6` through byte table `0x00DC1274`, dword table `0x00DC0F5C`, vtable `0x01128B4C` | 197 | 185 slots have a consumer, 12 are slot only | Return with no action |
| Zone Down, switch `0x004DC690` | `0x0002..0x00E5`, `0x012E..0x013D`, `0x0143..0x01A8` | n/a | 153 live opcodes here, 31 more in `0x004CE190` (`0x01C3..0x01E1`), `0x0001` in the pump | Silent drop at `0x004DD3A9` |
| Zone Up | at least 50 opcodes at 64 sites found | n/a | n/a | Gate in the sink, see below |
| Lobby Down, dispatcher `0x00DA4160` | `0x0001..0x0017` through byte table `0x00DA42CC` and dword table `0x00DA42A0`, plus compares for `0x01F4` and `0x01F5` | 12 | 10 have a consumer, 2 are slot only | Dispatcher silent, Reply Handler miss logs "Get Unkown Packet" and offers the record to the registered operations |
| Lobby Up | at least 8 opcodes at 10 sites | n/a | n/a | n/a |
| Chat Down, dispatcher `0x00E40630` | `0x0001..0x0190` through compares and a byte table at `0x00E40734` | 8 | 5 have a consumer, 3 are slot only | Silent |
| Chat Up | at least 4 opcodes at 5 sites | n/a | n/a | n/a |

### Zone Down

The dispatcher at `0x00DBFD10` loads the u16 at `[eax+2]`, subtracts 1,
compares with `0x1F5`, and jumps through the byte table and dword table. Out of
range values go to `0x00DC0F56`, which is `POP ESI` then `RET 8`. Its 197
non-default cases map one opcode each to vtable slots 2 through 198. All 197
stubs are `C2 0C 00`. The cases and the stub address for each slot are in the
JSON.

The 305 opcodes in the catchall (`0x0012..0x00C9`, `0x00D1`, `0x00E6..0x012B`,
`0x012D`, `0x013E..0x0142`, `0x0178`, `0x01A9..0x01C1`, `0x01E2..0x01F3`) have
no live consumer found. Together with the 197 dedicated opcodes they partition
`0x0001..0x01F6`.

The slot-only opcodes, which have a dedicated stub and no consumer found, are
`0x00D2`, `0x012C`, `0x0147`, `0x0171`, `0x0172`, `0x0173`, `0x0174`,
`0x018C`, `0x01C2`, `0x01F4`, `0x01F5` and `0x01F6`.
[Zone Down callback implementers](zone-down-callback-implementers.md) follows
each of the twelve through the dispatcher, `0x004DC690` and `0x004CE190`, and
the eight that fall inside their ranges through the element receivers
`0x004D8860`, `0x0058CCA0` and `0x0059CED0`. Each takes a default or exit on
every path read, and the page reads the twelve as inert on Zone Down
(INFERRED). The same page finds one implementer of the callback
interface, `ZoneProtoDownDummyCallback`. That result is exhaustive over
classes that emit RTTI and over static writers of the vtables `0x01128B4C` and
`0x0112979C`, which have one reference each.

The switch at `0x004DC690` is documented in
[Receive dispatcher ranges](receive-dispatch-ranges.md). It starts with a gate:
if the byte at `[edi+0x54B]` is set, or `0x00575740` returns nonzero, only
opcode `4` continues and every other opcode jumps to `0x004DD3A9`. The call to
`0x004CE190` follows the gate and runs before the main switch. The shared
receiver path at `0x004DCFFF` serves 91 opcodes: 25 from the low table (`0x000F`,
`0x00CC..0x00D0`, `0x00D3..0x00E5`), 50 from the high table (`0x0144`,
`0x0145`, `0x0157..0x016C`, `0x016F`, `0x0170`, `0x0175`, `0x0177`, `0x0179`,
`0x017B`, `0x018E`, `0x0192`, `0x0194`, `0x0195`, `0x0197`, `0x0199..0x01A2`,
`0x01A4..0x01A8`) and 16 from the middle range `0x012E..0x013D`. It calls the
actor lookup `0x004D9910` and then virtual slot `+0x24` on the result. A lookup
miss branches to `0x004DD3A9` and drops the packet silently. The silent drop
was verified at dispatcher and router exits only. Behavior inside handlers for a
malformed payload was not examined.

Opcode `0x0001` is not a case in `0x004DC690`. The pump at `0x004E20A0` handles
it and the role is INFERRED to be a keepalive reply. Opcodes `0x0002`, `0x000E`
and `0x0011` get both treatments. The pump calls `0x004DC690` at `0x004E221D`
before its own control switch, so these opcodes reach both. See
[Packet dispatch router](packet-dispatch-router.md).

### Zone Up

The sink at `0x00DAE010` gates on the state word at `[mgr+0x8C]`. A state of 0
or below drops the send, states 1 and 2 pass only opcode 2 (INFERRED from a
`cmp dword [esi],2`), state 3 passes all, and 4 or above drops. The 50 opcodes
are `0x01` through `0x04`, `0x06`, `0x07`, `0xCA`, `0xCC..0xD0`,
`0x12D..0x135` and `0x1C3..0x1DF`. The exact list is in the JSON. The opcode
values at the thunk callers `0x4D6D10`, `0x4D6D30` and `0x4D6CF0` were checked
as a site set only. The branch table of the gate, the writers of the state
word and the reject exit are on [Zone up send gate](zone-up-send-gate.md).

### Lobby

The dispatcher compares the opcode with `0x1F4`. Above it, a second compare
accepts only `0x1F5`. Equal to `0x1F4` goes to vtable slot 12. Otherwise it
subtracts 1, bounds the index at `0x16` and uses the byte table. The table maps
`0x0001` and `0x0002` to slots 2 and 3, `0x000C..0x0010` to slots 4 through 8
and `0x0015..0x0017` to slots 9 through 11. Everything else takes the default
case. `0x01F5` goes to slot 13.

Consumers are `LobbyLoginOperation::onRecv` at `0x00DA9EC0` for `0x000C` and
`0x01F5`, `ServiceLoginOperation::onRecv` at `0x00DAA9F0` for `0x000D`,
`0x0015`, `0x0016` and `0x0017`, `GameLoginOperation::onRecv` at `0x00DAA950`
for `0x000F`, and `CharaMakeOperation::onRecv` at `0x00DAAC30` for `0x000E`,
`0x0010` and `0x0017`. Opcode `0x0002` has no consumer in the dispatcher or
among the reply map keys found. Its consumer is `0x00DAD7B0`, the operation
vtable `+8` body, which the reply handler reaches on a map miss through
`0x00DAD8F0` (call at `0x00DA6C65`). It matches the dword at payload `+0`
against `[op+0xC]`. Opcodes `0x0001` and `0x01F4` have no payload reader. On
the same map-miss walk the first operation in state 2 runs its `onRecv` default
arm (`0x00DA9EDE`, `0x00DAABF2`, `0x00DAAC54` or `0x00DAA95E`), which writes
state 4, and its map node is erased at `0x00DA6CD0`. The effect does not depend
on the payload. The instruction rows are STATIC and the reading is INFERRED on
[Lobby and chat slot-only opcodes](lobby-chat-slot-only-opcodes.md#lobby-reply-handler-on-a-map-miss).
The consumers of `0x01F5`, whose fields are on
[Lobby login 0x01F5 fields](resolved-payload-fields.md#lobby-s2c-0x01f5), are
`0x00DA9EC0` (compare at `0x00DA9ED7`) and the
global handler `0x004E2850`, whose `cmp word [edi+2],0x1F5` is at `0x004E2BDE`.
That handler reads the connection queue at `[esi+0x390]`, and the lobby identity
of that queue is INFERRED from the co-located lobby builders.

Opcode `0x01F6` is Up only. The accessor at `0x00DA4490` is a typed view with
`cmp word [rec+2],0x1F6` at `0x00DA449E`, used by the builder sites `0x004E2A16`
and `0x00DA9D68`, and the Down dispatcher has no `0x1F6` branch. Lobby Up sends
`3`, `4`, `5`, `6`, `0xB`, `0xF`, `0x1F5` (size `0x38`) and `0x1F6` (size
`0x78`). The ctor at `0x00DA2B50` has no static xref.

### Chat

The chat dispatcher compares the opcode with `0xC8`. Equal goes to slot 5. Below
it, two `sub 1` steps send `1` to slot 2 and `2` to slot 3, and a further `sub
0x62` sends `0x64` to slot 4. Above `0xC8` it subtracts `0xC9`, bounds the index
at `0xC7` and uses the byte table at `0x00E40734`. That table maps `0xC9`,
`0xCA`, `0xCB` and `0x190` to slots 6, 7, 8 and 9. Consumers are described in
[Chat clientbound opcodes](chat-clientbound-opcodes.md). Chat Up sends `2`
(size `0x38`, two sites), `0xC8`, `0xC9` and `0x12C`. The thunk `0x004DF070` has
no static xref. Its callee `0x00DB3E30` has four callers (`0x4DF077`,
`0x4DF7B8`, `0x4DF942`, `0x4DFA69`).

The chat connection has 12 typed accessors at `0x00E40800..0x00E40960` with
stride `0x20` for opcodes `1`, `2`, `0x64`, `0x65..0x68`, `0xC8`, `0xC9`,
`0x12C`, `0x12D` and `0x190`. Only opcode `2` has a static caller.

## Verification of cataloged opcodes

The JSON rows were checked against the PE. Counts are of rows in the existing
opcode catalog per channel and direction.

| Channel and direction | Verified | Slot only or role inferred | Contradicted or no slot |
|---|---:|---:|---:|
| Zone Down (197) | 184 | 12 | 1 (`0x01FD`) |
| Zone Up (50) | 50 | 0 | 0 |
| World serverbound (6) | 6 | 0 | 0 |
| Lobby Down (12) | 10 | 2 | 1 attribution contradiction |
| Lobby Up (8) | 8 | 0 | 0 |
| Chat Up (4) | 4 | 0 | 0 |

The lobby contradiction is the `0x0010` attribution, which belongs to
`CharaMakeOperation` and not to `RaptureLobbyCallback`. The `0x0002` "Error"
opcode has a consumer, `0x00DAD7B0`, on the reply map-miss path
([Lobby Down 0x0002](lobby-chat-slot-only-opcodes.md#lobby-down-0x0002)).
Opcode `0x0017` has two consumers.

An independent table walk over the pinned executable agrees with the JSON on
all 197 zone slots and stub addresses, on the 12 lobby and 8 chat cases, on the
`0x004DC690` byte-table entry for `0x00E0`, on the `0x004CE190` range, on the
`0x004D8D10` jump table, on the `0x004E5FF0` compare, on the six sink call
sites and on the switch at `0x0089F66C`.

## Opcodes absent from the catalog

| Opcode | Channel and direction | Evidence | Address | Tier |
|---|---|---|---|---|
| `0x00E0` | Zone Down | Dedicated slot 40 (stub `0x00DB8750`). Entry 12 of byte table `0x004DD414` leads to `0x004DCFFF`. STATIC-DISASM. The receiver behind slot `+0x24` was not resolved here. The case `0x0058D00A` that reads the record on a `CharaElement` is on [Action effect request records](action-effect-requests.md#layout) | `0x004DCFFF` | STATIC-DISASM |
| `0x0064`, `0x0190` | Chat Down | Dispatcher slots with no consumer found. Read as inert on receive (INFERRED) on [Lobby and chat slot-only opcodes](lobby-chat-slot-only-opcodes.md#chat-down-after-the-dispatcher) | `0x00E40630` | STATIC-DISASM |
| `0x00CA`, `0x00CB` | Chat Down | Router jump table entries | `0x004D8D10` | STATIC-DISASM |
| `0x0065..0x0068`, `0x012D` | Chat Up vocabulary | Typed accessors with no slot and no static caller | `0x00E40800` | STATIC-DISASM, no caller found |
| `0x0004` | Zone Up | Sender with `mov ecx,4` into the packet structure, sets `[esi+0x3B0]` to 1 | `0x004E235E` | STATIC-DISASM |
| `0x01D7..0x01DA` | Zone Up | Senders at `0x00519440`, `0x0051AAC0`, `0x004FA750` and `0x00532A40` | as listed | STATIC-DISASM |
| `0x0157..0x016A` | Zone Down, element level | Switch in the `SendLogReceiver` constructor `0x0089F5B0`, see below | `0x0089F66C` | STATIC-DISASM switch, role INFERRED |
| `0x00C9`, `0x012D`, `0x0132..0x0135` | Zone Up builder view (INFERRED) | Members of the 56 typed accessors at `0x00DC1470..0x00DC1B50`, stride `0x20`. The one called member, `0x00DC1490`, is a view of a Zone Up packet under construction, and the uncalled siblings are read the same way. The family is not evidence of a Zone Down consumer ([typed accessor family](zone-down-callback-implementers.md#the-typed-accessor-family)) | `0x00DC1470` | STATIC-DISASM, direction INFERRED |

Zone `0x00CA` and `0x00CB` and Chat `0x00CA` and `0x00CB` are different
namespaces and must not be merged.

### A second consumer switch

The function at `0x0089F5B0` stores the vtable `0x00FDF980` and then
`0x010574E0`. By RTTI these are
`Application::Lua::Script::Client::Command::CommandInterface` and
`Application::Lua::Script::Client::Command::Network::SendLogReceiver`, so the
function is the `SendLogReceiver` constructor. It loads the word at `[esi+2]`,
adds `-0x157`, compares with `0x13`, and jumps at `0x0089F66C` through the
table at `0x0089FAF4`. `0x0089F66C` is the address of the jump instruction, not
of the table. It has 20 distinct targets from `0x0089F673` to `0x0089FAB9`, so
it covers `0x0157..0x016A`, and its default is `0x0089FAC9`. zword does not
index it.

The callers are `0x0075A00F` in `0x00759FD0` and `0x007624AC` in `0x00762460`.
Those two functions are slot 63 (`+0xFC`) of the `LuaActorImpl` vtable
`0x00FDFB2C` and the `NullActorImpl` vtable `0x00FE02AC`. Slot `+0xFC` is called
by `0x00575E30`, whose only rel32 caller is `0x004D8A87` in case `0x004D8A6E` of
the element receiver `0x004D8860`. That case serves `0x0157..0x016A`.

The role is INFERRED on
[Zone Down callback implementers](zone-down-callback-implementers.md#0x0089f5b0).
Records `0x0157..0x016A` are Zone Down records that `0x004DC690` delivers to
the target element through the shared receiver path `0x004DCFFF`. The
constructor is a third-level payload demux for the SendLog family, after
`0x004DC690` and `0x004D8860`. It is not a second network dispatcher. The hop
through virtual slot `+0x24` is resolved by the run-time element class, so the
chain is assembled from tables and single static callers and not from a traced
object. The per-arm payload handling is on
[SendLog sink chain](../script/sendlog-sink-chain.md).

## The 0x01FD finding

Opcode `0x01FD` has no client handling that static analysis could find.

- It has no dedicated slot. The zone dispatcher `0x00DBFD10` stops at `0x01F6`,
  and the real consumers stop at `0x01A8` (`0x004DC690`) and `0x01E1`
  (`0x004CE190`).
- No compare against an opcode value `0x1FD` was found, in cmp, sub or add
  forms. Compares against `0x1F5` and `0x1F6` were found and none for `0x1FD`.
- A whole-image scan found 12 hits for the constant, 8 in code and 4 in
  `.rdata`. None is an opcode.

| Locator | Reading | Tier |
|---|---|---|
| `push 1FDh` at `0x0046E482`, `0x004859FC`, `0x00497EAE` | Source line number arguments | STATIC-DISASM |
| `push 1FDh` at `0x00763850`, `0x00763A16` | Precede pointers to embedded Lua 5.1 bytecode, buffer length role | INFERRED |
| `mov eax,1FDh` at `0x0057AF38`, `0x0070B31B`, `0x0070E00D` | Enum stubs in consecutive ladders `0x1F9..0x1FD` | STATIC-DISASM |
| `.rdata` words at `0x00F73B68`, `0x00F763E8`, `0x00F771EC`, `0x00F77C10` | Tables of unrelated values | INFERRED |

The dispatcher range alone would not support a conclusion, because
`0x00DBFD10` drives only no-op stubs. The finding rests on the real consumers
having no `0x01FD` case, no opcode compare, and every constant hit being
non-opcode. The tier is STATIC and the absence is a lower bound from static
references. The `xivl-opcodes` row `_0x01FD` (opcode 509, service map,
clientbound, `implementationAnchor` `MapServerOpcode::GameMessage`) records a
server implementation. It does not show that the client handles the opcode.

## Unknowns and limits

- The RUDP2, `Sqex::Socket` and Blowfish layers, and the zone and chat envelope
  parsers (`0x00DB7E50`, `0x00DB3880`, `0x00DB6D20`), were not read for the
  opcode offset. Which socket each kind opens is on
  [Socket kind selection](socket-kind-selection.md), and the byte ranges the
  lobby cipher covers are on [Lobby crypt engine](lobby-crypt-engine.md).
- Bodies behind the `0x004DC690` targets and the actor receivers at vtable slot
  `+0x24` are not covered here. Pages that read individual bodies include
  [Session control opcodes](session-control-opcodes.md) for `0x0002`,
  `0x0004`, `0x000E` and `0x0011`,
  and [Action effect request records](action-effect-requests.md) for `0x00DA`,
  `0x00E0` and `0x00E1`. Behind the pre-switch `0x004CE190`,
  [Recruitment requests and replies](recruitment-request-reply-contract.md)
  covers `0x01C3..0x01C8` and
  [Item search request and reply layouts](item-search-exchange.md) covers the
  item search replies. The chat `0xC8..0xCB` application layouts are on
  [Chat clientbound records](chat-clientbound-records.md).
- Behavior for a malformed payload inside any handler is not examined.
- The state-gate reading in the zone Up sink is INFERRED. Its branches are
  STATIC rows on [Zone up send gate](zone-up-send-gate.md#the-sink-0x00dae010).
- The role of `0x00DAD2B0` as a receive-queue pop is inferred from its shape.
  The callees `0x00DB48C0` and `0x004E7750` were not read.
- For `0x0157..0x016A`, Zone Down delivery to `0x004D8860` through
  `0x004DCFFF` and virtual slot `+0x24` is INFERRED on
  [Zone Down callback implementers](zone-down-callback-implementers.md#0x0089f5b0).
  The channel ownership of `0x004D8860` for its other opcodes
  (`0x00CC..0x01A8`), and of `0x0058CCA0` and `0x0059CED0`, is unresolved. The
  slot 9 handler `0x0058CCA0` and the queue chain for `0x00E0` come from
  existing pages and were not re-verified.
- Indirect-call senders, compare-chain u16 dispatchers and non-`FF24` jump
  forms were not enumerated. The raw scan misses `jcc rel32` tail jumps and
  unaligned pointers.
- The chain from `0x004DC690` to the `SendLogReceiver` constructor
  `0x0089F5B0` is assembled from tables and single static callers. No traced
  object backs the virtual hop at slot `+0x24`.
- What later code does with a lobby operation left in state 4 by `0x0001` or
  `0x01F4` was not traced.
- Settling work is a capture scan per channel and runtime hooks on
  `0x004DC690`, `0x004D8D10`, `0x0089F66C` and `0x00DA6690`.

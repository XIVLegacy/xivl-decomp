# Lobby game login reply and the world connections

This page records which fields of lobby `s2c 0x000F` the retail 1.23b client
reads, and how they reach the zone and chat connections.

The input is `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The observations come from the `ghidra` CLI
`decompile`, `disasm` and `x-ref` commands, plus reads of the PE and a
Capstone displacement scan from Python. STATIC means read from instructions or
data. INFERRED means concluded without tracing every step. No client was run
and no packet payload was compared.

Body offsets count from the application data, `packet+0x10`
(`0x00DAA96C`).

## Fields

STATIC. The parser `0x00DA64B0` reads five body fields into the lobby client
object C that operation `+0x08` points to.

| Body | Width read | Stored at | Store locator | Use on the dial path |
| ---: | --- | --- | --- | --- |
| `+0x08` | u32 | C `+0x27C` | `0x00DA659B` | setup string of both connections, as `%u` text |
| `+0x14` | string, up to `0x40` bytes | C `+0x280` | `0x00DA65D2` | none found |
| `+0x56` | u16 | C `+0x278`, with `+0x27A` cleared | `0x00DA657F`, `0x00DA658B` | port |
| `+0x58` | string, up to `0x20` bytes | C `+0x224` | `0x00DA6558` | host |
| `+0x78` | string, up to `0x20` bytes | C `+0x2D4` | `0x00DA6647` | none found |

The three strings pass through `0x00DA8ED0`, which copies at most the stated
count and appends a NUL. A field that fills its width therefore needs no
terminator.

The parser logs body `+0x08` as `onGameLongReply(pRepl->ticketId=`
(`0x00DA64E6..0x00DA64F9`, text at `0x01127BFC`). That is the client's own name
for the value. The host and port names come from their use below.

## Route to the dial routine

STATIC. The parser returns zero, so the handler `0x00DAA950` always continues
to `0x00DA5110`. When the pointer at C `+0x08` and the operation's callback are
both nonzero, that function passes the address C `+0x224` to the callback's slot
`+0x30`, then calls its slot `+0x2C` with 0.

The callback of the game login operation is a `MyGameLoginCallback`, vtable
`0x00F91AB4`:

- `0x004E0890` constructs it through `0x004E39A0` with the NetworkModule N at
  `+0x04`, keeps it at N `+0x248`, and passes it through `0x00DA7190` and
  `0x00DA5D60` to the request.
- `0x00DA5D60` calls `0x00DA5C50` directly, or queues a
  `GameLoginOperationStep`. The step constructor `0x00DA8B30` keeps the callback,
  and slot `+0x58` of its table `0x01128144` is `0x00DA70A0`, which passes it to
  `0x00DA5C50`. That function hands it to the operation constructor
  `0x00DAD770`, which stores it at operation `+0x34`.
- `0x004E0890` also stores its own caller's callback at N `+0x300`.

Slot `+0x30` is `0x004E7460`. It calls the dial routine `0x004E1600` on N with
five arguments read from the block at C `+0x224`
(`0x004E7467..0x004E7480`).

| Argument | Block offset | Body source |
| --- | ---: | ---: |
| host string | `+0x00` | `+0x58` |
| port, zero-extended u16 | `+0x54` | `+0x56` |
| u32 | `+0x58` | `+0x08` |
| string | `+0x5C` | `+0x14` |
| string | `+0xB0` | `+0x78` |

Slot `+0x2C` is `0x004E3A60`. It forwards the 0 to slot `+0x2C` of the object
at N `+0x300`, writes 2 to N `+0x250` when that word is zero, and clears
N `+0x300`. The dial therefore runs before the caller of the game login is
told of the result.

The [login queue](lobby-login-queue.md#admission) covers the caller's side.

## Dialling

STATIC. `0x004E1600` uses the arguments as follows.

| Value | Zone connection | Chat connection |
| --- | --- | --- |
| host | copied into the settings at `0x004E1694..0x004E16A3` | copied at `0x004E1C1A..0x004E1C29` |
| port | settings `+0x54`, `0x004E16AE` | settings `+0x54`, `0x004E1C34` |
| u32 | `%u` text when nonzero, `0x004E17B5..0x004E17E7` | `%u` text when nonzero, `0x004E1D56..0x004E1D88` |

The zone wrapper is stored at N `+0x234` (`0x004E188E`) and the chat wrapper at
N `+0x238` (`0x004E1E2F`). A port of zero builds neither. Some host and port
pairs build no chat connection, listed in
[chat connection lifecycle](chat-connection-lifecycle.md#when-the-connection-is-created).
Socket kind and timers are in
[zone link keepalive](zone-link-keepalive.md#setup-that-serves-the-zone-link).

The fourth and fifth arguments are never read. The function ends in `RET 0x14`
and its only incoming argument reads are the first three (`[ESP+0x2D8]`,
`[ESP+0x2DC]` and `[ESP+0x2E0]` after the prologue).

A displacement scan of `0x004D0000..0x004EA000` and `0x00DA0000..0x00DB0000`
for register operands at `+0x27C`, `+0x280` and `+0x2D4` found, on C, only the
parser's accesses above. The two fields can also be reached from the block base
C `+0x224`. `0x00DA5110` passes that base to slot `+0x30`, and the constructor
`0x00DA7510` passes it to the block constructor `0x00DA83F0`. No consumer of
body `+0x14` or `+0x78` was found. Access through other computed addresses or
from other code ranges is not excluded.

## What the first outbound records carry back

STATIC. The setup string becomes a byte vector at settings `+0x60`, including
its NUL. Each connection manager keeps its settings at manager `+0x84`
(`0x00DB2858` for chat, constructor `0x00DB7C50` for zone). The zone pump
passes the vector at manager `+0xE4` to `0x00DB8430`
(`0x00DB7EBE..0x00DB7ECD`), and the chat pump passes it to `0x00DB3CB0`
(`0x00DB2961..0x00DB2976`). Both reach the setup builder `0x00DB2A90`, which
copies it to subevent `+0x14` of the type 1 setup record.

The text of body `+0x08` is therefore what each connection sends at subevent
`+0x14` of its type 1 setup record, with subevent `+0x10` zero. Record layout and
resend timing are in
[chat setup record](chat-connection-lifecycle.md#setup-record-client-to-server)
and [zone setup resend](zone-link-keepalive.md#setup-resend).

The connection value used by later transport records comes from the setup reply
of the zone or chat server, not from body `+0x08`. The dial routine reads body
`+0x08` only to format the two strings.

## Calls with no lobby value

STATIC. `0x004E2D00` calls `0x004E1600` twice with a zero u32, at `0x004E2F53`
and `0x004E3028`. One host and port come from the object at N `+0x23C`
(`+0x448`, `+0x49C`), the other from N `+0x84` and N `+0x80`. With a zero u32
the setup string is a copy of the string at N `+0x12C`. The NetworkModule
constructor loads that string from configuration entry `(4, 10)` with default
`00000` (`0x004E0F2E..0x004E0F58`).

## Not established

- Whether a retail server's body `+0x08` was an actor id, a character id, a
  session number or a single-use ticket. The client only logs it and formats
  it.
- The meaning of body `+0x14` and `+0x78`.
- Body fields that neither `0x00DA64B0` nor `0x00DAA950` reads.
- Whether any later game message repeats the setup string.
- The contents of the setup form used when a manager holds secure setup data at
  `+0x78` (`0x00DB2BD0`, subevent type 9). Both pumps try it before the type 1
  record.

## Reproduction

```text
ghidra disasm 0x00DA64B0
ghidra decompile 0x00DAA950
ghidra decompile 0x00DA5110
ghidra decompile 0x004E39A0
ghidra decompile 0x004E0890
ghidra disasm 0x004E7460 -n 16
ghidra decompile 0x004E3A60
ghidra decompile 0x00DA5D60
ghidra decompile 0x00DA70A0
ghidra decompile 0x00DB28E0
ghidra disasm 0x004E1600 -n 700
ghidra disasm 0x00DB7E90 -n 30
ghidra decompile 0x00DB2A90
ghidra decompile 0x004E2D00
```

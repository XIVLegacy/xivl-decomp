# Zone link keepalive and failure

This page records which connection setup serves the zone link, the timers
that run on it, what restarts each one, and which server silences end in
`xtx/_text_error` row 30001 or 30002. The row post and the Button handling
are in [zone link loss error rows](zone-link-loss-error.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 through the
`ghidra` CLI and the zword disassembler supplied instructions, references and
RTTI. Decompiler output oriented the reads. No client was run. STATIC means
read from instructions or data. INFERRED means concluded from STATIC reads
without tracing every step. Winsock imports are identified by ordinal as
`connect` 4, `getsockopt` 7, `recv` 16, `select` 18 and `send` 19.

## Objects

| Name here | Object | Reached as |
| --- | --- | --- |
| client | ZoneClient object, connection settings in its first `0x70` bytes | NetworkModule `+0x234` |
| channel manager | `ZoneClient::RaptureChannelManager`, vtable `0x01129094` | client `+0x70` |
| manager | `ZoneProtoChannel::ServiceConsumerConnectionManager` | channel manager `+0x08` |
| channel | its `ConsumerConnection`, vtable `0x0112973C` | manager `+0xF4` |
| socket | `Sqex::Socket::SocketImpl`, vtable `0x0111332C` | behind channel `+0x58` |

## Setup that serves the zone link

STATIC. `0x00DB76F0` installs the vtable of
`ZoneProtoChannel::ServiceConsumerConnectionManager::ConsumerConnection`. Its
callers are the `ZoneProtoChannel` manager constructor `0x00DB7C50` and the
function `0x00DB7980`, which deletes and rebuilds the channel. No static
reference to `0x00DB7980` was found. `0x00DB22E0` is the Chat counterpart, called
from the `ChatProtoChannel` manager constructor `0x00DB2820` and from
`0x00DB2540`. The zone link is served by `0x00DB76F0`.

STATIC. The socket kind is the settings dword `+0x58`. `0x004E1600` builds the
zone settings from the defaults of `0x00DB7A30` (kind 0, `+0x5C` 5000,
`+0x5E` 0), then sets `+0x5E` to `0x14D`. A non-empty string at NetworkModule
`+0xD8` can replace the kind: `TCP` gives 0, `RUDP` 2 and `RUDP2` 3
(`0x00F91760`). Kind 0 builds `SocketImpl` (`0x00D36960`).

INFERRED. The retail zone link is TCP. The source of the override string is
traced in [socket-kind-selection.md](socket-kind-selection.md), and the rest of
this page covers `SocketImpl` only.

## Socket timers

STATIC. On `SocketImpl` the registrar `0x00D363E0` stores callback and value
at `+0x48` and `+0x50`, and `0x00D36440` at `+0x4C` and `+0x54`. The zone
setup passes `0x00DB76A0` with `0x78` and the same callback with `0x708`.

STATIC. `0x00D43980` evaluates both against `_time64` (`0x009D5725`), so the
unit is whole seconds. Either timer acts only while socket `+0x90`, the
callback argument, is non-zero.

| Timer | Value | Start of the interval | Fires when |
| --- | ---: | --- | --- |
| connect | 120 s | `+0x78`, the time of a pending `connect` | `+0x78` is non-zero and `now - +0x78 >= 120` |
| idle | 1800 s | the later of last receive `+0x80` and last send `+0x88` | either stamp is non-zero and `now - later >= 1800` |

STATIC. `+0x78` is written at `0x00D4380E` after `connect`, cleared at once
unless the call would block (`0x00D4381D`), and cleared when the pending
connect is polled (`0x00D438ED`). The connect timer therefore never runs on a
connected socket.

STATIC. `+0x80` is stamped by `recv` returns of zero or more
(`0x00D446B6`, `0x00D44862`) and at connect completion (`0x00D43836`,
`0x00D43906`). `+0x88` is stamped by a send of more than zero bytes
(`0x00D44651`). The stamps follow raw socket calls. No record type or opcode
is inspected.

STATIC. The evaluator runs from `0x00D51400`, which `0x00D514F0` calls only
when its zero-timeout `select` over the socket set reports nothing ready. A
pass with any ready socket evaluates no timer. When a timer fires,
`0x00DB76A0` writes 3 to manager `+0x80`, the evaluator returns 1 and
`0x00D51400` calls socket slot 3 (`0x00D44140`, close). Close invokes
`0x00DB76C0`, which clears channel `+0x80` and writes 4 to manager `+0x80`
unless it holds 3.

## Transport records

The stream carries containers with a 16-byte header: u16 connection type at
`+2`, u16 total size at `+4` and u16 record count at `+6`. Each record starts
with u16 size and u16 type. The zone client parser is `0x00DAF5B0`, dispatched
by `0x00DAFA30`.

| Type | Size | Direction handled here | Client action |
| ---: | ---: | --- | --- |
| 1 | `0x38` | both | sent as the setup request (`0x00DB2A90`). A received one goes to `0x00DAF430` |
| 2 | `0x38` | received | setup reply, binds the connection id (`0x00DB34A0`) |
| 3 | variable | both | game message |
| 7 | `0x18` | both | ping |
| 8 | `0x18` | both | pong |
| 9, 10 | `0x278`, `0x290` | both | secure setup forms, not covered here |

### Setup resend

STATIC. While channel `+0x04` (connection id) is zero, the manager pump
`0x00DB7E50` queues the setup request again when
`now >= manager +0xF8`, then sets that stamp to `now` plus the u16 at manager `+0xE0`
divided by 1000. The value is 5000, so the period is 5 s. No attempt limit or
expiry is in the pump.

### Ping and pong

STATIC. The NetworkModule tick calls the channel manager tick `0x00DAE3B0`,
which calls the manager pump `0x00DB7E50` (manager vtable `0x01129768` slot 1).
The pump runs `0x00DB3300`, and so `0x00DB3020`, for each registered channel.
While the u16 outbound buffer length at channel `+0x14` is zero, `0x00DB3020`
takes one of these steps:

- if the flag at channel `+0x38` is set, it clears it and queues a pong
  (`0x00DB8090`)
- otherwise, if `now - channel +0x30 > (channel +0x34 >> 1)`, it queues a ping
  (`0x00DA1D70`). `+0x34` is `0x708` (`0x00DB81A0`), so the bound is 900 s
- either case stores `now` at `+0x30`

STATIC. A received type 7 record only sets channel `+0x38`
(`InterlockedExchange` in `0x00DAFA30`). Its payload is not read. A received
type 8 record has no case and is ignored. Game messages do not write `+0x30`
on this path. `+0x30` starts at zero, so the first eligible pass after
registration queues a ping.

STATIC. Ping and pong records built by the client, offsets from the record
start:

| Offset | Width | Value |
| ---: | --- | --- |
| `+0x00` | u16 | `0x18` |
| `+0x02` | u16 | 7 ping, 8 pong |
| `+0x04` | u32, u32 | 0, 0 |
| `+0x0C` | u32 | not initialized by the builder |
| `+0x10` | u32 | connection id |
| `+0x14` | u32 | low 32 bits of `_time64` |

The ping builder writes byte 1 at container `+0` when it opens an empty
container. The pong builder does not.

INFERRED. No missing pong can end the link. The `0x708` of the channel is a
ping interval source, not a death timer.

## Game message ping, serverbound `0x0001`

STATIC. The NetworkModule tick builds opcode `0x0001` when the low dword of
`_time64` differs from the stamp at NetworkModule `+0x340`
(`0x004E2466..0x004E247A`), then restamps it through `0x004D0760`. That is at
most one per wall-clock second. A tick entered with byte `+0x3B0` equal to 1
returns before this block (`0x004E2122..0x004E2139`), and a tick that posts an
error row jumps past it (`0x004E245F`). A missing channel manager, a state
`+0x8C` below 4, or byte `+0x3B0` set during the receive loop all lead to it
(`0x004E238F..0x004E23B8`). The forwarder `0x00DAE010` drops it unless the state is 3 (states 1 and 2
admit opcode 2 only). The application layout is in
[Map serverbound 0x0001](periodic-map-0001.md). Sending does not depend on any
received reply.

## Clientbound `0x0001` pong tail

STATIC. Case 1 of the tick reads two u32 words of the application.

| Application offset | Width | Use |
| ---: | --- | --- |
| `+0x00` | u32 | echoed millisecond time P. `+0x3AC` becomes `now - P`, or `now - P - 1` when `P >= now` |
| `+0x04` | u32, unsigned | when `>= 0x14D` (333), its low 16 bits go to `0x00DADF50` (`0x004E2287..0x004E22B5`) |

STATIC. `0x00DADF50` stores that u16 at manager `+0xE2`, which is settings
`+0x5E`. The client object holds `0x14D` there at construction.

STATIC. The channel send gate `0x00DB73C0` reads it as a minimum spacing in
milliseconds (`timeGetTime`). A send is allowed when the value is zero, when
flag channel `+0x109C` is set, or when `now - channel +0x10A8` is at least the
value, which also sets the flag. A successful send with the flag set stamps
`+0x10A8` and clears it (`0x00DB7DCF..0x00DB7DE3`). The flag starts set. A
partly sent buffer continues without the gate (`0x00DB308C`). The test is made
on the channel buffer in `0x00DB3020`, so it delays pings and pongs. The setup
request flush in `0x00DB8430` does not call it.

STATIC for `0x00CA`. It enters the same buffer through this gate from a
[send queue](../actor/position-report-cadence.md#send-queue-and-flush-gate)
that replaces waiting reports. INFERRED for other game messages of a
registered channel, which are spaced by the same gate.

Out of range: the test is on the full u32 word against the constant, not on
the stored value. A word below 333 leaves the stored value unchanged. A word
of 333 or more replaces it with its low 16 bits, so `0x10000` stores 0, which
disables the gate, and `0x10001` stores 1.

## Send that would block

STATIC. The channel flush `0x00DB7D10` closes the socket when the send result
is zero or less (`0x00DB7DB4..0x00DB7DB7`) and clears channel `+0x80`. The
socket send `0x00D430D0` returns 0 for `WSAEWOULDBLOCK` (`0x2733`), so a send
that would block closes the link.

INFERRED. A server that stops draining the stream loses the client once the
socket send buffer fills. How long that takes was not measured.

## How the two rows arise

STATIC. Two writers reach ZoneClient state (channel manager `+0x8C`):

- the channel manager tick `0x00DAE3B0` maps manager `+0x80` 3 to state 4 and
  4 to state 5, only while the handle at channel manager `+0x88` is zero or
  unresolved
- vtable slot 5 `0x00DB11A0` writes 5 unless the state is 4. It is called when
  a registered channel reports closed and is removed (`0x00DB0B84`,
  `0x00DB0E35`, `0x00DB0FF6`) and when an entry with the same id is replaced
  (`0x00DAF506`, `0x00DB355B`). A channel reports closed (`0x00DB7420`) when
  `+0x80` is zero or its socket state is 7

STATIC. Slot 6 `0x00DB11C0` writes 4. Its only reference found is the vtable
cell `0x011290AC`. No direct caller was found, and no virtual call of it was
identified in the connection manager code.

INFERRED. Row 30002 (state 5) is the result of a closed link, and row 30001
(state 4) of a connect that stays pending.

| Server behaviour | Client timer or event | Row |
| --- | --- | --- |
| refuses or fails the TCP connect | pending connect resolves with a non-zero `SO_ERROR` (`0x00D438E0`), close | 30002 |
| leaves the TCP connect pending for 120 s, the system not failing it first | connect timer | 30001 |
| accepts TCP, never sends the setup reply | setup resent every 5 s, no expiry found | none found |
| sends the setup reply, never sends opcode `0x0002` | state stays below 3, no expiry found | none found |
| stops sending game messages, TCP stays healthy | client keeps sending, idle stamp refreshed | none found |
| never answers `0x0001` | latency word keeps its last value | none found |
| never answers a transport ping | no record of the outstanding ping | none found |
| stops reading until a send would block | flush closes the socket | 30002 |
| closes or resets the connection, or a socket error occurs | close | 30002 |

INFERRED. The 1800 s idle timer needs 30 minutes with no successful send or
receive. The client's own sends prevent that on a working link. If it did fire
before registration, the row would be 30001. On a registered channel both
writers can act and which row results was not established.

## Not established

- A timeout outside the socket, channel and tick code named here, such as a
  loading or login screen timer.
- The Winsock or operating system time limit for a pending connect or for
  unacknowledged data. A connect that the system fails before 120 s gives
  30002.
- Wire behaviour of the `RUDP` and `RUDP2` socket kinds. Which socket each
  kind opens, and an INFERRED reading of whether the kinds are reachable in a
  retail launch, are on [socket-kind-selection.md](socket-kind-selection.md).
- Any retail server cadence for type 7 records or for the pong `+0x04` word.
  No capture was examined for this page.

## Reproduction

```text
ghidra decompile 0x00DB7C50
ghidra decompile 0x00DB2820
ghidra disasm 0x00DB77C8 -n 20
ghidra disasm 0x00D363E0 -n 10
ghidra disasm 0x00D43980 -n 80
ghidra disasm 0x00D437E0 -n 80
ghidra disasm 0x00DB3020 -n 50
ghidra decompile 0x00DA1D70
ghidra decompile 0x00DAFA30
ghidra disasm 0x00DB73C0 -n 30
ghidra decompile 0x00DB7D10
ghidra decompile 0x004E20A0
ghidra decompile 0x004E1600
```

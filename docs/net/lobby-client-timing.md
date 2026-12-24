# Lobby client timeouts and keepalive

This page records the fixed time limits of the retail lobby client and the
interval of its keepalive record. The keepalive records are described in
[lobby clear types](lobby-clear-0007-0008-consumers.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly
and cross references through the `ghidra` CLI, zword instruction search and
mapped PE reads supplied the observations. Every statement is STATIC unless
marked INFERRED or UNKNOWN. No client ran.

C is the lobby client mixin that owns the connection at C `+0x08`.
`0x009D5725` converts the system file time to seconds by dividing by
10000000, so the limits below that use it are in seconds.

## Limits

| Limit | Start | Test | Site |
| --- | --- | --- | --- |
| Operation reply | operation `+0x18`, stamped by the send `0x00DA9230` | more than operation `+0x30`, 70 | `0x00DA87C0` |
| Connect | C `+0x28`, stamped by `0x00DA45B0` and `0x00DA4950` | more than 60 while C `+0x328` holds a callback | `0x00DA6690`, `0x00DA6EE0..0x00DA6EFC` |
| Queued dial | NetworkModule `+0x2D8` | more than 70 while byte `+0x2D0` is set | `0x004E30A0`, `0x004E315A..0x004E3186` |
| Connection age | C `+0x28` | more than 900 at a request | `0x00DA55F6`, `0x00DA5A2E`, `0x00DA5D8F`, `0x00DA60F1` |

The constructor `0x00DA7510` stores 70 at C `+0x330` and at C `+0x334`
(`0x00DA7674..0x00DA767F`). The operation constructor `0x00DAD770` receives
one of them as operation `+0x30`.

| Operation | Source | Site |
| --- | ---: | --- |
| lobby login | C `+0x330` | `0x00DA5559`, `0x00DA5881` |
| service login | C `+0x334` | `0x00DA5989` |
| game login | C `+0x330` | `0x00DA5CEB` |
| character operation | C `+0x334` | `0x00DA6048` |

`0x00DA87C0` tests only an operation whose state at `+0x10` is 2.

## Connect limit

The connect test runs in the tick while C `+0x328` holds a callback. A channel
state of 3, 4 or 5 reports success and clears C `+0x328`. Otherwise, past the
limit, the tick reports the timeout, destroys the connection, clears C `+0x08`
and destroys the pending step list. C `+0x328` is not cleared. Later ticks
skip this part while C `+0x08` is null (`0x00DA68F6..0x00DA68FA`).

## Connection age

Each of the four request entry points calls `0x00DA4F30` when the age passes
900, before it tests the channel state. That call destroys the connection and
clears C `+0x08`. The age is measured from the connect stamp, so traffic does
not extend it. The request then builds its step list, which connects again.
See [the request state machine](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/login-state-boundaries.md).

## What a timeout reports

`0x00DA87C0` and `0x00DA44E0` pass an error record to virtual `+8` of the
callback with `errorCode` 0, `status` 0, the string `TIMEOUT` and `textId`
13001. The connect and queued dial limits use `0x00DA44E0`. For the lobby
callback the record follows the
[13001 row and result](lobby-reply-error-classification.md#dialog-result-destinations).

## Keepalive

The lobby
`.?AVConsumerConnection@ServiceConsumerConnectionManager@LobbyProtoChannel@Network@Application@@`
constructor `0x00DA1060` stores 120 at connection `+0x34` (`0x00DA11A5`). The
send selection `0x00DB3020` builds a type 7 record when its buffer is empty,
no type 8 answer is pending and more than half of `+0x34` has passed since the
stamp at `+0x30` (`0x00DB3063..0x00DB306F`). More than 60 seconds therefore
separate the client's own type 7 from the preceding type 7 or type 8.

## Socket timers

The same constructor registers callback `0x00DA0FC0` with the values `0x78`
and `0x708` through `0x00D363E0` and `0x00D36440`
(`0x00DA1157..0x00DA1171`). These are the registrars of the
[zone socket timers](zone-link-keepalive.md#socket-timers), so on the TCP
socket they are a 120 s limit on a pending connect and a 1800 s limit without
a send or receive. `0x00DA0FC0` is a single `RET`. The evaluator `0x00D43980`
reports expiry whatever the callback does, and the socket closes. The effect is
in [lobby connection loss](lobby-connection-loss.md).

INFERRED. The lobby socket is TCP and arms the callback argument that the
evaluator requires. Where the 60 s [connect limit](#connect-limit) applies, it
expires before the 120 s socket limit.

## Not established

- Whether any caller sends a timed out request again. None was found, and the
  search was not exhaustive.
- Retail timing.

## Reproduction

```text
ghidra disasm 0x00DA7510 -n 140
ghidra disasm 0x00DA87C0 -n 60
ghidra disasm 0x00DA9230 -n 60
ghidra disasm 0x00DA6D56 -n 230
ghidra disasm 0x004E30A0 -n 90
ghidra disasm 0x00DA44E0 -n 45
ghidra disasm 0x00DA4F30 -n 25
ghidra disasm 0x00DA1060 -n 110
ghidra disasm 0x00DB3020 -n 55
ghidra disasm 0x009D5725 -n 20
ghidra x-ref to 0x00da45b0
ghidra x-ref to 0x00da44e0
```

Search `.text` for loads with displacement `0x330` and `0x334`.

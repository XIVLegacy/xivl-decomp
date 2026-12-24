# Reload handshake on the zone link

This page follows the NetworkModule after the second
[clientbound 0x0004](session-control-opcodes.md#second-record-byte-set): what it
sends, what state it stays in and what the client needs from the server to
rebuild.

## Binary and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Instructions were read with `ghidra disasm` on Ghidra 12.1.4
and `llvm-objdump` 21.0.0. Decompiled views were used to find routines.

Tiers: STATIC is read from instructions or data. INFERRED is a role or result
that the bytes do not state. UNKNOWN was not traced.

N is the NetworkModule. W is the receiver of the dispatcher `0x004DC690`.

## State word

STATIC. The module tick `0x004E30A0` switches on the dword at N `+0x250`.

| State | Tick behavior |
| ---: | --- |
| 0 | when a lobby dial is queued, [creates the lobby client and dials](lobby-logout-return.md#dial-arguments) |
| 1 | runs `0x004E2D00`, which works on the object at N `+0x23C`, and writes 3 once byte N `+0x24C` is set |
| 2, 3 | writes 4 |
| 4 | runs the receive loop `0x004E20A0`, sends Map serverbound `0x0002` when its [pointer conditions](session-control-opcodes.md#second-record-byte-set) hold and writes 5 on success |
| 5 | deletes the lobby client at N `+0x240` when one exists and runs the receive loop |

The writers of N `+0x250` found in the NetworkModule code are:

| Site | Value | Condition |
| --- | ---: | --- |
| `0x004DF503` in `0x004DF4F0` | 0 | teardown |
| `0x004DF63C` in `0x004DF550` | 1 | state is 0 |
| `0x004DF6C0` in `0x004DF6B0` | 2 | state is 0 |
| `0x004DFAA3` in `0x004DFAA0` | 0 | none |
| `0x004DFAE5` in `0x004DFAD0` | 4 | none |
| `0x004E116D` in the constructor | 0 | none |
| `0x004E32A0`, `0x004E32EE`, `0x004E3351` in the tick | 3, 4, 5 | the tick rows above |
| `0x004E3A95` in `0x004E3A60` | 2 | state is 0 |

## Leaving state 5

STATIC. The state 5 arm does not write the word and runs no timer on it. The
word changes through a teardown (`0x004DF4F0`), through a dial, which tears down
first, or through another second `0x0004`, which sets 4 again through
`0x004DFAD0`. The receive loop reaches the teardown in two ways. A received
`0x000E` or `0x0011` sets byte N `+0x3B0`, and the next pass calls `0x004DF4F0`
(`0x004E2122..0x004E2134`). A lost zone channel does so at
`0x004E239C..0x004E245A`. No test for a reply to serverbound `0x0002` was found
in the receive loop or in state 5.

STATIC. The receive loop's [link loss rows](zone-link-loss-error.md) depend on
the zone channel state, not on this word. No error row or time limit that is
specific to the reload was found.

INFERRED: state 5 is the ordinary connected state, and the client does not wait
for a particular answer to the second `0x0002`.

## Initial login

STATIC. `0x00DA5110`, which logs
`LobbyClientMixin::onSuccessfulGameLogin`, calls slot `+0x30` and then slot
`+0x2C` of its callback (`0x00DA5146..0x00DA515F`). In the table of
`MyGameLoginCallback` (`0x00F91AB4`), slot `+0x30` is `0x004E7460`, which calls
the game login dial `0x004E1600` and so creates the zone connection at N
`+0x234`. Slot `+0x2C` is `0x004E3A60`, which writes 2 when the word is 0.

INFERRED: the callback that `0x00DA5110` receives on login is that object. The
next ticks then write 4, send `0x0002` and write 5, so login and reload send
`0x0002` from the same state.

STATIC. The 16 name bytes of that record come from the string at N `+0x254`.
The constructor sets it to the empty string (`0x004E101D`). Its other writers,
`0x004DFAA0` and `0x004DFAD0`, are reached only from `0x004D8080`. The one direct
call of `0x004D8080` passes 1, from the second `0x0004` arm. So the login record
carries an empty name, and a record sent after the pair carries the `USERNAME`
environment value or `client`.

## What the rebuild needs

STATIC.

- The [first 0x0004](session-control-opcodes.md#first-record-byte-clear)
  removes the queued elements, releases the script engine, builds a new one and
  resets the current id to `0xC0000000`.
- While byte W `+0x54B` is set, the dispatcher drops every opcode except
  `0x0004` ([gate](rapture-walk-gate-state.md#gate-in-the-step)). The receive
  loop's own switch still acts on `0x0001`, `0x0002`, `0x000E` and `0x0011`.
- [s2c 0x0002](session-control-opcodes.md#clientbound-0x0002) creates the
  element for its source key and makes that key the current id again. The
  current id is how later records identify the
  [self player](../actor/actor-instantiation-and-self-player.md#self-player).

INFERRED: records that rebuild actors have to follow the second `0x0004`,
because the dispatcher discards them before it. A `0x0002` for the player has to
precede the player's own actor records.

## Not established

- The full set and order of records that a retail server sent after the pair,
  including SetMap and actor records.
- Whether a retail server sent anything in direct reply to the second `0x0002`.
- The situations in which a retail server sent the pair.
- Writers of N `+0x250` outside the NetworkModule code.
- Whether the client is usable if no record follows the pair.

## Reproduction

```text
llvm-objdump -d --start-address=0x4DF000 --stop-address=0x4E8000 ffxivgame.exe
llvm-objdump -d --start-address=0x4E30A0 --stop-address=0x4E33E8 ffxivgame.exe
ghidra disasm 0x004D8080 -n 60
ghidra x-ref to 0x004D8080
llvm-objdump -d --start-address=0xDA5110 --stop-address=0xDA5190 ffxivgame.exe
llvm-objdump -d --start-address=0x4E7460 --stop-address=0x4E7488 ffxivgame.exe
```

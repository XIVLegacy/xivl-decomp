# Return to the lobby after logout

This page follows the client from Map clientbound `0x000E` back to character
selection. It records the stored lobby address, the dial arguments, what the
client sends again and which refusals the player can see.

## Binary and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Instructions were read with `ghidra disasm` on Ghidra 12.1.4
and `llvm-objdump` 21.0.0. Decompiled views were used to find routines.

Tiers: STATIC is read from instructions or data. INFERRED is a role or result
that the bytes do not state. UNKNOWN was not traced.

N is the NetworkModule. B is the BootupManager. Command numbers are
BootupManager update commands.

## Entry

STATIC. The `0x000E` arm requests phase `0x0B`, which builds the
`BootupManager` with mode 1
([clientbound 0x000E](session-control-opcodes.md#clientbound-0x000e-and-0x0011)).
In mode 1 the constructor `0x006B3210`:

1. Queues commands `0x15` and 1 through `0x006AE490`
   (`0x006B3AE7..0x006B3AFD`).
2. Calls the dial routine `0x004E1EB0` (`0x006B3B05..0x006B3B34`).
3. Calls `0x006A43A0(0x3A99, 0x3F2)`, error 15001 with detail 1010, when the
   dial returns 0.

Command 1 does not request TitlePhase in mode 1.

## Stored address

STATIC. The NetworkModule constructor `0x004E0DC0` writes both address fields
from the configuration object that is its argument.

| Field | Source | Default | Site |
| --- | --- | --- | --- |
| N `+0x20`, port | integer at section 4, key 2, read by `0x00443E40` | 54994 (`0xD6D2`) | `0x004E0E1A..0x004E0E2A` |
| N `+0x24`, host | string at section 4, key 3, read by `0x00443E70` | `rap-0004` (`0x00F91714`) | `0x004E0E2D..0x004E0E5B` |

The tick passes the string at `+0x24` to the connection as the host and the low
16 bits of `+0x20` as the port. No other writer of either field was found on the
traced paths. An exhaustive writer search was not done.

## Dial arguments

STATIC.

| Argument | Value | Stored at |
| --- | --- | --- |
| First | region, dword `+0x24` of the startup options object, through `0x004B6900` | N `+0x2F0` |
| Second | language code from `0x004BAF70` | N `+0x2F4` |
| Third | B `+0x1BDC`, the `RaptureLobbyCallback` object (table `0x01056A4C`) | N `+0x2F8` |

`0x004D73B0` returns the options object from `+0x4F4` of the object at B
`+0x04`. The region is described in
[region byte](lobby-service-account-list.md#region-byte).

`0x004BAF70` maps the language dword at options `+0x20`:

| Language dword | Result |
| ---: | --- |
| 0 | 0 |
| 1 | 2 when the region is 3, otherwise 1 |
| 2 | 4 |
| 3 | 3 |
| other | 1 |

`0x004E1EB0` returns 0 when the host string is empty or the port is 0 or less.
Otherwise it tears the module down (`0x004E14B0`, then `0x004DF4F0`, which sets
the state N `+0x250` to 0). It returns 0 when a dial is already queued at N
`+0x2D0`. Otherwise it stores the three arguments, sets `+0x2D0`, records the
time at `+0x2D8` and returns 1.

STATIC. The tick `0x004E30A0` in state 0 creates the lobby client at N `+0x240`
when there is none. It builds the connection settings with `0x00DA0A10`,
replaces the default host and port with N `+0x24` and N `+0x20`, calls
`0x00DA4950` with the three stored values and clears `+0x2D0`. `0x00DA4950`
keeps the two numbers as bytes at lobby client `+0xAC` and `+0xAD`. A queued
dial that is older than 70 seconds reports the
[TIMEOUT record](lobby-client-timing.md).

## Connection and session submission

STATIC. When the lobby channel reaches state 3, 4 or 5, the client calls
callback slot `+0x0C`, `0x0088E1B0`, and then clears the stored callback pointer
(`0x00DA6E81..0x00DA6ECE`), so the call happens once. The slot sets byte B
`+0x1BE0`. While byte B `+0x1C25` is clear it queues command `0x19` and then,
through `0x0088E120`, commands `0x1B`, `0x35`, `0x2B`, `0x2C`, `0x2D`, 3, 4, 2,
6 and `0x1D`.

STATIC. Command `0x1B` (`0x006B1274..0x006B1341`) submits lobby serverbound
`0x0005` through `0x004E0690` when byte B `+0x1BE0` is set. The session text is
read from the buffer at `0x0132CE84`, the buffer that holds the
[launch `SESSION_ID`](lobby-launch-argument.md). The submission does not test
the buffer for being empty. A submission that returns 0 raises 15001 with 1002
(`0x006B1309`). The other fields are in
[serverbound 0x0005](lobby-service-account-list.md#serverbound-0x0005).

INFERRED. The return therefore presents the same `SESSION_ID` and the same
version text as the first login, over a new lobby connection that runs the
[secure acknowledgement](lobby-acknowledgement-consumer.md) again. A server must
still accept that session id after the whole world session.

STATIC. Command `0x25` (`0x006B1680`) is a second path that dials and submits
the session. It sets byte B `+0x1C25`, so the connect callback and the account
list consumer do not advance on their own. Its dial and submission refusals are
15001 with 1006 and 1007. TitlePhase queues it, see
[lobby reply errors on logout and title return](logout-and-title-return.md#lobby-reply-errors).

## Where the return lands

STATIC, in order:

1. The server answers `0x0005` with `0x000C`. The
   [account list consumer](lobby-service-account-list.md#account-choice) reads
   the account id remembered from the first login. With a nonzero id it queues
   command `0x16`, command `0x23` with an account and command `0x2F`, without
   showing AccountSelectionPhase.
2. Command `0x23` sends
   [serverbound 0x0003](lobby-service-account-list.md#serverbound-0x0003).
3. The character list consumer, callback slot `+0x1C` at `0x0088EAD0`, queues
   command `0x1E` with `{5, 0}` (`0x0088ED46..0x0088ED62`) and then sets byte B
   `+0x1C26`, which lets command `0x23` finish.

Command `0x1E` passes selector 5 to `0x006AF200`, the
[character selection phase](../input/sqwt-creation-menu-pointer.md#standard-creation-phase-destinations).
So the return skips the title screen and account selection and lands on
character selection.

The remembered id is the qword at `+0x20` of the object `0x004D75D0` returns.
The selector 1 (TitlePhase) arm clears it (`0x006AF34C..0x006AF35B`).

## Refusals on the way

| Condition | What the client raises |
| --- | --- |
| Dial refused | 15001 with 1010 |
| Queued dial over 70 seconds, or the connect limit | `textId` 13001 with `TIMEOUT` ([timing](lobby-client-timing.md)) |
| Session submission returns 0 | 15001 with 1002 |
| Chosen account id missing from the stored list | 15001 with 1005 (`0x006AC670`) |
| Server rejects the session | the [error reply](lobby-reply-error-classification.md) decides the row and the destination |

STATIC. No check of a session lifetime was found on this path.

## Not established

- The `textId` and `errorCode` that a retail server sent for an expired session.
- How long a retail server kept a `SESSION_ID` valid.
- Other writers of N `+0x20` and `+0x24`, and the file that fills the
  configuration section 4.
- What the consumer of lobby client `+0xAC` and `+0xAD` does with the region and
  language code. They are copied into connection objects and the use was not
  traced.
- The purpose of the commands queued by `0x0088E120` other than `0x1B`.
- Retail timing and drawing of the return.

## Reproduction

```text
ghidra disasm 0x004E0DC0 -n 60
ghidra disasm 0x004E1EB0 -n 70
ghidra disasm 0x004BAF70 -n 40
llvm-objdump -d --start-address=0x4E30A0 --stop-address=0x4E3290 ffxivgame.exe
llvm-objdump -d --start-address=0x6B3AE0 --stop-address=0x6B3B50 ffxivgame.exe
llvm-objdump -d --start-address=0x88E120 --stop-address=0x88E1F0 ffxivgame.exe
llvm-objdump -d --start-address=0x6B1274 --stop-address=0x6B1345 ffxivgame.exe
llvm-objdump -d --start-address=0x6B1680 --stop-address=0x6B17D0 ffxivgame.exe
llvm-objdump -d --start-address=0xDA6E70 --stop-address=0xDA6EE0 ffxivgame.exe
llvm-objdump -d --start-address=0x88EAD0 --stop-address=0x88ED75 ffxivgame.exe
```

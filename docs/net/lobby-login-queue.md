# Lobby login queue

An `s2c 0x0002` reply can place a game login in a queue. The client shows the
position, waits, and sends the game login again. This page follows the reply
to the dialog, the repeat, the admission and the Cancel Login button. The
reply record and the other rows of the same handler are in
[lobby reply errors](lobby-reply-error-classification.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly
and cross references through the `ghidra` CLI, zword instruction search and
mapped PE reads supplied the observations. Every statement is STATIC unless
marked INFERRED or UNKNOWN. No client ran.

B is the BootupManager. S is its update receiver at B `+0x34`.

## Queue reply

In `0x0088E5E0` a record with `textId` 13002 and `errorCode` 1007 stores
`status` at B `+0x418C` (`0x0088E71A`) and requests no dialog. As for every
record, the callback first stores `0x1BC` at B `+0x1BAC`, which is the
substate dword S `+0x1B78` of the pending command.

## Command 38

The game login is BootupManager update command 38 (`0x26`). Its arm
`0x006B1819` reads S `+0x1B78`.

| Substate and state | Sites | Effect |
| --- | --- | --- |
| zero | `0x006B1821..0x006B184E` | clears byte S `+0x1BF3`, calls `0x004E0890` with the u16 and u32 of the command data and the dword at S `+0x1BA8`, adds 1 to the substate, then clears S `+0x4158` |
| nonzero, S `+0x4158` nonzero | `0x006B1853..0x006B1869` | calls `0x0088D220` with that value on the object at S `+0x193C`, then ends the command at `0x006B2593` |
| nonzero, S `+0x4158` zero, S `+0x1BF3` nonzero | `0x006B186E..0x006B18A4` | queues phase selector `0x39` through `0x006AE490` |
| nonzero, both zero | `0x006B1874` | leaves the command pending |

S `+0x4158` is B `+0x418C`. A queue reply with `status` zero therefore does
not reach the waiting dialog.

The arm does not test the return value of `0x004E0890`. That routine sends
nothing and returns zero unless the lobby channel state is 3, 4 or 5
(`0x004E08DB..0x004E08E2`, test `0x00DA4660`). In that case the command stays
pending with no status and no admission byte.

## Waiting dialog

The object at B `+0x1970`, constructed by `0x0088D310` from `0x006B33BC`, is
`.?AVWaiting@Bootup@Menu@Main@Application@@`. Its primary table is
`0x010562E8` and the table of its timer base at `+0x1C0` is `0x010562DC`.
`0x0088D420` binds `TextBlock_Text_2` and `Button_Cancel`. INFERRED: the form
is `system/bootup/Waiting.form`, which declares both names. See
`xivl-client-data:docs/boot-select-and-error-rows.md`.

`0x0088D220(status)` performs these steps.

1. Stores `status` at `+0x230` and clears the byte at `+0x22C`.
2. Writes `xtx/_text_ui` row 100127, `Place in Login Queue: {0}`, with the
   value into the bound text block, then shows the form.
3. Stores a countdown at `+0x234`. It is 60 when `status` is below 10 as a
   signed value and 300 otherwise (`0x0088D253..0x0088D27C`).
4. Starts the timer at `+0x1E0` with the value 1000.

The timer handler `0x0088D2A0` subtracts 1 from the countdown. At zero or
below it stops the timer. Unless byte `+0x22C` is set, it then sets that byte
and queues command 38 again through `0x006AE530` with 8 bytes of command data
(`0x0088D2FD`). The data is a u16 and a u32 read by `0x008627F0` and
`0x00862830` from the object at B `+0x3D3C`.

INFERRED. The timer value is milliseconds, so the countdown is in seconds.
Each further queue reply runs `0x0088D220` again and restarts the countdown.

## Before the first queue reply

`Waiting.form` is loaded by slot `+0x24` (`0x0088D0D0`) of the waiting dialog,
which the command 1 initialization arm calls (`0x006B077B..0x006B078A`). Load
completion shows a form only when a Show is pending in its byte `+0x35`
(`0x006A508A..0x006A50A8`). The Show found for this object is in `0x0088D220`,
whose one caller is command 38 with a nonzero queue status (`0x006B1864`).

INFERRED. The form is not shown before the first queue reply with a nonzero
`status`. A Show through a pointer kept elsewhere is not excluded.

## A closed connection

INFERRED. A close raises nothing by itself, and the next repeat ends in error
13001 unless it dials again. See
[lobby connection loss](lobby-connection-loss.md).

## Admission

A normal game login reply admits the client. The `s2c 0x000F` handler
`0x00DAA950` calls the parser `0x00DA64B0`, which has one return and returns
zero. The handler therefore always calls `0x00DA5110`, which calls slots
`+0x30` and `+0x2C` of the operation's callback object. That object is a
`MyGameLoginCallback`, whose slot `+0x2C` forwards to slot `+0x2C` of the
callback passed to `0x004E0890`
([route](lobby-game-login-handoff.md#route-to-the-dial-routine)). Command 38
passes the dword at S `+0x1BA8`. `0x006B3855..0x006B386C` stores there, as B
`+0x1BDC`, the boot callback of vtable `0x01056A4C` that `0x0088E0B0`
constructs. Its slot `+0x2C` is `0x0088E190`, which sets byte B
`+0x1C27`, which is S `+0x1BF3`. The next pass of a repeated command 38 then
takes the phase selector `0x39` row above.

The server side of the queue has no other held state on the client. An error
reply finishes the operation, and the client obtains a new answer only by
sending the game login again.

## Cancel Login

`0x0088D420` binds `0x0088D150` to `Button_Cancel`. The handler runs only
while byte `+0x22C` is clear. It sets the byte, which also stops the timer
from repeating the login, and hides the form. It reads the current phase
selector at B `+0x1C98`.

| Condition | Queued, in order |
| --- | --- |
| selector `0x17` and `0x00443E40(2, 9, 0)` nonzero | command `0x23` with 4 bytes, then `0x2F`, then `0x14` |
| otherwise | command `0x1E` with the selector and 1, then `0x14` |

The first pass of command `0x23` (`0x006B161A`) calls `0x004DFB20`, which
reaches the service login request `0x00DA5A00`. Command `0x1E` (`0x006B145A`)
passes its two dwords to the phase setter `0x006AF200`.

INFERRED. The handler sends no cancel message of its own. On the first path a
server receives a new service login request. On the second path it receives
nothing from the handler, so a queue entry it holds ends only by its own
expiry.

## Not established

- The meaning of the config value `(2, 9)` and of commands `0x2F` and `0x14`.
- The meaning of the u16 and u32 passed to the game login.
- Retail delivery and timing.

## Reproduction

```text
ghidra disasm 0x0088E5E0 -n 180
ghidra disasm 0x006B1819 -n 40
ghidra disasm 0x0088D150 -n 60
ghidra disasm 0x0088D220 -n 90
ghidra disasm 0x0088D420 -n 90
ghidra decompile 0x0088D0D0
ghidra disasm 0x006A508A -n 10
ghidra x-ref to 0x0088d220
ghidra disasm 0x0088E190 -n 4
ghidra disasm 0x00DAA950 -n 45
ghidra disasm 0x00DA64B0 -n 140
ghidra disasm 0x00DA5110 -n 40
ghidra x-ref to 0x0088d420
ghidra x-ref to 0x0088d310
```

Read the command table at `0x006B25EC`, indexed by command minus 1, the two
`Waiting` tables and the callback table at `0x01056A4C`. Search `.text` for
stores with displacement `0x418C`, `0x1BF3` and `0x1C27`.

# Zone tick receive cases 1, 2, 0x0E and 0x11

The ZoneClient receive switch inside `FUN_004E20A0` handles four low Map
clientbound opcodes with effects outside the game-message handlers. This page
records what each case reads, writes and sends, and how the per-record clock
step uses the latency word.

## Input and route

The input was retail 1.23b `ffxivgame.exe`, image base `0x00400000`, size
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
ghidra-cli with Ghidra 12.1.4 produced the decompilation and disassembly of
`FUN_004E20A0` and `FUN_004E38B0`. The owner is the NetworkModule held in
ECX, called owner below. Offsets are from that object.

Per inbound record the loop at `0x004E2152` runs the clock step, then
`MOVZX EAX,word [rec+2]` at `0x004E2233` selects the case. The 17-entry byte
table at `0x004E2654` (opcode minus 1) indexes the jump table at
`0x004E2644`. Record `+0x08` is the
header seconds, `+0x10` the first application dword and `+0x14` the second.

## Per-record clock step

For every record, before the switch, with L the dword at owner `+0x3AC`
and H = L >> 1 (zero when L is zero):

- When owner `+0x338` is zero, `FUN_004E38B0` anchors the clock at owner
  `+0x308`: `+0x0C = seconds + H / 1000`, `+0x10 = H % 1000`, correction
  `+0x00 = 0`, and `+0x338` becomes 1.
- The correction at `+0x308` is stored as
  `(seconds - [+0x30C]) * 1000 - [+0x310] + H` (`0x004E21CA`-`0x004E21E0`).

The anchoring record therefore leaves a correction of zero. The latency word
shifts the anchor and every later correction by half its value.

## Case 1, the pong

`timeGetTime` is read and the record's first application dword P is loaded.
Owner `+0x3AC` is stored as `now - P` when `P < now` and as `now - P - 1`
otherwise, in 32-bit arithmetic. When the second application dword is above
`0x14C` and the connection object's `+0x70` is set, `0x00DADF50` stores its
low 16 bits as the channel send spacing in milliseconds. See
[zone link keepalive and failure](zone-link-keepalive.md#clientbound-0x0001-pong-tail).

The first dword of Map serverbound `0x0001` is the `timeGetTime` word from
[Map serverbound 0x0001 application producer](periodic-map-0001.md), so the
subtraction is a round-trip time in milliseconds when the server echoes it.

## Case 2, the reply

The case builds a record with opcode `6` at `+0` and size `0x18` at `+4`.
Application dword 0 is stored as zero. Application dword 1 is the dword at
owner `+0x230`. The record is sent through `FUN_00DAE010` when the
connection object and its `+0x70` are set. The opcode alone selects the case.
The inbound application is not read. Owner `+0x230` holds the client
[language dword](session-control-opcodes.md#serverbound-0x0006).

## Cases 0x0E and 0x11

Both cases set owner `+0x3B0` to 1, build a record with opcode `4` and size
`0x18`, store application dword 0 as zero, leave dword 1 unwritten, send it
through `FUN_00DAE010` and then call `FUN_00DAE3B0` when the connection
`+0x70` is set. The next pass of the root takes the `+0x3B0 == 1` branch
(`FUN_004E14B0`, `FUN_004DF4F0`) instead of the receive loop. Both bodies are
on [logout and title return](logout-and-title-return.md#module-teardown-0x004e14b0-and-0x004df4f0).

## Limits

`FUN_00DAE3B0` is the channel manager tick. It calls the connection manager
pump `0x00DB7E50`, which is described in
[zone link keepalive and failure](zone-link-keepalive.md#ping-and-pong).
Whether the opcode `4` record leaves the socket during that call remains
unestablished.
No server policy, countdown or retail timing of the teardown follows.

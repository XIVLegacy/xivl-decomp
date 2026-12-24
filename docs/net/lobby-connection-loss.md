# Lobby connection closed while the client is idle

This page records what the lobby client does when the server closes the
connection and no operation is pending. The case followed is the wait of the
[login queue](lobby-login-queue.md), where the queue reply has finished the
game login operation and `Waiting.form` is up.

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly,
decompiler output and cross references through the `ghidra` CLI, mapped PE
reads and `objdump` disassembly supplied the observations. Every statement is
STATIC unless marked INFERRED or UNKNOWN. No client ran.

C is the lobby client that holds the channel manager at C `+0x08`. The channel
manager is `.?AVRaptureChannelManager@LobbyClient@Network@Application@@`,
table `0x0112869C`. Its connection is the lobby
`ServiceConsumerConnectionManager::ConsumerConnection`, table `0x011276E8`.

## The socket closes without a report

The connection constructor `0x00DA1060` registers `0x00DA0FD0` as the close
callback (`0x00DA114B..0x00DA1155`). The callback clears the socket pointer at
connection `+0x80` and returns zero. It writes nothing else.

The `SocketImpl` constructor `0x00D43FF0` stores zero in socket dword `+0x08`.

INFERRED. The lobby socket is the TCP `SocketImpl` of
[zone link keepalive](zone-link-keepalive.md#objects). These paths reach its
close `0x00D44140`, which calls that callback.

| Cause | Site |
| --- | --- |
| `recv` returns zero while socket dword `+0x08` is zero, or returns -1 | `0x00D447E0` |
| the connection flush `0x00DA1480` gets a send result below 1 | `0x00DA1560..0x00DA1569` |
| a connect or idle limit expires | `0x00D43980`, see [timers](lobby-client-timing.md#socket-timers) |

The channel manager state at `+0x8C` does not change. Its writes on this
object are these.

| Value | Sites |
| ---: | --- |
| 1 | constructor, `0x00DAB2DF` |
| 3 | new channel, `0x00DAB1DB`, and the tick `0x00DAB431` while the state is 1 |
| 4 | request builders `0x00DA9A52`, `0x00DA9BE8`, `0x00DA9CC2`, `0x00DA9E22`, and `0x00DA469C`, for which no caller was found |
| 5 | `0x00DA4F80`, called by the lobby login reply handler `0x00DA9EC0` |

Slots 5 and 6 of table `0x0112869C` are both the empty routine `0x00776340`.
The zone channel manager uses its own slots 5 and 6 to record a lost link. The
lobby connection reads `+0x80` in its receive copy `0x00DA0C90` and in its
flush `0x00DA1480`. No third reader was found in `0x00DA0000..0x00DC3000`.

INFERRED. The close raises no dialog and no text row. The channel stays
registered in a state of 3, 4 or 5, so the client still treats the lobby as
connected. `Waiting.form` stays up with the last position.

## The next repeat

The queue countdown still ends and queues the game login again. `0x004E0890`
passes its [state test](lobby-login-queue.md#command-38). The request entry
`0x00DA5D60` then takes one of two routes by the age of the connection,
measured from the connect stamp at C `+0x28`.

| Age | Route |
| --- | --- |
| above 900 s | `0x00DA4F30` destroys the connection and clears C `+0x08`. The request queues the connect, lobby login, service login and game login steps, which dial again |
| 900 s or less | `0x00DA5C50` creates a `GameLoginOperation` on the existing connection |

On the second route the send `0x00DAA740` puts the request in the channel
buffer and reports success. The flush `0x00DA1480` finds `+0x80` clear and
discards the buffer. The operation waits for a reply until its
[70 s limit](lobby-client-timing.md#limits) has passed.

INFERRED. A closed connection is not dialled again by the next repeat unless
the connection is already older than 900 s.

While this request waits, `Button_Cancel` does nothing, as the repeat set byte
`+0x22C` of the waiting dialog.

## What the player sees

The timeout record has `errorCode` 0, `status` 0, the string `TIMEOUT` and
`textId` 13001. The callback of the operation is a `MyGameLoginCallback`, whose
slot `+0x08` (`0x004E3A20`) forwards the record to the lobby callback. By the
[classification](lobby-reply-error-classification.md#callback-classification)
this raises `xtx/_text_error` row 13001. Its English text begins
`The lobby server connection has encountered an error.` See
`xivl-client-data:docs/boot-select-and-error-rows.md`.

Accepting the dialog takes `0x006B2793`. That arm calls `0x006AA250`, which
hides the BootupManager forms including `Waiting.form`
(`0x006AA2FF..0x006AA307`), and selects TitlePhase.

INFERRED. A server close during the queue wait is silent until the next
repeat. More than 70 s after that repeat the player gets error 13001 and then
the title screen, except on the redial route above.

## Not established

- Delivery, timing and the drawn screen on a retail client.
- A close while an operation is pending, other than by the path above.
- The route of a Cancel Login pressed after the close and before the repeat.
- Writers of socket dword `+0x08` after construction, and the socket kind if a configured
  string overrides it.

## Reproduction

```text
ghidra decompile 0x00DA1060
ghidra disasm 0x00DA0FD0 -n 4
ghidra decompile 0x00D43FF0
ghidra decompile 0x00D447E0
ghidra decompile 0x00DA1480
ghidra decompile 0x00DA0C90
ghidra decompile 0x00DA6690
ghidra decompile 0x00DAB360
ghidra decompile 0x00DA5D60
ghidra decompile 0x00DA5C50
ghidra decompile 0x00DAA740
ghidra decompile 0x004E3A20
ghidra disasm 0x006B2793 -n 12
ghidra disasm 0x006AA250 -n 60
ghidra x-ref to 0x00DA4F80
```

Read the tables at `0x0112869C`, `0x011276E8`, `0x01127FEC` and `0x00F91AB4`.
Search `objdump -d` output of `0x00DA0000..0x00DC3000` for displacements
`0x8C` and `0x80`. Writes of `+0x8C` above `0x00DAD000` belong to the zone and
chat channel managers.

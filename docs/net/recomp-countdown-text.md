# Typed countdown request and text on the recomp build

The client text command `/countdown` sends c2s `0x00CF`, and the server answers
with s2c `0x00E5`, which the
[countdown consumer](e5-countdown-consumer.md) stores. That page records a
fallback text of the reference `@1052` when the packet text is empty. This
page records what the recomp build did for three typed commands. The label for
every result is "runtime-confirmed, recomp build". It is not retail-captured
evidence.

## Build identity

| Item | Value |
|---|---|
| Executable recompiled | `ffxivgame.exe`, 15996808 bytes |
| Executable SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Recomp build commit | `77f6df6` in the `ffxiv-123b-macOS` repository |
| Instruments | the build's probe tool for typed input and screenshots, its client net log, the local server's request log |

The local server was modified to let the `0x00E5` text be chosen per run. The
default text was `Go!`. A server-side file overrode it.

## Procedure

The player stood in a quiet interior with the chat window open. Each run typed
one command, then captured six screenshots over about eight seconds.

| Run | Typed command | Server `0x00E5` text |
|---|---|---|
| A | `/countdown 5 hello world` | `Go!` |
| B | `/countdown 5 typed text` | `Fight now` |
| C | `/countdown 5` | empty |

## Observed

- The server logged one countdown request per run. Its subpacket reached the
  server as 80 bytes in all three runs, so the request size did not depend on
  the typed text.
- A second capture dumped the full `0x00CF` payload for three typed commands
  (`/countdown 5 hello world`, `/countdown 3`, `/countdown 7 Pull`). Each payload
  was 48 bytes, which with the 32-byte subpacket header gives the 80 bytes above.
  Byte 0 held the count (5, 3, 7) and bytes 1 to 7 were zero. Bytes 8 to 15 held
  an increasing little-endian millisecond sync time. Bytes 16 to 47, a 32-byte
  span, were zero in all three, so the client did not place the typed words in
  the request.
- The inbound `0x00E5` was 56 bytes in every run. Its first logged bytes
  were `05 00 00 00 00 00 00 00` followed by the 8-byte sync time. The
  first byte matches the count of 5.
- Every run printed `You begin the countdown!` once in the chat log.
- The on-screen number counted from 5 down. Screenshots showed 4 in run A and
  5 and 2 in run B. The last frame showed the text: `Go!` in run A, `Fight
  now` in run B, and `Go!` in run C.

## Interpretation and limits

The text on screen came from the server packet when it was nonempty. When it
was empty, the client showed `Go!` on this install. That agrees with the static
fallback `@1052` at `0x00797C80` if text row 1052 reads `Go!` here. The text
table was not read for this page, so that identity is an inference.

Not tested: text longer than the screenshot could show, a count other than 5,
a second countdown during the first, the client cancel path, and any
nonprintable or multibyte text. The content of the `0x00CF` request in retail is not established,
because only the recomp build sent the request. Where text would sit if a
client did send it is not established either.

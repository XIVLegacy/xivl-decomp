# Chat connection lifecycle and control records

This page records how the retail 1.23b client opens its chat connection, what
it sends to set it up and keep it alive, what it does with the replies, and
where opcodes `0x0002` and `0x012C` come from.

The input is `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The observations come from the Ghidra CLI
`disasm` and `x-ref` commands, zword `decompile`, `instructions_at`,
`find_string` and `search_instructions`, the tracked
[vtable slot catalog](../../config/ffxivgame.vtable_slots.jsonl), and Capstone
decoding, reads and raw byte scans of the PE from Python. The tier is STATIC-DISASM unless a
statement is marked INFERRED. No client was run.

## Two numbering spaces

The chat connection has two separate 16-bit selectors. They reuse small values.

| Selector | Location | Read by | Values with a client effect |
|---|---|---|---|
| Subevent type | Subevent header `+0x02` | `0x00DB35E0`, `0x00DB3880` | `2`, `3`, `7`, `10` |
| Game opcode | Game message header `+0x02`, inside a type `3` subevent | `0x00DB4460`, `0x004D8D10` | `0x0002`, `0x00C8` to `0x00CB` |

The setup, setup reply and keepalive records are subevent types, not game
opcodes. A received type `8` takes no action. Received types `1` and `9` reach
`0x00DAF430`, which asks slot 2 of the channel manager to accept the peer. The
chat slot (`0x00DB4180`) only logs and returns zero, so nothing changes. The game message opcodes `0x0001` and `0x0003` have no effect on this
connection. Opcode `0x0001` reaches a `RET 0Ch` stub in the dummy dispatcher
and `0x0003` reaches its default case. The router at `0x004D8D10` subtracts
`0xC8`, bounds the result at 3 and ignores both.

## When the connection is created

The arguments of `0x004E1600` include a host string, a port and a further
32-bit value used for the setup string below. It
builds the zone connection and then the chat connection from the same host and
port (`0x004E1694..0x004E16AE`, `0x004E1C1A..0x004E1C34`). A port of zero or
less skips both (`0x004E165C`, `0x004E18DF`).

The chat client object (`0x74` bytes, stored at network object `+0x238`) is not
created when the host and port match one of these pairs
(`0x004E18E5..0x004E1BE2`).

| Host | Port |
|---|---:|
| `rap-0004.sqex.org` | 54992 |
| `rap-0005.sqex.org` | 54993 |
| `rap-0004` | 54992 |
| `rap-0005` | 54993 |
| `172.16.90.44` | 54992 |
| `172.16.90.45` | 54993 |
| `172.23.187.51` | 54992 |

The other host or port values create it. The protocol kind is 0 by default and
for the override string `TCP`, 2 for `RUDP` and 3 for `RUDP2`
(`0x004E1C2E..0x004E1D4B`).

`0x004DEFC0` then allocates the `ChatClient::RaptureChannelManager` (`0x94`
bytes) through `0x00DB4520` and stores it at chat client `+0x70`. The
constructor zeroes the three manager fields below.

| Manager offset | Width | Role |
|---:|---:|---|
| `+0x88` | u32 | Connection value assigned by the server |
| `+0x8C` | u32 | State word, described below |
| `+0x90` | u8 | Gate for the automatic `0x0002` send |

`0x00DB4520` also builds a `ChatProtoChannel::ServiceConsumerConnectionManager`
and stores its pointer at manager `+8`. That object holds the
`ConsumerConnection` pointer at its `+0xF4`.

## Setup record, client to server

The chat tick `0x004E2670` (called at `0x004E33B7`) calls `0x00DB41E0`, which
calls slot 1 of the connection manager, `0x00DB28E0`. While the connection's
assigned value at `+0x04` is zero, and its slot 4 (`0x00DB1F80`) reports socket
state 4 or 5 (`0x00DB1F8D..0x00DB1FA5`), `0x00DB28E0` appends a setup record. After an append that
succeeds, the next attempt waits 5 seconds. The interval is the configured
word `5000` (`0x00DB262F`) divided by 1000, added to a `_time64` value
(`0x00DB299A..0x00DB29BD`).

`0x00DB2A90` writes the record. The call at `0x00DB2961..0x00DB2976` supplies
the header value 2 and the leading payload value 0. The zone caller of the
equivalent builder supplies 1 and 0 (the call at `0x00DB7ECD`).

| Frame header offset | Width | Value when the record starts a frame |
|---:|---:|---|
| `+0x00` | u8 | 1 |
| `+0x02` | u16 | 2 on the chat connection, 1 from the zone caller |
| `+0x04` | u16 | Frame size, header `0x10` included |
| `+0x06` | u16 | Subevent count |
| `+0x08` | 8 bytes | Zero |

| Subevent offset | Width | Value |
|---:|---:|---|
| `+0x00` | u16 | `0x38`, the subevent size |
| `+0x02` | u16 | 1, the subevent type |
| `+0x04` | 8 bytes | Zero |
| `+0x0C` | u32 | Not written. `0x00DB2B1D..0x00DB2B59` skips this stack dword |
| `+0x10` | u32 | 0 |
| `+0x14` | 36 bytes | NUL-terminated string, zero filled |

The `+0x02` frame value is written on each setup append, not only when the
record starts the frame (`0x00DB2B11`). The type 7 builder writes 0 there.

The string comes from `0x004E1600`. When its third argument is nonzero it is
that value formatted with `%u`. Otherwise it is a copy of the string at network
object `+0x12C`. The zone connection builds its string the same way. The copy
length is the string length plus one and `0x00DB2A90` does not cap it to the
36-byte window. What the number identifies is not established here. Its lobby
source is in
[lobby game login reply](lobby-game-login-handoff.md#dialling).

The manager field at `+0x78` selects a different record (subevent type 9,
size `0x278`, `0x00DB2BD0`). The constructor zeroes it (`0x00DB3C49`). No
chat-side writer was traced.

## Setup reply, server to client

A subevent of type 2 and size `0x38` answers the setup. `0x00DB3880` passes it
to `0x00DB34A0`, which reads only the u32 at subevent `+0x10`. A type 10
subevent of size `0x290` reaches the same function: with manager `+0x78` zero,
`0x00DA1C20` converts it to a type 2 shaped record that keeps the `+0x10` value
(`0x00DB3A0A..0x00DB3A42`).

The value is accepted when it is nonzero and the connection has no assigned
value. Zero or a repeated reply changes nothing.

A type 2 record of another size is not copied, but `0x00DB34A0` still runs. The
dword it then reads lies outside the range that `0x00DB38AF..0x00DB38BD` zeroes,
so the value comes from uninitialized stack and the outcome is not defined.

Acceptance runs this chain:

1. The value is stored at connection `+0x04` and keys the connection in the
   manager's map (`0x00DB3590..0x00DB3593`).
2. Connection manager slot 3 (`0x00DB1D90`) stores it again and writes 2 to
   connection manager `+0x80`.
3. `RaptureChannelManager` slot 3 (`0x00DB6FE0`) stores it at manager `+0x88`
   if that field is zero, then reaches `0x00DB6D90`, whose log text names
   `onInitConnection`.
4. A later `0x00DB41E0` tick finds the channel for `+0x88` and writes state 1
   (`0x00DB42C2..0x00DB42ED`).

`0x00DB34A0` compares the value with no earlier one and tests only for zero.
The channel step is narrower: `0x00DB6D90` passes the value to `0x00DB0430`,
which treats `0x20000000`, `0x40000000`, `0x60000000`, `0x80000000`,
`0xA0000000`, `0xC0000000` and `0xE0000000` as requests to allocate a key
rather than as a key (`0x00DB044D..0x00DB048B`, `0x00DB04EB..0x00DB0511`). The
lookup that follows uses the received value. What happens then was not traced,
so a server should not assign these values.

Put the setup reply last in its frame, or alone. After a type 1, 2, 9 or 10
subevent, `0x00DB35E0` clears both of its stream cursor words, so the rest of
that frame is not parsed (`0x00DB36A1..0x00DB36B2`). Types 4 to 6 and types
outside 1 to 10 do the same. Types 7 and 8 advance the cursor. See
[stream record parser pair](stream-record-parser-pair.md).

## Keepalive

`0x00DB3020` runs for each connection in the map, which is after the reply.
It acts only when the connection's pending send word at `+0x14` is zero.

| Trigger | Record sent | Builder |
|---|---|---|
| A type 7 subevent arrived | Type 8 | `0x00DB8090` |
| Otherwise, more than 45 seconds since the last keepalive | Type 7 | `0x00DA1D70` |

Receiving type 7 only sets a flag at connection `+0x38`
(`0x00DB3A60..0x00DB3A66`). The next eligible tick clears it and sends type 8.
The 45 seconds is half the value `90` stored at connection `+0x34`
(`0x00DB2401`), compared with `_time64` seconds. The last-send field `+0x30` is
updated for either record. Construction zeroes it (`0x00DB2FB3`). INFERRED:
unless another path writes it first, the first eligible tick after the reply
sends type 7. A type 8 subevent from the server produces no output object and
no further action.

Both records are `0x18` bytes.

| Subevent offset | Width | Value |
|---:|---:|---|
| `+0x00` | u16 | `0x18` |
| `+0x02` | u16 | 7 or 8 |
| `+0x04` | 8 bytes | Zero |
| `+0x0C` | u32 | Not written from a defined source |
| `+0x10` | u32 | Assigned connection value |
| `+0x14` | u32 | Low dword of `_time64` |

The `+0x10` value is the client's map key. The type 8 record does not echo the
received type 7 payload. When `0x00DA1D70` starts a frame it writes 1 to header
byte 0, and each of its appends writes 0 to header `+0x02`. `0x00DB8090` writes
neither, so both stay zero in a frame that it starts.

## State word

| State | Written at | Cause |
|---:|---|---|
| 0 | `0x00DB456B` | Construction |
| 1 | `0x00DB42ED` | Channel found for the assigned value |
| 2 | `0x00DB4113`, `0x00DB3F69` | A game opcode `0x0002` was submitted in state 1 or 2 |
| 3 | `0x00DB44CE` | A game opcode `0x0002` was received |

The sender `0x00DB3E30` returns false when the state is 0 or less, or above 3,
when the channel lookup fails, or when no message buffer is obtained. It does
not queue the message. States 1, 2 and 3 all admit chat messages. In states 1
and 2 an opcode `0x0002` takes a separate branch that writes state 2. In state 3
it takes the common branch and the state stays 3 (`0x00DB3E66..0x00DB3EF6`). This
differs from the zone sink, described in
[client opcode handling bounds](opcode-handling-bounds.md).

## Game opcode 0x0002, client to server

The record size is `0x38`, so the application data is 40 bytes. There are two
producers.

`0x00DB4020` runs from `0x00DB41E0` when the state is 1 and the byte at `+0x90`
is nonzero. It writes u32 `0x00003C6B` at application `+0x00` and a zero byte
at `+0x04` into a zeroed buffer, sends, and writes state 2. The only store to
manager `+0x90` found by a scan for byte stores with that displacement in the
chat code is the constructor's zero. Under that lower bound this send does not
happen.

`0x004DF9A0` is the other producer. It runs when the process global at
`0x0132FB98` is 0.

| Application offset | Width | Content |
|---:|---:|---|
| `+0x00` | u32 | 0 |
| `+0x04` | 16 bytes | `client`, NUL filled, from `0x0126A110` |
| `+0x14` | 16 bytes | Bytes of the adjacent RTTI type descriptor at `0x0126A120` |
| `+0x24` | 4 bytes | Not written by this function |

The global increments after each send that succeeds and nothing else writes
it. The next call therefore sends `0x012C` and later calls send nothing, also
after the chat objects are rebuilt.

The only static reference to `0x004DF9A0` is the tail jump at `0x004D6D7A`, in
a thunk at `0x004D6D70` that has no static reference of its own. An `E8`, `E9`
and absolute-address scan cannot exclude an indirect caller.

## Game opcode 0x012C, client to server

The second call of `0x004DF9A0` sends record size `0x18`, 8 application bytes.
The u32 at `+0x00` is 1. The u32 at `+0x04` is never written by the function,
and the sender copies it from the stack, so a server should ignore it. The
router ignores a received `0x012C` and no chat-side handling of a reply was
found. The reachability limit of
`0x004DF9A0` applies.

## Game opcode 0x0002, server to client

`0x00DB4460` fetches one received message, passes it to the dummy dispatcher,
and writes state 3 when the game opcode is 2 (`0x00DB44C7..0x00DB44CE`). It
reads no other field and does not check the earlier state. `0x004E2670` then
passes the same message to the router, which ignores opcode 2. No branch on
state 3 was found in the chat tick. In the send path, state 3 only passes the
range test and keeps an opcode `0x0002` out of the branch that writes state 2.
The automatic send in `0x00DB4020` requires state 1.

## Game opcode 0x0006

The chat `ClientPacketBuilder` constructor `0x00E40A60` has three call sites,
at `0x00DB3EBE`, `0x00DB3F14` and `0x00DB40A7`. The values they receive come
from `0x00DB4020` and from the callers of `0x00DB3E30`, which supply `0x0002`,
`0x00C8`, `0x00C9` and `0x012C`. The thunk `0x004DF070` forwards a caller's
value and has no static reference. No static chat producer of `0x0006` was
found.

## Failure behavior

- Before the setup reply, game sends fail at the state test and are dropped.
- A connection in the map whose slot 3 (`0x00DB1F60`) returns true is removed
  and deleted by the receive walk `0x00DB6140`. That is socket state 7 or a
  missing socket object.
- No instruction was found that returns manager `+0x8C` or `+0x88` to zero. The
  removal walk calls slot 5 of the channel manager, which for chat is `RET 4`
  (`0x00776340`), so that call removes no channel. What a later send does is not
  established.
- A call of `0x004E1600` with a positive port and a host and port outside the
  table above stores a new chat client object.
- The setup callbacks of the chat connection write 3 or 4 to the connection
  manager state, described in
  [zone link loss](zone-link-loss-error.md#connection-manager-state-word).
  No reader of the chat manager's state was found in `0x00DB41E0`,
  `0x00DB4460`, `0x00DB3E30` or `0x004E2670`, and no chat error dialog is
  established.

## Server contract

INFERRED from the paths above. A server that shares the zone port can tell the
two connections apart by frame header `+0x02` in the setup frame. It should
answer the type 1 record with a type 2 record of `0x38` bytes carrying a
nonzero u32 at `+0x10` outside the allocation values above, and not wait for a
game opcode `0x0002` or `0x012C` before using the connection. Type 8 is the
record the client itself returns for type 7. No client check for a type 8 from
the server was found.

The retained
[lane observations](https://github.com/XIVLegacy/xivl-captures/blob/732de9ac02041cf82821ac91acaa99175f6f024f/derived/lane_observations.json)
list only game opcode `0x00C9` on the chat lane in each direction. That agrees
with the producer limits above and is not proof that the other records never
occur. Those observations count game messages, not setup or keepalive
subevents.

## Not established

- The values of the other bytes of a server setup reply. The client reads only
  `+0x10`.
- Whether the client reconnects a chat connection that was removed, and what a
  send does after removal.
- Socket idle timeouts on the chat connection.
- The actor ids in the subevent header of chat game messages.
- Any indirect or computed store to manager `+0x90`, or caller of
  `0x004DF9A0`.
- Runtime behavior. These are static readings.

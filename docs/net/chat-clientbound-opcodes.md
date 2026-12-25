# Chat clientbound opcodes

The retail 1.23b client (`ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`) assigns eight opcodes to the Chat Down direction. This page lists
them and the code that consumes each. The wider bounds, the zone and lobby
equivalents and the coverage limit are in
[Client opcode handling bounds](opcode-handling-bounds.md). Evidence tier is
STATIC-DISASM unless marked INFERRED. Nothing here comes from a capture.

## Opcodes and slots

The Chat Down dispatcher at `0x00E40630` drives `ChatProtoDownDummyCallback`
stubs, each of which is `RET 0Ch`. It compares the opcode with `0xC8`, then
resolves the rest with subtract chains and the byte table at `0x00E40734`.

| Opcode | Vtable slot | Dispatcher path | Consumer |
|---:|---:|---|---|
| `0x0001` | 2 | `sub 1` chain | None found, slot only |
| `0x0002` | 3 | `sub 1` chain | Chat pump `0x00DB4460` |
| `0x0064` | 4 | `sub 0x62` chain | None found, slot only |
| `0x00C8` | 5 | `cmp 0xC8` equal | Router `0x004D8D10`, entry 0 at `0x004D8D6C` |
| `0x00C9` | 6 | Byte table index 0 | Router entry 1 at `0x004D8E7B` |
| `0x00CA` | 7 | Byte table index 1 | Router entry 2 at `0x004D8EE9` |
| `0x00CB` | 8 | Byte table index 2 | Router entry 3 at `0x004D8DF7` |
| `0x0190` | 9 | Byte table index 3 | None found, slot only |

Every other opcode takes the default case at `0x00E4071C`, which does nothing.
The receive path of the three slot-only opcodes is followed to its end on
[Lobby and chat slot-only opcodes](lobby-chat-slot-only-opcodes.md).

## Router

The router at `0x004D8D10` reads the u16 at `[esi+2]`, adds `-0xC8`, bounds the
result at 3 and jumps through the table at `0x004D8F58`. The four entries are
`0x004D8D6C`, `0x004D8E7B`, `0x004D8EE9` and `0x004D8DF7` for `0xC8`, `0xC9`,
`0xCA` and `0xCB`. The two dwords after the entries are `0xCCCCCCCC`. The case bodies read the
record at these offsets and call these helpers.

| Opcode | Record offsets read in the case body | Calls from the case body |
|---:|---|---|
| `0x00C8` | Address `+0x10` pushed for `0x00447260` | `0x00447260` twice, `0x004D8560`, `0x004D6B40`, `0x00446F50` |
| `0x00C9` | Dword at `+0x10` passed to `0x005754E0`, address `+0x14` | `0x005754E0`, `0x00447260` twice, `0x004D8560` |
| `0x00CA` | Address `+0x10` | `0x00447260`, `0x004C80B0`, `0x00446F50` |
| `0x00CB` | Word at `+0x10`, addresses `+0x14` and `+0x34` | `0x00447260` twice, `0x004D8560`, `0x004D6B40` |

These are the offsets and callees visible in the case bodies. The field
semantics are in [Chat clientbound records](chat-clientbound-records.md).

## Namespace

Chat `0x00CA` and `0x00CB` are not the zone opcodes of the same value. Zone
`0x00CA` and `0x00CB` are dedicated cases of the switch at `0x004DC690`, see
[Receive dispatcher ranges](receive-dispatch-ranges.md). The two channels have
separate dispatchers, tables and consumers.

## Chat Up

For comparison, the Up direction sends opcodes `0x0002` (record size `0x38`, two
sites), `0x00C8`, `0x00C9` and `0x012C`, through constructor `0x00E40A60` and
sender `0x00DB3E30`. The `0x00C9` send is described in
[Wire protocol](wire-protocol.md) and the builder header in
[Chat outbound header](chat-outbound-header.md). Opcodes `0x0065..0x0068` and
`0x012D` have typed accessors but no static caller.

## Limits

- The lower-bound rule applies. "None found" means no static reference reached
  the opcode, not that the client cannot handle it.
- Chat envelope parsing (`0x00DB3880`) was not re-derived, so the opcode offset
  in the wire record is taken from the dispatcher prologue only.

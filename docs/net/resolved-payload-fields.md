# Lobby login 0x01F5 fields and the 0x0190 work block

This page records the fields of lobby opcodes `0x01F5` and `0x01F6` in both
directions, and joins the map s2c `0x0190` record to the item work block it
writes.

## Identity and method

The executable is `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. STATIC means read from
instructions or data with `ghidra` CLI `disasm`, `x-ref` and memory reads.
INFERRED marks a conclusion that was not run. No client was run. Offsets are
application payload offsets.

## Lobby s2c `0x01F5`

STATIC.

| Offset | Width | Field |
|---:|---:|---|
| `+0x00` | u32 | Sequence number, logged only |
| `+0x04` | u32 | Ticket |
| `+0x0A` | u16 | Port |
| `+0x0C` | NUL terminated string | Host |

Two consumers read it. Their names are from
[Client opcode handling bounds](opcode-handling-bounds.md#lobby), which groups
them under lobby errors. The fields read here name a ticket, a port and a host.

| Consumer | Behavior |
|---|---|
| `LobbyLoginOperation` `0x00DA9EC0` | Takes the success call, logged as `OnSuccessfulLobbyLogin`, only when the ticket is nonzero and the host is not empty (`0x00DA9F97..0x00DA9FD3`) |
| `LobbyClientModule` tick `0x004E2850` | Tests only the opcode. Stores the host at `+0x448` and the port at `+0x49C`, and sets state `+0x394` to 2 (`0x004E2BDE..0x004E2CAA`). The lobby identity of its queue is INFERRED |

The NetworkModule tick `0x004E2D00` then dials the stored host and port with a
zero u32 through the
[dial routine](lobby-game-login-handoff.md#calls-with-no-lobby-value)
(`0x004E2E0D..0x004E2F53`). It skips that dial only when the host equals
`rap-0004` (`0x00F91748`) and the port is 54992, or the host equals `rap-0005`
(`0x00F91754`) and the port is 54993. The comparison `0x00446250` is of the
whole string, so a longer host with the same prefix is dialled.

The full application length was not established.

## Lobby c2s `0x01F5` and `0x01F6`

`0x01F5` has a record size of `0x38` (40 application bytes) and `0x01F6` of
`0x78` (104 application bytes). Two emitters build them with different
sources.

### `LobbyLoginOperation` sender `0x00DA9880`

STATIC. The sender switches on the login parameter type through the table
`0x00DA9EAC`. Type 0 builds `0x01F5` (`0x00DA9C13`) and type 4 builds `0x01F6`
(`0x00DA9CD7`).

| Offset | `0x01F5` | `0x01F6` |
|---:|---|---|
| `+0x00` | u32 from operation `+0x0C` | the same |
| `+0x04` | u32 from parameter `+0x08` | the same |
| `+0x08..+0x27` | zero | zero |
| `+0x28`, 64 bytes | not present | bounded copy of the serialized `ZoneInitData` built from parameter `+0x0C`, `+0x10` and `+0x14` |

INFERRED: `+0x04` is the login number that the caller supplied. This path puts
no identity text at `+0x08`. The serialized text format was not traced.

### `LobbyClientModule` sender `0x004E2850`

STATIC.

| Offset | Width | Source |
|---:|---:|---|
| `+0x00` | u32 | Module counter `+0x4A0`, zeroed at `0x004DF154` and incremented before each send, so the first value is 1 |
| `+0x04` | u32 | Decimal parse of the module string `+0x398`, a copy of NetworkModule `+0x12C` |
| `+0x08` | char[32] | Module string `+0x3EC`: `@` followed by the NetworkModule `+0x180` string when that is not empty and not `_`, else empty (`0x004DF300`) |
| `+0x28` | char[64] | `0x01F6` only. Serialized `ZoneInitData` from NetworkModule `+0x1D4`, `+0x1D8` and `+0x22C` |

It sends `0x01F6` when the `ZoneInitData` integer is nonzero, its flag is set,
or its string is not empty and not `_`, and `0x01F5` otherwise
(`0x004E28E1..0x004E292A`). A string equal to `_` is serialized as empty and
then restored. The module is created only when the NetworkModule host `+0x24`
is not empty and its port `+0x20` is above 0 (`0x004DF582..0x004DF595`).

What fills that host and port, and whether a retail session takes this path,
were not established.

## Map s2c `0x0190` work block

STATIC.

| Offset | Width | Field |
|---:|---:|---|
| `+0x00` | u64 | Item id, the two-dword lookup key |
| `+0x08` | 64 bytes | [`normalItemWork._sync` block](../script/item-modifier-work.md#member-offsets) |
| `+0x48` | `0x20` bytes | Not read |

`0x00768C40` copies the two dwords to record `+0x08` and the 16 dwords to the
record vector (`0x00768C70..0x00768CCC`). The command slot `0x0089B9E0` passes
both to `0x00765CF0` on the object at `[[0x00CC7510 result]+4]+0x11C`
(`0x0089B9E8..0x0089BA00`). The item control creator takes the same object from
the same chain (`0x006E27E6..0x006E2806`), and `NormalItem` `0x006E94D0` calls
the same routine with its item id. A key that is not found returns with no
write (`0x00765D27`).

So a `0x0190` writes the block only for an item id that already has a work
object on the client. The record is staged and needs the
[`0x0191` end step](s2c-0190-persistent-consumer.md#owner-and-lifetime). A later
`NormalItem` apply with a non-empty block
[overwrites it](../script/item-modifier-work.md#applying-the-block). This route
does not raise `_onUpdateWork`, as
[the `0x0132` request](client-update-requests.md#0x0132-item-work-request)
records.

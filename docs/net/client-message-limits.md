# Unchecked limits on clientbound messages

This page records limits that the retail 1.23b client does not enforce on
clientbound map messages, so a sender has to. It adds to limits that other
pages own and does not repeat them.

## Identity and method

The executable is `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. STATIC means read from
instructions or data with `ghidra` CLI `disasm`, `x-ref` and memory reads.
INFERRED marks a conclusion that was not run. No client was run.

Offsets are application payload offsets, which start after the 16-byte game
message header. `0x009D22B4` is the CRT invalid parameter routine. What it
does in this build is discussed under the
[tag `0x09` visitor](tagged-parameter-stream.md#item-tags-do-not-decode-in-this-image)
and was not re-traced here.

## Limits recorded elsewhere

| Input | Page |
|---|---|
| Group, member, linkshell and chat text read to NUL | [Text fields on the wire](wire-text-encoding.md#inbound-fields) |
| `0x0198` chocobo name | [Mount, chocobo name and player dream](mount-and-dream-state.md#0x0198-chocobo-name) |
| SendLog custom sender `0x015C..0x0160` | [SL-07](../script/sendlog-sink-chain.md) |
| Tagged values, strings and repeat runs | [Tagged parameter stream](tagged-parameter-stream.md#decoder-loop) |
| Item counts, slots and capacity | [Item transaction failure and ordering](item-transaction-failure-and-ordering.md#payloads-and-record-counts) |
| `0x0137` actor work stream | [Work property stream](work-property-stream.md#out-of-range-input) |
| `0x019E` ids with no ordinal | [Player achievement titles](../script/player-achievement-titles.md) |

## Text read to the first NUL

STATIC. Each read below passes the length `0xFFFFFFFF` (the dword at
`0x00F67298`) to `0x00447260`, which scans to the first zero byte with no
bound ([receive copy](wire-text-encoding.md#receive-copy-0x00447260)). The
sender must put the NUL inside the payload.

| Opcode | Text | Read | Room before the payload ends |
|---|---|---|---|
| `0x016B` | condition name at `+0x02` | `0x00761CA0`, call `0x00761CFF` | 38 bytes of a `0x28` payload |
| `0x016C` | condition name at `+0x04` | `0x00761E99`, then `0x0089D660`, call `0x0089D6AA` | 36 bytes of a `0x28` payload |
| `0x018B` | member name at `+0x16`, for either form of the name id | `0x006C5240`, calls `0x006C52C7` and `0x006C52DA` | 34 bytes of a `0x38` payload |
| `0x01A6` | row strings at row `+0x08` and `+0x28` | `0x006DCB50`, calls `0x006DCB8A` and `0x006DCBA7` | no per-field bound |

A name that fills the room shown and has no NUL is read past the
message.

- `0x016B` and `0x018B` application sizes follow from the subevent lengths 72
  and 88 in `xivl-opcodes:opcodes.json`. The `0x016C` size is
  [INFERRED](../event/npc-emote-condition-wire.md#s2c-0x016c-fields).
- `0x0136` has the same edge at 35 bytes. Its read is on
  [SetEventStatus](set-event-status.md#decode).
- A `0x018B` with layout id `-1` is discarded before the name is read
  (`0x006C5292`).
- The `0x01A6` row offsets leave `0x20` bytes for each string. The decoder does
  not apply that spacing, so an unterminated string runs into what follows it.
  The row layout is on
  [Hamlet result payloads](hamlet-result-payloads.md#ranking-receiver-path).

## `0x017A` group work stream

STATIC. `0x006C96B0` receives the message. The payload holds the group id, the
stream length `N` as a u8 at `+0x08` and the stream from `+0x09`.

| Input | Effect | Sites |
|---|---|---|
| Group id not in the store | The whole stream is skipped, including any completion marker | lookup `0x006C96E1`, branch `0x006C96EA` |
| Known group and `N` of 0 | Calls `0x009D22B4` | `0x006C9714..0x006C9720` |
| `N` above the bytes that arrived | Copies `N` bytes with no comparison against the message size | `0x006C9725..0x006C972F` |
| Property hash not in the group's work context | Calls `0x009D22B4`, then calls a writer read from the map end node | `0x006C8854`, `0x006C8882..0x006C88C2` |
| Hash, value or target that starts below `N` and runs past it | Read anyway | parser `0x006C84A0` |

The unknown property case differs from
[`0x0137`](work-property-stream.md#property-record), which skips the value and
continues. A property sent to a group whose client class does not register it
therefore reaches the invalid parameter routine. INFERRED: the client
terminates.

The application payload of the retail message is `0x90` bytes (subevent length
176 in `xivl-opcodes:opcodes.json`), so at most 135 stream bytes fit. A sender
must keep `N` from 1 to 135, keep every record inside `N` and name only
properties that the group registers.

The miss on the group id is not retried by this route. The
[header and request order](client-update-requests.md#what-the-client-waits-for)
matters for that reason. Arrays sized by script are described in
[work nesting arrays](../script/work-nesting-arrays.md). An index outside the
client's array has no registered hash (INFERRED).

## Group type missing from `_group`

STATIC. The client looks up the group type of a `0x017C` header in the table it
loads from the `_group` sheet (loader `0x006C9CF0`). Neither traced lookup
handles a miss.

| Lookup | Callers or site | On a miss |
|---|---|---|
| `0x006C1460` | called from `0x006CD950` and `0x006CD984` in `0x006CD8E0`, when the entry builders are present | calls `0x009D22B4` and returns the end node plus `0x10` as the record |
| `0x006CBC90` | lookup `0x006CBCD4` | calls `0x009D22B4` at `0x006CBCF1` and reads the end node as the record |

INFERRED: a sender must use only type ids that have a `_group` row. The apply
path is on [group store transaction](group-store-transaction.md#apply-rule).

## `0x0189` record count

STATIC. `0x006CC720` returns when the signed byte at `+0x200` is 0 or less
(`0x006CC729..0x006CC732`). It has no upper clamp. The loop reads that many
`0x40` byte records (`0x006CC737..0x006CC753`). A count of 9 to 127 reads past
the eight record positions of the
[named group record route](named-group-record-routes.md#routes). Send a count of
8 or less.

## `0x01A8` score code

STATIC. The parser `0x006F1480` compares each nonzero code, less one, with the
size of its loaded key vector (`0x006F14C4..0x006F14D7`). A code past the size,
or a null vector, calls `0x009D22B4` (`0x006F14D9`). The vector and the loop are
on [Hamlet result payloads](hamlet-result-payloads.md#score-receiver-path).

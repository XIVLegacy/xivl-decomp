# Player search request lifetime and comment admission

Map `0x01DD` (player search) has a client-side timeout, shares its pending
record with `0x01DB` and `0x01DC`, and accepts a smaller comment block than the
600 bytes that the `0x01E0` consumer copies. This page records those limits.
Payload fields are in
[xivl-client-structs: search and recruitment wire contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/search-recruitment-wire-contract.md),
and the widget writes on completion are in
[xivl-client-scripts: search and recruitment native boundaries](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/search-recruitment-native-boundaries.md#pending-search-and-empty-completion).

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. LLVM disassembly of the named addresses, with zword
pseudocode as leads. No client ran. All statements are STATIC unless marked.

## One pending record

`0x004C7150` passes a request record to `0x004C45B0`, whose destination is at
`+0x2110` of the social state object at module `+0x18`. Three senders reach it:
`0x004C7300` (`0x01DD`), `0x004C7490` (`0x01DC`) and `0x004C73D0` (`0x01DB`).

| Record offset | Content |
| ---: | --- |
| `+0x00` | state |
| `+0x08` | start time, from the 64-bit `time` function `0x009D5725` (whole Unix seconds) |
| `+0x20` | opcode |
| `+0x24` | owner, the sending object |
| `+0x28` | callback object, may be zero |
| `+0x30` | timeout in seconds |
| `+0x38` | result stream token, `0x01DD` only |

| State | Reached by |
| ---: | --- |
| 1 | a request is admitted (`0x004C46EB..0x004C46EF`) |
| 2 | `0x01DF` rows, or `0x01E0` without completion or error flags |
| 3 | `0x01E0` with flag mask `0x02` |
| 4 | error flag mask `0x04`, a zero first token, or replacement of a streaming request |
| 5 | timeout |

The state setter `0x004B5DF0` calls back only when leaving state 1 or 2. State 4
selects callback vtable `+0x08`; every other new state selects `+0x04`.

## Timeout

The record times out when its state is at most 2 and the elapsed whole seconds
exceed `+0x30`. The test is strict (`ja` / `jbe`), and runs in the module step
(`0x004CE0CB..0x004CE102`) and again when a new request arrives
(`0x004C45BE..0x004C45E3`).

| Request | Callback | Timeout | Source |
| --- | --- | ---: | --- |
| `0x01DD` search | search contractor | 30 | `0x008746F8` pushes `0x1E` as the third argument of `0x004C7300` |
| `0x01DC` profile | none | 0 | `0x004C74EF..0x004C7512` stores zero |
| `0x01DB` | sending object at `0x00874750` | 30 | `0x00874769` pushes `0x1E` as the second argument of `0x004C73D0` |

The `0x01DD` start time is not refreshed by replies, so the whole result stream
must finish within the window. State 5 selects callback slot 1, `0x00874610`,
the same entry as ordinary progress. It requests projection of the cached rows,
under the guards in the client-scripts page, then treats 3, 4 and 5 as
terminal: it sets the readiness byte and calls the ready helper `0x00691AE0(1)`,
which restores the Search button. The route has no timeout-specific message.
If the operator's pending flag `+0xF5` is still set and no row is cached, the
helper shows the ordinary no-contents notice `@11058`
(`0x00691B1A..0x00691B90`).

## Admission of a new request

After the timeout test, `0x004C45B0` handles the previous record:

- With an owner and state 1, it returns false. `0x004C7150` then sends nothing.
- Otherwise `0x004B7900` retires it. A record still in state 2 goes to state 4
  first, then the new record is copied in and set to state 1.

No `0x01DC` reply consumer of this record was found. A `0x01DC` record therefore
stays in state 1 until the clock passes its start second. INFERRED: a search
sent within that second is refused locally.

A search that gets no reply holds the client in state 1 for the full window.
During that time the Search button stays in its disabled style and the readiness
byte refuses another query.

## Result stream admission

`0x01DF` (`0x004C77B0`) and `0x01E0` (`0x004C78A0`) require record opcode
`0x01DD` and a state other than 3, 4 or 5. While the token at `+0x38` is zero,
`0x01DF` latches its first dword when flag mask `0x01` at `+0x0A` is set; a
latched zero takes state 4. Other packets need the latched token. One `0x01DF`
carrying a nonzero token with masks `0x01` and `0x04` therefore both latches and
fails the request. The row loop appends the signed count at `+0x08` and applies
no upper bound of its own.

## Comment block admission

`0x01E0` appends 600 bytes (`0x96` dwords from application `+0x0C`) at the
current cursor and sets the end to cursor + 600. For each of the signed `+0x04`
entries, with cursor `c`, length `N` (big-endian at entry `+1`) and end `e`, the
parser stops unless all of these hold:

| Test | Locator |
| --- | --- |
| `c + 4 < e` | `0x004C79BC..0x004C79C1` |
| row index below the cached row count | `0x004C79D4..0x004C79FA` |
| `c + 3 + N < e` | `0x004C7A0D..0x004C7A13` |
| the byte at entry `+N+2` is zero | `0x004C7A15..0x004C7A1A` |

The third test is strict. An entry whose terminator is the last byte of the
block is not consumed, so the entries of one block may total at most 599 bytes,
not 600. One comment can use `N` = 596 including its NUL (595 text bytes).

The cursor advances only over consumed entries and the next block is copied at
the cursor. A rejected entry is therefore discarded, along with every entry
after it in that block, and those rows keep no comment pointer. Entries cannot
straddle two packets. Completion (mask `0x02`) is applied whether or not parsing
stopped early.

AUTHORED fixture. Two entries with `N` = 297 occupy 300 bytes each. The client
stores the first pointer and discards the second.

## What remains

- UNKNOWN: the server's retail pacing and page sizes.
  [xivl-captures: friend search wire exchange](https://github.com/XIVLegacy/xivl-captures/blob/main/studies/friendlist-search-wire-exchange/README.md)
  retains one `0x01DF` and one `0x01E0` reply without decoding their rows.
- UNKNOWN: live behavior after state 5 with a partial stream. No client ran.

## Reproduction

1. Check the executable digest.
2. Disassemble `0x004C45B0..0x004C46FB`, `0x004B7900..0x004B7940`,
   `0x004CE0C8..0x004CE107`, `0x004B5DF0..0x004B5E5B`,
   `0x004C7300..0x004C7533`, `0x008746E0..0x0087478D`,
   `0x00874610..0x008746A1`, `0x00691AE0..0x00691BAB`,
   `0x004C77B0..0x004C7892` and `0x004C78A0..0x004C7A7A`.
3. Resolve the call at `0x009D572E` to `GetSystemTimeAsFileTime`.

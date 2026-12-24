# Friend list and blacklist add and remove

The two list windows start an add or a remove through the command slot of their
`Button_Add`. This page records the four c2s builders and their local checks, the
four clientbound results, the operation words each leaves, the text ids the
local checks and results queue, and how the window entries react. The load
requests and replies are in
[Friend list and blacklist requests and replies](friend-and-blacklist-replies.md).
The window entries and rows are in
[Friend list and ignore list window rows](friend-and-ignore-list-rows.md).

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI decompilation, disassembly and cross references. No
client ran. Tiers are STATIC (instructions or data), MEASURED (retail capture),
INFERRED and UNKNOWN. R is the social state object and A is the operation word
`R+0x10`, as in the replies page. The opcodes `0x01C9`, `0x01CA`, `0x01CC` and
`0x01CD` have no capture sample in either direction, so every layout below is
STATIC and none is MEASURED.

## Command slot

STATIC. The entry handlers `0x004CB0D0` (blacklist) and `0x004CBFF0` (friends)
read `Button_Add.IntData.Value2` through `0x004B6510` while their entry state is
3 and A is 0. The value is the decimal number the script wrote, so the shipped
script's signals 31 and 21 are the compared `0x1F` and `0x15`. The handler reads
the name from `Button_Add.StringData.Value2` through `0x004B6540`.

| Window | `0x1F` | `0x15` |
| --- | --- | --- |
| Blacklist (`0x004CB0D0`) | `0x004C9DA0` | `0x004B7D70` |
| Friends (`0x004CBFF0`) | `0x004CA1B0` | `0x004B7E30` |

Any other value starts nothing. Before each call the handler zeroes a 32 byte
buffer and copies the name into it with the byte count of the string without its
NUL (`0x004451F0`, then `0x009D4600` called with the source pointer from
`0x00445210`, `0x004CC334..0x004CC33D` for the friend add). The copy is not
clamped, so a name of 32 bytes or more runs past the buffer in retail. A shorter
name leaves the buffer NUL terminated.

## Request builders

STATIC. Each builder fills a local buffer with the opcode word at `+0x00`, the
size word `0x30` at `+0x04` and the 32 byte name at `+0x18`, then sends through
`0x004E0240` only when `0x004D7460` is nonzero. The sender copies
`size - 0x10` bytes from `+0x18`
([sender](friend-and-blacklist-replies.md#request-producers)), so the
application is exactly the 32 byte name field. A send that succeeds writes the
pending word to A. A builder that finds A nonzero does nothing.

| Builder | Opcode | Meaning | Pending A |
| --- | --- | --- | --- |
| `0x004C9DA0` | `0x01C9` | add a blacklist name | `0x0D` |
| `0x004B7D70` | `0x01CA` | remove a blacklist name | `0x0F` |
| `0x004CA1B0` | `0x01CC` | add a friend by name | `0x13` |
| `0x004B7E30` | `0x01CD` | remove a friend by name | `0x15` |

The two removes check nothing locally. The two adds check, in this order, and a
refusal sends nothing, queues the text id, clears the result byte and sets A to
the result word of the list:

| Builder | Check | Text id | Result byte cleared | A |
| --- | --- | --- | --- | --- |
| `0x004C9DA0` | the blacklist count at `R+0xC50` is 200 or more | `0x0E9B` | `R+0xBF0` | `0x0E` |
| `0x004C9DA0` | a blacklist name equals the name | `0x0E9F` | `R+0xBF0` | `0x0E` |
| `0x004C9DA0` | a friend name equals the name | `0x0E97` | `R+0xBF0` | `0x0E` |
| `0x004CA1B0` | the friend count at `R+0xCBC` is 200 or more | `0x0E93` | `R+0xC61` | `0x14` |
| `0x004CA1B0` | a friend name equals the name | `0x0E97` | `R+0xC61` | `0x14` |
| `0x004CA1B0` | a blacklist name equals the name | `0x0E9F` | `R+0xC61` | `0x14` |

STATIC. The equality is a byte compare to the first NUL (the inline loops at
`0x004C9E30..0x004C9E66` and `0x004CA240..0x004CA295`), so it is case sensitive.
The friend compare reads the name string of each friend map node and the
blacklist compare the name string at each list node `+0x08`.

## Clientbound results

STATIC. The selector routes `0x01C9` to `0x004CDB60`, `0x01CA` to `0x004C9FF0`,
`0x01CC` to `0x004CA410` and `0x01CD` to `0x004CA600`
([selector](message-id-dispatch-and-create.md#selector-at-0x004ce190)). Each
handler zeroes its result block, stores the first result byte in it and then
queues one text id. None checks the payload length.

| Opcode | Handler | Result byte | Result block cleared | A after |
| --- | --- | --- | --- | --- |
| `0x01C9` | `0x004CDB60` | payload `+0x00` to `R+0xBF0` | `R+0xBF0` for `0x28` bytes | `0x0E` |
| `0x01CA` | `0x004C9FF0` | payload `+0x00` to `R+0xC18` | `R+0xC18` for `0x28` bytes | `0x10` |
| `0x01CC` | `0x004CA410` | payload `+0x09` to `R+0xC61` | `R+0xC58` for `0x30` bytes | `0x14` |
| `0x01CD` | `0x004CA600` | payload `+0x00` to `R+0xC88` | `R+0xC88` for `0x28` bytes | `0x16` |

Blacklist add result, `0x004CDB60`, with the result byte at `+0x00`:

| Result | Action | Text id | A |
| --- | --- | --- | --- |
| 0 | none | `0x0E9A` | `0x0E` |
| 1 | the C string at `+0x01` is appended at the tail of the list at `R+0xC4C` and the list is sorted again through `0x004D3F60` | `0x0E99` | `0x0E` |
| 2 | A is set to 0 and `0x004C9DA0` runs with the 32 bytes at `+0x01`, which checks and sends again | none here | per that call |

Blacklist remove result, `0x004C9FF0`, the name at `+0x01`:

| Result | Action | Text id | A |
| --- | --- | --- | --- |
| not 1 | none | `0x0E9D` | `0x10` |
| 1 | the first list node whose name equals the C string is erased through `0x004D1760`, and when none equals it nothing is erased | `0x0E9C` | `0x10` |

Friend add result, `0x004CA410`. The payload is the u64 id at `+0x00`, the online
byte at `+0x08`, the result byte at `+0x09` and the name at `+0x0A`:

| Result | Action | Text id | A |
| --- | --- | --- | --- |
| 0 | none | `0x0E92` | `0x14` |
| 1 | a friend map node is inserted through `0x004D23D0` with the id, the C string at `+0x0A` and the online byte at `+0x08`. An equal id keeps the node already there | `0x0E91` | `0x14` |
| 2 | A is set to 0 and `0x004CA1B0` runs with the 32 bytes at `+0x0A`, which checks and sends again | none here | per that call |

Friend remove result, `0x004CA600`, the name at `+0x01`:

| Result | Action | Text id | A |
| --- | --- | --- | --- |
| not 1 | none | `0x0E95` | `0x16` |
| 1 | the first friend whose name equals the C string is erased through `0x004D1D80`, and when none equals it nothing is erased | `0x0E94` | `0x16` |

The result byte stored is the raw byte, so a 2 is stored by the retry cases. A
friend map node built by `0x01CC` holds the online byte from the reply, so a new
friend shows as online or offline at once. A friend removed here also leaves the
map, so the next rows pass has no row for it.

## Window reaction

STATIC. After a request the entry waits, since the pending words `0x0D`, `0x0F`,
`0x13` and `0x15` match no case of either entry. The result words are read as
follows, all with the entry in state 3.

| Entry | A | Condition | Action |
| --- | --- | --- | --- |
| Blacklist | `0x0E` | `R+0xBF0` is 1 | entry state 2 (rows are written again), A set to 0 |
| Blacklist | `0x10` | `R+0xC18` is 1 | entry state 2, A set to 0 |
| Blacklist | `0x0E` or `0x10` | otherwise | `Button_Add.IntData.Value2` is written as its read value plus 2, A set to 0 |
| Friends | `0x14` | `R+0xC61` is 1 | entry state 5 (rows are written again), A set to 0 |
| Friends | `0x16` | `R+0xC88` is 1 | entry state 5, A set to 0 |
| Friends | `0x14` or `0x16` | otherwise | `Button_Add.IntData.Value2` is written as its read value plus 2, A set to 0 |

The row writes end with `Button_Add.IntData.Value2` as its read value plus 1
([row pages](friend-and-ignore-list-rows.md#friend-list-entry)). With the
command values 31 and 21 this gives 32 and 22 after a counted success and 33
and 23 after a refusal, which are the signal values the shipped script's
`PropertyChanged` branch handles (`xivl-client-scripts:docs/ignore-list-widget-contract.md`,
"Commands and paging"). A result of 2 leaves A at 0 before the retry's own check and send, which then
sets the pending word or, on a refusal, the result word with its byte cleared.

## Queued text ids

STATIC. `0x004C7710` loads the text sheet named by the string at `0x00F8FB80`
(`xtx/_text_ui`) into `R+0x0C` once, then appends its stack argument to the
dword vector at `R+0x18` through `0x00813050`. The per frame step `0x004CDE10`
calls `0x004C3BE0` when the vector at `R+0x1C..R+0x20` is not empty. For each id
that routine asks the sheet object for the row (virtual slot `+0x18`), reads the
row text and writes one local chat log line through `0x004D6D90` with category
argument `0x20`, then erases the id from the vector
([log line helper](chat-sent-line-local-log.md)). INFERRED: the line text is the
sheet row for the id. The meaning of each row of `0x0E91..0x0E9F` is in
[Friend list and blacklist text rows](friend-and-blacklist-text-rows.md). None
of them takes a format argument.

| Id | Source |
| --- | --- |
| `0x0E91` | friend add result 1 |
| `0x0E92` | friend add result 0 |
| `0x0E93` | friend add refused, 200 friends |
| `0x0E94` | friend remove result 1 |
| `0x0E95` | friend remove result not 1 |
| `0x0E97` | add refused, the name is a friend |
| `0x0E99` | blacklist add result 1 |
| `0x0E9A` | blacklist add result 0 |
| `0x0E9B` | blacklist add refused, 200 names |
| `0x0E9C` | blacklist remove result 1 |
| `0x0E9D` | blacklist remove result not 1 |
| `0x0E9F` | add refused, the name is blacklisted |

The ids `0x0E96` and `0x0E9E` are the failure texts of the load requests
([the replies page](friend-and-blacklist-replies.md#request-producers)).

## What remains

- UNKNOWN: the second reply of a retry. A result of 2 in `0x01C9` or `0x01CC`
  only repeats the request with the name the server sent. What makes a server
  answer 2 is not in the client.
- UNKNOWN: the sender gate `0x004D7460`, taken as open as for the load requests.
- UNKNOWN: whether the Naming widget limits the name length before the script
  writes `StringData.Value2`, which decides whether the unclamped copy can run
  past the buffer.
- INFERRED: that the c2s opcodes `0x01C9` to `0x01CD` carry no application bytes
  beyond the 32 byte name. The sender's copy length is STATIC, and no capture
  shows these opcodes.

## Reproduction

1. Check the executable digest.
2. Decompile `0x004C9DA0`, `0x004B7D70`, `0x004CA1B0`, `0x004B7E30`,
   `0x004CDB60`, `0x004C9FF0`, `0x004CA410`, `0x004CA600`, `0x004CB0D0`,
   `0x004CBFF0`, `0x004C7710`, `0x004C3BE0` and `0x004CDE10`, and disassemble
   `0x004CA410..0x004CA5F9` and `0x004CC314..0x004CC342`.
3. Read the string at `0x00F8FB80`.

# Chat clientbound records

The router of the Chat Down direction consumes four game opcodes, `0x00C8` to
`0x00CB`. This page records the application layout each case reads and what the
client does with it. The dispatcher and the other Chat opcodes are in
[Chat clientbound opcodes](chat-clientbound-opcodes.md). The same branches are
described as bare instruction observations in
[Four-case payload consumer](payload-c8-cb-consumer.md).

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. The router `0x004D8D10` and the routines `0x004C80B0` and
`0x004C7710` were read from disassembly. The sheet row was read from the
`xtx/_text_ui` extraction that `xivl extract` of
[XIVLegacy/xivl-tools](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/cli.md)
writes for the install. No client ran. Tiers are STATIC (instructions or data),
MEASURED (sheet rows), INFERRED and UNKNOWN.

## Offsets

STATIC. The router receives the 16-byte game message header, reads the opcode
at header `+0x02` and reads fields from header `+0x10`. The offsets below are
relative to header `+0x10`, the application. No case receives or checks a
length.

A "C string" below is a copy made by `0x00447260` with the length at
`0x00F67298` (-1), which scans to the first NUL with no bound. A fixed field is
copied for its stated width.

## 0x00C8: received tell

STATIC, `0x004D8D6C`.

| Offset | Field | Use |
| --- | --- | --- |
| `+0x00` | Sender name, C string | Sender of the log line |
| `+0x20` | Message, C string | Text of the log line |

The case passes display type 3, the name and the message to `0x004D8560`.

## 0x00C9: selected group line

STATIC, `0x004D8E7B`.

| Offset | Field | Use |
| --- | --- | --- |
| `+0x00` | u32 group entry token | Looked up by `0x005754E0` on container `+0x510` |
| `+0x04` | Sender name, 32 bytes | Sender of the log line |
| `+0x24` | Message, 512 bytes | Text of the log line |

The lookup result is the display type. A zero result drops the record before
either string is read.

## 0x00CA: tell not delivered

STATIC, `0x004D8EE9`. The case copies a C string from `+0x00` and passes it to
`0x004C80B0` on container `+0x950`. That routine replaces its one stack
argument with the value `0x040F` and jumps to `0x004C7710`, with `ECX` loaded
from its own `+0x18`. So the string is not read after the copy, and the record
queues text id `0x040F` (1039) whatever it holds. The copy still runs, so the
application needs a NUL.

`0x004C7710` is the queue of `xtx/_text_ui` rows that the friend list and
blacklist results use
([Queued text ids](friend-and-blacklist-edits.md#queued-text-ids)). The line is
written by the frame step of that module, with category argument `0x20`, and
not by the receive case.

MEASURED. Row 1039 of `xtx/_text_ui` states that the recipient of a tell could
not be found and that the message was not received. It has no argument tokens.

The line therefore does not name the target.

## 0x00CB: line with a display type

STATIC, `0x004D8DF7`.

| Offset | Field | Use |
| --- | --- | --- |
| `+0x00` | u16 display type | Used as given. A zero value is replaced by 3 |
| `+0x04` | Sender name, C string | Sender of the log line |
| `+0x24` | Message, C string | Text of the log line |

The two bytes at `+0x02` are not read.

## What the four cases share

STATIC. `0x00C8`, `0x00C9` and `0x00CB` store their line through `0x004D8560`,
which cleans the message, validates the name and drops the line when the name
is in the blacklist
([Helper boundaries](payload-c8-cb-consumer.md#helper-boundaries)).

STATIC. When `0x004D8560` returns true and the byte at `0x0132F818` is nonzero,
the `0x00C8` and `0x00CB` cases then call `0x004D6B40` with the sender name.
The `0x00C9` case does not. That call offers the name to the completion module
of the chat input
([Received World chat handoff](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/autotranslate-selection-contract.md#received-world-chat-handoff)).
The Map `0x0003` case at `0x004DC750` calls only `0x004D8560`, so a line of
display type 3 that arrives on the Map lane is logged without that call.

INFERRED. The reply key of the chat window works for either lane, since the
script records received names from log lines of category 3
([Tell chat mode, history and reply](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/tell-chat-mode-and-reply-contract.md#received-names)).

## What remains

- UNKNOWN: which lane a retail server used for a received tell, and whether it
  sent `0x00CA` for every undelivered tell. No capture holds either record.
- UNKNOWN: the contents a retail server put in the `0x00CA` string.
- UNKNOWN: the value of the byte at `0x0132F818`. No instruction stores to it
  by absolute address. `0x004DA775` passes its address to `0x00C9D550`, whose
  body was not read. The completion module takes it as a category selector
  ([Received World chat handoff](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/autotranslate-selection-contract.md#received-world-chat-handoff)).

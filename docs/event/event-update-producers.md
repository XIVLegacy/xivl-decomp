# EventUpdate producers

This page records which client paths send c2s `0x012E` EventUpdate, and the
values each path puts in the kind word at application `+0x08` and the event
type byte at `+0x10`. The application layout is owned by
`xivl-client-structs:structs/network/event-update.md`, section "Builder and
copied extent".

## Artifact and method

Input: retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The observations use `ghidra` CLI
disassembly, decompilation and cross references and a PE section reader. No
client ran.

STATIC is read from instructions or data. MEASURED is parsed from a tracked
`xivl-captures` artifact. INFERRED joins those items. UNKNOWN is not
established.

## Send sites

STATIC. The builder `0x0075E670` has one direct caller, the wrapper
`0x00894090`. The wrapper has four direct call sites, all for block events.

| Call site | Routine | Path | Kind word `+0x08` | Event type `+0x10` | 64-byte block |
| --- | --- | --- | --- | --- | --- |
| `0x00894B65` | `0x00894AB0` | A delegated function completes. | Byte at `0x0134C3FC` | Record condition, virtual `+0x14` | Serialized return values |
| `0x00894C7C` | `0x00894BC0` | A delegated function thread is cancelled. | Byte at `0x012C3F72` | Record condition, virtual `+0x14` | Empty |
| `0x008970ED` | `0x00896F70` | Refusal, argument conversion fails. | Byte at `0x012C3F72` | Incoming `0x0130` application `+0x08` | Empty |
| `0x0089722B` | `0x00896F70` | Refusal, an earlier gate fails. | Byte at `0x012C3F72` | Incoming `0x0130` application `+0x08` | Empty |

An empty block is the terminator `0F` followed by 63 zero bytes. The
[delegateCommand producer](../script/delegate-command-producer.md#refusal-reply)
owns the refusal gates and
[its completion serializer](../script/delegate-command-producer.md#completion-reply-serializer)
owns the return value tags. The cancel send also needs record byte `+0x22` to
be nonzero, as the [cancel routes](event-cancel-routes.md#thread-cancel-listener)
record.

A scan of the whole PE file finds no four-byte copy of the address of
`0x0075E670`, `0x00894090`, `0x00894AB0` or `0x00894BC0`, so no table or
absolute immediate holds one. The `rel32` calls to them in `.text` are the
ones listed on this page. A second builder that writes opcode `0x012E` was
not ruled out.

## Which thread ends reply

STATIC. The PlayerManager completion listener `0x00896090` routes by the
thread token. Token `0xC9` calls `0x00893AB0`, which ends the record and
does not call the wrapper. Token `0xCA` calls `0x00894AB0`. The cancel
listener `0x00896260` routes `0xCA` to `0x00894BC0`. Tokens in the NonBlock
range reach neither sender. The token values are on
[event cancel routes](event-cancel-routes.md#reproduction).

INFERRED. Among these send sites, an EventUpdate answers a `0x0130` request
in one of three ways: its delegated function completes, that function is
cancelled, or the request is refused before any Lua runs. A prompt, a wait or
a widget inside the function has no send site of its own. Its answer reaches
the server in an EventUpdate only if the function returns it. A script error
path is covered by the
[delegate producer](../script/delegate-command-producer.md#lua-error-inside-the-called-function).

## Kind word

STATIC. The builder reads one signed byte and extends it to 32 bits
(`0x0075E6D7..0x0075E710`). The file byte at `0x012C3F72` is `1`.
`0x0134C3FC` lies in zero fill. Its only direct reference is the push at
`0x00894B53`, so no direct writer exists.

MEASURED. The 11 c2s EventUpdate records in
`xivl-captures:studies/local-guildleve-dialogue/derived`, files
`exchanges.json` (10) and `progression.json` (1), all hold `0` at `+0x08`.

INFERRED. Kind `0` is a completion and kind `1` is a cancel or refusal. A
receiver can therefore tell an empty completion from a cancel or refusal,
although their blocks and checksums are equal. The captured records do not
include a kind `1` send.

## Event type byte

STATIC. Completion and cancel read the byte through `0x00892550`, which calls
virtual `+0x14` of the condition object held by the active record. The getters
return these cells:

| Condition getter | Cell | Image value |
| --- | --- | --- |
| Command, `0x00899120` | `0x0134C3FF` | zero fill |
| Talk, `0x00899800` | `0x012C3F7A` | `1` |
| Push, `0x008998B0` | `0x012C3F7B` | `2` |
| Emote, `0x00899300` | `0x012C3F7C` | `3` |
| Notice, `0x00899630` | `0x012C3F7E` | `5` |

MEASURED. In the same capture records, the 10 in `exchanges.json` hold type
`1` and the one in `progression.json` holds type `0`.

INFERRED. A completion or cancel for a server ordered event carries the
condition's own type, not the `50..55` order value on
[server-order event types](server-order-type-values.md). A refusal instead
repeats whatever byte the incoming `0x0130` carried.

## Open items

UNKNOWN. A runtime write to `0x0134C3FC` or `0x0134C3FF` through a computed
address, a captured kind `1` record, and any live server handling.

## Reproduction

Check the digest. List references to `0x0075E670`, `0x00894090`, `0x0134C3FC`
and the five getter routines. Search the file for the little-endian addresses
of the four send routines and `.text` for `rel32` calls to them. Disassemble `0x00894AB0`, `0x00894BC0`,
`0x00896F70`, `0x00896090`, `0x00896260` and `0x00892550`. Read the cells
through the PE section table. Decode application `+0x08` and `+0x10` of each
c2s `0x012E` record in the two capture files.

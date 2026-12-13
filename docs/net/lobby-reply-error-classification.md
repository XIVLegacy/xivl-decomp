# Lobby reply errors and the name confirmation screen

This page follows an `s2c 0x0002` error reply to a character operation and
shows which of its fields the name confirmation screen displays. The name
request side is in
[draft world and registration requests](../input/sqwt-creation-menu-pointer.md#draft-world-and-registration-requests).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly and
cross references through the `ghidra` CLI supplied the instructions. Direct
mapped-PE reads supplied the table cells and RTTI names. Every statement here
is static.

## Error reply to the operation

The reply handler `0x00DAD8F0` acts while the operation state at `+0x10` is 2.
It sends reply opcode 2 to virtual slot 2 and other opcodes to slot 1.

For `.?AVCharaMakeOperation@LobbyClient@Network@Application@@`, table
`0x01127FD4`, slot 2 is `0x00DAD7B0`. It takes the application bytes at
subpacket `+0x10` and continues only when their first dword equals operation
`+0x0C`. It builds this error record and passes it to virtual `+8` of the
callback object at operation `+0x34`, then sets the state to 4.

| Record field | Source in the application bytes |
| --- | --- |
| `errorCode` at `+0x00` | dword at `+0x08` |
| `status` at `+0x04` | dword at `+0x0C` |
| message string | bytes from `+0x14` |
| `textId` at `+0x60` | u16 at `+0x10` |

`0x00DA44E0` and `0x00DA87C0` report a client timeout through the same
callback slot with `textId` 13001 and the string `TIMEOUT`.

## Callback classification

The callback object is
`.?AVRaptureLobbyCallback@Bootup@Menu@Main@Application@@`, table `0x01056A4C`,
whose slot 2 is `0x0088E5E0`. Let B be the BootupManager at callback `+0x68`.
The method first stores `0x1BC` at B `+0x1BAC`, then takes the first matching
case.

| Condition | Effect |
| --- | --- |
| `textId` 13002 and `errorCode` 1007 | stores `status` at B `+0x418C` |
| `errorCode` 1002 to 1006, or 3035 | stores `errorCode` at B `+0x1BB0` and raises no dialog |
| `textId` 13001, 13009, 13010 or 13011, `errorCode` 5003 | raises row 13100 |
| Same `textId` values, `errorCode` 1012 | raises row 13101 |
| Same `textId` values, other codes | raises row `textId` with the message string |
| `textId` 13002 to 13007 | raises row `textId` with arguments |
| Any other `textId` | raises row `textId` through `0x006A4340` |

The second case does not read `textId` or `status`. For rows 13002 to 13007
the arguments appear to be `errorCode` followed by `status`. That reading is
inferred and the argument builder `0x004D3AC0` was not traced.

## Name confirmation result

The name request is BootupManager update command 10. Its arm `0x006B0C90`
reads the update receiver S at B `+0x34`. Substate `0x1BC` at S `+0x1B78`,
which is B `+0x1BAC`, calls the request's stored callback at data `+0x64` with
the dword at S `+0x1B7C`, which is B `+0x1BB0`, ORed with `0x80000000`.
Substate `0x14D` calls it with zero.

Two name callbacks are registered for this request: `0x00866640`, from
`0x0086A220` and `0x00868DD0`, and `0x00889E60`, from `0x00889DE3`. On a
negative result each shows row 100275 (`0x187B3`) of `xtx/_text_ui` with the
low 31 bits of the result. The English row reads
`That name is not available. (Error Code: n)`. `0x00866640` shows nothing when
those bits are zero.

An error reply with `errorCode` 1003 therefore produces row 100275 with 1003.
The `_text_error` row named by its `textId` and its `status` are not displayed
on this screen.

The name request function `0x00866500` also rejects a bad length locally with
`xtx/_text_ui` rows 100465 and 100466.

## Not established

- Delivery and timing on a live client.
- What B `+0x1BB0` holds when substate `0x1BC` follows a reply outside the
  second case.
- The handling of the same fields by operations other than character creation.

## Reproduction

```text
ghidra disasm 0x00DAD8F0 -n 40
ghidra disasm 0x00DAD7B0 -n 90
ghidra disasm 0x0088E5E0 -n 180
ghidra disasm 0x006B0C90 -n 40
ghidra disasm 0x006B0DDE -n 12
ghidra disasm 0x00866640 -n 80
ghidra disasm 0x00889E60 -n 60
ghidra x-ref to 0x00866640
ghidra x-ref to 0x00889E60
```

Read the callback switch tables at `0x0088E858` and `0x0088E84C`, the two
virtual tables named above and command cell `0x006B2610`.

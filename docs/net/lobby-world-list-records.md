# Lobby world list and import list records

`s2c 0x0015` carries the world list and `s2c 0x0016` the name import list.
This page gives the fields the client reads from both, how chunks accumulate,
when the lists reach the menu and how the world list decides whether world
selection runs.

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. LLVM objdump 21.0.0
disassembly, Ghidra 12.1.4 decompilation and cross references through the
`ghidra` CLI and mapped PE reads supplied the observations. Every statement is
STATIC unless marked INFERRED or UNKNOWN. No client ran.

`C` is the LobbyClient and `B` is the BootupManager. Payload offsets count from
message `+0x10`. All integers are read little-endian.

## Receive arms

`ServiceLoginOperation` receive `0x00DAA9F0` handles `0x0015` at `0x00DAAA9A`
and `0x0016` at `0x00DAAB0D`. It calls the world parser `0x00DA6320` or the
import parser `0x00DA4C20` with `C` in ECX and the payload as the argument,
then returns 1. The arms log the labels `WLD_SEQ:` and `WLD_Count:`, or
`CHR_SEQ:` and `CHR_Count:`.

## Header

Both opcodes use the same header.

| Payload | Width | Client use |
| --- | ---: | --- |
| `+0x00` | u32 | Logged as the sequence. The parsers do not read it. |
| `+0x08` | u8 | Flags. With bits 1 to 7 all zero (`value & 0xFE` is 0) the list is cleared before the records are read. |
| `+0x09` | u8 | Record count for this chunk. |
| `+0x10` | | First record. |

The arms and parsers do not read `+0x04..+0x07` or `+0x0A..+0x0F`. The parsers
do not compare the count with a message length.

Each parser returns 1 when flag bit 0 is clear and 0 when it is set
(`0x00DA6495..0x00DA649D`, `0x00DA4D67..0x00DA4D6F`). Both receive arms
discard that value (`0x00DAAB07`, `0x00DAAB7A`). Bit 0 therefore has no effect
on either list. The clear test is at `0x00DA6327` and `0x00DA4C27`.

## World record

The stride is `0x50` bytes. The parser copies the whole record into the vector
at `C+0x1E0`.

| Record | Width | Use | Locator |
| --- | ---: | --- | --- |
| `+0x00` | u16 | World id. WorldSelection stores it in the character draft, and the status panel looks the name up by it. | `0x008674E0`, `0x008658F9` |
| `+0x02` | u8 | Duplicate key. | `0x00DA63BF`, `0x00DA641E` |
| `+0x03` | u8 | Bits `0x02`, `0x01` and `0x04` disable the row. | [row gates](../input/sqwt-creation-menu-pointer.md#world-rows) |
| `+0x04` | u32 | Sort key, and the value that selects the crowding mark. | `0x0088E024`, `0x0086CF81` |
| `+0x10` | up to `0x40` bytes | World name, NUL terminated. | `0x0086CCD4`, `0x00865946` |

There is no name offset or length field. The row fill builds the name string
with length -1 (the dword at `0x00F67298`), and the string constructor
`0x00447260` then scans for the NUL. A name that fills all `0x40` bytes has no
terminator inside its record, so the longest contained name is `0x3F` bytes.
The name encoding is UNKNOWN from these paths.

[World crowding marks](../resource/character-creation-camera-elements.md#world-crowding-marks)
calls `+0x02..+0x03` the list position word, with `+0x03` as its high byte. The
parser compares byte `+0x02` alone, and the menu does not order rows by it.

The consumers found for the delivered vector read no byte of `+0x06..+0x0F`.
They are the callers of the vector accessor `0x006A9F90` (`0x008674E0`,
`0x00867670`, `0x00867740`, `0x008689D0`, `0x0086CA20` and `0x0088C4C0`) and
the sort in `0x0088EAD0`. An access that reaches the records by another route
is not excluded.

The crowding thresholds are in
[world crowding marks](../resource/character-creation-camera-elements.md#world-crowding-marks)
and the three message rows for `+0x03` in
[world pick messages](../resource/character-select-restrictions.md#world-pick-messages).

## Import record

The stride is `0x28` bytes. The vector is at `C+0x1F0`.

| Record | Width | Use | Locator |
| --- | ---: | --- | --- |
| `+0x04` | u8 | Duplicate key. | `0x00DA4C8E`, `0x00DA4CEE` |
| `+0x08` | up to `0x20` bytes | NUL terminated text of one list item. | `0x0086C200` |

The only caller of the delivered-vector accessor `0x006A9FA0` is the
`NameSelectionLoader` fill `0x0086C200`, which reads `+0x08` alone. The
handling of that text is under
[character name entry](../input/character-name-entry.md). No use was found for
`+0x00..+0x03` or `+0x05..+0x07`.

## Accumulation

For each of the `count` records in a chunk, the parser compares the duplicate
key with every record already held in that list, including records from
earlier chunks and from the same chunk. On a match it drops the new record.
Otherwise it appends at the end. It does not update the held record. Two
worlds with the same byte `+0x02` therefore leave only the first, even when
their world ids differ.

The admitted list request `0x00DA58F0` empties both vectors and clears the
dword at `C+0x20` (`0x00DA5955..0x00DA5967`). A clearing `0x0015` chunk logs
`ClearWorldList`, empties the world vector and sets `C+0x20` to 1
(`0x00DA638D`), whatever its count. A continuation chunk, with any of flag
bits 1 to 7 set, appends and leaves `C+0x20` unchanged. A clearing `0x0016`
chunk empties the import vector and does not write `C+0x20`.

## Delivery and order

Neither list opcode delivers anything to the menu. Delivery is the call to
`0x00DA5030`, whose one direct caller is the `0x000D` arm at `0x00DAAA8D`. That
arm runs it when the character list parser returns 0, which its tail
`0x00DA79AA..0x00DA79AF` does for flag bit 0 set. The boot callback
`0x0088EAD0` then receives `C+0x20`, the character, world and import vectors
and one more argument, as traced under
[callback owner boundary](retainer-lobby-record-consumers.md#callback-owner-boundary).

INFERRED: a server has to send every `0x0015` and `0x0016` chunk before the
final `0x000D` chunk of the same request.

`0x0088EAD0` stores `C+0x20` at `B+0x41E8` (`0x0088EAF1`). It replaces the
import vector at `B+0x1C04` in arrival order (`0x0088EBB9`). It replaces the
world vector at `B+0x1C14` (`0x0088EC89`) and sorts it with `0x00890560`
(`0x0088ECFB`) using comparator `0x0088E020`. The comparator is an unsigned
less-than on record dword `+0x04`.

The rows are therefore in ascending order of dword `+0x04`, not of byte
`+0x02` or of the world id. Up to 32 records the sort takes the insertion sort
`0x008900B0`, which keeps arrival order between equal values. The order of
equal values in a longer list is UNKNOWN. Dword `+0x04` sets both the row
order and the crowding mark, so different values inside one
[crowding band](../resource/character-creation-camera-elements.md#world-crowding-marks)
order rows without changing their mark.

## World selection skip and error 50003

The predicate `0x006A8E10` is true when `B+0x41E8` is 0. The value comes from
`C+0x20`, so it records whether a clearing `0x0015` chunk arrived. It does not
record how many worlds are held.

| Lobby replies before the final `0x000D` | `B+0x41E8` | World vector | Result |
| --- | ---: | --- | --- |
| No `0x0015` | 0 | Empty | World selection is skipped. |
| Clearing `0x0015` with count 0 and no later record | 1 | Empty | Not skipped. An empty character slot pick raises 50003. |
| Clearing `0x0015` with records | 1 | Filled | Not skipped. |
| Only continuation `0x0015` chunks | 0 | Filled | World selection is skipped although worlds are held. |

The skip routes and the zero draft world are under
[standard creation phase destinations](../input/sqwt-creation-menu-pointer.md#standard-creation-phase-destinations).
The slot pick is at `0x0088C4C0`. When not skipped and the slot is empty, it
tests the world vector with `0x0088C7D0`, which is true for an absent or empty
vector, and raises `0xC353` (50003) at `0x0088C6DD`. The row flag gates that
precede this test are under
[pick and login](../resource/character-select-restrictions.md#pick-and-login).

With selection not skipped, the status panel `0x008689D0` also looks up the
draft world id through `0x008658B0`. When no record has that id it passes
15000 to `0x006A4340` (`0x00868D4B`).

## Reproduction

```text
ghidra decompile 0x00DAA9F0
ghidra decompile 0x0088EAD0
ghidra x-ref to 0x006a9f90
ghidra x-ref to 0x006a9fa0
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00DA6320 --stop-address=0x00DA64A6 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00DA4C20 --stop-address=0x00DA4D78 ffxivgame.exe
```

Ghidra had no function at either parser address, so LLVM objdump supplied both
bodies. Also disassemble `0x00DA5030..0x00DA50D6`, `0x00DA5917..0x00DA596C`,
`0x0088E020..0x0088E033`, `0x0088EB13..0x0088ECFB`, `0x008900B0..0x0089014D`
and `0x006A8E10..0x006A8E1C`, and read the dword at `0x00F67298` and the
strings at `0x01127BE8` and `0x0112831C..0x01128340`.

## Open

- The meaning of record bytes `+0x06..+0x0F` and of the other bits of `+0x03`.
- Which of flag bits 1 to 7 a retail server set on a continuation chunk, and
  how many records it placed in one chunk.
- The import record bytes the client does not read.

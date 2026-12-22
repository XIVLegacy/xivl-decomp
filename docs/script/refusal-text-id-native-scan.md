# Native search for command refusal text IDs

`ffxivgame.exe` was searched for code that supplies the `worldMaster` target,
range, casting and Battle Regimen text IDs 32510-32526, 32528-32543 and
32547-32550. No instruction or aligned data dword was found that supplies one
of them as a text ID. This is a negative result with the limits listed below.

The script side of the question is in
`xivl-client-scripts:docs/command-refusal-gates.md`.

## Input and method

Retail `ffxivgame.exe` 1.23b, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Claims are STATIC. No client ran.

1. A Python script searched the whole file for the four-byte little-endian
   form of each ID and mapped each match through the section table.
2. Capstone 5.0.7 decoded each function linearly from the entry that
   `ghidra function list` reported, for the listed size. It tested immediate
   operands and memory displacements from 32496 to 32560, ignoring
   displacements from `ESP` and `EBP`. 2273 functions stopped decoding before
   their listed size.
3. A byte search of `.text` looked for accumulator, immediate load, push and
   register operand forms with the `0x66` prefix and a two-byte ID. A search of
   the file looked for each ID as ASCII and UTF-16 text. Neither matched.

## Constants found in instructions

| Value | Instructions | Reading |
| --- | --- | --- |
| `0x7F00` (32512) | `push` at `0x00401909`, `0x00402250`, `0x00402A97`, `0x0041B82C` | Cursor resource argument of `USER32.dll` `LoadCursorA`, called through import slot `0x00F3E4BC` with a null instance. This is the standard arrow cursor |
| `0x7F00` | `and` or `test` at `0x007D4BE8`, `0x007D4C05`, `0x007D8C3F`, `0x007D8C46`, `0x007D8C62`, `0x00A684BC`, `0x00A684C6`, `0x00A684DA` | Bit mask |
| `0x7F24` (32548) | Indexed word loads at `0x00457A35`, `0x00457ABA`, `0x00457AD1`, `0x00457E9D`, `0x00457FFD` | Offset of a word array inside a structure |

No other ID appeared as an immediate or displacement.

## Byte matches that are not constants

The other four-byte matches in `.text` straddle instructions or data.

| Form | Containing instruction or address |
| --- | --- |
| `call` relative displacement | `0x0041B449`, `0x004343AE`, `0x004343BD`, `0x004A1E56`, `0x0053A3AE`, `0x006377F9`, `0x008EA99B`, `0x008EE83F`, `0x00B54618`, `0x00BF921C` |
| Store of `0x7F` to a stack slot | `0x0051D439`, `0x005D91D7`, `0x00D81B4B`, `0x00D90DBB` |
| Table of bit masks inside `.text` | `0x00D567CF` |

For example, `0x008EA99B` is a call to `0x008F28B0` whose displacement bytes
read as 32528.

No section other than `.text` holds a four-byte aligned dword equal to any of
the IDs.

## Limits

- A value computed at run time from a base outside 32496-32560 is not found.
- A value read from client data files or received from the server is not
  found.
- Linear decoding can miss instructions in functions that stopped early, in
  code outside the listed functions and in non-contiguous bodies. The raw
  four-byte search still covers 32-bit constants stored there.
- Unaligned four-byte matches, 19 in `.rdata` and 4 in `.data`, were not
  classified.
- Two-byte aligned matches, 157 in `.rdata`, 3 in `.data` and 23 in `.rsrc`,
  were not classified.
- Only `ffxivgame.exe` was searched.

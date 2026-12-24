# Lobby service account list

This page records what the client reads from lobby clientbound `0x000C`, how it
chooses a service account, and the fields of the serverbound records around it,
`0x0005` and `0x0003`.

## Binary and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Instructions were read with `ghidra disasm` on Ghidra 12.1.4
and `llvm-objdump` 21.0.0. Decompiled views were used to find routines. Record
extents come from `xivl-client-structs:manifests/structs.json` (`BCS-S-0377` and
`BCS-S-0379`).

Tiers: STATIC is read from instructions or data. INFERRED is a role or result
that the bytes do not state. UNKNOWN was not traced.

Offsets are in the application bytes, after the game message header. B is the
BootupManager. Command numbers are BootupManager update commands.

## Clientbound 0x000C

STATIC. The login operation's reply handler `0x00DA9EC0` passes the application
to the parser `0x00DA4B80` and then calls `0x00DA4F80`, which delivers the
result to the callback. The same handler has a separate arm for `0x01F5`, which
this page does not cover.

| Offset | Type | Client use |
| --- | --- | --- |
| `+0x00` | u32 | written to the log by the handler |
| `+0x08` | u8 | when bits 1 to 7 are all zero, the stored account list is cleared before the records are added |
| `+0x09` | u8 | record count |
| `+0x0A` | u8 | [region byte](#region-byte), kept at lobby client `+0x1C` |
| `+0x0B` | u8 | kept at lobby client `+0x1D`, no reader traced |
| `+0x10` | records of `0x48` bytes | account records |

The parser and the handler read nothing else. The count is one byte. It is not a
dword at `+0x09`.

| Record offset | Type | Client use |
| --- | --- | --- |
| `+0x00` | u32 | account id |
| `+0x04` | u8 | sent back in `0x0003` |
| `+0x08` | NUL terminated string | account name shown in AccountSelectionPhase |

`0x00DA4F80` sets the connection state to 5 and calls callback slot `+0x14`,
`0x0088E250`, with the list and the zero extended region byte.

## Region byte

STATIC. `0x0088E250` passes the byte to `0x004D73E0`, which calls `0x004B68D0`
on the startup options object. That stores the value at options `+0x24` and
calls the hook at options `+0x34`.

At startup `0x00402B30` sets the same field from `0x00405870`
(`0x00402DA4..0x00402DAC`) and then installs the hook `0x00405B10`
(`0x00402DB1..0x00402DB8`).

- `0x00405870` reads 5 bytes from `config.rgn` in the client's `My Games`
  folder and takes the last byte when it is below 6. Otherwise it reads the
  registry value `Region` under
  `HKEY_LOCAL_MACHINE\SOFTWARE\SquareEnix\FINAL FANTASY XIV`, or the `LATEST`
  product name. When that read fails, `0x00404F10` derives a value from 1 to 4
  from a Win32 locale identifier.
- `0x00405B10` writes `config.rgn` again: a zero byte, then a dword with the
  value in its high byte.

So the byte at `+0x0A` of every `0x000C` replaces the client's region and is
saved for later runs. The same field is the
[first dial argument](lobby-logout-return.md#dial-arguments), and the value 3
changes the language code that is sent for
[language dword 1](../resource/sqwt-form-locale-resolution.md#the-language-token),
`en`.

INFERRED: the field is a region number. The meaning of each value is UNKNOWN.

## Account choice

STATIC. `0x0088E250` copies the records to B `+0x1BE4` and sets byte B
`+0x1C24`. In BootupManager mode 1 with a nonzero remembered account id, it
selects the record whose id equals that id and otherwise record 0. While byte B
`+0x1C25` is set it stops there.

| Records | Remembered id | Result |
| --- | --- | --- |
| 1 | zero | command `0x23` with the record's id, then `0x2F` |
| 0, or 2 or more | zero | command `0x16`, then command `0x1E` with `{4, 0}`, AccountSelectionPhase |
| 1 or more | nonzero | command `0x16`, then `0x23` with the chosen record's id, then `0x2F` |
| 0 | nonzero | reads an empty list and reaches the CRT invalid parameter call `0x009D22B4` |

The remembered id is set when command `0x23` completes and cleared on the way to
TitlePhase ([return to the lobby](lobby-logout-return.md#where-the-return-lands)).

## AccountSelectionPhase

STATIC. Phase selector 4 builds it (arm `0x006AF4EB`, constructor `0x0088C810`,
form `\system\bootup\AccountSelectionPhase.form`). `0x0088CC50` binds eight
entries, `ListBox_Account1` to `ListBox_Account8`, each with `Button_List` and
`TextBlock_List_Account`. `0x0088CAA0` shows one entry per record, with the
string at record `+0x08`, and hides the rest. Its loop stops after eight
entries (`0x0088CBD3`), so records past the eighth are not shown.

The click handler `0x0088C9F0` takes the record at the button's index. When the
configuration value at section 2, key 9 is nonzero it queues command `0x23`
with the record's id and then `0x2F`. When it is zero it queues command `0x1E`
with `{5, 0}` and sends no service login. The value's meaning and retail setting
are UNKNOWN.

## Serverbound 0x0005

STATIC. The builder `0x00DA9880` clears `0x90` application bytes and writes:

| Offset | Type | Value |
| --- | --- | --- |
| `+0x00` | u32 | operation sequence |
| `+0x08` | u16 | 0 |
| `+0x0A` | u16 | `0x006E` |
| `+0x0C` | u16 | `0x1347` |
| `+0x10` | char[64] | session text, the [launch `SESSION_ID`](lobby-launch-argument.md) |
| `+0x50` | char[32] | game version text |
| `+0x70` | char[32] | executable identity text |

The two halfwords `0x006E` and `0x1347` are constants in the builder. Their
meaning is UNKNOWN.

The game version text is options `+0xF0` (`0x004B69B0`), which `0x006A9D00`
copies. TitlePhase shows the same field as its
[game version label](../resource/title-version-labels.md#labels).

The executable identity text is options `+0x33C` (`0x004B6AF0`). Startup fills
it with `0x004B6AE0` from `0x0044F2B0` (`0x00402BF2..0x00402C0A`), which passes
the running module's path to `0x0044EF10`. That routine reads the file's
embedded signature. It joins text from the signer certificate, the signed
attribute `1.2.840.113549.1.9.4` when present and the file's `PrivateBuild`
string with `-`. The copy into the record stops at 32 bytes.

## Serverbound 0x0003

STATIC. Command `0x23` looks up the chosen id in the stored list (`0x006AC670`,
15001 with 1005 when absent) and calls `0x004DFB20` with the record byte
`+0x04`, the id and the callback. The builder `0x00DAA070` writes:

| Offset | Type | Value |
| --- | --- | --- |
| `+0x00` | u32 | operation sequence |
| `+0x08` | u8 | record byte `+0x04` |
| `+0x09` | u8 | `0x11` |
| `+0x0C` | u32 | account id |

## Not established

- What a retail server sent at `0x000C` `+0x0A` and `+0x0B`.
- The meaning of each region value and of record byte `+0x04`.
- The maximum length the client accepts for the account name and its encoding.
- Whether a second `0x000C` page reaches the same login operation. The handler
  delivers the callbacks after each page it parses.
- How a player reaches a record past the eighth.
- The meaning of commands `0x16` and `0x2F`.

## Reproduction

```text
ghidra disasm 0x00DA9EC0 -n 90
ghidra disasm 0x00DA4B80 -n 60
ghidra disasm 0x00DA4F80 -n 50
llvm-objdump -d --start-address=0x88E250 --stop-address=0x88E440 ffxivgame.exe
ghidra disasm 0x004B68D0 -n 10
ghidra disasm 0x00405870 -n 160
ghidra disasm 0x00405B10 -n 100
ghidra disasm 0x0088CC50 -n 160
llvm-objdump -d --start-address=0x88CAA0 --stop-address=0x88CBF0 ffxivgame.exe
llvm-objdump -d --start-address=0x88C9F0 --stop-address=0x88CA98 ffxivgame.exe
llvm-objdump -d --start-address=0xDA9880 --stop-address=0xDA99A0 ffxivgame.exe
llvm-objdump -d --start-address=0xDA55C0 --stop-address=0xDA58A0 ffxivgame.exe
ghidra disasm 0x0044EF10 -n 300
ghidra disasm 0x00DAA070 -n 80
```

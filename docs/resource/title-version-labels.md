# Title version labels

This page records the version files that the client reads and how the title
screen composes its three version labels. It continues the title setup on the
[bootup phase owners](bootup-phase-owners.md) page.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The `ghidra` CLI supplied decompilation,
disassembly and cross references. String rows were decoded from the installed
English `xtx/_text_ui` sheet. No client ran. Tiers are STATIC and INFERRED.

## Version files

STATIC. `0x004BAFC0` reads three files and stores each string on the object it
receives.

| File | Field | Value when the file does not open |
| --- | ---: | --- |
| `/patch.ver` | `+0x48` | `1.17` |
| `/boot.ver` | `+0x9C` | `0000.00.00.0000` |
| `/game.ver` | `+0xF0` | `0000.00.00.0000` |

The read goes through `0x009D26C2` with a `0x2000` byte buffer. When a file
opens and the read supplies nothing, the field is not written. The getters are
`0x004B6990`, `0x004B69A0` and `0x004B69B0`.

## Labels

STATIC. `TitlePhase` slot 4 `0x00886900` writes `Label_Ver_0` to `Label_Ver_2`
(phase `+0x39C`, `+0x3A0` and `+0x3A4`).

| Label | Row and English format | Value |
| --- | --- | --- |
| `Label_Ver_0` | 100111 `Patch Version : {0}` | `patch.ver`, with `(LATEST)` appended when the byte that `0x004B6910` returns (`+0x31`) is nonzero |
| `Label_Ver_1` | 100105 `Boot Version: {0}` | `boot.ver`, then in parentheses the `PrivateBuild` string of `ffxivboot.exe` |
| `Label_Ver_2` | 100106 `Game Version: {0}` | `game.ver`, then in parentheses the `PrivateBuild` string of the running executable |

`{0}` stands for the string parameter token of the row. The concatenation
helper is `0x0044AB90`.

`0x0044ED10` reads `\StringFileInfo\<language><codepage>\PrivateBuild` from a
file version resource and leaves the result empty when the resource or value is
absent. `0x0044F330` builds the `ffxivboot.exe` path in the directory of the
running module, and `0x0044EE90` supplies the running module path.

## Open items

- What sets byte `+0x31`.
- The `PrivateBuild` values of the retail executables.

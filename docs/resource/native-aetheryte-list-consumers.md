# Native aetheryte list consumers

Two native classes in retail 1.23b carry aetheryte id constants. The native
`AetheryteListWidget` fills its list from a built-in id table with random
numbers, so it is not a source of retail costs. `MapMenuSelectPiece` loads
`aetheryte_2Dmap` over a fixed id range per region.

Script behavior is in
`xivl-client-scripts:docs/aetheryte-teleport-client-inputs.md`, and sheet
columns are in `xivl-client-data:docs/aetheryte-sheet-columns.md`.

## Binary and method

`ffxivgame.exe`, image base `0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Control flow is read from Ghidra decompilation. Immediates
and call targets were checked in the disassembly, and strings in the PE bytes.

## AetheryteListWidget

`xivl-client-structs:manifests/native_widget_factory_kinds.json` records
factory kind `0x5C`, constructor `0x005299B0` and form
`\widget_c\AetheryteListWidget.form`. In `config/ffxivgame.vtable_slots.jsonl`,
the `AetheryteListWidget` vtable at `0x00F9D924` holds `0x005251D0` in slot 4.
The selection handler below is the pointer at `0x00F9D95C` (slot 14).

| Address | Observation |
| --- | --- |
| `0x005251D0` | Binds controls from a pointer table at `0x0126A9A0`, including `ListBox_RegionList`, `ListBox_AetheryteList`, `TextBlock_AnimaValue`, `XmlData_Region` and `XmlData_Aetheryte`. It ends by passing a mode 0 record with value 0 to `0x00521F60`. |
| `0x00521D00` | Appends a row for each positive id in the operand record. `AetheryteName` is text 211 (`0xD3`) with the id, `Cost` is the parallel value and `CostVisibility` is written as 2. With no row it adds one with text 10304 (`0x2840`). |
| `0x00521F60` | Stores the first word of the operand record as the mode at `+0x244`. Mode 0 shows the region view with the second word as the anima value. Any other mode fills the destination rows through `0x00521D00`. |
| `0x005254A0` | Selection handler that passes the selected index to `0x00522030`. For the destination list it does so only when the value read for that index is positive. |
| `0x00522030` | In mode 0 it builds a local table of 22 ids, draws a count from 0 to 7, then draws that many ids from the table, each with a value from 1 to 10, and submits them as a destination record. In mode 1 it submits a mode 0 record with a value from 1 to 100. It calls `0x009D576E`, which Ghidra names `_rand`. |

The 22 immediates are `1280002`-`1280006`, `1280032`-`1280036`,
`1280062`-`1280066`, `1280092`-`1280096`, `1280121` and `1280122`
(`0x00522075`-`0x0052211D`).

INFERRED: this is placeholder population for the native form, because neither
the destinations nor the costs depend on player or server state on this path.
The row writer sets no `AetheryteID` property, which the script widgets use to
act on a selection. Ghidra reports no direct caller of `0x00521F60` other than
`0x005251D0` and `0x00522030`.

Whether retail 1.23b ever creates this native class is not established. The
script-created widget of the same name is a separate route, and this page does
not connect the two.

## MapMenuSelectPiece region loop

`0x00523200` is slot 2 of the `MapMenuSelectPiece` vtable at `0x00F9D5E0`
(`config/ffxivgame.vtable_slots.jsonl`). It loads the sheet named at
`0x0126ADC8`, `aetheryte_2Dmap`. The name table entry that follows the pointer
to it is `mapNavi_data`.

It reads a region value at `+0x260` of the object at `this+8`, replaces
`0xCA`-`0xCD` with `0x65`-`0x68`, and requests every row in an inclusive id
range:

| Value | Ids | Immediates at |
| ---: | --- | --- |
| 101 | `1280001`-`1280023` | `0x00523300`, `0x00523308` |
| 102 | `1280091`-`1280116` | `0x00523336`, `0x0052333E` |
| 103 | `1280061`-`1280087` | `0x00523312`, `0x0052331A` |
| 104 | `1280031`-`1280056` | `0x00523324`, `0x0052332C` |
| 105 | `1280121`-`1280124` | `0x00523348`, `0x00523350` |

Reading `+0x260` as a region id is INFERRED from the values. The ranges match
the script's mode-false ranges except that region 105 ends at `1280124` here
and at `1280125` in the script.

Whether retail 1.23b reaches this method is not established.

## What is not established

- No reader of `aetheryte` sheet columns was located in native code. An ASCII
  string search found no standalone `aetheryte` string, and a numeric search
  is not complete evidence of absence.
- No anima cost formula, unlock rule or teleport acceptance rule follows from
  these functions.

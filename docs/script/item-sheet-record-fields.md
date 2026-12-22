# Item sheet fields of the item record

The `_item` row loader `0x006DFB50` fills the static data object at item
record `+0x28`. It takes columns 0 to 3, and column 4 only when the sheet's
column bound exceeds 4. The installed `_item` definition has four columns, so
under that definition the value behind `_getKind` is 0 on this route
(`INFERRED` that the running client registers this definition).

This page covers the field copy, the column bound test and what a failed row
lookup means. The loader's place in item creation, the class and family from
column 0 and the maximum stack from column 1 are in
[virtual-item creation](virtual-item-creation.md). The natives that read the
record are in the
[item contracts](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/item-native-contract.md#item-record-fields).

## Evidence identity

Input: retail `ffxivgame.exe`, version `2012.09.19.0001`, x86 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Listings and decompiled output come from the `ghidra` CLI
on Ghidra 12.1.4, read only. The sheet vftable cells were read from the
file-backed PE data.

`STATIC` is read from instructions or data of the executable. `MEASURED` is
read from installed client data. `INFERRED` marks a step those reads do not
state.

## Columns stored

STATIC. After the row is admitted, the loader builds a temporary data object
with `0x006DD700`, reads the row through fixed-width readers and copies the
object into the item with `0x006DF7E0`.

| Column | Reader | Width read | Read site | Data offset | Item offset | Constructor value | Lua reader |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | `0x0078E360` | string pointer | `0x006DFC90` | `+0x00` (class name), `+0x5C` (family) | `+0x28`, `+0x84` | empty string, -1 | see [held item script class](virtual-item-creation.md#held-item-script-class) |
| 1 | `0x0078E320` | dword | `0x006DFD1E` | `+0x54` | `+0x7C` | 0 | `_getMaxStack`, `_isStackable` |
| 2 | `0x0078E280` | byte | `0x006DFD30` | `+0x60` | `+0x88` | 0 | `_isRare` |
| 3 | `0x0078E280` | byte | `0x006DFD41` | `+0x61` | `+0x89` | 0 | `_isLocking`, `_getLockingInfo`, key `0xFF` only |
| 4 | `0x0078E320` | dword | `0x006DFD61` | `+0x58` | `+0x80` | 0 | `_getKind` |

- The constructor stores are at `0x006DD736..0x006DD742`. The class string is
  built by `0x00445CF0` at `0x006DD728`.
- The copy stores are at `0x006DF7ED..0x006DF810`. The copy adds `0x28` to the
  item pointer, so data offset `+N` lands at item offset `+0x28+N`.
- The item record constructor `0x006DF580` calls `0x006DD700` on the same
  subobject (`0x006DF5E2..0x006DF5E5`), so a new record starts with the
  constructor values.
- The loader reads no column above 4.

The readers do not look at the declared column type. `0x0078E280` returns the
first byte of the cell slot (`0x0078E295`) and `0x0078E320` returns the whole
dword. The byte is stored as read, with no normalization in the loader.

The
[binding map contracts](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/binding-map-native-contract.md)
record that no script descriptor reaches the `ItemBase` registration of
`_getKind`. The loader route above is one writer of the dword that it reads.

## The column 4 test

STATIC. Before column 4, the loader calls sheet vftable slot 17, offset
`+0x44` (`0x006DFD4D..0x006DFD54`). The loader gets the sheet from the manager
in its second argument. Both direct callers pass the result of `0x0075F5A0`
there (`0x006E2D5E`, `0x006EF98A`), which the
[spreadsheet contracts](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/spreadsheet-native-contract.md#sheet-state)
identify as the `ExcelModule` that returns `ExcelSheet` objects. On
`ExcelSheet` (vftable `0x0110C6D4`) that slot is `0x00CAF380`, which returns
the byte at sheet `+0x09` zero-extended. The same contracts identify it as the
column id bound, the definition's `column_max` attribute.

`CMP EAX,4` and `JLE` at `0x006DFD56..0x006DFD59` skip the read when the bound
is 4 or less and store 0 at data `+0x58` (`0x006DFD6F`). The test is on the
definition's column id bound. It is not a test of the length of the row, and it
does not ask whether column id 4 is listed in the definition. Sheet slot 16
(`0x00CAF360`) answers that second question and the loader does not call it.

Columns 0 to 3 have no corresponding test.

## Installed definition

MEASURED. The definition of `_item` is resource `0x0103020E`, as listed in
`xivl-client-data:manifests/sheet_inventory.csv`. The installed file
`data/01/03/02/0E.DAT` has 4941 bytes and SHA-256
`b82ec119d2c641f2900f714819c1932dfbb770c201d91fdfb0251837e3b17ab3`. Decoded
with `decode_document` of `xivl-tools:tools/research/census_sheet_stack.py`,
it declares `mode="client"`, `column_max="4"`, `column_count="4"`,
`cache="-1"` and `type="none"`.

| Column id | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| `type` | `str` | `s32` | `bool` | `bool` |

Under this definition the column 4 read is skipped and data `+0x58` is 0
(`INFERRED`, as above).

An `_item.csv` export whose SHA-256 begins `F41DBA38` matches the
`_item.csv` row of `xivl-client-data:manifests/tables.json`. It has 8403 data
rows. Column 2 is true in 966 of them, column 3 in 2017 and both in 803.

That column 2 is the rare flag is `INFERRED` from the name `_isRare`. The
meaning of column 3 is not named by the sheet. Its one traced Lua use is the
key `0xFF` case of the
[lock and dealing queries](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/item-native-contract.md#lock-and-dealing-queries).

## Unresolved rows

STATIC. The loader returns a bool. The
[first-stage lookup](virtual-item-creation.md#first-stage-lookup) lists its
three false routes: no sheet, a busy sheet (slot 1) and a null row (slot 6).
None of them reaches the copy or writes a default, so the item keeps the field
values it had before the call.

A false result does not by itself mean that the row does not exist. The
[sheet classes record](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/achievement-sheet-loader.md#manager-sheet-cache-and-row-classes)
gives slot 1 as busy while any block of the sheet has an outstanding request.
It also gives the cache mode 1 route. A negative `cache` value becomes 10, and
with `type="none"` this selects mode 1. In that mode slot 6, `0x00CAF760`,
jumps to `0x00CAF6B0` (`0x00CAF760..0x00CAF764`, `0x00CAF7A9`). That routine
returns a cached row only when its ready test passes
(`0x00CAF6CA..0x00CAF6E3`) and returns null for a cached row that is not ready.
For an uncached id it requests the row from the block that holds it and returns
null on the same call (`0x00CAF72C..0x00CAF757`). For an id that no block
holds, the block walk ends and returns null. That `_item` takes this route is
`INFERRED` from its installed attributes and definition registration.

The direct callers of the loader are `0x006E2D67` and `0x006EF997`. The first
is the retried [first-stage query](virtual-item-creation.md#first-stage-sheet-loader-state).
At the second, a false result skips the removal of the request
(`0x006EF9A5` to `0x006EFA56`). That the worker tries it again on a later pass
is `INFERRED`. No attempt limit or failed state was seen in these two paths.

## Short rows

STATIC. The row entry decoder `0x00C9A6A0` receives a data pointer and no
length. It loops over the physical column count at sheet `+0x0A`, advances the
pointer by the width of each declared type and writes a four byte slot for
each column. It then sets the ready byte. The response routine `0x00CC3240`
passes only the data pointer and the sheet to the entry constructor
`0x00C9A810`, which calls the decoder. No per-row length check was seen in the
decoder or the response routine.

The cell accessor `0x00C9A480` maps a column id through the byte map at sheet
`+0x14` and returns the matching slot with no bound or presence test
(`0x00C9A480..0x00C9A494`). The
[sheet column map](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/achievement-sheet-loader.md#column-numbers)
is first filled with `0xFF`. The loader therefore relies on the definition to
carry column ids 0 to 3. A definition with a bound above 4 that did not list
id 4 would send the column 4 read to the unmapped marker `0xFF`. The installed
definition does not reach that case.

## Not established

- The meaning and values of `_getKind` for items. No column supplies them
  under the installed definition, and other writers of item `+0x80`, `+0x88`
  or `+0x89` outside `0x006DF580` and `0x006DF7E0` were not searched
  exhaustively.
- The run-time result for a row that is stored shorter than its columns, or for
  an id inside a block whose enable ranges leave it out. Neither was run.
- Whether any layer before `0x00CC3240` checks a row's length against the
  offset array.
- Whether later calls change the `_item` sheet's cache mode.
- The name of column 3 and what a server or script intends by it.

## Reproduction

```text
ghidra disasm 0x006DFB50 -n 200
ghidra disasm 0x006DD700 -n 30
ghidra disasm 0x006DF7E0 -n 22
ghidra decompile 0x006DF580
ghidra decompile 0x00CAF380
ghidra disasm 0x00CAF360 -n 6
ghidra disasm 0x00CAF760 -n 30
ghidra disasm 0x00CAF6B0 -n 62
ghidra disasm 0x006E2D5E -n 4
ghidra disasm 0x006EF97D -n 12
ghidra decompile 0x00C9A6A0
ghidra decompile 0x00CC3240
ghidra disasm 0x00C9A480 -n 8
ghidra x-ref to 0x006DFB50
ghidra x-ref to 0x006DF7E0
```

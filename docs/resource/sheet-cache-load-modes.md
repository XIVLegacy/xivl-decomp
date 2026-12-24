# Sheet cache load modes and eviction

An `ExcelSheet` picks a row cache from the `cache` and `type` attributes of
its definition. This page records that choice, the two eviction rules, the
handling of an offset file whose size disagrees with the declared row count,
and what a repeated sheet name or a language change does. The lookup itself is
in [LogControl ordinary text lookup](logcontrol-text-lookup.md). The pending row
request and the column map are in
[Item sheet record fields](../script/item-sheet-record-fields.md).

This page does not establish load timing, any live cache content or the
behaviour with malformed sheet files.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | `objdump` disassembly, vtable reads and a pass over the installed definitions |

All addresses are VA. This was static analysis, without client execution.
STATIC marks instruction and data reads and INFERRED marks a join.

## SC-01: Mode selection

Constructor `0x00CB04B0` converts `cache` with `0x004555A0`
([RT-10](rich-text-sheet-and-case-handlers.md#rt-10-text-to-integer-conversion))
and replaces a negative value with 10. It stores the mode byte at sheet `+0x08`
(`0x00CB05CF..0x00CB062E`). STATIC.

| Attributes | Mode byte | Cache class (vtable) |
| --- | ---: | --- |
| `cache` 0, any type | 0 | `CacheAll` (`0x0110C670`) |
| type `all` | 0 | `CacheAll` |
| type `list` | 2 | `CacheList` (`0x0110C638`) |
| any other type | 1 | `CacheMap` (`0x0110C698`) |

`0x00CB0140` builds the object and keeps the cache value at sheet `+0x3C`.
Mode 0 preloads each file, offsets first and then the whole data. A nonzero
module row limit changes a mode 0 sheet with more rows into mode 1 with
capacity `0x100` (`0x00CB02C2..0x00CB02EC`). Both initializing callers,
`0x004B358F` and `0x004E9EBC`, pass a limit of 0. STATIC.

Installed data observation: most definitions preload whole. Smaller sets ask
for per row caching, among them `xtx/displayName` with a `map` capacity of
100 and `_textCommand_help` with a `list` capacity of 10.

## SC-02: Eviction

`CacheList` is least recently used. A get moves the entry to the front and
takes a reference (`0x00CB15C0`). An insert at or above capacity removes the
least recent entry that has no reference, and the list grows when there is none
(`0x00CB1270`). STATIC.

`CacheMap` has a soft capacity. Its sweep `0x00CB1D50` runs only while the
size exceeds the capacity. It removes unreferenced entries older than 30
seconds, up to 10 in a pass, and relaxes the age by 10 seconds when none
qualify. The entry time is written at insert (`0x00CB1D0D`) and at release
(`0x00CA29B0`), not at a get. STATIC.

`CacheAll` rows are not swept. The sweep is reached through module virtual
`+0x18` (`0x00C98160`) and sheet virtual `+0x48` (`0x00CAF190`). The
Rapture update calls the module routine at `0x004B3CBC`
([time snapshot refresh](rich-text-sheet-and-case-handlers.md#time-snapshot-refresh)).
STATIC.

## SC-03: Offset count and row selection

When the size of an offset file divided by 4 differs from the declared row
count, the file object replaces both the count and the end row
(`0x00CC3850..0x00CC388C`). On a preload sheet that branch also sets the sheet
cache value to 0. STATIC. No monotonic check of the offsets and no cross check
against the enable file was seen.

Preload `0x00CC30C0` does not consult the enable ranges to select rows. A
file with an offset table takes its rows from the slots with a nonzero span. A
file without one and with a positive row size (sheet `+0x18`) builds every row
at that fixed stride (`0x00CC31A8..0x00CC320A`). STATIC.

A per row read (`0x00CC2790`, `0x00CC3730`) refuses a row outside the enable
ranges. An offset table keeps one entry for each enabled row, in one of two
forms (`0x00CC38B9..0x00CC390A`).

| Row size | Entry | Bytes read |
| --- | --- | --- |
| Positive | Offset value divided by the row size, u8 or u16 | One row, from the previous entry times the row size |
| Otherwise | Offset value, u8, u16 or u32 | From the previous entry to this one |

The first entry has a start of 0. A file with no offset table and a positive
row size reads one row at `(row - first) * size`
(`0x00CC28E5..0x00CC290D`). STATIC.

## SC-04: Default column

The lookup column `0xFF` reads the sheet default, which `[SHEET|DEF;N]` can
override
([default column configuration](logcontrol-text-lookup.md#default-column-configuration)).
Installed data observation: these definitions name a default other than the
first declared index.

| Sheet | Language | Default | First index |
| --- | --- | ---: | ---: |
| `xtx/_fixedPhrase` | ja, en, de, fr, chs | 2, 4, 6, 8, 10 | 0 |
| `xtx/status` | en | 3 | 2 |
| `xtx/status` | chs | 67 | 24 |
| `_movie` | chs | 6 | 4 |

## SC-05: Repeated names and language change

Registration destroys an existing sheet object of the same name and stores the
new one in its place (`0x00C98721..0x00C98782`), so the later definition wins.
A language change destroys every sheet and reloads the master document
(`0x00C983E0`). STATIC.

The registration filters on `mode` and `lang` are recorded in
[player movement command origin](../input/player-movement-command-origin.md).
`xtx/_text_error` has two definitions, `0x0B45008E` under the game master
and `0x27950003` under the boot master. A module loads one of the two masters,
so they do not collide. INFERRED from the master selection that page records.

## Reproduction bounds

| Purpose | Ranges and data |
| --- | --- |
| Mode selection | `0x00CB05BF..0x00CB062E`, `0x00CB0140..0x00CB02F0` |
| Caches | vtables `0x0110C638`, `0x0110C670`, `0x0110C698`, `0x00CB1270`, `0x00CB15C0`, `0x00CB1C90..0x00CB1F40`, `0x00CA29B0` |
| Files | `0x00CC3330`, `0x00CC3850..0x00CC390A`, `0x00CC2930..0x00CC2D21`, `0x00CC30C0..0x00CC320A`, `0x00CC2790..0x00CC290D`, `0x00CC3730` |
| Registration | `0x00C98721..0x00C98782`, `0x00C983E0` |

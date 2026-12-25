# Item search price and history request kind code

The `0x01D9` price request and the `0x01DA` history request carry, at
`P+0x04`, element `+0xC` of the selected item. That dword is the item's
`itemData` column 40 value, the item kind code. The client reads it from its own
item sheet. It does not come from a server reply.

## Binary and method

STATIC. Retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Observations come from x86-32 disassembly with `llvm-objdump` and
string and table reads of the same file. Addresses are VAs. `W` is the
`ItemSearchListWidget` object. No capture or live execution is cited.

Payload offsets and request pairing are on
[item search request and reply layouts](item-search-exchange.md). The kind code
also appears at `P+0x08` of the `0x01D8` list request, as described on
[item search districts and kinds](item-search-market-districts.md#district-and-kind-lists).

## Item sheet loader of the list widget

The sub-object `S = W+0x8D8` loads sheet rows for each listed item. The call at
`0x005136CC` initializes it. `0x004EDB60` registers six sheet names in this
order.

| Slot | Sheet |
| ---: | --- |
| 0 | `_item` |
| 1 | `itemData` |
| 2 | `equipment` |
| 3 | `weapon` |
| 4 | `armor` |
| 5 | `accessory` |

`0x00525630` queues the item ID for slot 0, then slot 1, and further slots
according to the item ID range. The load callback `0x005012D0` fills one record
of `0x10C` bytes per item. Its jump table at `0x00501898` is indexed by the row
stage at manager `+0x53C` (`0x0050130E`, `0x0050132A`), not by the sheet slot of
the delivered row. Stages 0 to 3 agree with slots 0 to 3, but an `armor` row is
read in stage 3 and an `accessory` row in stage 4. See the
[row callback](../script/native-dialog-and-bonus-widgets.md#row-callback).

The stage 1 branch at `0x0050136A` reads columns through `0x004F73C0`, which
returns an integer for a column index. It stores the following two values,
among others.

| Record offset | `itemData` column |
| --- | ---: |
| `+0x08` | 40 |
| `+0x0C` | 36 |

The record's first dword is the item ID.

## Copy into the list element

The per-frame step `0x00515F50` passes each completed record and its row number
to the widget's item callback, slot 1 of the vtable installed at `W+0x234`
(`0x00503750`, a thunk to `0x004FA180`).

`0x004FA180` indexes the element vector at `W+0xE18` by that row number.

| Element offset | Source | Item row property |
| --- | --- | --- |
| `+0x08` | record `+0x0C`, column 36 | `IconId` |
| `+0x0C` | record `+0x08`, column 40 | none seen in this function |

## Request values

| Request | `P+0x04` | `P+0x08` |
| --- | --- | --- |
| `0x01D9` price | kind code of the selected item | item ID |
| `0x01DA` history | kind code of the selected item | item ID |

INFERRED: the value is determined by the item ID, so a server that holds the
item table can derive it and need not rely on the request field.

## Not established

- What a server did with the kind code.
- The meaning of the values of columns 36 and 40 beyond the uses above and on
  the linked pages.
- The value sent if a request were made before the item's `itemData` record had
  loaded.

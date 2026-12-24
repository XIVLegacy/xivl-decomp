# Item search districts, kinds and purchase checks

The native item search browses the market ward districts of one city, then the
item kinds of one district, then items. This page records where the request
values of `ItemSearchListWidget` come from, what the client indexes with reply
values, and the local checks around a direct purchase. Payload offsets and the
request and reply pairing are on
[item search request and reply layouts](item-search-exchange.md).

## Binary and method

STATIC. Retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Observations come from x86-32 disassembly with GNU objdump and
from table and string reads of the same file. Addresses are VAs. `W` is the
`ItemSearchListWidget` object. No capture or live execution is cited.

## The native widget behind the Lua wait

`0x0052A540` installs vtable `0x00F9E66C`, which RTTI names
`ItemSearchListWidget`, and loads `\widget\ItemSearchWidget.form`. It is the
constructor that the
[`_waitForItemSearchWidget`](https://github.com/XIVLegacy/xivl-client-structs/blob/80da5de3b63b95a10411d7cd9220cde2a03fad1f/docs/desktop-state-native-contract.md#item-search-widget-wait)
native reaches. The wait is on this C++ widget object. Whether its form loads
the Lua `widget/ask/itemsearchwidget` is not established.

## City selector

`0x0051A530` reads the dword at `+0x94`, or at `+0xAC` when that is zero, of the
object returned by `0x004D7390`, maps it and stores it at `W+0x1220`.

| Input | Stored | `marketItem` name column |
| --- | ---: | ---: |
| 101 or 202 | 202 | 26, Limsa Lominsa |
| 103 or 204 | 204 | 27, Gridania |
| 104 or 205 | 205 | 28, Ul'dah |
| other | unchanged | 0 |

The name column choice is in the load callback `0x004F8220`. Columns 26-28
hold the ward name keys of the three cities
(`xivl-client-data:docs/market-item-columns.md`), and 202, 204 and 205 are the
region values of the
[ward district names](../actor/retainer-ward-districts.md). INFERRED: the
input is the current region. `W+0x1220` is `P+0x00` of the `0x01D8`, `0x01DF`,
`0x01D9` and `0x01DA` requests.

## District and kind lists

The sheet-load callback `0x004F8220` fills the lists according to the state
dword `W+0x1214`.

| Step | Client operation |
| --- | --- |
| Districts requested, state 1 | loads `marketItem` rows 1 through 19 (`0x0051B730`) |
| Districts loaded, state 2 | stores the city name column of each row at `W+0x378 + 4*i`, i = 0..18, and lists the names with text ID `0x296C` |
| Selection | stores the list index at `W+0x1224` |
| Kinds requested, state 3 | loads `marketItem` row `W+0x1224 + 1` (`0x0051B8F0`) |
| Kinds loaded, state 4 | copies columns 0 through 23 to `W+0xE28 + 4*i`, stopping at the first zero, and lists each with text ID `0x296D` |
| Same callback | copies column 24 to `W+0x1234` and column 25 to `W+0x1238` |
| Selection | stores the list index at `W+0x1228` |

Row 20 is never loaded, so the search offers 19 districts.

The `0x01D8` request therefore carries the following values.

| Offset | Value |
| --- | --- |
| `P+0x00` | city selector, 202, 204 or 205 |
| `P+0x04` | district index 0..18, `marketItem` row minus one |
| `P+0x08` | item kind code of the selected entry, the `itemData` column 40 value |
| `P+0x0C` | column 25, upper item level of the district row |
| `P+0x10` | column 24, lower item level of the district row |

Only rows 7, 8 and 9 hold level bounds other than 1-255 in columns 24 and 25
(1-20, 21-40 and 41-255).

## Text search

The input handler `0x0052C3E0`, reached from vtable slots 11 (`0x0052C5A0`) and
29 (`0x0052C5C0`), does nothing for an empty input. Otherwise it fills
`W+0x1348` from the input through slot 2 of the object returned by
`0x004D74E0` and writes state 5. What that slot does to the text was not
traced.
State 5 (`0x0051A690`) chooses the `0x01DF` sender when that string is
nonempty. The request carries no district, kind or level value. `P+0x04..0x13`
is zero.

`P+0x14` of `0x01DF` is the dword at `+0x20` of the object at `+0x4F4` of the
widget's owner (`0x004D73B0`, `0x004B68A0`). INFERRED: it is the
[client language dword](../resource/sqwt-form-locale-resolution.md#the-language-token)
(0 `ja`, 1 `en`, 2 `de`, 3 `fr`, 4 `chs`, 5 `cht`).

## Values the client takes from replies

- The second array of the `0x01D8` reply, element `+0x4`, is written to the
  `Count` property of the item row by the item load callback `0x004FA180`. The
  item-list detail update in `0x0051BA90` shows an additional caption with
  text ID `0xDDF` when the value is greater than 1 (signed, `0x0051CCAC`).
- Element `+0x8` and `+0xC` are written by that callback from its loaded record
  (`+0x0C` and `+0x08` of the record). They do not come from the reply. Element
  `+0xC` is `P+0x04` of the `0x01D9` and `0x01DA` requests. It is the
  [item kind code](item-search-selected-item-kind.md), `itemData` column 40.
- The `StreetName` index at row `+0x0C` of a `0x01DB` price row indexes the
  table at `W+0x378`, which holds the 19 district name keys of the selected
  city. INFERRED: a server sends the seller's district index 0..18. The index
  is not bounds checked. Index 19 reads the first dword of the sub-object that
  starts at `W+0x3C4`.

## Item confirmation and `0x01D7`

The first argument of `0x00519440` selects the outcome of the item
confirmation.

| Argument | Outcome |
| ---: | --- |
| 0 | sends `0x01D7` with the item ID, adds the confirmation string to the log and closes the widget |
| -1 | closes the widget without a request |
| other | writes state 7, the item list |

Vtable slot 38 (`0x0051A4A0`) passes 1. Slots 36 and 37 forward their own
arguments.

## Reply gates that can stay closed

The price view gate compares the global counters at `0x013302C8` (sent) and
`0x013302CC` (ended). Vtable slot 4 of `ItemSearchPriceViewWidget`
(`0x0050D9D0`) zeroes both, so a missing `0x01DC` blocks price requests until
that widget is initialized again.

The history gate is the global byte at `0x013362C0`. The sender sets it. The
only direct-address write of zero is `0x00532640`, reached from a `0x01DD`
reply with flag `0x2` or `0x4`. A history request that never receives such a
reply leaves later history requests unsent.

## Direct purchase checks

`ItemSearchDirectPurchaseWidget` holds the unit price (the whole listing price
for a whole-listing purchase) at `+0x240`, the maximum
quantity at `+0x244`, the gil shown in `TextBlock_Gil` at `+0x248` and the
chosen quantity at `+0x24C`. Let `fee(x) = trunc(min(x * 0.05, 4000))`.

| Listing | Client behavior |
| --- | --- |
| quantity 1, or set-sale flag nonzero | the whole listing only. Done is disabled when `price + fee(price)` exceeds the gil |
| quantity above 1, set-sale flag zero | partial purchase. Unit price is `price / quantity`, truncated |

For a partial purchase the maximum is the whole quantity when the gil covers
`price + fee(price)`. Otherwise it is the largest n for which
`n * unit + fee(n * unit)` does not exceed the gil. The number input is limited
to that maximum, and Done is enabled only for a quantity above zero. The
displayed total is `n * unit + fee(n * unit)`, which can differ from a
proportional share of the listing price when the price does not divide evenly.

The `0x01DE` request carries the chosen quantity and echoes row fields,
including the listing price and listing quantity
([layout](item-search-exchange.md#direct-purchase-0x01de-request)). It carries
no computed fee or total.

## Not established

- What a server charged, or how it filtered and ordered results.
- A reply to `0x01D7` or `0x01DE`.
- The source object of the city selector input.
- A length limit of the search text imposed by the form. The `0x01DF` sender
  applies none against its 256-byte field.

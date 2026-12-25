# Item search request and reply layouts

This page records the application payloads of the serverbound requests built by
the item-search widgets, the clientbound replies that reach them, and the gates
between the two.

## Binary, method and offset basis

STATIC. Retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Observations come from ghidra-cli disassembly and decompilation.
Addresses are VAs. Widget class names come from RTTI
(`config/ffxivgame.rtti.json`, `config/ffxivgame.vtable_slots.jsonl`).

`P+n` is an application payload offset. For replies, P is IPC `+0x10`, passed
by the [selector at `0x004CE190`](message-id-dispatch-and-create.md#selector-at-0x004ce190).
For requests, P is builder block `+0x18`, and the application length is the
block length dword minus `0x10`. All multibyte fields are read or written with
ordinary x86 loads and stores, so they are little-endian.

"Unwritten" means the sender stores nothing at that offset in its stack block
before the call to `0x004E0240`. The bytes are still inside the copied length.
A receiver cannot rely on their value.

## Pairing

The pairing rests on a shared widget object and the gates below. No capture of
these opcodes is cited.

| Request | Application bytes | Sender | Replies | Widget |
| --- | ---: | --- | --- | --- |
| `0x01D8` or `0x01DF` | 24 or 280 | `0x0051AAC0`, `0x0051A970` | `0x01D7` begin, `0x01D8` rows, `0x01D9` end | `ItemSearchListWidget` |
| `0x01D9` | 16 | `0x004FA750` | `0x01DA` begin, `0x01DB` rows, `0x01DC` end | `ItemSearchPriceViewWidget` |
| `0x01DA` | 16 | `0x00532A40` | `0x01DD` rows with flags | `ItemSearchHistoryViewWidget` |
| `0x01DB` | 8 | `0x004C73D0` | `0x01DE` | shared search operation record |
| `0x01DE` | 64 | `0x0085E1B0` | not established, see [After the send](#after-the-send) | `ItemSearchDirectPurchaseWidget` |
| `0x01D7` | 8 | `0x00519440` | not established | `ItemSearchListWidget` |
| none identified | | | `0x01E1` | `ItemSearchListWidget` |

Request and reply numbers are independent namespaces. The reply thunks reach
their widget through `0x004D7380`, at returned-object `+0xC8` (list), `+0xE8`
(price view) and `+0xEC` (history view). A zero pointer drops the reply, except
for the two global updates noted below.

## Item list: `0x01D8` and `0x01DF` requests

### State word

The list widget dispatches on dword `W+0x1214` in vtable slot 5
(`0x00525E50`). The constructor `0x0052A540` zeroes it.

| Value | Observed action |
| ---: | --- |
| 0 | `0x0051A530` reads the [city selector](item-search-market-districts.md#city-selector) into `W+0x1220`, then writes 1 |
| 1, 3 | `0x0051B730`, `0x0051B8F0` build a list, then write 2 or 4 |
| 2, 4 | wait for a list selection (`0x0052C5E0`), stored at `W+0x1224` or `W+0x1228`, then pass 3 or 5 to `0x00519330`, which writes the state |
| 5 | `0x0051A690` writes 6 when the string at `W+0x1348` is empty, else 10 |
| 6 | sends `0x01D8`, then writes 7 |
| 10 | sends `0x01DF`, then writes 7 |
| 7, 9 | `0x0051BA90`. In state 7 a selection (`0x0052C5E0`) stores `W+0x122C` and writes 8 |
| 8 | `0x0051ABB0` writes 9 once the global string at `0x01335C50` is nonempty |

`0x0051A530` maps input values `0x65` and `0xCA` to `0xCA`, `0x68` and
`0xCD` to `0xCD`, and `0x67` and `0xCC` to `0xCC`. Other values are unchanged.

Both senders require dword `W+0x123C` (requests sent) to equal `W+0x1240`
(requests ended), and increment `W+0x123C` after sending. One list request is
outstanding at a time.

### `0x01D8` payload

| Offset | Width | Source |
| --- | --- | --- |
| `P+0x00` | u32 | `W+0x1220`, city selector |
| `P+0x04` | u32 | `W+0x1224` |
| `P+0x08` | u32 | `W+0xE28 + 4 * [W+0x1228]` |
| `P+0x0C` | u32 | `W+0x1238` |
| `P+0x10` | u32 | `W+0x1234` |
| `P+0x14` | 4 bytes | unwritten |

The constructor zeroes `W+0x1234` and `W+0x1238`. The sheet-load callback later
writes them, and the array at `W+0xE28`, through a pointer adjusted by
`0x230`. Their meanings are on
[item search districts and kinds](item-search-market-districts.md#district-and-kind-lists).

### `0x01DF` payload

The field list is in the
[search and recruitment wire contract](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/manifests/search_recruitment_wire_contract.json).
`P+0x00` is the same city selector. The 256-byte text buffer at `P+0x18` is
zeroed, then `memcpy` receives the string length from `0x004451F0`
(`[string+8] - 1`). The sender applies no bound against 256.

## Item list replies: `0x01D7`, `0x01D8`, `0x01D9`

All three require `W+0x123C == W+0x1240 + 1`.

| Reply | Consumer | Payload read | Effect |
| --- | --- | --- | --- |
| `0x01D7` | `0x004EEAF0` | none | sets byte `W+0xDEC` to 1 |
| `0x01D8` | `0x00525DD0` | below | appends rows only when `W+0xDEC` is nonzero |
| `0x01D9` | `0x00527EE0` | none | completes the request |

`0x01D8` layout:

| Offset | Width | Use |
| --- | --- | --- |
| `P+0x000` | u32, compared unsigned | row count N |
| `P+0x004 + 4*i` | u32 | item ID of row i |
| `P+0x104 + 4*i` | u32 | second value of row i |

The two arrays are parallel, not an interleaved row. The spacing gives 64 slots
per array. The consumer does not clamp N. With N above 64, later item IDs are
read from the second array.

Each row becomes a 16-byte element in the vector at `W+0xE18`: item ID at
`+0x0`, second value at `+0x4`, zero at `+0x8`. The handler stores nothing in
element `+0xC` before the 16-byte copy (`0x006CE8E0`). Readers of the second
value are on
[item search districts and kinds](item-search-market-districts.md#values-the-client-takes-from-replies).

`0x01D9` behaves as follows.

- With `W+0xDEC == 1` and state 7, 8 or 9, `0x00525EF0` populates the list and
  `W+0xDEC` is cleared. An empty vector shows text-sheet ID `0x2976`. Otherwise
  the elements are sorted by item ID, ascending and signed, and `0x00525630`
  groups them by item ID.
- With `W+0xDEC == 1` and any other state, the elements are erased and
  `0x005191F0` resets the sub-object at `W+0x8D8`, which also clears
  `W+0xDEC`.
- With `W+0xDEC` zero, nothing is shown.

Every accepted `0x01D9` increments `W+0x1240`. The required order is therefore
begin, any number of rows, end. Rows before the begin reply are dropped.
Replies with no outstanding request are ignored.

## `0x01D7` request and `0x01E1` reply

`0x00519440` sends `0x01D7` when its first stack argument is 0. `P+0x00` is the item
ID of the selected element (`W+0x122C` indexes the vector, and an invalid index
calls `0x009D22B4`). `P+0x04..0x07` is unwritten. The function then closes its
own forms. No reply gate or counter is involved.

`0x01E1` reaches `0x004F7F70`, which reads no payload and checks no counter. It
calls `0x0066F620` for slot arguments 9 through 12, calls widget vtable `+0x28`,
and passes `W+0x228` to `0x0066F620`. Interpretation: it dismisses the item
search forms. The `0x01D7` sender ends with the same last two calls.

## Price view: `0x01D9` request

`V` is the price-view widget. The sender runs in vtable slot 5 and requires
byte `V+0xC60 != 1` and global `0x013302C8 == 0x013302CC`. It sets the byte and
increments `0x013302C8`.

| Offset | Width | Source |
| --- | --- | --- |
| `P+0x00` | u32 | list widget `+0x1220`, city selector |
| `P+0x04` | u32 | selected list element `+0xC`, the [item kind code](item-search-selected-item-kind.md) |
| `P+0x08` | u32 | `V+0xC48`, item ID taken from the selected element |
| `P+0x0C` | 4 bytes | unwritten |

## Price view replies: `0x01DA`, `0x01DB`, `0x01DC`

The three require `V+0xC60` nonzero.

- `0x01DA` (`0x004F11C0`) reads only u32 `P+0x10`. It sets byte `V+0xC61` to 1
  for a value other than 1 and to 0 for the value 1. It zeroes the `0xA00`-byte row cache at `V+0x248` and the row
  total at `V+0x244`.
- `0x01DB` (`0x004F1210`) reads dword `P+0x0C` as row count N and copies
  `N * 0x80` bytes from `P+0x10` to the cache at the current total, then adds N.
  It does not check that `0x01DA` arrived.
- `0x01DC` (`0x00526060`) reads no payload. It sets byte `V+0xC54` and runs the
  projection `0x00522830`. The thunk `0x004B6290` increments `0x013302CC` even
  when the widget no longer exists (`0x004F1070`).

The cache holds 20 rows. There is no bound check, so more than 20 rows in one
stream overwrite following widget fields.

When `V+0xC61` is 1, the projection shows text-sheet ID `0x297E` and no rows.
Otherwise it draws each row.

Row layout, stride `0x80`, starting at `P+0x10`:

| Row offset | Width | Use |
| --- | --- | --- |
| `+0x00` | 8 bytes | not displayed, echoed in `0x01DE` |
| `+0x08` | u32 | item ID. Values 1000000 through 1000099 skip the detail block and `HQGrade` |
| `+0x0C` | u32 | index into list widget dword table `+0x378`, shown as `StreetName` with sheet `0x296C`. No bound check |
| `+0x10` | s32 | listing price |
| `+0x14` | s32 | quantity. Zero causes an integer divide fault |
| `+0x18` | u8 | set-sale flag. `Set` column is visible when nonzero and quantity is at least 2 |
| `+0x19` | u8 | values above 1 show `+(value-1)` in `HQGrade` |
| `+0x1A` | u16 | echoed in `0x01DE` |
| `+0x1C` | NUL-terminated string | `SellerName`. `0x01DE` echoes 32 bytes. Termination is not enforced |
| `+0x3C` | 64 bytes | detail block. When the signed byte at block `+0x24` is positive, `MateriaIcon` is shown and the positive signed bytes at `+0x24..+0x28` are counted into `MateriaNumber` |
| `+0x7C` | 4 bytes | not read by the projection |

`UnitPrice` is `+0x10` divided by `+0x14` with signed truncation (sheet
`0x2978`). The `UnitCost` column receives `+0x14` itself (sheet `0x2979`).

## Direct purchase: `0x01DE` request

`ItemSearchDirectPurchaseWidget` slot 11 (`0x0085E1B0`) takes price-view row
`V+0x248 + [V+0xC50] * 0x80` (`0x004F10A0`). The builder `0x0085D160` lays it
out as follows. The source widths are also in the client-structs contract
linked above.

| Offset | Width | Source |
| --- | --- | --- |
| `P+0x00` | 24 bytes | row `+0x00..+0x17` |
| `P+0x18` | u32 | purchase widget `+0x24C`, purchase quantity |
| `P+0x1C` | u8 | row `+0x18` |
| `P+0x1D` | u8 | row `+0x19` |
| `P+0x1E` | u16 | row `+0x1A` |
| `P+0x20` | 32 bytes | row `+0x1C..+0x3B` |

The widget uses `row+0x10 / row+0x14` as a unit price on the path that offers a
quantity (`0x0085D9D0`). At `0x0085E03F` it takes the whole of `row+0x10` as the
price and copies `row+0x14` to `+0x24C`. Both add `min(price * 0.05, 4000)`, truncated, to the displayed
price (constants at `0x00FA7AE0` and `0x01049F80`). The quantity text input is
parsed in base 10 at `0x0085E3E2`. No reply gate is armed by this send.

### After the send

STATIC. The Done path of `0x0085E1B0` continues after `0x004E0240` returns.

1. `0x0093C480(0, 0, 1)` on the Done button at `+0x234` (`0x0085E260`) writes
   the property that `0x0085E152` writes as 1 when the purchase is affordable.
   Done is disabled.
2. `0x00575530` (`0x0085E272`) is called with row `+0x0C`, the district index.
   It takes the first entry of the
   [current-area list](../actor/current-area-master-list.md#the-list), or
   returns 0 when that list is empty, and calls the entry's vtable slot 34.
3. When the result is 1, the function calls `0x00858300` with 0 and then form
   slot `+0x90` with -1 (`0x0085E286`, `0x0085E2A0`). Cancel makes the same two
   calls with 0 as the form argument (`0x0085E2CC`, `0x0085E2E4`).
4. For any other result the function returns. Done stays disabled and the
   window stays open.

| Current area control | Slot 34 | Result |
| --- | --- | --- |
| `AreaBase` | `0x0080FA00` | always 0 |
| `PrivateAreaBase` | `0x006DEB30` | 1 when string `+0xBC` equals `PrivateAreaMasterMarket` (`0x00FD4CEC`) and dword `+0x110` equals the argument, else 0 |

The window therefore closes by itself only when the player stands in the market
ward that holds the listing. Anywhere else it stays open with Done disabled
until Cancel or a dismissal of the item search forms.

INFERRED: for a purchase made outside the listing's ward, a server ends the
exchange with `0x01E1`. That reply is the only one in `0x01C3..0x01E1` traced
here that dismisses the item search forms, it reads no payload, and no request
is paired with it. No capture shows it. What a server sent for a refused
purchase is not established.

## History: `0x01DA` request and `0x01DD` reply

`H` is the history-view widget. The sender requires global byte `0x013362C0` and
byte `H+0x244` to be zero, and sets both.

| Offset | Width | Source |
| --- | --- | --- |
| `P+0x00` | u32 | list widget `+0x1220` |
| `P+0x04` | u32 | selected list element `+0xC` |
| `P+0x08` | u32 | `H+0x240`, item ID |
| `P+0x0C` | u16 | zero |
| `P+0x0E` | u16 | zero |

The reply consumer is `0x004B62C0`, with rows read by `0x00532660`.

| Offset | Width | Use |
| --- | --- | --- |
| `P+0x0C` | s8 | row count. Zero or negative adds no rows |
| `P+0x0E` | u16 flags | bit 0 calls an empty function. Bits 1 and 2 end the stream |
| `P+0x10` | rows | stride `0x50` |

| Row offset | Width | Use |
| --- | --- | --- |
| `+0x00` | u32 | `UnitTime`, sheet `0x2987` |
| `+0x06` | s16 | quantity (`UnitCost`, sheet `0x2982`). Zero causes an integer divide fault |
| `+0x08` | s32 | price. `UnitPrice` is price divided by quantity, sheet `0x2981` |
| `+0x0C` | u8 | set-sale flag. `Set` is visible when nonzero and quantity exceeds 1 |

Other row bytes are not read. Rows are processed only while `H+0x244` is set.
The widget accumulates rows across replies and stops at 20 (`H+0x23C`). Rows are
applied before the flags of the same packet. With flag `0x2` or `0x4` and no
rows shown, `0x00532B30` displays sheet `0x2985`, or `0x297E` if byte `H+0x245`
is set. The constructor zeroes that byte and no other direct write was found.
Flags `0x2` and `0x4` reach identical code. Either one also clears global
`0x013362C0`, even when the widget is gone.

## `0x01DB` request and `0x01DE` reply

`0x004C73D0` builds an 8-byte request: `P+0x00` is zero and `P+0x04` is
unwritten. Its observed caller `0x00874750` passes a 30-second timeout. It uses
the operation record at receiver `+0x2110` that the player-search requests also
use. The gate `0x004C45B0` refuses a new request while the record is in state 1
and not timed out, and a timeout moves it to state 5.

The reply consumer `0x004D0DA0` accepts only when the record opcode
(receiver `+0x2130`) is `0x01DB` and its state is not 3, 4 or 5. It copies
`0x224` bytes from `P+0x008..0x22B` to receiver `+0x2170` and sets state 3.
`P+0x00..0x07` is not read, so no token is matched.

The `0x224` size equals the profile record that the `0x01DC` request carries.
Interpretation: this pair may return the player's own search profile. The
reader of the copied bytes was not traced, so that role is not established.

## Not established

- Server rules, packet lengths on the wire and live behavior.
- The `0x01D8` request dwords and the list reply's second value are on
  [item search districts and kinds](item-search-market-districts.md).
- A reply to `0x01D7`. The reply to `0x01DE` is only [inferred](#after-the-send).
- Units of the history time value and names of the unnamed row bytes.

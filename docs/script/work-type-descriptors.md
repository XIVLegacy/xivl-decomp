# Work member type descriptors

A work declaration list names each member with a type tag. The tag selects a
descriptor class in `Component::Lua::GameEngine::Work`, and the descriptor
vtable decides the member width, how Lua reads and stores it, and whether a
`_sync` member registers a property writer. This page records the descriptor
tables that had no page: `Integer24Information`, `TimerInformation`,
`Array2DInformation` with its Lua metamethod objects, `IndividualIndexInformation`,
`AssignInformation`, and the slots where `ReserveInformation` and
`NestingInformation` differ. It also bounds
`GlobalTentativeInformationContainer`, which is not a member descriptor.

Other pages own the parts they already record, and this page links to them
instead of restating them.

- Type maps, member widths, bit offsets, value coercion, the timer cell and
  its clock:
  [work binder contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/work-binder-native-contract.md#member-widths).
- Timer scheduling and `_onTimer`:
  [Common timer expiry](timed-inform-widgets.md#common-timer-expiry-and-_ontimer).
- `nesting` operand, element records, `_nesting` and `_reserve` keys:
  [Work arrays of nesting members](work-nesting-arrays.md#native-layout) and
  [Nested members](widget-work-members.md#nested-members).
- Scalar registration through descriptor slot 8:
  [Scalar descriptor registration](work-tag-handling.md#scalar-descriptor-registration).
- Writer apply, record framing and the `member` writer:
  [Writer apply and width](../net/work-property-stream.md#writer-apply-and-width)
  and [SyncWriter property handlers](../net/sync-writer.md).

## Identity and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, build `2012.09.19.0001`, PE32 x86 |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000`. All addresses below are VAs |
| Tools | Capstone 5.0.7 in 32-bit mode over the file bytes, located through the PE section table. Vtable cells, pointer cells and string literals are Python reads of the same file. Class names and slot lists come from `config/ffxivgame.rtti.json` and `config/ffxivgame.vtable_slots.jsonl` |

STATIC is read from instructions or data at the cited address. INFERRED is a
reading that joins STATIC facts, with the join stated. UNPROVED is a
statement the evidence does not reach. No client code ran.

## Verdict

| Claim | Tier |
|---|---|
| The descriptor tables of this page have 29 slots. `ReserveInformation` and `NestingInformation` have 30 | STATIC |
| The cells that the slot catalog lists as `NestingInformation` slots 30 and 31 are string data, not code pointers | STATIC |
| `integer24` occupies 24 bits, byte aligned. The reader composes the three stored bytes most significant first and pushes an unsigned number | STATIC |
| The `integer24` store writes the low 24 bits of the truncated number, most significant byte first | STATIC |
| `SyncWriterInteger24` keeps three wire bytes in wire order and hands them on as a 3 byte range with no swap | STATIC |
| A server writes a synced `integer24` member as a 3 byte value, most significant byte first | INFERRED |
| `Integer24Information` leaves slot 17 at the shared empty body, while `integer16`, `integer32` and `float` override it with an in-place byte swap of the stored cell | STATIC |
| `TimerInformation` slot 8 is an empty body, so a `timer` member registers no property writer and no save or temp record through that slot | STATIC |
| A `timer` member declared outside an `array` has no writer, so no work property record sets it | INFERRED |
| With the operand byte set, `TimerInformation` slot 16 reads the stored cell and passes it to `0x00CF5D10` on the clock at `+0x184`, the routine the store also calls | STATIC |
| `2Darray` reads its two counts from entry elements 3 and 4 and its element tag from element 5 | STATIC |
| A 2D element sits at the member start plus `(element4 * row + column)` times the element width, rows and columns counted from 0 | STATIC |
| The Lua row object does not compare the column key with the column count before the read or the store | STATIC |
| `Array2DInformation` slot 8 builds no writer of its own and calls the element descriptor's slot 8 once per cell | STATIC |
| A server writes a synced 2D member one cell per property record, each with the element type's width | INFERRED |
| The property hash of a 2D cell | UNPROVED |
| The tag that selects `IndividualIndexInformation` in all three type maps is the string object at `0x01377FF8`, initialized from `member` | STATIC |
| The two `uinteger64` literals are read only by slot 12 of the timer and member descriptors | STATIC |
| A `member` cell is 8 bytes. Eight zero bytes read as nil | STATIC |
| `_assignForChild` builds `AssignInformation` from entry element 2 as a byte count. Its reader and registration slots are empty and its store slot returns 0 | STATIC |
| `ReserveInformation` and `NestingInformation` differ in slots 10, 11, 12, 19, 22, 24 and 29. Slot 29 passes record flag 0 for `reserve` and 1 for `nesting` | STATIC |
| `GlobalTentativeInformationContainer` has three slots and shares none with the descriptor tables | STATIC |
| Its relation to work members | UNPROVED |

## Tables and slots

STATIC. Each table is preceded by its RTTI locator cell. Slot numbers are
zero-based and the byte offset is four times the slot.

| Class | Tag | Vtable | Slots | Constructor store |
|---|---|---|---:|---|
| `AssignInformation` | `_assignForChild` | `0x0110F78C` | 29 | `0x00D21D20` |
| `Array2DInformation` | `2Darray` | `0x0110F87C` | 29 | `0x00D23AAD` |
| `ReserveInformation` | `reserve` | `0x0110F8F4` | 30 | `0x00D23D52`, `0x00D23DE6` |
| `NestingInformation` | `nesting` | `0x0110F974` | 30 | `0x00D243A4`, `0x00D243C9`, `0x00D260AA` |
| `Integer24Information` | `integer24` | `0x0110FD2C` | 29 | `0x00D295B9` |
| `TimerInformation` | `timer` | `0x0110FF84` | 29 | `0x00D2B57D`, `0x00D2CC4B`, destructor `0x00D2DE63` |
| `IndividualIndexInformation` | `member` | `0x0110FFFC` | 29 | `0x00D2B6A9` |

The cell at `0x0110F8F4 + 30 * 4` is zero and the next cell is the locator of
the `nesting` table. The cells at `0x0110F9EC` and `0x0110F9F0` hold the bytes
`_X_` and `[*]` with terminators, followed by more short literals, and
`0x00D2772F` pushes `0x0110F9EC` as a string argument. The slot catalog lists
those two cells as `NestingInformation` slots 30 and 31. The table ends at
slot 29.

The shared slot roles used below. A role marked with a link is owned by that
page.

| Slot | Offset | Shared body | Observation |
|---:|---:|---|---|
| 0 | `+0x00` | `0x00D2DDF0` | Deleting destructor. Calls `0x00D27470` and frees when bit 0 of the argument is set |
| 1 | `+0x04` | `0x00D27400` | Forwards its arguments to `0x00D11A20`. The write routine `0x00D272D0` calls it after a slot 27 store that returned true, when record byte `+0x2C` equals the byte at `0x01377FB9` and the record's first dword is zero (`0x00D27355..0x00D273A2`) |
| 2 | `+0x08` | `0x00D211D0` | Stores its word argument at descriptor `+0x0C` |
| 3 | `+0x0C` | per class | Writes the width in bits through the pointer argument. [Member widths](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/work-binder-native-contract.md#member-widths) |
| 4 | `+0x10` | `0x00530890` | Empty for scalars. The declaration step of the structural classes |
| 7 | `+0x1C` | per class | Lua reader |
| 8 | `+0x20` | per class | Registration. [Scalar descriptor registration](work-tag-handling.md#scalar-descriptor-registration) |
| 12 | `+0x30` | `0x00D27570` | Passes the slot 24 name and the width in bytes, rounded up, to a visitor object's slot `+0x20` or `+0x10` (`0x00D275B1..0x00D276AC`) |
| 16 | `+0x40` | `0x00D25940` | Returns 1 |
| 17 | `+0x44` | `0x00D25C50` | Empty |
| 21 | `+0x54` | `0x0080FA00` | Returns 0 |
| 24 | `+0x60` | per class | Builds the tag name string |
| 25 | `+0x64` | `0x00D27480` | Alternate store. `0x00D272D0` calls it in place of slot 27 when `0x00D12210` answers true (`0x00D27306..0x00D27337`) |
| 26 | `+0x68` | `0x00D25950` | Sets descriptor byte `+0x0E` to 1 |
| 27 | `+0x6C` | per class | Lua store, returns a byte |

The base `InitializeInformation` table (`0x0110FA84`) holds the cell value
`0x009D364D` in slots 3, 7, 8, 9, 13, 14, 15, 24, 27 and 28. The
`MetamethodArray2D::Impl` table (`0x01110074`) holds the same value in its
four non-destructor slots. That this is the pure call stub, and so that both
classes are abstract, is INFERRED.

### Element index

STATIC. The scalar reader, store and registration bodies take three index
pointers and reduce them the same way (`0x00D29681..0x00D296AD` in the
`integer24` reader, `0x00D2B82D..0x00D2B85C` in the member reader).

| First index | Third index | Flat index |
|---|---|---|
| equals the dword at `0x0130D78C`, which is -1 | any | -1 |
| other | equals the dword at `0x0130D79C`, which is -1 | first index |
| other | other | second value times first index, plus third index |

`0x00D25900` copies the descriptor dword at `+0x08`, the member start, through
`0x00CDE4C0` and, for a flat index of 0 or more, adds the flat index times the
slot 3 width (`0x00D25909..0x00D25935`). A flat
index of -1 leaves the member start unchanged.

## integer24

STATIC. The name getter `0x00D28440` builds its string from the pointer cell
`0x0130DA78`, which points to `integer24` at `0x0110FB18`. The three type maps
bind that key to the factory `0x00D25720` (`0x00D2025E..0x00D20277`,
`0x00D2619E..0x00D261B7`, `0x00D2641E..0x00D26437`), so the tag is valid at the
top level, as an `array` element and as a `2Darray` element. The factory
allocates `0x10` bytes and calls the constructor `0x00D295A0`, which rounds
the start up to a byte through `0x00D1F4F0` and installs the table.

| Slot | Body | Observation |
|---:|---|---|
| 3 | `0x00D2DE30` | Width `0x18` bits |
| 7 | `0x00D29660` | Pushes nil through `0x00CF33A0` when the storage dword is zero (`0x00D29668..0x00D29671`). Otherwise calls `0x00D11DB0` and pushes the result with `FILD` and `0x00CF3300` (`0x00D296CB..0x00D296E5`) |
| 8 | `0x00D2C0D0` | Compares key record byte `+0x2C` with the byte at `0x0130D423`, which is 2. Equal: allocates `0x14` bytes, initializes them with `0x00D2FC50` and calls `0x00D12670` (`0x00D2C173..0x00D2C1D2`). Not equal: converts the width to bytes, passes it to `0x00CCAF80` and calls `0x00D120B0` (`0x00D2C1D9..0x00D2C228`) |
| 13 | `0x00D297E0` | Reads the cell with `0x00D11DB0` and passes the value to slot `+0x10` of an argument object |
| 14, 15 | `0x00D298E0`, `0x00D29850` | Take a value from slot `+0x10` of an argument object and store it with `0x00D11D60` |
| 17 | `0x00D25C50` | Empty |
| 24 | `0x00D299B0` | Calls `0x00D28440` |
| 27 | `0x00D295D0` | Converts the stack top with `0x00CF35C0`, truncates with `0x009D6636` and stores the low dword with `0x00D11D60` |
| 28 | `0x00D29960` | Reads the cell and passes descriptor word `+0x0C`, an index and the value to slot `+0x14` of an argument object |

STATIC. Byte order. `0x00D11DB0` clears three local bytes, asks
`0x00CE4550` for 3 bytes at the member start and returns
`(byte0 << 16) | (byte1 << 8) | byte2` (`0x00D11DCD..0x00D11E01`). The upper
byte of the result is zero. The reader pushes that dword as a signed integer,
so the Lua value is 0 through 16777215 and never negative.
`0x00D11D60` writes `value >> 16`, `value >> 8` and `value` as bytes 0, 1 and 2
and passes them with length 3 to `0x00CE43D0`
(`0x00D11D60..0x00D11DA6`). A negative number therefore stores its low 24 bits
and reads back as a positive number.

STATIC. Slot 17. The `integer16` body `0x00D294B0` reads the cell with
`0x00D11CF0`, exchanges the two bytes and writes it back with `0x00D11D30`
(`0x00D29507..0x00D29524`). `integer32` and `float` have their own slot 17
bodies (`0x00D29E00`, `0x00D2A2D0`). `Integer24Information` keeps the empty
shared body. The caller of slot 17 was not traced.

### Sync writer

STATIC. The writer that slot 8 builds through `0x00D2FC50` is
`SyncWriterInteger24` (`0x01110238`).
[Integer24 and Integer32](../net/sync-writer-classes.md#integer24-and-integer32)
owns its slot 6 `0x00D2F970` and slot 7 `0x00D2F990`, and
[Writer byte +0x0E](../net/sync-writer-classes.md#writer-byte-0x0e) owns the
constructor's byte `+0x0E`. The two bodies were decoded again for this page
and agree with that record: slot 6 copies value bytes 0, 1 and 2 to writer
`+0x10`, `+0x11` and `+0x12` in that order, and slot 7 passes the address of
`+0x10` with length 3 to handler slot `+0x04`.

INFERRED. The handler slot is the range form that
[Other typed callbacks](../net/sync-writer.md#other-typed-callbacks) records.
When that range reaches the member start unchanged, the first wire byte is the
byte the reader treats as most significant. A server therefore sends a
property record of width 3 whose value bytes run from most significant to
least significant. This differs from `integer16` and `integer32`, whose cell
readers return the bytes as read (`0x00D11CF0` returns the word it read,
`0x00D11E50` the dword). The join that is not STATIC here is the copy from the
handler into the pool.

## timer

The [timer contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/work-binder-native-contract.md#timer-members)
owns the 5 byte cell, the store `0x00D2CE00`, the reader `0x00D2D080`, the
clock and the operand byte at `+0x10`. The slots below are the rest of the
table.

| Slot | Body | Observation |
|---:|---|---|
| 0 | `0x00D2DE60` | Destructor that restores the table pointer first |
| 3 | `0x00D2DE90` | Width `0x28` bits |
| 8 | `0x00D28530` | `RET 0x20` and nothing else |
| 12 | `0x00D28540` | Same shape as the shared slot 12, with the name taken from pointer cell `0x0130DA90` (`uinteger64` at `0x0110FB50`) and the constant byte size 8 (`0x00D2857D..0x00D285E6`) |
| 13 | `0x00D2D290` | Reads the 5 bytes through `0x00D12980`, converts them with `0x00CF5240` and passes the 64 bit result to slot `+0x18` of an argument object |
| 14, 15 | `0x00D2D550`, `0x00D2D3B0` | Take a 64 bit value from slot `+0x18` of an argument object, encode it with `0x00CF5620` and write the cell with `0x00D12260`. With the operand byte set they first read the old cell and call `0x00CF5D10` on the clock at `+0x184` |
| 16 | `0x00D2D6F0` | See below |
| 18 | `0x00D2DB50` | Not read |
| 21 | `0x00D2DE50` | Returns whether its byte argument equals the operand byte `+0x10` |
| 24 | `0x00D2B670` | Calls `0x00D28680`, the `timer` name |
| 25 | `0x00D25C50` | Empty, where the other scalars keep `0x00D27480` |
| 28 | `0x00D2D840` | Reads the cell, converts with `0x00CF5240` and passes descriptor word `+0x0C`, an index and the 64 bit value to slot `+0x18` of an argument object |

STATIC. Slot 8. The table cell at `0x0110FFA4` holds `0x00D28530`, whose
only instruction is `RET 0x20`. The scalar slot 8 bodies allocate a writer on
the sync branch and call `0x00D120B0` on the other branch. The timer body does
neither.

INFERRED. The member consumer `0x00D26590` reaches registration through
descriptor slot 8
([Published type and descriptor reconciliation](work-tag-handling.md#published-type-and-descriptor-reconciliation)).
A `timer` member listed in `_sync` therefore adds no hash to the property map
through its own descriptor, and the parser skips a record whose hash is not in
the map ([Property record](../net/work-property-stream.md#property-record)).
The same holds for a `timer` element of a `2Darray`, whose slot 8 only calls
the element slot 8. The statement does not cover an `array` of `timer`
members. The `array` element map `0x00D260D0` binds the `timer` key to the
factory `0x00D253F0` (`0x00D2627F..0x00D26298`), and
[Array writer selection](../net/sync-writer-classes.md#array-writer-selection)
records that `ArrayInformation` slot 8 builds its own writer for any element
type. The cell is written by the Lua store `0x00D2CE00` and by slots 14 and
15. No class named `SyncWriter` with `Timer` exists in the RTTI catalog.

STATIC. Slot 16. `0x00D2D6F0` returns 1 at once when the operand byte is zero
(`0x00D2D719..0x00D2D71C`). With the operand set it returns 0 when the storage
dword is zero. Otherwise it reads the 5 byte cell (`0x00D2D777..0x00D2D79B`),
copies it with `0x00CF5500` and calls `0x00CF5D10` on the dword at `+0x184` of
its third stack argument. The arguments include the address `0x01377FA0`, that
copy, the result of `0x00D11A30` on the storage, and the addresses of record
`+0x04`, `+0x18` and `+0x28` (`0x00D2D7BA..0x00D2D7E6`). It then returns 1.
The store `0x00D2CE00` calls the same routine (`0x00D2CF4F`, `0x00D2D01B`),
which the timer contract records as the scheduling call. The caller of slot 16
was not traced.

## 2Darray

### Declaration

STATIC. The top-level map binds the `2Darray` key (`0x00D21340`, pointer cell
`0x0130D840`) to `0x00D24670` (`0x00D203C6..0x00D203DB`). The `array` and
`2Darray` element maps `0x00D260D0` and `0x00D26350` have no entry for it, so
the tag is top level only.

| Entry element | Read at | Use |
|---:|---|---|
| 3 | `0x00D24768..0x00D24784` | Number, truncated. Stored at descriptor `+0x10` |
| 4 | `0x00D2478B..0x00D247A7` | Number, truncated. Stored at descriptor `+0x14` |
| 5 | `0x00D247B0..0x00D247D6` | String, the element tag |

The factory looks the element tag up in the map at `0x0137813C` through
`0x00D25DB0` (`0x00D247EF..0x00D2480C`). `0x00D26350` fills that map with
`boolean`, `integer8`, `integer16`, `integer24`, `integer32`, `float`,
`string` (`0x00D25490`, length from element 6 at `0x00D254BB`), `actor`,
`timer` (`0x00D25530`) and `member`. It has no `reserve`, `nesting`, `array`
or `_assignForChild` entry. `0x00D25DB0` returns zero for a tag that is not in
the map (`0x00D25DE3..0x00D25DF0`), and the constructor `0x00D23A40` reads the
element descriptor's table without a null test (`0x00D23A72..0x00D23A86`).

The constructor rounds the start up to a byte when the element width has its
low three bits clear and keeps it unrounded otherwise
(`0x00D23A88..0x00D23A9D`). It stores element 3 at `+0x10`, element 4 at
`+0x14` and the element descriptor at `+0x18`, and clears `+0x1C` and the
vector at `+0x20` (`0x00D23AA9..0x00D23AD6`). The object is `0x30` bytes
(`0x00D24811`).

### Width and element offset

STATIC. Slot 3, `0x00D25C60`, multiplies the element width by `+0x10` and
then by `+0x14` through two calls of `0x00D258E0`
(`0x00D25C65..0x00D25C91`).

The row object passes the address of its row index as the first index, the
address of its copy of `+0x14` as the second value, and the column key minus 1
as the third index (`0x00D2E8FA..0x00D2E916`). With the
[element index](#element-index) rule the bit offset of a cell is

```text
start + (element4 * row + column) * element_width
```

with `row` in 0 to element 3 minus 1 and `column` in 0 to element 4 minus 1.
Storage is row major. Element 3 counts rows and element 4 counts columns.

### Lua objects

STATIC. Slot 4, `0x00D23B00`, builds one whole-array object through
`0x00D20E40` and stores it at `+0x1C`. It then loops `i` from 0 to `+0x10`
minus 1, builds a row object through `0x00D20D70` with `i` and appends it to
the vector at `+0x20` (`0x00D23BBD..0x00D23CBC`). Last it calls slot 4 of the
element descriptor (`0x00D23CCA..0x00D23CE5`).

| Object | Class | Vtable | Size | Fields |
|---|---|---|---:|---|
| Whole array | `MetamethodArray2D::ImplArray` | `0x0111008C` | `0x60` | `+0x54` the 2D descriptor, `+0x58` rows, `+0x5C` columns |
| Row | `MetamethodArray2D::ImplArray2D` | `0x011100A4` | `0x64` | `+0x54` the element descriptor, `+0x58` rows, `+0x5C` columns, `+0x60` row index |

`0x00D20670` builds the metatable. It binds `__newindex` (`0x00D2F3D0`) to
object slot 1, `__index` (`0x00D2F450`) to slot 2, `__len` (`0x00D2F4D0`) to
slot 3 and `__pow` (`0x00D2F570`) to slot 4, through the thunks at
`0x00D2E400` to `0x00D2E430`. It also binds `__gc` to `0x00D2F560`, which
returns 0 and calls nothing.

| Object slot | Whole array | Row |
|---:|---|---|
| 1, `__newindex` | `0x00D2E560` copies stack index 2, the key, into a local string and calls no store | `0x00D2E760` calls the write routine `0x00D272D0` on the element descriptor with the row index, the column count and the key minus 1 |
| 2, `__index` | `0x00D2E620` calls slot 7 of the 2D descriptor with the key minus 1 and the two -1 cells `0x0130D798` and `0x0130D79C` | `0x00D2E860` calls slot 7 of the element descriptor with the row index, the column count and the key minus 1 |
| 3, `__len` | `0x00657650` returns `+0x58`, the row count | `0x00D2E960` returns `+0x5C`, the column count |
| 4, `__pow` | `0x00D2E720` returns true for a number from 1 to `+0x58` | `0x00D2E970` returns true for a number from 1 to `+0x5C` |

The key conversion is `0x00D1A620` or `0x00D1A670`. Both subtract 1 from a
positive value and leave 0 and negative values unchanged.

The 2D descriptor's slot 7, `0x00D22E40`, pushes the whole-array object for a
first index of -1 and otherwise the row object at that vector index. An index
at or past the vector size calls `0x009D22B4` first
(`0x00D22EAC..0x00D22EC9`). The effect of `0x009D22B4` is not traced.

STATIC. Neither row body compares the key with `+0x5C`. A column key above
the column count yields a flat index inside a later row or past the member. A
key of 0 addresses column 0. A key of -1 equals the third-index sentinel, so
the flat index is the row index alone. A script that wants a bound tests the
key with `^` first. Whether shipped scripts do so was not examined.

Slot 27 of the 2D descriptor, `0x00D21320`, returns 0 without a store. An
assignment to the member itself changes nothing.

### Registration and fan-out

STATIC. Slot 8, `0x00D22F10`, has three arms and constructs no writer.

| First index | Third index | Calls of element slot 8 | Sites |
|---|---|---|---|
| -1 | any | Every row and column, with row, the address of `+0x14` and column | `0x00D22F4B..0x00D22FF0` |
| a row | -1 | Every column of that row | `0x00D23009..0x00D23078` |
| a row | a column | One | `0x00D2307C..0x00D230A3` |

Slots 6, 16 and 17 run the same double loop over element slots 6, 16 and 17
(`0x00D22D50`, `0x00D23370`, `0x00D23480`). Slots 2, 13, 14, 15, 18, 21, 22
and 26 forward to the element descriptor. Slot 26 also sets its own byte
`+0x0E`.

INFERRED. A synced 2D member has one scalar writer per cell, so a server
sends each cell as its own property record with the element type's width. No
array writer and no paged form exists for a 2D member. The path string that
the hash of a cell is computed from was not traced.

## member

STATIC. `0x00D287F0` copies the string object at `0x01377FF8`. The
initializer at `0x00F2D370..0x00F2D380` builds that object from the literal
`member` at `0x0110F1B8`. All three type maps bind the key to `0x00D255D0`
(`0x00D2036C..0x00D20385`, `0x00D262AC..0x00D262C5`,
`0x00D2652C..0x00D26545`), which allocates `0x10` bytes and calls the
constructor `0x00D2B690`. The constructor rounds the start up to a byte and
installs `0x0110FFFC`.
[SyncWriter property handlers](../net/sync-writer.md#group-updater-apply-and-notification)
records the same key and the writer that slot 8 builds.

The pointer cells `0x0130DA90` and `0x0130DA94` both point to a `uinteger64`
literal (`0x0110FB50`, `0x0110FB5C`). A search of the file for those two cell
addresses finds four operands: `0x00D28584` and `0x00D285F6` in timer slot 12,
and `0x00D286F4` and `0x00D28766` in member slot 12. No map registration reads
them. `uinteger64` is therefore the name slot 12 reports for both classes, with
byte size 8, and not a declaration tag. The
[member widths table](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/work-binder-native-contract.md#member-widths)
lists this table under `uinteger64`. The width it gives is correct.

| Slot | Body | Observation |
|---:|---|---|
| 3 | `0x00D2DEA0` | Width `0x40` bits |
| 7 | `0x00D2B810` | See below |
| 8 | `0x00D2CC70` | Sync branch allocates `0x18` bytes and initializes them with `0x00D2FD50`, which installs `SyncWriterIndividualIndex` `0x011102A4` and clears `+0x10` and `+0x14`. The other branch calls `0x00D120B0` |
| 12 | `0x00D286B0` | Name `uinteger64`, byte size 8 |
| 24 | `0x00D2BC10` | Calls `0x00D287F0` |
| 27 | `0x00D2B6C0` | See below |

STATIC. Reader. `0x00D2B810` pushes nil when the storage dword is zero. It
reads 8 bytes with `0x00D11F00` into a zeroed qword and pushes nil when the
qword is zero (`0x00D2B87F..0x00D2B8A6`). Otherwise it takes the engine from
`0x00CF3CE0`, calls `0x00CD8190` and then `0x00CE1AE0` with the address of the
qword. A nonzero result is pushed through `0x00CD7A50`. A zero result calls
`0x00D11400` on the object at engine `+0x21C` with the qword
(`0x00D2B8BC..0x00D2B90A`). What the two pushes leave on the Lua stack was not
traced.

STATIC. Store. `0x00D2B6C0` tests stack index 3.

| Value | Sites | Stored qword |
|---|---|---|
| nil (`0x00CF3760`) | `0x00D2B724..0x00D2B73B` | Zero |
| Accepted by `0x00CF37A0` | `0x00D2B75B..0x00D2B778` | The 8 bytes that the value's pointer addresses, read through `0x00CF3620` |
| A table (`0x00CF3740`) | `0x00D2B77E..0x00D2B7C3` | Filled by `0x00CE1A50` from the object that `0x00CD77D0` resolves |
| Anything else | `0x00D2B785` | Zero |

It writes 8 bytes with `0x00D11EC0`. `0x00D11F00` and `0x00D11EC0` move the
qword without reordering bytes.

The record width a server sends is the 8 bytes that
[Writer apply and width](../net/work-property-stream.md#writer-apply-and-width)
gives for `IndividualIndex`.

## _assignForChild

STATIC. The top-level map binds the `_assignForChild` key (`0x00D212A0`,
pointer cell `0x0130D84C`) to `0x00D21CA0` (`0x00D2044D..0x00D20466`). The
element maps have no entry for it. The factory reads entry element 2 as a
truncated number (`0x00D21CCD..0x00D21CE0`), allocates `0x14` bytes, rounds
the start up to a byte and installs `0x0110F78C`. The walker keys this entry
on its name, so it has no separate tag element
([Common timer expiry](timed-inform-widgets.md#common-timer-expiry-and-_ontimer)).

Slot 3 is `0x00D25960`, which returns eight times the dword at `+0x10`, so the
operand is a byte count. Slots 2, 7, 8, 13, 14, 15 and 28 are bodies of one
`RET`. Slot 27, `0x00D21230`, returns 0 without a store. Slot 24,
`0x00D21650`, builds the `_assignForChild` name. Slots 9 and 18
(`0x00D21580`, `0x00D24940`) were not read. The entry reserves space and has
no value of its own.

## reserve and nesting

[Work arrays of nesting members](work-nesting-arrays.md#native-layout) owns
the operand at `+0x10`, the count at `+0x14`, the record vector, the
declaration slot 4 `0x00D23E30` and the element reader slot 7 `0x00D217D0`.
Both tables share those bodies. The `nesting` constructors `0x00D24390` and
`0x00D243B0` call the `reserve` constructors `0x00D23D10` and `0x00D23DA0`,
which write the `reserve` table, and then write the `nesting` table. The
factory `0x00D26030` calls `0x00D23DA0` itself and writes the `nesting` table
at `0x00D260AA`.

STATIC. Factories. The top-level map binds `reserve` to `0x00D1F3B0` and
`nesting` to `0x00D1F450`. Both read entry element 3 as the byte capacity
(`0x00D1F3DB`, `0x00D1F47B`) and allocate `0x28` bytes. The `array` element
map binds `reserve` to `0x00D25F90`, which reads element 5 (`0x00D25FBB`),
and `nesting` to `0x00D26030`, which also reads element 5 (`0x00D2605B`). The
`2Darray` element map has neither.

STATIC. The slots where the two tables differ.

| Slot | `reserve` | `nesting` |
|---:|---|---|
| 10 | `0x00D23780` walks the record vector and calls `0x00D1C5D0` | `0x00D21500`, empty |
| 11 | `0x00D214B0`, empty | `0x00D237F0` walks the record vector and calls `0x00D1C6F0` |
| 12 | `0x00D27570`, the shared body | `0x00D21BC0` calls slot `+0x04` of its fifth argument. A false answer calls the shared body. A true answer calls `0x00D1C4F0` on record 0 when `+0x14` is the sentinel at `0x0130D788` and on every record otherwise |
| 19 | `0x00D24C50` | `0x00D25080` |
| 22 | `0x00776340`, empty | `0x00D23650` calls `0x00D1C0F0` on record 0 when `+0x14` is the sentinel and on every record otherwise |
| 24 | `0x00D21BA0`, the `reserve` name | `0x00D21C80`, the `nesting` name |
| 29 | `0x00D235B0` calls `0x00D20F10` | `0x00D236E0` calls `0x00D20FD0` |

`0x00D20F10` and `0x00D20FD0` both allocate a `0x54` byte record and call the
record constructor `0x00D1C100`. The first pushes flag 0 (`0x00D20F73`) and
the second flag 1 (`0x00D21033`). The flag is record byte `+0x4E`, which
selects the `_reserve` or `_nesting` key
([Nested members](widget-work-members.md#nested-members)).

STATIC. Shared slots not recorded elsewhere. Slot 8, `0x00D21930`, calls
`0x00D1C570` on every record for a first index of -1 when `+0x14` is not the
sentinel at `0x0130D788`, on record 0 when it is, and on the indexed record
otherwise (`0x00D21998..0x00D21ACD`). Registration of a nested member
therefore passes to the fields its record declares. Slots 6 and 16
(`0x00D21750`, `0x00D21B20`) forward to a record through `0x00D1C210` and
`0x00D1C230`. Slot 27, `0x00D21370`, returns 0 without a store. Slots 14, 15
and 28 (`0x00D241B0`, `0x00D240B0`, `0x00D242A0`) move a block of `+0x10`
bytes through `0x00D12260` or `0x00D12980`. Slots 18 and 19 pass short
literals near `0x0110F6D8` to `0x004E7290`. Their output was not traced.

## GlobalTentativeInformationContainer

STATIC. The class is `Component::Lua::GameEngine::GlobalTentativeInformationContainer`,
outside the `Work` namespace. Its table at `0x0110F218` has three slots. The
fourth cell holds text bytes. The table address is stored into an object at
`0x00D13659`, inside the destructor body `0x00D13630`, and at `0x00D13A68`.

| Slot | Body | Observation |
|---:|---|---|
| 0 | `0x00D15610` | Deleting destructor over `0x00D13630` |
| 1 | `0x00D13560` | Takes the first node of the list at `+0xFC`, copies its payload at node `+0x08`, erases the node through `0x00D14730` and calls `0x00CDDE20` on the object at `+0x04` with the payload and 1 |
| 2 | `0x00D13600` | Erases the first node of the same list |

It shares no slot body with the descriptor tables. A search of the file for
the table address finds only the two stores above, and neither is in a factory
that the three type maps bind. No type map therefore builds it as a member
descriptor.

## What a server must send

| Member tag | Record for a `_sync` member | Tier |
|---|---|---|
| `integer24` | Width 3. Value bytes most significant first. The client reads it unsigned | INFERRED on the copy into the pool, STATIC otherwise |
| `timer` | None outside an `array`. The descriptor registers no writer | INFERRED |
| `2Darray` | One record per cell, with the element tag's own width and byte order | INFERRED |
| `member` | Width 8, as the writer page records. Eight zero bytes read as nil | STATIC |
| `_assignForChild` | None. Slot 8 is empty | STATIC for the slot |
| `reserve`, `nesting` | None for the member itself. Its declared fields register through their own descriptors | STATIC for the slot |

## Open

- The copy from the `SyncWriterInteger24` range callback into the pool, which
  the byte order statement for a server rests on. No retained capture record
  is joined to an `integer24` member here.
- Whether any shipped script declares `integer24`, `2Darray` or a synced
  `timer`. No script corpus was read for this page.
- The property path string and hash of a 2D cell.
- Whether an `array` of `timer` members in `_sync` receives an array writer,
  and what a record for it would have to carry.
- The callers of slots 16 and 17, and so when a timer is scheduled again from
  its stored bytes and when a 16 or 32 bit cell is byte swapped in place.
- The visitor objects that slots 12, 13, 14, 15 and 28 call, and the roles of
  slots 5, 6, 9, 10, 11, 18, 19, 20, 22 and 23.
- What the member reader pushes for a resolved and for an unresolved qword,
  and the identities of `0x00CD8190`, `0x00CE1AE0`, `0x00CD7A50`,
  `0x00D11400`, `0x00CD77D0` and `0x00CE1A50`.
- The effect of `0x009D22B4`, which the 2D row lookup calls for a row index
  past the vector.
- The owner and the callers of `GlobalTentativeInformationContainer`.
- Timer slot 18, `AssignInformation` slots 9 and 18, and `Array2DInformation`
  slots 9 and 12 were not read in full.

## Reproduction

Decode each body from its file offset with Capstone in 32-bit mode, starting
at the VA given and stopping at the return.

```text
tables        0x0110F78C 0x0110F87C 0x0110F8F4 0x0110F974 0x0110FD2C
              0x0110FF84 0x0110FFFC 0x0110F218 0x0111008C 0x011100A4
type maps     0x00D20190 0x00D260D0 0x00D26350
integer24     0x00D25720 0x00D295A0 0x00D29660 0x00D295D0 0x00D2C0D0
              0x00D11DB0 0x00D11D60 0x00D2FC50 0x00D2F970 0x00D2F990
integer16     0x00D294B0 0x00D11CF0
timer         0x00D28530 0x00D28540 0x00D2D6F0 0x00D2DE50
2Darray       0x00D24670 0x00D23A40 0x00D23B00 0x00D25C60 0x00D22E40
              0x00D22F10 0x00D20D70 0x00D20E40 0x00D2E360 0x00D2E4D0
              0x00D20670 0x00D2E560 0x00D2E620 0x00D2E760 0x00D2E860
member        0x00D287F0 0x00D255D0 0x00D2B690 0x00D2B810 0x00D2B6C0
              0x00D2CC70 0x00D2FD50 0x00D286B0 0x00F2D370
assign        0x00D21CA0 0x00D25960
reserve       0x00D1F3B0 0x00D1F450 0x00D25F90 0x00D20F10 0x00D20FD0
              0x00D21930 0x00D235B0 0x00D236E0
shared        0x00D25900 0x00D258E0 0x00D272D0 0x00D27570 0x00D25DB0
container     0x00D15610 0x00D13560 0x00D13600
```

Read the pointer cells `0x0130D83C` to `0x0130D84C` and `0x0130DA6C` to
`0x0130DA94`, the bytes at `0x0130D423`, `0x0130D788`, `0x0130D78C`,
`0x0130D798` and `0x0130D79C`, the literal at `0x0110F1B8`, and the cells at
`0x0110F9EC` and `0x0110F9F0`. Search the file for the little-endian dwords
`0x0130DA90` and `0x0130DA94` to list their operands.

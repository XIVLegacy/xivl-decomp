# Native bonus point and error dialog widgets

This page covers three C++ window classes and two helper classes that share
their namespace.

- `BonusPointAssignWidget` and `BonusPointReductionWidget` are unfinished. Their
  pools are the constants 30 and 20, every current value is 0, and no button
  sends anything.
- `ErrorDialogWidget` shows one fixed text and one button that hides it.
- `WidgetTask` is the per frame task interface of native widgets.
- `ItemDataManager` is a queued item sheet reader. It fills one `0x10C` byte
  record per item for the item search window and the native item lists.

No reachable creator of the three windows was found. The bonus point windows a
player sees are driven by Lua, as described in
`xivl-client-scripts:docs/bonus-point-assign-widget-contract.md`. The rules of
the native windows must not be applied to them. The packed bonus point codec
is not part of this page, because neither native window calls it.

## Input and method

`ffxivgame.exe` 1.23b, `15996808` bytes, image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VA. Functions were read as Capstone disassembly, tables and literals from
the PE sections. Class names and vtables come from `config/ffxivgame.rtti.json`
and `config/ffxivgame.vtable_slots.jsonl`. Forms were read with
`xivl extract-resource --as sqwt` and sheet definitions with `decode_document`
of `xivl-tools:tools/research/census_sheet_stack.py`.

The work is static. Nothing was observed in a running client. STATIC means
instructions or data, FORM means the decoded form, MEASURED means installed
sheet definitions, and INFERRED marks a step those reads do not state.

## Classes, forms and openers

STATIC. The factory kind, size and constructor agree with
`xivl-client-structs:manifests/native_widget_factory_kinds.json`.

| Class | Vtable | Kind | Bytes | Constructor | Form literal | `Init` slot 4 | `Operate` slot 11 |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| `BonusPointAssignWidget` | `0x00F9DB1C` | `0x14` | `0x460` | `0x00529BA0` | `\widget_c\BonusPointAssignWidget.form` | `0x00507320` | `0x00500760` |
| `BonusPointReductionWidget` | `0x00F9DBC4` | `0x15` | `0x3A0` | `0x00529C30` | `\widget_c\BonusPointReductionWidget.form` | `0x00507A10` | `0x004F6440` |
| `ErrorDialogWidget` | `0x00F9E3B4` | `0x06` | `0x240` | `0x0052A160` | `\widget\ErrorDialogWidget.form` | `0x00509070` | `0x005011E0` |

The other slots are the shared defaults, apart from the destructor. Cancel is
`0x004F5450`, a jump to Close. Close is `0x004F5460`, which removes the widget
from its host. The frame slot 5 is an empty return.

| Kind | Opener |
| --- | --- |
| `0x14` | row 3 of the [MainMenu table](../resource/native-widget-factory.md#mainmenu-table) |
| `0x15` | `Button_Shake` of `BonusPointAssignWidget`, `0x005007CA` |
| `0x06` | none with a constant kind |

The script operation of `_progFunc` can pass any kind, but
[no client script uses it](../resource/native-widget-factory.md#_progfunc-operation-0-callers).
The MainMenu widget has
[no reachable creator](../resource/native-widget-factory.md#kind-0x3c-creator).
INFERRED: none of the three windows opens in the shipped client.

The form-ready step, the parent busy byte, the Owner link and the removal order
are the [shared life cycle](native-social-and-support-widgets.md#shared-life-cycle).
All three `Init` functions return 1, so the window is shown once its form is
ready. Each of them also requests IsModal 1 on its own window at the start
(`0x00507369`, `0x00507A59`, `0x005090B8`).

## BonusPointAssignWidget

### Rows

STATIC. `0x004ED120` fills twelve rows at widget `+0x234` with stride `0x2C`.
`Init` binds the named controls. The suffix of row `i` completes each name.

| Row | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Suffix | STR | VIT | DEX | INT | MND | PIE | FIRE | WATER | THUNDER | WIND | EARTH | ICE |
| Id | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 12 | 11 | 9 | 10 | 8 |

| Row offset | Content |
| ---: | --- |
| `+0x00` | parameter id |
| `+0x04`, `+0x08` | name and element of `TextBlock_CurrentValue_*` |
| `+0x0C` | s16 current value |
| `+0x10`, `+0x14` | name and element of `TextBlock_AfterUseValue_*` |
| `+0x18`, `+0x1C` | name and element of `TextBlock_UsePoint_*` |
| `+0x20` | s16 points placed |
| `+0x24`, `+0x28` | name and element of `Button_PointPlus_*` |

| Widget offset | Content |
| ---: | --- |
| `+0x230` | s16 remaining points for rows 0 to 5 |
| `+0x232` | s16 remaining points for rows 6 to 11 |
| `+0x444` | `TextBlock_Remaining_Status` |
| `+0x448` | `TextBlock_Remaining_Attribute` |
| `+0x44C` | `Button_Shake` |
| `+0x450` | `Button_Redo` |
| `+0x454` | `Button_Complete` |
| `+0x458` | `Button_Cancel` |

`Init` writes each `TextBlock_ParameterTitle_*` once as `@6911/i<id>`
(`0x00507739..0x0050778F`), so the screen order differs from the id order. The
[text form](../net/current-recruitment-member-count.md) `@row/iN` passes `N` as
an integer argument. `Init` then runs the reset.

### Reset

STATIC. `0x00500650` runs from `Init` and from `Button_Redo`.

1. Set all twelve current values to 0.
2. Set all twelve placed counts to 0.
3. Set the remaining points to 30 at `+0x230` and 20 at `+0x232`
   (`0x005006FF`, `0x00500708`).
4. Write the texts.
5. Run the button enable rule.
6. Set `Button_Shake` IsEnabled to true.

The reset takes a handle from the player route state at `P+0x510` through
`0x00577BD0` and releases it without a read. It does so once for the whole reset
and once per row. No player value reaches the widget.

### Texts

STATIC. `0x004F6000` writes every number with the format `%d`.

| Control | Value |
| --- | --- |
| `TextBlock_Remaining_Status` | `+0x230` |
| `TextBlock_Remaining_Attribute` | `+0x232` |
| `TextBlock_CurrentValue_*` | row `+0x0C`, always 0 |
| `TextBlock_AfterUseValue_*` | the constant 0 (`0x004F6107`) |
| `TextBlock_UsePoint_*` | row `+0x20` |

The after use text does not follow the placed points.

### Operate

STATIC. `0x00500760` compares the source element in this order.

| Source | Effect |
| --- | --- |
| `Button_Cancel` | calls Close through slot 13 |
| `Button_Shake` | opens kind `0x15` with this widget as parent, sets the child flag `0x01000000` and adds 1 to the parent busy byte `+0x22C` |
| `Button_Redo` | runs the reset |
| `Button_Complete` | calls Close through slot 13 |
| `Button_PointPlus_*` | places one point, then runs the enable rule |
| anything else | runs the enable rule |

Placing a point follows these rules.

1. Rows 0 to 5 use the pool at `+0x230`. Rows 6 to 11 use the pool at `+0x232`.
2. When the pool is 0 or less, nothing changes.
3. Otherwise the pool loses 1, the row count gains 1 and all texts are written.

There is no cap per row and no cost table. The check `0x004F6190` receives the
row id and count, discards its inner result and always returns 1. The inner
routine `0x004F5FA0` always returns 0.

The enable rule `0x004ED490` sets `Button_Redo` and `Button_Complete` IsEnabled
to false when all twelve counts are 0, and to true otherwise. The Plus Buttons
are never disabled.

`Button_Complete` takes and releases the player handle, then closes. It does not
read the placed counts. No packet, Lua callback or work write follows.

The row search has an off by one bound. It compares 13 entries
(`0x0050088A`), and the last one reads widget `+0x46C`, past the `0x460` byte
object. INFERRED: this has no effect unless that memory equals the source
pointer.

FORM. The form holds twelve `Button_PointMinus_*` controls with Visibility
Collapsed. The class does not bind them, so placed points can only be taken back
with Redo. All listed Buttons use the command `UICommands.Operate`.

## BonusPointReductionWidget

STATIC. `0x004ED500` fills twelve rows at `+0x238` with stride `0x1C`, in the
same row order and with the same ids.

| Row offset | Content |
| ---: | --- |
| `+0x00` | parameter id |
| `+0x04`, `+0x08` | name and element of `TextBlock_CurrentValue_*` |
| `+0x0C` | s16 current value |
| `+0x10`, `+0x14` | name and element of `TextBlock_AfterUseValue_*` |
| `+0x18` | s16 placed points |

The titles are again `@6911/i<id>`. `Init` ends with `0x00500930`, which sets
all current values and placed counts to 0. It then computes four numbers.

| Offset | Value | Control element | Control |
| ---: | --- | ---: | --- |
| `+0x230` | 30 | `+0x388` | `TextBlock_Remaining_Status_1` |
| `+0x232` | 30 plus the placed counts of rows 0 to 5 | `+0x38C` | `TextBlock_Remaining_Status_2` |
| `+0x234` | 20 | `+0x390` | `TextBlock_Remaining_Attribute_1` |
| `+0x236` | 20 plus the placed counts of rows 6 to 11 | `+0x394` | `TextBlock_Remaining_Attribute_2` |

The counts were just cleared, so the four texts are 30, 30, 20 and 20.
`0x004F6270` writes them, the current values and the constant 0 for each after
use text. `Button_Complete` at `+0x398` is then enabled.

The class has no way to choose a parameter. It does not read its parent, so the
points placed there do not appear here.

`Operate` `0x004F6440` knows two sources. `Button_Cancel` at `+0x39C` closes.
`Button_Complete` takes and releases the player handle and closes. Any other
source does nothing. The close removes only this window, so the parent keeps its
state. Nothing is sent and no result is passed back.

## ErrorDialogWidget

STATIC. This class is separate from the ErrorDialogManager windows of
[the lobby refusal route](../net/lobby-dial-refusal-and-error-text-suffix.md#errordialogmanager-form-and-button-result)
and from the connection error windows of
[zone link loss](../net/zone-link-loss-error.md).

The constructor clears the three element pointers. `Init` `0x00509070` does the
following in order.

1. Hide the window through `0x004FFE90`.
2. Bind `Button_1` at `+0x234`, `TextBlock_GuildText` at `+0x230` and
   `IconControl_InfoIcon` at `+0x238`.
3. Set the icon Visibility to 0, Collapsed.
4. Set the Content of `Button_1` to `@1005` (`0x005091EB`).
5. Call the message setter with text id 10610 (`0x00509258`).

The message setter `0x005011F0` takes a text id, writes `@<id>` to the text
control and shows the window through `0x004FFE30`. The call in `Init` is its only
`rel32` caller, and no data word holds its address. So the class shows text
10610 and has no input for an error code.

`Operate` `0x005011E0` hides the window for every source. It does not test the
source, does not remove the widget and does not report a result. The widget
stays in its host slot with the hidden flag `0x20` set in `+0x224`. Cancel and
Close still remove it.

FORM. `Button_1` uses `UILuaCommands.Operate`. That command is registered with
code 1 (`0x00F0F279..0x00F0F29B`), the same code as `UICommands.Operate`.

## WidgetTask

STATIC. The vtable `0x00F9D298` has two slots, the destructor `0x004EC420` and
a pure virtual `Run`. Two classes derive from it directly.

| Class | Vtable | `Run` |
| --- | --- | --- |
| `ExcelReader` | `0x00F9D59C` | `0x0051A430` |
| `ItemList` | `0x00F9D5C4` | `0x005160E0`, a thunk to `0x00515F50` of its `ItemDataManager` at `+0x14` |

`EquipWidgetItemList` (`0x00F9D654`) derives from `ItemList` and keeps its `Run`.

A widget holds its tasks as a pointer array at `+0x1B8` with a count byte at
`+0x22D`. The array has room for six pointers before the form name at `+0x1D0`.
The inline registrations test no bound.

The host walks its 121 widget slots from `+0xC4` and calls slot 39 of each
present widget (`0x0066F3A9..0x0066F3CB`). The shared slot 39 is `0x004F5390`.

1. Return when `+0x224` has bit 30, removed.
2. Return when `+0x224` lacks bit 28, form ready.
3. Call `Run` on each task in registration order.
4. Call the widget frame slot 5.

A task has no return value and no way to leave the array. It ends with its
widget. The three window classes above register no task.

A scan of `.text` for byte additions to `+0x22D` finds these inline registration
sites. Two add helpers, `0x004F5350` and `0x004FCE90`, have no `rel32` caller and
no data reference.

| Owner | Tasks | Site |
| --- | --- | --- |
| `EquipWidget` | its item list | `0x00515F2A` |
| `ItemListWidget` | five item lists | `0x0050ACEA` |
| `ActionEquipWidget` | one sheet reader | `0x00524E31` |
| `JournalDetailWidget` | one sheet reader | `0x00528972` |
| `QuestDetailWidget` | reader `+0x23C` in `Init`, reader `+0x750` in its batch callback | `0x00520F73`, `0x0052113D` |
| the widget at `MapMenuSelectPiece` `+0x08` | the two readers of that object, `+0x14` and `+0x528` | `0x005176E2`, `0x00517701` |

Other widgets call `Run` from their own slot 5, among them `CaptionWidget`
(`0x004ED7D0`), `TutorialWidget` (`0x004F5180`) and the item search window
(`0x00525E50`).

## ExcelReader

The item reader is built on this class, so its rules come first. STATIC.

| Offset | Content |
| ---: | --- |
| `+0x004` | 15 sheet names of `0x54` bytes |
| `+0x4F0` | sheet count |
| `+0x4F4` | mode |
| `+0x4F8` | listener, an `ExcelListenerInterface` |
| `+0x4FC` | vector of requests, `0x10` bytes each |
| `+0x50C` | client object that owns the `ExcelModule` at `+0x174F8` |
| `+0x510` | hold byte |

A request is the sheet slot at `+0x00`, the row id at `+0x04`, the row handle at
`+0x08`, the exists byte at `+0x0C` and the tested byte at `+0x0D`.
`0x0051B490` appends one.

`Run` does nothing while the hold byte is 1, the sheet count is 0 or less, or
the queue is empty. Modes other than 0 and 1 also do nothing.

Both modes first resolve every sheet name through the module. One missing sheet
ends the call, and the next frame tries again. For a request without a handle
they test once whether the id is in a range of the sheet (sheet slot 15,
`0x00CAF570`). If it is, they ask for the row through sheet slot 6. A null
result means not loaded yet, see
[unresolved rows](item-sheet-record-fields.md#unresolved-rows).

| Mode | Routine | Delivery |
| ---: | --- | --- |
| 0 | `0x00519010` | Waits until every existing row is loaded. Calls listener slot 2 once, sets the sheet count to 0, releases the rows, empties the queue and clears the hold byte. An id outside the sheet does not block it. |
| 1 | `0x005172A0` | Visits at most 8 requests per call. Delivers each loaded row through listener slot 1, then releases and erases it. A row that is not loaded stops later deliveries in that call, but later rows of the 8 are still requested. |

In mode 1 a request for an id outside the sheet stays in the queue and is passed
over.

## ItemDataManager

### Object and setup

STATIC. The class implements `ExcelListenerInterface`. Its vtable `0x00F9D5A8`
holds the destructor `0x0052F600`, the row callback `0x005012D0` and an empty
batch callback `0x004EDDD0`. The constructor is `0x005224D0`.

| Offset | Content |
| ---: | --- |
| `+0x004` | `ExcelReader`. Its hold byte is at `+0x514` |
| `+0x518` | vector of item records, `0x10C` bytes each, reserved for 64 |
| `+0x528` | vector of waiting listeners, listener pointer and record index |
| `+0x538` | index of the record being filled, also the count of finished records |
| `+0x53C` | stage of that record |

`0x004EDB60` stores the client object, makes the manager its own reader's
listener, selects mode 1 and registers the sheets `_item`, `itemData`,
`equipment`, `weapon`, `armor` and `accessory` as slots 0 to 5.

It is embedded in the item search window of kind 1 at `+0x8D8` (RTTI
`ItemSearchListWidget`), in each of the five `ItemList` objects of
`ItemListWidget` and in the one `EquipWidgetItemList` of `EquipWidget`. Of these
three widgets, only kind 1 has a
[reachable constant creator](../resource/native-widget-factory.md#creators).

### Request

STATIC. `0x00525630` takes an item id and an `ItemDataListenerInterface`.

1. Search the records for the id (`0x004F75D0`).
2. If it is present, append the listener with that index and stop. No row is
   requested again.
3. Otherwise append the listener with the next index, append a record that holds
   the id, and queue the rows below.

| Item id | Rows queued, in order |
| --- | --- |
| any | `_item`, `itemData` |
| 3010000 to 3029999 | then `equipment` |
| 3900000 to 7999999, except 3940000 to 3949999 | then `equipment`, `weapon` |
| 8000000 to 8999999 | then `equipment`, `armor` |
| 9000000 to 9079999 | then `equipment`, `armor`, `accessory` |
| 9080000 to 9999999 | then `equipment` |

The record constructor `0x0052C9B0` runs on a stack buffer. It writes -1 to the
dwords at `+0x44`, `+0x48`, `+0x4C` and `+0x5C` to `+0x70`. It clears the other
fields listed on this page except `+0x30` and `+0x8C` to `+0xD3`, which it does
not write. `0x00525630` does not clear the buffer either. So `+0x8C` to `+0x98`
hold no defined value for ids that queue no `equipment` row, and `+0x9C` and
`+0xA0` hold none outside 3010000 to 3029999.

### Row callback

STATIC. `0x005012D0` does not look at the sheet slot of the delivered row. It
uses its own stage number and always reads queue entry 0. It adds 1 to the stage
after each row. The record is finished when the stage reaches this count.

| Item id | Rows needed |
| --- | ---: |
| 9000000 to 9079999 | 5 |
| 3900000 to 9999999 otherwise, except 3940000 to 3949999 | 4 |
| 3010000 to 3029999 | 3 |
| any other | 2 |

A finished record resets the stage to 0 and adds 1 to `+0x538`.

Two latent faults follow from this design.

- Ids 9080000 to 9999999 queue three rows but need four. The first row of the
  next item would complete them. The next record would then read its `itemData`
  row in stage 0, and each later row one stage too early.
- An id outside one of its sheets leaves an entry with a null handle at the front
  of the queue. The callback still reads entry 0 when a later row is delivered,
  and the cell getter `0x004F73C0` does not test the handle. INFERRED: that read
  faults.

MEASURED. The installed definitions trigger neither. No `_item` block covers
9080000 to 9999999, and every id in an `_item` block is inside a block of each
sheet its range queues.

### Record fields

STATIC. Types are the width taken from the cell. `trunc` drops the fraction.

| Stage | Record offset | Column | Conversion |
| --- | --- | --- | --- |
| 0 `_item` | `+0x04` | 1 | dword |
| 0 | `+0x10A`, `+0x10B` | 2, 3 | byte |
| 1 `itemData` | `+0x08`, `+0x0C` | 40, 36 | dword |
| 1 | `+0x10`, `+0x14`, `+0x18` | 48, 47, 46 | dword |
| 1 | `+0x1C`, `+0x20` | 44, 45 | dword |
| 1 | `+0x24`, `+0x28`, `+0x2C`, `+0x30` | 65, 66, 64, 67 | dword |
| 1, ids 3010000 to 3029999 | `+0x9C`, `+0xA0` | 59, 61 | float, trunc |
| 1, ids 4100000 to 4109999 | `+0x38`, `+0x3C` | 53, 50 | float, trunc |
| 1 | `+0xD8` | 140 | word |
| 2 `equipment` | `+0x5C + 4k` for `k` 0 to 5 | 79 + 2k | dword |
| 2 | `+0x74 + 4k` for `k` 0 to 5 | 80 + 2k | s16 |
| 2 | `+0x8C`, `+0x94` | 77, 75 | dword |
| 2 | `+0x90`, `+0x98` | 78, 76 | s16 |
| 2 | `+0xD5` | 138 | byte |
| 2 | `+0xD6` | 139 | word |
| 3 `armor` | `+0x38` | 116 | s16 |
| 3 | `+0x44`, `+0x48`, `+0x4C` | 121, 123, 125 | dword |
| 3 | `+0x50`, `+0x54`, `+0x58` | 122, 124, 126 | s16 |
| 4 `accessory` | `+0xD4` | 129 | byte |

For ids 9000000 to 9079999 stage 3 reads the `armor` columns above. Stage 3 for
the `weapon` sheet depends on the id.

| Item id | `+0x38` | `+0x3C` | `+0x40` |
| --- | --- | --- | --- |
| 3910000 to 3939999 | column 135, s16 | not written | not written |
| 6000000 to 6999999 | column 94, u16 | column 95, u16 | column 101, u16 |
| 7000000 to 7999999 | column 96, u16 | column 97, u16 | column 102, u16 |
| 4100000 to 4109999 | kept from stage 1 | kept from stage 1 | not written |
| other weapons | column 135, s16 | ceiling of column 136 times 10 | column 141, s16 |

Except for 4100000 to 4109999, the weapon stage also writes columns 106, 108 and
110 as dwords to `+0x44`, `+0x48` and `+0x4C`. Columns 107, 109 and 111 go to
`+0x50`, `+0x54` and `+0x58` as `trunc(value * 100 + 0.5)`. The weapon ids
4100000 to 4109999 read nothing in stage 3, but the row is still needed.

### Notify, hold and clear

STATIC. `0x00515F50` is the frame step. It runs the reader. If the hold byte is
0, it walks the waiting listeners from the front. For each one whose index is
below `+0x538`, it calls listener slot 1 with the manager, the record index and
the record, then erases it. It stops at the first unfinished index, so
notifications keep request order.

The hold byte stops both reading and notifying. `ItemListWidget` sets it to 1
while it adds a batch of items and to 0 after the last one
(`0x005258BE`, `0x0052591B`).

`0x005191F0` clears the manager. It empties the request queue, the listeners and
the records, sets the index and stage to 0 and clears the hold byte. The sheet
names stay registered.

`ItemList` slot 1 `0x004F7A20` is one listener. When the delivered index is the
last of its count, it also refreshes its list data and sets its complete byte at
`+0x55C`. The listener of the item search window is on
[item search kind code](../net/item-search-selected-item-kind.md#copy-into-the-list-element).
The manager sends no packet and calls no Lua.

## Open

- The words behind text ids 1005, 6911 and 10610.
- The meaning of the sheet columns beyond their widths. Only the copies were
  read.
- Whether any computed address reaches `0x005011F0` or an opener of kinds `0x06`
  and `0x14`.
- The record fields at `+0x34` and `+0xDC` to `+0x108`, which this reader leaves
  0, and `+0xA4` to `+0xD3`, which it never writes. Other writers were not
  searched.
- The five `ItemList` type arms at `0x004EE590` to `0x004EE8D0` were not listed.
- Any limit on growth of the record vector past its reserve of 64, or of the
  request vector past its reserve of 32 (`0x00522498`).

## Reproduction

1. Check the executable digest.
2. Dump 40 dwords at the three window vtables, 3 at `0x00F9D5A8` and 2 at
   `0x00F9D298`.
3. Disassemble the constructors, `Init` and `Operate` functions in the class
   table, then `0x00500650`, `0x00500930`, `0x004F6000`, `0x004F6270` and
   `0x004ED490`.
4. Read the control name pointers from `0x0126A9B4` to `0x0126AB60`.
5. Disassemble `0x004F5390`, `0x0051A430`, `0x005172A0`, `0x00519010`,
   `0x00525630`, `0x005012D0` with its jump table at `0x00501898`,
   `0x00515F50`, `0x004EDDE0` and `0x004EDEE0`.
6. Decode the six sheet definitions and compare their blocks with the id ranges.

# Native action equip widget: command sheet reads and list filter

The retail 1.23b client has a C++ `ActionEquipWidget` that reads
`gameCommandBasic` without going through Lua. It lists command IDs from a
fixed range table, one range per combo box category, sets the list item
`visibility` property to 1 only for acquired commands, and marks the ones
already on a battle slot.

The Lua `ActionSettingWidget` path is separate and is described in
`xivl-client-scripts:docs/action-bar-placement.md`. Command cost and recast
getters are described in
`xivl-client-scripts:docs/command-cost-and-recast.md`. The carrier and the
factory kind of the native widget are in
[the drag and drop pipeline](../input/sqwt-drag-drop-pipeline.md) and
[the native widget factory](../resource/native-widget-factory.md).

## Binary and method

`ffxivgame.exe`, image base `0x00400000`, SHA256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VA. Functions were read with Ghidra CLI `decompile` and
`disasm`, instruction bytes with zword `instructions_at`, and tables and
literals by reading the PE sections directly. Vtable ownership comes from
`config/ffxivgame.vtable_slots.jsonl`. Sheet column numbers are the numbers
the client passes to its cell accessor. No live client was observed.

## Objects and functions

| VA | Vtable position | Observed role |
| --- | --- | --- |
| `0x005239C0` | `ActionEquipWidget` `0x00F9D72C` slot 4 | resolves named form elements and builds the first list |
| `0x00525010` | same vtable, slot 14 | reacts to the category combo box and to the list box |
| `0x00521BA0` | direct call | builds the list rows for one category |
| `0x0051B490` | direct call | appends one (sheet, ID) entry to a row vector |
| `0x00518250` | `ActionEquipWidget` `0x00F9D718` slot 2 | writes list items from the row vector |
| `0x00500310` | `0x00F9D72C` slot 31 | reveals and marks list items |
| `0x005002C0` | `0x00F9D72C` slot 20 | picks the slot record for the help panel |
| `0x004ECA80` | direct call | writes the help panel |
| `0x004F6C00` | direct call | binds `gameCommandBasic` to the equipped slot manager |
| `0x00500C90` | direct call | copies sheet cells into one slot record |
| `0x00508D20` | `EquipSkillManager` `0x00F9D638` slot 1 | calls `0x00500C90` and then redraws the slot |

`0x0051B490` is generic. Other callers pass sheets such as `marketItem`,
`materia`, `guildleve_UI` or `quest_reward`, so it is not by itself a
`gameCommandBasic` read. `0x004F6C00` stores its two arguments at `+0xCF0` and
`+0xCF4` of the manager. `0x00508D20` makes a virtual call through the pointer
at `+0xCF4`.

## Category selects an ID range

`0x00521BA0` takes a category number. It returns without work when the number
equals the value at widget `+0xE64`. Otherwise it clears the row vector,
names the sheet `gameCommandBasic` (`0x00F93834`), and appends every ID in the
inclusive range at `0x00F9D2E8 + 8 * category` through
`0x00F9D2EC + 8 * category`. It makes no bounds check on the category.

`0x005239C0` sets `+0xE64` to -1 and passes category 0. `0x00525010` passes
its third argument when the sender is `ComboBox_CategorySelection`
(widget `+0x754`). That the argument is the selected index is INFERRED.

| Category | Range in the table | Column 38 of rows in range | English skill name |
| ---: | --- | --- | --- |
| 0 | 26681-26860 | 3 | Sword |
| 1 | 26501-26680 | 2 | Hand-to-Hand |
| 2 | 26861-27040 | 4 | Axe |
| 3 | 27581-27760 | 8 | Polearm |
| 4 | 27401-27580 | 7 | Archery |
| 5 | 27941-28120 | 10 | Shield |
| 6 | 28801-29140 | 23 | Conjury |
| 7 | 28461-28800 | 22 | Thaumaturgy |
| 8 to 18 | 29800-29899 (the same pair in each entry) | 0, 29-36, 39-41 | crafting, gathering, and value 0 |

The ranges are read from the executable. The last two columns come from
`xivl-client-data:csv/gameCommandBasic.csv` (SHA256
`4D2D75D88E96D56D1B4812B27D1D8CBA68919EC9A4D4E2527647F4AE38CF7424`) and
`xivl-client-data:csv/xtx_text_skillName.csv` (SHA256
`170FD51685AB160989DD836C1D67DDF87E95627180CF17AB86DEE271D04AB746`), both
local extraction rows. Each range holds only some of its IDs as rows.

Selecting any category from 8 to 18 therefore enumerates one shared block.
No code in `0x00521BA0` or `0x00518250` narrows that block by column 38.
The combo box labels come from the form and were not read, so the pairing of
a label with a category number is not established.

## Columns read for a list item

`0x00518250` walks the range length again and, for each row vector entry
whose byte at `+0x0C` is nonzero, writes one list item.

| Item property | Source |
| --- | --- |
| `ActionName` | text reference `@1104/i<command ID>` |
| `SkillIcon` | column 36 |
| `ListStyle` | the `TBL_null` literal |
| `visibility` | 0 |

`xtx/_text_ui` row 1104 is a named sheet reference to `xtx/command`
(`xivl-client-data:csv/xtx__text_ui.csv`, SHA256
`23762A422118D99C4144A48B3495C52511B1B1B865E4FC50FDC61A973E3C6ECE`), so
`ActionName` resolves to the command name.

The function also fetches the column 38 cell at `0x00518361-0x0051836A` and
does not use the result before the next call overwrites the register.

Item 0 is written separately by `0x004EC8B0` with `IconVisibility`,
`CostVisibility` and `CostTitleVisibility` of 0 and command ID 0 at widget
`+0xB44`. The command ID of item `i` is stored at `+0xB44 + 4 * i`.

The list item path reads no level, class, cost or recast column.

## Ownership filter and equipped mark

`0x00500310` visits list items from index 1.

1. It calls `0x00573760` with the item command ID. If the result is not 1, the
   item keeps `visibility` 0.
2. If the ID passes, `0x004F5D50` searches the 30 battle slot commands for it.
   On a match the item gets `ListStyle` `TBL_equippedItem`.
3. It sets `visibility` to 1.

`0x00573760` returns 0 when the player work handle is empty and 1 when the ID
is greater than 30000. Otherwise it reads element `ID - 26001` of work ID
3001. `chara/player/playerbaseclass.lua:1037-1041` of the decoded corpus binds
3001 to `charaWork.commandAcquired`. The same element is read by
`isCommandAcquired` (`charabaseclass_cliprog.lua:205-229`), which indexes
`ID - 26000` from one. The boundary differs: the script returns true for ID
30000, the native function only above it.

INFERRED. `visibility` 0 hides an item and 1 shows it. The form binding that
consumes the property was not read. Under that reading the native list shows
acquired commands only, and marks rather than removes equipped ones.

Neither `0x00518250` nor `0x00500310` compares a command level or class with
the player. The equipped search covers the battle slots only, not the other
two slot groups.

## Slot groups

`0x00500EE0`, called from `0x005239C0`, refreshes three groups of slot
records. Records are `0x24` bytes each.

| Group | Records | Source getter | Work IDs and script names | Form buttons |
| ---: | ---: | --- | --- | --- |
| 0 | 30 | `0x005737A0` | 3004 `commandBorder`, 3002 `command` | `Button_BattleCommand` |
| 1 | 10 | `0x00573610` | 1002 `parameterSave.constanceCommandSlot_commandId` | `Button_PropertyCommand` |
| 2 | 10 | `0x00573640` | 1003 `parameterSave.giftCommandSlot_commandId` | `Button_ProductionCommand` |

The script names are the `_bindWork` calls in the decoded
`chara/player/playerbaseclass.lua`. Group 0
reads `command[commandBorder + i]` and keeps the low 20 bits, matching the
indexing of `getCustomCommand` in `charabaseclass_cliprog.lua`.

## Columns read for an equipped slot

`0x00500C90` copies these cells from the loaded `gameCommandBasic` row.
`0x004ECA80` writes the help panel from the record.

| Column | Record offset and width | Panel use in `0x004ECA80` |
| ---: | --- | --- |
| 119 | `+0x00`, byte | `TextBlock_AbilityCost`, written without a zero test |
| 39 | `+0x01`, byte | `TextBlock_BestLevel` and `Grid_BestLevel`, only when not 0 |
| 38 | `+0x04`, 16 bits | `TextBlock_SkillName` as `@10212/i<value>`, only when not 0 |
| 40 | `+0x06`, 16 bits | `TextBlock_Compatibility` and `Grid_Compatibility`, text `@10213/i<col40>/i<col38>/i0`, only when not 0 |
| 115 | `+0x08`, 16 bits | `TextBlock_TpCost` and `Grid_TPCost`, only when not 0 |
| 114 | `+0x0A`, 16 bits | `TextBlock_MpCost` and `Grid_MPCost`, only when not 0 |
| 36 | `+0x10`, 32 bits | slot icon, through `0x00500470`, `0x00500510` and `0x00500570` |
| 76 | `+0x14`, float | `TextBlock_CastTime` as `@10211/s<value>` |
| 79 | `+0x18`, float | `TextBlock_RecastTime` as `@10211/s<value>` |

The panel name is `@1104/i<command ID>`, with the ID taken from record
`+0x0C`.

Two behaviors differ from the script help panel.

- The MP figure is the column 114 value as stored. No call to
  `calculateCommandCost` or any other scaling lies between the cell and the
  text. The script panel passes column 114 through that function.
- Cast and recast share one test (`0x004ECD85-0x004ECD95`). When column 76
  equals 0.0, both `Grid_CastTime` and `Grid_RecastTime` are hidden, so a
  command with a recast and no cast time shows neither.

INFERRED. Column 119 is the cost in ability points of equipping the command.
The evidence is the target control name `TextBlock_AbilityCost` only.

`0x005002C0` takes a button tag from element `+0x29C` and acts only on tags 1
to 100. `0x00506810` assigns tag `100 * group + slot + 1`, so this function
serves group 0 alone. It passes no record when bit 1 of the record flag byte at
`+0x20` is clear or bit 0 is set, and otherwise passes the record only when the
pending ID at `+0x1C` is 0.

## List box selection

For a list box event, `0x00525010` reads the item index, takes the command ID
at `+0xB44 + 4 * index`, and calls `0x0059F670` with a leading argument of 5
and four values: a group code, the selected slot number counted from 1, the
command ID and 0. The group code
comes from the table at `0x00F9FDAC`, which holds 0, 2 and 1 for groups 0, 1
and 2. Item 0 supplies command ID 0. The function makes no level, class or
ownership test of its own.

## Reproduction

Decompile the functions in the table and match the sheet literal
`gameCommandBasic` at `0x00F93834` (used by `0x00521BA0`) and at `0x00F94EE4`
(used by `0x004F6C00`). Read 19 pairs of 32-bit values at `0x00F9D2E8`. In
`0x00500C90` match the column constants pushed before each cell accessor call.

## Not established

- Whether a mouse and keyboard session ever creates this widget.
- What sets the row entry byte at `+0x0C`. That it means the sheet row exists
  is not confirmed, so the treatment of IDs without a row is not established.
- When the client calls `0x00500310`.
- The combo box labels and their order.
- The binding that consumes the list item `visibility` property.
- The names and effect of the calls made after the list is filled and on
  selection, and the wire form of any equip request.
- Whether a level or class test is applied by the server or by another client
  path when a command is equipped.
- The use of columns other than those listed. Only the functions above were
  read, not every `gameCommandBasic` consumer in the client.

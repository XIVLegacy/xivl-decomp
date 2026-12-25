# Native social and support desk widgets

Seven C++ widget classes cover the party row menu, the linkshell row menu, the
linkshell member list, the NPC linkshell list, the friend row menu, the GM call
window and the support information window. In the 1.23b client they are
unfinished. The lists hold fixed sample rows. The action buttons close the
window, open another native window or do nothing. No traced handler sends a
packet, calls Lua or changes client state. No reachable creator of their root
exists either.

The windows a player sees are built from the `widget/` forms and are driven by
Lua and by the social module. Those are described in
[Support desk requests and replies](../net/support-desk-exchange.md),
[Friend list and ignore list window rows](../net/friend-and-ignore-list-rows.md)
and [Party roster order](party-roster-presentation.md). The rules below must not
be applied to them.

## Input and method

`ffxivgame.exe` 1.23b, `15996808` bytes, image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VA. Functions were read as Capstone disassembly, tables and literals from
the PE sections. Class names and vtables come from `config/ffxivgame.rtti.json`
and `config/ffxivgame.vtable_slots.jsonl`. The forms were read with
`xivl extract-resource --as sqwt` from `xivl-tools`. The work is static, and
nothing was observed in a running client. STATIC means instructions or data,
FORM means the decoded form or template, INFERRED and UNKNOWN are as in the
[evidence policy](../ai_agents/evidence-and-claims.md).

"No reference" below means that a scan of `.text` for `rel32` calls and jumps and
of the whole file for the 32-bit address found nothing. A computed address is not
excluded.

## Classes, forms and openers

STATIC. The kind, constructor and form of each class agree with
`xivl-client-structs:manifests/native_widget_factory_kinds.json`. Each
constructor pushes one `\widget_c\<class>.form` literal. The opener is the class
handler that passes the kind to `0x0066ECA0`, described in
[the native widget factory](../resource/native-widget-factory.md#creators).

| Class | Vtable | Kind | Constructor | `Init` slot 4 | Opened by |
| --- | --- | ---: | --- | --- | --- |
| `PartyManagerSubWidget` | `0x00F9F104` | `0x42` | `0x0052B180` | `0x0050F9F0` | `PartyManagerWidget` `Selection` `0x004FD0A0`, source `ListBox_PartyList`, row below the row count |
| `LinkshellListSubWidget` | `0x00F9EA74` | `0x33` | `0x0052AA60` | `0x0050E990` | `LinkshellListWidget` `Selection` `0x004FB750`, source `ListBox_Linkshell` |
| `LinkshellMembersListWidget` | `0x00F9EBC4` | `0x35` | `0x0052ABC0` | `0x005274F0` | `LinkshellListSubWidget` `Button_2`, `0x004FB68C` |
| `NpcLinkshellListWidget` | `0x00F9F05C` | `0x40` | `0x0052B0D0` | `0x0050F850` | row 11 of the MainMenu table |
| `AddressListSubWidget` | `0x00F9D87C` | `0x10` | `0x00529920` | `0x00506CF0` | list `Selection` of `AddressListWidget` (`0x00500610`) and of `IgnoreListWidget` (`0x004F7540`). Both override the same arm of their base class `Communication` (`0x004F6540`) |
| `SupportDeskGMCallWidget` | `0x00F9F9B4` | `0x52` | `0x0052BD30` | `0x00511F20` | `Button_Call` of the information window, `0x004FFA32` |
| `SupportDeskInformationWidget` | `0x00F9FA5C` | `0x53` | `0x0052BE00` | `0x005154A0` | `Selection` of `SupportDeskWidget`, `0x004FF780` |

The parents lead back to the MainMenu widget, kind `0x3C`. Its table opens
kinds `0x45` (`PartyRootWidget`), `0x69` (`LinkshellListWidget`), `0x19`
(`CommunityMenuWidget`), `0x40` and `0x54` (`SupportDeskWidget`). The party root
opens `0x43` (`PartyManagerWidget`, `0x005050EA`), and the community menu opens
`0x11` (`AddressListWidget`) and `0x2A` (`IgnoreListWidget`) at `0x004F6596` and
`0x004F65A9`. Kind `0x3C` has
[no reachable creator](../resource/native-widget-factory.md#kind-0x3c-creator).
INFERRED: none of the seven windows opens in the shipped client.

## Shared life cycle

STATIC. All seven share the command dispatcher `0x004FFF30`. Its id to slot table
is in [UICommands](../resource/native-widget-factory.md#uicommands).

1. An opener calls the factory, ORs `0x01000000` into child `+0x224` and adds 1
   to the parent byte `+0x22C`. A widget with that byte nonzero swallows command
   ids 1 to 17.
2. The form-ready callback `0x00506670` stores the Window at `+0x1A0`. With a
   parent at `+0x1A4`, it sets the parent Window as Owner. If the
   `0x01000000` flag is set, it subtracts 1 from the parent byte, clears the
   flag and sets IsModal to 1 on the child Window
   (`0x00506706..0x00506732`). It then calls `Init`, and shows the window
   through `0x004FFE30` when `Init` returns 1. All seven return 1.
3. Slot 13 (`Close`) by default is `0x004F5460`. It calls virtual `+0x28`, an
   empty return in all seven, and then the manager removal `0x0066F620` with the
   widget's own kind.
4. Slot 12 (`Cancel`) by default is `0x004F5450`, a jump to `Close`.
5. Removal clears the kind slot of the host and calls `0x005065B0`. That routine
   clears the Owner, unlinks the widget from its parent, removes every child in
   the same way, hides the window and sets bit 30 of `+0x224`.

So the parent byte blocks commands only while the child form is loading. After
that the child is modal.

The unlink `0x004FFD70` has a second subtraction from the parent byte. It tests
the `0x01000000` flag of the parent, not of the child. The form-ready callback
clears that flag on a widget that has a parent, and it returns early for a
removed widget. INFERRED: a child removed before its form is ready leaves the
parent byte raised, so that parent keeps ignoring commands.

None of the seven has a per frame or data driven refresh. Slots 5 to 10 are empty
returns in each vtable (`0x006CE2E0`, and `0x004F1420` for slot 8 of the member
list). List rows, texts and icons are written once, in `Init`. The only later
property write by a handler to its own window is IsEnabled of `Button_Send` in
the GM call window.

Visibility bytes below are 0 Collapsed, 1 Hidden and 2 Visible.

## PartyManagerSubWidget

STATIC. `Init` binds five Buttons and writes only the window position.

| Offset | Button | Form command | Form label |
| --- | --- | --- | --- |
| `+0x230` | `Button_SendTell` | Operate | `@10109` |
| `+0x234` | `Button_SendLetter` | Operate | none, Collapsed in the form |
| `+0x238` | `Button_ChangeLeader` | Operate | `@10108` |
| `+0x23C` | `Button_KickOut` | Operate | `@10107` |
| `+0x240` | `Button_Cancel` | Close | `@10110` |

`Operate` `0x004FCFF0` closes the window for each of the first four and does
nothing else. `Cancel` `0x004FD060` and `Close` `0x004FD080` also only close. No
leader test or member test exists, so no button is ever disabled by the class.

`Init` reads the selected row from `PartyManagerWidget` `+0x284`. It uses the
row only for the position, through `0x00504DC0`. With `PL` and `PT` the parent
Left and Top, `PH` the parent arranged height, and `W` and `H` the menu's own
arranged width and height:

1. `d` = 40 * row. When `d` > `PH` - 40, `d` = `PH` - 80.
2. Left = `PL` + 36 + 362. Top = `PT` + 64 + `d`.
3. `W` of 0 or less becomes 160, `H` of 0 or less becomes 100.
4. When Left + `W` > 1088, Left = 1088 - `W`. When Top + `H` > 629,
   Top = 629 - `H`.
5. When Top < 64, Top = 64.

## LinkshellListSubWidget

STATIC. `Init` binds `Button_1` to `Button_6` at `+0x230` to `+0x244`. It
collapses `Button_3` and `Button_5`. It places the window at parent Left + 240
and parent Top + 60, for every row. It casts the parent to
`LinkshellListWidget` but does not use the result, so the row that the parent
stored at its `+0x248` is not read.

`Operate` `0x00503EA0` compares the source with the six Buttons and passes the
matching index to `0x004FB670`, which uses the jump table `0x004FB6D8`.

| Button | Form label | Effect |
| --- | --- | --- |
| `Button_1` | `@1206` | closes |
| `Button_2` | `@1207` | opens the member list, kind `0x35`. The menu stays |
| `Button_3` | `@1209` | closes. Collapsed |
| `Button_4` | `@1211` | closes |
| `Button_5` | `@1210` | opens the confirm window, kind `0x34`. Collapsed |
| `Button_6` | `@1230` | closes. The form gives it the Close command |

The confirm window `DefaultAskWidget` calls back into its parent through slots
33 to 38. This class supplies them:

| Slot | Target | Rule |
| ---: | --- | --- |
| 33 | `0x004FB3C0` | question text = `@1213` |
| 34 | `0x004FB4D0` | answer rows: row 0 `Name` = `@1348`, row 1 `Name` = `@1349` |
| 35 | `0x004FB430` | Button Content: `@1348` for index 0, `@1349` for index 1. Any other index passes a text pointer that was never set (`0x004FB49E`) |
| 36, 37 | `0x00503ED0`, `0x00503F00` | closes kind `0x34`. Answer 0 also closes this menu |
| 38 | `0x00503F30` | closes kind `0x34` only |

Answer 0 has no further effect. The confirm window `Init` `0x005071F0` calls
slots 33 and 34. Its Operate `0x004ED090` calls slot 36 with the index of the
Button, its SelectionChanged `0x004ED0F0` calls slot 37 with the row, and its
Cancel `0x004ED0D0` calls slot 38.

## LinkshellMembersListWidget

STATIC. `Init` binds `TextBlock_OnlineMember` (`+0x234`), `ListBox_MembersList`
(`+0x238`) and the data maker `XmlData` (`+0x230`), then writes sample content.

- `0x00513D00` sets `TextBlock_LinkshellName` to the literal
  `Linkshell NAME123456` and `IconControl_Emblem` to icon 40101.
- `0x00522ED0` empties the row vector at `+0x250` and writes 15 equal rows.
- `TextBlock_OnlineMember` = `@228/i<+0x23C>/i<+0x240>`. Both values are 15.

Each row is written by `0x004FB7C0(row, online, rankIcon, name, colour)`:

| Attribute | Rule | Value passed |
| --- | --- | --- |
| `StatusIcon` | 385 when `online` is nonzero, else 386 | `online` is 1 |
| `RankIcon` | `rankIcon` when above 0 | 384 |
| `RankIconVisibility` | 1 (Hidden), written only when `rankIcon` is 0 or less | not written |
| `MemberName` | `@230/s<name>` | `NAME Name000000000` |
| `ItemColor` | the value as an integer | 1 |

INFERRED: the parameter name `online` comes from the attribute name
`StatusIcon`. The template binds `ItemColor` to the three visual opacity lanes of
the name. Rows keep the loop order 0 to 14, and no sort exists.

Each row also appends a 12 byte record to the vector: the row index at `+0x00`,
the constant 7 at `+0x04`, byte 0 at `+0x08` and byte 1 at `+0x09`. `Selection`
`0x005043C0` accepts only the member list box. It opens the member menu, kind
`0x36`, when record byte `+0x09` is nonzero and byte `+0x08` is 0. Before that it
stores 7 at `+0x24C`, the row at `+0x244` and the record dword `+0x04` at
`+0x248`. Every sample row passes the test. The meaning of the two bytes is
UNKNOWN.

`Close` `0x00517580` empties the vector and then closes. `Button_Back` has the
Close command in the form and is not bound by the class.

The refresh method `0x00527670` has no reference. Mode 2 writes the rows and the
count again. Mode 1 does the same after it removes data maker rows from index
`+0xDC` - 1 of the data maker down to 0. It skips that removal when the first
index is 0 or less. Any other mode does nothing.

## NpcLinkshellListWidget

STATIC. `Init` binds the data maker `XmlData` (`+0x230`), `ListBox_LinkshellList`
(`+0x234`) and `TextBlock_Message` (`+0x238`). It then does three things.

1. `0x004F1EE0` writes 33 rows, for index `i` from 0 to 32. `LsName` =
   `@3482/i<i>`, and `i` is stored in the dword array at `+0x240`. The row count
   goes to `+0x23C`. A count above 0 shows the list and collapses the message.
   Otherwise the list is collapsed and the message, `@3483` in the form, is
   shown. The count is a loop constant, so the message arm cannot run.
2. `0x004F2060` picks the `LsIcon` of each row from the C runtime `rand`
   (`0x009D576E`), called twice per row. When the first value is a multiple of 3
   the icon is 293. Otherwise it is 292 when the second value is a multiple of 3,
   and 291 when it is not.
3. `0x004F2150` picks the first row to focus, and `0x009637A0` writes it to the
   [`SqwtFocusedIndex`](../resource/sqwt-listbox-constructed-parts.md#bound-row-focus-and-viewport)
   of the list. The rule is the first index that is not a multiple of 3, else
   0. With 33 rows the result is 1. The rule does not read the icon that was
   picked. A second arm for the first index that is a multiple of 3 cannot run,
   because the loop skips those indices before the test (`0x004F217D`).

The class reads no player state. It does not test which NPC linkshells the player
holds, which are calling, or which have been read. INFERRED: the divisions by 3
stand in for the missing state tests.

`Selection` `0x004F1ED0` is an empty return. `Operate` is an empty return too.
Cancel and Close use the shared rules. The template has the storyboard commands
`UICommands.IconAnimeStart` and `UICommands.IconAnimeStop` (FORM), and the class
does not raise them. A thunk to `0x004F2060` at `0x004FCFE0` has no reference.

## AddressListSubWidget

STATIC. `Init` sets IsModal to 1, binds five Buttons and sets the Content of
`Button_Close` to `@1230`, which replaces the form label `@3716`. It then sets
the Buttons by the kind of the parent.

| Offset | Button | Form label | Friend list parent, `0x11` | Ignore list parent, `0x2A` |
| --- | --- | --- | --- | --- |
| `+0x230` | `Button_Tell` | `@3712` | Visible, enabled | Collapsed |
| `+0x234` | `Button_Letter` | `@3713` | Collapsed | Collapsed |
| `+0x238` | `Button_Party` | `@3714` | Visible, enabled | Collapsed |
| `+0x23C` | `Button_Delete` | `@3705` | Visible, enabled | Visible, enabled |
| `+0x240` | `Button_Close` | `@1230` | Visible, enabled | Visible, enabled |

Any other parent kind leaves the form state. No online test and no party test is
made.

The position uses a pair (`a`, `b`): (0, 80) for the friend list, (20, 40) for the
ignore list and (0, 0) for any other parent.

1. Left = parent Left + 420. When Left + 120 > 1152, Left = 1032.
2. Top = parent Top + `a`. When Top + `b` > 648 - `a`, Top = 648 - `b` - `a`.
3. When Top < 36, Top = 36.

`Operate` `0x004F5E00` acts only on `Button_Close`, which closes the window. The
Tell, Party and Delete Buttons send Operate and get no action, and the window
stays open. The form binds the Left key and the pad action `LLeft` to Cancel
(FORM), which closes the window.

## SupportDeskWidget as the data source

The two support windows depend on their parent, vtable `0x00F9F90C`, kind `0x54`.

STATIC. `Init` `0x00511BF0` only binds controls: `TextBlock_InformationTitle`
(`+0x230`), `TextBlock_Information` (`+0x234`), `Grid_Information` (`+0x238`),
`Grid_GMCall` (`+0x23C`), `ListBox_Information` (`+0x240`), `ListBox_GMCall`
(`+0x244`), and the data makers `DataMaker_ListBox_Info` (`+0x248`) and
`DataMaker_ListBox_Call` (`+0x24C`). `Selection` stores the row at `+0x250` and
the list at `+0x254`, 0 for the information list and 1 for the call list. It then
opens kind `0x53`.

The routines that would fill the lists have no reference:

| Function | Rule |
| --- | --- |
| `0x005060E0` | takes five strings. Each nonempty one becomes a row with `Icon` 448 and `Summary` = the string less one leading `@`. Rows are packed in input order. With no row, `TextBlock_Information` = `@3859` and is Visible. Otherwise the title is `@3856/i<rows>` and that text is Hidden |
| `0x004FF830` | takes one string. A nonempty one becomes row 0 of the call list with `Icon` 449 and shows `Grid_GMCall`. An empty one collapses that grid |
| `0x004FF800` | removes the call rows |

INFERRED: both lists stay empty, so neither support window can be opened from
the parent even when the parent exists.

## SupportDeskInformationWidget

STATIC. The constructor sets the byte `+0x230` to 1. `Init` binds `Button_Call`
(`+0x234`) and `Button_Close` (`+0x238`), stores the parent at `+0x23C` and reads
the list value at parent `+0x254`.

| Item | Information row, 0 | Call row, 1 |
| --- | --- | --- |
| `TextBlock_Title` | `@3855` | `@3857` |
| `IconControl_KindIcon` | 448 | 447 |
| `TextBlock_Header` | empty | empty |
| `TextBlock_Content` | form text `@3860` stays | set to empty |
| `Button_Call` label | `@3826` | `@3816` |
| `Button_Close` label | `@3825` | `@3817` |
| Byte `+0x230` | stays 1 | set to 0 |

The header text comes from a local string that is never filled. For an information
row the code collapses `Button_Call` and drops the first character when the header
starts with `@`. That arm cannot run on the empty string. The selected row at
parent `+0x250` is not read.

`Selection` of the parent stores only 0 or 1 at `+0x254`. For any other value
`Init` keeps the labels and the byte of an information row, and takes the title
id and the icon id from locals that were never set.

`Operate` `0x004FFA10` applies these rules in order.

1. Byte `+0x230` nonzero: ignore the command.
2. `Button_Call`: open the GM call window, kind `0x52`.
3. `Button_Close`: nothing when parent `+0x254` is 1. Otherwise call `Close`.

`Close` `0x004FFA80` does nothing when parent `+0x254` is 1 or byte `+0x230` is
nonzero. Otherwise it closes. Cancel goes through the same `Close`.

INFERRED: byte `+0x230` means that the text has not arrived. Its only clearing
writes in the widget code are the call row arm of `Init` and the routine
`0x004F50C0`, which has no reference. So as built neither case can be closed by
its own commands. An information row stays blocked by the byte and a call row by
the parent value. Removal of the parent still removes the window.

## SupportDeskGMCallWidget

STATIC. `Init` binds these controls, collapses the eight combo items and stores
the `SupportDeskWidget` pointer (host `+0x214`) at `+0x268`.

| Offset | Control | Form facts |
| --- | --- | --- |
| `+0x230` | `ComboBox_Kind` | text `@3864`, disabled |
| `+0x234` | `Button_Send` | Operate, `@3820`, disabled |
| `+0x238` | `Button_Abort` | Close, `@3818` |
| `+0x23C` | `TextBox_Header` | at most 32, raises Operate on TextChanged |
| `+0x240` | `TextBox_Content` | at most 512, raises Operate on TextChanged |
| `+0x244` | `Border_Content` | focusable |
| `+0x248` to `+0x264` | `Kind_1` to `Kind_8` | the combo items |

**Send enable rule.** `0x004FF9A0` sets IsEnabled of `Button_Send` to 1 when all
three hold, else to 0: the first byte of the header text is nonzero, the first
byte of the content text is nonzero, and the combo `SelectedIndex` (`+0x480`) is
0 or more. Spaces count as text. It runs on Operate from either text box
(`0x00506380`) and in slot 15 (`0x005063A0`), which the dispatcher calls for
command ids 5 and 6 when the source `SelectedIndex` is 0 or more. `Init` does not
run it, so the form state stands until then.

`Operate` does not test `Button_Send`, so the Button sends nothing.
`Button_Abort` closes the window.

**Cancel rule.** `0x004F4F10` depends on the source element.

| Source | Effect |
| --- | --- |
| `TextBox_Content` | keyboard focus request to `Border_Content` |
| `Button_Abort` | closes |
| any other | keyboard focus request to `Button_Abort` |

The focus request is slot `+0x38` of the element interface at `+0xB4`
([focus slot](../resource/sqwt-commonask-initial-focus.md)). So Cancel first moves
to Abort, and a second Cancel there closes. INFERRED: this holds when the focus
request is accepted.

The category writer `0x004F4F80` has no reference. It loops over five names that
are all the empty literal at `0x00F93586`. A nonempty name would set the Content
of the next combo item and show it. The combo is then enabled when at least one
name was used, and byte `+0x26C` becomes 1. With empty names it would disable the
combo. INFERRED: the combo never becomes usable, so its index stays below 0 and
Send stays disabled.

## Requests, callbacks and order

STATIC. No `Init`, slot override or helper of the seven classes read here calls a
packet builder, the Lua call bridge or a work writer. Their effects are property
writes, list rows, child opens and removals. No list is sorted. Rows appear in
loop order.

## Open

- The class of the member menu, kind `0x36`, was read only for its opener.
- A path that computes the address of a routine marked "no reference".
- Whether the `COM_basis` style of `ComboBox_Kind` raises the
  `UICommands.SelectionChanged` command. The form has no trigger for it.
- Whether the social module's window walk could match a native window. The
  `widget_c/` support forms use the same root names as the live forms, and the
  walk covers
  [container form elements](../net/friend-and-ignore-list-rows.md#why-the-step-sees-a-window).
  Registration of a native form in that map was not traced.
- The words behind the `@` text ids. Only the ids were read.
- No caller of parent slot 35 was found in the confirm window's `Init`,
  Operate, Selection change or Cancel handlers.

## Reproduction

1. Check the executable digest.
2. Dump 40 dwords at each vtable in the first table and at `0x00F9F90C`.
3. Disassemble the constructors, the `Init` functions and the handlers named
   above, then `0x00506670`, `0x005065B0` and `0x004FFD70`.
4. Read the control name pointers at `0x0126A980`, `0x0126ACD4`, `0x0126AD0C`,
   `0x0126ADEC`, `0x0126AE00` and `0x0126B264`, the jump table at `0x004FB6D8`
   and the MainMenu rows at `0x00F9AB12`.
5. Extract the seven `widget_c/` forms, `SupportDeskWidget.form` and the
   templates beside them.
6. Scan `.text` for `rel32` operands and the file for the addresses of the
   routines marked "no reference".

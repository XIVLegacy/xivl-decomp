# Log setting window openers and their press links

`LogSettingWidget` has two script openers, `Button_ChatFilter` of
`ConfigWidget` and `Button_Command_6` of `LogWidget`. This page records the
markup and script facts around each Button, the route start class that the
[Button focus census](sqwt-button-focus-recipient.md) assigns it, and the
unproved links between a left press and the script call that opens the window.
The opened window uses a keyed ControlTemplate with an empty `TargetType`.
The selected-resource lookup admits that declaration before the template
children are read. The window's runtime behavior is outside the trace.

## Input and method

The markup is the installed `client/sqwt/` tree decoded with
`xivl-tools:tools/blowfish.py`. The scripts are the installed LPB resources
decoded with `xivl-client-scripts:tools/retail_script.py` and its pinned
unluac. Sizes and hashes are those of the raw installed files. Ghidra CLI
0.2.2 and LLVM objdump 21.0.0 were used for the selected-resource matcher of
`ffxivgame.exe`, FINAL FANTASY XIV 1.23b build `2012.09.19.0001`, image base
`0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `widget/ConfigWidget.form` | 2930 | `2029f43c19dd567ad11946553ba09520fe8f4860bfa85c57ae0f00409d972cbf` |
| `widget/LogWidget.form` | 12323 | `0a5cf3d560a7fa4e32d6363a9a4efffba628ca45ec166af7b95c53243eae29fe` |
| `widget/LogWidget.tpl` | 21543 | `1db2198b63cc37f8bbd6131e8029153a5a57bb529803bb865549f9e8a078c112` |
| `widget/LogSettingWidget.form` | 29354 | `735fcbead763abf4027715579929cf8aec6a1d5515946d8e1c3421b0623840e8` |
| `widget/LogSettingWidget.tpl` | 2740 | `cbaca66b3c732c9e0feaab8c981da7b63809b18b54781fed3ec4a471cbb0070a` |
| `common/default.style` | 353783 | `632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0` |
| `common/COMBasisLabel2.tpl` | 3607 | `e6b671d0ce096fcb9e807e0a2cef52df36ccdbc6ea19b7c1c7708644673bf043` |
| `common/WINBasisWithTitle.tpl` | 7175 | `636d5dd7dbdb0b9d12b08cea875ee0bde729a1e9de9c1cd58eea2d7f66d06daa` |
| `n1635q/7vw413n1635q.le.lpb` (ConfigWidget) | 2719 | `390ff909c274696fb28d623b59a50659a1e18886922c33775267e55cdd3eb392` |
| `n1635q/yv3n1635q.le.lpb` (LogWidget) | 19090 | `d99be24e3e64e9d105b25b722d119ee349c5f9244ddddf4e2e1f048c32355ad7` |

The decoded `configwidget.lua` is 301 lines with SHA-256
`4dda5a2f69a920bb1da4ee84aace6ae8c2c59d9ab843f43a3375e1bed688be45` and the
decoded `logwidget.lua` is 1969 lines with SHA-256
`5f4f8ebd8f0f4e043ab794420dace737a6be576667bd2d50f73d3cff63dbf6cb`, both as
published at `xivl-client-scripts:docs/log-setting-widget-contract.md`,
"Opening callers". Line numbers below are lines of that unluac output.

The analysis covers the `widget/*.form` variants and `widget/LogWidget.form`. The
`LogWidget.sd.form` and `.sd.tpl` variants were not compared.

Tiers are STATIC (read from instructions, data or decoded script), MARKUP (a
reading of decoded markup), INFERRED (a stated join is unproved) and UNKNOWN.

## Button_ChatFilter of ConfigWidget

MARKUP. The root is `Window_ConfigWidget` with template
`ControlTemplate_Window_WINBasisWithTitle` and
`KeyboardNavigation.DirectionalNavigation="Cycle"`. It has no `Focusable`,
`IsTabStop`, `IsModal` or `IsEnabled` attribute. The path is Window, `Grid_01`,
an unnamed StackPanel, then eleven sibling Buttons. `Button_ChatFilter` is the
fifth. Its attributes are `Command="UILuaCommands.Operate"`, `Content="@1313"`,
`SqwtStyle="BTN_basis"`, `Name`, `Margin`, `MinWidth="208"`, `Help.Type="1"`
and `Help.Value0="@77412"`. It has no `Template`, `Style`, `Focusable`,
`IsTabStop`, `CommandTarget` or `CommandParameter` attribute and no child
element. Its ten siblings carry the same attribute names.

MARKUP. The Window template of `common/WINBasisWithTitle.tpl` places
`Button_Close` with a local `Focusable="False"` in its title bar and declares
Window level triggers for `Click`, `GotKeyboardFocus` and
`ApplicationCommands.Operate`. The template holds no Setter for `Focusable` or
`IsTabStop` and no other Button.

STATIC. ConfigWidget `init` (decoded lines 11-72) calls `setConfirmCondition`
for the eleven Button names, `setCancelCondition`, `setCloseCondition`,
`setModal(true)` and `update`. `processUICommandOperate` has no gate on the
`Button_ChatFilter` branch and calls
`desktopWidget:openChildWidget("LogSettingWidget", self, true)`
(`xivl-client-scripts:docs/log-setting-widget-contract.md`, "Opening callers").
No `setProperty`, `setKeyboardFocusedControl` or other focus write appears in
the script.

Route start class. The Button has neither a Template nor a Style attribute, and
[no keyless Button Style exists](sqwt-button-focus-recipient.md#installed-button-markup),
so no template or style Setter can apply to it. It falls in the 771 row of that
census. For an enabled, visible Button with constructed `Focusable` and
`IsTabStop` true, the press focus gates pass (STATIC, same page,
"Plain Button gates" and "Focus request conditions"). That the route start at
Click is the Button is INFERRED on the links named in that page's
["Route start"](sqwt-button-focus-recipient.md#route-start): nothing moves focus
between press and release, and the hit leaf is the Button or a child that is not
Focusable whose ancestor search reaches it.

## Button_Command_6 of LogWidget

MARKUP. The root is `Window_LogWidget` with template `ControlTemplate_Window`
of `widget/LogWidget.tpl` and no `Focusable`, `IsTabStop`, `IsModal` or
`Visibility` attribute. Its `ConsumedCommand` lists `RaptureCommands.Chat`,
`UILuaCommands.PressEnter`, `UILuaCommands.ShortCutAction`,
`UILuaCommands.OpenUserMacro`, `UILuaCommands.ShortCutActionCtrl` and
`UILuaCommands.ShortCutActionAlt`. The Button sits in
`Grid_ChatMenu`, inside a Label with `SqwtStyle="LAB_chat_menuFrame"` and
`IsHitTestVisible="False"`, a Grid, a ScrollViewer with
`SqwtStyle="ScrollViewer_chat"`, and a StackPanel with
`KeyboardNavigation.DirectionalNavigation="Cycle"`. It is the sixth of seven
Buttons `Button_Command_1` to `Button_Command_7`. Its attributes are
`Command="UILuaCommands.Operate"`, `Content="@1313"`,
`SqwtStyle="BTN_basis_listboxSelect"`, `HorizontalContentAlignment="Left"`,
`Padding="0,0,2,0"`, `Height="20"`, `Help.Type="1"` and `Help.Value0="@75687"`.
It has no `Template`, `Style`, `Focusable`, `IsTabStop`, `CommandTarget` or
`CommandParameter` attribute, so it is in the same 771 class. `Grid_ChatMenu`
has no `Visibility` attribute.

STATIC. LogWidget `init` (lines 20-210) stores its second operand as
`work.index` (line 166). It registers its menu names only when that operand is 1
(lines 84-118): `setConfirmCondition` for `Button_ChatInput` and for
`Button_Command_1` to `Button_Command_7`, and the `UILuaCommands.EnterFocus`
command condition. Every `init` then calls `hideChatMenu` (line 150). When the
operand is 2 it writes `Focusable` false on its own Window, hides the chat input
and cancels focus (lines 152-163), so the second log window never takes that
menu.

STATIC. `processUICommandOperate` (lines 350-430) has three branches that matter.
`Button_ChatInput` toggles the menu: it hides `Grid_ChatMenu` when visible, and
otherwise calls `showChatMenu` (lines 1864-1876), which sets `Grid_ChatMenu`
visible and calls `setKeyboardFocusToChatMenu`. For any other control it reads
`desktopWidget:getTutorialMenuType()`. For a result of 0 or 3,
`Button_Command_6` calls `desktopWidget:openMainMenuRootWidget("LogSettingWidget")`
and returns. Any other result calls `hideChatMenu` first and then falls through
the loop over `Button_Command_1` to `Button_Command_5`, which `Button_Command_6`
does not match. The `UILuaCommands.EnterFocus` branch of
`processUICommandDefault` hides the visible menu when `Grid_ChatMenu` reports
`IsKeyboardFocusWithin` false (lines 327-343).

Route start class. The press arrives with keyboard focus already inside the
Window, because `showChatMenu` moved it into the menu. STATIC.
`setKeyboardFocusToChatMenu` (lines 1033-1058) acts only when
`desktopWidget:_getKeyboardFocusedWidget()` is this widget, and then focuses
`Button_Command_N` with N the result of `getChatMode()`. By the
[selection rule](sqwt-button-focus-recipient.md#selection-rule) of the Button
focus page, a set focus within bit passes a null target and the command starts
at the keyboard focus recipient, which equals `Button_Command_6` only when the
press moved focus onto it. Otherwise the start is `Button_Command_N` of the chat
mode, and the subscription that `setConfirmCondition` keys on
`Button_Command_6` is not on that route (INFERRED, the sender of a keyed
subscription is its own element, [command parameter consumer](../resource/sqwt-command-parameter-consumer.md)).
The opener therefore works only when the press focus request commits. That commit is STATIC for the
gates and INFERRED for the same two links as above. Whether the Window's focus
within bit is set at Click is the INFERRED link of the same page.

### Button_ChatInput declaration

MARKUP. The regular `widget/LogWidget.form` places `Button_ChatInput` in an
unnamed Grid under `Grid_ChatInput`. Its command is `UILuaCommands.Operate`
and its Sqwt style is `BTN_chat_listboxSelect`. The other attributes are
`Name`, `Help.Type` and `Help.Value0`. The named style in `common/default.style`
has Frame condition rows for skin and text appearance.

The sole content child is `Grid_CannelTitle`, with `ClipToBounds` set. Its
three content leaves are `TextBlock_ChannelTitle`, `IconControl_LinkshellIcon`
and `TextBlock_Name`. Each leaf declares `IsHitTestVisible="False"`. Both
TextBlocks declare `IsTabStop="False"`. The Grid declares neither property
and has no `Focusable` override. The Button falls in the same plain Button
class as `Button_ChatFilter`. The Button leaf selected by a physical press
and the focus at release remain the runtime joins in the ledger below.

## Link ledger for a pointer press

For each opener, from a left press over the drawn Button to the script call that
requests `LogSettingWidget`. Each row is a join that a client build assumes. The
tier is the strongest statement a tracked page makes.

| Join | Tier | Page |
| --- | --- | --- |
| The pointer query names the Button, which also needs the Button's drawn rectangle | AUTHORED in the client (the traced part is the child first order) | [mouse preview producer](sqwt-mouse-preview-producer.md#target-selection-and-route-result) and [child first query](../resource/sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query), which settles that an ancestor `IsHitTestVisible="False"` does not prune its descendants |
| The press commits focus to the Button | STATIC for the gates, INFERRED that the hit leaf is the Button or a non focusable child | [Button focus](sqwt-button-focus-recipient.md#route-start) |
| Nothing moves focus out of the Window between press and release | INFERRED | [Local focus flags](sqwt-button-local-focus-flags.md#selection-at-click-and-focus-within) |
| Command start, bubble to the root subscription and the script call | STATIC for the bubble | [command parameter consumer](../resource/sqwt-command-parameter-consumer.md) |
| `Button_Command_6` only: the chat menu was opened by a press on `Button_ChatInput`, which has the same joins, and the menu is shown with focus inside it, on the Button of the chat mode | INFERRED, and the sender at the start depends on the press commit | this page |
| `Button_Command_6` only: `getTutorialMenuType()` is 0 or 3 | STATIC for the Lua getter and initialization. The active mode depends on the session | [Tutorial mode contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/fe73aa69d23089670b3479e9397140907465eb18/docs/tutorial-mode-release-contract.md#stored-tutorial-state) |
| The child or root show of the new window passes through the Anime `Show` write | INFERRED, three open joins | [Anime property](../resource/sqwt-anime-property.md#open-questions) |

The two openers need at least the
pointer query, the press commit and the focus stability joins, so neither route
reaches the script call on one unproved link.

## Constructs the opened window needs

MARKUP. `LogSettingWidget.form` and its template file declare the following
controls.

- The row template `DataTemplate_ListBoxItem` holds a `Setter` for `IsTabStop`
  false as a direct child of the DataTemplate, ahead of its Grid. Its row is a
  `ToggleButton` named `ToggleButton_Command` with
  `IsChecked="{Binding XPath=@Checked, Mode=OneWay}"` and `SqwtStyle="TOG_basis_listboxSelect"`
  and no `Command` attribute. The ListBox `ListBox_LogSettingItems` carries
  `IsTabStop="False"` and `Style_ListBox`, whose `Selection` event trigger
  executes `UILuaCommands.Selection`.
  The ToggleButton contains a Grid with an automatic-width second column.
  `TextBlock_ItemText` reads `@ItemName`. `TextBlock_StatusText` in column 1
  reads `@StatusName` for Text and `@StatusStyle` for SqwtStyle, both OneWay.
- `ControlTemplate_Button` has `TargetType=""`. It holds a Grid with a
  `ContentPresenter` and a collapsed `Border_ButtonSelectedEffect`, and no
  Setter. Buttons `Button_1`, `Button_2`, `Button_5` and `Button_6` select it
  with `Command="UILuaCommands.OperateTab"`.
- `ControlTemplate_TextBox_Title` targets TextBox and holds a ContentPresenter
  and an `EventTrigger` on `LostKeyboardFocus` with `SourceType="TextBox"` that
  executes `UILuaCommands.LostFocusTitle`. `TextBox_TabName` selects it.
- The Window has the name `Window_LogSettingWidget`. Its script sets modal true
  (`xivl-client-scripts:docs/log-setting-widget-contract.md`).

The unnamed `IsTabStop` Setter addresses the generated ListBoxItem when the
ListBox uses its named ItemTemplate. The row ToggleButton is a template child.
Its own input eligibility depends on its retained flags and the route.
[Generated row and DataTemplate Setter receiver](../resource/sqwt-listbox-constructed-parts.md#emote-list-row-press-and-the-next-vertical-key).

### ToggleButton frame sources

MARKUP. `Window_LogSettingWidget` selects `common/default.style`. Its four
settings controls `ToggleButton_TellArrivingSE`, `ToggleButton_WeaponSkillLog`,
`ToggleButton_Undisplay` and `ToggleButton_Undisplay_2` declare `IsChecked=True`.
`ToggleButton_TabSetting` omits the value, and the repeated `ToggleButton_Command`
reads `@Checked` through a OneWay binding. The five controls in the form declare
`UILuaCommands.ToggleButton` as their Command. The row in the template has no
Command attribute.

`ToggleButton_TellArrivingSE` alone selects `Style_ToggleButton`. The template
file declares it for ToggleButton with an empty `SqwtIsAutoSetSkin` and one
`IsChecked=True` Trigger. The Trigger contains `SoundPlayerAction` with
`FileNumber=36` and `Priority=1`. This is a declared action. The present probe
does not establish when its cue plays.

| ToggleButton owners | SqwtStyle | CheckedButton reference | UncheckedButton reference |
|---|---|---|---|
| The four settings controls | `TOG_config` | `TOG_config_leftOn` | `TOG_config_rightOn` |
| `ToggleButton_TabSetting` | `TOG_basis_checkBox` | `CHB_basis_checked` | `CHB_basis_unChecked` |
| `ToggleButton_Command` | `TOG_basis_listboxSelect` | `BTN_basis_listboxSelect_toggle` | `BTN_basis_listboxSelect_toggle` |

The references are Button styles. The two leaf frames of the filter row
therefore use the same declaration. Its Normal and Disabled skins are `NULL`,
and its Hover, Anchored and Reserved rows name `BTN_basis_listboxSelect_H`.
Active names `BTN_basis_listboxSelect_A` with skin and content offsets `1,1`.
The Normal and Disabled rows retain their separate font colors. For the
ordinary ToggleButton class, the [native constructor and checked callback](game-controller-startup.md#checked-state-callback-changes-the-image-part-index)
select the image index, and the [initial frame trace](../resource/action-menu-timer-icon-style.md#conditional-initial-toggle-skin)
identifies the unchecked and checked key order. The direct declarations do
not establish the current filter value or a drawn frame.

### Font size and opacity controls

MARKUP. The form's two font ComboBoxes both use `COM_basis` and select
`ControlTemplate_ComboBox` from `common/COMBasisLabel2.tpl`. Each declares
`Text=@1392` and holds three inline `ComboBoxItem` controls. Their ordered
Content selectors are `@1392`, `@1393` and `@1394`. The Win1 item names end
in 1 to 3 and the Win2 names end in 4 to 6, under `ComboBoxItem_FontSize1_`.
Each selects `ControlTemplate_ComboBoxItem` and declares `SqwtStyle=NULL`,
`IsTabStop=False`, `IsHitTestVisible=False` and `FontEdge=True`. The selected
common template has `PART_Label` bound OneWay to the templated parent's
Text, and contains `PART_DropDownButton`, `PART_DropDownButton_Text`,
`PART_Popup` and `PART_ListBox`.

MARKUP. `Slider_LogOptical`, `Slider_TextOptical` and their `_2` variants
use `SLD_basis`, width 110, SmallChange 1 and LargeChange 2. Each binds
Left and pad LLeft to `Slider.DecreaseSmall` and Right and pad LRight to
`Slider.IncreaseSmall`. All are repeat bindings to their own control. The
PadAction values end in one space. The selected `Style_Slider` has an empty
`SqwtIsAutoSetSkin` and one ValueChanged event trigger for
`UILuaCommands.SliderValueChanged`. Its action declares no parameter. The
[WidgetBase Lua adapter](https://github.com/XIVLegacy/xivl-client-scripts/blob/999063037d16ca2f46de6808ef336579938b9c59/docs/config-sound-widget-contract.md#inherited-sound-control-dispatch)
reads and floors the current Value for this command.

### Selected resource with an empty TargetType

STATIC. The ControlTemplate and DataTemplate arms of the selected dictionary
reader `0x0094A550` both construct `XamlFrameworkTemplate` through `0x0094E8E0`
and read the selected DOM element through `0x00947040`. The DataTemplate tag
comparison starts at `0x0094A662` with literal `0x0106CCE4`, and the two calls
on that arm are `0x0094A695` and `0x0094A6AD`. The corresponding ControlTemplate
calls are `0x0094A639` and `0x0094A651`. The wrapper links and child traversal
are in the [widget item consumer](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/widget-item-consumer-contract.md#built-in-factories-and-selected-template).

STATIC. The wrapper constructor initializes the declared type string at
`+0xCC` through `0x00445CF0` at `0x0094E971`. The constructor of that string
writes a NUL to its data at `0x00445D13`. The attribute reader `0x00948FF0`
compares `TargetType` at `0x00949057..0x0094906E` and only copies a parsed
type token into the empty string at `0x009490C5..0x009490FF`. The parser only
enters its token path when the input starts with `{` (`0x009479A5..0x009479AD`),
so an empty attribute leaves the type string empty.

STATIC. Slot `+0x18`, `0x00947300`, reads the requested key through `+0xC8`
and requested type through `+0x120`. It rejects a request with neither at
`0x0094732E..0x00947346`. A supplied key must match the declared `x:Key`
at `+0x74` through the comparison at `0x00947361..0x00947380`. After the
key check, an empty declared type at `+0xCC` skips the type comparator at
`0x00947440` and returns true through `0x00947451..0x009474A7`.

### Button Template property request

STATIC. The ordinary markup attribute reader `0x00948B60` compares the
property name with the `Template` literal at `0x0106D260`
(`0x00948BD7..0x00948BEE`). For that name it parses the literal prefix
`{StaticResource` at `0x00948C55..0x00948C64`. With at least one parsed
operand, it passes the first operand as the value of the Template property
on the markup owner through `0x00948C83..0x00948CA1`. The four tab Buttons'
declarations supply `ControlTemplate_Button` as that operand.

An ordinary Button's constructor reaches ContentControl through
`0x0097443A -> 0x0097F22B -> 0x00954ADA`. The ordinary Button's
property interceptor at primary `+0x34` returns false, so the inherited
Template descriptor can reach its Control parser. A different template key
reaches the selected-resource reader through `0x009386CF` and `0x0099B04A`.
The candidate walk tests the key before parsing the candidate's type token.
Failure to parse that token leaves the successful key-match return through
`0x009482EF..0x0094832F`. The selected descriptor's DOM element then passes
the separate header check described above.
[Button property dispatch](../resource/sqwt-qualified-property-lookup.md#actionmenu-macro-contenttemplate-literals),
[Template resource lookup and materialization](sqwt-creation-pointer-joins.md#lookup-and-materialization).

INFERRED. On the installed four Buttons, with the form's dictionaries retained
and no earlier resource matching the same key, the empty declared type allows
the selected `ControlTemplate_Button` through both checks. The resulting Grid
with its ContentPresenter and collapsed Border still requires attachment.

### TextBox template focus event

STATIC. Registration `0x00F231E0..0x00F231F6` uses the name
`LostKeyboardFocus`, descriptor `0x013595B4`, event id `0x22` and route 0.
The focus commit uses the old recipient for this record. The constructed
TextBox uses input table `0x0106EC8C` (`0x0095C357`). Its input `+0x34`
cell `0x0106ECC0` selects `0x00979E20`, which calls the ordinary Template
event pass `0x00938BA0` at `0x00979E49` on this id. The event-specific
slot at `0x0106ED78` selects `0x009299D0`. The Template pass and its
descriptor and stop-byte guards are the same functions covered by the
[Window trigger order](../resource/sqwt-window-trigger-order.md#conditional-event-passes).

The retained EventTrigger matches its registered descriptor and its SourceType
through `0x009B1865..0x009B189E`. The TextBox constructor registers the
`TextBox` class component at `0x0095C76E..0x0095C780` and stores its descriptor
at owner `+4` at `0x0095C7A4`. The class test admits the declared SourceType when
the record source is that TextBox. A different old recipient may supply a
different source. [EventTrigger filters](../resource/sqwt-command-parameter-consumer.md#qualified-routedevent-names-and-source-filters).

INFERRED. When `TextBox_TabName` holds focus and its selected template and
trigger are attached, the event raised when that control loses focus can run
its declared `UILuaCommands.LostFocusTitle` action under the ordinary trigger
guards. The startup focus owner, focus transitions from other controls, and
the timing of writes to the editor are separate from this conditional route.

### TextBox parts with a selected template

STATIC. `TextBox` invokes the `TextBoxBase` constructor `0x0097D280`
at `0x0095C32D`. That constructor first builds a scroll viewer subobject
at owner `+0x378` (`0x0097D4AE..0x0097D4B7`) and the scroll info at
`+0x1010` (`0x0097D474..0x0097D4C8`). It calls `0x00934FF0` at
`0x0097D562` with the scroll info as the viewer's Content. Next it
attaches the scroll viewer directly to the TextBoxBase through visual
add `0x00940B30` at `0x0097D56A` and logical add `0x009313C0` at
`0x0097D572`. Naming supplies `PART_ContentHost` and `PART_TextArea`
at `0x0097D59B` and `0x0097D5D5` respectively. These are constructor
objects. The selected template has its own root.

For a selected Template notification, the ordinary Control arm at
`0x00937C3A..0x00937C7F` can remove the prior selected root using the old
template's `+0xB0` pointer, then calls `0x00936DF0` to attach the new
root. The removal calls at `0x00937C70` and `0x00937C78` pass that root
alone. The template apply callback in the TextBox table `0x0106EDB4`,
slot `+0x10C`, is the empty `0x00936C50`. Both the generic Control measure
and TextBox arrange enumerate the owner children through `+0x254`.
[Control and TextBox layout functions](../resource/sqwt-tab-scroll-text-parts.md#layout-rules).

INFERRED. With these constructor members alive and the installed
`ControlTemplate_TextBox_Title` successfully attached, the template's
empty ContentPresenter can coexist with the named native content host.
The host's TextArea is a separate layout child path below the TextBox.
The declarative trigger can therefore apply to a TextBox that retains
its own text renderer. The constructor and template walk leave the
arranged title field and focus movement in a session open.

### Title field edit profile

MARKUP. The authenticated standard `widget/LogSettingWidget.form` in the
identity table names `TextBox_TabName` as a plain TextBox. It selects
`ControlTemplate_TextBox_Title` and `TEB_basis_input`. Its declarations are
CaretIndex 0, CharacterCasing Normal, MaxLength 10, MaxLines 10, Width 210,
Margin 1, Padding `4,2,2,2`, HorizontalAlignment Left, FontStretch Auto,
Anchor None, `SqwtDesignData.StringValue2=False`, `Help.Type=1` and
`Help.Value0=@77813`. It has no local Focusable, IsTabStop, IsReadOnly or
InputMethod.SqwtInputAllowedChars declaration. Omission does not establish the
current effective value. The selected title template holds its separate
ContentPresenter and the focus-loss trigger described above.

STATIC. Section-mapped reads of the identified executable confirm the plain
TextBox input cell `0x0106ED14 -> 0x0097A570` and primary cells
`0x0106EED4 -> 0x0095B3F0` and `0x0106EED0 -> 0x00958C80`.
These are the TextInput, character/capacity check and insertion methods in
[ordinary ASCII input](../resource/sqwt-number-input-pointer-edit.md#ordinary-ascii-text-after-the-first-digit).
That route requires current keyboard focus, admitted preview and handler
passes, IsReadOnly clear, empty composition metadata and admission by the
current restriction and MaxLength checks. The absent attached restriction
reader returns `0xFF` and leaves the input unchanged. The effective reader can still be inherited when the local attribute is absent.

The [constructed plain document](../resource/sqwt-tab-scroll-text-parts.md#text-area-document-metrics)
is a WrapTextDocument containing a LineTextDocument. The current document
getter cell is `0x0106EF08 -> 0x00956C10`. Its insertion cells
`0x01077C80 -> 0x0098C180` and `0x01077C20 -> 0x0098C8F0` join the current
CaretIndex to the direct line insertion. The admitted non-composition path
stores the resulting caret and synchronizes the document to Text through
`0x00958A80`. This plain TextBox route uses the base insertion directly.
The RaptureTextBox latch, completion depth and CompletionDocument are separate
from the plain table and document construction.

STATIC. The same PE reads confirm plain TextBox primary `+0x170/+0x174`
cells `0x0106EF24/0x0106EF28 -> 0x0095BFC0/0x00956BE0`. They match the
[pointer positioning and extension methods](../resource/sqwt-tab-scroll-text-parts.md#pointer-selection-in-the-logwidget-editor).

INFERRED. With the current text-area MouseDown admitted, its owner must have
keyboard focus and admitted composition state. The [plain field press](sqwt-pointer-route.md#standard-namephase-field-press)
records the constructor ownership and the inherited focus-on-press arm for
this TextBox class. A current eligible original text-area source can select
its owning TextBox through the attached ancestry. This establishes neither a
fixed physical hit rectangle nor an initial field focus.

STATIC. The primary draw cell `0x0106EF20 -> 0x0095A440` is the shared
[TextArea draw](../resource/sqwt-tab-scroll-text-parts.md#first-plain-row-in-the-textarea-stream).
Current text, viewport, font and attachment remain rendering inputs.

STATIC. On the admitted focus change, the focus-loss event retains the old
recipient as described above. The
[ExecuteCommandAction target](../resource/sqwt-command-parameter-consumer.md#target-and-route)
at `0x009B2B40` uses the trigger source cast to FrameworkElement when its
CommandTarget is unset. For this event whose source is the old TextBox, that
supplies the title editor to command routing even after another control has
received keyboard focus. The Button's separate null-target selection rule is
not used by this action. Delivery still requires the exact current command
subscription and ordinary handler and event guards.

The shipped [LogSettingWidget command contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/c1ec92fef5bc00b77242b736a2be85ea85eb5251/docs/log-setting-widget-contract.md#lifecycle-and-command-routes)
registers `TextBox_TabName` with `UILuaCommands.LostFocusTitle` at init PC 28,
decoded-payload byte 1226. `processUICommandDefault` PC 24, byte 5853, calls
`setLogDisplayTitleForUserConfig`. That method captures the work window/tab
at PCs 1/3 before `getText` at PC 6, byte 8435. It requests
`setConfigLogTitle` with that captured pair and text at PC 12, byte 8459,
refreshes the tab button at PC 16 and the log widget at PC 19. The own Close
handler separately calls the same save method at PC 1, byte 6121. The
[Desktop title rules](https://github.com/XIVLegacy/xivl-client-scripts/blob/c1ec92fef5bc00b77242b736a2be85ea85eb5251/docs/log-setting-widget-contract.md#desktop-log-configuration)
own the group/key mapping and empty-title sentinel. These are local
title-storage and refresh requests. Persistence timing remains open.

INFERRED. One bounded edit uses the current enabled, visible standard title
field, its attached text area, a committed focus owner equal to that plain
TextBox, a writable unrestricted editor, no composition or selected range,
and short printable ASCII within the current MaxLength. An admitted insert
uses the current caret, updates Text and advances the caret. A later admitted
loss of that exact editor's focus can run its declared title-save command.
The assembled field hit, focus commit, text-event ingress order, current
callbacks, trigger attachment and final font pixels remain runtime conditions.
This case does not establish paste, IME, held repeats or startup focus.

### Ordinary horizontal caret keys in the title field

MARKUP. The standard Log Setting form declares Left and Right bindings under
the four opacity Sliders. Neither `TextBox_TabName` nor its Window declares
either key. The selected template and the default style also declare neither
binding for the title field.

STATIC. LLVM objdump 21.0.0 and PE section reads join the plain TextBox
primary table at `0x0106EDB4` to activation through cell
`0x0106EDDC -> 0x0095C1B0`. The call at `0x0095C1F3` enters TextBoxBase
activation `0x0097BDF0`. Its Left and Right single-key down bindings use
zero modifiers, a null command target and the ordinary handled-event
gate. The plain input table's KeyDown cell `0x0106ED24 -> 0x0097A380`
calls the local binding route at `0x0097A3AC`. Executed cell
`0x0106ED90` reaches `0x0095A980` directly. The Left arm at
`0x0095AAAC..0x0095AAC6` requests CaretIndex minus one above zero.
The Right arm at `0x0095AB18..0x0095AB3F` requests CaretIndex plus one
below the current document end. The plain WrapTextDocument uses cell
`0x01077C88 -> 0x0098C380` for that upper bound. The existing
[TextBoxBase arrow contract](../resource/sqwt-tab-scroll-text-parts.md#ordinary-left-and-right-in-the-logwidget-editor)
records the binding operands, matcher and CaretIndex callback.

INFERRED. With the standard plain title editor current as the keyboard
recipient, a short unmarked ASCII row and admitted command delivery, an
unmodified Left or Right moves one insertion position within the row. It
leaves Text unchanged. At the outward endpoint the arm issues no
CaretIndex write. The current handler stores, physical repeats, selection
and composition are outside this case.

## Open items

| Item | Tier | Missing step |
| --- | --- | --- |
| Hit result over each opener Button | INFERRED | The point query geometry and the leaf per form |
| Focus stability between press and release | INFERRED | The reactions of the old focus owner and of the Window triggers |
| A DataTemplate level `Setter` | STATIC for the generated item receiver | The resulting focus eligibility of the inner ToggleButton |
| Empty `TargetType` on the four Buttons | INFERRED | The current dictionary providers and attachment of their selected template visual |
| `LostKeyboardFocus` with a `SourceType` trigger on a TextBox template | INFERRED | The current focus recipient, template attachment and ordinary trigger guards |
| TextBox title paint | INFERRED | Current document text and viewport, font draw and visibility after the particular form opens |

## Reproduction

1. Check the digests of the files in the table.
2. Decode the named Sqwt files with `xivl-tools:tools/blowfish.py` and use each
   file's base name as the key. Read the cited elements and attributes. The
   decoded default style SHA-256 is
   `33bb178c3b172c62eeb65e8bcaf94f701a0ec3921564e27a619516900896d9f6`.
3. Decode the two LPB resources with `xivl-client-scripts:tools/retail_script.py`
   and read the cited lines.
4. Authenticate the executable against the size and digest above. List
   `0x0094A550`, `0x0094E8E0`, `0x00948FF0` and `0x00947300`. Check the blank
   declared-type branch at `0x0094739A` and the wrapper slot in vtable
   `0x0106D9CC` against the PE.
5. List `0x00948B60`, `0x009480E0`, `0x00979E20` and `0x00F231E0`. Read the
   TextBox input cells `0x0106ECC0` and `0x0106ED78` from the PE and check
   the constructor's class name and descriptor at `0x0095C76E` and `0x0095C7A4`.
6. Parse the authenticated LogSetting form and template after basename-keyed
   decoding and verify exact re-encryption. Read the named title field and its
   selected template. Re-read plain TextBox cells `0x0106ED14`,
   `0x0106EED4`, `0x0106EED0`, `0x0106EF08`, `0x0106EF20`, `0x0106EF24`
   and `0x0106EF28`, and document cells `0x01077C80` and `0x01077C20`, through
   the PE section table. Follow the linked ASCII, pointer, document and
   command contracts at their cited instruction locators. Compare the title
   registration and save calls with the pinned LogSettingWidget LPB contract.
7. Inspect the title TextBox, its Window and the selected template and style
   for Left and Right bindings. Read PE cells `0x0106EDDC`, `0x0106ED24`,
   `0x0106ED90` and `0x01077C88`, then list `0x0095C1B0`,
   `0x0097BDF0`, `0x0097A380` and the two horizontal arms of `0x0095A980`.

Retail bytes, decoded markup and decoded script bodies stay outside the
repository.

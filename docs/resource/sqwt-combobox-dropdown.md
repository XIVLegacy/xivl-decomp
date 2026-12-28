# Sqwt ComboBox drop-down commands

`ComboBox.OpenDropDown` and `ComboBox.CloseDropDown` request opposite
values of the ComboBox's `IsDropDownOpen` property. A
`Selector.SelectIndex` command from a retained source can also request
closure. The property callback sends `DropDownOpened` or `DropDownClosed`.
The Journal arrow binds the same property to its ToggleButton checked state.
The named left-button release handlers also request selection and closure
when their source maps to a row. A Popup with a placement target has a
target-relative arrange path. Native key routing and the conditions that
give a Journal list row input ownership remain open.

## Input and method

The input is the 1.23b Windows `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Ghidra 12.1.4 string references identify the command and
property objects. The branch and call claims below come from disassembly.

| Name | String VA | Object VA | Registration reference |
| --- | --- | --- | --- |
| `ComboBox.OpenDropDown` | `0x01070794` | `0x0135B008` | `0x00F24189`, `0x00F2419C` |
| `ComboBox.CloseDropDown` | `0x010707AC` | `0x0135B0B0` | `0x00F24209`, `0x00F2421C` |
| `IsDropDownOpen` | `0x010707C4` | `0x0135AFC0` | `0x00F24260`, `0x00F24265` |
| `DropDownOpened` | `0x01070818` | `0x0135B0A4` | `0x00F24380`, `0x00F2438E` |
| `DropDownClosed` | `0x01070828` | `0x0135B170` | `0x00F243B0`, `0x00F243BE` |
| `Selector.SelectIndex` | `0x01072624` | `0x0135B530` | `0x00F246A9`, `0x00F246BC` |

## Routed command

STATIC. The handler at `0x00968AA0` calls `0x0096ED40` at
`0x00968AAB` before examining its own commands. At `0x00968AB0`
it reads a byte through the pointer in argument `+0x10`. A nonzero byte
skips the two explicit drop-down commands and goes to the later source
check. The command object at argument `+0x1C` is compared with the Open
object at `0x00968ABF` and the Close object at `0x00968B58`.

Both branches use a byte at object `+0x4A8`. If bit `0x10` is set,
the branch calls `0x009157C0` with the `IsDropDownOpen` descriptor.
Bit `0x02` gates the update. Open sets bit `0x20` when clear
(`0x00968AF7..0x00968B16`). Close clears bit `0x20` when set
(`0x00968B8C..0x00968BAD`). Both changed branches set bit `0x04`
and pass the property and callback `0x009680D0` to `0x0099C680`.
The full set of flag roles is unresolved.

Open checks the retained list first and then the popup at
`0x00968B1B..0x00968B4A`. On the first nonnull result it calls slot
`+0x38` of the subobject at `+0xB4`. Close does not take that branch.
The virtual call's purpose and its effects are unresolved.

The later branch compares argument `+0x08` with the retained
`PART_ListBox` at handler-relative `+0x410` at `0x00968BBF`.
The close path subtracts `0xB4` from the handler base at
`0x00968BD0`, so this field is object-relative `+0x4C4`.
If equal, it compares the command with
`Selector.SelectIndex` at `0x00968BC7` and takes the tested close update
at `0x00968BDE..0x00968C1A`. The earlier `0x0096ED40` route compares
the same command object at `0x0096EE26` before the retained-source
branch.

### Selector payload and events

STATIC. In the earlier route, `0x0096EE2D` requires command argument
kind `1` for the selection call. It takes the dword at argument
`+0x7C` and passes it to `0x0096EC00` at `0x0096EE33..0x0096EE40`.
The match writes argument byte `+0x19` at `0x0096EE45` even when
the kind did not enter the selection call. The
[kind switch](sqwt-command-parameter-consumer.md#kind-switch)
identifies kind `1` as an integer record.

The call at `0x0096EC4E` writes through the `SelectedIndex`
descriptor `0x0135B680` to object `+0x480` with callback
`0x0096F440`. The descriptor registers from the string at
`0x0107263C` at `0x00F24700..0x00F24719`. After the call,
`0x0096EC53` compares the requested index with `-1`. A
different requested index takes the path that constructs
`Selection` (`0x0135B518`) and dispatches it at `0x0096ECA5`.

`SelectionChanged` is a distinct event (`0x0135B5CC` registered at
`0x00F24860..0x00F24886`). The `SelectedIndex` descriptor has
index zero. Its callback branch at `0x0096F489` calls
`0x0096F080` with the stored index when `ItemsPanel` is present.
That routine has a path that dispatches `SelectionChanged` at `0x0096F3E9`.
The index setter `0x00926E80` compares the stored and incoming values at
`0x00926ED7` and skips its write and callback on equality.

### SelectedIndex callback to SelectionChanged

STATIC. Callback `0x0096F440` switches on the property id at
`[argument +0x70] +0x14` (jump table `0x0096F5B0`). Case 0 is
`SelectedIndex`. At `0x0096F489` it compares the ItemsPanel field at
`+0x35C` with zero and leaves without a call when it is null. Otherwise it
passes the written index at `+0x480` to `0x0096F080` at `0x0096F49F`.
The ItemsPanel field is supplied by the part setup that retains
`PART_ListBox` (see Retained template parts), so a ComboBox whose
template retains no list never reaches the call.

STATIC. `0x0096F080` clamps the index to the item count minus one
(count from `0x00960760` on `+0x3A0`, `0x0096F0BA..0x0096F0CE`). It
swaps the previous notified index at `+0x4A0` for the clamped one at
`0x0096F0DE`. A nonnegative previous index is appended to a first list at
`0x0096F112`, which the loop at `0x0096F2FC..0x0096F302` passes to
`0x00961480` with flag 0. A nonnegative new index is appended to a
second list at `0x0096F128`, which the loop at `0x0096F36A..0x0096F370`
passes with flag 1. Both lists are tested at `0x0096F267..0x0096F274` and
`0x0096F27A..0x0096F287`, and both empty skips to `0x0096F41E`. Otherwise
the routine builds `SelectionChangedEventArgs` over the event object
`0x0135B5CC` and dispatches it from the ComboBox's own routing cell at
`+0xB4` through `0x0091F1E0` at `0x0096F3E9`. The property setter's
equality skip at `0x00926ED7` means a write of the held index reaches
neither callback nor event, and a write that changes the index between
two nonnegative values or to or from -1 dispatches exactly one
`SelectionChanged`. The routine does not construct `Selection`.

## Named left-button release

STATIC. The [paired Desktop release](../input/sqwt-mouse-preview-producer.md#preview-production-and-specialization)
routes `PreviewMouseUp` at `0x0091ABCE` and, when it returns a target,
routes ordinary `MouseUp` at `0x0091ABF2`. Each dispatch can specialize
its event when the mask at argument `+0x40` still equals 1. The preview
specialization is `PreviewMouseLeftButtonUp`, descriptor `0x013593CC`.
The ordinary arm writes `MouseLeftButtonUp`, descriptor `0x0135978C`, at
`0x0091D57F` after its base virtual call. Initializer `0x00F22D30` supplies
id `0x10` and routing strategy 0 for that ordinary descriptor.

| Event | Dispatch call | ComboBox interface cell and target | ListBox interface cell and target |
| --- | --- | --- | --- |
| `PreviewMouseLeftButtonUp` | `0x0091D4D0`, slot 44 | `0x01070B34` -> `0x0096ED00` | `0x0107219C` -> `0x0096ED00` |
| `MouseLeftButtonUp` | `0x0091D5AE..0x0091D5B9`, slot 50 | `0x01070B4C` -> `0x00968A20` | `0x010721B4` -> `0x0091C970` |

The shared preview handler `0x0096ED00` calls `0x0091C970`, then tests
the handled byte through argument `+0x10`. When clear, it passes the
routed source at argument `+0x08` to `0x00960DE0` on the receiving
selector's item accessor at interface `+0x2EC`. A nonnegative result
enters `0x0096EC00` at `0x0096ED34` with that index and flags `0, 1`.
The index belongs to this receiver's lookup. This handler has no call
to forward a ListBox selection to the owning ComboBox.

The ordinary ComboBox handler `0x00968A20` calls `0x0091C970` and runs
its own lookup of the routed source at `0x00968A2E..0x00968A3F`. With a
nonnegative result, the property guards and open bit `0x20` permit the
close write at `0x00968A83..0x00968A8B`. It sets bit `0x04` and invokes
the `IsDropDownOpen` callback through `0x0099C680` at `0x00968A8D`.
This branch does not test whether the preview changed `SelectedIndex`.

The producer order permits a selector to request its index during
preview, followed by the ComboBox requesting closure on ordinary
release. Both requests depend on delivery to their respective handlers
and each source lookup. The Journal row's concrete native event source,
the item-container construction that makes it recognizable to each
receiver, and its effective route through the retained popup remain open.

## Retained template parts

STATIC. The template part setup at `0x009683C0` resolves these
names through `0x00910980` and retains their results on the ComboBox.

| Part | String VA | Retained field | Assigned at |
| --- | --- | --- | --- |
| `PART_ListBox` | `0x01070944` | `+0x4C4` | `0x0096863B` |
| `PART_Popup` | `0x01070988` | `+0x4C8` | `0x00968715` |
| `PART_EditableTextBox` | `0x01070970` | `+0x4CC` | `0x009686F9` |

The list and popup lookup branches explicitly clear their fields when the
result is null (`0x0096862F` and `0x00968708`). A nonnull list supplies
its `ItemsPanel` field at `+0x35C` to the ComboBox's ItemsPanel setter
`0x00963540` at `0x00968641..0x0096864B`. See
[constructed ListBox parts](sqwt-listbox-constructed-parts.md#constructed-members).
The routine also looks up `PART_ListBox_ScrollViewer` on the list at
`0x0096865D` using the name at `0x01070954`.

The same setup pairs `PART_ListBox` at `0x01070934` with
`ComboBox:ListBox:Background` at `0x010708CC`. It passes those
strings to `0x00930BA0` at `0x00968590`.

## Popup bindings

STATIC. The ComboBox type registers `MaxDropDownHeight` at
`0x00F24300` with descriptor `0x0135B1D4`. The internally constructed
popup at `0x00969170` takes the ComboBox supplied by its caller
`0x00969830`. This path sets the popup's `PlacementTarget` to that
owner through `0x009A5650` and descriptor `0x01361514`. It installs
two bindings on the popup through `0x00911ED0`.

| Source on the owner | Destination on the popup | Attach call |
| --- | --- | --- |
| `IsDropDownOpen` (`0x0135AFC0`) | `IsOpen` (`0x0136155C`) | `0x00969404` |
| `MaxDropDownHeight` (`0x0135B1D4`) | `MaxHeight` (`0x013588EC`) | `0x0096943A` |

The target descriptors register at `0x00F28CE0` and `0x00F21EA0`,
respectively.

## Target-relative popup rectangle

STATIC. The Popup constructor initializes `Placement`, descriptor
`0x01361538`, with zero at `0x009A5C49..0x009A5C66`. The property
setter `0x009A56B0` addresses the stored byte at Popup `+0x2C8`.
When `PlacementTarget` at `+0x2B4` is nonnull, the arrange override
`0x009A5230` sums that target's `+0x24` and `+0x28` offsets along
the visual parent chain at `+0xA4` (`0x009A5282..0x009A52BE`).
The rectangle width comes from the target's actual width `+0x1B4`
and its height from the incoming rectangle's `+0x10` word. The
callback adds the two Popup offset terms, scaled by its virtual
`+0xC4` result, to the summed origin. The zero placement branch
then adds the target's actual height `+0x1AC` to Y. The other branch
subtracts the Popup's current actual height instead
(`0x009A52C0..0x009A5310`). The resulting rectangle goes to
`0x009302F0` at `0x009A534B`.

The field identities are in [Visual offsets](sqwt-render-transform.md#arranged-position-in-draw-and-hit-testing)
and [Point containment](sqwt-number-input-button-frames.md#painted-dimensions-and-point-containment).
The target-relative branch contains no screen-edge choice. Upstream
writers of `Placement`, effective clipping and layer order require
separate traces.

### Height limit

STATIC. The `MaxHeight` setter at `0x0092EDF0` targets FrameworkElement
`+0x1CC` through descriptor `0x013588EC`. The arrange core calls
`0x0092FD20` at `0x00930412`. At `0x0092FEFC..0x0092FF1F`
that function takes a non-sentinel maximum from `+0x1CC` and scales
it by virtual slot `+0xC4`. The height branch at
`0x0092FFC8..0x0092FFF4` checks the effective minimum first. When
the candidate is above that minimum it caps the height by the staged
maximum. The result reaches virtual arrange slot `+0xD8` at
`0x00930012`. This traces an arrange bound. The visible row count and
popup scrollbar behavior depend on other controls.

### Effective default drop-down height

STATIC. The `MaxDropDownHeight` descriptor is `0x0135B1D4`,
registered with ordinal 4 at `0x00F24300`. The ComboBox constructor
`0x009695C0` initializes its holder at `+0x4BC` from the binary32
constant at `0x01070348` at `0x009696CD..0x009696F5`. That constant
is `-20000000.0`, the Sqwt `NaN` sentinel.

The distinct ComboBox property bridge at `0x0135B1A0` is initialized
at `0x00F24320`. It receives vtable `0x01070A50` and getter member
`0x00968230` at `0x00F24348..0x00F24358`. Its getter wrapper at
vtable slot 2, `0x009A71C0`, invokes that stored member. The generic
[property read](sqwt-keyframe-target-binding.md#observed-controltemplate-owner-and-binding)
reaches the property bridge through virtual `+0x08` of its property info.

Getter case 4, table `0x009683A8` entry `0x00968316`, reads the
holder and compares it with the sentinel at `0x00968320..0x00968331`.
Equality takes the global Sqwt root pointer at `0x01356E10`, reads
its `+0x1BC` float and divides by the binary64 `3.0` at `0x00F62FF0`.
The result is stored as binary32 at `0x00968345`. A non-sentinel
holder passes through unchanged. Both paths format that effective value
through `0x00988D50` at `0x00968353` and return a successful read.
The formatter's special values and numeric path are recorded under
[special float values](sqwt-binding-converter-parameter.md#special-float-values).

The root field is `Height`. Its setter
`0x0092ED10` uses descriptor `0x01358934` and holder `+0x1BC` at
`0x0092ED1F..0x0092ED38`. The descriptor identity is recorded under
[dimension identities](sqwt-progress-template-style.md#value-and-indicator-layout-consumer).
The [Desktop source](sqwt-desktop-relative-source.md#writers-of-the-dword) identifies the root
as `Sqwt::DesktopWindow`. Resize `0x0091A310` stores incoming dimensions
at `+0x470` and `+0x474`, then calls `0x0091A0D0` at `0x0091A36C`.
That helper divides the stored height by virtual `+0xC4`, stores a
binary32 result and calls the Height setter at `0x0091A131`. This
normalizes the incoming height through the current layout scale.

Consequently an attached owner binding with the default holder obtains
root `Height / 3` before the popup's ordinary maximum-height arrangement.
A finite positive root Height of at least 120 provides a cap of
at least 40. The natural desired sizes and surrounding decoration determine
whether two controls with `MinHeight=20` fit. A missing root, unattached binding, invalid Height,
actual popup measure, scaling and clipping require their own qualification.

## Installed Journal category declarations

MEASURED. The standard `widget/JournalListWidget.form` binds
`ComboBox_Category_Quest.ItemsSource` to resource
`XmlData_QuestComboBox` at `/QuestComboBox`. That resource names the
maker `QuestComboBox`. The control selects
`ControlTemplate_ComboBox` and `DataTemplate_ComboBoxItem_Quest`.
The selected template in `widget/JournalListWidget.tpl` has a
`PART_Popup` with `PART_ListBox` as its list child. The child
declares neither `ItemsSource` nor `ItemTemplate`. The popup's
`PlacementTarget` binding refers to the templated parent. It binds
`IsOpen` and `MaxHeight` to the same owner properties as the
internal popup path above and supplies no `Placement` override.
Under `Popup.InputBindings`, line 52 binds `Escape` to
`ComboBox.CloseDropDown` with `CommandTarget` bound to the templated parent.
The installed `PlacementTarget` and `MaxHeight` strings omit the
outer closing brace of their binding expression. The `MaxHeight`
string names `Mode=OneWay` and the `IsOpen` string is balanced
and names `Mode=TwoWay`.
The script-side row keys and publish call are recorded in
xivl-client-scripts:docs/journal-list-row-writes.md, Quest category rows.

The standard form selects ComboBox style `COM_basis` from
`common/default.style`. Its `ListBox` part points to ListBox style
`LIB_basis_comboList`. The list's `Background` points to Window
style `WIN_basis_comboList`. The Window's normal `Frame` selects
skin `WIN_basis_comboList_frame_N`.

At template line 42 the DockPanel's childless `PART_DropDownButton` is a
ToggleButton docked right, aligned left and top, with `Focusable=False`.
Its `IsChecked` binds TwoWay to `IsDropDownOpen` on the templated parent.
It leaves `ClickMode` and `Command` at their defaults. The next child,
`PART_DropDownButton_Text`, is a separate ToggleButton with the same
checked binding. It holds the `PART_Label` TextBlock. At line 44 the
label's `Text` binds OneWay to `Text` on the templated parent. Under
`TextBlock.InputBindings`, that label declares one
`MouseAction=LeftClick` MouseBinding to `ComboBox.OpenDropDown`
on the templated parent.
The template also declares `ApplicationCommands.Operate` to open
and `SelectionChanged` on `ComboBox` to
`UILuaCommands.SelectionChanged`. The trigger at template line 34 has
`RoutedEvent=SelectionChanged` and `SourceType=ComboBox`. Its action at
line 35 has only the `Command` attribute. It omits `CommandTarget`,
`CommandParameter`, `PropertyName1` and `PropertyName2`.

STATIC. The `ExecuteCommandAction` constructor `0x009B2D00` calls
`0x00954C00` at `0x009B2D2B`. The base constructor passes descriptor
`0x0135A244` and holder `+0x54` to `0x00953B10` at
`0x00954C82..0x00954C99`. That helper stores the shared default record
`0x01361160` at `0x00953B1F`, with kind 0 as in the
[Storyboard default record](sqwt-keyframe-target-binding.md#default-completion-record-and-event-arguments).
When the action retains those defaults, the native command uses kind 0
without an index payload. Its default target is the trigger event
source if that casts to `FrameworkElement`.
[Action substitution and dispatch](sqwt-command-parameter-grammar.md#executecommandaction-text-substitution).

| SQEX input below `client/sqwt` | Bytes | SHA-256 |
| --- | --- | --- |
| `widget/JournalListWidget.form` | 3434 | `c72aeec944ae2072d4189cd0890bba6ca25d414d21393ee5d6eb086e017a939d` |
| `widget/JournalListWidget.tpl` | 8692 | `12f30656cf5b8945ebec43f7c7756bc47a3e67ab8fe9160d09a2f15abb8a616f` |
| `common/default.style` | 353783 | `632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0` |

### LeftClick gesture

STATIC. The MouseBinding reader `0x00948720` installs
`LeftClick` (string `0x0106D16C`) with value zero in the
primary action table at `0x0094876E..0x00948778`. The parser
at `0x0094883E` writes a matched action to markup `+0x174`.
`0x00947679..0x00947684` passes that byte to `0x0094D870`,
which stores it at MouseGesture `+0x18` at `0x0094D8AE`.

The MouseGesture vtable at `0x0106D7F0` has slot 4
`0x0094DB20`. It calls `0x0094D8E0` at `0x0094DB53`.
On the ordinary branch, the matcher accepts event descriptor
byte `+0x05 == 0x08` at `0x0094D9BD..0x0094D9C2`.
After the common modifier and optional device-result checks,
action zero selects `0x0094D9F8` through table `0x0094DAF8`.
That case requires event byte `+0x24 == 1`. The
[mouse argument constructor](../input/sqwt-rapture-mouse-device.md#mouseeventargs-construction-fields)
copies device byte `+0x08` there at `0x00545B96..0x00545B9A`.
The selected provider writes bit 0 of its current `+0x48` dword to
that byte at `0x00547FE1..0x00547FF8`. This is separate from
MouseButtonEventArgs `+0x44`, whose device `+0x10(mask)` result
drives the [double-click branch](../input/sqwt-pointer-route.md#double-click).
Current delivery to the label remains conditional.

### Arrow release and checked-state binding

STATIC. The ToggleButton interface table at `0x0106F18C` selects the
ButtonBase named preview handlers at slots 43 and 44 (`0x0097EFF0`,
`0x0097F080`). The constructor `0x0095D620` calls the default ButtonBase
constructor at `0x0095D64A`. With default `ClickMode=2`, the release handler
calls `0x0097EBA0` at `0x0097F11E` after the handled, hit-test and prior
pressed-state gates. The helper raises `Click` id `0x38`.
[ButtonBase release and Click](sqwt-command-parameter-consumer.md#button-mouse-source).

The ToggleButton's interface slot 13 (`0x0106F1C0`) selects `0x0097ECE0`.
It calls primary slot 71 at `0x0097ED20` before checking the optional
Command at `0x0097ED22`. Slot 71 (`0x0106F3D0`) selects `0x0095D2B0`,
which calls slot 75 (`0x0106F3E0`) at `0x0095D2BB`. Slot 75 selects
`0x0095D470`. That method reads the complement of checked bit `0x20` in
object byte `+0x3B4`. After the property guards it stores the changed bit
at `0x0095D4D6` and invokes `0x0099C680` at `0x0095D4D8` with the
`IsChecked` descriptor `0x0135A79C` and callback `0x0095D2F0`.
[IsChecked descriptor and guards](../input/game-controller-startup.md#gameconfig-and-checked-state-identity).

The callback first calls primary slot 6 (`0x00934B60`) at `0x0095D321`.
It reaches property listeners through `0x0092DF20`, `0x0093BD80` and
`0x00912AC0`, which checks notification mask `0x02` and calls `0x009114A0`
at `0x00912B69`. This precedes the callback's checked-bit test at
`0x0095D331` for checked or unchecked presentation.

The binding parser selects mode 2 for `TwoWay` at `0x00912777`.
With a registered matching target object and descriptor, the notification
handler takes `0x00998A82..0x00998AB4` and calls reverse transfer
`0x00998AD0`. With no converter, it reads the target property at
`0x00998B4E` and on success writes the source property at `0x00998B65`.
For the declared arrow endpoints these are `ToggleButton.IsChecked` and
the owner `ComboBox.IsDropDownOpen`. The latter's text setter arm at
`0x00968DC8..0x00968DE9` addresses `+0x4A8` and calls `0x009321D0`.
The boolean update at `0x0099C7DD..0x0099C806` compares the old and new
values before writing and dispatching the callback. A matching source
notification uses the same mode's forward transfer at `0x00998A96`.
[Binding listener registration](sqwt-style-reverse-binding.md#observed-listener-and-reverse-transfer).

This join requires the installed binding to attach and the named release to
reach the arrow's handler. The live hit footprint and routing precedence
while the popup is open remain unobserved.

## Property callback

STATIC. `0x009680D0` examines the descriptor index reached from callback
argument `+0x70`. The `IsDropDownOpen` registration writes zero to the
descriptor's index at `0x00F2426F`. For index zero, the callback tests
object byte `+0x4A8` bit `0x20` at `0x00968135`. When clear, it
conditionally invokes the object referenced at `+0x4CC`, constructs
`DropDownClosed` at `0x009681D8` and dispatches it through
`0x0091F1E0` at `0x00968210`. The set branch checks the popup pointer at
`+0x4C8` at `0x0096813E`, invokes its slot `+0x38` if present and
constructs `DropDownOpened` at `0x00968169` for the same dispatch.
The receiving handlers remain unverified.

### Popup visibility and focus request

STATIC. Popup constructor `0x009A5B70` requests `Focusable=true` at
`0x009A5DA6..0x009A5DAE` through `0x0093C3C0`, which writes via the
`Focusable` descriptor `0x0135975C`. The installed `PART_Popup` has no
local `Focusable` override.

The ComboBox callback calls primary slot 6 at `0x00968102` before its
open-state branch. Cell `0x01070BC4` selects `0x00960410`, which takes
the property notification path through `0x0092DF20` at `0x00960454`.
With the declared binding attached and listening, a matching source
notification can transfer the new `IsDropDownOpen` value to `Popup.IsOpen`
through the [forward binding route](sqwt-keyframe-target-binding.md#observed-controltemplate-owner-and-binding).
The Popup setter arm `0x009A57FA..0x009A581B` addresses `+0x2CA` for
descriptor `0x0136155C` and calls `0x009321D0` with callback `0x009A4EA0`.
The callback's descriptor index 6 arm tests bit `0x20` in `+0x2CA` and
requests Visibility 2 (Visible) at `0x009A4ED8` when set, or Visibility 1
(Hidden) at `0x009A4EE5` when clear.

After notification returns, the ComboBox checks its open bit and retained
popup pointer at `0x00968135..0x00968144`. If both pass, it calls input
slot 14 on the popup at `0x0096815B`. Popup cell `0x0107BD9C` selects
focus request `0x0091E3E0`, which checks the receiver's Focusable and
visibility slots before admitting the request. The path can redirect or
be canceled before the keyboard-focus store at `0x0091E75C`.
[Focus transfer guards](sqwt-window-trigger-order.md#focus-transfer-and-refresh).

This orders the opportunity for the binding to request popup visibility
before the owner's popup focus request. It applies to a changed owner
value from the arrow's reverse binding as well as a command. The explicit
Open command can make another request after this callback. It prefers
the retained list at `0x00968B1B..0x00968B4A`, whose input cell
`0x01072124` also selects `0x0091E3E0`. The delivered visible state and
final focus recipient depend on the admitted binding and focus operations.

### Recipient after the Popup focus request

STATIC. LLVM 21.0.0 x86-32 disassembly and file-backed PE table reads
qualify the retained Popup request at `0x0096815B`. For Popup input
table `0x0107BD64`, guard cells `0x0107BD68` and `0x0107BDC0` select
`0x0091C3D0` (Focusable bit) and `0x00939AA0` (effective visibility).
The latter tests the receiver and walks its logical ancestry through
primary slot `+0x60`. The keyboard-focus store requires effective
visibility.

At `0x0091E610..0x0091E61E`, input slot `+0x68` receives mode
`0x0F`. Popup cell `0x0107BDCC` selects `0x0092E650`, whose mode
calls `0x0092E5F0` at `0x0092E6BC`. That helper's own-candidate test
calls primary slot `+0xE4` at `0x0092E622` after its input gates. Popup
cell `0x0107BF70` selects the constant-false `0x009A4D90`. The helper
can therefore search current descendants through `0x0092E020` at
`0x0092E635`. If this yields no candidate, mode `0x0F` attempts the
logical ancestor at `0x0092E6C7 -> 0x0092B150`, then logical scope and
Desktop fallbacks at `0x0092E6E1..0x0092E71A`.

A distinct nonnull result redirects through its focus slot at
`0x0091E620..0x0091E62F` and leaves the original request's direct
store arm. A null or equal result can continue to the preview
and remaining guards for the store at `0x0091E75C`. A redirect or a
preview result can leave the Popup absent from the actual focused
interface's current route. The standard System template sets its
ListBox and inline items to IsTabStop False. The realized descendant,
ancestor or fallback still determines the recipient.
[Selected stock parts](https://github.com/XIVLegacy/xivl-client-scripts/blob/9d09a659b4f71f54550c1f230c4b728ede4fce4b/docs/config-system-widget-contract.md#closed-frame-rate-presentation).

### Escape on the popup route

STATIC. The key parser's table row `0x012E2DE0` pairs `Escape` string
`0x0106CF90` with code `0x1B`, which `0x00946DD8` reads on a match.
For delivered down input, the Desktop calls `0x0091EE90` first with
`PreviewKeyDown` (`0x0091AD53`), then with `KeyDown` (`0x0091AD62`).
The current focus entry and ancestor walk determine whether the ordinary
event visits `PART_Popup`.
[Routed key-down producer](../input/keyboard-movement-bindings.md#routed-key-down-and-key-up).

On a visit to that Popup, `KeyDown` dispatch at `0x0091D400..0x0091D40B`
selects input slot 38 (`0x0107BDFC -> 0x0091F440`). After its callback,
command-associated matcher and any provider collection, the method passes
the popup's own input binding collection at interface `+0x28` to
`0x00921110` at `0x0091F4A5`. The walker checks handled state, the resolved
target's current eligibility and the gesture before invoking the retained
command with its target at `0x00921233`.
[Keyboard binding consumer](../input/keyboard-movement-bindings.md#keyboard-binding-consumer).

With the declared target resolved and the binding admitted, the owner's
`ComboBox.CloseDropDown` branch at `0x00968B58..0x00968BB6` requests the
close and marks the command handled. The observed branch requires an
unhandled command and checks the current open bit before the close write.
The ordinary KeyGesture constructor installs table `0x00FC5AA4` at
`0x0068C5A3`. Its slots 5 and 9 are `0x0068C5D0` and `0x005584F0`.
If the command returns exactly 1 and the binding collection's saved
`+0x20` is unchanged, the walker calls slot 9 at `0x0092126D`. That
sets the key event handled byte at `0x005584F4`. Later bindings
without HandledEventsToo then skip the event. The route-stop byte
has its own producer.

The selected System Popup has its own Escape binding to the templated
ComboBox. The selected ListBox style's separate `UILuaCommands.Cancel`
trigger requests the same close command. Stock Escape row 20 can
request `UILuaCommands.Cancel`, for which System Lua also registers
the root. These use their own delivery conditions. Popup-local Escape
requires an actual KeyDown route visiting the selected current Popup
and successful binding admission. The Popup itself or an attached
descendant can qualify when it holds current keyboard focus and the
route reaches the binding before it is handled.
The initial Journal focus recipient and the System route order
between the binding, ListBox trigger and root remain conditional.
[Stock row](../net/target-command-handler.md#key-bindings).
[System root and close](https://github.com/XIVLegacy/xivl-client-scripts/blob/008ae872632c3c6dee818d9c3ddd3baf5d03fb7b/docs/config-system-widget-contract.md#system-child-and-shared-close).

## Installed Log font popup declarations

MEASURED. The standard `widget/LogSettingWidget.form` imports
`common/COMBasisLabel2.tpl`. Its two font owners, `ComboBox_Font_Win1` and
`ComboBox_Font_Win2`, select `ControlTemplate_ComboBox`, style `COM_basis`
and Width 108. Both declare Text `@1392` and no local
`MaxDropDownHeight`. Each owns three inline ComboBoxItems, in this order:

| Owner | Item names under `ComboBoxItem_FontSize1_` | Content selectors |
| --- | --- | --- |
| `ComboBox_Font_Win1` | 1, 2, 3 | `@1392`, `@1393`, `@1394` |
| `ComboBox_Font_Win2` | 4, 5, 6 | `@1392`, `@1393`, `@1394` |

Each item selects `ControlTemplate_ComboBoxItem`, with style `NULL`,
IsTabStop False, IsHitTestVisible False and FontEdge True. The selected
item template has one `Button_XXX`, style `BTN_basis_listboxSelect`,
MinHeight 20 and MinWidth 100. Its Content binds OneWay to the templated
parent's Content. The Button declares no Command or parameter.

The selected `ControlTemplate_ComboBox` and `ControlTemplate_ComboBoxItem`
nodes are structurally equal to those in the actual selected System carrier,
`widget/ConfigSystemWidget.tpl`. This comparison preserves names, attributes,
child order and non-whitespace text. It does not equate the whole files.
The selected `Style_ListBox_Commands` differs only by the Log template's
additional `SoundPlayerAction`, FileNumber 1, after its Cancel close action.
The [System declarations](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/config-system-widget-contract.md#standard-frame-rate-popup-gestures-and-inline-source-lookup)
record the common `COM_basis` arrow and list skin selection. The Log owners
have three inline items rather than System's two.

The common selected shape has a DockPanel with the childless right-docked
ToggleButton `PART_DropDownButton`, the separate ToggleButton
`PART_DropDownButton_Text` containing `PART_Label`, and `PART_Popup`
containing `PART_ListBox`. Both toggles are Focusable False and bind
IsChecked TwoWay to the owner's IsDropDownOpen. They declare neither Command
nor ClickMode. The label binds Text OneWay to the owner, declares Height 16,
FontSize 13 and Padding `2,-1,0,0`, and has the separate LeftClick binding
for `ComboBox.OpenDropDown` with the templated parent as explicit target.
The [arrow release and binding](#arrow-release-and-checked-state-binding)
path qualifies the Toggle Click opening. It is distinct from that label
binding and from the template's `ApplicationCommands.Operate` open trigger.

The template's `Selection` event has SourceType ComboBox. Its actions are
`UILuaCommands.Selection` with omitted target and parameter, followed by
sound 3. This differs from the Journal template's SelectionChanged command.
Popup binds IsOpen TwoWay, PlacementTarget to the owner and MaxHeight to
owner MaxDropDownHeight. The latter two strings have the same omitted outer
closing brace as the Journal declarations. The popup declares no Placement
or Focusable override. Its Escape binding targets the owner with
`ComboBox.CloseDropDown`. The selected ListBox Cancel trigger requests that
same command and then sound 1. Neither close declaration requests Selection.

STATIC. The [retained-part setup](#retained-template-parts),
[target-relative rectangle](#target-relative-popup-rectangle),
[default height](#effective-default-drop-down-height) and
[visibility/focus sequence](#popup-visibility-and-focus-request) apply only
when those current parts and bindings are admitted. They do not establish a
new Desktop widget, additional modal ownership or an unconditional layer order.
The installed declarations establish ordered inline contents, not a measured
current popup rectangle or an assurance that all three rows fit.

The [qualified inline Button contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/config-system-widget-contract.md#qualified-inline-button-hit-and-attached-input-route)
checks child descent at `0x0097E0BE` before the parent leaf test, the Button's
own hit gates at `0x0092B640`, and retained input parents through
`0x009313C0 -> 0x0091E180`. Its conditional current Button-to-row-to-panel
and Popup-to-ComboBox chain also applies to these same native types.
The inline item's local False alone neither admits nor rejects its Button.
Current panel order and recursive descendant lookup `0x009C3A30` must agree
with the logical inline order before the [named release](#named-left-button-release)
can request index 0, 1 or 2. Preview `0x0096ED00` can request Selection,
including an equal valid index. Ordinary `0x00968A20` independently checks
its current source before closing. The Lua work/receiver mapping is in
[the font selector script contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/c70f7cd44d11b700ccc3c0ee080bf9341bc0f45c/docs/log-setting-widget-contract.md#font-selector-propagation).

UNKNOWN. Current attachment, source, visibility, hit, handled and focus
conditions remain required. No automatic sibling-popup close, guaranteed
focus restoration, Escape-versus-root Cancel precedence or original rendered
result is established. Displaying the installed options does not by itself
establish physical row selection.

| SQEX input below `client/sqwt` | Bytes | SHA-256 |
| --- | ---: | --- |
| `widget/LogSettingWidget.form` | 29354 | `735fcbead763abf4027715579929cf8aec6a1d5515946d8e1c3421b0623840e8` |
| `common/COMBasisLabel2.tpl` | 3607 | `e6b671d0ce096fcb9e807e0a2cef52df36ccdbc6ea19b7c1c7708644673bf043` |
| `widget/ConfigSystemWidget.tpl` | 3561 | `7968c998152122313cd3e5e2dd001182222122a316745c419d5ff3afa4feca09` |

To reproduce, authenticate these carriers and decode with
`xivl-tools:tools/blowfish.py`, using each basename as the key. Select the
named owner nodes, the two keyed ControlTemplates and Style_ListBox_Commands.
Compare XML names, attributes, child order and non-whitespace text. Removing
only the Log Cancel trigger's sound-1 action makes the selected list styles
structurally equal. Keep decoded markup private. The native references above
retain the executable identity, disassembly method and runtime limitations.

### Selected noneditable font popup focus boundary

STATIC. The focus request above can consult scope history before the
requester's own mode `0x0F`. At `0x0091E563..0x0091E608`, this requires
a matching retained scope entry, the requester equal to that scope, a
different remembered recipient, and the remembered recipient's visibility
and enabled gates. An admitted mode-`0x0F` candidate can receive a focus
request and return before the requester's search at `0x0091E610`.
These predicates do not establish that the selected Popup is its current
scope or that any remembered recipient exists.

The descendant search reads the current child enumerator at complete
element `+0x254` through `0x0092D866..0x0092D8C8`. In the mode-`0x0F`
arm, `0x0092E207..0x0092E243` skips an effectively invisible subtree,
returns a child only after its Focusable, primary `+0xE4` and enabled
gates return 1, or recursively searches it. Exhaustion returns null.
The [ancestor and scope fallbacks](#recipient-after-the-popup-focus-request)
still apply. The stored focus can therefore be a descendant, a redirected
ancestor or fallback, or the Popup after a null or equal result and the
remaining preview guards. The first or selected inline row is not fixed
by the installed declarations.

STATIC. Provider ordering is local to the visited input interface I.
Construction clears `I+0x6C` at `0x0091E120`, and setter `0x0091CDA0`
writes that field at `0x0091CDA4`. Standard non-Desktop form registration
passes the resolved form root's input interface to that setter at
`0x005387AC`. Parent attachment stores `I+0x60` and its attached flag at
`0x0091E1B2..0x0091E1B5` without copying a provider. KeyDown checks the
visited I's provider at `0x0091F46F..0x0091F499`, then its local collection
at `0x0091F49E..0x0091F4A5`. This step performs no ancestor-provider lookup.
INFERRED. With the Popup's constructor value retained, no local provider
precedes its Escape binding. The earlier callback, command-associated
matcher, preview handling and subsequent ancestor route remain separate
gates. The current provider value and a route visiting this Popup are
required before choosing Popup Escape over root Cancel.

STATIC. Both selected font toggles declare Focusable False. A qualifying
press still reaches `0x0092EBB7 -> 0x0092EA10`, whose ineligible-self arm
can request an eligible ancestor through `0x0092EB0D..0x0092EB24` and
`0x0092B150`. Focus before release is therefore conditional, rather than
necessarily unchanged. After close, `0x009681A8..0x009681C1` explicitly
requests focus only for a nonnull retained `PART_EditableTextBox`. This
selected template has none. It declares no selected-index reset on close.
Visibility notifications, handlers and the surviving focus route still
qualify any restoration. The shared [Hide focus boundary](../input/sqwt-window-raise-links.md#focus-within-bit-across-a-hide)
does not supply a guaranteed return recipient for this Popup.

STATIC. Input destruction clears `0x01357020` only when it equals the
destroyed interface (`0x0091DC83..0x0091DC97`). It also clears a matching
remembered recipient in the scope-pair vector at
`0x0091DCF1..0x0091DD2E`. These are destruction guards, not evidence that
closing or replacing a retained part destroys it. Current part identity,
attachment, scope history and focus remain required after replacement.
Up, Down and Operate selection are outside this conditional Escape join.

To reproduce, use the pinned executable above, Ghidra disassembly at the
cited intervals and section-mapped PE instruction reads. Check the current
part tables and authenticated Log template before joining the generic
focus and key methods to these selected controls. No original execution,
stored current focus or rendered result is established.

### Qualified Log font Popup descendant and input-parent join

STATIC. Popup Child descriptor `0x01361484` selects the property callback
at `0x009A4EEF..0x009A4F40`. It detaches the previous child at Popup `+0x2C0`
and takes the current child at `+0x2BC` through visual attachment at
`0x009A4F38 -> 0x00940B30` and logical attachment at
`0x009A4F40 -> 0x009313C0`. Logical attachment supplies the input parent
at `0x009313EF..0x00931405` and appends the child to the logical vector at
`0x00931478..0x00931482`. The ComboBox part setup retains the resolved
`PART_Popup` at complete owner `+0x4C8` and attaches it logically at
`0x00968710..0x0096871B`. It also supplies the retained ListBox's ItemsPanel
to the ComboBox ItemsPanel setter at `0x00968641..0x0096864B`. These joins
require the current successful part resolution, property and item admission.

STATIC. The Popup mode-0x0F descendant search calls `0x0092E020` and
recurses directly at `0x0092E23A`. The separate explicit OpenDropDown
ListBox request dispatches through input cell `0x01072154 -> 0x00961760`.
That special mode-0x0F arm requires a current ItemsSource at ListBox
`+0x354` and its flag and index guards. Failure proceeds to the ordinary
mode helper at `0x00961801`.

STATIC. The ComboBoxItem constructor installs primary table `0x010807FC`.
Cells `0x010808E0` and `0x010808E4` at `+0xE4` and `+0xE8` read
IsTabStop and TabIndex through `0x00936F50` and `0x00936F60`. Button
cells `0x01073D90` and `0x01073D94` use the same readers. The selected
inline rows declare IsTabStop False. The descendant walk can still inspect
their attached content.

INFERRED. If the current Popup, PART_ListBox and constructed panel own
the realized inline rows in retained order, the first eligible Button can
win the search. The candidate is `Button_XXX` inside
`ComboBoxItem_FontSize1_1` for Win1 and `ComboBoxItem_FontSize1_4` for
Win2. This requires equal default TabIndex, clear child-order rotation,
effective visibility, the current selected template, the Button's focus
and enabled gates, and absence of an earlier eligible child. A failed
condition leaves the generic descendant, ancestor and scope fallbacks.

STATIC. The remembered candidate shortcut compares the requester with the
input returned by `0x0091C370` at `0x0091E574..0x0091E57B`. When the
retained chain reaches the registered Desktop, that helper follows
`I+0x60` at `0x0091C39E` and returns the interface immediately below
Desktop. For a Popup below that form root, the equality fails. A distinct
descendant result receives a request at `0x0091E62F`. A successful request
after preview and other guards commits focus at `0x0091E75C` to
`0x01357020`.

STATIC. The ordinary key route reads `0x01357020` at
`0x0091EEBD..0x0091EEF4` and builds the current input ancestor chain
through `I+0x60` at `0x0091E267..0x0091E2BD`. A committed Button
whose chain contains this exact PART_Popup can reach
[Popup Escape](#escape-on-the-popup-route), subject to earlier preview,
local handlers and route stops. The noneditable template lacks the part
that permits the explicit close focus request at
`0x009681A8..0x009681C1`. Current focus after Hide remains open.

The Configuration child and chat-menu root openers each require their
own retained graph and modal admission. Live realization order, the
committed initial recipient, post-close focus and Up, Down and Decide
remain unverified.
[Script openers](https://github.com/XIVLegacy/xivl-client-scripts/blob/88638b5cb64cb5107cf20709ef9cde8be0ba2f5a/docs/log-setting-widget-contract.md#opening-callers).

Reproduce with the authenticated executable and carriers above. Compare
the selected part setup, Child property callback and input/focus spans
to file-backed PE instructions. Check the Popup mode cell
`0x0107BDCC`, ListBox cell `0x01072154` and the four tab-property cells
against the PE table values.

### Qualified font row Decide and separate vertical focus

STATIC. For the selected inline font graph above, both the ComboBox and
ListBox Executed cells matter. ComboBox cell `0x01070B88` selects
`0x00968AA0`, which first calls Selector `0x0096ED40`. ListBox cell
`0x010721F0` selects that Selector directly. The Selector's Operate arm
has no local handled test. It resolves the original source through
`0x00960DE0` at `0x0096ED9B`, then issues a fresh kind-1 SelectIndex
to its own input interface at `0x0096EE02`, with a null parent event.
The selected Button's preceding Operate arm raises Click and marks the
original Operate handled at `0x0097EE41`, then raises Click at `0x0097EE90`.
[Operate on a source row](../input/sqwt-pointer-route.md#operate-on-a-source-row).

STATIC. The no-ItemsSource lookup uses each current generator's `+0x10`
cell. Both ComboBox cell `0x01070A2C` and ListBox cell `0x01071E14`
select `0x009C3A30`. ItemsPanel notification supplies the current panel
to generator `+0x24` at `0x009631BB..0x009631D1`. Both selected cells
`0x01070A40` and `0x01071E28` select `0x009C3BD0`, which retains it at
generator `+8`. The selected owner/part setup shares the ListBox panel
with the ComboBox. With the same current panel and child order retained,
the Button descendant of the first declared font row resolves to index 0
in both receivers. The other rows resolve to 1 and 2. Missing panel,
membership or successful realization does not receive that inference.

STATIC. A self-targeted SelectIndex does not retain the outer Button as
its source. With the new event's source initially null, the explicit route
`0x0091F590 -> 0x0091E1C0` fills event `+8` from target input `+0x68`
at `0x0091E20F..0x0091E217`. The nested ListBox SelectIndex therefore
has the complete ListBox as source. Its own Selector requests SelectedIndex
and Selection before setting handled at `0x0096EE45`. When that command
continues to the ComboBox, the base SelectIndex setter arm skips the
handled event. The ComboBox's later comparison with its retained ListBox
at `0x00968BBF..0x00968BCE` is outside that handled gate. Its guarded
open-state arm clears IsDropDownOpen at `0x00968C18`, then calls the
property notification at `0x00968C1A`.

STATIC. Handled alone does not end the already-built outer Operate route.
`0x0091D210` stops on event byte `+0x17`. If that route still visits the
owning ComboBox, its Operate arm can issue its own fresh SelectIndex,
again without inheriting the original handled state. The current source
lookup then requests the same owner index. `0x0096EC53..0x0096ECA5`
requests Selection for every requested index other than -1, including an
equal index. The selected template's SourceType ComboBox excludes the
ListBox's earlier Selection from this font action. An equal SelectedIndex suppresses the property change callback. The separate
Selection event still runs.
[Selection events](#selector-payload-and-events).

STATIC. The selected template also has the separate Operate OpenDropDown
action. Control dispatch invokes native handlers before its template
collection at `0x00938BE3..0x00938C5E`. ExecuteCommandAction passes the
original event as parent at `0x009B2B7E`. RoutedCommand copies a handled
parent into the new preview at `0x0092801B..0x00928023`. If that preview
stays handled, `0x00928099..0x009280AA` skips the new Executed dispatch.
Under that retained state, this action does not undo the earlier close.
Trigger processing can clear the original handled value only after the
action returns at `0x009B1996..0x009B19A7`, then restores its handled
result at the end of the action traversal. Earlier handlers, preview
writers and reentrant Selection or visibility callbacks remain conditions.

INFERRED for an admitted ordinary Enter/Operate whose current source is
the first eligible Button under `ComboBoxItem_FontSize1_1` or
`ComboBoxItem_FontSize1_4`, with the qualified popup input chain, both
generators retaining the same realized panel, surviving preview/route and
property gates, and no intervening mutation. The ListBox request uses 0,
the nested source-qualified branch requests close, then the outer owner
request uses 0 and sends the ComboBox Selection used by the font script.
The selected inline row and Button declare no competing Operate or Click
action. Physical delivery, final pixels, post-close focus and external
Selection observers remain open. The ordinary close requires the retained
ListBox join.

STATIC. Ordinary unmodified Up and Down remain distinct. Their default
MoveFocus parameters are 2 and 4. The shared PreviewExecuted handler
`0x009641E0` requires nonnull ItemsSource at complete receiver `+0x354`
before the published indexed scan. Both selected inline owners declare no
ItemsSource. With a retained null value, that scan cannot provide an
ordinal step. The ordinary FrameworkElement arm instead uses
`0x0091CD60 -> 0x0092E650`. Its anchor-hidden arm can reveal the anchor
without choosing a new recipient. With that gate open, it can reach
`0x0092C920 -> 0x0092C540`, using current geometry, sibling/descendant
eligibility and ancestry. The selected PART_ListBox explicitly declares
KeyboardNavigation.DirectionalNavigation Cycle. That declaration does not
turn the excluded indexed scan into a modulo-three rule. The next Button and endpoint cycling depend on the current geometric
search inputs and admitted ancestor mode. The exact focus step and its
boundaries remain open.

Reproduce with the identified executable and the authenticated Log Settings
carriers above. Check the dispatch cells with Ghidra 12.1.4 and compare
the cited addresses against the file-backed PE instructions. The selected
Button style is in `common/default.style`, 353783 bytes, SHA-256
`632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0`.

### One qualified vertical font Button step

STATIC. With the inline owners' null ItemsSource retained, the indexed
preview scan above does not supply the step. When the current MoveFocus
recipient is its row Button, input `+0x64` selects `0x0091CD60` and mode
`+0x68` selects `0x0092E650`. Direction 4 is Down and direction 2 is Up.
The anchor visibility test at `0x0092E672` precedes the directional call.
Failure requests anchor visibility and returns no candidate. With that
gate already open, `0x0092E808..0x0092E815` passes the complete current
Button as both starting element and original geometry source to
`0x0092C920`. A returned complete element is adjusted to its input
interface at `0x0092E824` and can receive the ordinary focus request at
`0x0091CD7F`. Focus preview and current eligibility remain required.

STATIC. `0x0092C920` checks current primary `+0xB4`, then the logical
parent at element `+0x240`. Button and ComboBoxItem cells `0x01073D60`
and `0x010808B0` select constant-false `0x0092A0F0`. At each admitted
level, `0x0092C99C..0x0092C99E` searches the parent's retained child
vector at `+0x260`, keeping the original Button as the score source.
The parent recursion at `0x0092CADA..0x0092CAED` keeps that same source.
Current graph and stop predicates still qualify reaching the row panel.

STATIC. The candidate walk checks effective visibility at
`0x0092C675..0x0092C68A`. The ordinary clear-`+0x204`-mask-`0x20`
arm builds source and candidate samples through `0x0092B030`,
`0x0092AF70` and `0x0092AFD0`. It sums visual `+0x24/+0x28` along
`+0xA4`, then converts through `0x009D6600`. Button and ComboBoxItem
primary `+0xA8` cells `0x01073D54` and `0x010808A4` select
`0x0092C140`, whose ordinary rectangle uses actual width `+0x1B4` and
height `+0x1AC`. The candidate's ancestor extent from `0x0093F3C0`
intersects that local rectangle at `0x0092C73B`. A zero resulting width
or height skips it. This uses native geometry and clip extents. Effective height remains a
current rectangle value.

STATIC. Directional score `0x00929E00` rejects the wrong vertical side.
For a vertical move the ordinary nonoverlap score `0x00929DB0` weights the
squared horizontal delta by 64, adds the squared vertical delta and shifts
right by 4.
The [directional search](../input/sqwt-pointer-route.md#directional-search)
gives the full rule. Candidate
comparison is at `0x0092C7DF..0x0092C805`. A candidate that is not itself
Focusable, enabled and a tab stop is recursively searched at
`0x0092C837..0x0092C852`. This permits the selected row's IsTabStop False
while retaining an eligible Button descendant. A null descendant or the
current anchor recipient is excluded at `0x0092C859..0x0092C869`.

INFERRED sufficient first-step geometry. Retain the published selected
graph and order, with the current keyboard route and anchor on the first
Button. A sufficient concrete logical graph has the panel's current
`+0x260` vector equal to the three rows, each row's vector equal to its
one Button, and those current logical parent links in reverse. Require
the three row boxes and their Buttons to be fully visible native rectangles
with the same integer left X, positive width, common height H and tops Y,
Y+H and Y+2H. Let H
be positive and divisible by 4, with the conversions, score arithmetic
and offsets in range. Require the ordinary rectangle arm, no competing
eligible descendant, unchanged ancestry and no earlier interception.
Then Down samples the first Button at Y+3H/4 and the next two candidates
at Y+5H/4 and Y+9H/4. The second row's score is H^2/64 and the third's
is 9 H^2/64, each truncated and at least 1. The first row yields no
distinct candidate.
The search therefore returns the second Button before consulting an
ancestor Cycle fallback. For an exact conditional H=20 fixture the two
scores are 6 and 56. The installed row height remains a runtime input.

INFERRED under the same geometry and guards, with current route and anchor
on the middle Button, Up samples it at Y+5H/4 and the first candidate at
Y+3H/4. The first Button has score H^2/64, the third is on the wrong
side, and the middle yields no distinct candidate. The first Button can
therefore receive the ordinary guarded focus request. Different row and
Button sizes, clipping or fractional offsets require checking
their actual converted samples, extents and strict winner comparisons.

INFERRED under the same geometry and guards, with current route and anchor
on the middle Button and anchor visibility already 2. Down samples the
middle Button at Y+7H/4 and the third candidate at Y+9H/4. The third
Button has score H^2/64, the first is on the wrong side, and the
middle yields no distinct candidate. The search can therefore return
the third Button before an ancestor Cycle fallback. For the conditional
H=20 witness its score is 6. Decide submits the selection separately.

INFERRED under the same geometry and guards, with current route and anchor
on the third Button and anchor visibility already 2. Up samples the third
Button at Y+9H/4, the middle candidate at Y+7H/4 and the first at Y+3H/4.
Their candidate scores are H^2/64 and 9 H^2/64. The third
yields no distinct candidate. The middle Button is the strict winner
before an ancestor Cycle fallback. For H=20 the scores are 6 and 56.
Clipping, fractional offsets, competing descendants or changed ancestry
require a separate check of the converted samples and candidate search.

STATIC. Cycle is consulted only after the current child search returns
null at `0x0092C9A3..0x0092C9AB`. Its current receiver is that logical
parent. A matched Cycle and the caller's cycle flag permit the opposite
direction traversal at `0x0092CA1F..0x0092CA87`. The selected ListBox's
declaration does not establish that every endpoint reaches it or that
all reverse searches remain admitted. Endpoint wrapping follows the
[wrap and stop rules](../input/sqwt-pointer-route.md#wrap-and-stop) and remains
outside these positive adjacent steps. The requested focus change is separate
from selected-index submission, visibility changes, final anchor pixels
and the later Decide contract.

Reproduce with Ghidra 12.1.4 and the identified executable and carriers.
Compare the cited branches with the file-backed instructions. For the
conditional geometry witness, use the integer samples from the ordinary
rectangle arm and compare both directions before applying focus.

### Pointer open, anchor reveal and the next vertical request

STATIC. AnchorElement A is published at `0x01356F34`. Predicate
`0x0091B7B0..0x0091B7C6` returns AL=1 exactly when A is nonnull and raw
Visibility A+`0x158` equals 2. It does not inspect the keyboard-focus
interface or anchor recipient. The separate recipient R is retained at
`0x01356FCC`, and R+`0x64` denotes its complete source element.
[Directional visibility](../input/sqwt-pointer-route.md#directional-movement-and-anchor-visibility).

STATIC. The ordinary Desktop mouse path requests Visibility 0 on its
retained AnchorElement at `0x0091A9F7`, before routed press and release.
Desktop construction retains the published A at D+`0x458` at
`0x00919FDA`. The hide and later predicate address the same object only
while those current identities agree. Setter `0x0093C2A0` targets
A+`0x158` through Visibility descriptor `0x013596BC`. After any query
refresh, its zero-second-argument arm requires holder byte A+`0x159`
mask `0x02` clear. An unequal admitted value stores at `0x009BCBB8`.
Equal values skip the changed callback. This qualifies the hide request.

MEASURED. The authenticated Log form and `COMBasisLabel2.tpl` above
contain no SqwtShowAnchor attribute, DropDownOpened trigger or
NotMovedFocus command declaration. The selected two toggles omit Command
and ClickMode. Their checked-state bindings can take the
[qualified pointer-open path](#arrow-release-and-checked-state-binding).
The selected row Button style supplies its Frame parts. These declarations
establish no additional local anchor reveal.

STATIC. The admitted Popup opening callback requests input focus at
`0x0096815B`. Under the
[qualified descendant join](#qualified-log-font-popup-descendant-and-input-parent-join),
that request can resolve to the first eligible Button. A successful
focus commit stores its input at `0x01357020` at `0x0091E75C`, then calls
`0x0091B890`. That helper publishes R at `0x0091B949`. It reads A's raw
Visibility to gate LostAnchor and GotAnchor, and leaves that value
unchanged. The generic commit events and their callbacks remain live
between this publication and a later key. The focus request alone does
not establish that A is visible.

STATIC. For modes 2 and 4, `0x0092E672` tests the predicate before the
geometric search. A false result requests separate cursor hide, calls
`0x0091B530(1)` at `0x0092E684` and returns null at `0x0092E68C`.
The reveal helper requests Visibility 2 on the current nonnull A through
the same guarded setter. The input move helper receives no candidate
and skips its focus call at `0x0091CD7F`. The FrameworkElement arm has
already marked the MoveFocus event handled and can separately request
NotMovedFocus on this failure. If that command reaches container handler
`0x004D9E70`, direction 4 skips its direction-`0x0A` focus call and only
marks the command handled. Other observers remain conditions.

STATIC. A successful changed show can deliver AnchorVisibleChanged at
`0x0091BACB`, followed by GotAnchor at `0x0091BBB3`. The latter uses the
recipient reloaded after the earlier callback. Descriptor, route, current
recipient and property guards still apply. The ordinary binding walker
can also request reveal after Execute returns exactly 1, only when binding
flags mask `0x02` is set (`0x0092121F..0x00921246`). This follows command
execution. It does not move the earlier visibility test ahead of the
movement helper. A handled result can also follow the reveal-only branch.
The standard Down binding supplies this option.
[Vertical bindings](sqwt-listbox-constructed-parts.md#layout0-vertical-keyboard-focus).

INFERRED for a current pointer-open Log popup, with the first Button as
the committed focus and anchor recipient, an admitted retained mouse hide,
and no intervening visibility, focus, owner or command mutation. The first
ordinary Down requests reveal of A and supplies no directional movement
candidate. If the reveal is admitted and callbacks retain the same recipient,
it can leave the first Button focused and anchored with A+`0x158=2`.
A subsequent admitted Down can take the already qualified first-to-middle
step. The qualified H=20 witness gives the middle and last candidates
scores 6 and 56 only after this visible gate admits the search. If the
gate is already true before the first Down, that first request can take
the step instead. The same reveal-versus-search distinction applies
to an Up request on the middle Button.
[Qualified first/middle steps](#one-qualified-vertical-font-button-step).

The visible predicate, current recipient and requested events are separate
outputs. They do not establish an anchor graphic, arrow geometry or final
pixels. Current property/query state, selected input route, earlier handlers,
part and binding attachment, scope history and reentrant callbacks remain
conditions. The open-to-key rule is inferred from those static conditions.
Endpoint wrap and generic anchor rendering remain open.

#### Current middle Button, Decide and repeat eligibility

STATIC. The ordinary KeyBinding reader clears Key and KeyTo at reader
`+0x174/+0x176` at `0x0094A7C7/0x0094A7CF`. A plain default Up or Down
supplies Key and leaves KeyTo zero. Construction copies KeyTo to gesture
`+0x1A` at `0x0068C59B`. The matcher tests that word at `0x0068C61A..0x0068C62C`.
Zero skips the key-range parameter replacement at `0x0068C63C..0x0068C66D`,
retaining the configured direction. It still records repeat in argument
`+0x74` at `0x0068C688`. CanExecute and preview dispatch can run handlers
before movement. Those handlers remain gates. The inspected default binding
code supplies neither an earlier reveal nor a range substitution.

STATIC. A successful first-to-middle focus commit republishes R through
`0x0091B890` without directly changing A+`0x158`. With the same current A
still shown and no callback writer, that commit preserves the visibility
gate for a subsequent qualifying middle-Up. The published H=20 witness then
selects the first Button with score 6. A pointer event between those keys
can separately request hide and make that Up reveal-only instead. Neither
a focus commit nor a second key is itself a new hidden-anchor default.

STATIC. Selector Operate uses its current event source at `0x0096ED91`
and the lookup result from `0x00960DE0`. At `0x0096EDDF`, it copies that
result into the fresh SelectIndex payload. With null ItemsSource, dispatch
`0x00960FC7..0x00960FE1` reaches the current generator. Function
`0x009C3A30` scans its current panel children, returns the matching child's
index at `0x009C3AA0`, and returns -1 on failure. The
[current-row Decide chain](#qualified-font-row-decide-and-separate-vertical-focus)
still supplies the shared-panel, source, event and property guards.

INFERRED. Under those same guards and current declared order, a middle
Button descendant resolves to index 1 in both receivers. For Win1 this is
`ComboBoxItem_FontSize1_2`, and for Win2 it is `ComboBoxItem_FontSize1_5`,
both with Content `@1393`. A qualified Enter/Operate can therefore request
owner index 1, closure and the ComboBox Selection for that middle row. The
native consumer has no caller-specific first-row branch. Each Configuration
or chat-menu opener must still establish its own admitted instance and route.

INFERRED under the same current graph, shared-panel, source, route and
property guards, a third Button descendant resolves to index 2 through
`0x009C3AA0` in both receivers. Its row is `ComboBoxItem_FontSize1_3`
for Win1 or `ComboBoxItem_FontSize1_6` for Win2, both with Content `@1394`.
With the anchor already shown and the qualified third Button still focused,
an admitted fresh Enter/Operate can take the same nested ListBox close and
outer ComboBox Selection path for index 2, including an equal index.
The script maps index 2 to size 18. Current input delivery and callbacks
remain gates. Endpoint wrapping, post-close focus and rendered pixels remain
open. [Font selector propagation](https://github.com/XIVLegacy/xivl-client-scripts/blob/c70f7cd44d11b700ccc3c0ee080bf9341bc0f45c/docs/log-setting-widget-contract.md#font-selector-propagation).

MEASURED in the [default binding rows](../script/main-menu-command-route.md#key-bindings):
Up/Down rows 1013/1031 have repeat column 6 equal to 1. Enter Operate and
MoveFocus rows 11/12 have it equal to 0. All four have show-anchor column
11 equal to 1. Native matcher `0x0068C60E..0x0068C618` rejects a repeat
event when the gesture repeat byte is zero. Thus these arrows admit repeats,
and these Enter bindings require a fresh press. Repeat cadence,
exactly-once script effects and endpoint behavior remain open.

Reproduce against the identified executable and authenticated carriers above.
Compare file-backed instructions for `0x0091B530`, `0x0091B7B0`,
`0x0091B890`, `0x0092E650..0x0092E68C`, `0x0092121F..0x00921246`,
`0x0068C60E..0x0068C688` and `0x009C3A30..0x009C3AC0`. Check the input
cells `0x01073BE8/0x01073BEC` and generator cells `0x01070A2C/0x01071E14`.
Keep the raw-visibility branch, focus publication and actual candidate focus
call separate when replaying an open-to-key sequence.

### Caption ToggleButton release and label press

MEASURED. In the authenticated Log template above,
`PART_DropDownButton_Text` selects `SqwtStyle=NULL` and directly owns
`PART_Label`. The label also selects `SqwtStyle=NULL`, declares
`IsTabStop=False` and supplies no `IsHitTestVisible` override.

STATIC. The same ToggleButton interface slots 43 and 44 used by the
[arrow release](#arrow-release-and-checked-state-binding) select
`0x0097EFF0` and `0x0097F080` for the caption owner. Preview press
requires the current handled byte clear and local hit bit set. Its
eligible IsPressed update is at `0x0097F03F..0x0097F05A`. The default
ClickMode 2 does not call Click on that press. On an admitted preview
release, `0x0097F0A7..0x0097F11E` uses the prior pressed snapshot to
request Click. Toggle Click changes IsChecked before any optional
Command, and the attached TwoWay binding can transfer that value to the
owner's IsDropDownOpen. Current property guards and binding attachment
remain required. These methods do not require the routed original source
to be the ToggleButton for the IsPressed update or release Click.

STATIC. The label's separate LeftClick binding uses ordinary MouseDown
id 8, after PreviewMouseDown and before the release producer. TextBlock
interface cell `0x0106E7D8` selects `0x00936F70`, which calls the input
binding consumer `0x0091F4B0` at `0x00936FA5`. Its local collection is
processed at `0x0091F50E..0x0091F515`. The loop `0x009212A0` checks
handled state, target eligibility, gesture and CanExecute before Execute
at `0x009213C3`. For the declared binding the explicit target is the
resolved templated parent. Successful execution and an unchanged collection
version reach the gesture callback at `0x009213FD`, which sets the down
event's handled byte through `0x005584F0`. This does not cancel an earlier
preview press or establish the later release target.

STATIC. TextBlock construction requests local IsHitTestVisible false at
`0x0095595C..0x00955964`. Its primary hit cell `0x0106E87C` selects
`0x0092B640`. The [constructor and ordinary hit gates](sqwt-listbox-constructed-parts.md#emote-list-row-press-and-the-next-vertical-key)
separate that local value from descendant hits and query overrides.
INFERRED. With the requested false value retained, no query override and
no interactive descendant, the label supplies no ordinary self hit. A hit
on its containing ToggleButton does not bubble downward into the label.
The MouseBinding declaration alone therefore does not establish a physical
caption press command. The containing ToggleButton's qualified preview
release provides the distinct checked-state route above.

Ghidra CLI disassembly and section-mapped PE instruction and table reads
corroborate these branches. Reproduce with the pinned executable, the
selected Log template and the cited constructor, input collection, matcher
and ButtonBase intervals. Current hit receiver, handler mutations, target
resolution, device state, property guards, release delivery and final popup
state remain UNKNOWN. No original runtime or unconditional physical opener
is established.

## Drop-down button style

STATIC. The part setup at `0x009683C0` pairs string `PART_DropDownButton`
at `0x010708B8` with the string at `0x010708E8`. The pair passes to
`0x00930BA0` at `0x00968515`. The two paths in the second string name
`ComboBox:DownButton:UncheckedButton:Frame` and
`DownButton:CheckedButton:Frame`. This records the part names and their
join. In `common/default.style`, `COM_basis` selects `TOG_basis_comboDown`
for `DownButton` at line 5801. That style selects `BTN_basis_comboDown`
for both `CheckedButton` and `UncheckedButton` at lines 3437 and 3438.
The Frame at lines 1337-1346 lists Normal, Hover and Active skins. The
frame chosen during a live open or close remains unobserved.

## Reproduction

Use the 1.23b program in an analyzed Ghidra project.

```sh
ghidra find string "ComboBox.CloseDropDown"
ghidra x-ref to 0x010707AC
ghidra x-ref to 0x0135B0B0
ghidra disasm 0x00968AA0 -n 150
ghidra disasm 0x009680D0 -n 100
ghidra disasm 0x0096ED40 -n 120
ghidra disasm 0x0096EE20 -n 22
ghidra disasm 0x0096EC26 -n 46
ghidra disasm 0x0096F473 -n 20
ghidra disasm 0x00926ED3 -n 20
ghidra disasm 0x0096F39E -n 20
ghidra disasm 0x0091D4D0 -n 8
ghidra disasm 0x0091D558 -n 36
ghidra disasm 0x00F22D30 -n 9
ghidra memory read 0x01070B34 4
ghidra memory read 0x01070B4C 4
ghidra memory read 0x0107219C 4
ghidra memory read 0x010721B4 4
ghidra disasm 0x0096ED00 -n 25
ghidra disasm 0x00968A20 -n 45
ghidra disasm 0x009B2D25 -n 10
ghidra disasm 0x00954C82 -n 9
ghidra disasm 0x00953B10 -n 12
ghidra disasm 0x009684CC -n 30
ghidra disasm 0x0096853B -n 26
ghidra disasm 0x009685C2 -n 90
ghidra disasm 0x009693B3 -n 42
ghidra disasm 0x009A5650 -n 18
ghidra disasm 0x009A5230 -n 90
ghidra disasm 0x009A5C41 -n 17
ghidra disasm 0x0092EDF0 -n 17
ghidra disasm 0x0092FEFC -n 80
ghidra disasm 0x0094875A -n 72
ghidra disasm 0x00947666 -n 20
ghidra disasm 0x0094D9B6 -n 27
ghidra memory read 0x0106F238 8
ghidra memory read 0x0106F1C0 4
ghidra memory read 0x0106F3D0 20
ghidra disasm 0x0097ECE0 -n 29
ghidra disasm 0x0095D2B0 -n 9
ghidra disasm 0x0095D470 -n 45
ghidra disasm 0x0095D315 -n 10
ghidra memory read 0x0106F2CC 4
ghidra disasm 0x00934BA4 -n 5
ghidra disasm 0x0092DF20 -n 12
ghidra disasm 0x0093BDBB -n 8
ghidra disasm 0x00912B60 -n 7
ghidra disasm 0x0091275E -n 11
ghidra memory read 0x00998ABC 16
ghidra memory read 0x01079CE8 8
ghidra disasm 0x00998A40 -n 46
ghidra disasm 0x00998B40 -n 18
ghidra disasm 0x00968DC8 -n 17
ghidra disasm 0x0099C7CF -n 25
ghidra disasm 0x00F24380 -n 9
```

Verify the template and style identities above and decode their SQEX bodies
with `xivl-tools:tools/blowfish.py`, using each file basename as the key.
Read the template trigger and action at lines 34 and 35 and the two
ToggleButtons at lines 42 and 43. Resolve the arrow style by the named
`DownButton`, `CheckedButton` and `UncheckedButton` entries.

Check the Popup's local binding at template line 52 and inspect the
visibility and focus sequence in the same analyzed program.

```sh
ghidra disasm 0x009A5DA6 -n 6
ghidra memory read 0x01070BC4 4
ghidra disasm 0x0096044A -n 6
ghidra disasm 0x009A57FA -n 15
ghidra disasm 0x009A4EA0 -n 32
ghidra memory read 0x0107BD9C 4
ghidra memory read 0x01072124 4
ghidra disasm 0x00968B1B -n 19
ghidra memory read 0x012E2DE0 8
ghidra disasm 0x0091AD4C -n 12
ghidra memory read 0x0107BDFC 4
ghidra disasm 0x0091F440 -n 49
ghidra disasm 0x00921198 -n 48
```

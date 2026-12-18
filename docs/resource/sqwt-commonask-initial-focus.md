# Standard MainMenu Warp CommonAsk initial focus

INFERRED. For a fresh, admitted standard CommonAsk opened by MainMenu Warp,
the first mode-0x0F descendant candidate is
`Item_Answers1` / `TemplateButton_Answer` when the selected form and
constructed parts are attached normally, all three direct row adds and their
row focusability writes succeed, and the relevant visibility, enabled and
focus state is retained. The candidate search precedes native Shown and
the later named-answer focus request. A successful transfer still needs
the focus commit gates.

## Inputs

The native input is retail `ffxivgame.exe` build `2012.09.19.0001`,
`15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are PE VAs, image base `0x00400000`. LLVM objdump 21.0.0 and
section-mapped PE reads corroborate the focused Ghidra trace. No client ran.

The [modal show record](https://github.com/XIVLegacy/xivl-decomp/blob/bb324f87b89c1e75c0aee12b1f424411a5dc3ede/docs/resource/sqwt-window-trigger-order.md#mainmenu-commonask-modal-show)
owns the four installed carrier pins, the focus and Shown ordering, and the
later named request. The selected standard form imports `common/WINBasis.tpl`
and `widget/CommonAskWidget.tpl` at lines 5-6 and chooses
`ControlTemplate_Window_WINBasis` at lines 10-12. At
`common/WINBasis.tpl` lines 2-5 its sole visual root `Grid_Content` has one
child, an unnamed ContentPresenter. The form supplies `Grid_Current` as
the Window's Content at lines 13-38. The title Close Button belongs to the unselected `WINBasisWithTitle.tpl`,
where line 11 gives it `Focusable=False`.

The installed Lua carrier inputs below all decode at the published digests
and parse through EOF. Carrier paths are relative to `client/script/n1635q`.
PCs below are zero-based.

| Carrier | Raw bytes and SHA-256 | Decoded bytes and SHA-256 |
| --- | --- | --- |
| `x91wx5wpn1635q.le.lpb` | 19491, `c0e1782a3ca183fcaa520a16320946f62d3fc861c74978cde19ea20fcd064b0a` | 19478, `185d856d406d46ba7416444ddc2212b68036f7d56d0ee62148be2567630c90b2` |
| `7vxxvw9rzn1635q.le.lpb` | 1559, `cad77ceafd51dfc6b59da750b7beb01d2d25f3641ba2e52ded2d198964c56b9c` | 1546, `1a023c9f9d0b995d1640fd6e7c211b823d6eae0dd1970a615adc18e79d1c041b` |
| `n1635q89r57y9rr_7vxxvw.le.lpb` | 32996, `c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c` | 32983, `7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f` |

## Explicit answer construction before the show request

STATIC. [MainMenu Warp](https://github.com/XIVLegacy/xivl-client-scripts/blob/11a4fa76b5fc0467e89c0bf767d6a748a2f13cb3/docs/ask-widget-answer-focus.md#commonask-opening-from-the-main-menu)
uses `root/proto16` PC 69 for command 24304 with default answer 1.
[Confirmed Warp caller](https://github.com/XIVLegacy/xivl-client-scripts/blob/11a4fa76b5fc0467e89c0bf767d6a748a2f13cb3/docs/confirm-prompt-client-contracts.md#pending-work-and-prompt-presentation)
records its `work.castingSystemCommand` write at PC 52 before opening.
The [answer request](https://github.com/XIVLegacy/xivl-client-scripts/blob/11a4fa76b5fc0467e89c0bf767d6a748a2f13cb3/docs/common-ask-answer-list.md#selected-helper-contract)
adopts the caller's three Warp operands 1131, 1132 and 1136. The CommonAsk
initializer at `root/proto0` PC 28 passes the complete tail. The selected
shared `root/proto168` PC 10 calls the list helper before its answer text
writes. Common `root/proto167`, code offset `0x783B`, uses an ascending
unit loop at PCs 3 and 13 and calls `addItem` at PC 12. For each row, common
`root/proto166`, code offset `0x778F`, requests the explicit
`_addItem(nil, ListBox_Answers, ControlTemplate_ListBoxItem, itemName)` at
PC 5 and `_setProperty(itemName, itemName, Focusable, false)` at PC 11.
The current [declared Utf8String reader](https://github.com/XIVLegacy/xivl-client-structs/blob/6b435b3d5a8c802760e390dff3ba03ccca0cdc07/docs/widget-native-call-contract.md#declared-utf8string-and-present-nil)
appends a tag-6 cell for a present Nil. That admits the selected leading
argument to the [native add callback](https://github.com/XIVLegacy/xivl-client-structs/blob/6b435b3d5a8c802760e390dff3ba03ccca0cdc07/docs/fade-actor-group-native-contract.md#widget-item)
under ordinary frame preparation.

STATIC. The [dynamic item construction](https://github.com/XIVLegacy/xivl-client-structs/blob/6b435b3d5a8c802760e390dff3ba03ccca0cdc07/docs/widget-item-consumer-contract.md#selected-content-composition)
describes the same explicit template-key route for a resource with matching
selected direct declarations. The stock CommonAsk template has the keyed
ListBoxItem declaration at lines 2-5, with a childless `IsTabStop=False`
Setter and the single `TemplateButton_Answer` Button. On admitted native
construction the template parse saves the Button and the later named-root
parse supplies a ListBoxItem. The add-child call at `0x00538FA4` puts that
Button into the row's Content. The first parse's terminal markup receiver
comes from the existing context at `0x00538BD8` and `0x00538C3D..0x00538C4E`
through `0x00949359`. The unnamed Setter reads that terminal receiver at
`0x0094F257` before its property write. The named row comes from the
second parse. The row-local exclusion comes from the separate named Focusable write.

STATIC. The row's own ContentControl constructor creates a default
ContentPresenter at `0x009362DA` and assigns its template at `0x00936306`.
Content change `0x00935AEF -> 0x009349B0` finds the presenter by the
default ContentSource. The presenter attaches the Button visually and
logically at `0x0099D108` and `0x0099D110`. The [attachment contract](https://github.com/XIVLegacy/xivl-decomp/blob/bb324f87b89c1e75c0aee12b1f424411a5dc3ede/docs/input/sqwt-press-focus-script-query.md#attach-rules-by-child-kind)
gives the same Content-to-presenter join for the Window. Its template root is
attached through `0x00936DF0`, and the form's Grid children attach through
the Panel collection.

STATIC. After row construction, `0x0053AB4E -> 0x00539010` resolves
`ListBox_Answers` and the new row and calls `0x009606C0` at
`0x005390C8` on the ItemsControl arm. The constructed ListBox supplies its
embedded panel as ItemsPanel at `0x0096DCBB` and sets its generator at
`0x0096DCCD`. The generator notification arm at `0x009632AE..0x009632D6`
supplies that ItemsPanel through cell `0x01071E28 -> 0x009C3BD0`.
With a retained generator and host, null ItemsSource, and unparented row, the
add jumps through cell `0x01071E18 -> 0x009C3FE0`. The existing-host arm
adds the row to the panel collection synchronously at `0x009C4028`.
Its callback attaches the row visually and logically at
`0x009955DD` and `0x009955EC`. The direct item append precedes the search. A missing host takes the
`0x009C40D8` queue arm. The documented
[ListBox viewport](https://github.com/XIVLegacy/xivl-decomp/blob/bb324f87b89c1e75c0aee12b1f424411a5dc3ede/docs/resource/sqwt-listbox-constructed-parts.md#constructed-item-viewport)
connects the item panel through its ScrollContentPresenter, Grid and embedded
ListBoxScrollViewer to the ListBox.

STATIC. The later row-specific Boolean false path uses
`0x0073DF10 -> 0x007250F0 -> 0x006E9CF0 -> 0x006E9AC0`. Its nonnil
context enters `0x0075B840 -> 0x005354D0`. Processor cell
`0x00FA0BB4 -> 0x00542680` supplies `False` to `0x00537DE0`.
The name pair selects the named row under its own context. The Anime
value guard compares against `ShowInactive`, so a successfully resolved
row with the Boolean value reaches the source-zero property engine
`0x00912850` at `0x00537F63`. The [Focusable setter](https://github.com/XIVLegacy/xivl-decomp/blob/bb324f87b89c1e75c0aee12b1f424411a5dc3ede/docs/input/sqwt-button-focus-recipient.md#setter-admission)
uses `0x0093D14F` and writes through the input interface. A retained
false value excludes the row itself and still permits descent through
the row.

## Current traversal order and predicates

STATIC. `0x0092D860` resets, advances and reads the current child
enumerator at complete element `+0x254`. FrameworkElement establishes
the default `LogicalChildrenList` at `+0x258`
(`0x0092FA61..0x0092FA73`, table `0x0106AB38`). Reset cell `+0x0C` sets the
index to -1, advance cell `+8` increments it, and current cell `+4`
reads the indexed value from the vector. Logical attachment at
`0x00931478..0x00931482` appends to that vector at parent `+0x260`. A selected
visual template becomes relevant to this walk through those logical
attachments.

STATIC. `0x0092D8A5..0x0092D8AB` reads each child's primary `+0xE8` key.
The ListBoxItem and Button cells `0x0107B09C` and `0x01073D94` select
`0x00936F60`, reading `+0x2F8`. The Control constructor supplies 1
through `0x00938DD1..0x00938DE8`. The registration at `0x00F225D0..0x00F225DA`
names descriptor `0x013590F4` `TabIndex`. The selected standard
resources do not override these keys. The sort call at `0x0092D90F`
uses `0x00932BF0`. It dispatches to `0x00932640` for a 2-to-32-item
span. The signed strict-less comparisons at `0x00932663..0x00932689` preserve
equal-key insertion order on this arm. Three directly appended stock rows
therefore retain name order 1, 2, 3. Mode 7 uses the reverse branch at
`0x0092E075`. Mode 0x0F keeps this order while the focus-within rotation
condition at `0x0092E0B1` is clear.

STATIC. After the Visibility request at `0x00925B17`, mode 0x0F can
descend at `0x0092E635` before Shown at `0x00925B85`. Invisible
children prune their subtree at `0x0092E207..0x0092E20B`. The checked
`0x00939AA0` slot tests local Visibility 2 at `+0x158` and walks the
logical-parent slot `+0x60` until the registered desktop. A null link or
an ancestor that fails the visibility check ends that path. This gate reads Visibility and ancestry. Visible
children pass directly when Focusable, IsTabStop and effective enabled
each return 1 at `0x0092E214..0x0092E235`. Otherwise the search recurses at
`0x0092E23A`. The checked Button's enabled check
`0x00939E30` reads its input enabled bit, local IsEnabled, and each
ancestor's IsEnabled along `+0x60`. The local constructed defaults
request Visibility 2 at `0x0093C8A3..0x0093C8AE` and IsEnabled true at
`0x0093C7E2..0x0093C7F9`.

STATIC and MEASURED. The Window is constructed with IsTabStop false.
Grids and VirtualizingStackPanel exclude themselves through the Panel
Focusable false request at `0x00995CEA`. The content presenters,
TextBlock and Borders similarly exclude themselves through
`0x0099D7BE`, `0x00955971` and `0x009C9C32`. The two form Borders
have no authored content child. The form's ListBox is locally
`Focusable=False` at line 22, and its embedded viewer derives its false
value from `0x0097363C`. Attached scroll branches fail the same admission predicates. ScrollBar
clears its input Focusable at
`0x0098A342`, the two RepeatButtons request false at
`0x0098A690` and `0x0098A742` with corresponding orientation refresh
in `0x00989280`, Track starts with the FrameworkElement input default,
and Thumb requests false at `0x009CA75C`. The page buttons' own
Focusable states do not admit their branch while `Grid_Button` retains
the line 23 `Visibility=Collapsed` declaration.

The ordinary answer Button retains its Control defaults
Focusable true and IsTabStop true (`0x00939063` and `0x00938F51..0x00938F53`).
Those defaults and the selected Button Visibility, IsEnabled and TabIndex
are retained by the markup. The checked default and ListBox styles leave
the build-time eligibility of the earlier controls as described above. Under the
fresh-tree attachment and gate conditions, the search reaches the first
row and recurses through its presenter to that Button.

## Limits and reproduction

This composition requires the admitted CommonAsk creation frame,
selected installed resources, built-in registrations, successful
row attachment and property dispatch, and retained focus state.
The actual manager winner, preexisting focus-scope history, intervening
property changes, callbacks, focus commit and anchor remain UNKNOWN.
A failed first row condition permits another candidate. Exhausting the
descendants still leaves the native ancestor/window fallback at
`0x0092E6C7..0x0092E714`. CommonAsk's later named request is independent.

Reproduce the installed resource observations with basename-keyed
`xivl 0.1.0 extract-resource --as sqwt`, match the published and
reproduced carrier digests, and check the exact selected key and focus
properties. The alternate title template is a negative control. Decode the
three LPBs using `xivl-client-scripts:tools/retail_script.py:decode_lpb`
and consume each complete payload with
`xivl-client-scripts:tools/build_quest_contracts.py:ChunkReader`.
Check the stated PCs, the explicit leading Nil, the three-item loop bounds,
the Boolean value and the later named request. Confirm the table cells
and focused instructions above from the authenticated PE.

A bounded model of the checked sort and eligibility rules yields Answer 1
for the admitted tree. Controls yield Answer 2 after making row 1 invisible,
disabling its Answer Button, raising row 1's TabIndex or reversing the first
two equal-key insertions. A Focusable and tab-stop row 1 wins before its
Button, and an empty row collection yields no descendant at that location.
These checks validate the conditional interpretation without supplying
a live tree or focus event.

## Target Settings Restore Defaults

### Nested widget ownership and default answer

STATIC. `ConfigWidget` opens as category 3 through the connector
`openMainMenuRootWidget`, `root/proto538` PCs 9-15. The same connector's
`openChildWidget`, `root/proto536` PCs 0-9, reads the immediate parent's
widget index and carries its parent and explicit initializer operands to
`openWidget`. The two nested calls are:

| Receiver | Original call | Child request |
| --- | --- | --- |
| `ConfigWidget` | `root/proto2` PC 68, from `Button_LockOn` | `ConfigTargetWidget` with this parent and shown flag true |
| `ConfigTargetWidget` | `root/proto3` PC 67, from `Button_Reset` | `CommonAskWidget` with this parent, shown flag true and initializer tail `nil, 1347, 2, 1348, 1349` |

The pinned [Configuration call frames](https://github.com/XIVLegacy/xivl-client-scripts/blob/6647c2dcc07655ae3aeb0e7064c6105e19757e7d/docs/config-target-widget-contract.md)
identify both calls. The [creation callback](https://github.com/XIVLegacy/xivl-client-scripts/blob/6647c2dcc07655ae3aeb0e7064c6105e19757e7d/docs/desktop-widget-root-slots.md#creation-callback)
preserves the existing `DesktopWidget.work.rootWidget[3]` at connector
`root/proto532` PCs 20-27 and requests child `show()` at PCs 59-60 if
creation and visibility gates admit it. This leaves `ConfigWidget` in
the Desktop slot when both children are admitted. The
[native widget parent](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/talk-native-contract.md#parent-and-child-widgets)
uses `0x00707420 -> 0x0075BA50 -> 0x00533ED0`, reading the immediate
parent at widget `+0xD8`. `_getChildWidget` and `_countChildWidgets`
enumerate the parent's retained child vector, `+0xE0..+0xE4`.
The two joins are `CommonAskWidget -> ConfigTargetWidget -> ConfigWidget`.
These are widget ownership links. The SQWT input ancestry separately
joins the answer Button, ListBox and the CommonAsk Window.

The CommonAsk `root/proto0` initializer registers
`ControlTemplate_ListBoxItem`, `TemplateButton_Answer`,
`UILuaCommands.Operate`, condition 5 at PC 18. With the transmitted
two-entry tail, the same [row construction](#explicit-answer-construction-before-the-show-request)
requests `Item_Answers1` and `Item_Answers2` in that order at PC 28
and stores the supplied nonnil default 2 at PC 32. The [shared show](https://github.com/XIVLegacy/xivl-client-scripts/blob/6647c2dcc07655ae3aeb0e7064c6105e19757e7d/docs/item-list-open-focus.md#shared-show)
(`root/proto40`) requests `Anime=Show` at PCs 34-37 before calling
`processAfterShow` at PCs 38-40. The [ordinary modal show](sqwt-window-trigger-order.md#mainmenu-commonask-modal-show)
can select a descendant before native Shown. A later, independent
CommonAsk `root/proto2` PC 9 requests
`_setKeyboardFocusedControl("Item_Answers2", "TemplateButton_Answer")`.

For that nonempty context the focus native resolves the named item id
from the form engine's `+0xEC` map through `0x005353E0`, then resolves
the named part through `0x00537950`. With the instantiated second-row
Button admitted, `0x0053872A` calls input slot `+0x38`, table cell
`0x01073BBC -> 0x0091E3E0`. Actual publication is the focus pointer
store to `0x01357020` at `0x0091E75C` and the anchor recipient store
to `0x01356FCC` at `0x0091B949`. Focus preview, enabled and visible
ancestry, and the current modal winner still qualify those stores.
A style state or a requested default value does not establish either
store. Policy for a later reentrant focus change remains outside this
selected path.

MEASURED. The installed English default-provider block of `xtx/_text_ui`
holds 1347 as `Restore default settings?`, 1348 as `Yes.`, and 1349 as
`No.`. Follow the pinned [English block and frame recipe](https://github.com/XIVLegacy/xivl-client-data/blob/0954bdf30d5216855e5db35bd3b620934e6547dc/docs/parley-cancel-text-labels.md#original-and-canonical-english-sources).
The three enabled row spans in data `0x0B4502B5` are `[5725,5754)`,
`[5754,5762)` and `[5762,5769)`. Each is one scrambled string frame.
The observed cells identify the English labels when that provider is
selected. Runtime lookup, property application and pixels remain separate.

### Decide from the published second answer

MEASURED. Standard `CommonAskWidget.form` at line 22 applies
`Style_ListBox` to `ListBox_Answers`. The same pinned
`CommonAskWidget.tpl` at lines 6-12 contains a CommandTrigger for
`RaptureCommands.LogControlPressKey`. Its only action is
`ExecuteCommandAction` for `UILuaCommands.Operate`. The trigger omits
a parameter filter. Its action omits a target and argument. This style
and the answer Button's `UILuaCommands.Operate` declaration at template
line 4 use distinct source-specific routes.

STATIC. Profile 0's default [unmodified Enter](../script/main-menu-command-route.md#decide-and-chat-input)
has row 10 `RaptureCommands.LogControlPressKey` (`0x0133A4D8`) before
row 11 `ApplicationCommands.Operate` (`0x01357C88`). If the null-target
command route `0x0091F590 -> 0x0091EE90` selects the CommonAsk focus
pair, the second answer provides event source at `0x0091F0F0..0x0091F115`.
The route at `0x0091F199` can reach its ListBox ancestor. ListBox
dispatch `0x0096EA60 -> 0x00938BA0 -> 0x0092D060` reaches the retained
style collection at `0x0092D0BE..0x0092D142`. The CommandTrigger tests
Executed id `0x2A`, command identity and any retained parameter filter at
`0x009B11F0..0x009B1226`. The selected action call at `0x009B2B7E`
uses the source Button's input interface from `0x009B2B47..0x009B2B68`
and sends the parameterless `UILuaCommands.Operate` (`0x0133B798`).

On ordinary return the action sets event `+0x16` at `0x009B2B80`.
The trigger walker records it at `0x009B1998..0x009B19A7` and sets the
outer command handled at `0x009B19D2`. The action marks completion
without reading its nested command's result. Thus the outer command
can be handled without a Lua answer. RoutedCommand returns the outer
handled byte at `0x00928173..0x0092818C`. The ordinary key binding
walker propagates a successful result through matcher slot 9 at
`0x0092126D -> 0x005584F0` with unchanged collection serial. A later
ordinary binding without HandledEventsToo then skips at
`0x0092119F..0x009211AD`. Under those conditions row 10 supplies the
answer's command before row 11. If the first binding leaves the key
unhandled and row 11 is admitted, Button Executed tests the latter at
`0x0097EDE3..0x0097EDF7`, raises Click at `0x0097EE90` and the default
Click handler sends the Button's retained command at `0x0097ED73`.

The [form subscription](sqwt-command-parameter-consumer.md#subscription-gate)
is installed for the materialized part through `0x0053AB0B -> 0x0053A970`.
This call resolves the new item name's numeric index and its part,
registers the form handler at `0x0053A9D3` and inserts the instance
condition at `0x0053A9E6`. At delivery the handler derives the sender's
item context from its `+0x298` container at `0x00535790..0x0053579D`
and recovers that item's name through the reverse index lookup
`0x00535450`. The two names for this qualified sender are
`Item_Answers2` and `TemplateButton_Answer`. The matched condition
delivers an unparameterized event through `0x005366A0` subject to the
form and [shared command debounce](sqwt-command-parameter-consumer.md#generic-command-debounce)
gates, including the same-stamp refusal of a second Operate.

STATIC. CommonAsk `root/proto1` compares the command and the Button name
at PCs 1 and 3. It takes the first callback argument at PC 8, splits
`Item_Answers2` at `Answers` through `parseWidgetString(..., 2, "Answers")`
at PC 11, applies `tonumber` at PC 12 and calls `setAskResult(2)`
at PC 15. `root/proto3` reads the immediate parent and requests its
`processAskResult(2)` at PCs 1 and 4, then asks the Desktop to close
the CommonAsk at PC 8. `ConfigTargetWidget` `root/proto6` only calls
`reset()` for numeric 1 at PCs 0-3. The default No closes this chooser
without restoring settings when these requests complete. The focus
scope, other current command handlers and callback scheduling remain
conditions of the composition.

To reproduce, verify the existing CommonAsk, base-template and Lua
identities above and the two Configuration carriers in the linked call
contract. Decode the forms by basename and check exact XML selection
and order. Decode the connector and script LPBs through EOF. Check the
named method binding, call PCs, explicit nil, row count, numeric result
and callback receiver. Verify the addresses and named dispatch cells
with Ghidra 12.1.4 and file-backed LLVM objdump 21.0.0 on the pinned PE.

### Vertical focus and anchored art

STATIC. [Layout0 Up](sqwt-listbox-constructed-parts.md#layout0-vertical-keyboard-focus)
row 1013 requests MoveFocus 2 and carries SqwtShowAnchor. The standard
direct answer list declares no ItemsSource, so a retained null value
excludes the indexed ListBox preview scan at `0x00964241..0x00964249`.
The Button cells `0x01073BE8` and `0x01073BEC` select `0x0091CD60`
and `0x0092E650`. With the Desktop anchor hidden, this path requests
ordinary cursor hide at `0x0092E67D` and anchor Visibility 2 at
`0x0092E684`. It reaches the null candidate at `0x0092E68C` without a
keyboard recipient transfer. The enclosing FrameworkElement can emit
NotMovedFocus at `0x0092D35C`. The selected form, template and CommonAsk
LPB carry no NotMovedFocus handler. Earlier bindings and current routed
handlers still qualify delivery.

STATIC. The changed visibility callback can send GotAnchor to the
retained Button at `0x0091BACB..0x0091BBB3`. Button GotAnchor cell
`0x01073C60 -> 0x0092C010` refreshes IsAnchorWithin through
`0x0093D510` and dispatches the status request to primary cell
`0x01073D4C -> 0x00930C20`. The [skin priority table](../input/sqwt-pointer-route.md#sqwtskinstatus)
selects status 6 with the anchor bit set if no earlier priority wins
and the automatic update is admitted. Old-recipient LostAnchor cell
`0x01073C64 -> 0x0092C070` separately refreshes through `0x0093D5A0`
and recomputes the status at `0x0092C092`. The old Button can still draw
the same H frame through its hover condition.

MEASURED. Answer Button line 4 of the standard template selects
`BTN_basis_listboxSelect`. The Frame in `common/default.style` lines
1277-1285 maps SkinNormal and SkinFocused to `NULL`, and SkinHover and
SkinAnchored to `BTN_basis_listboxSelect_H`. The named H resource in
`common/default.skin` lines 136-145 has nine Stretch cells. The source
coordinates across columns are 48, 70 and 72 with widths 22, 2 and 22.
The coordinates across rows are 716, 730 and 732 with heights 14, 2 and 14.
It declares HitMargin 5 and SkinBorderThickness `5,0,5,0`. The
[Windows atlas carrier](sqwt-skin-texture-filename.md) is
`common/default.win32.gtex`, 4194336 bytes, SHA-256
`c7f11f369e21b19b79fbe174bb10f78f7312b366383db9774e873238b2d5d88f`.

STATIC and INFERRED. The selected skin dictionary contains no named
`NULL` resource. The style Property parser reads the Skin key
`0x0107B268` at `0x0099EAF5` and stores a zero skin pointer on a
dictionary miss at `0x0099EBE6..0x0099EBE8`. The resolved SkinFocused
record therefore does not set focus-priority bit 3 at
`0x0092A67C..0x0092A69D` under the selected dictionary.
The admitted automatic condition writes `SqwtSkinStatus` at
`0x00930D0C` and invokes the shared `0x0092DAB0` callback through
`0x00930D0E`. Its `0x12` arm at `0x0092DC9E..0x0092DCC7`
passes that value to the DrawingToolContext's condition slot. With an
[admitted ordinary Button peer](sqwt-number-input-button-frames.md#conditional-frame-publication),
the renderer condition path selects slot 6, the H frame. The
[rectangle preparation](sqwt-number-input-button-frames.md#painted-dimensions-and-point-containment)
applies the H skin's HitMargin to the frame's current rectangle.
The scalar parser at `0x009A7D0F..0x009A7D2A` supplies five for
each side, expanding the local box before drawing the named cells.
This endpoint is separate from the Desktop arrow and SelectedIndex.

STATIC and MEASURED. The same GotAnchor handler separately checks the
original source and reads the current Button's Anchor pointer at
`0x0092C037..0x0092C049`. In the
[inherited anchor path](../input/sqwt-press-focus-script-query.md#target-settings-anchor-and-vertical-focus),
the Window's constructor supplies ArrowLeftSide. The checked form, selected
Window template and answer template have no local Anchor override.
If the inherited pointer survives, `0x0091C230 -> 0x0091BFD0` selects it
in Desktop AnchorElement `+0x2A8`. The Button position cell
`0x01073BE4 -> 0x0092B070` supplies the clipped left midpoint plus
visual offsets to `0x0091B6B0`. The nonzero-point arm writes the
AnchorElement coordinates at `0x0091B70F` and `0x0091B719`.
ArrowLeftSide declares CursorPoint `40,22` at style lines 3477-3482.
The skin at lines 2321-2330 loops five 100 ms frames. Their 44 by 44
source cells at lines 6-20 start at `134,260`, `820,731`, `190,748`,
`958,749` and `866,753`. This is the separate Desktop visual.
The inherited pointer can be null, and current attachment, placement,
animation and drawn pixels remain conditions.
The selected declarations provide no GotAnchor, LostAnchor,
AnchorVisibleChanged, AnchoredItem or SelectionChanged action in the
CommonAsk form or template. WINBasis template lines 60-62 contain a
GotKeyboardFocus sound action. Initial evaluation, bubble admission and
any additional inherited or registered actions remain current-route
conditions.

STATIC. Both ListBox notifications can resolve directly added children.
`0x00960FC7..0x00960FE1` takes generator `+0x10` when ItemsSource is
null. The ListBox generator table cell `0x01071E14 -> 0x009C3A30`
checks its current panel and searches its ordered child vector. The
recursive `0x00929800` matches the Button below its ListBoxItem.
With the direct attachments above, Yes and No map to zero-based
indices 0 and 1. ListBox GotAnchor cell `0x010721C8 -> 0x0096FAA0`
uses that index if the event is unhandled. With value change and storage
mask 3 nonzero, it writes AnchoredIndex at `0x0096FB04..0x0096FB16`.
Descriptor `0x0135B620` supplies flags `0x80` at `0x00F24789`,
which the property initializer `0x009BD240` maps to storage mask 2.
An admitted reveal on No can therefore update AnchoredIndex to 1
without changing the focused item, SelectedIndex or the Lua result.

STATIC. GotKeyboardFocus cell `0x010721D4 -> 0x009640B0` separately
resolves the source at `0x009640D6..0x009640EA`. A valid changed index
and clear storage mask 2 permit writing SqwtFocusedIndex at
`0x00964121..0x00964149`. The focus transfer publishes the anchor
recipient before the keyboard notification pass
(`0x0091E75C..0x0091E762`, `0x0091E834` onward).
The index callback at `0x00963309..0x00963316` skips its helper when
that new anchor's direct row matches the written index. Thus a transferred
Yes can update both list indices to 0. Neither notification calls the
[`SelectedIndex` and Selection path](../input/sqwt-pointer-route.md#selection-on-release).

STATIC. With anchor Visibility 2, `0x0092E815` calls `0x0092C920`.
Primary Button and ListBoxItem cells `0x01073D60` and `0x0107B068`
select constant-false `0x0092A0F0`. With the graph retained, the search
can ascend from the answer Button through its presenter and row to the
ItemsPanel. It uses the same original Button through each parent search
at `0x0092C99E` and recursive ascent at `0x0092CAED`. The
[panel arrange path](sqwt-listbox-constructed-parts.md#panel-axis-and-local-stacking-requests)
has a vertical cursor that advances by child desired height with no
fixed gap on its ordinary arm. Template line 4 supplies MinHeight 20,
which is a layout input. The active page grid remains collapsed.

INFERRED sufficient step. Require the current two-row graph with no
earlier eligible candidate, admitted and enabled answer Buttons, and
positive rectangles through the current viewport clips. On the ordinary
rectangle arm, the [vertical scorer](sqwt-combobox-dropdown.md#one-qualified-vertical-font-button-step)
uses a converted left X and vertical reference R after the stored visual
offset sums. The nonnegative q is the converted clipped height shifted
right by 2. Keep coordinates finite and arithmetic in range. Require the
reference pairs to differ and the Yes row and its Button to be on the
accepted side, with `R(No) - q(No) > R(Yes) + q(Yes)` for each.
For example, same-left fully visible row and Button rectangles with
height 20 and tops Y and Y+20 sample No at Y+25 and Yes at Y+15,
giving score 400. Those values form a sufficient fixture. Actual runtime
geometry remains unmeasured. The row is unfocusable, so the scan descends
to Yes at `0x0092C837..0x0092C869`. The No subtree supplies no distinct
recipient. The first admissible candidate at this panel precedes the
Window's Cycle fallback. The returned input receives a focus request
at `0x0091CD7F`, with preview and scope gates still required.

INFERRED. With that focus commit and the answer-list Style retained,
the [preferred Enter route](#decide-from-the-published-second-answer)
uses the current original source, now the Yes Button. The same
CommonAsk callback parses `Item_Answers1` into numeric 1 at
`root/proto1` PCs 11-15. The parent callback then takes its reset arm
at ConfigTarget `root/proto6` PCs 0-3. The post-delivery result,
endpoint wrapping, a competing handler, and actual key timing and
geometry remain outside this witness.

Reproduce the art with the authenticated form and template above.
Decode `common/default.style` (353783 bytes, SHA-256
`632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0`)
and `common/default.skin` (141967 bytes, SHA-256
`6788f2986d9cc8aeab83fcdbcf7a9115d3576ecfabf40529cc861f41f0df5640`)
with their own basenames and confirm byte-exact round trips. Match the
listed roles, conditions and cell rectangles. Check the direct generator,
anchor and focus dispatch cells from section-mapped PE reads, then
verify the bounded calls and branches with Ghidra 12.1.4 and
LLVM objdump 21.0.0. Verify the geometric witness against current
rectangles and clips before using it as a live recipient claim.

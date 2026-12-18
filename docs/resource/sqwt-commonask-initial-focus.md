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

Up uses [Layout0 MoveFocus 2](sqwt-listbox-constructed-parts.md#layout0-vertical-keyboard-focus).
The standard direct answer list declares no ItemsSource and adds both
rows explicitly, so a retained null ItemsSource excludes the indexed
ListBox preview scan at `0x00964241..0x00964249`. An admitted generic
Up with a hidden anchor reveals it and returns no new candidate at
`0x0092E672..0x0092E68C`. The next Up with the anchor visible can use
the geometric candidate path at `0x0092E808..0x0092E824`. The current
row rectangles, clip and effective focus gates still qualify that
search. The named default and Decide do not require this movement.

To reproduce, verify the existing CommonAsk, base-template and Lua
identities above and the two Configuration carriers in the linked call
contract. Decode the forms by basename and check exact XML selection
and order. Decode the connector and script LPBs through EOF. Check the
named method binding, call PCs, explicit nil, row count, numeric result
and callback receiver. Verify the addresses and named dispatch cells
with Ghidra 12.1.4 and file-backed LLVM objdump 21.0.0 on the pinned PE.

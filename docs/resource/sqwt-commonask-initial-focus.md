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

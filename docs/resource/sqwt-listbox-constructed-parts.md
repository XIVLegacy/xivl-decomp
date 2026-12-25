# Sqwt ListBox constructed parts

`ListBox` constructs an embedded `VirtualizingStackPanel` and
`ListBoxScrollViewer`, supplies the panel to `ItemsPanel`, and names the viewer
`PART_ListBox_ScrollViewer`. The panel constructor initializes an axis byte
whose height-axis consumers support a conditional vertical stacking rule.
The embedded viewer gives the item panel a clipped viewport and applies a
changed scroll offset to the panel origin. Effective `TabPanel` placement
and painted gaps remain UNKNOWN.

## Input and method

| Field | Value |
|---|---|
| Binary | `ffxivgame.exe` |
| Client | FINAL FANTASY XIV 1.23b, build `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| PE image base | `0x00400000` |
| Tool | Ghidra through `ghidra-cli 0.2.2` |

All addresses are VA. RVA is VA minus `0x00400000`. Ghidra disassembly,
focused decompilation and referenced data were checked against section-mapped
bytes of the identified PE. LLVM objdump 21.0.0 cross-checks the
vertical arrow edge and ScrollEvent operands. STATIC labels instruction and
data observations. INFERRED labels their interpretation. UNKNOWN labels an
unresolved boundary.
This is static evidence. Runtime outcomes are UNKNOWN.

The [parts study](sqwt-tab-scroll-text-parts.md#classes-and-layout-slots)
owns the inherited layout-slot roles and class chains. The
[class metadata method](class-metadata.md#method) describes the RTTI and
constructor joins used here.

## Constructed members

The `ListBox` constructor is `0x0096D980`. At `0x0096DA46` it forms
receiver `+0x4B0` and calls `0x009B8660` at `0x0096DA4E`. It forms
receiver `+0x7E0` at `0x0096DA6A` and calls `0x0096D140` at
`0x0096DA73`. The constructors install the primary vftables below. STATIC.

| Member offset | Constructor | Primary vftable | Complete-object locator | Type descriptor |
|---|---|---|---|---|
| `+0x4B0` | `0x009B8660` | `0x0107F7B4` | `0x011816B0` | `0x012E3C64` |
| `+0x7E0` | `0x0096D140` | `0x01071F74` | `0x0117CF34` | `0x012E456C` |

The first type descriptor has the name
`.?AVVirtualizingStackPanel@Controls@Sqwt@@`. The second has
`.?AVListBoxScrollViewer@ListBox@Controls@Sqwt@@`. Each vftable's preceding
pointer selects its complete-object locator, whose `+0x0C` pointer selects
the type descriptor. The name starts at descriptor `+8`. STATIC.

The viewer constructor receives the panel pointer as its first stack argument.
Its second argument is the panel's `+0x300` interface address, or zero when
the panel pointer is null. The interface vftable is `0x0107F5F4`, whose
locator `0x011817D0` records object offset `0x300`. The viewer stores the
second argument at viewer `+0x3B8` at `0x0096D1BA`. The outer constructor
passes the viewer back to interface slot `+0x24` at `0x0096DB9E..0x0096DBAE`.
The slot selects `0x009B78F0`, which stores it at interface `+8`. STATIC.

## Content, Name and ItemsPanel joins

At `0x0096D19C`, the viewer constructor supplies its first argument to
setter `0x00934FF0`. At `0x0096D1E5`, it calls `0x00912D50` with the
string `PART_ListBox_ScrollViewer` at `0x01071C0C`. At
`0x0096DCBB`, the outer `ListBox` constructor passes the same embedded
panel to `0x00963540`, which selects outer storage `+0x35C`. STATIC.

The setters select these descriptors. Each initializer passes the named string
to `0x009108E0`, which stores the string pointer in the descriptor. The joins
establish `Content`, `Name` and `ItemsPanel` identities independently of
decompiler-assigned names. STATIC.

| Property | Setter | Descriptor | Initializer | Name string |
|---|---|---|---|---|
| Content | `0x00934FF0` | `0x01358F94` | `0x00F221E0` | `0x0106B16C` |
| Name | `0x00912D50` | `0x01356BC8` | `0x00F20620` | `0x01068310` |
| ItemsPanel | `0x00963540` | `0x0135ABEC` | `0x00F23D50` | `0x0106F7D8` |

## Constructed item viewport

The outer constructor inserts its embedded viewer as a visual and logical
child at `0x0096DB8E..0x0096DB99` through `0x00940B30` and `0x009313C0`.
This is separate from the outer ListBox Template property. STATIC.

The viewer inherits the ScrollViewer constructor at `0x0096D16A`. The
base constructs a Grid at viewer `+0x3C0`, a ScrollContentPresenter at
`+0x760` and a template at `+0xA5C` with that Grid as its root
(`0x009733BE..0x00973419`). Viewer table cell `0x01071FA0` selects
`0x0096D600 -> 0x00971EF0`, which adds the presenter to the Grid
at `0x00971FD1..0x0097200C` and assigns the template through
`0x00938170` at `0x00972054`. STATIC.

The [template application path](sqwt-progress-template-style.md#conditional-style-inheritance)
attaches the Grid and calls virtual `+0x10C`. Viewer cell
`0x01072080` selects `0x00934A50`. With unparented content, it reads
the viewer Content at `+0x340` and calls `0x0092B340` with the default
content-source name. That lookup searches logical children for a
ContentPresenter with matching ContentSource and does not descend into
child ContentControls. The constructed presenter defaults to `Content`
at `0x0099D6BF..0x0099D6DE`. The callback supplies the panel to the
presenter through `0x0099CEE0` or `0x0099CF10` at
`0x00934AB8..0x00934AC3`. Presenter callback `0x0099D0A0` then
attaches the supplied panel at `0x0099D0E0..0x0099D110`. STATIC for
the branches and callsites, INFERRED for their default viewer composition.

The ScrollContentPresenter inherits the default ClipToBounds and
[render-size clip path](sqwt-number-input-button-frames.md#hand-in-viewport-evidence).
Its arrange keeps its final viewport separate from the child extent
(`0x009C2EC0`). The viewer arrange forwards the presenter's
`ViewportHeight` and `ViewportWidth` at viewer `+0xA24` and `+0xA2C`
to the panel interface `+0x70/+0x74` at `0x00970E1A..0x00970E3C`.
Those fields belong to presenter descriptors `0x013633E4` and
`0x01363408`, named at `0x00F2A9C0` and `0x00F2A9F0`.
Panel interface entries `0x009B79F0` and `0x009B7A20` store changed
values at interface `+0x20/+0x24`. STATIC.

In the installed standard `widget/ItemListWidget.form`, line 65 sets
`ListBox_TabItem_1` Height to 200, sets horizontal scrolling to Disabled
and selects `ControlTemplate_ListBox`. Its matching definition in
`widget/ItemListWidget.tpl` lines 64-65 declares a bare ContentPresenter.
The encoded form and template SHA-256 values are
`65a8c82bc93664231778fe1b704b27254e03a759f4ec37fa23e6ae2f516a46be` and
`ba8b86dbf36558e6086721524833d17528be08b11bf72c062d0b76fd318de7d5`.
MEASURED from the decoded installed resources. The viewer's constructed
viewport bounds the row subtree independently of the outer presenter.
INFERRED. Exact scissor dimensions and initial row cut remain UNKNOWN.

## Bound row focus and viewport

Assigning ItemsPanel to a VirtualizingStackPanel saves the panel and its
scroll owner at ItemsControl `+0x3F0/+0x3F4`
(`0x0096320F..0x00963267`). The `SqwtFocusedIndex` descriptor
`0x0135AB38` has index 9, initialized at `0x00F23E80`. Callback
`0x00963140` uses branch `0x009632DD` for that index. With a
nonnegative request different from the index of the current focus object,
it calls `0x009627B0` with the requested index and flag 0. A nonnull
ItemsSource at `+0x354` selects `0x00962440`. STATIC.

For an eligible bound row without a retained container, and for a retained
container whose `+0x15D` mask `0x20` is set, the checked branches at
`0x009624EC..0x009624F8` and `0x00962567..0x00962573` call the
scroll request at `0x00961E40` only if `0x0091B7B0` returns 1.
That predicate requires a current visible
[AnchorElement](sqwt-window-trigger-order.md#attachment-and-conditional-focus-notifications).
The branch at `0x00962580` can also reach the request through
`0x00962350`, with the same predicate. The row, focus and caller flag
checks in `0x00962440` qualify these branches. STATIC.

For a valid nonnegative vertical index with bound source, panel and
scroll owner, `0x00961E40` obtains the cumulative row start and end by
summing preceding cached extents through `0x00961550` for the index and
index plus one. It reads vertical offset and viewport height through
panel interface `+0x28/+0x2C`. For ordinary finite inputs, the first
branch requests the row start when it is less than or equal to the
current offset. Otherwise it requests end minus viewport height when the row end
is past the viewport bottom. Both requests call interface `+0x6C` at
`0x00961F88` or `0x00961FDA`. The panel cell selects `0x009B7D00`,
which bounds an ordinary finite request to the scrollable extent with a
floor of zero, writes a changed offset at interface `+0x1C` and
notifies the scroll owner. STATIC. Admission depends on an eligible focus
request and a visible anchor.

The viewer publishes changed offset and viewport through
`0x00973D40 -> 0x00973660`. ItemsControl subscribes to ScrollChanged
at `0x00963267..0x00963284` and the handler at `0x00963020` copies
the vertical values to `+0x470/+0x474`. The update at `0x00964940`
requires nonzero viewport height to process containers. With `+0x47C`
mask `4` set, its finite comparisons use the viewport to skip
offscreen rows, except for the first row, last row and focused index
plus its immediate neighbors (`0x00964C82..0x00964CF5`). The constructor
sets that mask at `0x00963B7F..0x00963BA2`.
`SqwtDesignData.StringValue2` can change it through `0x00960410`.
These are conditional container-management rules. The effective mask after
styling and actual row focus for the installed form remain UNKNOWN.

## ShopBuy first-tab focus requests

The [standard ShopBuy carrier and binding](sqwt-xpath-data-sources.md#carriers-and-script-feed)
identify `widget/ItemListWidget.form` and the English ShopBuy LPB
`client/script/n1635q/9rz/r2vu8pln1635q.le.lpb`. The latter is
22929 bytes, SHA-256
`dc669e4277d43549f806925b5ada10f0be3915b03e01d02836146c70e939e227`.
Its decoded chunk is 22916 bytes, SHA-256
`d7c50c4d7de9eab15430868cb514d6407649c18cdc40cbc441e2af4dca6d7e16`.
PCs are zero-based Lua 5.1 instructions. The linked LPB replay gives the
decode method. The instructions were read with unluac 2025-12-23.

MEASURED. ShopBuy `setInitialData` (`main/f2` PCs 35 to 36) sets
`work.listbox` to 1. `getListBoxName` (`main/f14` PCs 0 to 3)
returns `ListBox_TabItem_1` for 1. `updateListFocus` (`main/f6`)
first requires `work.updatecount` equal to 0 (PCs 0 to 5). In the
nonempty branch it caps `work.focus` at focus count minus 1, then
writes `SqwtFocusedIndex` on that named list, calls `setWindowFocus`,
and calls `setFocusedIndex` with the same list and index
(PCs 43 to 82). The inherited `setFocusedIndex` in
`widget/widgetbaseclass_common` `main/f114` PCs 0 to 4 writes
the same property. The [native property path](https://github.com/XIVLegacy/xivl-client-structs/blob/8a8930c6da61d1ff8b3d442fe169396805394d23/docs/native-input-ui-boundaries.md#visibility-property-path)
describes the generic named control and integer property write.

MEASURED. ShopBuy `setWindowFocus` (`main/f8` PCs 0 to 14) rejects a
nil or empty control name. It sets logical focus, then requests keyboard
focus for the named control only when
`desktopWidget:_getKeyboardFocusedWidget()` returns self. Common
`main/f162` writes `LogicalFocus`. Common `main/f161` calls
`_setKeyboardFocusedControl(nil, name)`, using the
[default container path](https://github.com/XIVLegacy/xivl-client-structs/blob/8a8930c6da61d1ff8b3d442fe169396805394d23/docs/talk-native-contract.md#keyboard-focus).

STATIC. The [bound focus path](#bound-row-focus-and-viewport) joins the
property write to a scroll request only through its eligible branches.
For caller flag 0 and ItemsControl `+0x15D` mask `0x20` clear,
`0x00962440` instead checks the stored index at `+0x388` through
`0x009624C1 -> 0x00962350`. That helper also uses `0x0091B7B0`.
This predicate tests only nonnull global `0x01356F34` and
`AnchorElement+0x158` equal to 2. The keyboard-focus interface and
anchor-event recipient are separate globals. The
[keyboard binding path](sqwt-window-trigger-order.md#attachment-and-conditional-focus-notifications)
documents a conditional AnchorElement visibility writer. The focus
request and the index write alone do not establish that the anchor is
visible on this invocation.

## Layout0 vertical keyboard focus

MEASURED. The game master's `key_config` definition `0x01030169` uses
data, enable and offset resources `0x0103016A`, `0x0103016B` and
`0x0103016C`. Decode the fields using the
[retained source definitions](https://github.com/XIVLegacy/xivl-client-data/blob/e34b3da2cfa4bd023f029eae9af31413ab63dbe8/docs/movement-binding-rows.md#retained-source-definitions).
The replayed `key_config.csv` is 63816 bytes with SHA-256
`9e98035b2775a07f17df82ce391e95f89b1d900e993279135ca78f50a6105c1b`.
The primary focus entries have these zero-based column values.

| Row | Column 3 default | Column 8 | Column 9 | Column 10 | Column 11 |
| --- | --- | --- | ---: | ---: | --- |
| 1013 | `KeyUpFocus1` resolves to `UP` | `ApplicationCommands.MoveFocus` | 1 | 2 | True |
| 1031 | `KeyDownFocus1` resolves to `Down` | `ApplicationCommands.MoveFocus` | 1 | 4 | True |

In both rows column 2 is 0, column 4 is `**`, and columns 5 through
7 are 0, True and False. The defaults therefore qualify ordinary
unmodified KeyDown and repeat bindings. Earlier rows 1007 and 1025
carry the same default keys for `UILuaCommands.PushSlotPrev` and
`UILuaCommands.PushSlotNext`. See
[Main Menu key bindings](../script/main-menu-command-route.md#key-bindings)
and the
[default field groups](https://github.com/XIVLegacy/xivl-client-data/blob/e34b3da2cfa4bd023f029eae9af31413ab63dbe8/docs/movement-binding-rows.md).

STATIC. The enabled range `(1001, 48)` feeds group 1 at
`0x00553397..0x005533A5`. Profile 0 selects `key_config`.
Registration of a non-Desktop form root with a resolved indexed
container and nonnull container root assigns the binding provider at
`0x005387AC`. For that root,
`0x005472F7..0x00547310` selects group 1, subject to current profile
`[0x01336BC4]` and route delivery. The type-0 emitter formats the
integer at `0x00551CFE..0x00551D42`. The column-11 flag reaches the
test at `0x00551DB6`, which appends `SqwtShowAnchor=True` from
`0x00FA1DA8` when the byte is 1. The parser
`0x009483B5..0x009483E5` writes markup `+0x16B`. The ordinary
KeyBinding constructor call at `0x009475B7` passes the option into
the binding flags at `+0x9C`, where mask `0x02` carries it.
The [configuration and provider trace](../input/player-movement-command-origin.md#configuration-text-and-substitutions)
and the
[ordinary KeyBinding parser and matcher](sqwt-command-parameter-consumer.md#actionmenu-keyboard-aliases)
give the construction and eligibility gates.

STATIC. The keyboard walker samples that binding mask and calls command
slot `+0x08` at `0x00921233`. For `MoveFocus`, the RoutedCommand
implementation `0x00927FA0` returns the handled byte of the last
event it dispatched. The
[PreviewExecuted dispatch](sqwt-command-parameter-consumer.md#executed-event-delivery)
visits ListBox input slot `+0x100` when eligible. The ListBox
constructor installs input table `0x010720EC` at `0x0096D9DE`.
Cell `0x010721EC` selects `0x009641E0`. That handler checks the
handled byte, complete ListBox `+0x47C` mask 4, nonnull ItemsSource
at `+0x354`, command `0x01357968`, and a nonnegative row index
resolved from the current anchor-event recipient `[0x01356FCC]`
(`0x00964223..0x009642DC`). An eligible changed candidate calls
`0x009637A0` at `0x0096446F` for Down or `0x00964546` for Up,
then sets the command handled byte. The setter updates
`SqwtFocusedIndex` at `+0x388` and can invoke its callback
synchronously through `0x00926E80 -> 0x00953BA0`.

STATIC. Only after the command returns exactly 1 and the binding mask
is set does `0x00921235..0x00921246` call `0x0091B530` with 1.
A nonnull AnchorElement then receives a Visibility 2 request at
`0x0091B54E`. The index-based scroll inside the command samples the
anchor before that request. Existing visibility, earlier bindings,
the preview and gesture gates, and the accepted focus target qualify
the join.

### Bound row candidate eligibility

STATIC. The Down and Up scans call `0x00961810` for each candidate
other than the starting index at `0x009643B4` and `0x009644AB`. They
continue past a candidate whose result is other than 1. The helper
consumes the zero-based candidate index and the complete ListBox.
It uses `0x009664A0` to read the eight-byte row records.

1. The record looked up with vector receiver `ListBox+0x3D0`
   can supply a realized row object. If it is nonnull, row byte
   `+0x134` has mask 1 and ListBox byte `+0x332` has mask 0x20,
   `0x0096185E..0x00961874` takes the return-1 arm.
2. Otherwise the lookup with vector receiver `ListBox+0x3B0`
   must return a nonnull data object (`0x0096187A..0x0096188A`).
3. Through that object's adjusted interface `+8`, slot `+0x1C`
   reads three names in sequence. The static literals are `enabled`
   (`0x0106F914`), `SystemEnable` (`0x0106F91C`) and
   `MainEnable` (`0x0106F92C`). Each returned text is tested for an
   empty first byte. The first nonempty text supplies the return of
   Boolean comparison `0x00988F90` with literal `True`.
   Three empty texts reach the return-1 arm at `0x009619B0`.

STATIC. The candidate helper reads neither `EmoteID` nor visibility
of an item template's text. The standard EmoteList form binds
`ListBox_EmoteList` to `/Emote` (line 16). Its `EmoteListItem`
template gives a separator the same `Button_Command` as an ordinary
row. The `EmoteData`, `EmoteIcon` and `EmoteSeparator` bindings
select child visibility (template lines 4 and 11 to 16). Input
identities are pinned under the
[standard EmoteList headers](../input/sqwt-tab-header-selection.md#standard-emotelist-headers).

INFERRED. A standard EmoteList separator with a populated row object
and no other writer supplying the three enable properties is an
eligible vertical-scan candidate. The join assumes that the bound
row source's three getters produce empty values for those absent
properties. The separator's `EmoteID` is a distinct selection guard
in `xivl-client-scripts:docs/standard-emote-command-contract.md#separator-rows`.
Initial native anchoring, exact key delivery and actual visible focus
or scroll for this widget remain separate conditions.

### Vertical scan endpoints

STATIC. The mode byte starts at zero at `0x009642EE`. The ListBox
checks the attached property descriptor `0x0135FFC8`,
`KeyboardNavigation.DirectionalNavigation`, at `0x009642F7`.
A successful preflight requests its string at `0x00964324`.
The converter `0x00915570..0x00915599` writes 1 only for a match to
`Cycle` at `0x01068B74` and otherwise writes 0. The context constructor
clears BL at `0x00991ACB` and stores that zero as the register default
at `0x00992272`.

STATIC. When the Down or Up scan cannot commit a different in-range
candidate, a second traversal is possible only for a vector with at
least two entries, a clear traversal flag and a zero command
`+0x98` word. The resolved mode byte must be 1. Down starts the second pass
at index 0, Up at the final vector index. Both reuse the candidate
predicate and skip the original source index
(`0x0096440F..0x00964461`, `0x009644EB..0x00964538`).
This bounds the wrapping arm for an admitted non-repeated event.
Actual repeat timing and initial focus remain separate.

STATIC. At `0x009642E2` the caller uses the complete ListBox for
both the preflight and the read. The preflight takes an exact
receiver lookup at `0x0095F09E -> 0x0095EC10 -> 0x0071D420`.
The getter passes that receiver to the register's virtual slot
`+4` at `0x0095EEA8`. The register table for this descriptor
(`0x010785A4`) selects the same per-owner `0x009600E0` lookup as
the [StringValue2 register](#stringvalue2-default-and-receiver-qualification).
Neither lookup walks to a visual or logical parent.

MEASURED. Line 1 of the standard `EmoteListWidget.form` gives
`KeyboardNavigation.DirectionalNavigation=Cycle` to the Window.
`ListBox_EmoteList` has no local declaration. Its own template,
`WINBasisWithTitle.tpl` and the pinned `common/default.style`
do not declare the property. See
[standard EmoteList headers](../input/sqwt-tab-header-selection.md#standard-emotelist-headers)
for the input identities. The Window's value alone does not
establish the value at the ListBox. A later property copy or
write to that ListBox before input remains UNKNOWN.

### Realized focus after the visibility change

STATIC. The
[AnchorVisibleChanged route](sqwt-window-trigger-order.md#attachment-and-conditional-focus-notifications)
can deliver the visibility change to the current anchor-event recipient.
For ListBox, ListBoxItem and Button, input slot `+0x110` selects
`0x0092C2B0` from tables `0x010720EC`, `0x0107AE8C` and
`0x01073B84`. The ListBoxItem and Button constructors install
their input tables at `0x0099E188` and `0x00974454`. After the
holder refresh, the handler calls `0x0092B4B0` at
`0x0092C2D9` only if the anchor gate is open and input slot
`+0x10` returns nonzero. Those tables select `0x0091C4A0` for that
slot, which compares the receiver with the current keyboard-focus
interface `[0x01357020]`.

STATIC. `0x0092B4B0` supplies a local zero-origin rectangle with the
focused element's arranged width and height to its primary slot
`+0xAC` at `0x0092B51E`. For the checked Button, ListBoxItem, Grid,
VirtualizingStackPanel and ScrollContentPresenter tables that slot
selects `0x0092B530`. It adds the element's layout origin and
continues to its logical parent at `0x0092B553..0x0092B5B2`.
The constructed viewer's cell `0x01072020` instead selects
`0x00970EF0`, which can request a new vertical offset through the
panel scroll interface slot `+0x6C` at `0x00971077`. A focused
realized row with this current parent chain can therefore receive
a rectangle-based reveal after the visibility change. INFERRED for
the retained composition.

The later container pass can call `0x00962440(index, 1)` at
`0x00965175` if it runs with nonzero viewport height and a stored
nonnegative focus index from an ItemsControl with the focus-within
mask set. This is another conditional entry into the index scroll
path. If focus did not reach the requested row before
AnchorVisibleChanged, the rectangle path uses the actual focused
element. A first key's delivery, realized row, and resulting offset
remain UNKNOWN.

#### Vertical reveal offset

STATIC. During an admitted MoveFocus, the changed-index callback can
reach `0x00962440(index, 0)` before the binding requests anchor
Visibility 2. Its realized focus-candidate arm calls the index helper
at `0x00962583`, then requests focus through the candidate's input
slot `+0x38` at `0x0096259B`. The helper `0x00962350` tests the
current anchor gate before calling `0x00961E40`. The unrealized-row
arm at `0x009624EC..0x00962504` can request index scrolling under
the same gate, then retain an index without committing focus. The
later container call at `0x00965175` passes literal 1.
`0x009624A2..0x009624C1` uses exactly 1 to bypass the list
focus-within test. It still requires a bound source and in-range
index, and index scrolling still samples the anchor.

A delivered GotKeyboardFocus on the Button itself also reaches
`0x0092B4B0` via input cell `0x01073C6C -> 0x00930D20` if the anchor
gate is already open (`0x00930DD1..0x00930DE5`). If the gate stays
closed, both the index helper and this focus event skip their reveal
calls. After a handled key command, an admitted changed Visibility 2
can deliver the rectangle route above to the actual focused recipient.
A repeated request for the same Visibility is skipped before notification
at `0x009BCBA9..0x009BCBAB`. It does not itself deliver
AnchorVisibleChanged. The already-open gate can still admit a new
focus or index request on a later key.

STATIC. Viewer `0x00970EF0` selects its panel interface at `+0x3B8`.
Slots `+0x30` and `+0x2C` read the current viewport width and height.
For a finite target rectangle and finite positive viewport,
`0x0067AE10` intersects the arranged target with the zero-origin viewport. Let y be the target top
in viewer coordinates, H its height and V the viewport height. For
`0 < H < V`, the following vertical deltas apply.

| Test | Delta | Locator |
| --- | --- | --- |
| Intersection height equals H | Zero | `0x00970FDC..0x00970FE8` |
| Otherwise y is negative | y | `0x00971025..0x00971036` |
| Otherwise | y plus H minus V | `0x0097103C..0x00971048` |

The separate `H >= V` arm leaves the delta zero when the target
contains, overlaps or touches the viewport vertically
(`0x00970FCF..0x00971023`). The viewer adds its retained vertical
offset `+0x384` at `0x0097105A..0x00971062` and calls panel slot
`+0x6C` at `0x00971077` even for zero delta. The index path instead
reads the panel offset through `+0x28` and uses cumulative row ends.
The viewer samples that slot during its queued update at `0x00973D96`.
The two offset samples need not agree before the update drains.

STATIC. Panel cell `0x0107F660 -> 0x009B7D00` takes the positive
viewport from the owner at `+0x39C` and the vertical extent from
interface `+0x10`. With finite extent, request and positive viewport,
it clamps the request from zero through the greater of zero and extent
minus viewport. Equality
with retained interface `+0x1C` skips notification. The changed
store at `0x009B7D77` queues the viewer through `0x009B7D86`.

INFERRED for the standard untransformed first tab with live attached
parts and an admitted key after the row press. Index scrolling follows
the cached row interval. The rectangle route follows the actual
focused element and its arranged positions through the presenter.
Actual anchor visibility after the press, target realization or
initial focus, and the final offset after asynchronous updates
remain UNKNOWN.

Reproduce with LLVM objdump 21.0.0 on the pinned executable. Follow
`0x00962350..0x0096236C`, `0x00962440..0x009625A6`,
`0x00930D20..0x00930DED`, `0x009BCBA3..0x009BCBD2`,
`0x00970EF0..0x00971079`,
`0x0067AE10..0x0067AF2C` and `0x009B7D00..0x009B7D90`.
Read the viewer and panel interface cells through the PE sections.

#### Index and rectangle correspondence

STATIC. For an admitted nonnegative row, `0x00961E40` caps the index
at the last retained item and checks the bound source `+0x354` and
ItemsPanel `+0x35C` (`0x00961EC8..0x00961EE9`). It calls
`0x00961550` for index and index plus one, producing cached start S
and end E. That helper caps the count to the cached pair span and
rounds the sum to a single-precision value after each addition
(`0x00961571..0x0096158C`, `0x00961606..0x00961613`).

The ItemsControl's viewer `+0x3F4` and its panel interface `+0x3B8`
must exist. The retained panel `+0x3F0` must have exact axis byte 1
at `+0x304` (`0x00961F08..0x00961F30`). For the constructed
parts above, interface cells `0x0107F61C` and `0x0107F620`
select `0x009B7900` and `0x009B7910`, which read the retained
panel offset O and viewport height V at interface `+0x1C/+0x20`.
The ordinary flag-0 realized focus branch requires the list's
`+0x15D` mask `0x20` set, a live in-range bound container with
that container flag clear, and a recipient returned by `0x0092E5F0`
(`0x00962445..0x009624C1`, `0x00962511..0x00962523`). Its index
helper requires a nonnull global anchor at `0x01356F34` with raw
`+0x158` byte 2 (`0x0091B7B0..0x0091B7C6`).

| Finite index case | Request to panel slot `+0x6C` |
| --- | --- |
| S <= O | S at `0x00961F88`, including an equal start |
| S > O and E > O + V | E - V at `0x00961FDA` |
| S > O and E <= O + V | No vertical call at `0x00961FB5`, including an equal end |

INFERRED. In the standard attached and untransformed case, assume the
same live panel and owner, the same already clamped O in the panel and
viewer, the same positive viewport V, and the same interval
`S = O + y`, `E = S + H` for an arranged Button of height
`0 < H < V`. In exact arithmetic both paths yield the same offset
under the shared clamp. For a fully visible interval the rectangle
submits O, while the index path submits O at an equal start and omits
the call at a strictly later start.

STATIC. The rectangle writes its delta to single precision at
`0x00971036` or `0x00971048` before adding viewer `+0x384`.
The index bottom branch stores the absolute E - V at `0x00961FCE`.
The arithmetic correspondence gives no guarantee of bitwise equality.
The final offset when the paths sample different offsets or geometry
remains UNKNOWN. Reproduce the index rule with LLVM objdump 21.0.0
over `0x00961550..0x00961631` and `0x00961EC8..0x00961FEE` and
read the two getter cells through the pinned executable's PE sections.

### Emote List initial focus

MEASURED. The standard EmoteList Window at form line 1 declares no
`LogicalFocus`, `Focusable` or `IsTabStop` override. The Emote List
template, `WINBasisWithTitle.tpl` and `common/default.style` have no
`LogicalFocus` declaration. Form line 7 declares maker `EmoteList` with
resource key `XmlData` and XPath `/Emote`. Form line 16 binds
`ListBox_EmoteList` to that source and sets `IsTabStop=False`.
The default style and carrier identities are pinned under
[standard EmoteList headers](../input/sqwt-tab-header-selection.md#standard-emotelist-headers).

STATIC. ConsoleIconTrayWidget `openEmoteList` (`root/proto5` PCs 0-6)
returns true when `getChildWidgetByWindowName("EmoteListWidget")` returns
a nonnil child. The shared getter (`root/proto46` PCs 0-16) compares names
in the tray's child vector without testing visibility. This branch makes
no show or focus request. A nil result reaches the new child request at
PC 12. See the [opening contract and LPB identities](https://github.com/XIVLegacy/xivl-client-scripts/blob/79f29b6b61116f18de648092f56d094ce2f946f2/docs/standard-emote-command-contract.md#emote-list-opening-and-initial-index)
and the [shared getter](https://github.com/XIVLegacy/xivl-client-scripts/blob/578a0daaeaf06e700647bba1a63556ac51cb8370/docs/item-use-widget-contract.md#cancel-and-reopening).

STATIC. On new child initialization, EmoteList `updateEmoteList`
(`root/proto5`) requests a clear at PC 1, a separator write at maker
index 1 at PC 6, and removal of maker index 0 at PC 307.
`updateListbox` at PC 309 requests the `EmoteList` maker update through
`root/proto13` PC 2 and the common `root/proto174` PC 2. After that call
returns, init requests `setFocusedIndex("ListBox_EmoteList", 1)` at
`root/proto0` PC 89. The common `root/proto114` PC 4 forwards the value
to `SqwtFocusedIndex`. The maker index is a list data operand. The focus
index is a control property, and the current recipient comes from the
native input path below.

STATIC. After an admitted emote operation, the EmoteList script requests
`desktopWidget.closeWidgetDirect` at `root/proto1` PC 49. The
[nominal shared close](https://github.com/XIVLegacy/xivl-client-scripts/blob/0ac1e0c99feba18c43be3bc0ba0a492a0bd3c405/docs/content-director-ui-contracts.md#nominal-widgetbaseclassclose-requests)
requests `_delete` at `root/proto38` PC 6. Repeat activation while the
named child is present takes the existing-child return. Once the child
lookup yields nil and new initialization runs, the new widget rebuilds
the list and requests index 1 again. Exact deletion and child removal
timing and focus memory during close remain UNKNOWN.

STATIC. When the index write is admitted and the requested index differs
from the current anchor row index,
`0x00963309..0x0096331D` reaches `0x009627B0` with caller flag 0.
For a bound list that admits the index, a clear list focus-within
mask `0x20` at `+0x15D` takes `0x009624A2..0x009624CB`.
That branch calls `0x00962350` and returns. The helper requests
scrolling only when `0x0091B7B0` returns 1. It makes no focus
request. The later realized-row restoration at `0x00965175` admits
a saved nonnegative index only after the list focus-within check at
`0x0096499D..0x009649B4`.

STATIC. An admitted shared `Anime="Show"` request reaches the
[Window show focus step](../input/sqwt-press-focus-script-query.md#window-show-focus-step).
The native Window requests its own input interface at `0x00923889`
when the selector returns that Window, the incoming byte is 1,
the Window focus-within bit is clear and Focusable is set.
The focus request can use a remembered route recipient or the
Window's selector at `0x0091E574..0x0091E62F`. The generic
descendant search `0x0092E020` checks visibility, focusability,
tab stop and effective enable, and recurses at `0x0092E23A`.
That recursion does not call the nested ListBox's mode-15
saved-index selector `0x00961760`.

INFERRED. A realized row can receive focus through an admitted
recipient search. The initialization write alone supplies an index
and does not establish a current focused row. The first realized
eligible descendant, remembered recipient and final focus before
the first key remain UNKNOWN. The [vertical MoveFocus route](#layout0-vertical-keyboard-focus)
requires delivery to the current ListBox and a nonnegative row
index resolved from the current anchor-event recipient.

#### Selected tab content focus scope

MEASURED. Standard form line 14 sets `IsTabStop=False` on
`TabControl_List`. Lines 15, 18 and 130 set `Focusable=False` on
the three XML TabItems. `Button_Close` in `WINBasisWithTitle.tpl`
line 11 also sets `Focusable=False`. Where admitted and retained,
these values exclude those elements from direct descendant selection.

STATIC. The TabItem constructor builds a separate ContentPresenter
subclass `TabItemBorder` at `+0x10DC` (`0x009BB1C3..0x009BB1CC`).
The Focusable true request at `0x009BB267` and focus-scope add at
`0x009BB26E -> 0x009A6080` both target that embedded object.
`0x009BAA00` returns the object to the selection handler, which can
attach it under the selected-content panel and set Visibility 2
(`0x009BBC2B..0x009BBC89`). Its complete slot `+0xE4` at
`0x01080D08 -> 0x00929F00` returns 1. If reached and otherwise
eligible, the Border can pass the direct candidate checks at
`0x0092E207..0x0092E235` before recursion into its contents.

STATIC. The Border's input slot 58 at `0x01080BE4` selects
`0x00930D20`. With GotKeyboardFocus targeting the Border itself,
the handler checks its focus-scope membership and reads its
remembered recipient (`0x00930E10..0x00930E2D`). If that slot
is empty, it searches from the Border in mode 9 at `0x00930E37`
and requests focus on a returned descendant at `0x00930E4E`.
The search follows current child enumerators through `0x0092D860`
and does not generate row containers.

STATIC. The ItemsControl constructor initializes viewport height
`+0x474` to zero at `0x00963B79`. ScrollChanged can write it
at `0x00963049` and enqueue the container pass through
`0x0096311D` or `0x0096312C -> 0x00962370`. The work loop at
`0x0093D853` drains that queue through `0x009654D0`, which calls
`0x00964940` at `0x009655B6`.

STATIC. The nonnull ItemsSource setter arm calls `0x009651F0` at
`0x009653A6`. When effective visibility bit 0 at `+0x135` is clear,
`0x009651FC..0x00965204` clears `+0x47C` bit 0 and enters the queue path
at `0x00962370`. With that visibility bit set, `0x00965209` calls
`0x00964580` and `0x00965211` jumps directly to `0x00964940`.
Both routes into the container pass require nonzero viewport height
and a generator to reach generation (`0x00964986..0x009649C0`).
Its later saved-index restoration can only use the index copied when the
list's own focus-within bit was set (`0x0096499D..0x009649B4`,
`0x0096512C..0x00965175`).

INFERRED. If the selected content Border takes focus with empty
recipient memory before an eligible row attaches, its mode-9
forwarding cannot choose that row.
Focus on the Border alone is outside the ListBox subtree and
does not admit the ListBox's saved-index restoration. Whether
the populated list has realized and attached a row before the
first Show search or a nested focus callback, and which element
wins the first focus request, remain UNKNOWN. Reproduce these
branches with LLVM objdump 21.0.0 and PE section reads on the
pinned executable. The installed declaration identities are
listed under [standard EmoteList headers](../input/sqwt-tab-header-selection.md#standard-emotelist-headers).
Read the tray, common and EmoteList LPBs through EOF with
`xivl-client-scripts:tools/retail_script.py:decode_lpb` and
`xivl-client-scripts:tools/build_quest_contracts.py:ChunkReader`.
Check the tray nil branch, the maker remove/update calls and the
unchanged index operand against the PCs above. Check the direct and
queued ItemsSource edges against the visibility and viewport tests.

### Emote List row press and the next vertical key

MEASURED. The standard form selects `EmoteListWidget.tpl` at line 6.
`ListBox_EmoteList` at line 16 selects `ItemTemplate=EmoteListItem`,
with `IsTabStop=False` and `IsHitTestVisible=False`. The named
DataTemplate at template lines 2 to 4 has a direct unnamed-target
`IsTabStop=False` Setter before its first visual child, the ordinary
`Button_Command`. The Button declares `SqwtStyle=BTN_basis_listboxSelect`
with no local focus, tab-stop, hit-test or template override. The
named skin entry in `common/default.style` sets none of those flags.
The carrier identities are pinned under
[standard EmoteList headers](../input/sqwt-tab-header-selection.md#standard-emotelist-headers).

MEASURED. In `EmoteListWidget.tpl` (2959 bytes, SHA-256
`cdbde81731e5ca444cc0ab6145e5380f4a01916142d90f47f20564ed588e1504`),
`Button_Command` contains an unnamed Grid at line 5. Its icon and
two command TextBlocks explicitly set `IsHitTestVisible=False` at
lines 11-13. Separator title `TextBlock_EmoteTitle` sets the same flag
at line 16. The Grid and the separator Borders at lines 14-15 omit an
override. The Borders select `BOD_basis_backgroundField3` and
`BOD_basis_bulletIcon_typeB`. Their `common/default.style` entries
at lines 3921-3932 and 3693-3704 supply Frame skins only.

STATIC. Grid constructor `0x009750D0` calls Panel at `0x009750FC`.
Panel and TextBlock request local `IsHitTestVisible=False` at
`0x00995CF5` and `0x00955964`. Both Borders use the same
[Decorator default](../input/sqwt-creation-pointer-joins.md#hit-queries-in-a-gap-between-menu-controls)
through `0x009B590A -> 0x009C9B30`, with the false request at
`0x009C9C3E`. The Button's base sets the local value true at
`0x0093C8B3..0x0093C8BF` on the
[checked constructor chain](sqwt-command-parameter-consumer.md#ishittestvisible-value-and-writers).
Grid, TextBlock, IconControl, Border and Button primary `+0x38` cells
`0x0107458C`, `0x0106E87C`, `0x01071004`, `0x0107E054` and
`0x01073CE4` all select `0x0092B640`. Ghidra and the section-mapped PE
give the cells. LLVM objdump confirms the constructor requests.

STATIC. The realized list pass stores the container and bound row data
in the `+0x3D0` vector (`0x00964E7A..0x00964E7C`). The template
call `0x00964EAA -> 0x00960570` passes that container as its second
argument. Without a selector, `0x0096060A..0x0096061C` requests
its `ContentTemplate` from the retained ItemTemplate name. The
ListBoxItem generator cell `0x01071E20` selects `0x0096D0A0`, whose
allocation path calls the ListBoxItem constructor at `0x0096D0E4`.
The [named DataTemplate application](sqwt-qualified-property-lookup.md#actionmenu-macro-contenttemplate-literals)
passes the container owner at template `+0xC8` to the loader at
`0x0099B04A`. `0x00949356..0x0094935F` puts it at `+0x10` of
the terminal markup object, with a null markup parent. The DataTemplate
arm `0x0094A662..0x0094A6AD` constructs the wrapper with a parent
link at `0x0094E930`. Its child dispatch `0x0094BE97` accepts the
ordinary Setter and Button paths. The admitted unnamed-target
[Setter](sqwt-is-enabled-literal-setter.md) walks the markup parents
at `0x0094F23B..0x0094F257` and uses the terminal owner at
`0x0094F287..0x0094F296`. On this resource path that is the
ListBoxItem. The Button is a separate template child. Inheritance
uses a separate descriptor gate
[for tab-stop and focus flags](../input/sqwt-button-focus-recipient.md#setter-admission).

STATIC. ListBoxItem uses the ContentControl constructor
(`0x0099E16A`) and inherits template hook `0x0107B0C0 -> 0x00934A50`.
When the admitted ContentTemplate changes and supplies a nonnull
root, `0x009359E4..0x009359FF` requests that root as Content.
The object Content notification calls `0x009349B0` at `0x00935AEF`.
The [constructed ContentPresenter path](sqwt-timer-label.md#presenting-the-child)
places that payload through `0x0099D108` and `0x0099D110`.
Logical child addition at `0x0092FC2F..0x0092FC35` uses parent
`+0x258`, the default enumerator installed at `+0x254`
(`0x0092FA61..0x0092FA6D`). On a realized-vector search,
`0x00960F37..0x00960F4E` compares the container pointer and calls
`0x00929800` to find a descendant through those current enumerators.
The descendant match returns its row index through `0x00960FB8`.

INFERRED. With admission and retention of the installed DataTemplate,
the generated row, current presenter and Button form this child chain.
The Button's constructed Focusable and IsTabStop values pass the
self-focus gates while retained. The ListBox's local false hit-test
flag does not prune descendants in the checked
[child-first point query](sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query).
With the listed local values retained and the ordinary zero-filter query,
the Grid, icon, TextBlocks and Borders supply no self hit. The Button can
be the original source over the separator title if no other descendant wins
and the point lies within its visible, clipped arranged box. The
[self test uses the arranged box](sqwt-number-input-button-frames.md#painted-dimensions-and-point-containment)
at `0x0092B70A..0x0092B79A`. The effective geometry and realized hit leaf
at a given position remain UNKNOWN.

STATIC. Button input cell `0x01073C30 -> 0x0097EFF0` takes the
[ordinary press focus arm](../input/sqwt-button-focus-recipient.md#plain-button-gates).
The original source must be that Button and the event unhandled at
`0x0092EB9E..0x0092EBB7`. With effective enable, Focusable and
IsTabStop, its input `+0x38` cell `0x01073BBC` selects `0x0091E3E0`.
An admitted same-Button selection with a valid top-level scope and
unhandled focus preview stores the Button in the scope route pair
and in `0x01357020` (`0x0091E748..0x0091E75C`). The anchor step
stores the same input interface in `0x01356FCC` at `0x0091B949`.
An already-current request can return before these stores.

STATIC. The desktop calls `0x0091EE90` at `0x0091AD53` and
`0x0091AD62` for routed PreviewKeyDown and KeyDown. The router
reads current focus at `0x0091EEF4` and `0x0091F04F` and selects
its scope key at `0x0091F060`. The retained matching route pair
supplies the original source at `0x0091F0F0..0x0091F115`. In the checked
profile, a visit to the registered form root can run binding 1013
or 1031. The resulting MoveFocus command has a null target and
uses the current route again. The ListBox preview at `0x009642CF`
checks the current anchor against the realized row membership
before the vertical scan.
[Binding and row scan](#layout0-vertical-keyboard-focus)

INFERRED. The admitted press supplies a same-row start for an
admitted ordinary Up or Down while that Button and its route,
anchor and membership remain current. This requires both an
unhandled press focus preview and the later key's route, binding
and command gates. A changed index still requires an eligible
candidate under the published scan. The same press can separately dispatch
[LeftClick MoveFocus](../input/sqwt-pointer-route.md#standard-leftclick-movefocus-binding)
after the focus request. Release, callbacks and earlier key bindings
can also intervene. The winning live leaf, retention through those
steps and the resulting pixels remain UNKNOWN.

### Layout0 Decide on a focused Emotes row

MEASURED. In the same standard form, the first-tab ListBox selects
`ControlTemplate_ListBox_EventExchange` (form line 16).
`Button_Command` has no Command on template line 4. The selected
ListBox template lines 29 to 31 instead listen for `SelectionChanged`.
The action uses `UILuaCommands.OperateItem` with `SelectedIndex` as
its integer operand. [EmoteListWidget init and operand](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/standard-emote-command-contract.md#separator-rows).

STATIC. Layout0 sheet row 11 binds unmodified Enter to
`ApplicationCommands.Operate`, as recorded in
[Decide and chat input](../script/main-menu-command-route.md#decide-and-chat-input).
The current focus route supplies the original source. Button Executed
at `0x0097EDB0` raises Click and marks Operate handled. The
[Selector Operate arm](../input/sqwt-pointer-route.md#operate-on-a-source-row)
can still find the source row at `0x0096ED9B` and execute SelectIndex at
`0x0096EE02`. Its property setter call at `0x0096EC4E` raises
SelectionChanged on a changed index through `0x0096F440`.
The source row lookup and setter were checked in Ghidra assembly
against the executable identified under Identity and method.

INFERRED. When Enter's Operate binding reaches the current first-tab
row Button and the Executed walk reaches its Selector, a changed
SelectedIndex sends one OperateItem with that row's index. The local
Button contributes no second command. An equal SelectedIndex raises no
SelectionChanged. The source, effective enable, scroll viewport and
ancestor route must remain current. Earlier binding handlers, active
LogControl waits, custom profiles, the initial focus before an admitted
press and frame-level command settlement remain UNKNOWN.

## Offset application and scrollbar geometry

STATIC. A changed panel offset notifies the viewer through its primary
`+0x11C` cell `0x01072090`, selecting `0x00971970`. The queue
drain at `0x00973ED7` calls `0x00973D40`, which samples the
panel interface and forwards the values to `0x00973660`.
The event constructor `0x00973FE0` uses descriptor `0x0135BBFC`
and copies viewer `+0x384` into event `+0x34`. The viewer handler
cell `0x010720C4` selects `0x00970E50`. If the event handled
byte through `+0x10` is clear, its source `+0x08` is this viewer,
content `+0x340` is nonnull and viewer byte `+0x3B4` mask `0x20`
is set, the handler negates the event's current vertical offset at
`0x00970E96..0x00970EA6` and passes it to setter `0x009C2C50`
on the embedded presenter at viewer `+0x760`. The base viewer
constructor sets that mask at `0x00973381..0x0097338B`.
The setter supplies presenter `+0x2EC` and descriptor
`0x01363498` to `0x009B9320`. The initializer at `0x00F2AAA0`
names it `VerticalOffset` from `0x01082800`.

STATIC. The panel offset changes at once, but viewer `+0x384` does not when
the vertical bar exists. The join `0x009720C0` then animates it to the bar
Value over viewer `+0xC88` milliseconds. The ListBox viewer keeps the
base constructor value 100 (`0x0096D16A`, `0x00973575`). The panel origin
therefore moves over 100 ms, INFERRED. The curve and the case without a
bar are on the [scroll extent](sqwt-scroll-extent.md#offset-animation) page.

STATIC. Presenter arrange calls `0x0099CA00` at `0x009C2FDA`.
The latter calls the presenter's virtual `+0x104` with the
child and its calculated rectangle. Presenter cell `0x01082AA8`
selects `0x009C29A0`, which takes the child rectangle's width and
height and reads the y origin from presenter `+0x2EC`
(`0x009C29D9..0x009C2A23`). Helper `0x0099C850` submits the
rectangle through `0x0093A870`. In the constructed content join
this translates the panel by minus the current vertical offset
inside the separate clipped presenter. INFERRED for the composition
and resulting coordinate. The retained row-start override producer
`0x00995ED0` writes the thread-local child entry at `+0x10` in the
same `+0x2154` table read during panel arrange. New containers call
it at `0x00964F7A` with their accumulated row start.
`0x00961250` also supplies cumulative row starts at `0x0096132E`.
Thus the two placements are local row start and translated panel origin.
The complete frame order and hit target remain UNKNOWN.

STATIC. The embedded ListBox viewer constructor requests vertical
visibility mode 0 through `0x009730D0` at `0x0096D1A1..0x0096D1B1`,
using descriptor `0x0135BE6C`. Mode 0 is
[Auto](sqwt-tab-scroll-text-parts.md#scrollviewer-and-scrollcontentpresenter).
The template builder `0x00971EF0` appends one default star definition
and one Auto definition to each Grid axis
(`0x00971F1C..0x00971FCC`), then appends the presenter without a
cell override (`0x00971FD1..0x0097200C`). The lazy vertical bar
`0x00972500` appends its bar to the same Grid's children and assigns
column 1 at `0x009725B2`, through
[the Grid column setter](sqwt-number-input-digit-grid.md#control-and-template-grid).
The default row remains 0. The presenter therefore uses the star
column and the vertical bar uses the Auto column to its right.
INFERRED for the relative placement. The first-tab carrier sets
horizontal mode Disabled and gives no local vertical override.

MEASURED. The first-tab ListBox names `LIB_basis`. Its declared vertical
part in `common/default.style` is `SCB_basis` (decoded lines 5726 to
5730). The [style file identity and parts](sqwt-tab-scroll-text-parts.md#identity-and-method)
cover the same source. It maps the bar's up and down buttons, vertical
thumb and vertical background at lines 5623 to 5631. The viewer installs
the ListBox part map at `0x0096D1FF`; its vertical entries at
`0x012E44F0..0x012E450F` give ListBox-specific style-key and part-name
pairs. The relative grid and style evidence gives no fixed pixel width
for the Auto column. Its effective width, exact scissor and pixel gap
remain UNKNOWN.

## Standard Emote List wheel

### Selected viewport and basis bar

MEASURED. The standard [Emote List carriers](../input/sqwt-tab-header-selection.md#standard-emotelist-headers)
select `ListBox_EmoteList` in the first tab at form line 16.
The list declares `Height=160`, `MaxHeight=160`, horizontal Disabled,
`LIB_basis` and no vertical override. The selected
`ControlTemplate_ListBox_EventExchange` has a bare ContentPresenter
at template line 21 and the three event triggers at lines 23, 26 and 29.
The wheel admissions below use the constructed viewer.

STATIC. ListBox inserts the embedded viewer as a visual and logical
child at `0x0096DB8E..0x0096DB99` and supplies its embedded panel
as the viewer's Content. The viewer builds its own Grid template
and presenter at `0x00971EF0..0x00972054`. With its attached
Grid and unparented panel Content, `0x00934A50` resolves the
default ContentSource and hands the panel to that presenter at
`0x00934AB8..0x00934AC3`. Presenter callback
`0x0099D0E0..0x0099D110` adds it as a child. This supplies the
bounded panel clip independently of the outer ListBox template's
presenter. INFERRED for the retained stock attachment.
[Constructed item viewport](#constructed-item-viewport).

The constructor's Auto mode at `0x0096D1A1..0x0096D1B1` applies
to this viewer. In the finite stock branch `0x00973660` computes
Visible only when extent height exceeds viewport height.
The computed-visibility change arm of `0x00972660` calls
`0x00972500` for nonzero visibility. That factory retains the
vertical bar at `+0xC78` and assigns Grid column 1. Subsequent extent
updates supply the existing bar with the computed visibility and
scroll values. The panel is translated by negative offset within
the presenter in column 0. [Offset and bar geometry](#offset-application-and-scrollbar-geometry).

MEASURED. The pinned [basis style and skin](sqwt-tab-scroll-text-parts.md#identity-and-method)
declare these vertical parts. Dimensions in the last column are
source pixels from `common/default.skin`.

| Part | Style in `common/default.style` | Skin lines | Width and strip heights |
| --- | --- | --- | --- |
| Up | `BTN_basis_scrollUp`, 1241-1250 | 110-114 | 16 by 16 |
| Down | `BTN_basis_scrollDown`, 1205-1214 | 92-96 | 16 by 16 |
| Thumb | `BTN_basis_scrollSlidingV`, 1265-1274 | 126-134 | 16 by 12, 4, 12 |
| Background | `SCB_basis_bgV`, 195-204 | 202-205 | 16 by 9, 2, 9 |

The normal and hover end-button and thumb skins have matching
dimensions. Constructor `0x0098A240` enables custom layout at
`0x0098A2DA`. In the vertical branch, measure `0x00989D60` uses the
maximum desired width of the measured end buttons and Track. The
stock strips supply a 16-wide unit-scale input. The arranged Auto
column and presenter scissor follow current part measurements and
the retained clip. The [Track request](sqwt-track-rectangle-requests.md#scrollbar-measure-and-track-request)
owns the track and thumb rectangle from supplied sizes.
[Ordinary arrow activation](#standard-emote-list-vertical-arrows)
uses the current bar. The exact presented scissor is UNKNOWN.

### Ordinary wheel admission and step

STATIC. The [mouse feed](../input/sqwt-rapture-mouse-device.md#state-feed-and-mutation-order)
builds a wheel event for a changed nonzero sample at
`0x00547F42..0x00547F6A`. It routes PreviewMouseWheel (id
`0x1D`, tunnel) at `0x00547F89` and passes the returned target to
MouseWheel (id `0x1E`, bubble) at `0x00547FA4`. The latter arm
is `0x0091D367` and selects input virtual `+0x74`. The standard
Button, ListBoxItem, ListBox and embedded viewer input tables
`0x01073B84`, `0x0107AE8C`, `0x010720EC` and `0x01071E4C`
share the generic MouseWheel binding dispatcher `0x0091F270`.
With ordinary hit selection, no preferred pointer, and a current
enabled realized Button in the admitted presenter clip, the
[route ancestry](../input/sqwt-pointer-route.md#dispatch-tables)
can deliver the bubble to its embedded viewer. INFERRED for that
retained stock row chain.

The base ScrollViewer constructor supplies its own input subobject
at `0x009731E5` and constructs a MouseBinding at viewer `+0xB88`
(`0x009734EC..0x00973514`). The gesture at `0x012E47C8` holds
action 7 and modifier mask zero. The constructor passes command
`0x0135C0B0` (LineUpCommand) and the viewer input target, with
three flags clear. `0x009821FF..0x0098223F` retains the explicit
target, gesture and flags in the binding. The ordinary binding
dispatch at `0x0092132F..0x009213C3` requires an unhandled event,
a visible target, a matching gesture and admitted command execution.
Its target-visibility slot selects `0x00939AA0`.
The matcher at `0x0094DAB5..0x0094DAD2` accepts id `0x1E`
and a nonzero device wheel scalar after the modifier check in
`0x0094D8E0`. This explicit command route can operate while
keyboard focus is absent.

The gesture copies its signed scalar into argument `+0x60` at
`0x0094DBCB..0x0094DBE2`. The executed-event constructor
`0x00929100` copies that dword to event `+0x84` in the block
at `0x0092917C..0x00929187`.
Viewer input cell `0x01071F50` reaches `0x009713D0`. The unhandled
LineUpCommand branch calls viewer `+0x12C` once per positive
unit or `+0x120` once per negative unit
(`0x0097144F..0x009714E8`). The embedded viewer forwards those
slots through its current panel interface to `0x009B7E60` and
`0x009B7DA0`, respectively. `0x009B7B60` takes the normal binary32
24.0 constant at `0x0107F56C` when panel `+0x32C` mask `0x04`
is clear. With the constructor's clear flag retained
(`0x009B870B..0x009B8747`), the initial unit subtracts 24 for
positive input and adds 24 for negative input. The panel clamps
the finite request through `0x009B7D00`. The line methods clear
the flag after applying the step at `0x009B7DCA` and `0x009B7E8A`,
so uninterrupted subsequent units also use 24. Each unit corresponds
to one signed [native wheel quotient](../input/sqex-mouse-numeric-callback.md#signed-quotient-and-wheel-scalar-interpretation).
The step is in layout units.

The offset application queues ScrollChanged and does not request
a new focus or selection in this branch. The container refresh
can retain rows around the stored focused index. Its separate
focus-restoration index at `0x0096499D..0x009649B4` remains
negative when ListBox focus-within is clear, skipping the restore
call at `0x00965175`. This bounds a wheel slice over a realized
Button while focus is outside the list. The exact redraw and
already-focused-row reveal sequence remain UNKNOWN.

## Standard Emote List vertical arrows

MEASURED. The current [basis bar style chain](#selected-viewport-and-basis-bar)
selects `LIB_basis` and `SCB_basis` for the standard list.
In the selected `common/default.style` (353783 bytes, SHA-256
`632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0`),
the two end button style rows address only skin selection and offsets. The
[install method](sqwt-tab-scroll-text-parts.md#identity-and-method) decodes
the style in memory and the
[carrier identity](../input/sqwt-tab-header-selection.md#standard-emotelist-headers)
identifies the standard form and template.

STATIC. Successful part construction at `0x0098A5D0` constructs two
RepeatButtons through `0x009988C0` and retains them at ScrollBar
`+0x384` (up) and `+0x388` (down).
The call at `0x0098A822` reaches the vertical branch of `0x00989280`
with the current parts. Its part keys are `ScrollBar:UpButton` and
`ScrollBar:DownButton` at `0x01077728` and `0x0107773C`.
The branch gives both buttons the owning ScrollBar as explicit
CommandTarget at `0x00989572` and `0x0098962B` and requests
Focusable false at `0x00989583` and `0x0098963C`.

| Part | Command assignment | RoutedCommand initializer | Vertical Scroll type |
| --- | --- | --- | --- |
| Up | `0x00989519..0x0098951E` selects `0x0135F450` | `0x00F262C0`, `ScrollBar.LineUpCommand` | 5 at `0x00989C10` |
| Down | `0x009895D1..0x009895D6` selects `0x0135EF50` | `0x00F26140`, `ScrollBar.LineDownCommand` | 6 at `0x00989C73` |

STATIC. RepeatButton retains ButtonBase ClickMode 2 from `0x0097F26D`.
The [shared RepeatButton edges](sqwt-number-input-pointer-edit.md#short-primary-button-gesture)
use input cells `0x010798A8` and `0x010798AC`. An admitted left preview
down arms IsPressed. An eligible left preview up snapshots and clears it,
then raises Click via `0x0097F11E` for a set snapshot. MouseLeave can
clear the arm. The separate MouseRepeat cell `0x0107989C` reaches
`0x00998890` and needs a repeat report. INFERRED for an ordinary click
whose two preview edges reach the same enabled, hit-visible constructed
arrow with no preferred pointer, intervening leave or repeat report.

STATIC. The Click recipient `0x0097ECE0` resolves the explicit bar from
the arrow at `0x0097ED2E` and starts the command on its input interface
at `0x0097ED73`. This is the
[explicit command route](sqwt-command-parameter-consumer.md#target-and-route).
It can start without a current keyboard focus recipient. The press also
runs the [shared focus request](../input/sqwt-button-focus-recipient.md#when-the-recipient-is-something-else),
which can examine the ancestor chain of the nonfocusable arrow.

STATIC. When PreviewExecuted and Executed leave the command admitted,
bar input cell `0x01077968` reaches `0x009899C0`. It compares the
Command pointer at `0x00989A38` (up) or `0x00989A22` (down).
Constructor `0x00989210` places the type byte in ScrollEvent
`+0x20` at `0x00989252`, using descriptor `0x0135EE04`
(id `0x37`). The event starts on that same bar at `0x00989C2C`
or `0x00989C8F`. The command identity and type byte carry the direction.

The vertical bar factory attaches this descriptor to the viewer's
callback at `0x009725B7..0x009725DB`. The constructor supplies
`0x009701C0` as that callback at `0x00973429..0x00973445`.
The event reaches the bar's local handler store through `0x00966B20`,
`0x00938BA0` and `0x0092D060`. With the current vertical bar as
source, the callback uses table `0x009702FC`. Its type 5 and 6 cells
`0x0097030C` and `0x00970310` point to `0x009702A3` and `0x009702B5`,
which call viewer `+0x12C` (up) or `+0x120` (down) and mark
the event handled. The bar sees handled at `0x00989C32` or
`0x00989C95` and skips its own Value/SmallChange fallback.

Those slots drive the [shared panel step](#ordinary-wheel-admission-and-step)
at `0x009B7E60` (subtract) and `0x009B7DA0` (add).
With the panel's normal step flag clear, `0x009B7B60` loads
24.0 layout units. The admitted step adds or subtracts 24 from the
current vertical offset, clamps it to the finite viewport's scrollable
range through `0x009B7D00`, and stores a changed offset at
panel interface `+0x1C` at `0x009B7D77`.
INFERRED for the joined current standard list, bar and arrow.
The focused-row reveal after a press remains a separate path.

### Primary hold reports

STATIC. The selected Rapture update calls the current mouse provider at
`0x004B3D40`, copies its report and reaches the MainModule feed at
`0x004B3DCC`. The [gated device update and RepeatCounter](../input/sqex-mouse-numeric-callback.md#repeatcounter-output)
advance the primary bit's byte once per admitted sample. From zero after a
released sample, an uninterrupted held bit crosses threshold 8 on sample
9. That call emits bit 1 and puts the byte back at 7, so subsequent holds
emit on samples 11, 13 and so on. A released sample clears the byte.
The samples have no established wall-clock interval.

STATIC. The [current provider](../input/sqwt-rapture-mouse-device.md#concrete-stored-state-virtual-methods)
returns the repeat mask through slot `+0x1C` at `0x0091A795`.
The producer tests each present bit at `0x0091AAD6`, requests
PreviewMouseRepeat at `0x0091AB1F` and, on a non-null returned target,
routes MouseRepeat to that target at `0x0091AB3D`. On a retained
RepeatButton, `0x00998890` checks the handled byte and exact mask 1.
The admitted call at `0x009988B2` routes Click descriptor `0x0135E624`
through `0x009987C0`, independently of the release's IsPressed snapshot.
The same current vertical arrow Click route then requests the line
step above. INFERRED for a current stock arrow selected under these
conditions. Active window sampling, preview admission, routed recipient
and subsequent release delivery remain conditions. The instruction
listings were checked against the section-mapped PE bytes.

## Panel axis and local stacking requests

The panel constructor initializes `Orientation` storage at panel `+0x304`
from byte `1` at `0x009B86EE`, through helper `0x009B87F0`. The helper
reads the supplied byte at `0x009B87FE` and writes it at `0x009B8811`.
Setter `0x009B7F60` joins the same storage to descriptor `0x013624E4`.
Initializer `0x00F29BA0` names that descriptor `Orientation` from string
`0x0107F578`. STATIC. This is a constructor input and storage observation,
not a universal effective default or an enum text mapping.

The panel's primary vftable has arrange slot `54` equal to `0x009B81B0`
and measure slot `55` equal to `0x009B7FD0`. Both branch on byte `+0x304`.
Zero selects width-axis arithmetic and nonzero selects height-axis arithmetic.
The child desired-size components are `+0x128` for width and `+0x12C` for
height, also described in the
[Track request evidence](sqwt-track-rectangle-requests.md#scrollbar-measure-and-track-request).
Thus the constructor's byte `1` selects vertical arithmetic in these consumers.
STATIC for the branches and component reads, INFERRED for the vertical
designation.

The measure accumulators start at zero. In the height-axis branch at
`0x009B80C5`, the height accumulator adds child desired heights. For ordinary
finite inputs, the width accumulator is raised only by a greater child width.
When panel `+0x2F8` is nonzero, calls through the `+0x300`
interface can replace an accumulated result component. STATIC. The local sum
does not by itself define the final measure result in that case.

Arrange seeds both cursors to zero at `0x009B81DB..0x009B81E1`. For
unchanged nonzero `Orientation`, it requests available width and child desired
height, then advances the height cursor by a fresh read of child `+0x12C`
at `0x009B830B..0x009B831D`. There is no independent fixed-gap addend in
this increment or the measure height accumulation. STATIC. `Orientation` is
reread after the child arrange request, so axis stability is a condition of
the vertical stacking interpretation.

Before each admitted child's request, arrange calls `0x00995A90` at
`0x009B826D`. The helper looks up the child in a thread-local context table
at `+0x2154`, returns a found entry's float at `+0x10`, and returns zero
at `0x00995B09` when absent. For ordinary finite inputs, a nonzero return
replaces the selected cursor and either signed zero leaves it unchanged.
The comparisons at `0x009B8294` and `0x009B82B5` use double zero at
`0x00F62F70`. They also select replacement for infinity or unordered status.
A NaN can reach the cursor if execution proceeds with unordered status.
Exception-mask state and actual NaN execution remain UNKNOWN. STATIC for the
comparison and lookup paths.

For ordinary finite inputs, an unchanged nonzero axis and absent or zero
overrides, local arrange requests therefore begin at `y=0` and advance in
child desired-height steps without an independent panel gap. INFERRED. Child
desired sizes can already include other layout effects and are reread after
the request. Painted-content gaps, override producers, later axis writes,
effective `TabPanel` placement and all runtime outcomes remain UNKNOWN.
The measure cross-axis comparison at `0x009B80DD` skips replacement for
unordered status, so its finite rule is not an unrestricted mathematical
maximum over arbitrary nonfinite inputs.

## Finite visible-range predicate and Search qualification

STATIC. The container pass `0x00964940` first prepares its retained data
through the `+0x47C` mask-1 and mask-2 branches. It then requires nonzero
viewport height `+0x474` and a nonnull generator at `+0x368`
(`0x00964940..0x009649C0`). The following finite rule additionally assumes
unchanged bound rows, positive finite cached row extents, a finite current
offset and viewport height, and ordinary nonoverflowing index arithmetic.
It does not define zero-size or nonfinite layout behavior.

Let N be the bound pair count from `[+0x3B4,+0x3B8)`, stride 8, V the
current offset `+0x470`, H the viewport height `+0x474`, and F the stored
SqwtFocusedIndex at `+0x388`. Each pair's second dword selects a cached
extent in `[+0x3C4,+0x3C8)`. The generation walk accumulates those extents
in original row order. S is a row's accumulated start and E is S plus its
current cached extent (`0x00964C2F..0x00964C96`). This is not an interval
computed by dividing V by a fixed declared Button height.

With `+0x47C` mask 4 set, a row passes the range test if any of these holds:

- Its original index is 0 or N-1 (`0x00964C9C..0x00964CA9`).
- Its original index lies in F-1 through F+1, inclusive
  (`0x00964CAB..0x00964CBB`).
- E is at least V and S is at most V+H
  (`0x00964CBD..0x00964CF3`).

The disjoint first/last/focus exemptions mean the retained set need not be
one contiguous visible interval. The geometric comparisons skip only when
E is strictly less than V or V+H is strictly less than S. A row touching
either viewport edge is eligible. The x87 status tests at `0x00964CCD`
and `0x00964CEA` establish these finite boundaries. This is one neighboring
index on each side of the stored focus, not a general extra row on each
side of the viewport.

The pass reads F unconditionally at `0x009649CE..0x009649D4`. The earlier
IsKeyboardFocusWithin test at `0x0096499D` only controls a separate saved
index for the later focus-restoration tail. A nonfocused list therefore
does not lose the range exemptions around its retained F merely because
that focus-within bit is clear.

The preceding release walk uses the same first/last/focus exemptions and
finite geometric bounds. On an ordinary offscreen retained row, it calls
`0x00813050` on the retained pointer and zeros both dwords of its realized
pair (`0x00964AF1..0x00964B46`). The later generation walk skips that row
at `0x009650A9`. Admitted nonnull bound rows can obtain a generated or
reused container and retain their original index and accumulated start
through `0x00995E90/0x00995ED0`. These paths manage realized containers,
not a smaller maker count or newly numbered result records. With mask 4
clear, the generation range test is bypassed at `0x00964C9A`. These shown
predicates supply no fixed row-count cutoff.

STATIC. ItemsControl construction sets mask 4 in `0x00963B7F..0x00963BA2`.
The ListBox primary property-change cell `0x0107222C` selects `0x00960410`.
After its base call, this handler requires event `+0x78` mask 2 and descriptor
`+0x70 == 0x0135FBD8`, SqwtDesignData.StringValue2. It reads through
`0x0095EE10`, converts the returned string with `0x00988F90`, and changes
mask 4 only if the read returned exactly 1
(`0x00960459..0x009604BD`). The converted Boolean supplies that bit.

MEASURED. The standard Search result and player-information ListBoxes have
no local SqwtDesignData.StringValue2 declaration. Their selected trigger-only
ListBox template has no Setter or visual root. Their LIB_basis style has
only Background, RightDownSpace, HorizontalScrollBar and VerticalScrollBar
part references (`common/default.style` lines 5726-5731). The result-row
TextBlock_Comment separately declares StringValue2 False. That is a property
on the TextBlock, not a declaration on either ListBox. The
[Search scroll surface](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/search-recruitment-native-boundaries.md#search-result-scroll-surface)
pins the selected forms and template, while the style identity is recorded
in [scrollbar geometry](#offset-application-and-scrollbar-geometry).

### StringValue2 default and receiver qualification

STATIC. The [qualified property lookup](sqwt-qualified-property-lookup.md#explicit-full-key-fallback)
registers StringValue2 by its complete key. Read `0x0095EE10` requires an
existing context `+0x21B0` register, a matching complete hash at register
`+0x1C`, and incoming flag other than 1 (`0x0095EE8B..0x0095EE9A`).
It passes the original receiver to register virtual `+4`, then calls
`0x00911020` on the returned proxy with the register's suffix descriptor
at `+0x28` (`0x0095EE9C..0x0095EEB6`). A failed read does not change the
ListBox mask in the consumer above.

The string register vftable `0x0107857C` selects owner lookup `0x009600E0`
at `+4` and proxy factory `0x00993650 -> 0x009932A0` at `+8`.
Lookup keys the register's map by the exact supplied receiver. A miss creates
and inserts a proxy for that receiver, while a hit returns that entry's proxy
(`0x009600E4..0x00960177`). Factory `0x009932A0` passes the same receiver,
register descriptor `+0x10`, class metadata `+0x94` and default string
`+0x40` to constructor `0x0095F990`. The constructor stores the owner at
proxy `+0x2C` and the property descriptor at `+0x30`
(`0x0095FA03..0x0095FA19`).

The StringValue2 register call at `0x00991FB1` supplies empty Utf8String
`0x01266B10`, copied into register `+0x40` by `0x00992F2E..0x00992F44`.
Proxy construction copies that default through `0x0095DA80` and does not
call its owner notification thunk. Its selected getter `0x0095E690`
returns the stored string, or the same empty string for a null holder, with
success 1 when its index argument is zero. It returns failure for nonzero
indices. The getter prehook at proxy virtual `+0x30` selects no-op
`0x00910B40`. Default creation or this read is not a property-change event.
The Boolean converter `0x00988F90` compares against literal True at
`0x010772F4`. Empty string therefore converts to false. The constructor's
enabled mask is distinct from the attached property's empty default.

Class metadata initializer `0x00F270B0` supplies `0x0135FBFC` with getter
`0x0095E690` and setter `0x0095F6B0`. The descriptor's separate
`+0x18 = 0x500` write at `0x00F27099` supplies the holder and notification
flags, not the metadata field cleared at `0x0098B299`. Setter
`0x0095F6B0` uses notification thunk `0x0095D890`. Notification builder
`0x0095DCE0 -> 0x00590380` copies those descriptor flags into event `+0x74`
unless holder mask 8 selects a separate override. The shown construction
clears that mask. These flags do not satisfy the base handler's `+0x74`
mask-1 branch at `0x0092DF2E`. The thunk loads stored owner `+0x2C` and
tail-calls its primary virtual `+0x18`. It does not substitute an ancestor
or a containing ListBox as receiver.

For the Search row's TextBlock_Comment, this routes the StringValue2 change
to TextBlock handler `0x00934B60`. Its matching branch reads that TextBlock's
value and changes mask `0x20` at TextBlock `+0x350` and, when nonnull,
its retained text object `+0x340` (`0x00934BB3..0x00934C2E`). It does not
perform the ListBox `+0x47C` write. Separate listeners or explicit later
assignments are not established by this receiver-local route.

INFERRED. Fresh construction followed by the checked Search declarations
and only the default proxy creation/read above leaves mask 4 enabled. The
row comment's False declaration does not by itself disable that mask.
A real matching notification addressed to the ListBox can change it, including
a successful empty-string read converting to false. Synthesizing that
notification merely because the attached default exists would therefore
change the constructor state without the shown producer. The remaining
current-instance qualification is a later explicit assignment, binding or
other writer to that same ListBox, not the comment's receiver-local default.
Current measured row extents, focus, container lifetime and original runtime
remain UNKNOWN. The finite range rule remains conditional on its retained
inputs and the enabled mask. No original client ran.

## Reproduction

Select the identified executable in an analyzed Ghidra project. Focused
commands through `ghidra-cli` include:

```sh
ghidra disasm 0x0096D980 -n 250 --json
ghidra disasm 0x0096D140 -n 60 --json
ghidra disasm 0x00963540 -n 18 --json
ghidra disasm 0x0096DB8E -n 12 --json
ghidra disasm 0x009733BE -n 25 --json
ghidra disasm 0x00971FD1 -n 41 --json
ghidra disasm 0x00934A50 -n 45 --json
ghidra disasm 0x0099D0A0 -n 50 --json
ghidra disasm 0x00970DF0 -n 35 --json
ghidra disasm 0x0096320F -n 35 --json
ghidra disasm 0x009632DD -n 27 --json
ghidra disasm 0x009624EC -n 9 --json
ghidra disasm 0x00962567 -n 20 --json
ghidra disasm 0x00961EEF -n 65 --json
ghidra disasm 0x009B7D00 -n 49 --json
ghidra disasm 0x0091B7B0 -n 8 --json
ghidra disasm 0x00551DB6 -n 6 --json
ghidra disasm 0x0092121F -n 17 --json
ghidra disasm 0x009641E0 -n 64 --json
ghidra disasm 0x00964C82 -n 45 --json
ghidra disasm 0x0096499D -n 19 --json
ghidra disasm 0x00960459 -n 33 --json
ghidra disasm 0x0095EE8B -n 20 --json
ghidra disasm 0x009600E0 -n 65 --json
ghidra disasm 0x0095D890 -n 4 --json
ghidra disasm 0x00F270B0 -n 12 --json
ghidra disasm 0x00934BB3 -n 33 --json
ghidra disasm 0x00964466 -n 9 --json
ghidra disasm 0x0096453D -n 9 --json
ghidra disasm 0x0092C2B0 -n 24 --json
ghidra disasm 0x0092B4B0 -n 31 --json
ghidra disasm 0x0097105A -n 9 --json
ghidra disasm 0x00970E50 -n 40 --json
ghidra disasm 0x009C29A0 -n 41 --json
ghidra disasm 0x009C2C50 -n 19 --json
ghidra disasm 0x0096D1A1 -n 9 --json
ghidra disasm 0x00971F1C -n 73 --json
ghidra disasm 0x00964C82 -n 44 --json
ghidra disasm 0x009B8660 -n 86 --json
ghidra disasm 0x009B7FD0 -n 150 --json
ghidra disasm 0x009B81B0 -n 120 --json
ghidra disasm 0x00995A90 -n 44 --json
ghidra disasm 0x00F23D50 -n 5 --json
ghidra disasm 0x009108E0 -n 30 --json
```

Use the setter and initializer addresses in the property table for the other
joins. Read referenced RTTI, strings and constants from their PE sections,
following the pointer recipe above. For the keyboard path compare row keys
1013 and 1031 by the linked definition and check the input and primary
table cells against the pinned PE. For the standard row press, compare the
installed form and template lines cited above. Follow the container argument
with `ghidra disasm 0x00964EA2 -n 8 --json` and
`ghidra disasm 0x0096060A -n 8 --json`. Follow the Setter target with
`ghidra disasm 0x0094F220 -n 42 --json` and check the terminal owner's
store at `0x00949359`. For the press-to-key boundary, compare the focus
and anchor writes at `0x0091E75C` and `0x0091B949` to the next key's
route reads and match at `0x0091EEF4..0x0091F115` and to the list's
membership lookup at `0x009642CF`. Compare the cited instructions and data
with the identified executable. Keep raw output, executable bytes and Ghidra
project state outside the tracked tree.

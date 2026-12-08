# Sqwt TabItem header selection

This page traces how a left release over a tab header changes the
`TabControl` selection, what happens before the form is told, how
`UILuaCommands.TabChanged` reaches the script entry, how `TabPanel` places the
headers and how the native tab commands step. It uses `StatusWidget`
(`TabControl_Status`) and `ItemListWidget` (`TabControl_ItemList`) as the
checked forms, plus the standard EmoteList header join. The findings are
static and measured.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All native addresses are VA. Ghidra CLI decompilation and cross
references located the bodies. `llvm-objdump` disassembly and file backed PE
reads checked them. Class tables come from
`config/ffxivgame.vtable_slots.jsonl` (RVA plus base). Markup is from an
installed client under `client/sqwt/widget/`, decoded in memory with
`xivl-tools:tools/blowfish.py` (the key is the full file name with its suffix
and an 8 byte header is skipped). Markup sizes and hashes are those of the raw
installed files.

Tiers are STATIC (read from instructions or data), MEASURED (read from decoded
markup), INFERRED (a stated join) and UNKNOWN. A STATIC chain is not a live
result.

E is a complete element and I = E+`0xB4` is its input interface, as on the
[pointer route](sqwt-pointer-route.md) page.

## Findings owned elsewhere

| Subject | Home |
| --- | --- |
| Pointer route order, hit order, modal and window input gates, disabled rule, ListBox release, SqwtSkinStatus | [Pointer route](sqwt-pointer-route.md) |
| TabControl template, add rules, class tables, part keys and skin slot order | [Tab, scroll and text parts](../resource/sqwt-tab-scroll-text-parts.md) |
| IsHitTestVisible and the hit walk, subscription gate, script entry, command debounce, priority and nesting gate | [CommandParameter consumer](../resource/sqwt-command-parameter-consumer.md) |
| EventTrigger SourceType class path test | [NumberInputBox pointer edit](../resource/sqwt-number-input-pointer-edit.md#conditional-hand-in-command-delivery) |
| ListBox embedded VirtualizingStackPanel | [ListBox constructed parts](../resource/sqwt-listbox-constructed-parts.md) |
| Native tab command binding rows | `xivl-client-data:docs/tab-control-binding-rows.md` |
| Script registrations and TabChanged reactions | `xivl-client-scripts:docs/tab-changed-widget-reactions.md` |

## Input slots

STATIC. Each cell is an input interface table entry.

| Class | Input table | 13 | 43 PreviewMouseLeftButtonDown | 44 PreviewMouseLeftButtonUp | 58 GotKeyboardFocus | 65 Executed |
| --- | --- | --- | --- | --- | --- | --- |
| TabControl | `0x0108152C` | `0x0096EA60` | `0x0092EB90` | `0x0096ED00` | `0x009640B0` | `0x009BB520` |
| TabPanel | `0x01081954` | `0x0096EA60` | `0x0092EB90` | `0x0096ED00` | `0x009640B0` | `0x0096ED40` |
| TabItem | `0x01080D44` | `0x00935380` | `0x0092EB90` | `0x00939E90` | `0x009BAD20` | `0x0092D1F0` |

- `TabItem` selects nothing on press or release. Slot 43 is the
  FrameworkElement down handler. Slot 44 `0x00939E90` is a drag end handler.
- TabItem GotKeyboardFocus `0x009BAD20` runs the base handler. When the
  element compared through global `0x01356FCC` is the item and `0x009A5F50`
  returns 1, it sends a move focus request with byte 9 to the input interface
  of the content element at E+`0x10DC`. It writes no selection.
- Selector GotKeyboardFocus `0x009640B0` writes SqwtFocusedIndex and does not
  write SelectedIndex.
- `TabControl` derives from `Selector` and not from `ListBox`. `0x0096ED00` is
  the Selector family slot that both `TabControl` and `TabPanel` carry.

## Release to SelectedIndex

STATIC. `0x0096ED00..0x0096ED3B` (range `0x0096ED00` to `0x0096ED3C`, end
exclusive, SHA-256
`53fd6cfb2d741148a20e714358e671a414c76ddb515e3c7dfe63c4fbc5b94316`) runs its
base call and returns if the event is handled. Otherwise it resolves the index
of the event source through `0x00960DE0` and, for a nonnegative index, calls
`0x0096EC00(index, 0, 1)` on E. It tests no pressed state, no matching press
and no focus. A press elsewhere followed by a release over a header selects
that header.

STATIC. For XML tab items ItemsSource is null, so `0x00960DE0` asks the item
container generator.

- The TabControl constructor `0x009BC270` installs
  `TabControlItemContainerGenerator`, vtable `0x01081274`.
- Slot 4 `0x009C3A30` is index from container. It walks the children of the
  generator's panel and returns the index of the child that is the source or
  contains it (`0x00929800`), or -1. Slot 3 `0x009C39F0` is container from
  index.
- TabControl primary cell `0x01081760` selects `0x009BC1A0`. It finds the
  `TabPanel` through `0x009BB980` and writes TabControl ItemsPanel with the
  TabPanel's panel (TabPanel E+`0x35C`) through `0x00963540`.
- In property callback `0x00963140`, jump table `0x00963358` sends
  ItemsPanel (index 1) to `0x00963179`. That arm calls generator slot 9
  (set panel, `0x009C3BD0`) at `0x009631BB..0x009631D1`.
- The generator constructor `0x009C3B70` sets its panel at `+0x08` to null.
  While it is null, the add routine `0x009C3EA0` (slot 6 of the base generator,
  reached from the TabControl override `0x009BB400`) stores the item in a list
  that the generator holds at `+0x10`.
- `0x009C3BD0` has two arms. With a null old panel it moves the held list into
  the new panel. When one panel replaces another it moves the children of the
  old panel to the new one. The TabControl constructor does not call ItemsPanel
  writer `0x00963540`. Among TabControl functions only `0x009BC1A0` and the
  destructor `0x009BB7D0` reference it. So the first assignment takes the held
  list arm, which carries every item added before it into the TabPanel panel.
  An item added after it goes into that panel through the other arm of
  `0x009C3EA0`.

So the index of a hit header is its position among the items of the tab strip
panel.

UNKNOWN. Whether a release inside the selected content resolves to -1 or to
the selected index. The content element is a child of the
SelectedContentPanel. The missing step is the child walk of a `TabItem`. The
selected index cannot change either way. Only whether TabControl raises
Selection depends on it.

STATIC. `TabPanel` is a `ListBox` over the same panel and carries the same
release handler. The preview route runs root first, so TabControl acts first
and TabPanel then writes its own SelectedIndex with the same index.
TabPanel's SelectionChanged has the TabPanel as source. The TabControl
selection handler ignores it, and the markup trigger below rejects it by
SourceType. A TabPanel index left behind by a key or script change cannot
leave a wrong header selected, because a TabPanel change only deselects an
item other than the one just clicked.

## Hit and focus admission

STATIC. The route gates are the ordinary ones: window hit order, modal block,
`SqwtIsEnableInput`, the disabled pre-handled rule and Visibility. The release
handler reads only the handled byte.

STATIC. The TabPanel constructor `0x009BCFC0` sets its own IsHitTestVisible
to false (call to `0x0093C300` at `0x009BD0F1`). That a local false does not
prune descendants is on the
[CommandParameter consumer](../resource/sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query)
page, so the headers stay hit testable.

STATIC. The selection path reads no focus. When keyboard focus is already
within the TabControl, the selection handler below moves it after the change.

MEASURED. The two forms declare `Focusable="False"` on each `TabItem` of
`TabControl_Status` and `TabControl_ItemList`. These two forms, their two
templates and the `TBI_basis_header` style rows declare no HitMargin.

UNKNOWN. How HitMargin shapes a hit in general. The missing step is the
rectangle shaping body. The statements above also apply only once a point is
inside a header rectangle, and [header width](#header-placement) is not
closed.

## Standard EmoteList headers

MEASURED. The standard `widget/EmoteListWidget.form` declares
`TabControl_List` at line 14 with style `TBC_basis`. Its three direct XML
items, in declarations at lines 15, 18 and 130, are `TabItem_EmoteList`,
`TabItem_Marking` and `TabItem_Signal`. Each declares `Focusable=False`,
`MinWidth=64` and style `TBI_basis`. Their contents begin with the
`ListBox_EmoteList`, `ListBox_Marking` and `ListBox_Signal` controls at
lines 16, 19 and 131. The selected TabControl and TabItems have no explicit
template, ItemsSource, or HitMargin. The `EmoteListWidget.tpl` and
`WINBasisWithTitle.tpl` imports declare no `UILuaCommands.TabChanged` trigger.
The form has no such trigger either.

MEASURED. `common/default.style` declares the `TBI_basis`
`Background_Header` Button at lines 2594 to 2596. Its `TBC_basis` lines
5427 to 5432 supply the panel and selected-content backgrounds and the
left and right Buttons.

INFERRED. When the ordinary header route is admitted on this window, the
same unhandled left-release through `0x0096ED00` and the XML container
lookup take the EmoteList header's item index. A change uses the native
selected-content swap through `0x009BBB00`. The join assumes that the
constructed TabPanel retains the three direct XML items in declaration
order and that the pointer hits one of the arranged headers. The form
declares the width floor. The final measured widths and exact header
paint offsets remain UNKNOWN. This join covers the standard form and
leaves the SD form, the tab-strip Buttons and keyboard routing open.

| Raw input under `client/sqwt` | Bytes | SHA-256 |
| --- | ---: | --- |
| `widget/EmoteListWidget.form` | 20662 | `6afb94c14ebb285e179c2c4760d2e46ca2829a05037d38b01bd8aa765dae9eb4` |
| `widget/EmoteListWidget.tpl` | 2959 | `cdbde81731e5ca444cc0ab6145e5380f4a01916142d90f47f20564ed588e1504` |
| `common/WINBasisWithTitle.tpl` | 7175 | `636d5dd7dbdb0b9d12b08cea875ee0bde729a1e9de9c1cd58eea2d7f66d06daa` |
| `common/default.style` | 353783 | `632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0` |

## Write order and content swap

STATIC.

1. `0x0096EC00` writes SelectedIndex at E+`0x480` through setter
   `0x00926E80`, which skips an equal value. For an index other than -1 it
   then raises Selection (`0x0135B518`).
2. During the write, change callback `0x0096F440` runs. Jump table
   `0x0096F5B0` sends SelectedIndex (index 0) to `0x0096F489`, which needs a
   nonnull ItemsPanel and calls `0x0096F080`.
3. `0x0096F080` deselects the old container (`0x00961480(old, 0)`), selects
   the new one (`0x00961480(new, 1)`) and raises SelectionChanged
   (`0x0135B5CC`, id `3C`). So SelectionChanged precedes Selection on a
   click that changes the index.
4. TabControl input slot 13 `0x0096EA60` tests event id `0x3C`. For that id it
   calls primary `+0x11C`, which is `0x009BBB00` in vtable `0x01081654`,
   before it calls `0x00938BA0`, the base delivery that runs the style and
   template triggers.
5. `0x009BBB00` (range `0x009BBB00` to `0x009BBD06`, end exclusive, SHA-256
   `c828ac518bf8f413bcb9aa4f8153e9aa16f8c8596346843a927edc373659faf6`) acts
   only when the event source is the TabControl itself. Removed items get
   IsSelected false. Each added item gets IsSelected true, its content element
   is appended to the SelectedContentPanel when needed and set Visible (2).
   The content element recorded from the removed items is then set Hidden
   (1).
6. Inside step 5, when keyboard focus was within the TabControl, focus is
   requested on the added item if its input interface slot 1 returns true and
   on its content element otherwise.

The content has therefore swapped before the markup trigger tells the script.

A click on the already selected header changes no index. It raises no
SelectionChanged and so no TabChanged, only Selection. A SelectedIndex write
by script or by a tab command uses the same change callback, so it raises
SelectionChanged too. For a write made inside another command callback, the
published
[priority and nesting gate](../resource/sqwt-command-parameter-consumer.md#event-release-and-pending-replay)
still applies to delivery.

## TabChanged

MEASURED. `Style_TabControl` in `StatusWidget.tpl` (lines 51 to 57) and in
`ItemListWidget.tpl` (lines 143 to 149) declares one EventTrigger with
RoutedEvent `SelectionChanged` and SourceType `TabControl`. Its only action
is `ExecuteCommandAction` with Command `UILuaCommands.TabChanged`. It declares
no CommandParameter, property name or target. `TabControl_Status` in
`StatusWidget.form` (line 21) and `TabControl_ItemList` in
`ItemListWidget.form` (line 62) use that style.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `StatusWidget.tpl` | 8751 | `629177f7374ffd4ec03976821363ee4590d76d59f29b08604750fd563c9583d3` |
| `ItemListWidget.tpl` | 16943 | `ba8b86dbf36558e6086721524833d17528be08b11bf72c062d0b76fd318de7d5` |
| `StatusWidget.form` | 56733 | `a0a3640013eddac265e3b4abc16d90c39e15a0d09917fa66e99db24f87e04302` |
| `ItemListWidget.form` | 49304 | `65a8c82bc93664231778fe1b704b27254e03a759f4ec37fa23e6ae2f516a46be` |

STATIC. SourceType is the published dot component class path test on the event
source, so a ListBox or TabPanel source does not pass `TabControl`.

INFERRED. This joins the MEASURED declaration above, the published native
delivery contract and the subscription that the scripts register. The
command record is kind 0 and its source and target are the TabControl. With
the numeric priority 5 subscription that the scripts register, the
[script entry](../resource/sqwt-command-parameter-consumer.md#script-entry) is
`_onUICommandEvent(nil, <TabControl name>, "UILuaCommands.TabChanged")` with
no further values. TabChanged is not one of the six commands of the
[generic command debounce](../resource/sqwt-command-parameter-consumer.md#generic-command-debounce).
The [subscription gate](../resource/sqwt-command-parameter-consumer.md#subscription-gate)
and the entry and form gates remain conditions for delivery.

The script side from `_onUICommandEvent` onward is owned by
`xivl-client-scripts:docs/tab-changed-widget-reactions.md`.

## Selected header status and skin

STATIC. Container selection `0x00961480` calls `0x00929980` on the `TabItem`,
which sets E+`0x2A0` bit 0 and recomputes SqwtSkinStatus. The TabItem
constructor sets bit 1, and `0x0092A5F0` sets bit 4 when skin slot 5
(SkinReserved) is defined. Applying the published
[status table](sqwt-pointer-route.md#sqwtskinstatus), with the disabled and
request 5 rows not in force:

| Header state | Status |
| --- | ---: |
| Selected, bit 4 set and IsMouseOver | 5 |
| Selected otherwise | 1 |
| Unselected under the pointer, no earlier row matching | 4 |
| Otherwise | 0 |

An earlier row of the published table (keyboard focus within with bit 3, or
anchor within) can replace the last two values.

INFERRED. Status N draws skin slot N, so a selected header shows SkinActive,
a selected header under the pointer shows SkinReserved, and an unselected one
under the pointer shows SkinHover. The missing step is the TabItem peer read
that picks the skin row from the status value.

UNKNOWN. Whether the font colour and content offset of the picked row reach
the header text child. The missing step is that property delivery, which is
separate from the row pick. Also UNKNOWN is whether `Skin="NULL"` on
SkinReserved sets bit 4.

## Header placement

STATIC. The TabPanel constructor writes HorizontalScrollBarVisibility 1
(Disabled) through `0x0096D7C0` and Orientation 0 through `0x0096D820`
(`0x009BD0BF..0x009BD0E4`). ListBox callback `0x0096D710` (range `0x0096D710`
to `0x0096D74B`, end exclusive, SHA-256
`6423181ec47c2b8a868544f7e4c2be8089d1f296aef3625ca1ed5c07f695b617`) acts on
property index 2 and copies the byte at E+`0x4AC` to the embedded panel, where
it is stored at panel `+0x304`.

STATIC. The TabPanel TabStripPlacement callback `0x009BCE90` sets Orientation
1 for values 0 and 2 and Orientation 0 for any other value. The stored default
is 1, which gives the horizontal strip.

STATIC. VirtualizingStackPanel arrange `0x009B81B0` with `+0x304` equal to 0
(range `0x009B81B0` to `0x009B8360`, end exclusive, SHA-256
`29f099f1a61b70a1b53509fa8e92645890439845229e199af5b5550d51ebcf3f`):

- The x cursor starts at 0 and moves left to right.
- A child whose Visibility is Collapsed (0) is skipped. A Hidden child keeps
  its slot.
- Each other child gets the cursor x, its desired width at `+0x128` and the
  final height. The cursor then advances by that desired width. The panel adds
  no gap.
- A nonzero per child value from `0x00995A90` replaces the cursor x. It is
  zero when absent.
- The walked list comes from `0x00995F70`. It builds a list from the child
  walk of the panel, caches it at panel `+0x2F4` and calls `0x00995F10`, which
  reads no key and passes the cached list to sort routine `0x00996AE0`. For at
  most 32 entries that routine runs insertion sort `0x00996230`. The sort calls
  key getter `0x00995A00` once for each of two elements (for example at
  `0x00996269` and `0x00996271`), compares the two results and moves an element
  ahead only when its key is strictly less, so equal keys keep their built
  order.
- The getter reads a per thread map at `+0x2148` and returns 0 for an absent
  element. The only writer found for that map is `0x00995E90`, whose one cross
  reference is `0x00964F6A` in `0x00964940`. That call passes a generated
  container and its loop index. The loop is bounded by the vector of 8 byte
  records at `+0x3B4`, the vector that `0x00960DE0` searches when ItemsSource
  is set.

Measure `0x009B7FD0` sums child desired widths and takes the maximum height.

INFERRED. The headers of the two checked forms are placed in item order. This
assumes that no sort key is stored for their XML TabItems and that the child
walk follows item order. The missing step is whether anything stores a key for
XML TabItems. The only writer found is in `0x00964940`, and whether that loop
runs for these items is not traced.

UNKNOWN. How the desired width of a header is composed from the header
presenter of the HeaderedContentControl template (built at `0x0096CA50`),
insets, margins and text. This is needed for pixel header rectangles and for
deciding which header a screen point hits. Overflow arrow behavior and a non
default TabStripPlacement are also not traced.

## Tab command step

STATIC. TabControl Executed `0x009BB520` first runs the Selector handler
`0x0096ED40` and returns if the event is then handled. For NextTabItem
(descriptor `0x013629B0`) it starts at SelectedIndex plus 1. For
PreviousTabItem (`0x01362A50`) it starts at SelectedIndex minus 1. It walks in
that direction to the first `TabItem` whose Visibility is Visible (2) and
selects it with `0x0096EC00(index, 0, 1)`. With no such item it selects
nothing. It does not wrap at either end. In each of these two arms it sets the
handled byte.

UNKNOWN. Which control receives a tab command, including from the item list
form. The missing step is the command target resolution from the bound key or
pad input, as noted in `xivl-client-data:docs/tab-control-binding-rows.md`.
The no wrap rule is a fact about this native handler only. It does not show
what the item list does on a tab key press.

## Open items

| Item | Tier | Missing step |
| --- | --- | --- |
| Which header a screen point hits, and header rectangles | UNKNOWN | Header desired width composition |
| Selected and selected hover header skin | INFERRED | TabItem peer row pick from the status value |
| Header text colour and content offset | UNKNOWN | Delivery of the picked row to the header text child |
| NULL SkinReserved and bit 4 | UNKNOWN | The `0x0092A5F0` entry for a NULL skin |
| Item order for the checked forms | INFERRED | Whether anything stores a sort key for XML TabItems (the only writer found is in `0x00964940`) |
| ItemListWidget reaction when another widget held keyboard focus | INFERRED | The [unproved links of the focus query chain](sqwt-press-focus-script-query.md#strict-link-count) |
| Recipient of a tab key or pad command | UNKNOWN | Command target resolution |
| Release inside selected content | UNKNOWN | TabItem child walk |

For the ItemListWidget item, the
[header press chain](sqwt-press-focus-script-query.md#header-press-chain) rates
the press focus request and the script query. The element that receives the
focus stays UNKNOWN. The native tab switch does not depend on it.

## Reproduction

Read the pinned PE at the listed table addresses and confirm each slot value.
Hash each half open range through the file backed sections. Disassemble the
ranges with `llvm-objdump` and check the handled test and call in
`0x0096ED00`, the two jump table arms, the event id test and call order in
`0x0096EA60`, the Visibility writes in `0x009BBB00`, the two constructor
writes at `0x009BD0BF..0x009BD0E4` and both step loops in `0x009BB520`. Check
the null panel arms of `0x009C3EA0` and `0x009C3BD0`, the strictly less test in
`0x00996230` and the map offset in `0x00995A00` and `0x00995E90`. Decode the
four markup files in memory and confirm the cited lines. Retail bytes and
decoded markup stay outside the repository.

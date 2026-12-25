# Sqwt virtualizing items and container generators

A list bound through `ItemsSource` measures one probe container, assumes that
extent for every row, and creates containers only for the rows a range test
admits. Released containers go to a pool and are reused last in, first out.
Any source change rebinds the containers by row index. A list without
`ItemsSource` does not virtualize. Its items are ordinary panel children in add
order.

`VirtualizingPanel` itself only adds the `ItemContainerGenerator` property.
`ItemsControl` owns the realisation pass, and `VirtualizingStackPanel` supplies
the stacking and the scroll interface.

## Input and method

| Field | Value |
|---|---|
| Binary | `ffxivgame.exe` |
| Client | FINAL FANTASY XIV 1.23b, build `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| PE image base | `0x00400000` |
| Tool | Capstone x86 32-bit disassembly over the section-mapped PE, with RTTI and vtables read from its data |

All addresses are VA. Offsets are from the complete `ItemsControl` unless a row
says otherwise. Statements are STATIC, read from instructions or referenced
data, unless marked INFERRED or UNKNOWN. No client ran.

This page extends two others and does not repeat them.
[ListBox constructed parts](sqwt-listbox-constructed-parts.md#finite-visible-range-predicate-and-search-qualification)
owns the range test, the scroll requests and the panel stacking arithmetic.
[`_addItem` dispatch](sqwt-add-item-container-dispatch.md) owns the script call
that reaches the add routine below.

## Classes

`VirtualizingPanel` (`0x01082DC4`) has the same 68 primary slots as `Panel`
(`0x01078B74`) except the destructor in slot 0. Its one property is
`ItemContainerGenerator` (descriptor `0x01363534`, name `0x01082C04`), stored at
panel `+0x2F8`. A change of it queues a panel measure (`0x009C3440`).

`VirtualizingStackPanel` (`0x0107F7B4`) replaces these slots of
`VirtualizingPanel`:

| Slot | Target | Role |
|---:|---|---|
| 17 | `0x009B7A50` | Jump to the inherited `0x00939B90` |
| 37 | `0x009B7F00` | A child changed its `DesiredSize`. Calls `0x009625B0` on the owner at panel `+0x30C`, then queues an arrange. When the panel's own Width or Height is unset, the inherited `0x0092AF30` can queue a measure too |
| 54, 55 | `0x009B81B0`, `0x009B7FD0` | Arrange and measure |
| 56 | `0x009B7ED0` | Same owner call, then queues an arrange and a measure |
| 65 | `0x009B7960` | Returns 1. The base returns 0 |
| 66 | `0x009B7C50` | Writes the orientation byte at panel `+0x304`. The base writes 0 |

The owner at panel `+0x30C` is written by `0x009B7850` when `ItemsPanel` changes
(`0x00963179..0x0096324C`).

### Generator slots

The base `ItemContainerGenerator` is at `0x010830A4`. Generator `+0x08` is the
panel, `+0x0C` the owning control, and `+0x10` a list of items held while no
panel is set.

| Slot | Target | Rule |
|---:|---|---|
| 3 | `0x009C39F0` | Container at a panel child index, or null out of range |
| 4 | `0x009C3A30` | Index of the panel child that is, or contains, the argument, or -1 |
| 5 | `0x009C3FE0` | Append and mark the child with bit 2 at `+0xB0` |
| 6 | `0x009C3EA0` | Append without that mark |
| 7 | `0x009C39D0` | Create from text. The base returns -1 |
| 8 | `0x009C4100` | Remove at index |
| 9 | `0x009C3BD0` | Set the panel and move children or held items into it |
| 10 | `0x009C39C0` | Set the owning control |
| 11 | `0x009C39E0` | After remove. Does nothing in the base |

`ListBoxItemContainerGenerator` (`0x01071E04`) and
`ComboBoxItemContainerGenerator` (`0x01070A1C`) differ from the base in slot 7
and the destructor only. Slot 7 is `0x0096D0A0` for the list and `0x00967BF0`
for the combo box. `TabControlItemContainerGenerator` (`0x01081274`) keeps the
base slot 7 and replaces slots 5, 6 and 11. Its two append slots refuse an item
that is not a `TabItem` with -1. Slot 7 of the list and combo box generators does
the following.

1. Allocate `0x36C` bytes and construct a `ListBoxItem` (`0x0099E140`) or a
   `ComboBoxItem` (`0x009BA8D0`).
2. Set its `Content` to the text argument through `0x009350A0`.
3. If the second argument is 0, set Visibility to 0, Collapsed.
4. Append it through `0x009C3FE0` and return that index.

The realisation pass and the probe both pass empty text and 1. A combo box sets
its own `ItemsPanel` to the panel of its drop-down ListBox
(`0x00968641..0x0096864B`), so its `ComboBoxItem` containers are children of
that panel.

## State

| Offset | Content |
|---|---|
| `+0x354` | `ItemsSource` |
| `+0x35C`, `+0x368` | `ItemsPanel`, `ItemContainerGenerator` |
| `+0x388` | `SqwtFocusedIndex`, default 0 |
| `+0x390`, `+0x398` | `SourceFirstIndex`, default 0, and `SourceCount`, default 65535 |
| `+0x3A4` | Set of selected row indices |
| `+0x3B0` | Row list. 8 bytes each, the row object and its source slot |
| `+0x3C0` | Extent list. One float per source slot |
| `+0x3D0` | Realised list. 8 bytes each, the container and its bound row object |
| `+0x3E0` | Pool of free containers |
| `+0x3F0`, `+0x3F4` | The panel when it is a `VirtualizingStackPanel`, else null, and its scroll owner |
| `+0x468` | Row index kept by the scroll handler |
| `+0x470`, `+0x474` | Vertical offset and viewport height |
| `+0x47C` | Mask, below |

The vector header is at the offset shown, and its begin and end pointers are at
`+4` and `+8` from there. Constructor `0x009638C0` sets the defaults.

| Mask | Initial | Meaning |
|---:|---:|---|
| `0x01` | 0 | Extents are current |
| `0x02` | 1 | Row list is current. `0x00963C10` sets it and `0x00961250` clears it |
| `0x04` | 1 | Range test enabled |
| `0x08` | 0 | Set on the drop-down list by a combo box. The scroll command handler `0x00962840` then ignores commands |
| `0x10` | 0 | Measure every row |

The constructor does not write mask bits `0x20` to `0x80`
(`0x00963B7F..0x00963BA2`).

`SqwtDesignData.StringValue3` (descriptor `0x0135FC20`) controls mask `0x10` in
the same way that `StringValue2` controls mask 4
(`0x009604C9..0x00960520`). Text `True` sets it, any other text clears it, and a
failed read leaves it.

## Refresh

`0x00964580` rebuilds the extents. It needs a source, its DOM node with a child
list, and a generator. Without them it skips the rows and zeroes the whole
extent list, and the steps after the loop still run. Rows are the children from
`SourceFirstIndex` up to `SourceFirstIndex + SourceCount`, capped at the child
count. Slot numbers start at 0 for the first of these. The current extent E
starts at 0.

1. Grow the extent list if needed and write 0 for the slot.
2. A child that is not an XML element, or whose `visibility` attribute is exactly
   `False`, keeps extent 0 and leaves E unchanged.
3. Any other row takes E.
4. If E is 0, or mask `0x10` is set, the probe `0x009620C0` measures this row,
   stores its extent and makes that E.

So by default only the first shown row is measured, and its size is the size of
every shown row. A first result of 0 makes the next shown row the probe. After
the loop:

- Slots past the last row are zeroed. The list does not shrink.
- The panel is queued for measure and arrange, and the extent sum becomes the
  panel's extent height, or its extent width when the axis byte is 0
  (`0x009B7970`, `0x009B79B0`).
- The row list is rebuilt.
- The bound row pointer of every realised entry is zeroed
  (`0x009648F4`), so the next pass rebinds every container.
- The scroll owner is notified and mask 1 is set.

### Probe container

The probe is panel child 0. `0x009620C0` asks the generator for index 0 and
creates a container when there is none. For the row it sets Visibility 2, clears
and sets `DataContext`, applies the item template through `0x00960570`, and
measures it. The available size is `10000000` along the stacking axis and the
panel viewport across it. It stores `DesiredSize` along the axis as the extent
and sets the probe back to Collapsed (`0x00962322..0x00962335`).

INFERRED: child 0 of a list that starts out bound is never a visible row. The
pass needs a nonzero extent before it can create anything, so the probe is
created first and never enters the pool or the realised list. The size change
handler also ignores child 0 (`0x009625B6..0x009625CB`). Child index is thus not
row index in a bound list.

The probe reads the panel at `+0x3F0` without a null test (`0x00962238`). A bound
control with a shown row needs a `VirtualizingStackPanel`.

### Row list

`0x00963C10` clears the row list and appends each XML element row whose extent
is not 0, with its slot. When `SortKeyAttr` (`+0x33C`) is not empty, it sorts the
list ascending by the text of that attribute (`0x009663B0`). The compare
`0x00446EF0` is by signed bytes, so numbers sort as text. It covers only the
length of the shorter key, so a key that is a prefix of another counts as equal
to it. Equal keys keep source order up to 32 rows. Above that a partition step
runs and their order is not guaranteed.

Every later index is an index into this list. That covers focus, selection and
realisation. `ItemCount` (`+0x380`) becomes its length
(`0x00963E0B..0x00963EB5`). A change to 0 scrolls the viewer to vertical offset 0
(`0x00963327`, `0x00970340`). That arm reads the scroll owner at `+0x3F4` without
a null test.

A `SourceFirstIndex` greater than the child count makes the reserve size
negative. The reserve at `0x00963CC4` then takes its `vector<T> too long` arm
(`0x00932D18`).

## When a pass runs

`0x00962370` adds the control once to a per-thread queue. The layout loop at
`0x0093D722` first drains the measure queue. Only a round that finds that queue
empty calls `0x009654D0`, which swaps the queue out and runs `0x00964940` for
each control (`0x0093D853`). The arrange queue follows. Queued scroll changes are
sent only when the arrange queue is empty too (`0x0093D9D1`). The loop repeats up
to 1000 rounds, so a scroll and its pass can finish in one layout call.

| Trigger | Locator | Effect |
|---|---|---|
| `ItemsSource` written, control visible | `0x00965209` | Refresh and pass at once, even for an equal value |
| `ItemsSource` written, control not visible | `0x009651FC` | Clear mask 1 and queue |
| `ItemsSource` written null | `0x009653AD` | [Clear](#clear) |
| `SourceFirstIndex` or `SourceCount` changed | `0x00963345` | Clear mask 1 and queue |
| `SortKeyAttr` changed | `0x00963166` | Clear mask 2 and queue |
| ListBox `Orientation` changed | `0x0096D72B..0x0096D743` | Copy to the panel and queue |
| Shown again with mask 1 clear | `0x00962720` | Queue |
| Slot 35 size notice with both floats nonzero | `0x00962760` | Queue |
| Keyboard focus received while bound | `0x009640C2..0x009640D1` | Queue |
| ScrollChanged | `0x00963020` | See below |

`ItemTemplate`, `ItemTemplateSelector`, `MaxVisibleItems` and `MinVisibleItems`
have no arm in callback `0x00963140`. A new template reaches a container only
when it is next bound.

### Scroll trigger

For a bound control, `0x00963020` copies the event's vertical offset and viewport
height. It queues a pass when any of these holds for the stacking axis:

- The viewport size changed.
- The extent changed.
- The offset changed, and the first row whose cumulative end is greater than
  `offset - 1` differs from the row at `+0x468`. `0x00961640` finds that row,
  returns 0 for a negative argument, and returns the last row when none passes.
  The new row is stored.

INFERRED: the bottom edge has no trigger. With row height 20 and viewport 50, a
pass at offset 1 admits rows that start at or before 51. The row at 60 enters
the viewport above offset 10, but the kept row changes only at offset 21.
Until then that row has no container unless another trigger or a range
exemption covers it.

The copied pair is vertical for both orientations. INFERRED: a horizontal bound
list compares cumulative widths with the vertical offset and viewport height.

## Realisation pass

`0x00964940` refreshes first when mask 1 is clear and rebuilds the row list when
mask 2 is clear. It returns when the viewport height is 0 or the generator is
null. Otherwise it runs two walks.

### Release walk

This walk runs only with mask 4 set. It tests each realised entry with the
[range test](sqwt-listbox-constructed-parts.md#finite-visible-range-predicate-and-search-qualification).
An entry past the row list, or with extent 0, is always released. The first row,
the last row and the focused row with its two neighbours are otherwise kept. The
default focused index is 0, so rows 0 and 1 are kept until that index changes.
Release pushes the container on the pool and zeroes the entry. When the row list
is empty, every entry is released.

The realised list is then resized to the row count (`0x00964BF1`). With mask 4
clear no release happens, so a shrink drops entries without pooling their
containers. INFERRED: such a container stays in the panel and is no longer
managed.

### Generation walk

Rows are visited in order with a running start S. For each admitted row:

| Realised entry | Action |
|---|---|
| Null | Take the last container of the pool. If the pool is empty, create one through generator slots 7 and 3. Store it with the row and run the setup below |
| Container bound to another row object | Store the row, clear and set `DataContext`, and apply the template again. Nothing else |
| Container bound to the same row object | Nothing |

Setup of a new or reused container (`0x00964E73..0x00964F88`), in order:

1. Visibility 2.
2. `DataContext` null, then the row object.
3. Item template through `0x00960570`.
4. Selected flag through `0x00929980`, true when the row index is in the set at
   `+0x3A4`.
5. Measure with `10000000` along the axis and the panel viewport across it.
6. Store the row index as the arrange sort key (`0x00995E90`) and S as the
   arrange start (`0x00995ED0`).
7. Queue an arrange of `ItemsPanel`.

After the walk, every container still in the pool is set to Collapsed
(`0x009650CF..0x0096512A`). It stays a panel child and stays in the pool.
Nothing in the pass destroys a container. With mask 4 set, a list therefore keeps
the largest number of containers it ever needed at once, plus the probe, until it
is cleared.

The pass ends with the
[saved focus step](sqwt-listbox-constructed-parts.md#realized-focus-after-the-visibility-change).

## Measured size corrections

The one-size assumption is corrected for realised rows only. Two paths write the
extent list.

**DesiredSize change.** `0x009625B0` receives the changed child from panel slots
37 and 56. For a realised container other than child 0, at an index inside the
row list, it writes the extent at the row's source slot and calls `0x00961250`.
When the list holds keyboard focus it then runs the focus step `0x00962440` for
`SqwtFocusedIndex`, which can scroll that row into view. The value is
`DesiredSize` height for a vertical panel and `ActualWidth` (`+0x1B4`) for a
horizontal one.

**Pass check.** In the generation walk, a container that is not waiting for
arrange is compared with its extent by `ActualHeight` (`+0x1AC`) or `ActualWidth`
(`0x00964FC7..0x00965096`). On a difference the pass writes the actual size and
calls `0x00961250`. It reads the extent at the source slot but writes it at the
row index (`0x00964FDA`, `0x00965040`, `0x00965091`). The two differ when a
hidden row precedes this one or a sort is active, and the write then lands on
another slot. INFERRED: when that slot belongs to a hidden row, its extent is no
longer 0. `0x00961250` clears mask 2, so the next pass rebuilds the row list and
the hidden row joins it.

`0x00961250` walks the realised list, stores a new arrange start for each
container from the cumulative extents, queues the panel arrange, sets the
panel extent to the new sum, and clears mask 2.

INFERRED: with rows of unequal height and mask `0x10` clear, the scroll extent
changes as rows are first realised. A row never realised keeps the probe height.

## Panel measure and arrange

Measure `0x009B7FD0` measures every child, the pool and probe included. With
panel `+0x2F8` nonnull it then replaces the sum along the axis with the interface
extent (`0x009B80F8..0x009B8128`). A bound panel is therefore as long as all
rows, not only the realised ones. The `ItemsSource` setter writes the generator
to that field when `+0x3F0` is nonnull (`0x0096537B..0x00965390`). The cross size
is the largest child.

`DesiredSize` is truncated to whole numbers in each component
(`0x0093CEC4`, `0x0093CED9`), so extents taken from it are whole numbers.

Arrange `0x009B81B0` skips Collapsed children and visits the rest in sort key
order. A nonzero stored start replaces the cursor. A gap in the realised rows is
therefore kept as empty space. The other arrange rules are on the
[ListBox page](sqwt-listbox-constructed-parts.md#panel-axis-and-local-stacking-requests)
and the [tab header page](../input/sqwt-tab-header-selection.md#header-placement).

`Orientation` 0 stacks along width. Any other value stacks along height in
measure, arrange and the extent list. The scroll trigger tests for exactly 1.

## Items without a source

With `ItemsSource` null the row list is empty, the scroll handler returns at
once, and no container is generated or keyed. The item count is the panel child
count (`0x00960760`). XML `TabItem` children therefore get no sort key from the
pass.

| Operation | Entry | Rule |
|---|---|---|
| Add | `0x009606C0`, `0x00960680`, markup `0x00960870` and `0x00960830` | Refused when `ItemsSource` is set, when the item has a parent at `+0x240`, or without a generator. `0x009606C0` and `0x00960870` also refuse a null item. Otherwise generator slot 5 or 6 |
| Add text | `0x00960700` | Slot 7 with the text and flag 1 |
| Remove at index | `0x00960730` | Slot 8. Does nothing when `ItemsSource` is set |
| Remove item | `0x00960D70` | Slot 4, then slot 8 for an index of 0 or more |

The entries that return a value return -1 for a refused add. `_addItem` drops
that value, so `_addItem` on a bound list does nothing and reports no error.

Both append slots first erase the item from the child list and then put it last.
Adding an item already present moves it to the end. No generator slot takes an
insertion index. Without a panel the item waits in the held list and the slot
returns -1.

When the generator has an owning control, each change calls that control's virtual
`+0x118` with a kind byte, the item list and an index:

| Kind | Sent | Index |
|---:|---|---|
| 0 | After an append, or once for all held items when the first panel is set | Index of the item, or the child count before the move |
| 5 | Before a remove | Removed index |
| 2 | After a remove | Removed index |

The base handler `0x00963ED0` updates `ItemCount` for every kind. It records the
owning control for each item on kind 0 and erases that record on kind 2.

### Clear

`0x00961100` runs when `ItemsSource` is written null. With a generator, it calls
the deleting destructor of panel child 0 until none is left. It then clears the
pool, the realised list, the extents and the row list, and sets the panel extent
on its axis to 0. It does not touch the selected set, the focused index, the
kept offset or the mask. `ItemCount` is written afterward
(`0x009653B2..0x009653C4`).

### Bound insert and remove

There is no per-row path for a bound list. A refresh rebuilds all rows, and
containers keep their row index while their data moves. INFERRED: removing a row
in the middle rebinds every realised row in place and removes none of the
containers before it.

## Selection

`0x00961480` takes an index and a flag. It inserts the index in the set at
`+0x3A4` or erases it, then applies the flag to the container when one exists. A
bound list uses the realised list, and an unbound list uses generator slot 3. A
row selected while it is not realised is only recorded, and setup step 4 applies
it later.

The rebind arm does not run step 4, and neither refresh nor clear changes the
set. INFERRED: after a source change the container at the selected index stays
selected, whichever row it now shows.

The Selector handler `0x0096F8F0`, which ListBox and ComboBox also use, adds two
rules for unbound changes:

- Kind 5: `SelectedIndex` is rewritten unchanged when it is less than the removed
  index. Otherwise it becomes -1. Removing any row at or before the selected one
  clears the selection.
- Kind 0: when `SelectedIndex` is not -1, differs from the applied index at
  `+0x4A0` and is below the count, the selection is applied now
  (`0x0096F98D..0x0096F9B4`). An index set before its item exists takes effect
  when the item is added.

`0x0096F080` caps the applied index at the count less one.

## Differences from the linked pages

- The range test page assumes positive extents. A row with extent 0 is not in
  the row list, and a realised entry past its end is released.
- The [items controls section](sqwt-xpath-data-sources.md#items-controls) says
  that the refresh runs `0x009620C0` for each row and gives each shown row a
  container. The refresh runs it for the first shown row only, unless the extent
  is 0 or mask `0x10` is set, and it uses one probe container. Row containers come
  from `0x00964940`.
- The `_addItem` page returns 1 for the ItemsControl arm. That return does not
  show that the item was added.

## Open

- What calls the `ItemsSource` setter again after a script changes the source
  list is not traced. The refresh rules above start at that setter.
- The consumers of the row order copy that `0x00963E02` stores in the static map
  at `0x0135AC10` are not traced. `0x009601B0` returns it to `0x00942D1A` and
  `0x0094350F`.
- The names of element slots 35 and 56, and the notice that reaches slot 56
  through the queue drained at `0x0092CC80`, are not established.
- The heap sort arm of the row sort (`0x00965B00`, `0x00965F90`) was not read.
- Whether `MaxVisibleItems` on a bound list reads a useful size is not settled.
  The measure uses child 0, which is the collapsed probe.
- Visible gaps, frame order and actual container counts need a running client.

## Reproduction

Disassemble these ranges from the identified file and compare the SHA-256 of the
raw bytes.

| Start | Bytes | SHA-256 |
|---|---:|---|
| `0x00964580` | 959 | `7c3b5fbc7adc2dc95ca35ae229a63a8fe87996f1e91cc13bd0536ebb5336d4bc` |
| `0x00964940` | 2213 | `25d6e068e57d6ae5945f2f226265137508d5e2250b53280929845b5a0e2fd287` |
| `0x009620C0` | 656 | `1481c71f377cf50a42846ccdad6e44bf87176f01bd321ab078fb063e12dcd4b8` |
| `0x009625B0` | 364 | `f8d1fa21fb2ed0dc2eeaadf36bde2e4b694864999c3afb2801d7584efff0c4e2` |
| `0x00963020` | 279 | `4cd280fe479d849ac256b012fabaeeb99c64b8642e666c319575abe8fa34118a` |
| `0x00963C10` | 690 | `b8267e7257486a28f63799457be05864fbd596d89ec43b49de10aa0335db1a48` |
| `0x00961250` | 456 | `845243c3e0b5eed2e188b8250fd6211b64799e06ac944efac39f2300f49617c7` |
| `0x009C4100` | 316 | `62a27d54b445d639bf1cff1196999b55b6b7878779eb6b65df9b5097dd4d94d7` |

Read the class of each vtable from the locator pointer at the cell before it.
Compare the twelve cells of the four generator tables (`0x010830A4`,
`0x01071E04`, `0x01070A1C`, `0x01081274`) and the 68 cells of the three panel
tables.

# Sqwt arrange size and Grid star rows

A Sqwt element that names no `Width` or `Height` is arranged no larger than
its slot. A Grid row definition with no `Height` is a star row of weight 1,
and every star row shares the Grid's arranged height by weight, including
rows that hold no child. The Equip (Gear) window `General Attributes` panel
depends on both rules.

## Input and method

Target is FINAL FANTASY XIV 1.23b build 2012.09.19.0001, `ffxivgame.exe`,
PE32 i386, base `0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Evidence IDs SAC-ARRANGE, SAC-ROWS, SAC-CTOR, SAC-DISPATCH and
SAC-PRESENTER are STATIC. SAC-FORM is decoded client data. The `ghidra` CLI on Ghidra
12.1.4 supplied the decompilation and instruction listings. The installed
`widget/EquipWidget.form` was extracted with `xivl extract-resource --as
sqwt`. The executable was not run.

## Dispatch

STATIC. Grid table `0x01074554` holds the arrange core `0x009302F0` at
`+0x68`, the arrange override `0x00978640` at `+0xD8` and the measure
override `0x00976D60` at `+0xDC`. Element Arrange `0x0093A870` calls `+0x68`.
For a non-collapsed element (byte `+0x158` nonzero) the core calls the
arrange helper `0x0092FD20` with the slot rectangle, the horizontal
alignment byte at `+0x24C` and the vertical alignment byte at `+0x24E`.
Alignment values are 0 Left or Top, 1 Center, 2 Right or Bottom and 3
Stretch.

## Element arrange size

STATIC. The element constructor `0x0092F640` stores `-10000000.0`
(`0x0106A7B8`) in the float slots `+0x1BC` and `+0x1C4` and `10000000.0`
(`0x0106A7BC`) in `+0x1CC` and `+0x1D4` (`0x0092F717..0x0092F7A6`). INFERRED:
the slots are Height, Width, MaxHeight and MaxWidth. The sentinel means unset.

The helper (`0x0092FDA9..0x0092FEC9`) computes each extent as follows.

1. A slot extent equal to `10000000.0` is replaced with the element desired
   size at `+0x128` and `+0x12C`.
2. The extent starts at the desired size. When the explicit slot is unset and
   the alignment byte is 3, it starts at the slot extent instead.
3. The margin sum from `0x0092B290` is subtracted.
4. A set explicit slot replaces the result with the slot value times the scale
   from virtual `+0xC4`.
5. When the explicit slot is unset and the slot extent is smaller than the
   result, the result becomes the slot extent. This is the clamp. A set explicit
   slot is never clamped.
6. The result is then bounded by the minimum and maximum, and passed to the
   arrange override at `+0xD8`.

The two position switches that follow (`0x0093015C` horizontal and
`0x0093020D` vertical) place the box by alignment. Bottom (2) is the slot bottom less the box height and margin with
no lower bound. Center (1) is the midpoint. Stretch (3) is the midpoint raised
to the slot origin when it falls before it.

Consequence: a child with an unset height and a Bottom alignment in a slot
shorter than its desired height is arranged at the slot height, so its top
edge is the slot top. A child with an explicit height or width keeps it and
overflows the slot.

## ContentPresenter content arrange

STATIC, SAC-PRESENTER. `0x0099CA00` is the arrange override at `+0xD8` of
`Sqwt::Controls::ContentPresenter` (table `0x0107A9B4`) and of
`Sqwt::Controls::TabItemBorder` (table `0x01080C24`). The
ScrollContentPresenter override `0x009C2EC0` also calls it. RTTI type
descriptor names identify the classes.

The function builds one rectangle per child. A child other than the content
child at `+0x2B4` gets offset 0,0 and the whole slot size. For the content
child, the width is computed in this order.

1. Start with the child desired width at `+0x128`.
2. If the child Width at `+0x1C4` equals `-10000000.0` (`0x0107A678`) and
   the child byte `+0x24C` is 3, use the slot width.
3. If Width is set, use Width times the presenter's scale from virtual
   `+0xC4`.
4. Take the smaller of that and the maximum. The maximum is `+0x1D4` times
   the child's `+0xC4` scale, or `10000000.0` (`0x0107A67C`) when `+0x1D4`
   holds that value. If the width before this step is below the minimum,
   `+0x1E4` times the child scale, use the minimum instead. A minimum above
   the maximum therefore wins.
5. If presenter byte `+0x2C0` is 3, replace the result with the slot width.
   This also overrides a set Width and the maximum.

The function itself subtracts no margin and applies no slot clamp. Height
follows the same steps with `+0x12C`, `+0x1BC`, `+0x24E`, `+0x1CC` and
`+0x1DC`. Byte `+0x2C2` takes the place of `+0x2C0`.

The x offset depends on `+0x2C0`. Value 0 gives 0. Value 1 gives
`(slot - width) * 0.5 + 0.0`, with the factor and addend read as binary64
from `0x00F59898` and `0x00F62F70`. Value 2 gives `slot + 0.0 - width`.
Value 3 and values above 3 give 0. No lower bound applies, so values 1 and 2
give a negative offset when the width exceeds the slot. The y offset follows
the same cases on `+0x2C2`.

Each rectangle goes to presenter virtual `+0x104`. In the ContentPresenter
and TabItemBorder tables this is `0x0099C850`, which calls Element Arrange
`0x0093A870`. The rectangle is therefore the slot offered to the child. The
size and position rules above still apply within it.

INFERRED: `+0x1E4` and `+0x1DC` are MinWidth and MinHeight, and `+0x2C0` and
`+0x2C2` are the presenter's horizontal and vertical content alignment.

Not traced: the writers of `+0x2C0` and `+0x2C2`, including whether a
Label's `HorizontalContentAlignment` reaches its template's presenter.

## Grid row sizing

STATIC. The row definition constructor `0x0099BA00` writes unit byte `+0x14`
= 2 (star), weight `+0x18` = 1.0, minimum `+0x0C` = 0 and a large maximum at
`+0x08`. A `RowDefinition` that names no `Height` therefore is a star row. The
column definition constructor shares the layout, so INFERRED: the same holds
for `ColumnDefinition`.

Row sizing `0x00975EB0` takes the available height. Pixel rows (unit 1) take
their declared length clamped to the definition bounds and reduce the
remainder. Every other row starts at its minimum. The weight pass
(`0x009760AB..0x009760F0`) records the weight of each star row unless the
Grid's float at `+0x39C` equals `-10000000.0`. The Grid constructor `0x009750D0`
stores 0.0 there (`0x009751F3..0x00975206`) and measure rewrites it with the
summed row demand (`0x0097816E..0x0097817C`, `0x0097857C..0x00978582`), so
the weight pass always records every star row, children or not. STATIC for
the stores. A byte scan of `0x00900000` to `0x009F0000` for displacement
`0x39C` finds no other store in the Grid functions `0x00975000` to
`0x0097A000`, so INFERRED that nothing stores the sentinel.

An Auto child in a single row raises that row's demand to the child desired
height. The remainder is the available height less the pixel rows and less
the Auto demands. When it is positive and the weight total is nonzero, each
star row takes `weight / total * remainder`. If the Grid's vertical alignment
byte `+0x24E` is below 3, the share is capped at the row demand array at
`+0x36C`. The share is then clamped to the definition bounds
(`0x00976432..0x009765EF`).

Arrange override `0x00978640` calls column sizing `0x00975300` with the final
width and `0x00975EB0` with the final height. It places each child at the sum
of the preceding track lengths and gives it a rectangle of the sum of the
covered track lengths through Arrange `0x0093A870`. The final height is the
Grid's measured height, so empty star rows split the measured demand.

## Equip window General Attributes panel

SAC-FORM. In `EquipWidget.form` the panel Grid under `Grid_Status` has rows
Auto and Auto. Its second row holds a Grid with two columns (Auto and star)
and seven `RowDefinition` elements with no `Height`. The attribute label
StackPanel (`Label_STR` through `Label_PIE`, Margin `0,4,1,0`, Top) and
`Grid_Attribute` (`Label_FIRE` through `Label_ICE`, Bottom, no `Height`) both
sit in row 0 with no `Grid.Row` or `Grid.RowSpan`. `Label_FIRE` has Margin
`0,4,0,0`. The Status window form `StatusWidget.form` gives the same Grid two
Auto rows.

Under the rules above the seven star rows split the 112 unit demand of row 0
by weight, so each is 16 units. `Grid_Attribute` desires 112, has no `Height`
and is Bottom aligned, so it is arranged at 16 units with its top at the row
top, level with the label StackPanel. Its Auto rows then lay from that top.

INFERRED: the `+0x204` flag bit `0x20` that `0x00930018` tests is
clear for these elements. The element constructor clears it at `0x0092F853`
and no `or` of that bit appears in the `0x00900000` to `0x009F0000` range.
Setting it would grow the arranged size to the desired size.

The `Grid_RightContents` column holding the paper doll buttons names
`SqwtStyle="NULL"` on its Label and `Window_EquipWidget` draws the frame
only around `Grid_LeftContents`, so the form declares no frame behind the
paper doll.

## Replay

1. Extract `widget/EquipWidget.form` with `xivl extract-resource <file>
   --output <dir> --as sqwt`.
2. Decompile `0x0092FD20` and read `0x0092FDA9..0x0092FEC9` for the size and
   `0x0093015C` and `0x0093020D` for the position switches.
3. Decompile `0x00975EB0` and `0x00978640` for the row sizing and the arrange
   rectangles. Read `0x009750D0` for the `+0x39C` initial value and `0x0099BA00`
   for the row definition defaults.
4. Disassemble `0x0099CA00..0x0099CD54` and read its jump tables at
   `0x0099CD58` and `0x0099CD68` for the presenter rectangle.

# Sqwt TabControl, ScrollViewer and TextBox parts

The chat log window `LogWidget` is built from five Sqwt controls that draw
through skin parts: TabControl, TabItem, ScrollViewer, TextBox and LogControl.
This page records the part keys and template parts each control owns, how the
install's style files give those parts skins, the measure and arrange rules,
the property names the executable registers, and the elements and attributes
the installed forms use. It ends with what a painter for installed forms needs
before it can paint `LogWidget`.

The machine-checked part tables and layout rules are in
[`sqwt_tab_scroll_text.json`](../../config/sqwt_tab_scroll_text.json), checked
by `tools/verify_sqwt_tab_scroll_text.py` against the pinned bytes. The
reference models of the layout rules are in that tool. The install census tool
is `tools/census_sqwt_tab_scroll_text.py`. The form loading path is on the
[form and template path resolution](sqwt-form-locale-resolution.md) page, the
`LogWidget` resources are summarised in the
[chat log window](../script/chat-log-window-and-nameplate.md) page, and the
`Margin` attribute shapes are on the
[TextBlock Margin inputs](sqwt-textblock-margin-inputs.md) page.

The [Track and ScrollBar rectangle requests](sqwt-track-rectangle-requests.md)
page records supplied-field arithmetic and the arrange request boundary. Final
layout and unresolved style-part behavior remain UNKNOWN.

## Verdict

- Each control on this page draws through part keys of the form Type:Part or
  Type:Part:SubPart, which the executable resolves through the style file to a
  Frame part that holds seven skin names. STATIC.
- The seven skin slots are read in the order SkinNormal, SkinActive,
  SkinDisabled, SkinFocused, SkinHover, SkinReserved, SkinAnchored, and
  SkinDroppable is not read. STATIC.
- An undefined SkinReserved slot takes the SkinActive skin and an undefined
  SkinAnchored slot takes the SkinFocused skin. STATIC for the replacement,
  INFERRED that undefined means an absent Property row.
- TabControl builds a template Grid whose column definitions have the unit type
  bytes 0, 2 and 0 and whose row definitions have 0 and 2, where 2 is the
  constructor default of one star. STATIC for the bytes, INFERRED that 0 means
  Auto.
- The left RepeatButton, the TabPanel and the right RepeatButton sit in row 0
  and columns 0, 1 and 2, and a ContentPresenter that shows the
  SelectedContentPanel spans the three columns of row 1. STATIC.
- The TabControl itself carries the key TabControl:Background_TabPanel, the
  SelectedContentPanel carries TabControl:Background_SelectedContent and the
  name PART_SelectedContentPanel, and the arrow buttons carry
  TabControl:LeftButton and TabControl:RightButton. STATIC.
- The arrow buttons are Visible only while the viewport is smaller than the
  extent, the left button is enabled while the offset is not zero, and the right
  button is enabled while the offset plus the viewport is smaller than the
  extent. STATIC.
- The TabControl constructor sets both arrow RepeatButtons to Collapsed, so they
  stay Collapsed until the scroll changed handler runs. STATIC.
- SelectedIndex starts at -1, and a Visible TabItem that is added while nothing
  is selected becomes the selection. STATIC.
- The items handler at 0x009BBD10 acts only when the action byte of its argument
  is 0, which the base handler treats as the add action, and it returns without
  selecting or appending when the last item is missing, is not a TabItem, or has
  a Visibility byte other than 2 while nothing is selected. STATIC for the
  branches, INFERRED for the meaning of the action byte.
- When SelectedIndex is not -1 at an add, the handler appends the content
  element of the last TabItem to the SelectedContentPanel children unless that
  element's parent already is the panel, and sets the appended element Hidden.
  STATIC for the calls, INFERRED for the content element and parent field at
  +0x240.
- The content element of a selected TabItem is appended to the
  SelectedContentPanel children and set Visible, and the content of a deselected
  TabItem is set Hidden. STATIC for the calls, INFERRED for the content element.
- Arrange and measure are virtual slots 54 and 55 of the offset-0 vftable,
  called from the layout core at 0x0092FFFC and 0x0092BAD6. STATIC.
- Control measure removes BorderThickness plus Padding from the available size,
  measures each template child with the remainder and adds the same sum back to
  the largest child size. STATIC.
- Control arrange gives each template child the rectangle inset by
  BorderThickness plus Padding and returns the final size. STATIC.
- ScrollViewer measure removes the same inset sum before the Control measure and
  adds it back after, so the inset counts twice. STATIC.
- ScrollContentPresenter measure stores the child desired size as the extent and
  measures the child again at the larger of its size and the available size when
  it overflows, and its arrange stores the final size as the viewport and
  arranges the child at no less than its desired size. STATIC.
- ItemsControl owns the measure and arrange pair at slots 54 and 55 that
  Selector, ListBox, TabControl and TabPanel inherit, and the pair changes the
  size on the item axis only when MaxVisibleItems differs from 10000000 or
  MinVisibleItems differs from 0. STATIC.
- TextBox arrange, which LogControl inherits, insets the child by
  BorderThickness plus Padding, raises the child height to MinVisibleLines lines
  when needed, caps it at MaxVisibleLines lines for a Stretch alignment, and
  centres it in the leftover height. STATIC for the arithmetic, UNKNOWN for
  three host fields.
- ScrollBarVisibility text matches Disabled, Hidden, Visible and AutoHidden to
  1, 2, 3 and 4 without regard to ASCII case, and any other text, including
  Auto, gives 0. STATIC.
- ScrollViewer defaults to HorizontalScrollBarVisibility 1 (Disabled) and
  VerticalScrollBarVisibility 3 (Visible). STATIC.
- ScrollViewer computes each scroll bar's Visibility from its mode, the extent
  and the viewport. Auto gives Visible when the extent exceeds the viewport and
  Collapsed otherwise, Disabled gives Collapsed, Hidden gives Hidden, Visible
  gives Visible, and AutoHidden gives Visible when the extent exceeds the
  viewport and Hidden otherwise. STATIC.
- ScrollableWidth and ScrollableHeight are the extent less the viewport with a
  floor of 0. STATIC.
- Visibility text maps Collapsed and False to 0, Hidden to 1 and every other
  text, including Visible, to 2. STATIC.
- The default part table holds 66 records keyed by part name. STATIC.
- No installed style file defines a Caret widget, so Caret:Background resolves
  to no skin. INFERRED. The native Caret has a
  [solid rectangle draw path](#plain-logwidget-caret-rectangle). STATIC.
- The [plain caret draw sequence](#plain-logwidget-caret-draw-sequence)
  holds a white and then a transparent rectangle for 500 clock units
  each. Each hold advances the cursor for a later eligible draw. STATIC.
- The chat scroll bar style SCB_chat defines no HorizontalBackground or
  VerticalBackground part. INFERRED.
- The LogWidget part closure is read from the style file that the form root
  names, common/default.style, which defines every style in the closure. Each
  leaf style of the closure is defined in several of the install's style files
  with rows that sometimes differ, so a merge of all style files is not the
  source of those rows. INFERRED.
- The installed LogWidget form and template use each of the five controls with
  the attributes and styles listed in the census tables. INFERRED.
- No installed form sets TabStripPlacement, SelectedIndex, MaxVisibleItems or
  MinVisibleItems on a TabControl, TabStripPlacement or IsSelected on a TabItem,
  or MinVisibleLines or MaxVisibleLines on a TextBox or LogControl. INFERRED.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All native addresses are VA.

Producing tools are Python `capstone` 5.0.7 disassembly of the pinned image,
`ghidra` CLI `0.2.2` on Ghidra `12.1.4` for cross-references, function sizes
and decompiler views, and the RTTI walk in the verifier. The decompiler views
were leads. Each STATIC row names a signature, string, table, RTTI array or
range hash in the manifest that the verifier compares with the pinned bytes. A
range hash pins a whole function, so a reading of its instructions on this page
holds only while the bytes match.

Install facts come from the `client/sqwt` tree of a contributor-supplied
install whose `game.ver` reads `2012.09.19.0001`. The 15-byte `game.ver` has
SHA-256 `3dbeed87ae1f2805bec69d63137e3deca9dd444ad5caa3ea5dedb68b8a50bfef`. The
SQEX files were decoded in memory with `xivl-tools:tools/blowfish.py`, SHA-256
`7c4208f5d3b7acf20bfb67ddcba706cbb10bf4d1c6c1677b4b11d8685774f90e`, keyed by
each file's base name. The census keeps names and counts only. No resource
bytes are kept.

Labels follow the evidence policy. STATIC means read from instructions or data
of the pinned executable. INFERRED means observed in the install or concluded
from a STATIC read without tracing the use. UNKNOWN means not read.
CALIBRATION marks a value that needs an owner ruling. AUTHORED marks a choice
a painter makes while an UNKNOWN stays open.

## Classes and layout slots

Each class below has three vftables. The offset-0 vftable is the one with the
most slots, and its slots 54 and 55 are the arrange and measure overrides. The
base chain lists the classes between the class and `FrameworkElement`, read
from the RTTI class hierarchy at each vftable's locator. STATIC.

| Class | Base chain | Offset-0 vftable | Arrange (slot 54) | Measure (slot 55) |
|---|---|---|---|---|
| TabControl | Selector, ItemsControl, Control | 0x01081654 | 0x00960BF0 | 0x00960A40 |
| TabPanel | ListBox, Selector, ItemsControl, Control | 0x01081A7C | 0x00960BF0 | 0x00960A40 |
| TabItem | HeaderedContentControl, ContentControl, Control | 0x01080E6C | 0x00937480 | 0x00937310 |
| TabItemBorder | ContentPresenter | 0x01080C24 | 0x0099CA00 | 0x0092A250 |
| SelectedContentPanel | Panel | 0x010813E4 | 0x0092A300 | 0x0092A250 |
| ScrollViewer | ContentControl, Control | 0x010733D4 | 0x00970DF0 | 0x00970070 |
| ScrollContentPresenter | ContentPresenter | 0x010829A4 | 0x009C2EC0 | 0x009C2C90 |
| TextBoxBase | Control | 0x0107573C | 0x00937480 | 0x00937310 |
| TextBoxScrollViewer | ScrollViewer, ContentControl, Control | 0x01074F74 | 0x00970DF0 | 0x00970070 |
| TextBox | TextBoxBase, Control | 0x0106EDB4 | 0x00957B80 | 0x00937310 |
| LogControl | TextBox, TextBoxBase, Control | 0x00FA935C | 0x00957B80 | 0x00937310 |
| ContentControl | Control | 0x0106B634 | 0x00937480 | 0x00937310 |
| ItemsControl | Control | 0x0106FADC | 0x00960BF0 | 0x00960A40 |
| Selector | ItemsControl, Control | 0x01072874 | 0x00960BF0 | 0x00960A40 |
| ListBox | Selector, ItemsControl, Control | 0x01072214 | 0x00960BF0 | 0x00960A40 |
| Control | none | 0x0106BB54 | 0x00937480 | 0x00937310 |

`TabControl` is `Sqwt::Controls::TabControl`, `TabPanel` is
`Sqwt::Controls::Primitives::TabPanel`, `SelectedContentPanel` is
`Sqwt::Controls::TabControl::SelectedContentPanel`, `TextBoxBase` is
`Sqwt::Controls::Primitives::TextBoxBase`, `Selector` is
`Sqwt::Controls::Primitives::Selector`, and `LogControl` is
`Application::Main::SqwtInterface::CustomControl::LogControl`. The others are
`Sqwt::Controls` classes. A base chain of `none` means `FrameworkElement` is
the next base.

The measure core at `0x0092B880` (virtual slot 27) calls the virtual at `+0xDC`
from `0x0092BAD6`, which is slot 55. The arrange helper at `0x0092FD20`, reached
from the arrange core at `0x009302F0` (slot 26), calls the virtual at `+0xD8`
from `0x0092FFFC`, which is slot 54. Both overrides take an output pointer and a
size pointer. STATIC.

`ItemsControl` owns the pair `0x00960BF0` and `0x00960A40`. Its own offset-0
vftable, which its constructor stores and the manifest pins by hash, holds the
pair, while the `Control` vftable holds `0x00937480` and `0x00937310`. The
`Selector`, `ListBox`, `TabControl` and `TabPanel` vftables carry the
`ItemsControl` pair. `TabItem`, `TextBoxBase` and `ContentControl` use the
`Control` pair. `TextBox` and `LogControl` share one arrange override and use the
`Control` measure. `ScrollViewer` and `ScrollContentPresenter` have their own
pairs. The pair `0x0092A250` and `0x0092A300` is the one that
`SelectedContentPanel` carries, and `TabItemBorder` carries the same measure.
STATIC.

## Layout rules

`Control` stores `Padding` at `+0x2A4` and `BorderThickness` at `+0x2B8`. Both
are four floats in the order left, top, right, bottom. The readers at
`0x009371B0` (`Padding`) and `0x00937260` (`BorderThickness`) multiply each side
by a float from a virtual call and truncate it to an integer through the CRT
conversion at `0x009D6600`. The rules below assume a scale of 1. The inset sum
is `BorderThickness` plus `Padding`, left plus right horizontally and top plus
bottom vertically. STATIC.

- Control measure (`0x00937310`): the child available size is the available size
  less the inset sum. Each template child is measured with it. The result is the
  largest child width and height plus the inset sum. STATIC.
- Control arrange (`0x00937480`): every template child gets the rectangle at the
  left and top insets with the final size less the inset sum. The final size is
  returned unchanged. STATIC.
- ScrollViewer measure (`0x00970070`): the available size is reduced by the inset
  sum, the Control measure runs, and the inset sum is added to the result. The
  inset therefore counts twice. STATIC.
- ScrollViewer arrange (`0x00970DF0`): the Control arrange runs, then two
  virtual calls at `+0x70` and `+0x74` of the scroll info object pass the floats
  at `+0xA24` and `+0xA2C`. The object is the one at `+0x3B8` when set and the
  one at `+0xB60` otherwise. The floats are the ViewportHeight and ViewportWidth
  of the ScrollContentPresenter embedded at `+0x760`. STATIC. The
  [scroll extent](sqwt-scroll-extent.md#the-iscrollinfo-family) page describes
  the scroll info object.
- ScrollContentPresenter measure (`0x009C2C90`): the default measure at
  `0x0092A250` gives the largest child desired size, starting from the size that
  the virtual at `+0x9C` returns. That size is stored as the extent. When the
  child exceeds the available size in either direction the child is measured
  again at the larger of its size and the available size per direction, and the
  second size is stored and returned. The fields are ExtentHeight at `+0x2D4`
  (descriptor `0x0136342C`) and ExtentWidth at `+0x2DC` (`0x01363450`). STATIC.
- ScrollContentPresenter arrange (`0x009C2EC0`): the final size is stored as the
  viewport, the child is arranged at the larger of the final size and the
  presenter's own desired size per direction, and the final size is returned.
  The fields are ViewportHeight at `+0x2C4` (descriptor `0x013633E4`) and
  ViewportWidth at `+0x2CC` (`0x01363408`). STATIC.
- ItemsControl measure and arrange (`0x00960A40`, `0x00960BF0`): the measure runs
  the Control measure and then adjusts its result. The arrange adjusts the final
  size, runs the Control arrange with the adjusted size and returns it. Both
  adjust the size along the orientation of the item panel only when there is at
  least one item and `MaxVisibleItems` differs from `10000000` or
  `MinVisibleItems` differs from `0`. The adjustment clamps the size through
  `0x00931AE0` between a bound from `MinVisibleItems` and a bound from
  `MaxVisibleItems`, each the first item's extent times the count plus the
  panel's chrome, where an unset maximum gives `10000000`. STATIC for the guard,
  INFERRED for the bounds and the clamp argument order. `MaxVisibleItems` is
  stored at `+0x370` and `MinVisibleItems` at `+0x378`, with the defaults
  `10000000` and `0` set in the `ItemsControl` constructor.
- TextBox arrange (`0x00957B80`): the child height starts as the final height.
  For a vertical alignment byte at `+0x24E` equal to 3 (Stretch in the name
  table at `0x010687B4`, INFERRED) with `MaxVisibleLines` set, the height is
  capped at the line count times the line height (`+0x1964`) less an integer
  behind `+0x17F0`, then adjusted by the fields at `+0x113C` and `+0x4A4`. The
  height is raised to `MinVisibleLines` times the line height in the same way.
  The child rectangle is at the left inset and at the top inset plus half the
  leftover height, with the width and height less the inset sums. The half is
  the double at `0x00F59898`. `MinVisibleLines` is at `+0x176C`,
  `MaxVisibleLines` at `+0x1774`, `MaxLines` at `+0x177C` and `MaxLength` at
  `+0x1764`. The constructor defaults are `MinVisibleLines` 1, `MaxVisibleLines`
  `0x7FFFFFFF`, `MaxLines` 0 and `MaxLength` 0. STATIC for the arithmetic,
  UNKNOWN for the three host fields.

## Style part resolution

A part key is resolved by `0x00933E70`. It splits the key at `:` or `,`, uses
`Frame` when no part is named, finds the part in the current style and follows a
referenced style when the part is not a leaf. A leaf part reads seven condition
properties into seven slots, in this order.

| Slot | Condition |
|---:|---|
| 0 | SkinNormal |
| 1 | SkinActive |
| 2 | SkinDisabled |
| 3 | SkinFocused |
| 4 | SkinHover |
| 5 | SkinReserved |
| 6 | SkinAnchored |

STATIC. `SkinDroppable` appears in the style files and is not read here. When
slot 5 holds the object at `0x01361220` it is replaced by slot 1, and the same
object in slot 6 is replaced by slot 3. INFERRED that the object means an
absent Property row.

### Style name fallback

The style loader `0x00934210` chooses the style whose parts `0x00933E70`
reads. The skin-part entry `0x0092A5F0` returns at once when its sheet field
`+0x290` is null. Otherwise it passes `+0x290`, the `SqwtSkinDirect`
string `+0x238` (null replaced by the empty string object `0x01266B10`), the
`SqwtStyleControlName` string `+0x220`, the `SqwtStyle` string `+0x228` and a
zeroed `0x54`-byte output to the loader (`0x0092A601..0x0092A65E`). STATIC.
The constructor `0x0092F640` registers those cells at `0x0092F919`,
`0x0092F934` and `0x0092F970` with the descriptors `0x01358838`,
`0x01358958` and `0x013588C8`, which the initializers `0x00F220A0`,
`0x00F220C0` and `0x00F22120` name from `0x0106A9E8`, `0x0106AA00` and
`0x0106AA1C`. STATIC. The second caller, `0x008E2B54` in
`0x008E2A50`, passes RenderSkin's cached sheet at `+0x78`.

The `SqwtStyleFile` property callback at `0x0092DDE0..0x0092DE05` calls
`0x00929910` to release and clear the old FrameworkElement sheet. It reads
the file string from `+0x230` at `0x0092DDE7`. A nonempty string reaches
the style-file cache at `0x0092DDF5 -> 0x0099F8E0`, and the callback stores
the returned sheet at FrameworkElement `+0x290` at `0x0092DDFD`. The later
peer call at `0x0092DE2E` forwards the same property value through DrawingToolContext
`+0x54`. STATIC.

On the ordinary Frame route, the
[DrawingToolContext property handoff](sqwt-number-input-button-frames.md#conditional-frame-publication)
supplies that file name to RenderSkin through `0x008CEFD4 -> 0x008E1080`.
The string-taking helper `0x008E0FE0` processes the supplied nonempty name,
calls the same cache at `0x008E1040`, and writes the result to RenderSkin
`+0x78` at `0x008E1048`. The style resolver uses that sheet on this route.
STATIC. Receiver construction, attachment and successful file resolution
remain conditions on applying this join to a form.

A non-empty `SqwtSkinDirect` text skips the style search. With an empty one and
a non-empty `SqwtStyleControlName`, the loader clears the output and works in
this order. STATIC.

1. `0x00934890` (`0x009343BD`) looks up the group in the sheet. A null result
   returns false.
2. A style name equal to `NULL` (`0x0106AF98`, a 5-byte `REPE CMPSB` at
   `0x009343DB..0x009343EE`, so case sensitive) returns true with no style
   selected.
3. Any other non-empty name is looked up through `0x00934740`
   (`0x00934406`). On a miss the loader tries `error` (`0x0106AFA0`, call
   `0x00934439`), `default` (`0x0106AFA8`, `0x00934480`), `Default`
   (`0x0106AFB0`, `0x009344C9`) and the empty name (`0x0106AF2F`,
   `0x00934516`) and keeps the first hit.
4. An empty name tries `default` (`0x0106AFB8`, `0x00934573`), `Default`
   (`0x0106AFC0`, `0x009345C0`) and the empty name (`0x0106AF36`,
   `0x00934608`).
5. A found style copies two floats to output `+0x4C` and `+0x50` and is passed
   to `0x00933E70` at `0x00934678`, at most twice
   (`0x009346D4..0x009346DD`). With no hit the loader returns true with the
   output still zeroed (`0x009346E3`).

A style name that the searched sheet does not define falls back to error,
default, Default and the empty name in that order, and the exact name NULL
selects no style. STATIC. Whether `0x00934740` folds case is UNKNOWN.

The style files group parts by widget type. A part row names a reference type
and a style, as in `Background_SelectedContent` of `TBC_chat`, which references
the `Window` style `TBC_chat_selectedContent`. The `Frame` part of that style
holds the condition rows. INFERRED from the install.

The executable also holds a table of 66 default part records. Each record is
`0x30` bytes. Its first `0x20` bytes are eight floats, the key pointer is at
`+0x20`, and three more pointers follow. The lookup at `0x008E0EB0` compares the
key of the caller's object with each record's key and stores the matching
record's address at `+0x10` of the caller's object. The record fields were not
traced. Every record holds eight floats between 0.3 and 1.0 and three pointers
into the image. STATIC for the table and the lookup, UNKNOWN for the fields. The
records below belong to the controls on this page. The other records belong to
widgets outside it.

| Record | Key |
|---:|---|
| 2 | ScrollBar:LeftButton |
| 3 | ScrollBar:RightButton |
| 4 | ScrollBar:VerticalSlidingThumb |
| 5 | ScrollBar:HorizontalSlidingThumb |
| 6 | ScrollBar:UpButton |
| 7 | ScrollBar:DownButton |
| 8 | ScrollBar:VerticalBackground |
| 9 | ScrollBar:HorizontalBackground |
| 10 | TextBox:HorizontalScrollBar:LeftButton |
| 11 | TextBox:HorizontalScrollBar:RightButton |
| 12 | TextBox:HorizontalScrollBar:HorizontalSlidingThumb |
| 13 | TextBox:HorizontalScrollBar:HorizontalBackground |
| 14 | TextBox:VerticalScrollBar:VerticalSlidingThumb |
| 15 | TextBox:VerticalScrollBar:UpButton |
| 16 | TextBox:VerticalScrollBar:DownButton |
| 17 | TextBox:VerticalScrollBar:VerticalBackground |
| 26 | ScrollViewer:HorizontalScrollBar:LeftButton |
| 27 | ScrollViewer:HorizontalScrollBar:RightButton |
| 28 | ScrollViewer:HorizontalScrollBar:HorizontalSlidingThumb |
| 29 | ScrollViewer:HorizontalScrollBar:HorizontalBackground |
| 30 | ScrollViewer:VerticalScrollBar:VerticalSlidingThumb |
| 31 | ScrollViewer:VerticalScrollBar:UpButton |
| 32 | ScrollViewer:VerticalScrollBar:DownButton |
| 33 | ScrollViewer:VerticalScrollBar:VerticalBackground |
| 42 | TextBox:Background |
| 52 | TabItem:Background_Header |
| 53 | TabControl:Background_SelectedContent |
| 54 | TabControl:Background_TabPanel |
| 56 | LogControl:Background |
| 57 | LogControl:WaitCursor |
| 58 | LogControl:HorizontalScrollBar:LeftButton |
| 59 | LogControl:HorizontalScrollBar:RightButton |
| 60 | LogControl:HorizontalScrollBar:HorizontalSlidingThumb |
| 61 | LogControl:HorizontalScrollBar:HorizontalBackground |
| 62 | LogControl:VerticalScrollBar:UpButton |
| 63 | LogControl:VerticalScrollBar:DownButton |
| 64 | LogControl:VerticalScrollBar:VerticalSlidingThumb |
| 65 | LogControl:VerticalScrollBar:VerticalBackground |

## Part keys set by the constructors

Each row is a `push` of a string address in the named constructor or accessor.
The key rows assign a skin key to an object. The name rows give a template part
its name. STATIC.

| Control | String | Role | String VA | Reference VA |
|---|---|---|---|---|
| TabControl | TabControl:Background_TabPanel | Frame key of the TabControl | 0x01081150 | 0x009BC430 |
| TabControl | TabControl:LeftButton | Key of the RepeatButton at +0x4AC | 0x0108118C | 0x009BC681 |
| TabControl | TabControl:RightButton | Key of the RepeatButton at +0x860 | 0x010811A4 | 0x009BC701 |
| TabControl | PART_SelectedContentPanel | Name of the panel at +0x25A0 | 0x010811BC | 0x009BC810 |
| TabControl | TabControl:Background_SelectedContent | Frame key of the panel at +0x25A0 | 0x010811D8 | 0x009BC853 |
| TabControl | TabControl | Type name | 0x01081144 | 0x009BC3E8 |
| TabItem | TabItem:Background_Header | Frame key of the TabItem | 0x01080A7C | 0x009BB230 |
| TabItem | TabItemBorder | Type name of the header border | 0x01080A98 | 0x009BB04D |
| ScrollViewer | ScrollViewer | Type name | 0x0107302C | 0x00973589 |
| ScrollViewer | ScrollViewer:Background | Background key | 0x0107303C | 0x009735D2 |
| ScrollViewer | PART_HorizontalScrollBar | Template part | 0x01073054 | 0x00970973 |
| ScrollViewer | PART_LeftButton | Template part | 0x01073070 | 0x009709C8 |
| ScrollViewer | PART_RightButton | Template part | 0x01073080 | 0x00970A21 |
| ScrollViewer | PART_Track | Template part | 0x01073094 | 0x00970A7E |
| ScrollViewer | PART_Thumb | Template part | 0x010730A0 | 0x00970AC8 |
| ScrollViewer | PART_VerticalScrollBar | Template part | 0x010730AC | 0x00970B63 |
| ScrollViewer | PART_UpButton | Template part | 0x010730C4 | 0x00970BB8 |
| ScrollViewer | PART_DownButton | Template part | 0x010730D4 | 0x00970C11 |
| ScrollViewer | PART_Track | Template part | 0x010730E4 | 0x00970C6E |
| ScrollViewer | PART_Thumb | Template part | 0x010730F0 | 0x00970CB8 |
| TextBox | TextBox | Type name | 0x0106EBC4 | 0x0095C76E |
| TextBox | TextBox:Background | Background key | 0x0106EBCC | 0x0095C7B6 |
| TextBoxBase | PART_ContentHost | Template part | 0x01074D90 | 0x0097D59B |
| TextBoxBase | PART_TextArea | Template part | 0x01074DA4 | 0x0097D5D5 |
| TextBoxBase | TextBoxScrollViewer | Type name of the content host | 0x01074D7C | 0x0097BB0A |
| TextBoxBase | TextBoxScrollInfo | Type name of the scroll info | 0x01074DB8 | 0x0097BC87 |
| TextBoxBase | Caret | Type name of the caret | 0x01074DCC | 0x0097B988 |
| TextBoxBase | Caret:Background | Background key of the caret | 0x01074DD4 | 0x0097B9BA |
| TextBoxBase | PART_Caret | Template part | 0x01074DE8 | 0x0097BA2E |
| LogControl | LogControl | Type name | 0x00FA8EBC | 0x00595EDB |
| LogControl | LogControl:Background | Background key | 0x00FA8EC8 | 0x00595F25 |
| LogControl | PART_WaitCursor | Template part | 0x00FA8EE0 | 0x0059601E |
| LogControl | PART_WaitCursor | Template part | 0x00FA8EF0 | 0x0059608D |
| LogControl | LogControl:WaitCursor | Key of the wait cursor | 0x00FA8F00 | 0x005960AC |
| LogControl | PART_ContentHost | Template part | 0x00FA8F30 | 0x00591410 |
| LogControl | PART_HorizontalScrollBar | Template part | 0x00FA8F44 | 0x0059149E |
| LogControl | PART_VerticalScrollBar | Template part | 0x00FA8F60 | 0x0059153E |

Four of the keys are assigned to the control itself:
`TabControl:Background_TabPanel` to the `TabControl`,
`TabItem:Background_Header` to the `TabItem`, `TextBox:Background` to the
`TextBox` and `LogControl:Background` to the `LogControl`. The call is
`0x00930BA0` with the control as `this`. The `ScrollViewer` constructor passes
`ScrollViewer:Background` to `0x0092F460` with the control as `this`. STATIC.

The scroll bar parts of `ScrollViewer`, `TextBox` and `LogControl` are keyed in
the default part table as `Type:HorizontalScrollBar:Part` and
`Type:VerticalScrollBar:Part`. The `LogControl` accessors look the bars up in
its content host by the paths below. STATIC.

| Path |
|---|
| PART_ContentHost:PART_HorizontalScrollBar:PART_RightButton |
| PART_ContentHost:PART_HorizontalScrollBar:PART_LeftButton |
| PART_ContentHost:PART_HorizontalScrollBar:PART_Thumb |
| PART_ContentHost:PART_HorizontalScrollBar:PART_Track |
| PART_ContentHost:PART_VerticalScrollBar:PART_DownButton |
| PART_ContentHost:PART_VerticalScrollBar:PART_UpButton |
| PART_ContentHost:PART_VerticalScrollBar:PART_Thumb |
| PART_ContentHost:PART_VerticalScrollBar:PART_Track |

The `LogWidget` form binds `ScrollViewer.LineUpCommand` and
`ScrollViewer.LineDownCommand` to `LogControl_Main_1:PART_ContentHost`, so the
content host is a scroll viewer. `TextBoxBase` names its host class
`TextBoxScrollViewer`. INFERRED.

## TabControl

The `TabControl` constructor at `0x009BC270` builds the template as members of
the control. The reading below is of that constructor, which the manifest pins
by hash. STATIC.

| Member | Offset | Class |
|---|---:|---|
| Left arrow button | `+0x4AC` | RepeatButton |
| Right arrow button | `+0x860` | RepeatButton |
| Tab strip | `+0xC18` | TabPanel |
| Template root | `+0x2200` | Grid |
| Template children list | `+0x24A8` | Grid children |
| Selected content panel | `+0x25A0` | SelectedContentPanel |
| Content presenter | `+0x2898` | ContentPresenter |
| Item container generator | `+0x2B5C` | TabControlItemContainerGenerator |
| Control template | `+0x2B84` | ControlTemplate |
| Scroll changed handler | `+0x2C58` | ScrollChangedEventHandler, target `0x009BB320` |

The template Grid has three column definitions with the unit type bytes 0, 2 and
0, and two row definitions with 0 and 2. The definition constructors set the
byte 2 and a value of 1.0 by default, so 2 is one star, and 0 is read as Auto
from the usual unit order. The children are added in the order left button,
right button, tab strip, content presenter. The grid cell
setters at `0x00976C80` (column), `0x00976C40` (row) and `0x00976D10` (column
span) place the right button in column 2, the tab strip in column 1 and the
content presenter in row 1 with a column span of 3. The left button keeps the
default cell, column 0 and row 0. The content presenter shows the
`SelectedContentPanel`. STATIC.

The `TabStripPlacement` property is stored at `+0x4A8` with a default byte of 1.
The enum names for that byte were not read. Both the `TabControl` and the
`TabItem` register it. UNKNOWN.

Scroll arrows. The constructor sets both buttons Collapsed through the
Visibility setter at `0x0093C2A0`, at `0x009BC6D6` for the left button and at
`0x009BC756` for the right button, each after a call to `0x0093C3C0` on the same
button that was not traced. They stay Collapsed until the scroll changed handler
runs. STATIC, covered by the constructor range hash. The scroll changed handler at
`0x009BB320` reads three floats of its event argument at `+0x24`, `+0x2C` and
`+0x44`. They are ExtentWidth, HorizontalOffset and ViewportWidth, which the
event constructor `0x00973FE0` copies from viewer `+0x374`, `+0x37C` and
`+0x3A4`. The handler sets both buttons Visible when the viewport is smaller
than the extent and Collapsed otherwise. It enables the left button when the
offset is not zero and the right button when the offset plus the viewport is
smaller than the extent. The Visibility setter at `0x0093C2A0` stores to the
property at `+0x158`. STATIC. Whether the arrows show for the two `LogWidget`
tabs depends on the measured header widths, which this page does not compute.

Selection. `Selector` stores `SelectedIndex` at `+0x480` with a default of `-1`.
The items handler at `0x009BBD10` runs the base handler at `0x0096F8F0` and then
acts only when the byte at `+4` of its argument is 0. The base handler reads the
same byte as 5 for a reset and as 0 for per-item work, so 0 is INFERRED to be
the add action. The handler takes the last item, at the count less 1, through
`0x00961420`, which gives no item for a negative index, and casts it to `TabItem`
through the CRT dynamic cast at `0x009DA6CC`, INFERRED from the `Object` source
and `TabItem` target descriptors it takes. A missing or non-`TabItem` item ends
the handler. STATIC for the branches.

- `SelectedIndex` is `-1` and there is at least one item: a `TabItem` whose
  Visibility byte at `+0x158` equals 2 is selected through `0x0096EC00` with its
  index and the flags 0 and 1, and the handler ends. A `TabItem` with any other
  Visibility returns at once, so it is neither selected nor appended.
- `SelectedIndex` is not `-1`, or there are no items: the content element comes
  from `0x009BAA00`, which returns the member at `TabItem +0x10DC`, INFERRED to
  be the content element. When the element's field at `+0x240` already holds the
  panel at `+0x25A0` the handler ends. Otherwise it appends the element to the
  children list at `+0x2848` through `0x0068B9F0`, signals the change through
  `0x00813050` and the list's callback when one is set, and sets the element
  Hidden by passing the Visibility byte 1 to `0x0093C2A0`. INFERRED that the
  field at `+0x240` is the parent. With no items the cast gives no item and the
  handler ends.

The selection changed handler at `0x009BBB00` sets `IsSelected` false on removed
items and true on added items. For each added item it appends its content to the
`SelectedContentPanel` children unless the field at `+0x240` already holds the
panel, sets the content Visible, and for removed items it sets the content
Hidden. STATIC for the calls, INFERRED for the content element.

Tab headers. The `TabItem` constructor at `0x009BB0F0` creates a `TabItemBorder`
and keys itself with `TabItem:Background_Header`. `TabItem` registers
`IsSelected` and `TabStripPlacement`, and `HeaderedContentControl` supplies
`Header`. The [tab header selection](../input/sqwt-tab-header-selection.md#selected-header-status-and-skin)
page records the status value of a selected header. That the status picks the
skin slot of the same number is INFERRED there.
The install gives `TBI_basis_header` the skins `TBI_basis_header_N` for Normal,
`_A` for Active, `_H` for Hover and `_R` for Reserved.

Tab strip layout. `TabPanel` derives from `ListBox`. Its orientation and header
placement are on the
[tab header selection](../input/sqwt-tab-header-selection.md#header-placement)
page. Header width remains UNKNOWN.

The `LogWidget` template addresses the panel by the path
`TabControl_Log:PART_SelectedContentPanel` and the headers by
`TabControl_Log:TabItem_1` and `TabControl_Log:TabItem_2`, so those names are
part of the contract. The panel path animates `VisualOpacity` in storyboards.
INFERRED.

### Layout of hidden tab content

STATIC. `SelectedContentPanel` runs child measure at `0x0092A2A2 -> 0x0093CD90`
and child arrange at `0x0092A384 -> 0x0093A870` for each child returned by
its enumerator. The child wrappers compare the local Visibility byte at
`+0x158` with zero. In measure, `0x0093CE91` and `0x0093CFA7` choose a zero
size for `Collapsed` and call the child's measure override for nonzero
values. Arrange at `0x0093A8C1` selects a zero rectangle for `Collapsed` or
the caller's rectangle otherwise. On the arrange dispatch path, `0x0093A9AF` skips
the rectangle cache write for zero, and the override call at `0x0093A9E4`
uses the selected rectangle. Thus `Hidden` (1) can take the same local
measure and arrange paths as `Visible` (2).

Reproduce the calls and branches with LLVM objdump 21.0.0 i386 disassembly
of the [pinned executable](#identity-and-method). The separate
[ListBox generation pass](sqwt-listbox-constructed-parts.md#finite-visible-range-predicate-and-search-qualification)
still requires a nonzero viewport height, a generator and any applicable
virtualization predicates. The actual viewport and attached KeyConfigControl
set for any hidden Keyboard tab during the Type A refresh remain UNKNOWN.

## ScrollViewer and ScrollContentPresenter

The `ScrollViewer` constructor at `0x00973190` registers its properties and
keys itself with `ScrollViewer:Background`. The part names below belong to its
template, which two builders at `0x00970940` and `0x00970B30` create.
`HorizontalScrollBarVisibility` is stored at `+0x3B0` with a default of 1, and
`VerticalScrollBarVisibility` at `+0x3B2` with a default of 3. STATIC.

`TextBoxScrollViewer` derives from `ScrollViewer` and uses its measure and
arrange. The content host of `TextBox` and `LogControl` is therefore a
`ScrollViewer` for layout. STATIC.

The viewport, extent and offset properties are registered on both
`ScrollViewer` and `ScrollContentPresenter`. The presenter keeps the extent from
its measure and the viewport from its arrange, as described in the layout rules.

Scroll info update. The function at `0x00973660` takes a viewport size, an
extent size and the two offsets. It stores them in the properties below, derives
the scrollable sizes, and sets the computed visibility of each bar. When the
horizontal bar part at `+0xC74` is absent it stores the horizontal offset itself,
and likewise the vertical offset with the bar part at `+0xC78`. When a bar part
exists it sets the bar Visibility, sets Maximum to the scrollable size, sets
ViewportSize to the viewport and sets Value to the offset. The Value setter
`0x00966C00` is called at `0x00973992` for the horizontal bar and at `0x009739F0`
for the vertical bar. The update does not write LargeChange. STATIC. The
[scroll extent](sqwt-scroll-extent.md#publishing-an-update) page owns the update
order and the way the viewer offset then follows the bar Value.

| Property | Offset | Value |
|---|---:|---|
| ExtentHeight | `+0x36C` | extent height |
| ExtentWidth | `+0x374` | extent width |
| HorizontalOffset | `+0x37C` | horizontal offset argument |
| VerticalOffset | `+0x384` | vertical offset argument |
| ScrollableHeight | `+0x38C` | extent height less viewport height, floor 0 |
| ScrollableWidth | `+0x394` | extent width less viewport width, floor 0 |
| ViewportHeight | `+0x39C` | viewport height |
| ViewportWidth | `+0x3A4` | viewport width |
| ComputedHorizontalScrollBarVisibility | `+0x3AC` | from the mode at `+0x3B0` |
| ComputedVerticalScrollBarVisibility | `+0x3AE` | from the mode at `+0x3B2` |

The computed visibility uses the Visibility values below (0 Collapsed, 1 Hidden,
2 Visible) and the mode and extent against viewport as follows.

| Mode | Value | Extent fits the viewport | Extent exceeds the viewport |
|---|---:|---|---|
| Auto | 0 | Collapsed | Visible |
| Disabled | 1 | Collapsed | Collapsed |
| Hidden | 2 | Hidden | Hidden |
| Visible | 3 | Visible | Visible |
| AutoHidden | 4 | Hidden | Visible |

STATIC. The `LogWidget` chat menu `ScrollViewer` sets `Auto`, so its bar shows
only while its content exceeds the viewport, and each `LogControl` sets
`AutoHidden`, so its bar stays Hidden until the log exceeds the viewport.
See [the local layout branches](#layout-of-hidden-tab-content) for how measure
and arrange use the element's Visibility. INFERRED.

The scrollbar visibility text is parsed by `0x00914460` and written by
`0x00914500`. The compare is the C-locale ASCII case-folding compare at
`0x009D2346`, with a locale-aware path at `0x009D237B` that the code takes when
the global at `0x01363F24` is nonzero. STATIC.

| Text | Value |
|---|---:|
| Auto | 0 |
| Disabled | 1 |
| Hidden | 2 |
| Visible | 3 |
| AutoHidden | 4 |

The Visibility text is parsed by `0x00914580` and written by `0x009145F0`.

| Text | Value |
|---|---:|
| Collapsed | 0 |
| Hidden | 1 |
| Visible | 2 |

`False` maps to Collapsed and every other text maps to Visible, including
`True`, `Visible` and the empty text. STATIC.

The parser pushes `Collapsed` (`0x01068728`), `Hidden` (`0x01068734`) and
`False` (`0x0106873C`) in turn and compares each with the incoming text through
the compare entry `0x009D244E` at `0x00914592`, `0x009145B4` and `0x009145D6`.
With the global at `0x01363F24` zero and both pointers non-null, that entry
jumps to the ASCII case-folding compare `0x009D2346`. Visibility text compares
fold ASCII case, so `collapsed` and `FALSE` give 0 and `hidden` gives 1.
STATIC. The decoded install uses the lowercase spelling, for example on the
two TextBlocks of `system/bootup/CharacterSelection.form` that carry
`Visibility="collapsed"`, one of them `TextBlock_Title`. Those elements start
Collapsed. INFERRED.

## TextBox and LogControl

`TextBox` derives from `TextBoxBase`, which derives from `Control`. `LogControl`
derives from `TextBox`. The `TextBox` constructor at `0x0095C300` keys the control
with `TextBox:Background`. `TextBoxBase` creates a `TextBoxScrollViewer` named
`PART_ContentHost`, a `TextBoxScrollInfo` named `PART_TextArea` and a caret.
The [native local-hit profile](sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query)
joins that constructor and name to its callback tables. The caret is named `PART_Caret` and keyed `Caret:Background`. No
installed style file defines a `Caret` widget, and the default part table has no
caret record. The [plain caret draw](#plain-logwidget-caret-rectangle)
uses a separate solid rectangle.

A `TextBox` holds a `Sqwt::DocumentModel::TextDocument`. The chat input sets no
`Text`, and every installed `TextBox` element sets `CaretIndex`. INFERRED.

`LogControl` adds the properties in the registered names table below. The chat
log window page records a per-frame update that feeds the control from the log
module, so the form carries no line text. The `LogWidget` form sets the
presentation values `FontSize`, `FontEdge`, `FontEdgeColor`, `LogFormat`,
`LogFormat2`, `IndentHasName`, `IndentNoName` and `LinesPerSec`. The
`LogControl` constructor creates a wait cursor named `PART_WaitCursor` keyed
`LogControl:WaitCursor`. Painting the lines is outside this page, see the open
questions.

### Text area document metrics

STATIC. Focused Ghidra CLI instruction walks and original PE table/RTTI reads
join the owned TextBoxScrollInfo receiver S to its TextBox-derived owner T.
Construction forms S=T+0x1010 at `0x0097D474`, calls `0x0097BB70` at
`0x0097D4C8` and stores T at S+0x2A8 at `0x0097BC06`.
Primary table `0x010754DC` has COL `0x0117D848`, offset zero, descriptor
`0x012E4CC0`, `.?AVTextBoxScrollInfo@TextBoxBase@Primitives@Controls@Sqwt@@`.
Its measure cell +0xDC, `0x010755B8`, selects `0x0097A9E0`.

After its template-child visits, measure calls current owner primary +0x154
at `0x0097AA44`. Retained TextBox table `0x0106EDB4` selects `0x00956C10`
through cell `0x0106EF08`, returning [T+0x1978]. The TextBoxBase table instead
selects `0x00979EE0`, which returns zero. This stored-document join requires
the concrete current table, surviving fields and completed earlier calls.

For ordered widths, a negative value or one above current
float[[`0x01356E10`]+0x1C4] selects an alternate branch. It calls the owner
getter again, dispatches +0x58 on that returned document and uses the result
if nonnull. On the other branch, byte S+0x590 nonzero permits a document +0x0C call
with requested width minus S+0x584. Getter stability, the threshold's meaning
and unordered comparison behavior are not generalized here.

With selected nonnull document P, calls `0x0097AABF` and `0x0097AAD2` read
width through P+0x40 and height through P+0x44. Only width receives the
S+0x584 addition at `0x0097AAC1`. An initial null document returns current
S+0x2C8/+0x2CC at `0x0097AAF2..0x0097AB0D`. Constructor stores zero those
fallback fields and S+0x584/+0x590, without fixing their later values.

The admitted default TextBox construction branch, with no supplied document,
calls LineTextDocument constructor `0x0098D6A0` at `0x0095C70F`, then
WrapTextDocument constructor `0x0098DAA0` at `0x0095C725`. The chosen pointer
is stored at T+0x1978 at `0x0095C75E`. Wrap stores its Line at W+0xAC at
`0x0098DB84`. Its +0x58 getter `0x0098C1B0` returns that field, while Line's
`0x0098C0F0` returns zero. Allocation, construction and current-table
conditions remain necessary.

| Document | Primary table | Height cell +0x44 | Observed returned height |
| --- | --- | --- | --- |
| WrapTextDocument | `0x01077C6C` | `0x01077CB0` -> `0x0098C2C0` | float32(float[W+0x64] - int32[[W+0x90]]) |
| LineTextDocument | `0x01077C0C` | `0x01077C50` -> `0x0098C020` | float32(float[C+0x38] - int32[[L+0xA0]]) |

For the Line equation, C=[L+0x68] retains its constructed container L+0x28.
Container table `0x01077BD4`, +0x2C cell `0x01077C00`, selects
`0x00A2C590` to read C+0x38. Both height getters subtract a signed integer
through the stored pointer and round through a float temporary.
Constructor helpers on W+0x30 and C+4 store zero to W+0x64 and C+0x38 at
`0x0098E845` and `0x0098E705`, respectively.

Wrap construction calls Line +0x54 with W and zero at `0x0098DB98`.
Selected method `0x0098D960` stores W at L+0x8C and tests the second
argument's byte against 1. Constructor zero skips its selected `0x0098CFE0`
call. Other initialization and layout effects are not excluded.

Current integer adjustments, empty-source shaping, admitted rows, font metrics,
cache population and final outer size remain unknown. Empty source text is
not equated with an empty row container. These getters establish neither
unconditional zero height nor a minimum font-line height for empty text.

### LogWidget declared hit filters

OBSERVED asset structure. The standard `widget/LogWidget.form` has two
LogControls, `LogControl_Main_1` at form line 32 and
`LogControl_Main_2` at line 35. Their direct XML parents are
TabItem_1 and TabItem_2, under TabControl_Log at line 30.
That TabControl declares IsHitTestVisible False. Neither LogControl
has a local hit, visibility, enable or FontType declaration.
Omission supplies no default or runtime value.

The form merges only `widget/LogWidget.tpl` at line 5. Its Window
selects ControlTemplate_Window, whose ContentPresenter at template
line 3 declares ClipToBounds False. Both LogControls select
Style_LogControl at form lines 32/35. That style at template lines
271 through 281 contains a Talker/LastCategory trigger and no
Template or hit-filter Setter. Neither file declares a LogControl
ControlTemplate or a PART_TextArea element.

The Window template names these separate history targets:

- `LogControl_Main_1:PART_ContentHost:PART_TextArea`
- `LogControl_Main_2:PART_ContentHost:PART_TextArea`

Each event declaration below contains IsHitTestVisible Setters targeting
the outer LogControl, its PART_ContentHost and its PART_TextArea,
in that order for main 1 and then main 2.

| Window event | Value | Main 1 control / host / area lines | Main 2 control / host / area lines |
| --- | --- | --- | --- |
| Activated, template line 17 | True | 20 / 21 / 22 | 23 / 24 / 25 |
| Deactivated, template line 27 | False | 34 / 35 / 36 | 37 / 38 / 39 |
| Shown, Name WindowOpen, template line 41 | False | 45 / 46 / 47 | 48 / 49 / 50 |

The assets provide no Setter on TabControl_Log itself. Header writes
on TabControl_Log:TabItem_1/2 and editor writes on
TextBox_ChatInput:PART_ContentHost:PART_TextArea have distinct
targets. The history paths above name native-created parts rather
than XML clones. Their constructor/type relationship is separate
from selected runtime instances, parentage and arranged rectangles.

| Named container | Bytes | SHA-256 | Decoded bytes | Decoded SHA-256 |
| --- | --- | --- | --- | --- |
| `widget/LogWidget.form` | 12323 | `0a5cf3d560a7fa4e32d6363a9a4efffba628ca45ec166af7b95c53243eae29fe` | 12315 | `a7c64d3fd69b4b2bdf5bfeadb6536d6d6052284afcd60f7baf252b1316707f88` |
| `widget/LogWidget.tpl` | 21543 | `1db2198b63cc37f8bbd6131e8029153a5a57bb529803bb865549f9e8a078c112` | 21535 | `508b182fba0991a501b3aa581044d1fdfe8620b2a114d541606bbe9a34d3effc` |

`xivl-tools` revision `f2a9a2b5a6a4c450458db7a493c25fcdcd70aca0`
decoded each complete original basename with
`extract-resource --as sqwt`. Exact `verify-extraction --source`
replays passed. Python Expat supplies the decoded line locations.
These declarations establish neither trigger delivery nor effective
eligibility, script overrides, viewport/clip bounds, actual selection,
scroll behavior or live rendering.

### Ordinary Left and Right in the LogWidget editor

MEASURED. The standard form and template are the two carriers in the
[identity table above](#logwidget-declared-hit-filters). Form line 78
names `TextBox_ChatInput`, selects `Style_TextBox` and seeds
`CaretIndex=0`. Its own key bindings at lines 79-88 name Return, Up,
Down, PageUp and PageDown. The Window binds Control+Left and
Control+Right to tab changes at lines 18-19. Its `ConsumedCommand`
list at line 1 omits both caret commands. The selected text style
at template lines 264-269 handles PressEnterTrigger. These declarations
supply no competing unmodified Left or Right binding.

STATIC. On the pinned executable, WM_KEYDOWN `0x0100` selects
`0x00D31843`. The byte map at `0x0130E1C8` preserves input
codes `0x25` and `0x27`. For an admitted first down with the prior
state bit clear, `0x00D31909..0x00D31916` posts keyboard record
kind 1 with that mapped key. The
[routed keyboard producer](../input/keyboard-movement-bindings.md#routed-key-down-and-key-up)
sends PreviewKeyDown and KeyDown through `0x0091EE90`.
The bounded recipient is the current keyboard-focus interface at
`0x01357020` for the loaded editor. The
[RaptureTextBox construction](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/autotranslate-selection-contract.md#routed-tab-opening-and-escape-dismissal)
identifies its input base at editor `+0xB4`. Input cell `0x00FC1504`
reaches `0x0066BB40`. With completion depth at editor `+0x1A64`
zero, Left and Right pass to base KeyDown at `0x0066BCD9`.

STATIC. RaptureTextBox activation cell `0x00FC15BC` reaches
`0x0095C1B0`, which calls the TextBoxBase activation `0x0097BDF0`.
It constructs two KeyGestures and attaches their KeyBindings to
the editor's input collection at input `+0x28`.

| Key | Gesture setup | Binding setup and command | Collection add |
| --- | --- | --- | --- |
| Left `0x25` | `0x0097BE3E..0x0097BE4E`, gesture `0x0135D798` | `0x0097BEC4..0x0097BEDB`, `TextBoxBase.CaretLeft` at `0x0135DD78` | `0x0097BF20` |
| Right `0x27` | `0x0097C049..0x0097C05D`, gesture `0x0135D598` | `0x0097C0D7..0x0097C0EE`, `TextBoxBase.CaretRight` at `0x0135E098` | `0x0097C134` |

Base KeyDown calls `0x0091F440` at `0x0097A3AC`. Its local
binding pass at `0x0091F4A5` follows the earlier handler and
provider passes. The two bindings have a null command target
and a clear handled-events option. Gesture cell `0x00FC5AB8`
selects `0x0068C5D0`. On the single-key branch it matches the exact
event key at `0x0068C66F`, the zero up flag at `0x0068C602`
and the zero modifier word at `0x0068C674..0x0068C67C`.
The command uses the
[conditional focus route](../input/player-movement-command-origin.md#conditional-command-recipients)
and requires admission of PreviewExecuted and Executed.

STATIC. RaptureTextBox Executed cell `0x00FC1570` selects
`0x0066A3C0`, which passes these commands to `0x0095A980`
at `0x0066A425`. The handler runs the inherited store first and
checks the handled byte at `0x0095A9CE..0x0095A9D4`. The Left
block at `0x0095AAAC..0x0095AAC6` requests current CaretIndex
minus one only above zero. The Right block at
`0x0095AB18..0x0095AB3F` requests index plus one only below
the current document's end. It reads that end through document
virtual `+0x1C`, which the retained WrapTextDocument dispatches
through cell `0x01077C88` to `0x0098C380`. That getter returns
zero for empty row storage, otherwise its retained count at
document `+0x5C` minus one.

Both moving branches use `0x009583A0`, which selects CaretIndex
descriptor `0x0135A5F4` and editor cell `+0x1750`. With an admitted
changed value, `0x00926EE4` writes the index. The ordinal-2 callback
arm at `0x00958FD9` checks the document end again. With its selection
extension bit clear, it requests SelectionStart -1 and SelectionLength
0 before the caret geometry refresh at `0x0095905C..0x00959063`.
The outward arrow at either endpoint bypasses the write.

INFERRED for one admitted key-down in the current writable, focused
standard editor, with short single-line ASCII, no marked ranges,
selection or composition, and no earlier handled or stopped event.
The caret moves one insertion position or stays at the crossed endpoint.
For example, with `ab` at index 2, Left reaches 1 and Right from 1
returns to 2 without replacing the text. The runtime binding collection,
endpoint event handling by other recipients and current caret pixels
remain UNKNOWN.

To reproduce, verify the executable identity and standard SQEX carriers
above. Decode the carriers by basename and inspect the named editor,
Window binding declarations and selected text style with Expat. With
Ghidra CLI 0.2.2 and LLVM objdump 21.0.0, compare the activation calls,
the two operand pairs and their matcher cell, then follow the Executed
handler and CaretIndex writer against the pinned PE section data.

### Shift arrow binding and selection callback

STATIC. TextBoxBase registers two more single-key down gestures in
the same input collection as the ordinary caret arrows. The modifier
table at `0x0094700C-0x00947016` pairs `Shift` at `0x0106D04C` with
`0x04`. The existing matcher compares the exact modifier dword at
`0x0068C674-0x0068C67C` after the key and up-flag checks. The routed
keyboard producer combines the low bit of input `+0x44` into bit 2 at
`0x0055300A-0x00553024`.

| Key and modifier | Gesture setup | Binding and command | Collection add |
| --- | --- | --- | --- |
| Left `0x25` with `0x04` | `0x0097C486-0x0097C49E`, gesture `0x0135D198` | `0x0097C51B-0x0097C532`, `TextBoxBase.CaretLeftSelect` at `0x0135E3B8` | `0x0097C578` |
| Right `0x27` with `0x04` | `0x0097C6AE-0x0097C6C6`, gesture `0x0135CF98` | `0x0097C743-0x0097C75A`, `TextBoxBase.CaretRightSelect` at `0x0135DA90` | `0x0097C7A0` |

The command initializers at `0x00F257F9-0x00F25819` and
`0x00F258F9-0x00F25919` use the names at `0x01074C74` and
`0x01074CAC`. The [generic command route](../input/player-movement-command-origin.md#conditional-command-recipients)
constructs the admitted Executed event using the command itself in
both fields `+0x1C` and `+0x20` (`0x009280B5-0x009280C4`,
`0x00929164-0x00929167`). The editor's PreviewExecuted cell
`0x00FC156C` uses the [handler-store provider](sqwt-command-parameter-consumer.md#dispatch-to-the-handler-store)
at `0x0091CC10`. This function returns when the owner or store is absent
or the received event has `+0x17` set. Otherwise it forwards the owner
and event to the store at `0x0091CC32`. When the caller proceeds after
preview, it constructs a fresh Executed event at `0x009280C4`. That
constructor populates both command fields from the original operand.
`0x00927FDB` saves that operand and `0x00927FF4` and `0x009280B7`
pass it to the two constructors. Changing only the preview command
fields leaves the fresh event's operands intact.

STATIC. The direct calls into registration wrapper `0x00928A90` at
`0x0056FA7B` and `0x0059AABB` belong to slot 4 of the ErrorDialogBase
and MessageDialog families respectively (tables `0x00FA66E0` and
`0x00FA9FD0`). Each route also registers a Click handler against
`0x0135E624` on a control belonging to the dialog
(`0x0056FA5A..0x0056FA5F`, `0x0059AAA2..0x0059AAA7`). The wrapper
installs preview and executed
handlers at `0x00928A39` and `0x00928A4E`. These call paths establish
dialog-side registrations. The stock editor's registered listener set
still needs a recipient-specific trace.

STATIC. If Executed reaches the same RaptureTextBox with either
selection descriptor still at `+0x1C`, the unhandled arm of
`0x0095A980` sets editor `+0x197C` bit 0 at `0x0095A9FC` and
jumps at `0x0095AA03` directly to its clear at `0x0095B3B8`. The branch bypasses
the caret setter and the common Executed handled store. The ordinary
Left and Right branches compare event `+0x20` to their plain
descriptors after this branch.

STATIC. The CaretIndex callback can extend a selection when reached
with that bit set. If SelectionStart is negative, it requests the
previous caret stored at editor `+0x1974` as SelectionStart
(`0x00959024-0x0095903A`). It requests signed SelectionLength
as the new caret minus SelectionStart (`0x0095903F-0x0095904E`),
then updates `+0x1974` to the new caret (`0x00959056`). With the bit
clear, a changed ordinary arrow requests SelectionStart -1 and
SelectionLength 0 on its usual one-position move
(`0x00959001-0x0095901E`). The outward endpoint bypasses the setter.
The plain moves use the current caret and the document endpoints.

STATIC. The same RaptureTextBox's PreviewKeyDown input cell
`0x00FC1500` selects `0x0091C750`. For input interface I at editor
`+0xB4`, the function requires a nonnull I+`0x64` owner, a clear
event `+0x17` byte and a nonnull I+`0x4C` store. It calls store
virtual `+0x04` with that owner and event at `0x0091C76D..0x0091C772`.
This body forwards the event without writing caret or selection state.
The Desktop preview override at `0x004D8600` first calls Window's
`0x009221F0`. Its remaining key cases compare `0x2C` and `0x81`.

STATIC. TextBoxBase activation constructs Home `0x24` and End
`0x23` with modifier zero at `0x0097C266..0x0097C278` and
`0x0097C376..0x0097C388`. The modifier-4 gestures in the same
activation are the four arrows, with writes at `0x0097C498`,
`0x0097C5AC`, `0x0097C6C0` and `0x0097C7D4`.

MEASURED. The identified standard LogWidget form, template and
`common/default.style` declare no PreviewKeyDown or shifted caret
handler. The default style carrier SHA-256 is
`632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0`.
The 310 decoded rows of the selected primary key configuration
contain no command cell naming a preview key or caret command.
[Key configuration carriers](../input/keyboard-movement-bindings.md).
Other profiles and active binding substitutions remain open.

UNKNOWN. The current editor or ancestor store can contain a handler
for PreviewKeyDown descriptor `0x013593A8` or the wildcard ID 59.
The dispatcher at `0x00571520` can invoke a matching virtual
`+0x08` callback. A retained FormElement gate at `+0x27C` can also
inspect the event ID through virtual `+0xAC`.
[Form handler gate](sqwt-command-parameter-consumer.md#dispatch-to-the-handler-store).
The current callback identities and any caret write they make remain
unjoined for the installed editor. The ordinary Select-descriptor arm
above supplies no caret write under its admitted guards.

To reproduce, verify the pinned executable and decode the identified
carriers by basename. Use LLVM objdump 21.0.0 to follow the modifier
table, activation, command construction, Executed branch and caret
callback. Compare the two preview cells and `0x0091C750..0x0091C778`
against PE section data. The checks are static and do not observe the
current handler vectors or selection in a live session.

### Ordinary Control+A selection in the LogWidget editor

STATIC. In the same pinned executable, the modifier parser initializer
at `0x00946FE9..0x00946FF3` pairs `Control` at `0x0106D058` with
word 2. TextBoxBase activation `0x0097BDF0` constructs gesture
`0x0135C998` with key A (`0x41`), modifier word 2, zero range end,
zero up flag and repeat allowance 1 at `0x0097CD18..0x0097CD3A`.
It constructs binding `0x0135C8C0` at `0x0097CDB7..0x0097CDCE`
with a null command target, clear handled-events option and command
`0x0135E458`, then appends it to the editor collection at
`0x0097CE14`. Initializer `0x00F25C79..0x00F25C99` names that
command `TextBoxBase.SelectAll` from literal `0x01074D54`.

The single-key matcher compares the up flag at `0x0068C602..0x0068C608`,
the exact key at `0x0068C66F` and the current modifier dword at
`0x0068C674..0x0068C67C`. Repeat allowance 1 bypasses the repeat
rejection at `0x0068C60E..0x0068C618`. The
[routed producer](../input/keyboard-movement-bindings.md#routed-key-down-and-key-up)
combines the low bit of input `+0x48` into modifier bit 1 at
`0x0055300D..0x00553024`. Map byte `0x0130E209` preserves A.
Physical Control and OS repeat delivery remain unobserved.

STATIC. The targetless binding uses the current keyboard-focus route.
For the current standard RaptureTextBox, Executed forwards to
`0x0095A980` at `0x0066A425`. After the inherited handled check,
`0x0095AFB9..0x0095AFE4` reads the current document's end through
virtual `+0x1C` and invokes the same complete editor's virtual `+0x124`
with `(0, end)`. Cell `0x00FC16B8` selects `0x00958400`. The branch
then reaches the handled store at `0x0095B3B4`. This command arm
permits read-only editors. Focus selects the editor for the
null-target input route.

STATIC. With accepted property writes, `0x00958400..0x0095854B`
first clears SelectionStart and SelectionLength to -1 and 0, then
writes the supplied start and length to complete editor `+0x1740`
and `+0x1748` at `0x009584D3..0x009584F6` and
`0x00958521..0x00958542`. Their descriptors are `0x0135A4C8`
and `0x0135A63C`. The wrappers `0x00958340` and `0x00958370`
select the same descriptors and callback `0x00958ED0` through
`0x00926E80`. Callback table cells `0x009591B8/0x009591BC`
select `0x00958F13/0x00958F7F`, which update selection row caches
`+0x196C/+0x1970` and the selection visual at `+0x1010`.
CaretIndex and prior-caret cell `+0x1974` retain their prior values
through these selection writes and callbacks.

INFERRED for an admitted current focused standard chat editor with
plain single-line ASCII, no marked records, completion, composition,
earlier interception or other property observer changing the state.
For document end N and current caret C, SelectAll requests anchor 0
and signed length N, whose selected end is N. It leaves CaretIndex C
in place. For N=0 and C=0 the
requested range is `(0, 0)` and the caret stays 0. A repeated admitted
command clears and reapplies the same range. Its arm does not read the
repeat operand. Subsequent ordinary Left uses the current caret C under
the [plain-arrow rule](#ordinary-left-and-right-in-the-logwidget-editor).
For example, C=2 in `abcd` selects `[0,4)`, then an admitted plain Left
moves to 1 and clears the selection. The Shift-arrow recipient,
paste, copy and OS repeat timing remain open.

Ghidra CLI 0.2.2 located the functions. LLVM objdump 21.0.0 and direct
PE reads checked the gesture operands, command initializer, current
RaptureTextBox cells, range setter and notification switch. Reproduce
with `0x0097CD18..0x0097CE14`, `0x0095AFB9..0x0095AFEB`,
`0x00958400..0x0095854E` and `0x00958ED0..0x0095906D`.
The standard carrier identities remain those in the LogWidget table.
No retail client ran.

### Pointer selection in the LogWidget editor

MEASURED. The [standard carriers](#logwidget-declared-hit-filters) select
`TextBox_ChatInput` at form line 78. The template's `Log.FadeIn` trigger
at line 185 sets `IsHitTestVisible` true on the editor's
`PART_ContentHost:PART_TextArea` at line 200. The `Log.IsHitFalse`
trigger at line 243 sets it false at line 247. The bounded case here uses
the current writable editor, its attached hit-eligible text area, a
short printable ASCII row, zero completion depth and absent composition.

STATIC. The text area input table `0x010753B4` is at area `+0xB4`.
The generic MouseDown, MouseMove and MouseUp cells are:

| Event | Cell and target | Local action |
| --- | --- | --- |
| MouseDown | `0x01075470 -> 0x0097AB10` | After inherited handling, requires a clear handled byte, changed-button mask 1 at event `+0x40`, owner `IsKeyboardFocusWithin` and owner composition start `+0x1730 <= -1` (`0x0097AB21-0x0097AB45`). Sets the preferred pointer to this input receiver at `0x0097AB4E`, then calls owner slot `+0x170` with the area-local point at `0x0097AB77`. |
| MouseMove | `0x01075430 -> 0x0097AB90` | After inherited handling, requires preferred-pointer equality with this input receiver and owner `IsKeyboardFocusWithin` (`0x0097ABA1-0x0097ABBB`). Calls owner slot `+0x174` with the area-local point at `0x0097ABE4`. |
| MouseUp | `0x01075474 -> 0x0097A2C0` | After inherited handling, unconditionally calls input slot `+0x40` at `0x0097A2D4`. That clears the preferred pointer without another caret sample. |

MouseMove id `0x12` dispatches at `0x0091D385`. The text area table
selects `0x0091C640` to set, `0x0091C4E0` to compare and `0x0091C650`
to clear the preferred pointer. The producer tests this pointer before
its ordinary hit query. The initial down still requires delivery to the
exact text area. [Pointer target and preferred pointer](../input/sqwt-mouse-preview-producer.md#target-selection-and-route-result).

STATIC. The RaptureTextBox owner table `0x00FC1594` joins slots
`+0x170/+0x174` through cells `0x00FC1704/0x00FC1708` to
`0x0095BFC0/0x00956BE0`. The move wrapper sets editor `+0x197C` bit 0
at `0x00956BEF`, calls `+0x170` at `0x00956BF9` and clears the bit
at `0x00956BFB`. Slot `+0x170` maps the point and writes an admitted
changed CaretIndex at `0x0095C02D`, then runs its change notification
at `0x0095C02F`. The [selection callback](#shift-arrow-binding-and-selection-callback)
uses the previously published caret as SelectionStart on the first
admitted changed move if SelectionStart is negative. It requests signed
SelectionLength from that start to the moved caret.

STATIC. Point helper `0x00919BB0` obtains the pointer coordinates and
subtracts the area's and its ancestors' translations
(`0x00919BE0-0x00919BF8`). The editor's mapper `0x0095B670` uses the
current scroll values and selects a document row
(`0x0095B6B3-0x0095B77E`). It lays out text from that row with the
adjusted X as the width argument at `0x0095B823`. With ordered X at
least the fitted first layout row's width, it adds the fitted count
to the document row start (`0x0095B845-0x0095B884`). The subsequent
document end and row checks are at `0x0095B88B-0x0095B8FE`.

On the RaptureFontInterface path, `0x0055B8A8` truncates the supplied
width to an integer cap. A zero count takes a second fit with a
character cap at `0x0055B8F4-0x0055B92E`. In the BitmapFont branch,
slot `+0x24` reaches `0x00CC04C0` and forwards to
`+0x28 -> 0x00CC0220`. For the plain glyph arm, the width comparison
at `0x00CC0362-0x00CC037E` advances the count while accumulated width
including the full glyph advance is at most the cap. Break policy can
then adjust the count (`0x00CC038C-0x00CC03F3`).

INFERRED. If the focused down publishes a changed caret with extension
clear and a later preferred-pointer move publishes another position in
the same row, the range spans those positions. The local MouseUp clears
the preferred pointer and leaves the range set if inherited handlers and
providers leave it alone.

#### Plain selection rectangle

STATIC. TextBox change dispatch `0x00958ED0` updates the cached
selection row indices at `+0x196C/+0x1970`. A changed nonnegative
SelectionStart maps through document slot `+0x20` and writes both
indices (`0x00958F4F..0x00958F6F`). A changed SelectionLength with a
nonnegative start maps SelectionStart plus the signed length and
writes the second index (`0x00958F7F..0x00958FAF`). Both routes call
the TextArea's redraw request slot `+0x5C`, cell
`0x01075538 -> 0x0093B130`. The length callback requests SelectionStart
-1 if the changed length reaches zero (`0x00958FBA..0x00958FCF`).

The ordinary TextArea draw checks for nonnegative cached start row,
nonzero SelectionLength, and negative composition start
(`0x0095A78F..0x0095A7B2`, getter `0x0097A330` reads `+0x1730`).
It visits the selected row only within the inclusive ordered
cached row indices (`0x0095A7B8..0x0095A7D8`). It then calls the
editor's slot `+0x178` at `0x0095A84B`. The RaptureTextBox cell
`0x00FC170C` selects `0x00956E20`. The same selector is in the base
TextBox table at `0x0106EF2C`.

STATIC. The rectangle routine orders the two character positions
SelectionStart and SelectionStart plus signed SelectionLength
(`0x00956E48..0x00956E5E`). For one selected row it obtains the
document positions of both endpoints via slot `+0x3C`
(`0x00956F1C..0x00956F4D`). This is the same
[measured prefix position](#plain-logwidget-caret-rectangle) that the
caret uses, from WrapTextDocument cell `0x01077CA8 -> 0x0098C530`.
Let the two X values be L and R and the TextArea row origin be (X, Y).
The rectangle is (X + L, Y, R - L, line height)
(`0x00956F4F..0x00956FA9`). With default alignment the first row in
the draw loop has X equal to minus the horizontal view offset and Y zero
(`0x0095A605..0x0095A69F`). Selection height comes from editor
`+0x1964`. Its admitted font refresh
(`0x0095C0F9 -> 0x0095BE50`) stores the sample font height plus the
sample's integer spacing at `0x0095BEE2..0x0095BF06`.
[Line height calculation](logcontrol-key-wait.md#page-row-count).

STATIC. The routine constructs a SolidColorBrush (table
`0x0106EC34`) with lanes (1, F, 0, F), where F is float32
`0x3F333333` at `0x00FB9310` (`0x00956E76..0x00956E94`).
It calls `0x0098B490` at `0x009570C1` with that brush and the
rectangle. Brush slot `+0x08` selects `0x009A2E50`. The command
producer `0x0054D640..0x0054D6AB` forwards the lanes in order
1, 2, 3, 0 to DrawRectangle, giving its (red, green, blue, alpha)
input (F, 0, F, 1) before current draw-state multiplication and
vertex quantization. The executor uses the same
[untextured rectangle path](#plain-logwidget-caret-rectangle) as the
caret, through `0x00696C00 -> 0x00CA5760`.

The rectangle is appended before the normal row glyphs
(`0x0095A84B` before `0x0095A907`). Those glyphs still use the
ordinary FontColorBrush. This rectangle shares the TextArea peer
stream and its effective clip. WindowContext submits a scissor for
an admitted bounded clip (`0x008CE832..0x008CE838 ->
0x008CBF15..0x008CBF2C`). When the attached Caret has its ordinary
child context and both streams draw, the row stream executes
before the Caret's child stream (`0x008CEB32`, `0x008CEB85`).
The zero length branch emits no selection rectangle.

INFERRED for a realized first plain ASCII row with the stock
alignment, matching retained font and no composition. The range
paints a solid magenta rectangle behind the row text, across the
measured advances between the two selected boundaries. The caret
retains its own draw phase. The live clip, final screen pixels,
and behavior with other row or text shapes remain UNKNOWN.

To reproduce, authenticate the pinned executable above. With
LLVM objdump 21.0.0, follow the property callbacks, row draw gate,
single-row rectangle arm and brush dispatch, and read the dispatch
cells and float literal through the file-backed PE sections. Ghidra
CLI 0.2.2 provides cross references for the row and font refresh
functions. The disclosed intervals and dispatch targets are VAs.

#### Default English bitmap fit

INFERRED for the [stock editor attachment and font handle](https://github.com/XIVLegacy/xivl-client-structs/blob/6d8200b91e79f5486dfe979dfeb4ac7043598724/docs/autotranslate-selection-contract.md#stock-logwidget-font-and-marker-size).
The standard form's Window supplies FontSize 14 and the editor has no
local FontType or FontSize. With the stock inherited properties and
unit scale retained, the handle is (type 0, size 14). In ordinary game
mode 2 with an empty configured font face and ready font data, the
[font module](bitmap-font-source-request.md#application-configuration-inputs)
selects BitmapFont and source `0x000C0002`. This family selection follows
the handle and module mode. The English language selection also supplies
a separate delimiter string.

STATIC. TextBox activation calls `0x0095C050` at `0x0095C1FA`. With
editor `+0x20` bit 0 set, it copies the current Control font handle
`+0x2CC` through `0x005904C0` and `0x00988130` into its FontAttribute
at `+0x17E0` (`0x0095C0A2..0x0095C0C9`). The point mapper passes
that same attribute at `0x0095B821`. The temporary layout copies it
at `0x00936B8D -> 0x00590590`, including the handle at attribute
`+0x14`. Layout dispatch `0x00987FC0` resolves the retained handle.
On a cache miss, the
[constructor-selected interface and module](sqwt-font-size-property-bridge.md#cf-03-constructor-selected-module-dispatch)
receive the same two bytes. RaptureFontInterface cell `0x00FA2B64`
selects `0x0055B3E0`. It reads the retained BitmapFont pointer at
RaptureFontInterface `+4`, whose fit cell selects
`0x0110C1C4 -> 0x00CBFE30 -> 0x00CC2190`.

STATIC. At `0x0095C08E`, the TextBox refresh passes its Control
style dword at `+0x324` to `0x005904C0`. The style becomes
FontAttribute `+0x1C` at `0x0059053B`. The retained editor copy at
`0x0095C0CE..0x0095C0D1` and the temporary layout copy at
`0x005905ED..0x005905F0` preserve it. The point mapper also supplies a
zero optional attribute at `0x0095B802`. The layout stores it at
`0x00936B75` and forwards it through `0x009884A9..0x009884D8` and
`0x00987FC0`. The cast at `0x0055B4C8 -> 0x009DA6CC` returns zero
for this input (`0x009DA6D8..0x009DA6E6`).

On that branch, `0x0055B569..0x0055B587` reads the style through
FontAttribute `+4` and sets flag bit `0x02` exactly when style bit
`0x04` is set. The line setup passes those flags at `0x0055B7F8`
to the state constructor, which writes P `+0` at `0x00557845`.
The bitmap fit copies them to processor `+0x28` at `0x00CC21EB`.
The run measurement and overflow fit pass the same flag pointer at
`0x00CC0AC9` and `0x00CC0B0E`. Both routes reach the scalar glyph
lookup via `0x00CAC1BC -> 0x00CA6490` for a short plain ASCII letter
run. See the [run measurement handoff](bitmap-font-text-key-consumers.md#selected-measurement-handoff)
and the overflow scalar call at `0x00CC0360`.

INFERRED. In the standard LogWidget, the Window declares FontEdge True
and the named editor chain declares no local override. With the
[FontEdge inheritance copy](sqwt-font-property-inheritance.md#inheritance-gates)
admitted and its [Control style update](sqwt-font-edge-property-bridge.md#fe-01-named-descriptor-and-conditional-callback)
effective before the editor attribute refresh, the default English bitmap
fit passes bit `0x02` to glyph lookup. With the retained style bit
`0x04` clear, the same fit passes bit `0x02` clear. This is a
measurement path. The visible draw dispatch and its flag overrides are
[separate](bitmap-font-edge-text-dispatch.md).

STATIC. The [language index](sqwt-form-locale-resolution.md#verdict)
reaches application `+0x38` through getter `0x004B68A0`
(`0x004B2E59..0x004B2E66`). Initialization passes that field to
`0x00D34DC0` and gives the returned delimiter pointer to
`0x00F8CBDC -> 0x00C96FA0` (`0x004B351A..0x004B3532`).
English index 1 selects cell `0x0130E7A4 -> 0x01110670`.
The NUL-terminated string has two bytes and no member in either ASCII
letter range `0x41..0x5A` or `0x61..0x7A`. The module retains this
pointer at `+0x0C`. BitmapFont copies it to its processor's `+0x58`
at `0x00C97296..0x00C972A8`. The setter updates existing fonts at
`0x00C96FF7..0x00C97002`. Both the ordinary run and the overflow fit
use that delimiter (`0x00CC1E3E`, `0x00CC0AF5`).

In the overflow fit, `0x00CC0396..0x00CC03C6` selects
`0x00CC0080` with the nonempty English string. Only the empty-string
branch reaches `0x00CC0100`. Its NUL-terminated word lists at
`0x0110D864` and `0x0110D8C0` contain no ASCII letters, and its
list at `0x0110D910` contains exactly the uppercase letters I, V
and X. The nonempty English branch tests the configured delimiter
and values above `0xFF` (`0x00CC00BB..0x00CC00EB`).

STATIC. The temporary layout's height argument comes from the font's
own `+8` result via `0x00988090 -> 0x005546F0`
(`0x0095B7E0..0x0095B823`). The
[width-fit state](logcontrol-line-format.md#line-fitting) independently
uses the same font's `+8` result as its initial bitmap height cap.
The fit advances y by that value plus P `+0x2C`. That field receives
FontHeightSpacing through Control `+0x2F0`, FontAttribute `+0x28`
and the state constructor (`0x00938DB4..0x00938DCB`,
`0x0095C082..0x0095C0E3`, `0x0055B7FF..0x0055B81E`, `0x00557873`).
The standard editor declares zero spacing. If the wrap callback
accepts a partial run, its recursive call stops at that cap
(`0x00CC0B88..0x00CC0BB7`, `0x00CC0A84..0x00CC0A93`).
The containing layout also stops when the first fit's returned height
reaches the supplied height (`0x0055BA66..0x0055BA8A`). Thus, with
positive font height and zero spacing, the fit count used by
`0x0095B884` belongs to the first row.

INFERRED for the retained English delimiter and a short single run of
letters `A..Z` or `a..z`, with ready glyphs and positive advances.
The width-fit callback admits the whole run if its width is at most
the integer cap (`0x00CC0ACB..0x00CC0ADA`). On overflow, the
glyph loop determines how many full advances fit. The delimiter
search finds no boundary and returns -1 (`0x00CC00E4..0x00CC00EB`).
The fit writes that raw glyph count through the pointer to processor
`+0xB8` (`0x00CC03CB..0x00CC03E5`). The callback exits on the
nonpositive result before counting a character (`0x00CC0B10..0x00CC0B52`).
The fit exports the raw count as P `+0x4C` at `0x00CC22C8..0x00CC22D7`.

The layout retries with width `0x7FFFFFFF` and the returned count as
its character cap (`0x0055B8F4..0x0055B930`). A positive cap fits that
prefix (`0x00CC1E62..0x00CC1F84`). A zero cap becomes unlimited in
the fit setup (`0x00CC21C6..0x00CC21D4`), so the retry can fit the
entire row. The original adjusted X still has to reach the retry
row's width at `0x0095B85E..0x0095B86C`. Below the first full
advance that test leaves the caret at the row start.

For finite adjusted X in the admitted text area, the resulting index
is the count of consecutive full glyph advances within X, capped by
the document end. Equality advances the caret. For example, with
`abcd`, a point at the measured width of `ab` selects index 2,
and a point just below that width selects index 1. The thresholds
use the integer glyph widths from
[the bitmap scalar consumer](bitmap-font-scalar-advance-consumers.md#scalar-widths-and-pen-relation).
The mapper reads the resulting row width through `0x00CC22E0`,
`0x0055B9F2..0x0055BA0E` and `0x005566E9`.

UNKNOWN. Rows containing separators, nonletter break-policy cases,
other configured fonts, selection painting, final pixel boundaries,
focus changes and other capture owners remain open.

To reproduce, verify the pinned PE and named carrier hashes above. Inspect
the two template gates with Expat and read the input and owner vtable cells
through the PE section table. With LLVM objdump 21.0.0, follow down, move
and up through the preferred-pointer helpers, changed-index callback and
font fit calls. For the default font join, read the little-endian cells
`0x00FA2B64`, `0x00F8CBDC`, `0x0130E7A4` and `0x0110C1C4`.
Compare the NUL-terminated English string and fallback word lists
above against both ASCII letter ranges. Follow the nonempty delimiter
branch through `0x00CC0080..0x00CC00F4`, the count write at
`0x00CC03DF`, and the retry at `0x0055B8F4..0x0055B944`. Confirm
the character-cap conversion and first row width check.

#### Default English bitmap draw advance

STATIC. TextBoxScrollInfo draw cell `0x01075564 -> 0x0097A250`
forwards the drawing context to its owner virtual `+0x16C`. TextBox
cell `0x0106EF20` selects `0x0095A440`. For an admitted ordinary row,
`0x0095A865..0x0095A907` builds a FontColorBrush and a fresh
FontAttribute, with the current editor handle from `+0x2CC` and style
from `+0x324`. The point fitter instead reads the editor's retained
FontAttribute. The two style values agree while the copied field is
current.

TextBox row cell `0x0106EF30` selects `0x00959E70`. For document row
index zero, `0x00959ED5..0x00959EF6` chooses a local object whose table
`0x00FA2B88` has complete type `Sqwt::FontAttribute`. The row routine
fetches the current WrapTextDocument row through `0x00959F1D ->
0x0098C710` and builds FormattedText at `0x00959F35`.
`0x00598E50` copies the new editor attribute into the run, and
`0x00598E80` retains the plain local object as its optional attribute.
For the selected FontColorBrush and DrawingToolContext,
`0x00959F72 -> 0x0098B470 -> 0x009A2EA0 -> 0x00559F00`
reaches the DrawText producer. Its cast at `0x0054D981` finds no
RaptureFontAttribute override in that plain object. It maps the run
style bit `0x04` to command flag bit `0x02` at
`0x0054D826..0x0054D889`, then stores the flags at command `+0x64`
through `0x00554040..0x00554046`.

An eligible WindowContext stream execution constructs a fresh command
state at `0x008CE70B -> 0x008CF9B0` and clears its byte `+0xC1` at
`0x008CFAD1`. On the
[uncached DrawText branch](bitmap-font-edge-text-dispatch.md#td-02-command-colors-and-cached-state),
`0x00697438..0x00697440` reads the current command flags and
`0x0069750C..0x00697511` installs the parameter state and marks it
cached. Further DrawText commands in that execution use the cached
flags. The first command condition is per stream execution.

With the [selected bitmap renderer](bitmap-font-edge-text-dispatch.md#td-04-renderer-retained-pointers-and-glyph-dispatch),
`0x00CC23A8` copies those flags to processor `+0x28`. The ordinary
whole-run call at `0x00CC1844` passes that flag pointer to
`0x00CAC330`, which passes it to glyph lookup at `0x00CAC4AB`. A
successful plain-letter lookup supplies the signed advance byte.
`0x00CAC5FD..0x00CAC667` applies the same scaled integer advance
rule as the [fit scalar](bitmap-font-scalar-advance-consumers.md#scalar-widths-and-pen-relation).
The running integer feeds the next glyph's
[local drawing X](bitmap-font-metric-consumers.md#draw-scaling-and-placement).

INFERRED. For the standard editor's first plain ASCII row with stock
FontEdge inherited and refreshed, the draw uses the fitter's bit
`0x02` when its DrawText populates the cache or the current cache
already holds that bit. Equal font and scale inputs and matching
advance-relevant flags give equal per-letter increments. The draw also
has its own initial X and glyph bearing. Scheduler order, final screen
coordinates and later rows with an optional attribute remain UNKNOWN.

#### First plain row in the TextArea stream

MEASURED. The [stock carriers](#logwidget-declared-hit-filters) place
the editor and history controls in separate branches under the Window.
Its template presenter declares ClipToBounds False. The TextArea is a
native-created part of each control. Each constructed TextBoxScrollInfo
holds its own TextBox-derived owner (`0x0097BBDF..0x0097BC06`).

STATIC. On the ordinary redraw drain, `0x0093AFFC..0x0093B012` obtains
the queued TextArea's drawing context and passes it to that object's
draw. TextBoxScrollInfo cell `0x01075530` selects `0x0093EF90`.
The [ordinary peer factory](sqwt-text-colour-lanes.md#window-context)
allocates a DrawingToolContext at `0x00552389..0x005523AA`.
`0x0093F8B8..0x0093F8BC` caches the returned peer on the TextArea.
Appends resolve the record owned by that peer at `0x00559DE0`. The
update flush takes that same peer and record at `0x00552836..0x00552841`.
`0x0054E8F9` sends operation `0x22` to select the peer's WindowContext
before its `0x19` and `0x1A` command chunks. The data goes to the
[peer-keyed context](sqwt-text-colour-lanes.md#window-context).

The draw walks child contexts with separate calls to `0x008CE7D0` at
`0x008CEB85`. The inherited clip at parent `+0x58` reaches the child
update at `0x008CDD90..0x008CDDAE`. Each admitted stream uses the
executing context's own buffer and cursor at `0x008CE564..0x008CE567`
and builds the temporary draw state described above. An inherited clip
does not combine the parent and child command streams on this path.

STATIC. With SelectionLength zero, the row loop branches past its
optional draw at `0x0095A79C..0x0095A7A3`. The preceding editor work
measures or updates the caret, whose own redraw request is described
[below](#replacement-after-a-caret-rectangle-change). The ordinary row
append at `0x00959F72` precedes the trailing call at `0x0095A94D`.
The producer's command buffer begins empty at `0x0054D37E..0x0054D384`.
Starting a replacement after the end-of-draw mark also clears that
buffer before append at `0x0054CCC3..0x0054CCD6`. On the receiving
side, the first chunk after a completed stream clears the prior
buffer at `0x008CEBE6..0x008CEC12`. Operation `0x1A` resets cursor
zero at `0x008CEEF0`.

INFERRED. With an admitted ordinary one-row TextArea redraw, zero
SelectionLength and absent composition, row zero supplies the first
DrawText if the producer also starts with an empty buffer or clears it
after its end-of-draw mark, and submits the complete batch to a new or
previously completed context. It initializes its own flags for that
stream execution.
The history controls and the containing Window have separate contexts.
Their draw order does not determine this cache. Actual clip, failed or
partial submission, and alternative producers remain UNKNOWN.

### Ordinary Home and End in the LogWidget editor

MEASURED. The [standard form and template](#logwidget-declared-hit-filters)
declare no Home or End KeyBinding and name neither caret command in the
Window's consumed list or the selected editor style. The form's bindings
are at lines 18-19 and 79-88. The selected style is at template lines 264-269.

STATIC. The [ordinary key-down route](#ordinary-left-and-right-in-the-logwidget-editor)
preserves End `0x23` and Home `0x24` at map bytes `0x0130E1EB` and
`0x0130E1EC`. With RaptureTextBox as the current focus recipient and
completion depth zero, the keys reach the base KeyDown at `0x0066BCD9`.
TextBoxBase activation `0x0097BDF0` attaches the following single-key
bindings with zero modifiers, zero up flag, null command target and
a clear handled-events option.

| Key | Gesture setup and object | Binding constructor and command | Collection add |
| --- | --- | --- | --- |
| Home | `0x0097C25C..0x0097C27A`, `0x0135D398` | `0x0097C2EE..0x0097C30E`, `TextBoxBase.CaretHome` at `0x0135D910` | `0x0097C354` |
| End | `0x0097C36C..0x0097C38A`, `0x0135D298` | `0x0097C3FE..0x0097C41E`, `TextBoxBase.CaretEnd` at `0x0135DB50` | `0x0097C464` |

Startup `0x00F259F9..0x00F25A19` and `0x00F25A79..0x00F25A99`
pair those commands with strings `0x01074CE8` and `0x01074D00`.
The same local binding walker, single-key matcher and conditional
PreviewExecuted and Executed route as Left and Right apply.

STATIC. RaptureTextBox Executed forwards at `0x0066A425`. After the
inherited handler and its handled check, the Home and End arms
`0x0095AA08..0x0095AAAB` both require IsReadOnly mask `0x20` clear at
input base `+0x2BD` (complete editor `+0x371`). They query the realized
row at the current CaretIndex through WrapTextDocument virtual `+0x20`,
cell `0x01077C8C -> 0x0098C490 -> 0x0098EDF0`. They query that row's start
through `+0x28`, cell `0x01077C94 -> 0x0098C4A0 -> 0x0098DE50`.
Home requests the start. End also reads the row span through `+0x2C`,
cell `0x01077C98 -> 0x0098C4B0`. The WrapTextElement cell
`0x01077BB0 -> 0x0098C1C0` returns the retained span.
End requests start plus span minus one at `0x0095AAA6`.
Both call the CaretIndex setter at `0x0095AA49`. Equal indices skip
the property write at `0x00926ED7..0x00926EE4`. A changed index takes
the ordinary selection and caret-geometry path. Both commands then copy
the retained caret X from TextBoxScrollInfo `+0x57C` to `+0x58C` through
`0x00979F90` and reach the handled store at `0x0095B3B4`.

STATIC. LineTextDocument construction calls `0x0098BE20` at `0x0098D77E`.
That helper appends a one-unit row containing the internal terminal
byte `0x7F` at `0x0098BE5B..0x0098BEA4`. Erase restores a terminal row
when the source row count reaches zero at `0x0098CF59..0x0098CF69`.
The last-line export at `0x0098C040` omits its final unit. During an
admitted unwrapped ASCII fit, the [font control path](bitmap-font-text-key-consumers.md#control-replacement-and-failure-boundaries)
skips advance for `0x7F` at `0x00CC0021`, while the no-wrap arm adds
the run's character count at `0x00CC0BE7..0x00CC0BF9`. The fitter
forwards that count at `0x00CC22D1..0x00CC22D7`. The line-record
construction at `0x0055B9D8..0x0055BA0E -> 0x00556690` writes it to
record `+0x18` at `0x005566F9`. WrapTextElement construction copies it
to row `+0x1C` at `0x0098C414..0x0098C417`.

INFERRED for one admitted unmodified down in the current writable
standard editor, with short printable ASCII, no selection, marked ranges
or composition, and one realized row containing the terminal unit.
For N printable characters that row starts at zero and spans N+1 units.
Home reaches 0 and End reaches N from any current insertion index
in `[0,N]`. Either stays at zero for the realized terminal-only line.
The commands leave Text unchanged. With genuinely empty WrapTextDocument
storage, the row query returns -1 at `0x0098EDF6..0x0098EE1F`.
The Home start getter returns zero, and the End span getter reaches the
invalid-iterator call at `0x0098C4D6`. That pre-layout or missing-row
state, wrapped text, modifiers and repeats are outside this result.

To reproduce, authenticate the executable and standard carriers above.
Decode the two SQEX basenames and inspect the Window and editor key
bindings and the selected style with Expat. With Ghidra CLI 0.2.2 and
LLVM objdump 21.0.0, read the map, constructor operands, command strings,
Executed arms and WrapTextDocument cells above. Follow the terminal
row constructor and the no-wrap count to the WrapTextElement span.

### Plain LogWidget caret rectangle

MEASURED. The [standard form and template](#logwidget-declared-hit-filters)
select the same TextBox and style as the ordinary Left and Right route.
The editor declares no TextAlignment or VerticalContentAlignment, and the
selected editor style supplies neither. The case here is one realized,
short and unmarked ASCII row in the current active editor.

STATIC. The CaretIndex callback first calls the view-adjustment method
`0x009578A0` at `0x0095905C`, then the rectangle update `0x00957430` at
`0x00959063`. The latter passes the retained index at TextBox `+0x1750`
to `0x009571E0` at `0x00957464` and delivers the returned rectangle to
its TextBoxScrollInfo at TextBox `+0x1010` through `0x0097B660` at
`0x00957478`. The builder calls the current document at TextBox
`+0x1978` through virtual `+0x3C` twice, using the clamped start of the
first visible row and the caret index at `0x00957255` and `0x00957270`.

On the retained WrapTextDocument, cell `0x01077CA8` reaches `0x0098C530`.
It finds the row and its start, fetches the row through virtual
`+0x48` at `0x0098C5CF` and supplies index minus row start to the prefix
constructor `0x00988730` at `0x0098C5F4`. The prefix width is the
FormattedText `+0x24` result read at `0x0098C648`. The deferred
measurement at `0x0098C63F` uses `0x00988480`, which stores the
font measurement result in that field at `0x009884DF`. The rectangle
uses the accumulated row Y from `0x0098C62A` and the current font
height from `0x00988090` at `0x0098C619`. The document's provisional
width 1.0 at `0x0098C675` is replaced by the TextBox builder.

TextBox construction obtains TextAlignment byte 0 at
`0x0095C468..0x0095C485`. The base Control initializes
VerticalContentAlignment byte 0 at `0x00938F39..0x00938F44`. With those
values retained, the optional alignment corrections are inactive
(`0x00957272..0x009573C1`). The final X is the measured prefix width
minus the horizontal view offset at TextBox `+0x34C`. The final Y is
the caret row's document Y minus the first visible row's document Y.
The builder forwards the document rectangle height
(`0x009573EB..0x00957414`). That height uses the current font interface.
On the RaptureFontInterface branch, cell `0x00FA2B70` reaches
`0x005546F0`, which uses the resolved font's virtual `+0x08` or
the 16.0 fallback at `0x00FA2B8C` when the font pointer is absent.

TextBox construction stores 4.0 from `0x00FC3328` into `+0x1960`
at `0x0095C687..0x0095C693`. The TextBoxScrollInfo constructor seeds
its `+0x591` byte to 1 at `0x0097BC78`. The builder reads that byte
through `0x00979F20` and uses the truncated TextBox value as width if
the byte is nonzero, otherwise zero (`0x009573C3..0x0095740D`).
`0x0097B660` stores the changed rectangle and requests the owned
Caret's Margin, Width and Height at `0x0097B6F3`, `0x0097B708`
and `0x0097B71D`. It divides the document height by the current
[layout scale](sqwt-layout-scale.md) for the request. For retained
construction values the requested caret is four local layout units
wide. Under default scale 1 its requested height is the font height.

STATIC. The TextBoxScrollInfo constructs the Caret at its `+0x2D0`
through `0x0097B920` at `0x0097BC37` and attaches it visually and
logically at `0x0097BCDF` and `0x0097BCE7`. Caret primary table
`0x01075214` has COL `0x0117D7B0` and descriptor `0x012E4C80`
(`.?AVCaret@TextBoxBase@Primitives@Controls@Sqwt@@`). The draw cell
`0x0107529C` selects `0x0097ABF0`. With the byte at Caret `+0x2A4`
equal to 1, it submits a local rectangle at `(0,0)` using the
element's ActualWidth and ActualHeight at `+0x1B4/+0x1AC`. The
FrameworkElement constructor binds those fields at `0x0092F6DB..0x0092F712`
to the descriptors initialized at `0x00F21D80` and `0x00F21DB0`. It
submits the same rectangle with a unit-white SolidColorBrush at
`0x0097ACDA` and an all-zero SolidColorBrush at `0x0097AD28`, with
intervening drawing commands. The brush table is `0x0106EC34`.

The brush virtual `+0x08` selects `0x009A2E50` through cell
`0x0106EC3C`. Its context call reaches DrawingToolContext cell
`0x00FA28EC` and builder `0x0054D640`, which constructs
DrawRectangle (`0x00FA29B0`) through `0x00553E00`. The rectangle's
execute cell `0x00FA29B4` selects `0x00696C00`, which multiplies
the brush colour by the current draw-state colour and calls
`0x00CA5760` with a null texture. This rectangle path obtains its
fill without an installed Caret skin.

INFERRED for the standard editor with its admitted, retained defaults
and no horizontal scrolling. On the first visible row, the caret's
local origin follows the measured width of the text before the
insertion position. A selected draw phase uses a solid rectangle four
layout units wide and the current font high, before inherited clipping,
scale and colour. The [draw sequence](#plain-logwidget-caret-draw-sequence)
controls the selected phase. Composited pixels, empty document behavior
and other text classes remain UNKNOWN.

To reproduce, verify the pinned PE and the two decoded carriers above.
Use Ghidra CLI 0.2.2 for vtable and cross-reference lookups and LLVM
objdump 21.0.0 to follow both calls at the end of the CaretIndex
callback. Read the Wrap, Caret, brush, DrawingToolContext and
DrawRectangle cells from the PE and compare the output fields and
render arguments against the cited instruction ranges.

### Plain LogWidget caret draw sequence

STATIC. The admitted Caret draw at `0x0097ABF0` supplies color
`(1,1,1,1)` to DrawingToolContext slot `+0x24` at `0x0097AC94`.
Table `0x00FA28E4` selects `0x00559F70 -> 0x0054DC90`, which appends
the color push. Slot `+0x38` at `0x0097ACAC` appends a four-byte
operand 1. The white rectangle follows at `0x0097ACDA`. Slot `+0x28`
at `0x0097ACEA` selects `0x00559F80 -> 0x0054DD30` and appends the
color pop. Calls at `0x0097ACFA` and `0x0097AD3F` each pass the
same four 32-bit values `(0, 500, 0, 0)`, prepared at
`0x0097AC80..0x0097AC90`. The transparent rectangle sits between
them at `0x0097AD28`.

STATIC. Slot `+0x38`, cell `0x00FA291C`, reaches
`0x0055A040 -> 0x0054E0D0`. The builder constructs a DrawingCommand
header through `0x00555CE0` and appends the header and supplied payload
as two copies at `0x0054E118` and `0x0054E127`. The constructor at
`0x00555D19` installs the table `0x00FA2C8C`. Its locator
`0x0114643C` reaches descriptor `0x0126E948`
(`.?AVDrawingCommand@DrawParam@Window@Command@Scene@Application@@`).
The header stores payload length at `+4`. The flush at
`0x0054E971..0x0054EA3F` submits nonterminal buffer chunks with
operation `0x19` and the final chunk with `0x1A`. The latter dispatch
cell at `0x008CF420` reaches `0x008CEEE1`. Its admitted arm resets
the WindowContext stream cursor at `+0x7C` to zero and enables the
stream draw at `0x008CEEF0..0x008CEEFE`.

STATIC. The [performance counter in whole milliseconds](sqwt-double-animation-clock.md#clock-source-units-and-epoch)
comes from `0x00555B20`. Window draw callers at `0x007F9814`,
`0x007F9A3F` and `0x007F9B71` sample it and pass the low and high
words to `0x008CE7D0`. The stream pass at `0x008CEB32` forwards
that sample through `0x008CE6F1..0x008CE70B` to the temporary command
context. Its builder stores the words at `+0x88/+0x8C` at
`0x008CFA6F..0x008CFA75`.

STATIC. The stream pass starts at the held cursor
(`0x008CE564..0x008CE567`) and calls each command's execute cell at
`0x008CE765..0x008CE772`. DrawingCommand cell `0x00FA2C90` selects
`0x00696A60`. The first payload value selects the timed arm when
zero. That arm reads the 500-unit threshold from `+0x0C`, seeds the
initially zero epoch words at `+0x10/+0x14` from the current sample,
and sets the pass stop byte `+0xC0` to 1. Below the threshold it
retains the current stream cursor. On an elapsed difference of at
least 500 it clears the epoch words and stores the next cursor at
WindowContext `+0x7C`. If that cursor is at or beyond the stream
length it stores zero (`0x00696A60..0x00696AE0`). The pass exits at
`0x008CE776..0x008CE77D` after either timed arm. Operand 1 advances
by its header and payload size without taking that arm.

INFERRED for a newly installed stream containing the admitted Caret
draw and retaining the positive window draw gates. It starts with
the white rectangle. The draw that meets its 500 ms threshold still
uses white. The next eligible pass starts the transparent rectangle's
own 500 ms hold. Its threshold pass remains transparent, and the next
eligible pass returns to white. A pass delayed by several nominal
intervals advances one hold, because the following hold obtains its
own origin on first visitation. A [changed caret rectangle](#replacement-after-a-caret-rectangle-change)
can install a new stream through the deferred redraw request.

To reproduce, use the pinned `ffxivgame.exe` and the tool versions
above. Read the Caret draw range and both DrawingToolContext tables,
then check `0x0054E0D0..0x0054E145`, `0x00555CE0..0x00555D39`,
the WindowContext flush and execute paths, and the timed command
threshold and cursor writes. Follow the draw caller's counter through
the command context constructor. Distinguish the two holds by the
rectangle call before each pass stop.

#### Replacement after a caret rectangle change

STATIC. The rectangle setter `0x0097B660` compares its proposed
local X, Y, width and height against the retained four values through
`0x00941BD0`. Equal finite values take `0x0097B67C -> 0x0097B72B`
before the three property requests and Caret virtual `+0x5C`. This
comparison applies directly to repeated rectangles at default scale 1.
On the changed path, `0x0097B729` calls that virtual. Caret cell
`0x01075270` selects `0x0093B130`. With bit 0 set at Caret `+0x135`,
it finds the client thread context through TLS and enqueues the Caret
in its `+0x2018..+0x201C` redraw queue if the same object is absent.

STATIC. Construction at `0x004DC414 -> 0x004DBF40` installs the
RaptureElementContainer table `0x00F912E4` at `0x004DBFAB`.
The caller passes that container at `0x004DC597..0x004DC59B` to
`0x0054E190`, which retains it at interface `+0x24` (`0x0054E20F`).
The ordinary update `0x004DAB33 -> 0x005527A0` calls container slot
`+0x90` at `0x005527D1`. Cell `0x00F91374` reaches
`0x00919E10 -> 0x0093AEE0`, which drains the redraw queue. An admitted
entry with a current drawing context calls Caret slot `+0x88` at
`0x0093B012`, selecting `0x0097ABF0` through `0x0107529C`. The same
update visits dirty drawing proxies through `0x0054E890` at
`0x00552841` after the queue pass.

STATIC. With its draw byte `+0x2A4` still equal to 1, the Caret queues
the two rectangles and newly zeroed timed commands. Its final context
call at `0x0097AD48` reaches `0x00559E60`, which marks the changed
nonempty stream for flushing. An admitted complete prior flush empties
the staging buffer at `0x0054EA56..0x0054EA64`. The first admitted
replacement chunk clears the completed WindowContext stream through
`0x008CEBE6..0x008CEC12`. Operation `0x1A` then installs the new start
cursor and re-enables the stream as described above.

INFERRED for a changed rectangle in the active plain editor when
these queue, proxy and draw gates all admit. The first eligible draw
after the replacement starts white with a new hold origin. For an equal
rectangle at scale 1 this setter exits before queuing a replacement.
The result is tied to the measured rectangle and admitted draw. Other
invalidations, partial submissions and the interval between a successful
stream installation and an eligible draw remain UNKNOWN.

To reproduce, start with the rectangle comparison and trace the Caret
table, thread queue, container slot and proxy flush using the pinned PE
and tools above. Compare the changed and equal branches before following
the draw and stream installation.

### Ordinary short ASCII edits in the LogWidget editor

MEASURED. The standard `TextBox_ChatInput` at form line 78 declares
`CharacterCasing=Normal` and `MaxLength=512b`, and supplies no local
`IsReadOnly` or allowed-character override. Its declared bindings at
lines 79-88 do not bind Backspace. The selected `Style_TextBox` at
standard template lines 264-269 only declares the PressEnterTrigger
rule. The bounded edit begins with the same loaded and focused editor
as the [caret route](#ordinary-left-and-right-in-the-logwidget-editor).

STATIC. The WndProc dispatch at `0x00D3182E..0x00D3183C` reaches cell
`0x00D31A48 -> 0x00D319D5` for WM_CHAR `0x0102`. The value is the
message's `wParam`. For ASCII the encoder stores the byte as supplied
at `0x0044561C..0x00445624`. The producer sets kind 4 and queues the
record through `0x004B4590` at `0x00D31A04..0x00D31A0E`.
This is separate from the arrow KeyDown path.

On the ordinary text-record arm in `0x00552DF0`, the saved suppression
byte must differ from 1 (`0x00552ECD`). A payload matching keyboard
`+0x27C` is suppressed and clears that field, except for `/`
(`0x00552F11..0x00552F30`). The admitted arm constructs an event and
sets descriptor `0x01356E40` at `0x00552FA1`. Constructor `0x00545C70`
sets the empty metadata string at `+0x58`. The [desktop text route](sqwt-number-input-pointer-edit.md#ordinary-ascii-text-after-the-first-digit)
rejects exact LF and CR, then submits PreviewTextInput and TextInput
at `0x0091ACE9` and `0x0091ACF8` to the current-focus route.

STATIC. The [RaptureTextBox tables and document construction](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/autotranslate-selection-contract.md#native-completion-boundary)
select input cell `0x00FC14F4 -> 0x0066B5F0` for TextInput. For a clear
character latch at complete editor `+0x1A6C`, completion depth zero at
`+0x1A64` and admission by its current capacity checks, the override
can reach base `0x0097A570` at `0x0066B7ED`. A nonmatching latch can
also pass. The base calls the inherited store first. It requires the
IsReadOnly bit to be clear at complete editor `+0x371` and the
routed handled byte to remain zero (`0x0097A579..0x0097A596`).

The base dispatches primary `+0x120` at `0x0097A629`. Cell `0x00FC16B4`
selects the character and capacity gate `0x0095B3F0`. For admitted
plain input it calls primary `+0x11C`, cell `0x00FC16B0 -> 0x00958C80`.
With empty composition and selection, the insert at `0x009586C0`
uses current CaretIndex at `+0x1750` (`0x009586C8..0x009586D5`), then
calls document `+0x14` at `0x009587B0`. WrapTextDocument cell
`0x01077C80 -> 0x0098C180` forwards to the CompletionDocument cell
`0x00FC1758 -> 0x0066B400`. With no fixed records and its temporary
string empty, that method calls the inner LineTextDocument insertion
at `0x0066B47A` (`0x01077C20 -> 0x0098C8F0`). For a short unmarked
ASCII line it adds the input in the selected line at `0x0098C9EE` and
returns the supplied position plus the inserted character count
(`0x0098CBC7..0x0098CC0A`).
The editor stores the admitted changed index at `0x00958DCF`. With its
composition-start field `+0x1730` equal to -1, it synchronizes the
document to Text through `0x00958A80` at `0x00958E40`.

STATIC. Backspace can use the same admitted TextInput route with byte
`0x08`. At `0x0095870F` an empty selection and a positive caret `N`
lead to SelectionStart `N` and SelectionLength `-1` requests at
`0x00958731` and `0x0095873E`. The empty-text call at `0x00958752`
reenters `0x00958C80 -> 0x009586C0`. `0x009585D0` passes `N` and
`N-1` to the WrapTextDocument erase cell `0x01077C84 -> 0x0098C1A0`
at `0x00958605` and clears the selection on admitted writes. The
CompletionDocument erase cell `0x00FC175C -> 0x0066A880` orders the
endpoints at `0x0066A8AB..0x0066A8C1`. With its fixed-record vector
empty, `0x0066AA20` passes `[N-1,N)` to the inner LineTextDocument
cell `0x01077C24 -> 0x0098CC40`. The completion wrapper returns `N-1`
at `0x0066AAEB` for the same caret and Text update path. At caret zero
`0x00958728` bypasses the erase call.

INFERRED for the retained editor, admitted unmodified input, no selection,
no character filtering or composition, and writable editor holders. If
Left moves `ab` from caret 2 to 1, one admitted `x` produces `axb` with
caret 2. An admitted Backspace then restores `ab` and caret 1. At caret
zero Backspace leaves the short buffer and index unchanged. Physical key
ordering, marker ranges, selection edits, repeated input and rendered
caret pixels are outside this case.

To reproduce, verify the pinned PE and the two decoded SQEX carrier
identities above. Read switch cell `0x00D31A48` and disassemble the WM_CHAR
arm and encoder with LLVM objdump 21.0.0. Use Ghidra CLI 0.2.2 to follow the
text event, input and document virtual cells, and the insertion and erase
branches at `0x009586C0..0x009587D3`. Compare those branches against the
file-backed PE instructions and the editor and style in the standard pair.

### Ordinary Delete in the LogWidget editor

MEASURED. The same [standard form and template](#logwidget-declared-hit-filters)
declare no Delete key binding or `TextBoxBase.Delete` command consumer.
The editor bindings are at form lines 79-88, the Window's consumed
command list is at line 1, and the selected editor style is at template
lines 264-269.

STATIC. The [ordinary key-down route](#ordinary-left-and-right-in-the-logwidget-editor)
also admits virtual key `0x2E`. The byte at `0x0130E1F6` preserves it.
For an admitted first down, WndProc posts kind 1 at
`0x00D31909..0x00D31916`. The routed KeyDown reaches the current
RaptureTextBox input interface through cell `0x00FC1504 -> 0x0066BB40`.
With completion depth at editor `+0x1A64` zero, Delete reaches the
base KeyDown call at `0x0066BCD9`. The nonzero-depth path can mark
that key handled at `0x0066BCD2` and is outside this case.

The TextBoxBase activation constructs gesture `0x0135CD98` with
key `0x2E` and zero modifier word, range end and up flag
(`0x0097C8CC..0x0097C8EA`). It constructs the binding at
`0x0097C95E..0x0097C97E` with null command target and clear
handled-events option, and adds it to the input collection at
`0x0097C9C4`. The command is `0x0135E278`, whose initializer
`0x00F25AF9..0x00F25B0C` pairs it with `TextBoxBase.Delete`
at `0x01074D18`. The shared binding walker at `0x0091F4A5`
and single-key matcher at `0x0068C602..0x0068C67C` require a
matching unmodified down and the admitted PreviewExecuted and
Executed route.

STATIC. RaptureTextBox Executed cell `0x00FC1570 -> 0x0066A3C0`
passes Delete to base `0x0095A980` at `0x0066A425`. After the
inherited handler, the base checks the handled byte at `0x0095A9CE`
and compares the command with `0x0135E278` at `0x0095AB41`.
The Delete arm requires the IsReadOnly bit at complete editor
`+0x371` clear. With SelectionLength zero, it compares current
CaretIndex N with the document's current end from virtual `+0x1C`
(`0x0095AB48..0x0095AB73`). At or beyond that end it bypasses the
edit and reaches the Executed handled-byte store at `0x0095B3B4`.

Below the end, `0x0095AB90` calls editor virtual `+0x124`
(`0x00FC16B8 -> 0x00958400`) with SelectionStart N and
SelectionLength 1. It then invokes the empty-text path through
virtual `+0x11C` at `0x0095ABA1`. With those writes admitted,
`0x00958779` calls `0x009585D0`, which dispatches document
erase with N and N+1 at `0x00958605`. The
[shared erase path](#ordinary-short-ascii-edits-in-the-logwidget-editor)
orders the endpoints. With no fixed records, `0x0066AA20`
forwards the half-open interval `[N,N+1)` to LineTextDocument
and `0x0066AAEB` returns N. The empty string bypasses insertion
at `0x00958789`. The selection clears, and `0x00958DBC..0x00958DCF`
skips an equal CaretIndex value. Without composition the edited
document synchronizes to Text through `0x00958A80` at `0x00958E40`.
The successful branch also reaches the Executed handled-byte store.

INFERRED for one admitted unmodified down in the current focused,
writable standard editor, with short single-line ASCII, an empty
selection, no marked ranges or composition and the checked writes
admitted. Delete at index 1 in `axb` leaves `ab` and index 1.
Delete at the end of `ab` leaves the text and index 2 unchanged.
Repeats, modified keys, selections, marked text and IME behavior
remain outside this case.

To reproduce, verify the pinned PE and the two decoded carrier
identities above. Inspect the SQEX declarations with Expat. Use
Ghidra CLI 0.2.2 and LLVM objdump 21.0.0 to follow the key map,
gesture creation, command identity, Executed branch, and erase
cells against the PE.

### Edits of a plain selected range

This case starts with an admitted ordinary TextInput or Delete command
in the current focused, writable LogWidget editor. It uses one short
unmarked ASCII row, an in-range SelectionStart S, nonzero signed
SelectionLength L, no composition, and empty CompletionDocument
temporary text and fixed records. The property writes admit the
document's returned positions.

STATIC. The shared removal helper `0x009585D0` passes S and S+L
to the document's virtual `+0x18` at `0x00958605`. WrapTextDocument
cell `0x01077C84 -> 0x0098C1A0` forwards to CompletionDocument cell
`0x00FC175C -> 0x0066A880`. The latter orders the endpoints
(`0x0066A8AB..0x0066A8C1`), calls the inner LineTextDocument erase
(`0x01077C24 -> 0x0098CC40`) for the half-open interval at
`0x0066AA20`, and returns the lower endpoint at `0x0066AAEB` with
no fixed records. The helper saves this as the edit position
(`0x00958607..0x0095860B`) and clears SelectionStart to -1 and
SelectionLength to 0 (`0x0095865A..0x009586AA`).

STATIC. For one printable ASCII byte the RaptureTextBox TextInput
override takes `0x0066B6EB..0x0066B72D`. With the character latch
and completion depth gates admitted, it runs the removal helper
and asks the CaretIndex setter `0x009583A0` to publish the lower
endpoint. This occurs before the rest of the override and its
base TextInput call at `0x0066B7ED`. With empty temporary text,
the branch at `0x0066B73B..0x0066B73E` skips the override's
temporary-text capacity tests. The base still requires its usual
read-only, handled, character and capacity gates. Its admitted
insert uses the resulting caret and calls the document at
`0x009587B0`. The [plain insertion route](#ordinary-short-ascii-edits-in-the-logwidget-editor)
returns the lower endpoint plus one.

STATIC. For character Backspace, a first byte below `0x20`
and the empty CompletionDocument temporary string take
`0x0066B6FA..0x0066B70A` past that early erase. In the base
edit switch, the byte `0x08` selects `0x0095870F`. The
nonnegative start and nonzero length bypass the one-character
selection seed at `0x0095871F`. The empty-text call at
`0x00958752` reenters the shared erase path and skips insertion
at `0x00958789`.

STATIC. The admitted Delete Executed arm checks IsReadOnly
at `0x0095AB48`. A nonzero length takes `0x0095AB5C` past
the current caret/end check and the one-character selection
seed. The empty-text call at `0x0095ABBF` performs the same
erase without insertion. This arm reaches the handled store
at `0x0095B3B4`.

The shared edit method publishes changed CaretIndex at
`0x00958DCF..0x00958DD7` and skips equal writes. With composition
start -1, `0x00958E40 -> 0x00958A80` synchronizes the document
to Text. The ordinary changed-value store is at `0x00958BC1`.
That routine dispatches the Text property notification at
`0x00958BF4` and the routed TextChanged descriptor `0x0135DBEC`
at `0x00958C02`. Character Backspace enters the edit method
twice through its nested empty-text call. The outer method
reads the resulting current caret back at `0x00958754..0x0095875A`.
The exact set of downstream recipients remains UNKNOWN.

INFERRED for these admitted edits. Selecting the middle two
characters of `abcd` in either direction, then typing `x`,
gives `axd` with caret 2. Backspace or Delete instead gives
`ad` with caret 1. The selection clears in each case. Later
admission failures, other text shapes and composition are
outside this result.

To reproduce, authenticate the pinned PE above. With LLVM
objdump 21.0.0, follow the TextInput override, the Backspace
switch and Delete arm, the erase and insert dispatch cells, and
the caret and Text publication. Read the byte-0x08 switch
entry and document vtables from the file-backed PE sections.

## Registered property names

The executable registers these names in static initializers laid out per class
in the string table. The grouping is by address adjacency. The offsets named
elsewhere on this page were checked against the setters. INFERRED.

| Owner | Registered names |
|---|---|
| TabControl | TabStripPlacement, SelectedContent |
| TabItem | IsSelected, TabStripPlacement |
| Selector | SelectedIndex, SelectedItem |
| ItemsControl | MaxVisibleItems, MinVisibleItems |
| ScrollViewer | CanContentScroll, ComputedHorizontalScrollBarVisibility, ComputedVerticalScrollBarVisibility, ExtentHeight, ExtentWidth, HorizontalOffset, VerticalOffset, HorizontalScrollBarVisibility, VerticalScrollBarVisibility, ScrollableHeight, ScrollableWidth, ViewportHeight, ViewportWidth |
| ScrollContentPresenter | ViewportHeight, ViewportWidth, ExtentHeight, ExtentWidth, HorizontalOffset, VerticalOffset |
| TextBoxBase | IsReadOnly, AcceptsReturn, HorizontalScrollBarVisibility, VerticalScrollBarVisibility, TextChanged |
| TextBox | SelectionStart, SelectionLength, CaretIndex, TextWrapping, MaxLength, MinVisibleLines, MaxVisibleLines, MaxLines, TextAlignment, FirstVisibleLineIndex, VisibleLines, VerticalTextAlignment, TextUI, IsReplaceUnaccept, IsValidFirst |
| LogControl | LogChanged, LinesPerSec, LinesPerSecHi, LinesBeginHi, Categories, LogFormat, LogFormat2, IndentHasName, IndentNoName, SignalText, SignalCommand, Action, Talker, LastCategory, IsEnableKeyWait, IsDisplayLastOne |

## Install census

The census covers the form, template, style and skin files of the install's
`client/sqwt` tree and counts the five controls in the forms and templates.
The first table lists, per control, the elements, the files that hold them, the
distinct attribute names, the distinct `SqwtStyle` values and how many of those
values name a style defined for that control in some style file. One form fails
to parse as XML because it uses an unbound prefix, and the census skips it.
INFERRED.

| Control | Elements | Files | Attribute names | Style values | Defined |
|---|---:|---:|---:|---:|---:|
| TabControl | 27 | 25 | 17 | 6 | 6 |
| TabItem | 102 | 25 | 18 | 4 | 4 |
| TextBox | 122 | 52 | 45 | 4 | 4 |
| ScrollViewer | 27 | 21 | 17 | 4 | 4 |
| LogControl | 6 | 4 | 21 | 2 | 2 |

Every `SqwtStyle` value used on these controls is defined in a style file. The
full attribute and style counts are in the manifest.

`LogWidget` uses each control with these attributes and styles.

| Control | Elements | Style | Attributes |
|---|---:|---|---|
| TabControl | 1 | TBC_chat | FontSize, IsHitTestVisible, IsTabStop, Name, SqwtStyle |
| TabItem | 2 | TBI_chat | Focusable, FontSize, FontStyle, Header, HorizontalContentAlignment, Margin, MinWidth, Name, SqwtDesignData.StringValue2, SqwtStyle, VerticalContentAlignment |
| TextBox | 1 | TEB_chat_input | Anchor, CaretIndex, CharacterCasing, FontHeightSpacing, IsUndoEnabled, MaxLength, MaxLines, Name, Padding, SqwtStyle, Style |
| ScrollViewer | 1 | ScrollViewer_chat | MaxHeight, MinHeight, SqwtStyle, VerticalScrollBarVisibility |
| LogControl | 2 | LogControl_chat | FontEdge, FontEdgeColor, FontHeightSpacing, FontSize, FontStyle, IndentHasName, IndentNoName, IsEnableKeyWait, LinesPerSec, LinesPerSecHi, LogFormat, LogFormat2, Margin, Name, SqwtStyle, Style, VerticalScrollBarVisibility |

`ScrollViewer` sets `VerticalScrollBarVisibility` to `Auto`, which parses to 0,
and `LogControl` sets it to `AutoHidden`, which parses to 4. `TabItem` sets
`Header` to a text-id reference and the first tab sets `Margin` to `2,0,0,0`.
Both `LogWidget` `TabItem` elements set `MinWidth` to 64. `MaxLength` on the
chat input is `512b`, which the chat window page records as a byte limit.

The `LogWidget` form and template address controls and parts by paths that
contain a colon. A painter has to resolve every path below. INFERRED.

| Path | Uses |
|---|---:|
| LogControl_Main_1:PART_ContentHost | 5 |
| LogControl_Main_1:PART_ContentHost:PART_TextArea | 3 |
| LogControl_Main_1:PART_ContentHost:PART_VerticalScrollBar | 2 |
| LogControl_Main_1:PART_ContentHost:PART_VerticalScrollBar:PART_DownButton | 2 |
| LogControl_Main_1:PART_ContentHost:PART_VerticalScrollBar:PART_Track | 2 |
| LogControl_Main_1:PART_ContentHost:PART_VerticalScrollBar:PART_Track:PART_Thumb | 2 |
| LogControl_Main_1:PART_ContentHost:PART_VerticalScrollBar:PART_UpButton | 2 |
| LogControl_Main_2:PART_ContentHost | 5 |
| LogControl_Main_2:PART_ContentHost:PART_TextArea | 3 |
| LogControl_Main_2:PART_ContentHost:PART_VerticalScrollBar | 2 |
| LogControl_Main_2:PART_ContentHost:PART_VerticalScrollBar:PART_DownButton | 2 |
| LogControl_Main_2:PART_ContentHost:PART_VerticalScrollBar:PART_Track | 2 |
| LogControl_Main_2:PART_ContentHost:PART_VerticalScrollBar:PART_Track:PART_Thumb | 2 |
| LogControl_Main_2:PART_ContentHost:PART_VerticalScrollBar:PART_UpButton | 2 |
| TabControl_Log:PART_SelectedContentPanel | 3 |
| TabControl_Log:TabItem_1 | 3 |
| TabControl_Log:TabItem_2 | 3 |
| TextBox_ChatInput:PART_ContentHost | 2 |
| TextBox_ChatInput:PART_ContentHost:PART_TextArea | 2 |

The parts the five styles reference, depth first, are below. A reference to the
`Window` style `NULL` is not defined in the style file.

| Owner | Style | Part | Reference | Referenced style |
|---|---|---|---|---|
| TabControl | TBC_chat | Background_TabPanel | Window | NULL |
| TabControl | TBC_chat | Background_SelectedContent | Window | TBC_chat_selectedContent |
| TabControl | TBC_chat | LeftButton | Button | BTN_chat_tabHeaderLeft |
| TabControl | TBC_chat | RightButton | Button | BTN_chat_tabHeaderRight |
| TabItem | TBI_chat | Background_Header | Button | TBI_basis_header |
| TextBox | TEB_chat_input | Background | Window | TEB_chat_input |
| TextBox | TEB_chat_input | RightDownSpace | Window | NULL |
| TextBox | TEB_chat_input | HorizontalScrollBar | ScrollBar | SCB_basis |
| ScrollBar | SCB_basis | UpButton | Button | BTN_basis_scrollUp |
| ScrollBar | SCB_basis | DownButton | Button | BTN_basis_scrollDown |
| ScrollBar | SCB_basis | LeftButton | Button | BTN_basis_scrollLeft |
| ScrollBar | SCB_basis | RightButton | Button | BTN_basis_scrollRight |
| ScrollBar | SCB_basis | HorizontalSlidingThumb | Button | BTN_basis_scrollSlidingH |
| ScrollBar | SCB_basis | VerticalSlidingThumb | Button | BTN_basis_scrollSlidingV |
| ScrollBar | SCB_basis | HorizontalBackground | Window | SCB_basis_bgH |
| ScrollBar | SCB_basis | VerticalBackground | Window | SCB_basis_bgV |
| TextBox | TEB_chat_input | VerticalScrollBar | ScrollBar | SCB_basis |
| ScrollViewer | ScrollViewer_chat | Background | Window | WIN_null |
| ScrollViewer | ScrollViewer_chat | RightDownSpace | Window | NULL |
| ScrollViewer | ScrollViewer_chat | HorizontalScrollBar | ScrollBar | SCB_chat |
| ScrollBar | SCB_chat | UpButton | Button | BTN_chat_scrollUp |
| ScrollBar | SCB_chat | DownButton | Button | BTN_chat_scrollDown |
| ScrollBar | SCB_chat | LeftButton | Button | BTN_chat_scrollLeft |
| ScrollBar | SCB_chat | RightButton | Button | BTN_chat_scrollRight |
| ScrollBar | SCB_chat | HorizontalSlidingThumb | Button | BTN_chat_scrollSlidingH |
| ScrollBar | SCB_chat | VerticalSlidingThumb | Button | BTN_chat_scrollSlidingV |
| ScrollViewer | ScrollViewer_chat | VerticalScrollBar | ScrollBar | SCB_chat |
| LogControl | LogControl_chat | WaitCursor | Button | BTN_chat_logWaitCursor |
| LogControl | LogControl_chat | Background | Window | WIN_null |
| LogControl | LogControl_chat | RightDownSpace | Window | NULL |
| LogControl | LogControl_chat | HorizontalScrollBar | ScrollBar | SCB_chat |
| LogControl | LogControl_chat | VerticalScrollBar | ScrollBar | SCB_chat |

The closure is read from the style file that the form root names, here
`common/default.style`, which defines every style in it. The install holds 20
style files, and many define the same style names. The table counts, for the leaf
styles of the closure, the style files that define each one including the named
file, and how many leaf styles have rows that differ in another file. Which file
the executable consults for a style missing from the named file was not traced.
INFERRED.

| Leaf styles | Fewest style files defining one | Most style files defining one | Leaf styles with differing rows |
|---:|---:|---:|---:|
| 21 | 2 | 8 | 9 |

The leaf `Frame` parts reached from the closure give the skins below. `NULL`
means no skin. The full seven-slot rows are in the manifest. The skins named here resolve
to cell skins and one animation skin in the skin file, and no named skin is
missing. INFERRED.

| Type | Style | SkinNormal | SkinActive | SkinHover | SkinReserved |
|---|---|---|---|---|---|
| Window | TBC_chat_selectedContent | TBC_chat_selectedContent | TBC_chat_selectedContent | TBC_chat_selectedContent | NULL |
| Button | BTN_chat_tabHeaderLeft | BTN_chat_tabHeaderLeft_N | BTN_chat_tabHeaderLeft_H | BTN_chat_tabHeaderLeft_H | BTN_chat_tabHeaderLeft_H |
| Button | BTN_chat_tabHeaderRight | BTN_chat_tabHeaderRight_N | BTN_chat_tabHeaderRight_H | BTN_chat_tabHeaderRight_H | BTN_chat_tabHeaderRight_H |
| Button | TBI_basis_header | TBI_basis_header_N | TBI_basis_header_A | TBI_basis_header_H | TBI_basis_header_R |
| Window | TEB_chat_input | TEB_chat_input_bg_N | TEB_chat_input_bg_H | TEB_chat_input_bg_H | NULL |
| Button | BTN_basis_scrollUp | BTN_basis_scrollUp_N | BTN_basis_scrollUp_H | BTN_basis_scrollUp_H | BTN_basis_scrollUp_H |
| Button | BTN_basis_scrollDown | BTN_basis_scrollDown_N | BTN_basis_scrollDown_H | BTN_basis_scrollDown_H | BTN_basis_scrollDown_H |
| Button | BTN_basis_scrollLeft | BTN_basis_scrollLeft_N | BTN_basis_scrollLeft_H | BTN_basis_scrollLeft_H | BTN_basis_scrollLeft_H |
| Button | BTN_basis_scrollRight | BTN_basis_scrollRight_N | BTN_basis_scrollRight_H | BTN_basis_scrollRight_H | BTN_basis_scrollRight_H |
| Button | BTN_basis_scrollSlidingH | BTN_basis_scrollSlidingH_N | BTN_basis_scrollSlidingH_H | BTN_basis_scrollSlidingH_H | NULL |
| Button | BTN_basis_scrollSlidingV | BTN_basis_scrollSlidingV_N | BTN_basis_scrollSlidingV_H | BTN_basis_scrollSlidingV_H | NULL |
| Window | SCB_basis_bgH | SCB_basis_bgH | SCB_basis_bgH | SCB_basis_bgH | NULL |
| Window | SCB_basis_bgV | SCB_basis_bgV | SCB_basis_bgV | SCB_basis_bgV | NULL |
| Window | WIN_null | NULL | NULL | NULL | NULL |
| Button | BTN_chat_scrollUp | BTN_chat_scrollUp_N | BTN_chat_scrollUp_H | BTN_chat_scrollUp_H | NULL |
| Button | BTN_chat_scrollDown | BTN_chat_scrollDown_N | BTN_chat_scrollDown_H | BTN_chat_scrollDown_H | NULL |
| Button | BTN_chat_scrollLeft | BTN_chat_scrollLeft_N | BTN_chat_scrollLeft_H | BTN_chat_scrollLeft_H | NULL |
| Button | BTN_chat_scrollRight | BTN_chat_scrollRight_N | BTN_chat_scrollRight_H | BTN_chat_scrollRight_H | NULL |
| Button | BTN_chat_scrollSlidingH | BTN_chat_scrollSlidingH_N | BTN_chat_scrollSlidingH_H | BTN_chat_scrollSlidingH_H | NULL |
| Button | BTN_chat_scrollSlidingV | BTN_chat_scrollSlidingV_N | BTN_chat_scrollSlidingV_H | BTN_chat_scrollSlidingV_H | NULL |
| Button | BTN_chat_logWaitCursor | BTN_chat_logWaitCursor | BTN_chat_logWaitCursor | BTN_chat_logWaitCursor | NULL |

The style `SCB_chat` has no `HorizontalBackground` or `VerticalBackground` part,
so the style gives the chat scroll bars no track skin. The text box scroll bar
style `SCB_basis` has both. INFERRED. Whether the executable then draws nothing
or a fallback is UNKNOWN, since the default part table holds
`ScrollBar:VerticalBackground` (record 8) and
`LogControl:VerticalScrollBar:VerticalBackground` (record 65) with untraced
fields, see the open questions.

## Open questions

- INFERRED. Which skin slot a selected TabItem header draws. The
  [tab header selection](../input/sqwt-tab-header-selection.md#selected-header-status-and-skin)
  page traces the status value. The consumer that picks one of the seven slots
  that 0x00933E70 reads for TabItem:Background_Header is not traced. A painter
  needs an authored choice until then.
- UNKNOWN. How the desired width of a TabItem header is composed. The
  [tab header selection](../input/sqwt-tab-header-selection.md#header-placement)
  page records how TabPanel places headers of a known width. A painter needs an
  authored width until then.
- UNKNOWN. How HorizontalOffset and VerticalOffset move the content child during
  arrange. The ContentPresenter arrange at 0x0099CA00 was not traced.
- UNKNOWN. The meaning of the TextBox arrange host fields at +0x113C and
  +0x04A4, of the integer behind +0x17F0, and of the eight floats and three
  pointers in each default part record.
- UNKNOWN. How default part records ScrollBar:VerticalBackground (8) and
  LogControl:VerticalScrollBar:VerticalBackground (65) affect the result
  when a selected style has no corresponding part.
- UNKNOWN. How LogControl paints its lines. The lines come from the native log
  document, which this page does not trace.
- UNKNOWN. Whether Lua or a command changes the tab selection before the first
  paint.
- UNKNOWN. When the caret draw phases are visible in the composed frame and
  what happens when the current document has no realized row.

### Ordinary Control+V Paste in the LogWidget editor

STATIC. TextBoxBase activation constructs gesture `0x0135CC98` with
key V (`0x56`), modifier word 2 (Control), zero range end and up flag,
and repeat allowance 1 at `0x0097C9DC..0x0097C9FE`. Binding
`0x0135CBC0` receives command `0x0135E1D8`, a null target and a clear
handled-events option at `0x0097CA72..0x0097CA92`, then joins the
editor's collection at `0x0097CAD8`. Command initialization at
`0x00F25B79..0x00F25B99` names it TextBoxBase.Paste. The ordinary
single-key matcher and current-focus PreviewExecuted/Executed route
remain required, as for the other editor commands above.

STATIC. After its inherited handled check, the RaptureTextBox's base
Executed handler compares this command at `0x0095ABC6`. Its Paste
arm requires composition-start `+0x1730` negative and IsReadOnly
clear (`0x0095ABD9..0x0095ABF2`). It calls clipboard helper
`0x00956520` at `0x0095AC11`. The helper requires the current
SqwtInterface pointer at `0x0135C2AC` and calls its slot `+0x54`.
RaptureSqwtInterface construction installs that pointer through
`0x0054E1BB -> 0x009741F0`, then table `0x00FA2D8C` at
`0x0054E1D8`. Its slot cell `0x00FA2DE0` selects `0x00548740`.

STATIC. The selected clipboard reader requests OpenClipboard with a
null owner, then GetClipboardData format 13 at `0x00548793..0x00548795`.
This is CF_UNICODETEXT. With a nonnull handle and usable GlobalLock
result, it scans 16-bit units until NUL. Units below `0x20`, except LF
and CR, become U+0020 (`0x005487B0..0x005487D1`). It converts through
`0x00448980 -> 0x00445AE0`, unlocks and closes. The scan ends at the first NUL. Clipboard success, lock validity and
termination are runtime conditions.

The following converter's ordinary text segment copies bytes until NUL or
format byte `0x02` (`0x00C99CF0..0x00C99D09`). Its selected space
replacement targets the multibyte U+3000 sequence, so short printable ASCII
without formatting or line breaks passes that stage unchanged. The editor's
allowed-character transforms at `0x0095AC2D..0x0095AC8B` remain separate.
With no current allowed-character property, `0x0098B880` supplies `0xFF`
and both transforms skip. The attached InputMethod.IsInputMethodEnabled
must read True, and InputMethod.SqwtInputMethodStatus must be absent or
nonzero at `0x0095AC90..0x0095ACD3`. TextBoxBase construction requests
the enabled value through `0x0097D6B6 -> 0x0098B5B0`. Later writers and
the current attached-property values remain conditions.

STATIC. The current positive MaxLength path checks capacity before
selection removal. In byte mode it reads document virtual `+0x34`
at `0x0095AD13`, computes `MaxLength - result + 1`, refuses a result
below 1, and compares the incoming byte length with the available count.
The fitting-input branch calls editor virtual `+0x11C` at `0x0095AD45`.
RaptureTextBox cell `0x00FC16B0` selects `0x00958C80`. Its separate
`+0x184` hook at `0x0095ACF1` selects `0x0066A430`, which returns zero.
The capacity calculation uses the document before selection removal.
Exact over-limit prefix behavior and other limit modes remain open.

The existing plain selected-range erase and document insertion contract
then applies through `0x009586C0`. The edit begins with current CaretIndex.
A nonzero signed selection calls `0x009585D0`, which orders S and S+L
through the CompletionDocument erase and uses the lower endpoint for
insertion. The admitted edit clears the selection and publishes the
returned insertion index at `0x00958DCF`. With composition start -1,
`0x00958E40 -> 0x00958A80` synchronizes the document to Text and its
TextChanged route. Downstream handlers remain conditional.

INFERRED for an admitted current focused, writable standard LogWidget editor,
successful Unicode clipboard input, short printable ASCII fitting the
current byte capacity, no marked records, composition, filtering, earlier
interception or intervening observer mutation. Pasting XY into abcd at caret
2 yields abXYcd and caret 4. Selecting [1,3) in either direction then
pasting XY yields aXYd, caret 3 and no selection. A nonempty selection supplies the lower insertion point.

MEASURED. The authenticated selected form declares CharacterCasing Normal
and MaxLength 512b. The current read-only and attached InputMethod values
come from constructed editor state. Current focus, physical key delivery
and successful platform service calls remain unmeasured. The admitted
command changes the draft. Multiline, marked text and IME remain open.

Reproduce with the executable and three authenticated carriers above.
Compare the activation and Paste spans, service setup and clipboard
reader to section-mapped PE instructions. Check the service cell
`0x00FA2DE0` and editing cell `0x00FC16B0` before joining the runtime
call to the existing [selection edit](#edits-of-a-plain-selected-range).

#### Current plain row Paste capacity

STATIC. Paste reads the current document at complete editor `+0x1978`
and calls its virtual `+0x34` at `0x0095AD08..0x0095AD13`. The normal
retained Wrap table cell `0x01077CA0` selects `0x0098C2B0`, which
returns Wrap `+0x60`. This integer is member `+0x30` of the embedded row
container at Wrap `+0x30`. Its constructor initializes the member to
zero at `0x0098E854`.

STATIC. Row append calls row virtual `+0x10` and adds the result to the
total at `0x0098E646..0x0098E64D`. WrapTextElement cell `0x01077BBC`
selects `0x0098C230`, which returns row `+8`. Row construction copies
fitted record `+4` into that field at `0x0098C3D9..0x0098C3DC`. The
rebuild constructs and appends that row at `0x0098D5C4..0x0098D5DE`.
Removal subtracts the same per-row counts at `0x0098E539`.

STATIC. The successful native fit return at `0x00CC228B` becomes the
fitted byte count through `0x0055B8FC`, or `0x0055B930`, and the record
setter at `0x005566CC`. The zero-return fallback at
`0x0055B93D..0x0055B93F` applies a separate rule. For a successful
plain row, the no-wrap count at `0x00CC0BEA -> 0x00CC0A10` counts one
byte for each printable ASCII unit and for the terminal `0x7F`. The
terminal row constructor begins at `0x0098BE5B` and its append is at
`0x0098BEA4`.

INFERRED for the current successfully realized single plain row with its
terminal unit. A draft of N printable bytes contributes N+1. A realized
empty row contributes 1. Paste evaluates capacity before erasing the
selection, so MaxLength 512b gives room 512, 508 and 0 for current
drafts of length 0, 4 and 512, respectively. A fresh Wrap with no
realized rows still reads zero from its initialized total. The Latin
single-row relation requires current realization. General formatting,
multiple rows and the timing of realization relative to key dispatch
remain open.

Reproduce with the authenticated executable above. Read the two
dispatch cells, the Wrap constructor and append and removal stores,
then follow the fit return to fitted record `+4` and row `+8`.
The separate Completion and Line readers belong to other document
metrics.

### Ordinary Control+C Copy in the LogWidget editor

STATIC. In the pinned executable, TextBoxBase activation constructs gesture
`0x0135CB98` with key C (`0x43`), modifier word 2 (Control), zero range end
and up flag, and repeat allowance 1 at `0x0097CAF0..0x0097CB12`. Binding
`0x0135CAC0` receives command `0x0135DE18`, a null target and a clear
handled-events option at `0x0097CB86..0x0097CBA6`, then joins the current
editor collection at `0x0097CBEC`. Initializer
`0x00F25BF9..0x00F25C19` names the command `TextBoxBase.Copy` from literal
`0x01074D40`. The ordinary single-key matcher requires exact modifier word 2
and key C. Its repeat rejection is bypassed by allowance 1. Current-focus,
preview, prior handlers and command admission remain required, as for the
other editor commands on this page.

STATIC. The current RaptureTextBox Executed cell
`0x00FC1570 -> 0x0066A3C0` forwards Copy through `0x0066A425` to
`0x0095A980`. After the inherited handler and handled check
(`0x0095A9C9..0x0095A9D4`), the Copy arm at
`0x0095AE87..0x0095AEF2` requires nonnegative SelectionStart and nonzero
signed SelectionLength. It passes the current start S and S+L to
`0x00957E30`, then requests the clipboard writer `0x00956540` with flag 0.
The local eligibility tests for this arm use the current selection start
and length. Earlier route and handler gates still apply.

The range helper orders the supplied nonnegative endpoints
(`0x00957E89..0x00957E9E`) and maps both to rows through the current document
at complete editor `+0x1978`, virtual `+0x20`. In the same-row arm,
`0x00957ECE..0x00957F2D` obtains each endpoint's byte offset through
`0x00956C20` and copies the intervening bytes. That helper reads the row
start and row text through virtual `+0x28/+0x48`, then constructs a prefix
layout for the character count from row start
(`0x00956C77..0x00956CF6 -> 0x00988730`). The prefix constructor exports
the fitted prefix byte length at `0x0098889C..0x009888A1`. For a successfully
realized, unmarked printable-ASCII row, one character contributes one byte.
Both endpoints must be valid positions in that row. Multibyte and
multiline extraction remain open.

STATIC. `0x00956540` obtains the current SqwtInterface through
`0x00974220`, whose getter reads `0x0135C2AC`. A null pointer skips the
service call. Flag 0 bypasses the optional `0x0097FBC0` transformation
(`0x00956589..0x00956596`, `0x009565E1..0x009565E3`). It forwards the
extracted string through service slot `+0x50` at `0x009565A8..0x009565B0`.
The constructor-selected RaptureSqwtInterface cell
`0x00FA2DDC` selects `0x00548630`, adjacent to the separate Paste reader.
The previously documented service installation remains a current-state
condition.

The selected writer passes the string through the service's current
formatter at `+8` using `0x00C99E40` with flags `(1,0,1)`
(`0x00548678..0x00548687`). Its ordinary text-run path copies bytes until
NUL or format byte `0x02` (`0x00C99CF0..0x00C99D09`). The zero second
flag skips the word-filter call, and the selected U+3000-to-space
replacement does not change printable ASCII. The writer requests
OpenClipboard with a null owner, EmptyClipboard, and UTF-8 codepage
65001 conversion through MultiByteToWideChar. It allocates and locks the
Unicode buffer, includes the source NUL by passing input length -1, then
requests SetClipboardData format 13, CF_UNICODETEXT
(`0x0054868C..0x005486F0`). It frees the allocation when SetClipboardData
returns null, then requests CloseClipboard. Platform success is unobserved.

STATIC. After the clipboard helper returns, the Copy arm requests
SelectionStart -1 through `0x00958340` at `0x0095AEFA..0x0095AF02`.
This happens without checking clipboard success, including the null-service
return. With accepted property notification, callback
`0x00958F13..0x00958F48` sets both selected-row caches to -1, requests
SelectionLength 0 through `0x00958370`, and requests TextArea redraw.
The arm then marks the command handled at `0x0095B3B4`. The no-selection
branches also mark it handled, but skip extraction, service and selection
writes.

INFERRED for one admitted current focused standard editor with a valid
nonempty selection in one successfully realized, unmarked printable-ASCII
row with successful prefix fitting and the selected constructed service.
Completion, composition and intervening observers stay outside this route. In `abcd`, either `(S,L)=(1,2)` or `(3,-2)`
requests Unicode text `bc`. With accepted selection writes it leaves draft
`abcd` and CaretIndex unchanged, clears the selection to `(-1,0)`, and
removes its selection rectangle. The redraw follows the selection write. A repeated admitted Copy after that clearing has no
selection and requests no second clipboard write. The same native Copy arm
permits read-only state. Physical delivery, current focus/service/formatter,
platform clipboard success and final pixels remain unobserved. Cut is a
separate command arm.

Reproduce with Ghidra 12.1.4 and the identified executable and selected
LogWidget carriers. Verify the Copy command registration and the current
clipboard service cell, range helper and selection callback against
file-backed instructions.

### Qualified primary-log Control+R

STATIC. In the authenticated `key_config.csv` identified by the tell contract,
row 37 selects `UILuaCommands.ReplayTell`. Type 0 and the unchanged inline
`KeyResponseTell1` default supply `R Control`. The separate modifier cell is
`**`. The row selects key-down, no repeat and no handled-events override,
kind 0 parameters and the anchor option. Columns 12 through 15 repeat that
default. Row 8 instead selects `RaptureCommands.MoveCharacterAutoRun` with
plain `R`. Both rows lie in the first enabled range `(1,262)`.

The [profile and group loader](../input/player-movement-command-origin.md)
applies the selected configuration and substitution conditions. For current profile
0, group 0 is the Desktop collection. An unchanged substitution and successful
parse/installation are required. An omitted target remains null only without
another property supplying one. The inline parser maps Control to modifier 2
at `0x00946FE9..0x00946FF3`. Single-key matcher `0x0068C5D0` rejects repeat
when disallowed (`0x0068C60E..0x0068C618`), compares the key at
`0x0068C66F..0x0068C672`, and requires exact current modifier equality at
`0x0068C674..0x0068C67C`. Thus modifier 2 can match the default reply gesture
and cannot match row 8's plain-R modifier 0. This comparison qualifies only the two default bindings above.

STATIC. The selected standard `LogWidget.form` editor is `TextBox_ChatInput`,
with local `Style_TextBox` and `SqwtStyle=TEB_chat_input`. The authenticated
form, template and the two named default-style definitions contain no R
KeyBinding. Native TextBoxBase activation `0x0097BDF0..0x0097D275` has 19
single-key constructor calls to `0x0068C550`, covering arrows, Home, End,
Delete, V, C, X, A, PageUp and PageDown, with no R or nonzero range end.
The census covers these selected declarations and constructor calls.

For input interface I of the standard RaptureTextBox, vtable cells
`0x00FC1500/0x00FC1504` select `0x0091C750/0x0066BB40` for PreviewKeyDown
and KeyDown. The preview handler forwards its current store only when I+0x64
and I+0x4C are nonnull and the route-stop byte is clear. With I+0x19B0 zero,
R bypasses the Tab completion arm and reaches TextBoxBase `0x0097A380` at
`0x0066BCD9`. After the generic handler `0x0091F440` at `0x0097A3AC`, the
built-in printable-key suppression requires both unhandled input and
`[0x01356FC8] & 0xB == 0` (`0x0097A3B1..0x0097A3C7`). Control=2 skips this
suppression. The later A-Z test and handled store at `0x0097A462` therefore
do not consume this qualified Control+R merely because the editor is focused.
Nonzero completion and other current handlers remain separate conditions.

The admitted descendant-before-ancestor route may reach Desktop's group-0
binding. The [keyboard consumer](../input/keyboard-movement-bindings.md) supplies
the current preview, matcher, provider ordering and handled gates.
A matching untargeted RoutedCommand uses the current focus scope through
`0x00927FA0 -> 0x0091F590 -> 0x0091EE90`. Delivery to Desktop's subscribed
root still requires the current registered scope/ancestor chain and unblocked
[command routing](sqwt-command-parameter-consumer.md).

OBSERVED in authenticated bytecode. Desktop connector `init`, `main/f0`
PCs 403-405, registers `UILuaCommands.ReplayTell` through the shared
`setUICommandCondition` root helper. The published helper requests `_widget`
and priority 5. `processUICommandEvent`, `main/f62`, requires `work.mode > 1`
and the root sender before its reply arm. PCs 135-155 require shown static
widget 2 and literal-true input enable, then request its widget focus, chat
control focus and `setReplayTellHistroyChatMode` in that order. The tell
contract owns the received-history walk and temporary mode 3 effects.

INFERRED. Under those current profile, unchanged-default, zero-completion,
shown/input-enabled primary-log and unblocked route conditions, one ordinary
nonrepeat Control+R down can invoke the stock primary reply walk while the
standard editor holds keyboard focus. Current profile/substitution, focus
registration, inherited callback effects and physical delivery remain open.
Received text and history enter through the separate
[LogControl row trigger](logcontrol-talker-name.md#receivetell-on-a-processed-logwidget-row).

Compare the cited instructions and dispatch cells against the identified
executable using Ghidra 12.1.4. The authenticated
[script and binding inputs](https://github.com/XIVLegacy/xivl-client-scripts/blob/4f9ae78f0a028f5521923fa2918bb1c81972fd95/docs/tell-chat-mode-and-reply-contract.md#source-identity-and-method)
identify the key export and Desktop LPB whose selected rows and functions
support this route.

## Reproduction

Run `python tools/verify_sqwt_tab_scroll_text.py`, adding `--exe
orig/ffxivgame.exe` to compare the pinned bytes. Run `python
tools/census_sqwt_tab_scroll_text.py --install <client/sqwt> --blowfish
<xivl-tools/tools/blowfish.py>` to recount the install. The decode keeps every
file in memory and prints counts only.

## Painter requirements for LogWidget

A painter for installed forms needs these rules before it can admit and paint
`LogWidget`. Each item cites the section above.

1. Admit the five element names with the attribute sets in the `LogWidget`
   table. The values that need a parser are `AutoHidden` and `Auto` for the
   scroll bar visibility, the text-id references in `Header`, `IndentHasName`
   and `IndentNoName`, and the byte-suffixed `MaxLength`.
2. Resolve each `SqwtStyle` through the style file named by the form root, read
   the seven condition slots of every leaf `Frame` part in the slot order, and
   apply the Reserved and Anchored fallbacks. INFERRED, since the lookup order
   for a style missing from that file was not traced.
3. Build the `TabControl` template as the Grid described above, keep the arrow
   buttons Collapsed from construction until a scroll changed event arrives, and expose the content panel as
   `PART_SelectedContentPanel` and the headers as the named `TabItem` elements.
   Expose `PART_ContentHost` with `PART_TextArea` on the `TextBox` and on each
   `LogControl`, and `PART_VerticalScrollBar` with its track, thumb and arrow
   parts under the `LogControl` host.
4. Draw `TBC_chat_selectedContent` behind the selected content and
   `TBI_basis_header` behind each header, whose slot is an open question. Drawing
   nothing for the `NULL` tab panel frame is INFERRED, since the resolution of a
   `NULL` part is UNKNOWN, so a painter marks it as an authored choice.
5. Follow the add rules. While nothing is selected, select the last added item
   when it is a Visible `TabItem` and ignore any other item without appending it.
   With a selection, append the added item's content to the content panel unless
   it is already there, and set it Hidden. On a selection change append the
   content unless it is already a child, set it Visible, and set the content of a
   deselected item Hidden.
6. Apply the Control measure and arrange rules for every control here, the
   ScrollViewer double inset, and the presenter extent and viewport rules. The
   TextBox arrange reduces to the Control arrange when the line limits are the
   defaults and the final height is at least the one-line floor.
7. Draw the chat input frame from `TEB_chat_input` with no text and no caret
   skin, the log scroll bar parts from `SCB_chat`, and the bar Visibility from
   the table in the `ScrollViewer` section. For an active editor with a
   realized short ASCII row, use the
   [plain caret rectangle](#plain-logwidget-caret-rectangle) when the draw
   phase is admitted. The empty-document case and the resolution of an
   undefined track part remain UNKNOWN.
8. Treat the `Style_TextBox` and `Style_LogControl` template styles as inert for
   a static draw, since they hold only triggers.

Items 1 to 8 do not settle the open questions above. A painter that needs the
selected header skin, the header width, the `NULL` part resolution or the
caret phase before those are answered has to label its choice as authored.

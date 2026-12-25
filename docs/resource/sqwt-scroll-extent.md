# Sqwt scroll extent and offset rules

A Sqwt `ScrollViewer` keeps extent, viewport and offset in layout units, not in
items. It reads them from one `IScrollInfo` object, clamps every requested
offset with one shared rule, and publishes the result to the scroll bars, the
content presenter and a `ScrollChanged` event. This page records the interface,
the units, the clamp, the line, page and wheel steps, the bar join, the default
100 millisecond offset animation and the reveal rule for focus and selection.

STATIC below means an instruction, constant or RTTI name read from the binary.
INFERRED means a role or consequence drawn from those reads. Nothing here was
observed in a running client.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, size `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32 image
base `0x00400000`. All addresses are VA. The producing tools are Capstone over
a `pefile` section mapping for disassembly, cross-references and table reads,
and an RTTI walk through the locator pointer before each vtable.

These pages own the neighbouring facts and are not repeated here.

- [Tab, scroll and text parts](sqwt-tab-scroll-text-parts.md#scrollviewer-and-scrollcontentpresenter):
  viewer properties, the bar visibility table, mode text and defaults, and the
  [measure and arrange rules](sqwt-tab-scroll-text-parts.md#layout-rules).
- [Track and ScrollBar requests](sqwt-track-rectangle-requests.md): thumb
  length, thumb position, minimum thumb size and the drag inverse.
- [Scroll and drag events](../input/sqwt-scroll-and-drag-events.md): the viewer
  action for each scroll event byte.
- [ListBox constructed parts](sqwt-listbox-constructed-parts.md): the vertical
  `VirtualizingStackPanel` case, its wheel, arrow keys and vertical reveal.

## The IScrollInfo family

STATIC. The interface has 31 slots. The abstract table is `0x01073164`. Four
concrete tables exist.

| Implementation | Table | Interface position |
|---|---|---|
| `ScrollViewer::InnerScrollInfo` | `0x010731E4` | own object, embedded at viewer `+0xB60` |
| `TextBoxBase::TextBoxScrollInfo` | `0x0107531C` | object `+0x2A4` |
| `StackPanel` | `0x0107F144` | panel `+0x2F8` |
| `VirtualizingStackPanel` | `0x0107F5F4` | panel `+0x300` |

The slot names are INFERRED from what each body reads or writes. The bodies are
STATIC. The columns give the function in each table.

| Slot | Role | Inner | TextBox | StackPanel | Virtualizing |
|---:|---|---|---|---|---|
| `+0x14` | get ExtentHeight | `0x009705D0` | `0x00979FE0` | `0x009B6C40` | `0x009B78B0` |
| `+0x18` | get ExtentWidth | `0x009705E0` | `0x00979FF0` | `0x009B6C50` | `0x009B78C0` |
| `+0x1C` | get HorizontalOffset | `0x009705F0` | `0x0097A000` | `0x009B6C60` | `0x009B78D0` |
| `+0x20` | get owner viewer | `0x00970600` | `0x0097A010` | `0x009B6C70` | `0x009B78E0` |
| `+0x28` | get VerticalOffset | `0x00970620` | `0x0097A030` | `0x009B6C90` | `0x009B7900` |
| `+0x2C` | get ViewportHeight | `0x00970630` | `0x0097A040` | `0x009B6CA0` | `0x009B7910` |
| `+0x30` | get ViewportWidth | `0x00970640` | `0x0097A050` | `0x009B6CB0` | `0x009B7920` |
| `+0x34` | LineDown | `0x00970710` | `0x0097A100` | `0x009B6DE0` | `0x009B7DA0` |
| `+0x38` | LineLeft | `0x00970780` | `0x0097A110` | `0x009B6E00` | `0x009B7DE0` |
| `+0x3C` | LineRight | `0x009707F0` | `0x0097A120` | `0x009B6E20` | `0x009B7E20` |
| `+0x40` | LineUp | `0x00970860` | `0x0097A130` | `0x009B6E40` | `0x009B7E60` |
| `+0x44` | MakeVisible | `0x009712E0` | `0x0097A9B0` | `0x009B7100` | `0x009B7EA0` |
| `+0x58` | PageDown | `0x00971310` | `0x0097A180` | `0x009B6EA0` | `0x009B7AA0` |
| `+0x5C` | PageLeft | `0x00971340` | `0x0097A190` | `0x009B6EC0` | `0x009B7AC0` |
| `+0x60` | PageRight | `0x00971370` | `0x0097A1A0` | `0x009B6EE0` | `0x009B7AE0` |
| `+0x64` | PageUp | `0x009713A0` | `0x0097A1B0` | `0x009B6F00` | `0x009B7B00` |
| `+0x68` | set HorizontalOffset | `0x009711C0` | `0x0097A830` | `0x009B6FC0` | `0x009B7C60` |
| `+0x6C` | set VerticalOffset | `0x00971250` | `0x0097A8F0` | `0x009B7060` | `0x009B7D00` |
| `+0x70` | set ViewportHeight | `0x009706B0` | `0x0097A1C0` | `0x009B6D80` | `0x009B79F0` |
| `+0x74` | set ViewportWidth | `0x009706E0` | `0x0097A210` | `0x009B6DB0` | `0x009B7A20` |
| `+0x78` | set repeat flag | `0x00970520` | `0x0097A240`, no effect | `0x009B6F60`, no effect | `0x009B7B40` |

STATIC. Slots `+0x04` to `+0x10` get and set two flag bits. Slot `+0x24` sets
the owner and does nothing in the Inner and TextBox forms. Slots `+0x48`,
`+0x4C`, `+0x50` and `+0x54` are tail jumps to the line slots `+0x34`, `+0x38`,
`+0x3C` and `+0x40`, so a wheel step equals a line step. MakeVisible returns an
empty zero rectangle in all four forms and scrolls nothing. Reveal uses the
[viewer route](#scroll-into-view) instead.

STATIC. The embedded object starts with a line step of 24.0, both flag bits set
and the repeat flag clear (`0x0097344C..0x00973499`).

| Inner field | Offset |
|---|---:|
| owner viewer | `+0x04` |
| ExtentHeight, ExtentWidth | `+0x08`, `+0x0C` |
| HorizontalOffset, VerticalOffset | `+0x10`, `+0x14` |
| ViewportHeight, ViewportWidth | `+0x18`, `+0x1C` |
| line step | `+0x20` |
| flags, bit 2 is the repeat flag | `+0x24` |

### Which object a viewer uses

STATIC. The selector `0x00970320` returns the pointer at viewer `+0x3B8` when it
is nonnull and the embedded object at `+0xB60` otherwise. The base constructor
clears `+0x3B8` at `0x009733EB`. Two derived constructors set it.
`ListBoxScrollViewer` stores the items panel interface at `0x0096D1BA`.
`TextBoxScrollViewer` stores the text box interface at `0x0097BB48`.

INFERRED from the absence of another direct nonnull writer in the control code.
A plain `ScrollViewer` always scrolls with `InnerScrollInfo`, even when its
content is a `StackPanel`.

## Units, extent and viewport

STATIC. All values are single-precision layout units. No path converts an offset
to an item count, except the text box line rules below, which work in lines and
store units again.

| Source | Extent | Viewport |
|---|---|---|
| Inner | desired width and height of the presenter, copied from viewer `+0x888` and `+0x88C` by `0x00970D40` | presenter ViewportHeight `+0xA24` and ViewportWidth `+0xA2C`, passed by viewer arrange `0x00970DF0` |
| Stacking panels | panel measure, `0x009B71D0` and `0x009B7FD0`: sum on the stacking axis and maximum on the other axis. The virtualizing form keeps the stacking extent stored by the items control instead when the dword at panel `+0x2F8` is nonzero (`0x009B80F8`) | same viewer arrange call |
| Text box | measured text size, set by `0x0097A060` (height) and `0x0097A0C0` (width) | same viewer arrange call |

STATIC. The Inner copy runs when a child reports a changed desired size. It
needs a template at viewer `+0x318` and the child must be that template's root
at `+0xB0`. Otherwise nothing changes.

STATIC. The shared measure helper `0x0093CD90` truncates a desired size to whole
units through `0x009D6600` (`0x0093CEC4`, `0x0093CED9`, `0x0093CFD6` and
`0x0093CFEB`). An Inner extent is therefore a whole number. INFERRED. A stacking
panel measures its children with 10000000.0 on its own axis (`0x0107EFA4` and
`0x0107F434`).

STATIC. A changed extent or viewport is stored and queues the viewer. The offset
is not clamped again at that point. The text box is the exception. When its
viewport height becomes at least its extent height, `0x0097A1C0` and
`0x0097A060` request vertical offset 0.

## Offset clamp

STATIC. All eight offset setters apply the same tests in this order. `o` is the
request, `E` the extent of the scroll info on that axis, and `V` the viewport
published by the viewer, `+0x3A4` for width and `+0x39C` for height. `V` is not
the viewport field of the scroll info. The Inner horizontal form is
`0x009711C5..0x0097124D`.

| Order | Test | Stored offset |
|---:|---|---|
| 1 | `o < 0` | 0 |
| 2 | `E <= V` | 0 |
| 3 | `V == 0` | 0 |
| 4 | `o + V >= E` | `E - V` |
| 5 | otherwise | `o` |

STATIC. If the stored value would not change, nothing else happens. Otherwise
the setter stores it and queues the viewer through viewer slot `+0x11C`,
`0x00971970`. The two panel forms store an unclamped request and queue nothing
when they have no owner viewer. The text box forms also queue a redraw through
`0x0093B130` of the scroll info element itself and of its caret at `+0x2D0`.

STATIC. No rounding is applied to the offset. A fractional request stays
fractional.

## Line, page and wheel steps

STATIC. Each step adds or subtracts the amount below and calls the clamped
setter.

| Form | Line and wheel notch | Page |
|---|---|---|
| Inner | 24.0 (`0x01072AFC`) | published viewport, viewer `+0x39C` or `+0x3A4` |
| Virtualizing | 24.0 (`0x0107F56C`) | own viewport field |
| StackPanel | 8.0 (`0x00F57E48`) | own viewport field |
| Text box | [line rules](#text-box-steps) | [line rules](#text-box-steps) |

STATIC. No page step keeps an overlap. A page is exactly one viewport.

STATIC. The Inner and Virtualizing forms accelerate while the repeat flag is
set. Each line call then uses `min(48.0, previous step * 1.2)`
(`0x01073260`, `0x01072B04` and `0x0107F574`). With the flag clear the step
returns to 24.0. The line call clears the flag at its end
(`0x0097076A`), so the caller must set it before every repeated line. The
repeated steps are 28.8, 34.56, 41.472 and then 48.0, up to float rounding.

### Commands that drive the steps

STATIC. The viewer Executed handler is `0x009713D0`. It first calls the base
handler and stops if the event is already handled. The integer at event `+0x84`
is the wheel count described in the
[wheel step](sqwt-listbox-constructed-parts.md#ordinary-wheel-admission-and-step).

| Command | Condition | Action |
|---|---|---|
| PageUp `0x0135C210`, PageDown `0x0135BD10` | computed vertical visibility `+0x3AE` is 2 | one page. Otherwise the event stays unhandled |
| LineUp `0x0135C0B0` | count `n > 0` | LineUp `n` times, repeat flag untouched |
| LineUp `0x0135C0B0` | count `n < 0` | LineDown `-n` times, repeat flag untouched |
| LineUp `0x0135C0B0` | count 0 | set the repeat flag, one LineUp |
| LineDown `0x0135BC08`, LineLeft `0x0135C170`, LineRight `0x0135BB18` | none | set the repeat flag, one line |
| ScrollToTop `0x0135BDD0` | none | request vertical offset 0 (`0x00970340`) |
| ScrollToBottom `0x0135BE90` | none | request ScrollableHeight `+0x38C` (`0x00970EC0`) |

STATIC. The repeat flag becomes 1 when the dword at event `+0x98` is nonzero.
The event constructor `0x00929100` copies that dword from command parameter
`+0x74`. The
[pad gesture](sqwt-command-parameter-consumer.md) writes its held direction bits
there. `KeyGesture` `0x0068C5D0` writes 1 there when the key event byte `+0x29`
is nonzero, else 0 (`0x0068C67E..0x0068C688`). That byte is the key repeat mark,
INFERRED. Every arm that acts marks the event handled.

STATIC. The viewer installs these keys at `0x00971A40`: `0x21` PageUp, `0x22`
PageDown, `0x21` with modifier 2 ScrollToTop, and `0x22` with modifier 2
ScrollToBottom. The constructor also makes the viewer itself not focusable
(`0x0097363C`).

### Page keys inside an items control

STATIC. An items control attaches its own Executed handler `0x00962840` to its
viewer (`0x0096329B..0x009632A7`). It runs only when the control has keyboard
focus within, a viewer at `+0x3F4`, a panel at `+0x3F0` and mask 8 clear at
`+0x47C`. The bar on the panel axis must have computed visibility 2. It moves
focus, not the offset. The following rules apply with a bound source at
`+0x354`. `O` and `V` are the panel offset and viewport on its axis, `E` its
extent, `F` the focused index at `+0x388` and `N` the item count at `+0x380`.
`at(x)` is `0x00961640`: 0 for a negative `x`, else the first item whose
cumulative end is greater than `x`, capped at the last item. `start(i)` is
`0x00961550`, the sum of the sizes before item `i`.

PageDown (`0x009628AD..0x00962B5F`):

1. If `F + 1 >= N`, only mark the event handled.
2. Let `t = at(O + V)`.
3. If `F` is not `t - 1`: focus `N - 1` when `E <= O + V`, else focus `t - 1`
   when `t >= 1`.
4. If `F` is `t - 1`: let `y = start(t) + V` and `u = at(y)`. Subtract 1 from
   `u` when `E > y`. Focus `u` when it is not negative.

Every PageDown path marks the event handled.

PageUp (`0x00962B6D..0x00962D41`):

1. Let `p = O - 1` when `O >= 1`, else `p = O`. Let `i = at(p)`, plus 1 when
   `p > 0`.
2. If `i` is negative, only mark the event handled. If `F` is not `i`, focus
   `i`.
3. If `F` is `i`: let `q = max(0, O - V - 1)`. Focus `at(q)`, plus 1 when `q` is
   not 0.

The focus change then uses the [reveal rule](#scroll-into-view) to scroll.
INFERRED. A control without a bound source takes a second arm at `0x00962D46`,
which finds a realized child by position through `0x009B8360`.

### Text box steps

STATIC. The text box form forwards to virtuals of its text box. `h` is the line
height at `+0x1964`, `n` the visible line count at `+0x179C`, `N` the document
line count from slot `+0x24` of the document at `+0x1978`, and `W` the
published viewport width at `+0x71C`. `trunc` drops the fraction.

| Step | Function | New offset |
|---|---|---|
| LineDown | `0x009574D0` | with `t = offset / h + 1`: `t * h` if `t + n < N`, else extent height less viewport height |
| LineUp | `0x00956AE0` | `max(0, offset / h - 1) * h` |
| PageDown | `0x00957610` | `k = trunc(offset / h + n)`, lowered to `N - n` if `k + n >= N`, floor 0, then `k * h` |
| PageUp | `0x00957780` | `max(0, offset / h - n) * h` |
| LineLeft | `0x00956A90` | `max(0, offset - 8)` |
| LineRight | `0x00957590` | `min(offset + 8, extent width - W)`, only if that limit is positive |
| PageLeft, PageRight | `0x009576B0`, `0x00957700` | as LineLeft and LineRight with `W` for 8 |

`LogControl` shares these functions. The visible line count is described with
the [page row count](logcontrol-key-wait.md#page-row-count).

## Publishing an update

STATIC. `0x00971970` appends the viewer to a per-thread list unless it is
already there. The list is at `+0x2088` of the block that the thread's TLS data
points to at `+0x1C`. The drain `0x00973DC0` removes the first entry before it
processes it and repeats until the list is empty. It calls `0x00973D40` for each
entry in insertion order (`0x00973ED7`). That function samples the scroll info
and calls `0x00973660`, which works in this order.

1. Compute both bar visibilities from mode, extent and viewport. The test is
   strict, extent greater than viewport. A mode byte above 4 acts as Visible.
   Each axis is decided alone. A bar that takes space can change the other axis
   only through a later layout and a later update.
2. Store ScrollableHeight and ScrollableWidth as `max(0, extent - viewport)`.
3. For each existing bar, horizontal then vertical, set Visibility, Maximum
   (`0x00967500`) to the scrollable size, ViewportSize (`0x0098A100`) to the
   viewport and Value (`0x00966C00`) to the offset.
4. Store the viewport and extent properties.
5. For a missing bar, store the offset property directly.
6. Raise `ScrollChanged` if at least one of the six changes is not 0. The change
   base for the next event becomes the scroll info offset, viewer `+0xC80` and
   `+0xC84`, not the published offset.

STATIC. This is not the only source of the event. The property callback
`0x00972660` also raises one `ScrollChanged`, without a zero test, when it is
notified of an extent, viewport or offset property. The direct stores of step 4
do not call it. The store of step 5 does, and so does each later change of an
offset property, such as an animation sample.

STATIC. The viewer never writes Minimum, SmallChange or LargeChange. With
Maximum `E - V` and ViewportSize `V`, the
[Track request](sqwt-track-rectangle-requests.md#height-axis-track-request)
reduces to thumb length `L * V / E` and thumb start `L * offset / E` for a track
of length `L`, before the minimum thumb size applies. INFERRED.

STATIC. The property callback `0x00972660` creates a bar the first time its
computed visibility becomes nonzero, through `0x00972390` (horizontal) and
`0x00972500` (vertical). A Hidden bar therefore exists and a Collapsed one may
not. The callback runs inside step 1, so a new bar already receives step 3 of
the same update. The `TabPanel` virtual `0x009BCE40` also creates the horizontal
bar of its viewer and does not test visibility.

| ScrollChanged field | Value | Change |
|---|---:|---:|
| ExtentHeight | `+0x1C` | `+0x20` |
| ExtentWidth | `+0x24` | `+0x28` |
| HorizontalOffset | `+0x2C` | `+0x30` |
| VerticalOffset | `+0x34` | `+0x38` |
| ViewportHeight | `+0x3C` | `+0x40` |
| ViewportWidth | `+0x44` | `+0x48` |
| the viewer | `+0x4C` | none |

### Presenter translation

STATIC. The viewer handler `0x00970E50` moves the presenter by minus both
offsets, through `0x009C2C10` (horizontal) and `0x009C2C50` (vertical). It acts
only when the event is not handled, the source is this viewer, content exists
and CanContentScroll is set (viewer `+0x3B4` mask `0x20`). The default is set
(`0x00973381`). `TextBoxScrollViewer` clears it at `0x0097BB3F`, so a text box
viewer never moves its presenter. An unhandled event from this viewer is marked
handled even when nothing moves (`0x00970EAC`).

## Offset animation

STATIC. The scroll info offset changes at once. When a bar exists, the viewer
offset properties follow the bar Value through a join built by `0x009720C0`
when that bar is created. The integer at viewer `+0xC88` selects the join.

| `+0xC88` | Join |
|---|---|
| 0 | a `Binding` from the offset property to the bar Value |
| nonzero | an `EventTrigger` on the bar ValueChanged event `0x0135ADE8` that begins a `DoubleAnimation` on the offset property |

STATIC. The animation has Duration `+0xC88` milliseconds (`0x009722D2`),
ToAccelType 2, SlowDown (`0x009722EB`), and a To value bound to the bar Value
(`0x0097236D`). From stays unset. Its storyboard names the completed command
ScrollAnimeEnd `0x0135BF50` (`0x0097229D`).

STATIC. The constructor writes 100 to `+0xC88` at `0x00973575`. The only caller
of the setter `0x00970910` is the `LogControl` constructor at `0x00596131`,
which passes 0. So a log scrolls at once and every other viewer uses 100.

INFERRED from the [animation clock](sqwt-double-animation-clock.md) and the
[SlowDown curve](damage-plate-numeric-presentation.md#conditional-native-doubleanimation-sample).
With elapsed `Q` milliseconds and `t = floor(10 * Q) / 1000` limited to 1, the
offset is `start + (target - start) * (3 t^2 - 2 t^3)`. The published offset,
the `ScrollChanged` offsets and the presenter position ease over 100 ms, while
the thumb moves at once. A viewer without the bar for that axis does not
animate it.

INFERRED. After the extent shrinks, the scroll info can hold an offset above
the new limit until the next setter call. The bar hides this, because
`0x00966CF0` lowers Value to Maximum and then raises it to Minimum. Without a
bar the stale offset is published as it is.

## Scroll into view

STATIC. A focused element asks to be revealed with a rectangle that travels up
the parents. The viewer handles it at `0x00970EF0`. It does nothing when either
viewport size from the scroll info is negative (`0x00970F6F..0x00970F8B`). A zero
size goes on and falls under case 1. It handles the vertical axis first and the
horizontal axis second, with the same rule. `a` is the rectangle start in viewer
coordinates, `s` its size and `V` the viewport size.

| Order | Case | Delta |
|---:|---|---|
| 1 | the visible part equals the whole viewport | 0 |
| 2 | the visible part equals `s` | 0 |
| 3 | `s >= V` and the rectangle overlaps or touches the viewport | 0 |
| 4 | `a < 0` | `a` |
| 5 | otherwise | `a + s - V` |

STATIC. The request is the published offset, viewer `+0x384` or `+0x37C`, plus
the delta. It goes to the clamped setter even when the delta is 0. The vertical
case is also covered by the
[ListBox reveal](sqwt-listbox-constructed-parts.md#vertical-reveal-offset).
The horizontal arm is `0x00971079..0x0097114A`.

INFERRED. The published offset is the animated one. A reveal that arrives during
an animation is computed from the current intermediate position, and a zero
delta then stops the scroll at that position.

STATIC. Reveal by item index is `0x00961E40`. An index at or above the item
count becomes the last item. The control then needs a bound source, an items
panel at `+0x35C` and a viewer whose `+0x3B8` pointer is nonnull, else nothing
happens. With item start `S`, end `X`,
offset `O` and viewport `V` from the scroll info, it requests `S` when
`S <= O`, requests `X - V` when `X > O + V`, and otherwise requests nothing. A
panel whose axis byte at `+0x304` is not 1 uses the horizontal slots at
`0x00961FF0..0x00962090`. A negative index needs only the items panel. It asks
the panel to reveal a rectangle at the panel origin with width 10000000 and
height 0 (`0x00961E6F..0x00961EB2`).

INFERRED. That request does not scroll to the top. The panel body `0x0092B530`
adds the element position and passes the rectangle to the parent. At the viewer
a height of 0 always equals the visible height, so the vertical delta is 0 by
case 2. The width gives a horizontal delta of 0 by case 1 or 3 while the
rectangle still overlaps the viewport. The viewer only requests its published
offsets again.

## ScrollBar commands and events

STATIC. The bar Executed handler `0x009899C0` turns a command into a Scroll
event with the byte at event `+0x20`. This names the producers of bytes 1, 4
and 7 in the [viewer action table](../input/sqwt-scroll-and-drag-events.md#scrollviewer-scroll-event-handler).

| ScrollBar command | Byte | Own change if unhandled |
|---|---:|---|
| ScrollToTop `0x0135EFF0` | 1 | Minimum `+0x34C` |
| PageUp `0x0135F4F0`, PageLeft `0x0135F090` | 2 | Value less LargeChange `+0x33C` |
| PageDown `0x0135EE10`, PageRight `0x0135ED68` | 3 | Value plus LargeChange |
| ScrollToBottom `0x0135F270` | 4 | Maximum `+0x344` |
| LineUp `0x0135F450`, LineLeft `0x0135F3B0` | 5 | Value less SmallChange `+0x354` |
| LineDown `0x0135EF50`, LineRight `0x0135EEB0` | 6 | Value plus SmallChange |
| ScrollToHorizontalOffset `0x0135F310`, ScrollToVerticalOffset `0x0135F130` | 7 | the integer at event `+0x7C` |

STATIC. Bytes 1 to 6 carry the current Value. The viewer marks every Scroll
event handled, so inside a viewer the own change of the bar is not used. The
viewer then scrolls by its own line and page steps, and the RangeBase defaults
SmallChange 0.1 and LargeChange 1.0 have no effect there. INFERRED. Bytes 1 and
4 from a horizontal bar do nothing at all.

## Open

- The consumer of the two scroll info flag bits at slots `+0x04` to `+0x10`.
- The order in which the items control and viewer Executed handlers see one
  page command.
- The item route for page keys without a bound source beyond its entry.
- The order of the update drain against layout, animation and draw in one frame.
- How a second offset change restarts a running animation.
- Whether any computed write installs a `StackPanel` interface on a viewer.
- The writer of the panel dword `+0x2F8` that replaces the summed extent.
- NaN inputs to the clamp and reveal tests.
- No live session was observed, so on-screen timing and positions are unproven.

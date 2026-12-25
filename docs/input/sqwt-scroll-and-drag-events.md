# Sqwt scroll and drag events

This page describes the ScrollViewer scroll event receiver, the Thumb pointer
route into that receiver, and the separately routed drag-and-drop events.
The [mouse preview producer](sqwt-mouse-preview-producer.md) arms drag and drop
when `DragDrop.Id` and `DragDrop.SourceCategory` are nonzero.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, image base `0x00400000`, size
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. The
observations come from Ghidra 12.1.4 through ghidra-cli decompilation of
`0x009701C0`, cross-reference queries, and PE section reads of the literals.
Reproduce by querying references to each address below and reading the NUL
terminated ASCII at it. The Thumb pointer route uses LLVM objdump 21.0.0
disassembly of the cited VAs and little-endian PE section reads of the
descriptor, jump table and vtable cells. Use `llvm-objdump -d
--start-address=<start VA> --stop-address=<end VA> ffxivgame.exe`
for the cited instruction ranges and check table targets against the PE.

## ScrollViewer scroll-event handler

The `ScrollViewer` constructor `0x00973190` pushes the address `0x009701C0`
at `0x00973429`, with the viewer as the owner, and calls `0x00974180` on the
embedded member at `+0xB30` (`0x0097342F..0x00973440`). STATIC. The handler is
therefore the callback of that member. This page does not identify the member
type.

`0x009701C0(this, ?, event)` compares the dword at `event+0x08` with the dword
at `this+0xC74`, the horizontal bar part recorded in the
[ScrollViewer parts](../resource/sqwt-tab-scroll-text-parts.md). It then
switches on the byte at `event+0x20`. Every path ends by writing 1 to the byte
at `event+0x19`, including the values that call nothing. STATIC.

| Event byte | Sender is the horizontal bar | Any other sender |
| ---: | --- | --- |
| 1 | no call | virtual `+0x140` |
| 2 | virtual `+0x134` | virtual `+0x13C` |
| 3 | virtual `+0x138` | virtual `+0x130` |
| 4 | no call | virtual `+0x144` |
| 5 | virtual `+0x124` | virtual `+0x12C` |
| 6 | virtual `+0x128` | virtual `+0x120` |
| 7 and 8 | virtual `+0x14C` with the float at `event+0x1C` | virtual `+0x148` with the float at `event+0x1C` |

The virtuals are slots of the ScrollViewer itself. The two bytes 7 and 8
are the only values that pass a payload. The
[ListBox arrow route](../resource/sqwt-listbox-constructed-parts.md#standard-emote-list-vertical-arrows)
produces types 5 and 6. The Thumb move below supplies type 8.

STATIC. The ScrollBar Executed handler `0x009899C0` produces bytes 1 to 7 from
the [ScrollBar commands](../resource/sqwt-scroll-extent.md#scrollbar-commands-and-events).
Bytes 1, 4 and 7 come from ScrollToTop, ScrollToBottom and the two
ScrollTo offset commands. The base viewer table `0x010733D4` selects these
actions for them.

| Event byte | Sender | Viewer function | Requested offset |
| ---: | --- | --- | --- |
| 1 | not the horizontal bar | `0x00970340` | vertical, 0 |
| 4 | not the horizontal bar | `0x00970EC0` | vertical, ScrollableHeight `+0x38C` |
| 7 | not the horizontal bar | `0x00970460` | vertical, the event float |
| 7 | the horizontal bar | `0x00970490` | horizontal, the event float |

Each request goes through the
[offset clamp](../resource/sqwt-scroll-extent.md#offset-clamp). The ListBox and
TextBox viewer tables hold the same four functions.

## Thumb drag event names

| Literal | Address | Initializer reference |
| --- | --- | --- |
| `IsDragging` | `0x010846C4` | `0x00F2AC80` |
| `DragStarted` | `0x010846D0` | `0x00F2AD10` |
| `DragDelta` | `0x010846DC` | `0x00F2AD40` |
| `DragCompleted` | `0x010846E8` | `0x00F2AD70` |
| `.?AV?$DragDeltaEventHandler@VScrollBar@Primitives@Controls@Sqwt@@` | `0x012E6290` | |
| `.?AUDragDeltaEventArgs@Primitives@Controls@Sqwt@@` | `0x012EA448` | |

STATIC. The initializers register `DragStarted`, `DragDelta` and
`DragCompleted` as descriptors `0x01363724`, `0x01363730` and
`0x0136373C`, ids `0x34..0x36`. The Thumb raises the events. The
ScrollBar is the instance retained by the selected delta handler.

## Thumb pointer into the vertical ListBox offset

STATIC. Thumb input table `0x01084764` selects left-down, MouseMove and
left-up at offsets `+0xC4`, `+0x7C` and `+0xC8`. For an unhandled down,
`0x009CA380` sets dragging when the property flags admit the write
at `0x009CA3F0..0x009CA414`. It calls input
`+0x3C -> 0x0091C640` at `0x009CA420`, stores the sampled position at
input `+0x28C/+0x290` and raises `DragStarted`. The setter publishes
the Thumb input interface as the [preferred pointer](sqwt-mouse-preview-producer.md#preferred-pointer-and-unresolved-boundary).
The move producer routes PreviewMouseMove at `0x0091A952`, then uses
the nonnull returned target for MouseMove at `0x0091A972`. MouseMove
descriptor `0x013594CC`, id `0x12`, reaches input `+0x7C` through
`0x0091D385`.

The Thumb move at `0x009CA1B0` checks the dragging bit at input
`+0x288`. It raises `DragDelta` at `0x009CA27C` with the Thumb as
source and original source, and stores the new sample after dispatch.
The two floats at event `+0x1C/+0x20` are the current coordinates minus
the previous stored sample. An admitted left-up at `0x009CA4C0` checks
the same bit, clears dragging and calls input `+0x40 -> 0x0091C650`
at `0x009CA560` to clear preference. The body raises `DragCompleted`
at `0x009CA5BA` and contains no further delta calculation.

STATIC. The ScrollBar's constructed-parts branch calls `0x0098A360`
at `0x0098A81B` with its retained Track. That helper installs the
bar's `0x00989700` callback for `DragDelta` on Track `+0x2C8`, its
Thumb (`0x0098A3DD..0x0098A436`). The callback passes both delta
floats to the current Track's virtual `+0x104` at `0x00989758`.
Track cell `0x0107A650` selects `0x0099BBB0`. This returns an
absolute value derived from the current Track inputs and the move
delta. A finite result different from bar `+0x35C` produces Scroll
descriptor `0x0135EE04` on the bar with type `8` at event `+0x20` and
the value at `+0x1C` (`0x00989775..0x009897D3`). A handled Scroll event skips
the bar's fallback Value write at `0x009897D5..0x009897EA`.

The vertical bar factory subscribes the owning viewer at
`0x009725B7..0x009725DB`. Type `8` from that bar selects vertical
case cell `0x00970318 -> 0x009702C7`. This passes the absolute float
to viewer `+0x148` and marks the event handled. The embedded
ListBox viewer cell `0x010720BC` selects `0x00970460`, which
uses its retained panel interface and calls `+0x6C`. Panel cell
`0x0107F660` selects `0x009B7D00`, the same offset setter reached
by the [wheel route](../resource/sqwt-listbox-constructed-parts.md#ordinary-wheel-admission-and-step).

INFERRED for the current [standard Emote List vertical part](../resource/sqwt-listbox-constructed-parts.md#selected-viewport-and-basis-bar)
when the visible Thumb receives down, the preferred interface and
owner chain stay current, and the corresponding move and up are delivered.
The [Track input transfer](../resource/sqwt-track-rectangle-requests.md#scrollbar-inheritance-into-track)
joins changed viewer values to the current Track through inherited property
writes. The precise dispatch interval between those writes and the next
move, the effective scale and the final pixels remain UNKNOWN.

## Primary press on the standard Emote List Track

MEASURED. The authenticated [standard form, its templates and selected
style](sqwt-tab-header-selection.md#standard-emotelist-headers) use the
[constructed ListBox viewport and basis bar](../resource/sqwt-listbox-constructed-parts.md#selected-viewport-and-basis-bar).
The first ListBox is `LIB_basis` at form line 16. The style selects
`SCB_basis` for its vertical bar at line 5730. The bar names its end
buttons, vertical thumb and vertical background at lines 5624, 5625,
5629 and 5631. The checked form, templates and selected style parts
declare no Track or page MouseBinding. The [constructor direction
rule](../resource/sqwt-track-rectangle-requests.md#direction-on-the-standard-emote-list-track)
joins this bar to a non-reversed vertical Track.

STATIC. The constructed bar retains its Track at `+0x380` and
attaches it as visual and logical child at `0x0098A7F9` and
`0x0098A80D`. Track similarly attaches its Thumb at `0x0099C657`
and `0x0099C65F`. Track input cell `0x0107A47C` and primary cell
`0x0107A584` select the [ordinary child-first point query and
self test](../resource/sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query)
`0x00939B10` and `0x0092B640`. The Thumb has the same self test
at `0x010848C4`. Their arranged boxes and effective clips govern
eligibility. When the Thumb and other children supply no hit and
the Track's own test admits, the Track is the hit candidate. The
[raw pointer route](sqwt-mouse-preview-producer.md#target-selection-and-route-result)
must return this candidate and retain its original source through
the subsequent down route.

STATIC. The part subscription `0x0098A81B -> 0x0098A360` installs
`0x00989820` on the Track at `0x0098A3A3..0x0098A419` for
`MouseLeftButtonDown` (descriptor `0x013594F0`, id `0x0E`,
initializer `0x00F22D00`). The generic down arm writes that
descriptor for changed-button mask 1 at `0x0091D521..0x0091D54A`.
Track input cell `0x0107A4E8 -> 0x0091C940` dispatches the named
down through its handler store. The callback requires a clear
handled byte and original source equal to the bar's current
Track (`0x00989861..0x00989879`).

The callback gets Track-local coordinates through `0x00919BB0` at
`0x00989888`, subtracting the visual translation chain. Track
virtual `+0x108`, cell `0x0107A654 -> 0x0099BCA0`, takes
`0 <= y < ActualHeight` in its finite vertical arm. It passes
`y - ThumbTop` to the [clamped inverse value request](../resource/sqwt-track-rectangle-requests.md#vertical-thumb-value-request)
and subtracts the retained Track Value from the returned value
(`0x0099BD1F..0x0099BD7F`). The delta sign chooses the command
(`0x009898E2..0x00989947`). The command target is the same
ScrollBar's input interface, and the parameter is the empty
string constructed at `0x009898AE`. The call at `0x00989947`
runs PreviewExecuted and any admitted Executed through
`0x00927FA0`, then the callback marks the pointer event handled at `0x00989950`.
Track release uses the generic store (`0x0107A4EC -> 0x0091C970`).
The part subscription supplies no page handler for release.

| Vertical delta | Command | Scroll event type | Viewer cell and panel cell |
| --- | --- | --- | --- |
| Negative | `ScrollBar.PageUpCommand`, `0x0135F4F0`, initializer `0x00F264C0` | 2 at `0x00989B4A` | `0x010720B0 -> 0x00970440`, `0x0107F658 -> 0x009B7B00` |
| Zero or positive | `ScrollBar.PageDownCommand`, `0x0135EE10`, initializer `0x00F26340` | 3 at `0x00989BAD` | `0x010720A4 -> 0x009703E0`, `0x0107F64C -> 0x009B7AA0` |

STATIC. Bar Executed cell `0x01077968 -> 0x009899C0` raises the
selected Scroll event (`0x00989B66` or `0x00989BC9`). The
current vertical bar's viewer callback `0x009701C0` sends
type 2 through `0x00970300 -> 0x0097027F` and type 3 through
`0x00970304 -> 0x00970291`. It marks Scroll handled, skipping
the bar's LargeChange fallback. The ListBox viewer forwards to
the attached panel at viewer `+0x3B8`. The selected panel
methods subtract or add the current viewport height at interface
`+0x20` to its offset at `+0x1C`. Both use
[the same clamped offset setter](../resource/sqwt-listbox-constructed-parts.md#vertical-reveal-offset)
`0x0107F660 -> 0x009B7D00`.

INFERRED with a normally admitted attached Track, positive travel,
current finite values and the stock direction retained. A press
above the Thumb that gives a negative delta pages up by one
viewport. A press below that gives a positive delta pages down
by one viewport. The sign is taken after the inverse request,
so equality after its clamp or rounding selects PageDown. The
visible interval, competing hits, event timing and final pixels
remain UNKNOWN for a live retail click.

To reproduce, authenticate the executable above and decode the
four pinned standard carriers with the linked install method.
Use Expat to inspect the named parts. Disassemble the exact button
descriptor, subscription, callback, target dispatch, viewer and
panel paths with LLVM objdump 21.0.0, and read the dispatch cells
through the file-backed PE sections.

## Drag-and-drop routed events

| Literal | Address |
| --- | --- |
| `DragEnter` | `0x0107C7B4` |
| `DragLeave` | `0x0107C7C0` |
| `DragOver` | `0x0107C7CC` |
| `DragDrop.DestCategory` | `0x01078538` and `0x0106F42C` |
| `.?AUDragEventArgs@Sqwt@@` | `0x012E7E9C` |
| `UICommands.Dropped` | `0x00FC9048` |

`DragEnter` has one data reference, at `0x00F28F90`. `UICommands.Dropped` has
one data reference, `0x00F1451E`, a push inside the static initializer
`0x00F141A0` that builds a command name string. STATIC. None of the 18 names
starting `processUICommand` in the `xivl-client-scripts` registry
(`lua/registry.json`) contains Drop or Drag, so the script callback for the
command and the client-to-server message a drop sends were not found.
The descriptors of `DragDrop.Id`, `DragDrop.SourceCategory` and
`DragDrop.DestCategory` are in the
[qualified property lookup](../resource/sqwt-qualified-property-lookup.md) and
the `SkinDroppable` condition is declared without a skin in the style
resources.

The move, release and argument object that raise these events are in the
[drag and drop pipeline](sqwt-drag-drop-pipeline.md).

## Open

- What issues the ScrollBar commands behind Scroll event bytes 1, 4 and 7. No
  direct code reference outside their initializers, their exit code and the
  handler `0x009899C0` was found.
- The consumers of `DragCompleted` and `UICommands.Dropped`.
- Whether `DragEnter` and `DragLeave` have any subscriber in the shipped
  forms. No code raises `DragOver`.
- No live retail session was observed.

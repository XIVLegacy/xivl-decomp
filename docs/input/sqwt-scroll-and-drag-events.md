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
The [Track input transfer](../resource/sqwt-track-rectangle-requests.md#conditional-extent-substitution)
remains UNKNOWN. In particular, the viewer's writes to the bar at
`0x009739BF`, `0x009739D6` and `0x009739F0` establish no transfer
from that bar to Track Maximum, ViewportSize or Value. Track's reflected
setter dispatch at `0x0099C210` is a locator for tracing that transfer.
The stock drag scale, refresh of Track Value between moves, final pixels
and timing remain UNKNOWN.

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

- The producers and actions of Scroll event bytes 1 through 4 and 7.
- The consumers of `DragCompleted` and `UICommands.Dropped`.
- Whether `DragEnter` and `DragLeave` have any subscriber in the shipped
  forms. No code raises `DragOver`.
- No live retail session was observed.

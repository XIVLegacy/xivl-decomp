# Sqwt pointer cursor selection

The client picks the mouse cursor from the element under the pointer. The
world, buttons, rows and icons use Arrow. The bare surface of a movable Window
uses Hand, a drag of it uses HandGrab, a resizable edge or corner uses a Size
arrow, and a text box uses IBeam. No traced code applies No, None or Wait. No
client ran, so what appears on screen is UNPROVED.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Ghidra 12.1.4 through the `ghidra` CLI and
Capstone 5.0.7 supplied the instructions. Scans of the raw bytes for `E8` call
targets and for the cursor cell addresses supplied the reference lists. Markup
rows come from 1155 decoded files under the installed `client/sqwt`.

Tiers are STATIC (read from instructions or data), MEASURED (read from decoded
markup), INFERRED (a stated join) and UNKNOWN. E is a complete element and
E+`0xB4` is its input interface.

| Subject | Home |
| --- | --- |
| Name to hardware image table, hotspots and hiding during camera drag | [Camera input chain](../actor/camera-input-chain.md#hardware-cursor-table) |
| Hit order, handled bytes, enter and leave production | [Sqwt pointer route](sqwt-pointer-route.md) |
| Window move, its conditions and the hit test of each class | [LogWidget window placement](../resource/log-widget-window-placement.md#conditional-primary-move-of-the-standard-log-window) |
| The scale that getter `+0xC8` returns | [Sqwt layout scale](../resource/sqwt-layout-scale.md) |

## Cursor objects and the apply call

STATIC. The Cursors constructor `0x009A2590` creates eleven objects and stores
them in these cells. The markup name parser at `0x00916AA0` pairs the same names
with the same cells.

| Cell | Name | Cell | Name |
| --- | --- | --- | --- |
| `0x01361294` | Arrow | `0x013612AC` | SizeNS |
| `0x01361298` | Hand | `0x013612B0` | SizeNWSE |
| `0x0136129C` | IBeam | `0x013612B4` | SizeWE |
| `0x013612A0` | No | `0x013612B8` | Wait |
| `0x013612A4` | None | `0x013612BC` | HandGrab |
| `0x013612A8` | SizeNESW | | |

`0x0090F560` applies a cursor object. It passes the object to `0x0090F300` on
the cursor controller `0x013569C4`, which holds the current one at `+0x2A4`,
then calls `0x0090EBC0`. The seven direct calls are in the Desktop
(`0x0091A02F`, `0x0091A98B`), Window MouseMove (`0x0092619C`), MouseEnter
(`0x0092A7C8`, `0x0092A7F6`), MouseLeave (`0x0092A857`) and the change of the
Cursor property (`0x0092DC51`).

The Cursor property is E+`0x1EC`. The common element constructor `0x0092F640`
initializes it to Arrow (`0x0092F7ED..0x0092F80A`). The property setter is
`0x0092F100`. Its eight direct calls belong to the Desktop (`0x0091A023`), the
Window (`0x00922155`, `0x00922927`, `0x0092618D`), the TextBox (`0x0095C8A3`,
`0x0095C8B4`), its forwarder (`0x00979F09`) and its text area (`0x0097BCD7`).
No Button, ListBox or row constructor is among them, so those elements keep
Arrow.

A change of the property is applied at once only when the element is the
preferred pointer target, or the hovered one when there is no preferred target
(`0x0092DC31..0x0092DC51`, test `0x0091C4F0`).

MEASURED. In the installed executable the cursor groups 130 to 137 each hold one
32 by 32 image at 8 bits, and none has a masked pixel with a nonblack colour. No
retail pointer image therefore inverts the screen. The names of the groups are in
the [hardware cursor table](../actor/camera-input-chain.md#hardware-cursor-table).

## World and Desktop

STATIC. The Desktop mouse feed `0x0091A6B0` applies Arrow when the first routed
target is null or is the Desktop
(`0x0091A952..0x0091A98B`, tests at `0x0091A959` and `0x0091A977`). That arm
reads no actor, target or nameplate state, so it has no separate cursor for an
enemy, an NPC or an object.

A second Arrow site is `0x0090F653` in `0x0090F5B0`, reached from the software
cursor object (`0x0090F754`, `0x0090F768`). It repeats the hit query and applies
Arrow when the Desktop is hit. Its live trigger is UNKNOWN.

For WM_MOUSEMOVE the window procedure sets the system arrow, `LoadCursorA` id
`0x7F00`, when its window is active and the point is outside the client size
(`0x00402203..0x0040225D`). Another active window skips both cursor calls
(`0x0040220B`).

## Window surface

STATIC. Window MouseMove `0x00925BD0` runs its cursor rule only when the Window
is the original source and the event is unhandled
(`0x00925C0C..0x00925C1B`). A child that wins the hit therefore keeps its own
cursor. The base choice is at `0x00925C35..0x00925C60`:

- Arrow when the Window is the Desktop, when DragMode E+`0x39C` is 1, or when a
  Desktop exists with `IsDragResize` (Desktop+`0x448` bit `0x20`) clear.
- Hand otherwise.

The base choice is then replaced in two cases:

- HandGrab, when this Window is the preferred pointer target and the move bit
  E+`0x444` bit `0x08` is set (`0x00925C6C..0x00925C88`, `0x00925F0E`).
- A Size arrow, when the [resize mask](#resize-mask) selects one.

While the Window is the preferred target without the move bit, the mask is the
one stored at the press, E+`0x440` (`0x00925C66`). The Size arrow then does not
change as the pointer leaves the edge. In all other cases the mask is computed
from the current point (`0x00926138`).

The press sets the move bit only when the mask is 0, DragMode is 0 and
`IsDragResize` is true (`0x009229EC..0x00922A1D`, `0x009228B0`). It sets no
cursor, so HandGrab starts at the first move after the press. The release
`0x00922A50`, for its own unhandled event, calls `0x009228F0`, which sets Hand
or Arrow by the base choice, releases the preferred target, and clears the move
bit and the mask.
PreviewMouseLeave `0x00922120` sets the Window's Cursor back to Arrow
(`0x00922155`).

STATIC. The words `NoDrag` and `NoResize` parse to 1 and any other word parses
to 0 (`0x00914CE0`, `0x00914C80`). The Window constructor `0x009246F0`
initializes DragMode E+`0x39C` and ResizeMode E+`0x3B4` to 0. A Window that
names neither is draggable, and it is resizable on each axis that the mask
allows. The Desktop constructor sets `IsDragResize` true
(`0x0091B072..0x0091B07E`).

The desktop script sets `IsDragResize` to the inverse of
[`ui_lock`](../script/desktop-user-config-reads.md#reads-at-desktop-init). A
locked UI therefore shows no Hand, starts no HandGrab drag and yields no new
resize mask.

MEASURED. `common/WINBasisWithTitle.tpl` sets its title TextBlock not hit
testable, and its content sits in a Grid and a ContentPresenter that request no
local hit. INFERRED: the title strip and any empty body then resolve to the
Window and show Hand. The Close button at line 11 is a Button and shows Arrow
when it wins the hit.

## Resize mask

STATIC. `0x00922530` returns the mask. Bit 1 is left, 2 top, 4 right and 8
bottom. The steps run in this order:

1. The mask is 0 when ResizeMode is 1, when a Desktop exists with
   `IsDragResize` clear, or when the point is outside the actual box
   (`0x0092255A..0x009225D3`).
2. Each side's band is its BorderThickness times getter `+0xC8`, truncated
   toward zero (`0x00937260`). Only when all four results are 0 is every band
   `8.0 * getter +0xC8` (`0x0092261F..0x00922676`). If one side is nonzero, a
   side of 0 has no band.
3. Edge tests are strict: `x < left`, `y < top`, `x > width - right` and
   `y > height - bottom` (`0x009226DF..0x00922746`).
4. The bands are multiplied by 4.0 (`0x00922749`, constant `0x00FC3328`). A
   point inside two adjacent enlarged bands gets the corner value 3, 9, 6 or 12
   whatever the edge tests gave (`0x00922790..0x00922833`).
5. Bits 1 and 4 are cleared when Width is the auto value `-20000000` or
   MinWidth equals MaxWidth. Bits 2 and 8 follow Height in the same way
   (`0x00922838..0x00922885`).

With no border and a scale of 1, the edge is 8 units wide and the corner is a
32 by 32 square. A corner of a Window that can only change width gives SizeWE.
MEASURED: no Window tag in the decoded files sets BorderThickness.

STATIC. MouseMove maps the mask through the byte table `0x009261D4` and the
jump table `0x009261C0` (`0x0092614E..0x00926186`):

| Mask | Cursor |
| --- | --- |
| 1, 4 | SizeWE |
| 2, 8 | SizeNS |
| 3, 12 | SizeNWSE |
| 6, 9 | SizeNESW |
| 0, 5, 7, 10, 11 | the base Hand or Arrow |

## Text boxes

STATIC. The TextBox constructor `0x0095C300` sets IBeam on the TextBox and Arrow
on its scroll viewer E+`0x378` (`0x0095C897..0x0095C8B4`). The text area built
inside every TextBoxBase also starts as IBeam (`0x0097BB70`, store at
`0x0097BCD7`), and `0x00979EF0` forwards a later Cursor change to that area at
E+`0x1010`. The LogControl constructor `0x00595A20` calls the TextBox
constructor at `0x00595AD7`, so its read-only text also has IBeam. None of these
sites tests read-only, editable, enabled or focus state.

## Enter, leave and disabled elements

STATIC. MouseEnter `0x0092A790` applies Arrow when the event is already handled,
which is the case for a [disabled element](sqwt-pointer-route.md#disabled-rule),
a disabled TextBox included (`0x0092A7BC..0x0092A7C8`). Otherwise it applies the
element's own Cursor when that is nonnull and the element passes the
`0x0091C4F0` test (`0x0092A7DE..0x0092A7F6`). It does not read the parent's
Cursor. Entering a button from a Hand or Size surface therefore applies Arrow.

MouseLeave `0x0092A810`, for its own unhandled event, applies the Cursor of the
logical parent E+`0x240` only when that parent passes the same test
(`0x0092A82D..0x0092A857`).

## Cursor in markup

MEASURED. The only Cursor property in the decoded files is `Cursor="Cycle"` on
the root Window of `widget/AchievementDetailWidget.form`. Cycle is not one of
the eleven names, so the parser calls its fallback `0x00919060`. STATIC: the
fallback reads the text as an integer key through `_strtol` (`0x00916860`,
`0x009168A5`) and gives null for a result of 0. INFERRED: Cycle gives null. The
Window's MouseMove rule still sets its cursor.

STATIC. The No, None and Wait cells are referenced only by the Cursors
constructor and destructor code and by the name parser.

## Open items

- What a player sees. The reading of Hand as movable, HandGrab as moving and the
  Size arrows as resizable is INFERRED from the names and branches.
- Width, Height, minimum and maximum of each Window after its scripts run.
- The running scale, which has the
  [unproved links](../resource/sqwt-layout-scale.md#conclusion-and-its-unproved-links)
  of its own page.
- The current hit flags of each custom control, scroll bar part and list row,
  which decide whether it or the Window takes the point.
- Whether a script can set a Cursor by another route.
- Draw order and on-screen size of the software cursor.

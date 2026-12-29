# Sqwt pointer route to a widget

This page traces how a delivered pointer event reaches a widget in a presented
SQWT form: window hit order, the modal and input gates, the wheel query, the
disabled rule, enter and leave production, and the Button and ListBox release
paths. It starts where the
[mouse preview producer](sqwt-mouse-preview-producer.md) stops. No client ran.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI decompilation, cross references and function lists
located the bodies. The load bearing points were read again with Capstone 5.0.7
over file backed PE sections. Class tables come from
`config/ffxivgame.vtable_slots.jsonl` (RVA plus base). Markup is from an
installed client under `client/sqwt/`, decoded with
`xivl-tools:tools/blowfish.py` (the key is the full file name with its suffix
and an 8 byte header is skipped). Markup sizes and hashes are those of the raw
installed carriers.

Tiers are STATIC (read from instructions or data), MEASURED (read from decoded
markup), INFERRED (a stated join) and UNKNOWN.

E is a complete element and I = E+`0xB4` is its input interface. In the event
arguments `+0x04` is the descriptor, `+0x08` the source, `+0x0C` the original
source, `+0x10` points to the handled byte at `+0x19`, and `+0x17` is the stop
byte. Descriptor byte `+4` is the routing strategy and byte `+5` the id, as in
[Executed event delivery](../resource/sqwt-command-parameter-consumer.md#executed-event-delivery).

## Findings owned elsewhere

| Subject | Home |
| --- | --- |
| Win32 mouse messages, capture, the `0x203` arm and the report record | [Sqex mouse numeric callback](sqex-mouse-numeric-callback.md) |
| Raw mouse report into DesktopWindow | [RaptureMouseDevice report provider](sqwt-rapture-mouse-device.md) |
| Per button event production, target order (preferred pointer, explicit target, hit query) and the drag gated preferred pointer | [Mouse preview producer](sqwt-mouse-preview-producer.md) |
| Child first hit walk, IsHitTestVisible, Button Click gates, ClickMode default, Command dispatch, press focus arm and focus writer | [CommandParameter consumer](../resource/sqwt-command-parameter-consumer.md) |
| ListBox release selection, SelectionChanged raise, toggle before Command | [ComboBox drop-down commands](../resource/sqwt-combobox-dropdown.md) |
| WidgetBase SelectionChanged arm, the index reset and the row style table | [Main menu command route](../script/main-menu-command-route.md#selection) |
| Skin slot read order and RenderSkin row lookup | [Tab, scroll and text parts](../resource/sqwt-tab-scroll-text-parts.md), [TimerIcon style](../resource/action-menu-timer-icon-style.md) |
| Modal group records and the Show routine | [Window style and template event order](../resource/sqwt-window-trigger-order.md) |
| SqwtDrawOrder sorted sibling insertion | [Keyframe target binding](../resource/sqwt-keyframe-target-binding.md) |
| ListBox Operate arm | [Window style and template event order](../resource/sqwt-window-trigger-order.md) |

## Dispatch tables

STATIC. Byte table `0x0091D818`, indexed by id minus 1, selects an arm of jump
table `0x0091D760`. Each arm calls one interface virtual. Names, ids and
routing come from the calls to descriptor constructor `0x0097F6C0`.

| Id | Event | Routing | Interface offset (slot) |
| --- | --- | ---: | --- |
| `07` / `17` | PreviewMouseDown / PreviewMouseUp | 2 | `+0xA4` (41) / `+0xA8` (42) |
| `08` / `18` | MouseDown / MouseUp | 0 | `+0xBC` (47) / `+0xC0` (48) |
| `0D` / `0F` | PreviewMouseLeftButtonDown / Up | 2 | `+0xAC` (43) / `+0xB0` (44) |
| `0E` / `10` | MouseLeftButtonDown / Up | 0 | `+0xC4` (49) / `+0xC8` (50) |
| `13` / `15` | PreviewMouseRightButtonDown / Up | 2 | `+0xB4` (45) / `+0xB8` (46) |
| `14` / `16` | MouseRightButtonDown / Up | 0 | `+0xCC` (51) / `+0xD0` (52) |
| `09` / `0A` | PreviewMouseEnter / MouseEnter | 2 / 0 | `+0xF0` (60) / `+0xF4` (61) |
| `0B` / `0C` | PreviewMouseLeave / MouseLeave | 2 / 0 | `+0xF8` (62) / `+0xFC` (63) |
| `11` | PreviewMouseMove | 2 | `+0x80` (32) |
| `20` / `22` | GotKeyboardFocus (descriptor `0x0135945C`) / LostKeyboardFocus | 0 | `+0xE8` (58) / `+0xEC` (59) |
| `4D` / `4E` | GotAnchor / LostAnchor | 0 | `+0xDC` (55) / `+0xE0` (56) |
| `2A` | Executed | 0 | `+0x104` (65) |

The generic PreviewMouseDown and PreviewMouseUp arms raise the left or right
preview on the same element right after its generic handler, so the pairs
interleave element by element along the tunnel.

Route walker `0x0091E1C0` calls only the target for routing 1. Otherwise it
collects the target and its `+0x60` parents, appends the desktop and reverses
the list (`0x00932760`). `0x0091D210` then walks root first for routing 2 and
target first for routing 0. Only stop byte `+0x17` ends the walk. The handled
byte does not.

## Hit order across windows

STATIC. DesktopWindow query `0x0091A4E0` walks an ordered container at
D+`0x490` from the end to the beginning (`0x004E4020` is the tree decrement).
The first nonnull child result wins. An exhausted walk returns the desktop
interface. A preferred pointer or an explicit target skips this query.

STATIC. The key is the window float at `+0x70` (`SqwtDrawOrder`). Insert
`0x00927890` goes right when the node key is not above the new key
(`0x009278B0..0x009278CB`), so among equal keys the latest registration is hit
first. The hit order is therefore draw order high to low, latest registration
first among equals. Registration helper `0x0091AF80` erases the old entry
first. The registration callers read were Window primary slots 10
(`0x00923DC0`), 16 (`0x00923100`, parent is the desktop) and 19
(`0x00921FF0`), the SqwtModalOrder arm `0x00923B15..0x00923B56` (which first
sets draw order from `+0x3D0`) and Popup `0x009A53D0`. Popup sets its draw
order to that of the element its primary `+0xB0` returns plus the double 0.1
at `0x00FBAD50`, then registers. That the element is the owner window is
INFERRED.

### Plain Window draw-order writes

STATIC. The ordinary Window constructor at `0x009246F0` reaches
the Visual constructor through its base call at `0x0092471D`.
The Visual initialization passes binary32 zero to holder `+0x70`
at `0x00940701..0x0094071B -> 0x0095DA00`. Descriptor
`0x01359988` names `SqwtDrawOrder` and has index `0x0B`
(`0x00F23390..0x00F2339F`). The Window initializes the separate
`SqwtModalOrder` float at `+0x3D0` through
`0x0092499F..0x009249BB`.

The draw-order holder initialization at `0x0095DA0D..0x0095DA20`
clears E+`0x74` mask `0x04`. Window activation tests that mask at
`0x00923DCD`. Its hit insertion at `0x00923DE7` requires the mask set.

STATIC. The direct float writer `0x00940500` supplies the Visual
holder, descriptor and callback `0x0093FE00` to `0x00941350`.
The plain numeric text arm `0x009400BA -> 0x0095E7B0` also reaches
that store at `0x0095E822`. The holder and source admission checks
are at `0x00941371..0x009413A3`. For an admitted finite write,
equality skips the store and notification at `0x009413B4`. A changed write
sets E+`0x74` mask `0x04` at `0x009413B6` and stores at `0x009413BA`.
The notification byte must be 1 to reach
the callback through `0x009413BC..0x009413CF`.

The index-`0x0B` callback calls `0x0093FD70` at `0x0093FF35`.
It requires a current visual parent at `+0xA4` and removes and
reinserts the child there. If the old and new sibling indices
agree, `0x0093FDAC` skips the Window slot call. Otherwise
`0x0093FDE8..0x0093FDF3` supplies stored VisualParent `+0x78`
to Window slot `+0x4C`, cell `0x0106A108 -> 0x00921FF0`.
When that parent matches the current Desktop, `0x00922002..0x00922010`
passes the Window input interface and its new float to `0x0091AF80`.
That helper removes its prior hit entry if present and inserts the
new entry with a copy of the float. A changed write that preserves
the sibling index can therefore leave the visual float and the
previous Desktop hit key at different values.

OBSERVED. The [standard inventory root](#standard-inventory-and-item-submenu)
omits a local draw order and inherits the non-Desktop common
initialization request for draw priority 0.1. The script request,
current direct Desktop attachment, admitted store, and eventual
hit registration are separate conditions. The realized sibling
indices and effective hit keys at a retail event remain UNKNOWN.

Reproduce with LLVM objdump 21.0.0 on the pinned executable and
read the descriptor name, dispatch cells and Window slot through
the file-backed PE sections.

### Raise

STATIC. `0x0093FD70` removes and adds a visual again in its parent and, when
its index changed, calls primary `+0x4C` (slot 19, registration for a Window).
Three kinds of path reach a raise:

- The IsActive arm of property callback `0x009238A0`
  (`0x00923A3D..0x00923A81`). When true it calls `0x00923790(1)` (modal group
  registration), `0x0093FD70`, sets the skin active bit and raises Activated.
  The IsKeyboardFocusWithin override `0x00926870` copies E+`0x15D` bit 5 into
  IsActive. It compares the current IsActive bit at `0x009268EA..0x009268EC`
  and notifies only after an admitted changed store at `0x0092690A..0x0092690C`.
- The show routine `0x00925AA0 -> 0x009237D0` raises the window through
  `0x0093FD70` (`0x00923811`) when focus is not already within it, then raises
  the window `0x00923020` selects if that is a different one.
- Attaching to the desktop (`0x00923100`) registers the window and raises its
  blocker, if any. `0x00923190` and `0x00923D10` (interface slot 57) can also
  raise a blocker.

The modal re-registration of a raise changes record order only among equal
SqwtModalOrder keys, and a raise of a Window raises its blocker above it. A
fourth site, `0x00923E30`, can call the show routine for another Window. These
and the focus effects are on [Window raise links](sqwt-window-raise-links.md).

STATIC. The admitted focus commit stores the new input at `0x0091E75C` before
routing LostKeyboardFocus and GotKeyboardFocus at `0x0091E7B4` and `0x0091E880`.
The Window focus refreshes sample the current focus chain through `0x0091C4B0`.
Their equal branches (`0x0093D3B6`, `0x0093D446`) skip the IsKeyboardFocusWithin
notification. [Window focus refreshes](sqwt-button-local-focus-flags.md#selection-at-click-and-focus-within)

INFERRED. If an admitted left press moves focus between two controls in the
same Window while IsKeyboardFocusWithin remains true, neither focus refresh
requests an IsActive raise. If the press moves focus into another Window and
its IsActive changes to true, the callback requests a modal refresh and a
visual raise. The Desktop hit record is replaced only if the visual sibling
index changes and the stored VisualParent is Desktop. This route requires an
eligible recipient, an admitted focus request and delivered focus events.
Other listeners and the realized focus recipient for a retail press remain
UNKNOWN.

That a left press on the exposed area of a lower Window raises it still rests on
separate joins, none established here. The route of the event to the Window and
the bounds of that reading are under
[GotKeyboardFocus route](#gotkeyboardfocus-route).

1. The hit element and its Focusable and IsTabStop values give the
   [press arm](#focus-on-press) a recipient. An enabled Focusable leaf that is
   not a tab stop, with no focusable descendant and no tab stop ancestor,
   requests nothing (`0x0092EAF8`), so the element under the pointer decides.
2. That recipient is attached below the Window, so the Window's focus-within
   sample turns true.
3. The focus request is admitted.
4. Nothing that runs between the commit store `0x0091E75C` and the Window's
   sample moves focus or its holder out of the Window or destroys an element of
   the GotKeyboardFocus route. The commit reads `0x01357020` again only as an event
   argument and does not compare it with the target. That span holds the
   handlers of these [commit events](../resource/sqwt-window-trigger-order.md#focus-transfer-and-refresh):
   - LostAnchor and GotAnchor inside `0x0091B890`.
   - LostKeyboardFocus along the old recipient's chain (`0x0091E7B4`). An old
     Window on that chain samples there, and a change to false can raise
     Deactivated, which Window templates turn into a script command.
   - LostFocus and GotFocus (`0x0091E7F4`, `0x0091E825`).
   - GotKeyboardFocus from the recipient up to the Window refresh call
     `0x00930DED`. TabItem slot 58 `0x009BAD20` can request a focus move
     there, and so can the shared Control slot 58 `0x00930D20`, which forwards
     focus when its own element is the recipient and a focus scope
     (`0x00930E10..0x00930E4E`).

   These handlers were not swept, nor were the command handlers behind markup
   triggers. The [J7 contents](sqwt-press-focus-script-query.md#j7-contents)
   list the reactions read for the header press.

The paint of the raised Window adds no join, since the
[renderer child order](../resource/sqwt-keyframe-target-binding.md#renderer-child-order)
follows the visual sibling order.

STATIC. `0x009237D0` tests E+`0x15D` mask `0x20` first. With the bit set it
makes no modal refresh, raise or focus request (`0x009237D3..0x009237DA`).
With the bit clear the raise at `0x00923811` has no further gate. Only the
modal refresh before it requires E+`0x20` bit 0. Show routine `0x00925AA0`
reaches the call at `0x00925B23` on every path, with no test of whether the
Window was already attached or visible.

STATIC, with one INFERRED link. The bit at a repeat Show of an attached Window
changes through the focus refreshes. A false Visibility write asks for a focus
fallback at the Window only when the Window itself holds keyboard focus
([hide arms](#standard-inventory-and-item-submenu)). For a focused descendant
no direct call of the Hide requests focus, so the bit stays set and the repeat
Show makes no raise. That no indirect listener moves focus is INFERRED. See
[focus within bit across a Hide](sqwt-window-raise-links.md#focus-within-bit-across-a-hide).
That a repeat Show raises its Window therefore needs a focus move out of the
Window between the Hide and the Show.

STATIC. The script's `_setKeyboardFocusedWidget` (registration `0x00751790`,
callback `0x006FDCF0 -> 0x0075BA30 -> 0x00535A00`) writes no draw order and makes
no direct raise call. `0x00535A00` looks its widget argument up in the map at `0x013369CC`,
takes entry 0 of the record (`0x00535690`) and, when that is nonnull, calls
slot `+0x38` of the interface at `+0xB4` of the object at its `+0x2C`
(`0x00535A65..0x00535A77`).

STATIC for a form whose first load has a `Window` root. The object at
`+0x2C` of the key 0 name scope is that Window (`0x0094B69A`), and slot `+0x38`
of its input table is `0x0091E3E0`, so the call enters the
[Window focus redirect](sqwt-button-local-focus-flags.md#window-focus-redirect)
with the Window as requester
([script keyboard focus route](sqwt-window-raise-links.md#script-keyboard-focus-route)).
A raise after a script keyboard change then still needs joins 2 to 4 above.

#### GotKeyboardFocus route

STATIC. The commit raises GotKeyboardFocus (`0x0091E880`) with all three route
flags set. [Route walker](#dispatch-tables) `0x0091E1C0` then takes the recipient and
every `+0x60` parent below the desktop, with no test of interface bit 1 or of
enabled state, and appends the desktop. The event bubbles, and `0x0091D210` ends
the walk only on stop byte `+0x17`.

STATIC, bounded as follows. No handler found sets that byte on its own.

- The input class tables of `config/ffxivgame.vtable_slots.jsonl` with focus
  request `0x0091E3E0` at slot 14 have these slot 58 (GotKeyboardFocus) targets:
  `0x0069CC50`, `0x0091CAF0`, `0x00930D20`, `0x0093D370`, `0x009640B0` and
  `0x009BAD20`.
- Descriptor `0x0135945C` has four cross references: the raise at `0x0091E86A`,
  the initializer at `0x00F231BE`, the exit cleanup at `0x00F361B0` and one
  subscription at `0x0069DAD0` in the NumberInputBox constructor `0x0069D140`,
  with handler `0x0069CE70`, which does not write the byte.
- A linear disassembly of `.text` finds a byte store of an immediate 1 to
  `+0x17` of a base other than the stack only at `0x0057162E` and `0x005716F6`,
  which carry a nested stop back through a handler list, at `0x0097EC53` and
  `0x0097EEC8`, which copy it back for a Button, and at `0x0091DC2E`.
- `0x0091DC2E` is in InputElement destructor `0x0091DBD0`, which stops the
  events in flight. Destroying an element during the dispatch can therefore end
  the walk.
- In `0x00910000..0x009CFFFF`, byte stores from a register to `+0x17` are
  constructors that store zero or copies of another record's byte, including
  the copy back of a command result (`0x00928096`, `0x00928170`).
- Not excluded: byte stores from a register outside that range, word and wider
  stores that cover `+0x17` anywhere, and writes through a computed address.
  Markup triggers subscribe through a computed descriptor, so the command
  handlers behind them can run during this event.

Window slot 58 `0x00930D20` reaches its
[focus within refresh](sqwt-button-local-focus-flags.md#selection-at-click-and-focus-within)
on every branch, so the handled byte does not keep it from sampling.

### Modal block

STATIC. Window query `0x00923090` compares itself with
`0x00923020(window)`. When they differ and its own hit walk finds something, it
sets a blocked out byte and `0x0091A4E0` returns null at once. The router then
returns before any route and does not update the hovered element, so it sends
no event and no leave.

The block fires for any Window that is not its own blocker and has content
under the point, above or below the blocker in draw order. It does not fire when
no Window walk finds anything. The query then returns the desktop, so a modal
window does not by itself block a point that hits no Window. What the desktop
or world does with that event is UNKNOWN. Popups register in the same
container, but their query is not `0x00923090`, so this test does not run for
them. Whether a popup escapes a modal block in practice is UNKNOWN.

Blocker choice `0x00922E10` scans modal group 0, then the registered group of
the window (`+0x438`), each from the end, for the first visible modal.
Both scans test IsModal (E+`0x3C8` bit 5) and the input interface virtual
`+0x5C` (`0x00922ED5..0x00922EF1`, `0x00922FD5..0x00922FF1`). The
Window cell `0x01069FF0` selects `0x00939AA0`, which requires visibility
byte 2 at E+`0x158` on the window and up its parent chain through the
desktop at `0x013597F8`. With no eligible record, the window itself is
selected.

### Wheel query

STATIC. The [mouse feed](sqwt-rapture-mouse-device.md#state-feed-and-mutation-order)
routes both wheel events through router `0x0091E980` on the receiver stored at
P+`0x04`. EBX is zero from `0x00547F0E` and is pushed as the explicit target of
PreviewMouseWheel at `0x00547F73..0x00547F89`. MouseWheel passes the first
call's result as its explicit target (`0x00547F8E..0x00547FA4`). The
[constructed receiver](sqwt-rapture-mouse-device.md) is the application
container interface with table `0x00F911BC`, whose slot `+0x58` (cell
`0x00F91214`) holds the DesktopWindow query thunk `0x0091AC40`, which calls
`0x0091A4E0` at `0x0091AC61`. With the preferred pointer at `0x01357024` zero,
both calls therefore run the [blocked query](#modal-block). Over a blocked
Window both return null at `0x0091EA18` before any route, so neither wheel
event is delivered. A preferred pointer skips the query.

### Modal registration and order

STATIC. The ordinary Window primary `+0x28` cell `0x0106A0E4` selects
`0x00923DC0`. It calls base activation `0x00937CD0` at `0x00923DC8`.
The base reaches `0x0092A060`, `0x0093CC20` and `0x00912190` with the
same E. This sets E+`0x20` bit 0 at `0x00912199`. On return,
`0x00923DEC..0x00923E16` tests that bit, removes the old registration
at group E+`0x438` via `0x00923690`, adds the current E+`0x3EC` group
via `0x009231F0` with byte 0, and copies the group to E+`0x438`.
The activation arm's add call is gated by the bit. Effective visibility
and IsModal are evaluated by the blocker scan.

STATIC. The Window constructor call at `0x0092471D` reaches base
constructors `0x00936190 -> 0x00938C80 -> 0x0092F640 -> 0x0093C750 ->
0x009405C0 -> 0x00912DB0`. The parsed construction path queues the
receiver at `0x00912E9F`. The loader completion calls the drain at
`0x0096AC59`, which invokes the retained receiver's virtual
`+0x28` at `0x00910DC9`. Delivery depends on the current queue and
receiver. [Parsed control activation](../resource/sqwt-keyframe-target-binding.md#observed-page-peer-binding-initialization)

STATIC. SqwtModalGroup (E+`0x3EC`, descriptor `0x01357328`) starts at
integer 0 (`0x00924A75..0x00924A8C`). SqwtModalOrder (E+`0x3D0`,
descriptor `0x01357298`) starts at binary32 zero
(`0x0092499F..0x009249BB`). The order's string setter
`0x00925972..0x00925993` calls `0x0098A8B0`, whose immediate-value arm
converts at `0x0098A8FB` and passes the float to `0x009B9320` at
`0x0098A927`. The typed writer `0x009244F0` also uses `0x009B9320`.
At `0x009B9373..0x009B93A4`, a finite equal value skips the store and
notification. The changed-property arm `0x00923B15..0x00923B56` requests
a modal refresh with byte 0 through `0x00923790`, requests that value
as SqwtDrawOrder through `0x00940500`, and refreshes Desktop hit
registration if E+`0x20` bit 0 is set. The modal refresh helper also
tests the same bit (`0x00923793`).

The group descriptor has index `0x12` at `0x00F20D3F`. Its change
dispatch uses byte `0x00923D02` and jump cell `0x00923CE8` to call
`0x00923790(0)` at `0x00923B0B`. With activation admitted, the helper
removes the old group record, inserts under the current group, and
copies that group to E+`0x438` (`0x00923799..0x009237BE`).

STATIC. Modal records use the float at E+`0x3D0`. For finite keys,
`0x009231F0` uses these insertion paths:

- Byte 1 calls `0x00927890` at `0x00923321`. An equal key goes right
  (`0x009278B0..0x009278CB`), placing the new record after existing equals.
- Other byte values pass the leftmost record as a hint to `0x00927910`
  (`0x0092333B..0x00923355`). In a nonempty group a key at or below the
  minimum goes before that record (`0x0092795E..0x0092797F`). A key above
  the minimum falls back to `0x00927890` at `0x00927AE5` and goes after
  any existing equals there.

In the reverse blocker scan, existing minimum-key equals precede the new
record when the leftmost hint is used. The sorted insertion path puts the
new equal record first in that scan. These positions are for the
records present at insertion. The record population at a particular live
pointer event is UNKNOWN.

### Consulted modals

STATIC. The [blocker scan](#modal-block) reads only modal group 0 and the
registered group of the queried Window. Call the visible modals registered in
group 0 the consulted modals when there is at least one, and otherwise the
visible modals registered in the Window's own group. The record order then
matters in one case only.

| Queried Window | Blocker | Query |
| --- | --- | --- |
| No consulted modal | The Window | Not blocked |
| Consulted modals, the Window not among them | One of them | Blocked |
| The Window is the only consulted modal | The Window | Not blocked |
| The Window is one of several consulted modals | The record order picks | Order dependent |

A modal registered in another group than 0 and the Window's own is never read,
and a parent or owner relation between the Windows is not read by the scan.

INFERRED. Each shown Window has had its queued
[activation](#modal-registration-and-order) delivered, so each is registered
and its registered group is its current SqwtModalGroup. Delivery of that
activation is the one unproved link. Activation registers the current group
under E+`0x20` bit 0 and a later group change registers again under the same
bit, so the rows above then follow from the current IsModal, visibility and
SqwtModalGroup values alone. Which Window the order dependent row selects at a
live event is UNKNOWN.

### Stock Main Menu and ActionMenu group

OBSERVED (private install). The
[Desktop static widget requests](../script/main-menu-command-route.md#desktop-branch)
place MainMenuWidget in slot 1. The [ActionMenu route](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/action-menu-shortcut-action-route.md#static-widget-7)
places ActionMenuWidget in slot 7. The decoded MainMenuWidget and
ActionMenuWidget chunks declare WidgetBaseClass as their base and define
no local `_onInit` or `getWindowName` override. The main menu route pins
the base, common, and MainMenuWidget carriers. The ActionMenuWidget
carrier is `client/script/n1635q/97q1vwx5wpn1635q.le.lpb`, 25126 bytes,
SHA-256 `bceeae7dc8ac024767ba65a7c1ecbf8682f7c4e89b5c4eb55310d4e00e58af31`.
Its decoded chunk is 25113 bytes, SHA-256
`826b09ef44102a51a34f53276ecafed348744688b8ce987831e82f7833fdcecc`.
The checks used the pinned LPB reader, unluac and Lua 5.1 ChunkReader from
`xivl-client-scripts`.

The inherited WidgetBaseClass `_onInit`, `main/f0` PCs 83..86, calls
`initCommon` before the subclass `init` at PCs 90..95. The common initializer
stores the loaded form's Window name in `widgetWork.common.widgetName`. The
default `getWindowName` strips the exact `Window_` prefix when it splits the
two-part names. The admitted MainMenuWidget and ActionMenuWidget names take
the non-Desktop branch. In `widget/widgetbaseclass_common` `main/f0` PCs
71..77, that branch calls `setModalGroup(1)` (call at LPB offset `0x1B3B`).
The helper at `main/f75` PCs 0..3 forwards the argument to
`setProperty("SqwtModalGroup", value)` (call at `0x4D69`).
MainMenuWidget `init`, `main/f0` PCs 311..313, calls `setModal(true)`
(call at `0x08AF`). The common helper `main/f74` PCs 0..3 forwards that
argument to `setProperty("IsModal", value)` (call at `0x4D0F`).

INFERRED. With completed initialization, accepted writes on the retained
stock roots, and ordinary Show registration, both registered groups are 1.
The [Show refresh](../resource/sqwt-window-trigger-order.md#itemselectwidget-modal-show-and-cancel)
copies the current group to the registered key. Under the
[blocker scan](#modal-block), a visible stock Main Menu in group 1 can block
a hit in the group-1 ActionMenu. This requires no eligible group-0 record
and selection of the Main Menu in the reverse group-1 scan. The actual
record population and effective visibility at a retail pointer event
remain open.

### Standard inventory and item submenu

MEASURED. The ordinary `Window_ItemListWidget` and `Window_ItemSubWidget` are
separate `Window` roots. Both omit local `SqwtDrawOrder`, `SqwtModalOrder`,
`SqwtModalGroup` and `IsModal`. The inventory root starts at Left/Top with
margin 64,36,0,0 and width constrained to 502. The submenu selects
`common/WINBasisLight.tpl`. These are the installed carrier identities.

| Client-relative carrier | Bytes | SHA-256 |
| --- | ---: | --- |
| `client/sqwt/widget/ItemListWidget.form` | 49304 | `65a8c82bc93664231778fe1b704b27254e03a759f4ec37fa23e6ae2f516a46be` |
| `client/sqwt/widget/ItemSubWidget.form` | 4331 | `39f34b32d9fdeb1aa1d83cc3cc6085446f33a07b806ae9e0d5419a4ab4c017f1` |
| `client/sqwt/common/WINBasisLight.tpl` | 6233 | `bc50dbd15b1dee7175845c97628909b0d81a9cbda056e831786c0537e3eca939` |

OBSERVED (installed Lua bytecode). The
[Main Menu selection](../script/main-menu-command-route.md#selection) supplies
literal `true` after the inventory name and parent. The
[widget command boundary](../script/require-reentry.md#shipped-route-for-the-achievements-menu-row)
leaves native delivery conditional. On the stock initialized inventory with
that extra operand, ItemListWidget `main/f0` PCs 227..230 forward it to
`setInitialData`, which requests `setModal` at
`main/f3` PCs 0..2. ItemListWidget `main/f1` PCs 61..65 request
`initChildWidget("ItemSubWidget", false, true)`. The common helper (f37
PCs 0..9) forwards the inventory widget as Lua parent to the desktop
connector's `openInitialChildWidget` (f524 PCs 3..10). DesktopWidget
`createWidget` (f2 PCs 16..28) passes that Lua parent and the initial
visibility false in the factory arguments. The successful connector f532 Show arm
shows only children whose visible flag is true (PCs 48..57), then requests
Show for the inventory itself (PCs 59..60).

Each inherits common `initCommon` before subclass initialization
(`widgetbaseclass` f0 PCs 83..95). The common initializer calls
`loadFormData` at f0 PC 39, then records the Window name at PCs 40..45.
`widgetbaseclass` f3 PCs 0..4 set the filename and call the
[yielding `_loadForm`](../resource/log-widget-window-placement.md#the-shipped-form-and-script).
The non-Desktop arm then requests modal group 1 and draw priority 0.1
(`widgetbaseclass_common` f0 PCs 71..80). The `setDrawPriority` helper
f147 PCs 0..3 passes `SqwtDrawOrder` through `setProperty`. That helper
at f66 PCs 0..7 passes nil scope and the retained Window name to
[`_setProperty`](../resource/sqwt-name-lookup-cache.md#route-to-the-lookup).
The separate modal float at E+`0x3D0` starts at zero
(`0x0092499F..0x009249BB`). The selected declarations and initialization
request no modal order change.

OBSERVED. `_onInit` calls `_setParentWidget` at `widgetbaseclass` f0
PCs 106..108 after the common and subclass initializers, when its
non-nil widget parent passes the alive check. STATIC. The native
`0x006E6AE8 -> 0x0075BA70 -> 0x005393B0` resolves the child and parent
form roots. On the admitted branch, `0x00539437 -> 0x009241F0` requests
`Owner` (descriptor `0x0135719C`, name `0x01069D28`) at E+`0x3A8`.
The resolved owner can also become the child FormElement's parent
at `0x00539462 -> 0x00539110`, store `0x00539127`. These are separate
holders from VisualParent at E+`0x78` and its parent pointer at E+`0xA4`.

ItemSubWidget f0 PCs 34..41 request Cancel focus, Hide and `setModal(true)`.
The parent's `openSubWidget` f60 PCs 0..4 reuse that child, PCs 20..21
position it, and PCs 394..402 enable Cancel, set the submenu modal and
request Show. The focus branch follows (PCs 403..545), and PC 547 sets
`work.submenu` true. In the fresh Cancel branch, the child requests
`LogicalFocus` on `Button_Cancel`. Its explicit keyboard focus write
requires the desktop's current keyboard-focused widget to be that child
(ItemSubWidget f3 PCs 4..14). The installed Lua identities and placement
formula are in
`xivl-client-scripts:docs/item-sub-menu-and-discard-flow.md` and
`xivl-client-scripts:docs/item-list-widget-contract.md`, "Sub-widget positioning".
The formula clamps the submenu's right edge to 544 at exactly 640x480.
With the inventory arranged at x=64 with width 502, and the submenu initially
placed at its right edge, this clamp moves the submenu's horizontal span into
the inventory. A shared eligible hit point also requires the arranged vertical
intersection, clipping and event predicates.

STATIC. The admitted no-argument common Show (f40 PCs 35..40) takes the
normal non-log `ShowInactive` route at `0x00926403`. For either root,
`0x00925AFD -> 0x0091A270` uses the same native desktop. The helper skips
the add when the stored VisualParent already equals Desktop at
`0x0091A27E..0x0091A281`. A new VisualParent write goes through
`0x00940B30`, `0x0093FF1F` and `0x0093FAF0`. Window slot
`+0x40` at `0x0106A0FC` selects `0x00923100`. With the desktop as the
new parent it registers the Window's input interface and current draw float at
`0x0092315C..0x00923164`. A missing logical parent attaches independently at
`0x0091A29F`. The Lua parent association leaves both native Window roots
eligible for these direct desktop joins.

STATIC. From its entry, Show routine `0x00925AA0` reaches the attach call at
`0x00925AFD` through one branch, a null test of the desktop pointer
`0x01356E10` (`0x00925AE6..0x00925AEF`). That test and the Window slot select
nothing by loaded form. The attach above therefore applies to any root of the
`Window` class that takes this route with a desktop present, and registers the
draw float the root holds at that time. The visual insertion follows the
[sibling order](../resource/sqwt-keyframe-target-binding.md#sibling-order-changes).

INFERRED. On the ordinary successful load with the fresh draw-order
holder, activation can register the modal record before the Lua
priority write. Its hit insertion is skipped while the draw-order mask
stays clear. With the root still detached, the admitted 0.1 write has
no visual index to change. A subsequent new Desktop attachment copies
the retained priority before the visibility request. This requires the
same loaded root, admitted native writes, and no intervening attachment
or order change. Those conditions in a live session remain UNKNOWN.

After requesting visible at `0x00925B17`, Show calls `0x009237D0`.
With focus outside and activation bit 0 set, it refreshes the modal
record with byte 1 before raising the visual at `0x00923811`. The modal
reverse scan then prefers the submenu among the pair's visible equal keys
while that registration stays latest and group 0 supplies no blocker.
The visual reinsert sorts among equal current draw floats. Only a changed
visual index calls Window slot `+0x4C` at `0x0093FDF3` and refreshes the
desktop hit entry (`0x00921FF0 -> 0x0091AF80`). An unchanged index leaves
that entry as it was. If the submenu's Show changes its index past the
inventory at 0.1, this refresh puts it ahead of the inventory's registration
at the same or lower key until a later refresh. The changed sibling index
also moves the
[renderer entry](../resource/sqwt-keyframe-target-binding.md#renderer-child-order).
A visual index and a desktop hit insertion each follow their own update.

MEASURED and OBSERVED. Submenu form line 27 declares `Button_Cancel` with
`UILuaCommands.WidgetClose` and no local `CommandTarget` or
`CommandParameter`. ItemSubWidget f1 PCs 42..44 and f2 PCs 0..8 read its
command and register that named control with it. With the
[ordinary Button target fallback](../resource/sqwt-command-parameter-consumer.md#actionmenu-arrow-target-fallback),
delivery requires the selected recipient to route to that registration.
The inherited command dispatcher (f13 PCs 31..38) calls ItemSubWidget f7,
which reads the Lua parent and tailcalls `closeSubWidget` (PCs 0..3).
The parent invokes child `hide()`, clears `work.submenu` and requests
its own display update outside materia mode (ItemListWidget f61 PCs
0..15). Its focus update requests logical focus on the named list. The
helper explicitly requests keyboard focus only when the inventory is the
desktop's focused widget (f15 PCs 32..35, f16 PCs 127..129, f18 PCs 4..14).

The child `hide()` requests `Anime="Hide"` on the ordinary path (common
f43 PCs 11..24). The selected light template's Hiding trigger at lines
37..47 stops Opening and Closing, begins a 200 ms Hiding storyboard and
declares `ApplicationCommands.InvisibleWindow` on completion. Under the
[admitted Hiding latch](../resource/sqwt-anime-property.md#cancel-byte),
the immediate Hidden request is skipped. Clearing the Lua submenu flag
precedes any later storyboard completion.

STATIC. An admitted `ApplicationCommands.InvisibleWindow` completion
marks the event handled at `0x00926763`, clears the optional latch at
`0x00926771` and requests Hidden at `0x00926788`. On a changed notifying
write, the Visibility arm requests false IsVisible and VisualVisibility
at `0x0093B7F8` and `0x0093B804`. For the false preview event sourced at
the Window itself, `0x009261F1` and `0x00926238` bypass the recursive Show
and blocker raise. The base callback can request focus fallback at
`0x00929EF8` only if the event source is the Window, the new value is false
and the Window input interface is the current keyboard focus. Window
interface cell `0x01069FA4` selects `0x0091C4A0`, which tests equality
with `0x01357020`. Slot `0x0106A154 -> 0x00930E60` repeats the focus
test before entering `0x0092E880`. That path can request focus on another
Window. [Focus fallback](sqwt-press-focus-script-query.md#focus-commit)

INFERRED. The checked completion and false visibility arms change
visibility without detaching the Window or directly refreshing its
Desktop hit entry. The modal scan tests effective visibility even while
a registration exists. On reuse of the same child, the ordinary Show
skips a new visual attachment at `0x0091A27E..0x0091A281` if its stored
VisualParent is still Desktop. Any later refresh follows the separate
Show and focus rules above. Nested listeners, descendant focus handling,
and the attachment, focus recipient, latch delivery and renderer
submission in a retail session remain UNKNOWN. No original client ran.

STATIC. A scan of the executable sections for `rel32` targets, and of every
section for the address, gives these direct sites and no stored pointer:

| Removal | Sites |
| --- | --- |
| Hit entry erase `0x0091AE20` | `0x004D673B`, `0x004D6747`, `0x004DB728`, `0x0092311D`, `0x00923137`, `0x00925085`, `0x009A4E03` |
| Visual child removal `0x00940800` | `0x00937C70`, `0x0093CCCF`, `0x009409D5`, `0x00940A5B`, `0x00940B53`, `0x00995611`, `0x0099D0D3`, `0x009A4EFC`, `0x009C97C6` |

`0x0093CC70`, which can remove the visual child, has six direct call sites: the Close
routine at `0x00921B98`, the DestroyWindow branch at `0x0092671F`, `0x0053811B`,
`0x0053A6B2`, `0x0096E0BA` and `0x0099B13D`. Neither the Hide nor the
InvisibleWindow branch calls it directly. Following only direct calls and tail jumps from
`0x00921F30`, `0x00921DD0`, `0x0093C2A0`, `0x0092ABC0`, `0x0091DEC0`,
`0x0092D1F0`, `0x0093B700`, `0x009261E0`, `0x00929EC0`, `0x009238A0`,
`0x00930E60` and `0x00922030` visits 639 bodies and none of `0x0091AE20`,
`0x00940800`, `0x00940930`, `0x00940A10`, `0x00940B30`, `0x0093CC70` or
`0x00924DC0`. Those bodies hold 402 indirect call and jump sites in 136 bodies,
and their targets are not resolved. That Hide detaches nothing therefore stays
INFERRED.

The Lua PCs are zero-based direct child prototype indices, checked with
the LPB reader, unluac and Lua 5.1 ChunkReader from `xivl-client-scripts`.
For the new native join, disassemble `0x0091A270`, `0x00940B30`,
`0x0093FF1F`, `0x0093FB7D`, `0x0092315C`, `0x009237D0`,
`0x0093FD70`, `0x00921FF0` and `0x0092675C` with Ghidra CLI.
For the false visibility join, read `0x0093BD3C`, `0x01069FA4` and
`0x0106A154` and disassemble `0x0093B7E0`, `0x0093B9F2`, `0x009261E0`,
`0x00929EC0`, `0x0091C4A0` and `0x00930E60`.

### Window input gate

STATIC. `SqwtIsEnableInput` is E+`0x3E0` bit 5, constructed true at
`0x009249F5`, setter arm `0x009259CC`. The
[client structs contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/sqwt-window-input-property.md)
owns the property. When false, these Window handlers mark the event handled:

| Handler | Slot | Function |
| --- | ---: | --- |
| PreviewMouseDown | 41 | `0x00922170` |
| PreviewMouseUp (sets `+0x19`) | 42 | `0x009221A0` |
| PreviewMouseMove | 32 | `0x009220B0` |
| PreviewMouseEnter | 60 | `0x009220E0` |
| PreviewMouseLeave | 62 | `0x00922120` |
| PreviewKeyDown | 37 | `0x009221F0` |
| PreviewKeyUp | 35 | `0x009221C0` |
| Text input preview (name INFERRED) | 28 | `0x00922220` |
| Pad preview (name INFERRED) | 30 | `0x00922250` |

These events tunnel, so descendants see them handled. The window still takes the
hit. Nothing here passes the point to a lower window. Wheel slots are not among
these overrides. The handlers do not test visibility, so the gate also applies to
[keys while a hidden window holds focus](sqwt-window-raise-links.md#keys-while-a-hidden-window-holds-focus).

Window MouseLeftButtonDown `0x00922950` acts only on an unhandled event whose
original source is the window (drag or resize start, a conditional preferred
pointer, then handled). `0x00922A50` ends it. Element self test `0x0092B640`
has no read of IsEnabled (E+`0x134`), so that body does not drop a disabled
element. Its helpers, including `0x00931D20`, `0x00926D40` and the rectangle
shaping at `0x0067AE10`, were not traced. Hit shaping by skin HitMargin is
UNKNOWN.

## Disabled rule

STATIC. Interface slot 3 is `0x00939E30`. Effective enabled is the InputElement
bit read by `0x0091C3F0` and E+`0x134` bit 0 on the element and each parent, up
to global `0x013597F8`. Router `0x0091E980` calls it on the target
(`0x0091EBBB..0x0091EBE2`). When false it sets A+`0x19`, A+`0x14` and
A+`0x15` to 1 before routing. A press or release on a disabled element, or a
descendant of one, travels the whole route already handled. Button press,
Button release, ListBox release and the focus arm test handled and do nothing,
so there is no click, selection or focus change.

Handled does not stop delivery. Handlers without a handled test still run:
IsMouseOver, ButtonBase MouseLeave (which clears IsPressed), the MouseEnter
skin recompute, Selector GotKeyboardFocus, the Selector MouseLeave index write
and the Selector Operate arm. The last is a command route and not this mouse
router.

## Enter and leave

STATIC, router `0x0091E980`. Global `0x01357028` holds the element under the
pointer. Old and new are compared on each router call that gets a target, and C
is their nearest common ancestor (`0x0091C5C0`).

1. Before the main event, if old differs from new and old and C exist, the
   router lists old and its parents up to but excluding C. It keeps those whose
   interface slot 19 is true (`0x00939E80`, local IsHitTestVisible, E+`0x15A`
   bit 5). The handled bytes for these come from the enabled test on the old
   target (`0x0091EA95..0x0091EB13`).
2. The main event follows, with handled reset from the enabled test on the new
   target.
3. After it, unless the stop byte is set, the same kind of list from new up to C
   is sent, with handled reset from the new target
   (`0x0091EC17..0x0091ED56`).
4. Each list is built leaf first and reversed (`0x00932760`) for the preview
   pass. Preview events run outermost first and the ordinary events leaf first,
   for both leave and enter.
5. `0x0091E360` sends each listed element its own event with source fields from
   that element, then routes it normally. Parents also see bubbled MouseEnter
   and MouseLeave. Handlers that test for their own original source react to
   their own events.
6. With no old element, C is null and neither list is sent.

IsMouseOver: PreviewMouseEnter `0x0093A410` sets E+`0x15F` bit 5 when the
original source is the element, and PreviewMouseLeave `0x0093A480` clears it.
Neither tests handled. Every listed, locally hit test visible element on the
entered chain becomes IsMouseOver, disabled elements included. The stores are
also recorded in
[render transform](../resource/sqwt-render-transform.md). Removing a hovered
subtree resets the hovered global to the desktop
(`0x0091DAE3..0x0091DB12`). The removed elements get no leave from that arm.

MouseEnter `0x0092A790` (own source) requests a skin recompute before its
handled test. MouseLeave `0x0092A810` (own source) requests recompute 0 when
unhandled. Whether or not handled, it requests 0 again when the current status
is 4 (`0x0092A875..0x0092A8A1`). Both bodies apply a cursor through
`0x0090F560`. MouseEnter uses the element's Cursor E+`0x1EC`, or Arrow when
handled. MouseLeave uses the logical parent's. Window PreviewMouseLeave
`0x00922120` resets the Window's Cursor to Arrow. The conditions are in
[cursor selection](sqwt-pointer-cursor-selection.md#enter-leave-and-disabled-elements).
No keyboard focus request was seen in the FrameworkElement, Button or Selector
enter and leave bodies.

Selector MouseEnter `0x0096FBB0` writes MouseEnteredIndex only when unhandled.
MouseLeave `0x0096FC40` writes it with no handled test. The value is the row
index of the event source, or -1 outside a row. GotAnchor `0x0096FAA0`
(unhandled only) writes AnchoredIndex. Mouse driven anchor behaviour is
UNKNOWN.

## SqwtSkinStatus

STATIC, `0x00930C20..0x00930CB1`. The value is recomputed from state. The
argument matters only when it is 5. The step is skipped when the object at
E+`0x1FC` exists with `+0xD0` bit 5 clear. That this is
SqwtIsAutoSetSkin false is INFERRED. The first matching row wins.

| Order | Condition | Value |
| --- | --- | ---: |
| 1 | local IsEnabled, E+`0x134` bit 0, clear | 2 |
| 2 | request is 5 | 5 |
| 3a | E+`0x2A0` bit 0 set, bits 1 and 4 set, IsMouseOver | 5 |
| 3b | E+`0x2A0` bit 0 set otherwise | 1 |
| 4 | bit 3 set and IsKeyboardFocusWithin (E+`0x15D` bit 5) | 3 |
| 5 | IsAnchorWithin (E+`0x160` bit 5) | 6 |
| 6 | IsMouseOver (E+`0x15F` bit 5) | 4 |
| 7 | otherwise | 0 |

Row 1 reads only the local IsEnabled. This function does not give value 2 to a
child of a disabled ancestor.

E+`0x2A0` bit 0 is written by `0x00929980`. Its direct callers are the Button
IsPressed change (`0x0097EB70 -> 0x0097ECA0`), selector container selection
(`0x00961480`), `0x00964940` (call site not traced), two Window IsActive sites,
and Thumb left down and up (`0x009CA380`, `0x009CA4C0`). `0x00929980` requests
the current value again, so a current 5 persists until the next request, and
`0x0097ECA0` then requests 0 or 1. The only direct caller of the bit 1 setter
`0x0092A1A0` is the TabItem constructor (`0x009BB279`). `0x0092A5F0` sets bit 3
from skin slot 3 (SkinFocused) and bit 4 from slot 5 (SkinReserved), each when
the entry pointer and its first dword are nonzero.

INFERRED: status value N shows skin slot N, in the order 0 SkinNormal, 1
SkinActive, 2 SkinDisabled, 3 SkinFocused, 4 SkinHover, 5 SkinReserved and 6
SkinAnchored. The slot order and the `7 * group + condition` row lookup are
STATIC on their own pages. The published delivery from the status property to
that condition covers a retained literal on an admitted Label peer. An
automatic value on a Button peer was not traced. Whether `Skin="NULL"` on
SkinFocused sets bit 3 is UNKNOWN.

## Button and ToggleButton

STATIC. Press arming is on PreviewMouseLeftButtonDown (slot 43,
`0x0097EFF0`) and release on PreviewMouseLeftButtonUp (slot 44,
`0x0097F080`). Each requires an unhandled event and the local hit test bit.
Release snapshots and clears IsPressed, then clicks when ClickMode is 2 and the
snapshot was set. It makes no separate pointer over test.

STATIC. ButtonBase MouseLeave (slot 63, `0x0097F130..0x0097F18F`) clears
IsPressed (E+`0x3AE` bit 5) with no original source test and no handled test,
then runs `0x0092A810`. The ButtonBase enter slots 60 and 61 are the shared
handlers, which do not set it. So when a leave is delivered, dragging off a
pressed Button and back and then releasing raises no Click, and releasing on a
Button that was not armed raises no Click there. A modal blocked query sends no
leave. That leaving a hit visible descendant while staying inside a pressed
Button also clears IsPressed is INFERRED from the per element bubbling leave.
Moving from the Button into a descendant sends the Button no leave.

No preferred pointer acquisition was seen on an ordinary press. The published
ButtonBase route to that setter is the drag path, armed only when both
DragDrop.Id and DragDrop.SourceCategory are nonzero. The drag path does set the
preferred pointer. For a Button without those values, other elements keep
receiving enter and move while the mouse button is held. DragDrop defaults are
UNKNOWN, so that a given Button lacks them rests on its markup (INFERRED).
Thumb and draggable controls are not covered. Win32 capture is a separate
layer.

In slot 13 (`0x0097ECE0`) the primary slot 71 call at `0x0097ED20` precedes the
Command check at `0x0097ED22`. ToggleButton and CheckBox slot 75
(`0x0095D470`) invert IsChecked (E+`0x3B4` bit 5). RadioButton slot 75
(`0x00974640`) calls it only when unchecked. The checked change handler
`0x0095D2F0` calls slot 73 (SqwtImagePartsIndex 1, raise Checked
`0x0135A6F4`) or slot 74 (index 0, Unchecked `0x0135A6E8`). CheckBox slots 73
and 74 thunk to the same. Radio slot 73 (`0x00974AE0`) first unchecks the other
buttons of its group (`0x00974A00`). The checked look is the image parts index
and not SqwtSkinStatus.

Button Executed `0x0097EDB0` handles an unhandled ApplicationCommands.Operate:
it marks it handled (`0x0097EE41`), requests skin value 5 and raises Click.

## ListBox rows

### Selection on release

STATIC. ListBox, Selector and ListBoxItem use the FrameworkElement down handler
(slot 43, `0x0092EB90`). ListBoxItem overrides none of slots 43 to 52. Nothing
selects on press. ListBox slot 44 (`0x0096ED00..0x0096ED3B`) looks up the row
that contains the event source (`0x00960DE0`) when the release is unhandled,
and calls `0x0096EC00(index, 0, 1)` for a nonnegative index. It tests no
pressed state and no matching press row. A press elsewhere followed by a
release over a row selects that row. The row Button is then not armed, so it
raises no Click.

`0x0096EC00` writes SelectedIndex, where an equal value is skipped by the
setter, then raises Selection (`0x0135B518`, id `3B`) for any index other than
-1. SelectionChanged (`0x0135B5CC`, id `3C`) comes only from the SelectedIndex
change callback. So SelectionChanged fires on an index change and Selection on
every such release. PreviewMouseLeftButtonUp tunnels, so the ListBox raises
both before the row Button inside it sees the release. `0x0096ED00` does not
set handled.

For items source lists `0x00960DE0` returns the index of the matching item, or
of the generated container (vector at accessor `+0x3D0`) that is the source or
contains it (`0x00929800` recursive walk, index math `0x00965790`). That a
SystemMenu row Button and its content are found by this walk is INFERRED.
Whether a row Button covers the whole row hit area is UNKNOWN. A release on a
part of the row container outside a disabled Button would not be pre handled by
that Button.

### Hover and anchor events of a ListBox

STATIC. The Selector constructor `0x0096F7B0` registers the property callback
`0x0096F440` through `0x009BD240` for SelectedIndex (descriptor `0x0135B680`),
MouseEnteredIndex (`0x0135B5D8`) and AnchoredIndex (`0x0135B620`). The name
initializers `0x00F24740` and `0x00F24770` store the kind word 2 at
`0x0135B5EC` and 3 at `0x0135B634`. The event descriptors are built by
`0x00F24890` (Selection, id `0x3B`, `0x0135B518`), `0x00F248C0`
(MouseEnteredItem, id `0x3D`, `0x0135B50C`) and `0x00F248F0` (AnchoredItem,
id `0x3E`, `0x0135B500`), each through `0x0097F6C0`.

STATIC. `0x0096F440` switches on the kind word at descriptor `+0x14`. Kind 2
raises `0x0135B50C` from the ListBox through `0x0091F1E0` at the ListBox
interface (`0x0096F4F6..0x0096F541`). Kind 3 raises `0x0135B500`
(`0x0096F543..0x0096F592`). A changed MouseEnteredIndex therefore raises
MouseEnteredItem, and a changed AnchoredIndex raises AnchoredItem. The Selector
MouseEnter `0x0096FBB0` and MouseLeave `0x0096FC40` (cells `0x010721E0` and
`0x010721E8` of the ListBox input table) write MouseEnteredIndex through
`0x00953BA0` only when the stored value at interface `+0x3DC` differs and the state
byte at interface `+0x3E0` has a bit of mask 3 set. The Button input table cell `0x01073C78` holds `0x0092A790`. The cell identities `0x010721E0`, `0x010721E8` and `0x01073C78` are read from table dword values only.
Its body compares the handled byte (`0x0092A7BC`) and never writes it.

MEASURED. `widget/ItemUseWidget.tpl` (4215 bytes, SHA-256
`a39516ada145873b894c306113f8bbf982e45ed3f36485f63b7cacde8ffa38e9`), lines
18 to 33, selects as the ListBox template one whose EventTriggers run
`UILuaCommands.MouseEnteredItem`, `UILuaCommands.AnchoredItem` and
`UILuaCommands.Selection`. Each passes two integers, the property
MouseEnteredIndex, AnchoredIndex or SelectedIndex and `IntData.Value0`.

The release path above writes only SelectedIndex and raises Selection. It does
not write MouseEnteredIndex or AnchoredIndex. A script that keeps its own focus
row from the two hover and anchor commands, as the ItemUseWidget Selection
handler does (xivl-client-scripts:docs/item-use-widget-contract.md, "Pointer
controls and recast"), therefore acts on the row of the last such command. A
release on a row that no MouseEnter or anchor write preceded acts on the saved
row. If the joins below hold, the enter order of the earlier section makes a MouseEnter of the new row
precede its release whenever the pointer moved onto the row.

INFERRED joins left open for a client that raises MouseEnteredItem from a
pointer move. First, the MouseEnter that reaches `0x0096FBB0` arrives with the
handled byte clear. Only the Button cell was read, so the other classes of the
bubble chain (the generated row container, the row Grid and Border, the content
presenter) are unscanned. Second, the containment walk `0x00929800` reaches the
row Button from the generated container, the join already stated above for the
release. Third, the leave pass runs before the enter pass and writes the row of each
leaving source through `0x0096FC40` without a handled test, so the stored value
after a move onto a row is the enter write only when that write is not skipped
as handled.

STATIC. The Selector MouseEnter `0x0096FBB0` tests the handled byte (the byte
the event's `+0x10` field points to) before it writes, and the MouseLeave
`0x0096FC40` has no such test. Both store the value `0x00960DE0` returns for the
event's source field (`+8`). That function returns -1 for a null source and for a
source it finds in none of the generated rows, and the position of the row
otherwise, reaching a source below a row through the containment walk
`0x00929800`.

INFERRED joins left open by the same handlers. Fourth, the ListBox is itself in
the enter list of a move that enters it from outside, after its row children
(leaf first), and that event carries the ListBox as its source. If `0x00960DE0`
returns -1 for that source and the handled byte is clear, the move ends with the
stored value at -1 and a later release acts on the saved row. Fifth, the same
holds for the ListBox in the leave list when the pointer leaves it. Neither is
read here: the ListBox's local hit test visibility, its entry in the lists and the
state byte at `+0x3E0` at that time are not recorded on this page.

### Focus on press

STATIC. The left press focus arm runs `0x0092EA10` only when the event is
unhandled and the element is the original source. Window input cell
`0x0106A040` (slot 43) holds that generic arm `0x0092EB90`. The live desktop
class RaptureElementContainer holds it too (cell `0x00F91268`).

STATIC. For the desktop at `0x01356E10` the arm requests focus on the desktop
itself through slot `+0x38` (`0x0092EA13..0x0092EA2D`, cell `0x00F911F4` to
`0x0091E3E0`). On the paths read this request is not redirected. The desktop is
its own route key (`0x0091C370`) and its selector slot `+0x68` (cell
`0x00F91224` to `0x0091A140`) returns the desktop for mode `0x0F`.

STATIC. `0x0092EA3E` casts the element from FrameworkElement (type descriptor
`0x01269E8C`) to Window (`0x01269E20`). When the cast succeeds, the arm asks
input slot `+0x68` for mode `0x0F` (`0x0092EA4A..0x0092EA5F`). A nonnull result
other than the desktop interface makes it request focus on the Window's own
interface through slot `+0x38` (`0x0092EA85..0x0092EA8E`). The selected result
only gates that request. This arm runs when the Window itself is the original
source.

On the ordinary non desktop arm of any other element
(`0x0092EA90..0x0092EB82`):

- A leaf that is enabled, Focusable and passes primary `+0xE4` (IsTabStop)
  takes focus.
- A leaf that is enabled and Focusable but not a tab stop tries its first
  focusable descendant (mode 9, `0x0092E020`), then the ancestor search
  `0x0092B150`. With neither, it returns with no owner fallback
  (`0x0092EAF8`).
- A leaf that is not enabled or not Focusable runs the ancestor search. With no
  ancestor, an owner fallback (primary `+0xB0`, mode `0x0F`) is tried.
- The ancestor search needs enabled, Focusable, visible and tab stop.

[Button focus and untargeted Command start](sqwt-button-focus-recipient.md)
owns the fallback conditions, the focus request gates and the Button case.

MEASURED: the main menu form declares IsTabStop False on both lists and the row
DataTemplates carry an IsTabStop False Setter. That the row focus target is
`Button_Command` is INFERRED. A Button is
[constructed Focusable and a tab stop](sqwt-button-focus-recipient.md#plain-button-gates).
The effect of the row Setter, the values of the other row parts and the actual
recipient of a press are UNKNOWN. Selector
GotKeyboardFocus `0x009640B0` writes SqwtFocusedIndex (descriptor
`0x0135AB38`) with the row of the focused source
(`0x009640D6..0x00964149`), and LostKeyboardFocus `0x00964160` writes -1 once
focus is no longer within. That the keyboard cursor moves to the row on press
is INFERRED.

### SystemMenu markup

MEASURED. `widget/MainMenuWidget.tpl`, raw carrier 13335 bytes, SHA-256
`82a503ee4f4faa7b6b329f4295a1158aa194a1dea530333935093e328902deb2`.

- `Style_ListBox`, lines 189 to 195: EventTrigger `SelectionChanged` runs
  `UILuaCommands.SelectionChanged`, CommandParameter
  `{CommandParameter Int, %s}`, PropertyName1 `SelectedIndex`.
  `ListBox_SystemMenu` (form line 29) and `ListBox_MainMenu` use this style.
- `DataTemplate_ListBoxItem_System`, lines 152 to 166: one `Button_Command`
  with no Command, CommandParameter or ClickMode. IsEnabled binds
  `@SystemEnable`, and the icon and text have IsHitTestVisible False.
- Window triggers play sound 3 on MouseEnter and GotKeyboardFocus from a
  Button, and sound 4 on Click and on ApplicationCommands.Operate from a
  Button.

In this form and template the only command a row drives is
SelectionChanged. Other global styles and templates were not exhausted, and
window level triggers such as Activated are separate. The
[main menu route](../script/main-menu-command-route.md#selection) records that
the script arm calls `processUICommandSelectionChanged` and writes
SelectedIndex -1. That write raises SelectionChanged again with -1, which the
same arm drops, so a later click on the same row changes the index again.
Whether the Lua callback completes before the Button release is UNKNOWN. A
locally disabled `Button_Command` under the pointer pre handles press and
release, so there is no row selection, press focus move or Click.

### Operate on a source row

STATIC. Selector Executed `0x0096ED40` runs its base, then for
ApplicationCommands.Operate (`0x01357C88`) looks up the row of the event source
and, when found, executes `Selector.SelectIndex` (`0x0135B530`) with a kind 1
record on itself (`0x0096ED83..0x0096EE02`). The Operate branch has no handled
test. The SelectIndex branch requires an unhandled kind 1 event, calls
`0x0096EC00(index, 0, 1)` and marks it handled. Button Executed marks Operate
handled and raises Click, and the Executed walk ends only on the stop byte.
That Operate on a focused row Button both clicks it and selects the row,
provided no callback sets the stop byte, is INFERRED. Delivery of the key to
that Button is a separate condition.

## Right button

STATIC. Across the 130 72 slot tables of the vtable catalog whose slot 15 is
the preferred pointer setter, slots 46, 51 and 52 hold only the InputElement
forwarders, and slot 45 holds the forwarder or the thunk `0x00929F40` to it. The
dedicated right button slots therefore add nothing on these classes. Right input
also produces the generic MouseDown and MouseUp pairs. Control MouseDown has
the double click raise below. The generic MouseDown overrides in
`TextBoxBase::TextBoxScrollInfo` (slots 47 and 48) and the application
`MainElement` (slot 47), and application slot 13 overrides, were not read.
Stored handlers, triggers and input bindings still receive the events.

MEASURED. All 1123 `.form`, `.tpl`, `.style` and `.xml` files under
`client/sqwt` were decoded. None contains `RightClick` or `MouseRightButton`.
The only MouseBinding `MouseAction` values are `LeftClick` (18) and `LeftUp`
(7). World right click behaviour outside SQWT widgets is UNKNOWN.

## Double click

STATIC. Control MouseDown `0x00936F70` raises PreviewMouseDoubleClick
(`0x013590E8`) and MouseDoubleClick (`0x013591A8`) on itself when A+`0x44` is
2, the source A+`8` is itself and IsHitTestVisible is set. MEASURED: no decoded
markup file subscribes MouseDoubleClick or LeftDoubleClick. STATIC: the
`RAPTURE` window class is registered with style `0x0B`, which includes
`CS_DBLCLKS` (`0x00402A71`, RegisterClassExW at `0x00402AD3`). That the mouse
callback is attached to that window is INFERRED.

INFERRED from the callback and provider tables: the second press of an operating
system double click arrives as `0x203`, which sets current and alternate on but
not primary on, while the producer makes downs from primary on. That press would
produce no MouseDown unless it shares a sample with the first press, so it would
arm no Button, while a ListBox would still select on its release. The live
result is UNKNOWN. Neither a delivered double click nor a lost second press is
established.

## Focus movement codes

STATIC. FrameworkElement Executed `0x0092D1F0` handles
ApplicationCommands.MoveFocus (`0x01357968`) with its byte parameter, through
interface slot 25 (`0x0091CD60`) and slot 26 (`0x0092E650`, jump tables
`0x0092E830..0x0092E87B`). The tables select these arms.

| Code | Result |
| --- | --- |
| 1, 2, 3, 4 | [Directional search](#directional-search) Left, Up, Right, Down |
| 7, 8 | Ordered walk of the logical parents, then the Window (arm `0x0092E7D9`, list builder `0x0092E2C0`, not traced in full) |
| 9 | First eligible descendant (`0x0092E020`) |
| 10 | Nearest focusable tab stop ancestor (`0x0092B150`) |
| 11 | Focus history (`0x0091D030`) |
| 12 | The same walk with fixed code 8 over the Desktop, starting at the element's Window (`0x0092E5A0`) |
| 13, 14 | Self when able, else a descendant |
| 15 | Logical focus, then ancestor, Window and Desktop fallbacks |
| 0, 5, 6, above 15 | Nothing |

Codes 1 to 4, 7, 8, 13 and 14 pass the anchor gate below first. INFERRED: 8 is
the next walk and 7 the previous one, because only code 7 reverses its list
(`0x00932760`, called at `0x0092E349`) before the scan.

STATIC. In the 102 element input tables found by RTTI scan, no concrete element
class replaces codes 1 to 4. The UIElement base stub returns nothing for every
code. DesktopWindow (`0x0091A140`) and its
container override 9 and 15, and DesktopWindow returns nothing for 9.
The ItemsControl family overrides 15, where ListBox `0x00961760` answers with
the SqwtFocusedIndex row under flags. NumberInputBox overrides
[9](../resource/sqwt-number-input-pointer-edit.md#keyboard-digit-focus-and-value-commands).

### Directional movement and anchor visibility

STATIC. Desktop initialization calls `0x0091BF40` at `0x00919FCE`.
It publishes the AnchorElement at `0x01356F34` through `0x0091BFA5`.
Its base constructor supplies the raw Visibility value 2 at `0x0093C853`
and `0x0093C8AA`, with the holder store at `0x00973F11`. Destruction
clears the global pointer at `0x0091BEE9`. The setter at `0x0091B530`
requests 0 for zero and 2 for a nonzero argument, via `0x0091B54E`.
The cursor controller `0x0090EBC0` instead uses `0x013569C4`.

For the standard [Layout0 vertical bindings](../resource/sqwt-listbox-constructed-parts.md#layout0-vertical-keyboard-focus),
MoveFocus parameters 2 and 4 both enter `0x0092E672` through the
`0x0092E838` byte table and `0x0092E830` address table, as do 1 and 3. The
call to `0x0091B7B0` tests the global AnchorElement's raw Visibility for 2.
A null AnchorElement also fails.
On a failed test, `0x0092E67D` requests that the separate cursor hide,
`0x0092E684` requests anchor Visibility 2, and `0x0092E68C`
returns null. This command supplies no new candidate to `0x0091CD74`.
With the gate already open, the same parameters can reach the
[directional search](#directional-search) at `0x0092E808 -> 0x0092C920`. A
returned candidate can receive the ordinary focus request at `0x0091CD7F`.

INFERRED. After [mouse use hides the anchor](#namephase-pointer-press-and-anchor-reveal),
the first arrow that reaches this arm requests the reveal and a later one can
move focus. A binding that handles the key first acts before the gate. So does
the [bound ListBox scan](../resource/sqwt-listbox-constructed-parts.md#layout0-vertical-keyboard-focus),
which does not test anchor visibility and can move the row on the first press.

The AnchorElement `+0x7C` visibility callback `0x0091B9D0` checks its
own source at `0x0091BA03` and a retained recipient at `0x0091BA73`
before sending AnchorVisibleChanged at `0x0091BACB`. Its
test at `0x0091BAD7` chooses LostAnchor (`0x0091BAEE`) for zero or
GotAnchor (`0x0091BB76`) for nonzero. The subsequent event at
`0x0091BBB3` uses the recipient reloaded from `0x01356FCC`. A successful
reveal can therefore send GotAnchor to the retained recipient even
when that command returns no new focus candidate. INFERRED for the
default key binding, ordinary slot and admitted visibility callback.

### Directional search

STATIC. `0x0092C920` scans the child list (`+0x260`) of the focused element's
logical parent (`+0x240`) through `0x0092C540`. On a miss it can repeat from
that parent, always scoring against the original focused element.

**Samples.** The base point of a control is its left edge and vertical middle
(`0x0092B030`), taken before ancestor clipping, summed over the visual offsets
and truncated to integers. Let qw and qh be the truncated width
and height left visible by the ancestors' clips, each divided by 4. The source
and candidate samples (`0x0092AF70`, `0x0092AFD0`) shift the base point.

| Direction | Source sample | Candidate sample |
| --- | --- | --- |
| Left | unshifted | x + 3 qw |
| Up | y - qh | y + qh |
| Right | x + 3 qw | unshifted |
| Down | y + qh | y - qh |

**Score.** On the ordinary rectangle path, identical base points score 0
(`0x00929E00..0x00929E12`). Otherwise the candidate sample must be strictly
ahead of the source sample on the pressed axis. The score (`0x00929DB0`) is
`(64 * sideways^2 + forward^2) >> 4`, at least 1 and saturated at
`0x7FFFFFFF`. The vertical arm passes the horizontal delta as the weighted term
(`0x00929E76..0x00929E90`). Sideways counts as 0 when the source sample lies
strictly inside the candidate's clipped extent on the cross axis. The lowest
admitted score wins, so an aligned control can beat a nearer one off to the
side.

**Ties** (`0x0092C5A4..0x0092C5C2`, `0x0092C666..0x0092C66C`,
`0x0092C7E7..0x0092C805`). On an equal score, Right and Down take the later
eligible child in the list, and Left and Up keep the earlier one. A score of 0
is accepted for Right and Down only before the source in the list, and for Left
and Up only after it. When the source is not in the scanned list, Right and
Down accept it and Left and Up refuse it.

**Eligibility** (`0x0092C675..0x0092C87B`). A child that is not effectively
visible, or whose clipped rectangle has no width or height, is skipped. A child
is taken directly only if it is effectively enabled, Focusable and a tab stop.
Otherwise its own children are searched the same way. A descendant found there
keeps the outer child's score, so a group competes by its own rectangle. The
descendant is discarded if it is the current anchor recipient. The enabled test
(`0x00939E30..0x00939E7C`) also requires each parent it walks through primary
slot `+0x60` to be enabled, and the Button cell of that slot (`0x0092AF60`)
returns the logical parent. INFERRED: the search of a disabled child's children
therefore finds no target.

**Scroll content.** A visible child with byte `+0x204` mask `0x20`
([IsScrollContentPanel](../resource/sparklecontrol-source-sequence.md#arranged-control-and-quad-origin)) skips
the rectangle, zero, best score and tie tests and takes score 0. It therefore
replaces an earlier winner if it or a descendant is eligible. When the climb
scans such a panel as the parent, candidate clipping stops after that panel and
leaves out the outer viewport (`0x0092C97B..0x0092C992`). A descent into the
panel from outside keeps the ordinary clip chain. ListBox construction
(`0x0096DC35`) and the ItemsControl path (`0x009631B6`) set the mask. A
ScrollViewer content change clears it on the old content (`0x0097118B`) and
writes it on the new content from viewer byte `+0x3B4` mask `0x20`
(`0x009711AB`, `0x009726CC`). INFERRED: these are the scrolled content panels.

#### Wrap and stop

STATIC. When a level has no candidate, the first matching row decides what
follows.

| Parent | Fresh press | Repeat |
| --- | --- | --- |
| Parent itself declares `DirectionalNavigation` Cycle | Steps repeatedly in the opposite direction from the focused control with wrapping off, and returns the last control reached, or nothing (`0x0092C9AB..0x0092CA8E`) | Nothing |
| Parent's own parent is the Desktop | Nothing | Nothing |
| Parent is Focusable and a tab stop | Nothing, unless the parent is a focus scope (`0x009A5F50`), which climbs | Nothing |
| Any other parent | Climbs | Climbs |

The climb also ends at a Window, FadeWindow, DummyModalWindow, DesktopWindow or
the root container, whose primary slot `+0xB4` returns true. It does not go
above the first Window reached. Only the word Cycle has an effect. The
comparison ignores ASCII case (`0x00915570..0x00915599`, through `0x009D244E`
to `0x009D2346`), and any other value, including the installed None, reads as
no cycle.

The repeat word is event `+0x98`. The key matcher (`0x0068C688`) and the pad
matcher (`0x0099A42C`) both fill it, so holding a key or a pad direction does
not wrap.

The MoveFocus event is marked handled whether or not a target is found or
accepted. With no target, or a refused request, the element issues
`NotMovedFocus` with the direction (`0x0092D311..0x0092D35C`). The root
container handler `0x004D9D70` focuses itself only for value 10, so a failed
arrow has no further native move there. MEASURED: no decoded installed markup
names `NotMovedFocus`.

#### Bindings that act before the search

STATIC. The common KeyDown slot `0x0091F440` runs an element's handler, then
its command-associated bindings, its provider bindings and its own
InputBindings. The root container, the TextBox family, KeyConfigControl and
NumberLabel have their own slot, and NumberLabel calls the common one first.
The key table that carries MoveFocus is a provider on the form root. There
[rows 1007 and 1025](../resource/sqwt-listbox-constructed-parts.md#layout0-vertical-keyboard-focus) bind the
same Up and Down defaults to PushSlotPrev and PushSlotNext and come earlier, so
MoveFocus is reached only if those are not handled.

INFERRED. A binding declared between the focused control and the form root acts
before MoveFocus, and stops it once it marks the event handled. A binding in
the form root's own InputBindings comes after the provider's MoveFocus.

Classes also act on the command itself. The bound ListBox scan takes Up and
Down only. NumberLabel and NumberInputBox add their
[digit steps and end values](../resource/sqwt-number-input-pointer-edit.md#keyboard-digit-focus-and-value-commands).

MEASURED. Of 252 decoded forms in `client/sqwt/widget`, not counting the `.sd`
variants, 82 declare Cycle on the Window and 170 do not. Cycle also appears on
7 ListBox, 4 TabControl and 1 StackPanel tags, and None on 2 TabItems of
UserMacroEditWidget. The common ComboBox templates also declare Cycle on their
ListBox and are outside this count. These forms bind bare arrows or pad
directions locally.

| Binding | Forms |
| --- | --- |
| Slider small step, Left and Right | ConfigCamera, ConfigMap, ConfigNamePlate, ConfigSound, LogSetting, MapNavigation |
| Slider small step, Up and Down | Mining, Felling and Fishing input |
| Previous and Next on a ListBox, Left and Right | ItemList, SubItemList, ItemUse, Equip, MateriaAttach, GrandCompanyShop, AddressList, IgnoreList |
| Line scroll, Up and Down | QuestDetail, JournalDetail, QuestReward, Status, MateriaAttachAsk, ReplayCutsceneSelect, SupportDeskInformation, HamletDefenseRanking, HamletDefenseScore |
| PushSlotPrev and PushSlotNext, pad LUp and LDown | ActionMenu |
| Cancel, Left, on the Window | AddressListSub |
| SetHistory, Up and Down, on the chat TextBox | Log |
| Operate, Left and Right | UserMacroIconList |

MEASURED. In AddressListWidget and IgnoreListWidget, `Button_Previous` and
`Button_Next` declare IsTabStop False. INFERRED from the tab stop rule of the
search: only the ListBox bindings or the pointer turn the page.

INFERRED for QuestDetailWidget. Each of its two footer Grids carries the
[line scroll bindings](https://github.com/XIVLegacy/xivl-client-data/blob/767e502e6ee8735c8d1ba9087a93eac24eca5d71/docs/sqwt-quest-detail-scroll-bindings.md)
between the focused footer button and the Window, and the ScrollViewer marks
those commands handled (`0x009713D0..0x009714E8`). Up and Down therefore scroll
the explanation and do not move focus. The progress buttons Map, Abandon and
Close share one row and the Window declares no Cycle. With the anchor shown,
Left and Right move among the visible and enabled ones and hold at the ends.
The quest offer footer has two buttons. This assumes the ordinary logical parent
route, a visible scroll viewer and no other eligible control in the pressed
direction when the search climbs past the footer. The arranged rectangles were
not computed.

### Standard LeftClick MoveFocus binding

MEASURED. Standard `key_config` row 251 is inside the first enabled range
`(1,262)`. The five selectable gesture columns give bare `LeftClick`.
Column 2 is 16, column 4 is `**`, columns 5 through 7 are zero, column 8
is `ApplicationCommands.MoveFocus`, column 9 is zero, column 10 is `**`
and column 11 is zero. Use the authenticated definition and data, enable
and offset resources under [Key bindings](../net/target-command-handler.md#key-bindings).

STATIC. At `0x00553397..0x005533A5` the loader uses range index 0 for
the first source group list. Generator `0x0054F340` uses that list for
context 0. Its type-16 arm at `0x00551904..0x005519E6` emits
`MouseBinding` with the action text. The tests at
`0x00551CFE..0x00551D52` omit CommandParameter for parameter flag 0.
With the measured row, the generated binding also omits CommandTarget,
HandledEventsToo, IsRepeat and SqwtShowAnchor.

The parser uses the ordinary MouseBinding arm
`0x0054BF70 -> 0x0094A80F..0x0094A863`. Constructor
`0x00556D20` and default argument initializer `0x0052D330` supply
a null target and kind 0 with zero numeric payload. The selected
[LeftClick reader](../resource/sqwt-combobox-dropdown.md#leftclick-gesture)
parses action 0. `0x00947684` and `0x009476DE -> 0x009461F0`
construct the MouseGesture and MouseBinding. Binding `+0x18` gets
the resolved command, `+0x1C` the argument, `+0x94` the null
target, `+0x98` the gesture and `+0x9C` its flags. See
`0x0098234D..0x009823CC`. The low two flag bits remain clear.
The parsed collection receiver is selected at
`0x0054A799..0x0054A7BF`, with collection append through
`0x00547A30 -> 0x0094AC5A`. For context 0 it is the first collection
at profile `+0x18` in the
[configuration provider](player-movement-command-origin.md#provider-and-configuration-boundary).

STATIC. The producer issues the left preview press through the call at
`0x0091AA79`, then the bubbling MouseDown id 8 at `0x0091AA97` if
the first call returns a target. With the desktop on that route, its
slot-47 cell `0x00F91278` selects `0x00936F70`, whose call
`0x00936FA5` enters `0x0091F4B0`. The current provider at
I+`0x6C` uses slot `+4 -> 0x005472E0` to select the context-0
collection for the desktop. `0x0091F509` runs its mouse binding loop.
This runs after the preview press, which can request focus, and before
the preview release at `0x0091ABCE`. The separate
[tab header release](sqwt-tab-header-selection.md#release-to-selectedindex)
selects through the TabControl and TabPanel preview-up slots. A stop
before the desktop or a handled byte of 1 at `0x0092132F` prevents
admission of the binding with its ordinary flags.

STATIC. The loop calls gesture cell `0x0106D800 -> 0x0094DB20` at
`0x0092138A`. With the row's retained defaults, matcher
`0x0094D8E0` requires modifier dword `0x01356FC8` equal to zero,
descriptor id 8, device slot `+0x1C(1)` equal to zero and A+`0x24`
equal to 1. The release arm is bypassed. The ordinary inspected
device supplies current bit 0 through device+`0x08`; mouse
construction copies it to A+`0x24` at `0x00545B96..0x00545B9A`.
The matcher does not compare A+`0x40` to the left-button mask.

The successful gesture overwrites the retained argument with kind 3
and integer device coordinates X and Y at argument `+0x58` and
`+0x5C`, then device slot `+8` result at `+0x60`.
`0x00919B90` reads the device's `+0x28` coordinate slot,
`0x009D6600` supplies the integer conversion, and
`0x0094DB85..0x0094DBE2 -> 0x00545780` stores the argument.
The gesture supplies zero at argument `+0x74`. The physical coordinate
space of the device slot and its actual values are UNKNOWN.

STATIC. MoveFocus initializes `0x01357968` as a RoutedCommand through
`0x00F21209..0x00F21229`. Its table `0x0106A78C` selects
`0x00927E70` and `0x00927FA0` for admission and execution.
The loop passes the rewritten argument and null target to both at
`0x009213A0` and `0x009213C3`. Execute receives a null
source event. `0x0091F590` uses the current keyboard-focus route
when admitted. Then `0x0092917C..0x00929187` copies the integer X dword
into the command event at `+0x7C`. After the handled gate, the
FrameworkElement MoveFocus arm reads that byte as the direction at
`0x0092D30B`, without a kind test. It marks the command handled,
calls input slot `+0x64` and issues `NotMovedFocus` if that call
fails. See `0x0092D311..0x0092D35C`. An Execute result of 1 and an
unchanged collection version reach the gesture callback
`0x005584F0` at `0x009213FD`, which marks the MouseDown handled.

INFERRED. The direction depends on the low byte of the converted
device X. For example, direction 11 in the ordinary focus selector
calls history `0x0091D030` at `0x0092E7AA`. The history scan
can request a previous eligible root or its remembered recipient
through `0x0091D14B` or `0x0091D158`. This command can therefore
affect the focus state before release. Current profile and collection,
event handling by earlier bindings, exact X, command admission,
history contents and a completed focus transfer remain conditions.

## Enter and a default button

STATIC. The executable holds no ASCII or UTF-16LE `IsDefault`, `IsCancel` or
`DefaultButton` text. Window does not override interface KeyDown slot 38
(shared `0x0091F440`). The Window, DesktopWindow and RaptureElementContainer
Executed bodies (`0x00926320`, `0x0091A170`, `0x004D9D70`) contain no direct
compare with the Operate descriptor. MEASURED: no decoded markup contains those
three names.

INFERRED, as a conclusion from absence: there is no native form default button.
Enter is data. The `key_config` rows bind it to LogControlPressKey,
ApplicationCommands.Operate and MoveFocus 9, as the
[main menu route](../script/main-menu-command-route.md#decide-and-chat-input)
and [key wait](../resource/logcontrol-key-wait.md) pages record. Operate goes to
the keyboard focus route. MoveFocus 9 asks for a focusable descendant.
The reconstructed default binding collection keeps that order. Live
profile selection, focus and the earlier handled state remain conditions.
[Default Enter binding order](../resource/world-select-help-phase.md#default-enter-binding-order).

MEASURED: `NamePhase.tpl` (raw carrier 16255 bytes, SHA-256
`74885fb996a8d41daa8b714c8ee02d7ab80c3f2f311313e3185d4c387d3c80a3`) binds
Enter on its name TextBoxes to MoveFocus 10. LogWidget and ItemSearchWidget bind
Return to script PressEnter commands.

### Standard NamePhase initial focus candidates

STATIC. The main NamePhase factory at `0x006AFE6F..0x006AFEAE`
retains the phase at manager `+0x1C80`. Its load hook
`0x0086BE80` binds the fields to phase `+0x380/+0x384`
and registers TextChanged callback `0x00866360`. Its after-Show
`0x00866100` writes field text through `0x00958A10` and either
opens the menu or requests a separate saved-name prompt. These
load and after-Show paths contain no direct field-focus request.

MEASURED. The standard Name form declares neither an initial
LogicalFocus target nor a root Focusable or IsTabStop override.
The two Name template Labels `Button_MenuBig_1` and
`Button_MenuBig_2` each declare IsTabStop=True and enclose a
TextBox. The template's IsEnabled=false setters belong to close
commands.

INFERRED. Under the
[Window focus candidate search](../resource/sqwt-command-parameter-consumer.md#window-focus-candidate-search),
an attached visible and enabled enclosing Label can qualify before
the search descends to its TextBox. A retained Name phase can also
have a remembered target. A focus transition to the first TextBox
after an ordinary Show remains open.

STATIC. After-Show reads the manager's saved-name count through
`0x006AB1D0` at `0x008662B4`. Its nonempty branch supplies
callback `0x00860510` at `0x008662D3`. Result zero calls Show
on the separate NameSelectionLoader at phase `+0x398`
(`0x00860510..0x00860533`). That loader's after-Show at
`0x0086C200` calls the zero-ordinal saved-name row input slot
`+0x38` at `0x0086C4D4..0x0086C4E1`. This requests focus on
the first saved-name row.

Inspect these ranges with LLVM objdump against the pinned PE. Decode
the standard form and template using the basename keys and carrier
hashes recorded below.

### Standard NamePhase Tab focus

MEASURED. The standard `NamePhase.form` is 1195 bytes with SHA-256
`bac33ebf5c0506e56693337575f11dcc296b7493186b937bf4bdc3b5d57b1a6b`.
Its line 5 merges the pinned `NamePhase.tpl`. Each local
`TextBox.InputBindings` collection contains a leaf with `Key=Tab`,
`Command=ApplicationCommands.MoveFocus`, `CommandParameter=14` and
`SqwtShowAnchor=True`. At line 172, `TextBox_CharaMake_1` names
`TextBox_CharaMake_2` as its ElementName CommandTarget. Line 191 names
field 1 from field 2. Neither leaf declares Modifiers, IsUp, IsRepeat
or HandledEventsToo. The Enter leaves use parameter 10 and omit
CommandTarget.

STATIC. The ordinary
[InputBindings parser](../resource/sqwt-command-parameter-consumer.md#grid-binding-materialization)
wraps complete owner +0xDC, which is input interface +0x28, and appends
the constructed child at `0x0094AC5A`. Its KeyBinding child
`0x0094A750` selects construction through
`0x0106DD60 -> 0x009474C0`. The key table cell `0x012E2D70` maps Tab
to `0x09`. The gesture call at `0x0094755D` receives the parsed key
and zero modifier, up and repeat values. The decimal parameter parser
stores kind 1 and the integer at argument +0x58
(`0x0099E0A2..0x0099E0B1`). Successful
[immediate or deferred ElementName resolution](player-movement-command-origin.md#parsed-targets-and-installed-groups)
puts the peer's input interface in binding +0x94.

STATIC. The ordinary
[keyboard producer](keyboard-movement-bindings.md#routed-key-down-and-key-up)
routes PreviewKeyDown before KeyDown. The Windows key byte map at
`0x0130E1C8` preserves Tab `0x09`. For the current admitted plain
TextBox, KeyDown cell `0x0106ED24 -> 0x0097A380` calls the base worker
`0x0091F440` at `0x0097A3AC`. Its local collection pass at
`0x0091F4A5` follows the handler, command-associated and provider passes.
The walker skips handled input for this binding and requires the peer's
input slot +0x5C to admit the explicit target (`0x0092119F..0x009211CB`).
Matcher `0x0068C5D0` checks the up and repeat fields, then the key and
exact modifier dword at `0x0068C66F..0x0068C67C`. A first ordinary
unmodified Tab down can match. Shift mask `0x04` fails that exact
comparison for both local leaves.

STATIC. After command admission, `0x00921233` passes the retained
peer and parameter to `0x00927FA0`. Its
[command route](player-movement-command-origin.md#binding-record-and-command-arguments)
uses the explicit target at `0x0091F5A4` and requires PreviewExecuted
to leave Executed eligible. Peer TextBox cell
`0x0106ED90 -> 0x0095A980` calls `0x0092D1F0` at `0x0095A9C9`.
The unhandled MoveFocus arm at `0x0092D2FD..0x0092D326` forwards low
byte 14 through `0x0091CD60` to `0x0092E650` on that peer.

In `0x0092E650`, parameter 14 takes index 13. Byte `0x0092E845`
selects the anchor check at `0x0092E672`. If the anchor is absent or
its Visibility is unequal to 2, this arm requests showing it at
`0x0092E684` and returns no focus candidate. With the anchor admitted,
byte `0x0092E879` is 6, selecting `0x0092E732`. The arm checks the peer's
input slots +0x5C, +0x0C and +0x04, and its primary slot +0xE4.
The admitted self arm returns that input interface at
`0x0092E775..0x0092E784`. After an admitted visibility test, a failed
later test goes to the descendant search at `0x0092E792`.
`0x0091CD7F` requests focus on a nonnull candidate. The binding's
anchor option can separately request showing the anchor after the
command returns 1.

INFERRED. With the named peer resolved and both routed events and
focus transfer admitted, this joins either current focused field to
the other on unmodified Tab. A successful direct transfer stores
the peer at `0x0091E75C` through the existing
[focus gates](../resource/sqwt-window-trigger-order.md#focus-transfer-and-refresh).
Initial focus, actual activation and attachment timing, earlier
handling, independent global navigation including Shift+Tab, and
the visible result remain conditions. Reproduce with the authenticated
carriers, basename-keyed Blowfish round trips, PE section reads and
LLVM 21.0.0 disassembly at the locators above.

### NamePhase pointer press and anchor reveal

MEASURED. Both TextBoxes in the standard template declare `Anchor=None`
at lines 169 and 188. This property is separate from their Tab bindings,
caret and the containing Labels' appearance.

STATIC. Desktop initialization publishes AnchorElement A at
`0x0091BFA5`, then retains it on Desktop D at +0x458
(`0x00919FDA`). The [ordinary mouse producer](sqwt-rapture-mouse-device.md#selected-update-sampling-and-event-order)
at `0x0091A6B0` reads the button down, repeat and up masks at
`0x0091A75D`, `0x0091A77A` and `0x0091A795`. Even when the move
flag is zero (`0x0091A7F8..0x0091A7FC`), any nonzero mask reaches
`0x0091A9E0`. With D+0x458 nonnull, `0x0091A9F7` requests
Visibility 0 on that object before PreviewMouseDown and MouseDown at
`0x0091AA79` and `0x0091AA97`. The separate D+0x454 object receives
Visibility 2 at `0x0091AA13` when present. The visibility writer
targets receiver +0x158 at `0x0093C2BF` and stores an admitted changed
value at `0x009BCBB8`.

On the admitted move branch, `0x0091A906 -> 0x00919DC0` makes the same
hide request. The Desktop direct descriptor ID `0x1D` selects
`0x0091ACA5` and calls that helper at `0x0091ACAB`. The raw keyboard
ID `0x55` selects `0x0091AD2E`. Its up branch routes PreviewKeyUp
and KeyUp at `0x0091AD73` and `0x0091AD82`, with no direct
Visibility write in that branch. These sites leave routed callbacks
and other input policy outside this observation.

STATIC. A subsequent admitted field focus commits keyboard focus at
`0x0091E75C` and publishes the anchor recipient at `0x0091B949`.
`0x0091B890` uses A+0x158 to gate LostAnchor and GotAnchor and
leaves that byte unchanged. If A is still hidden, the first admitted
local Tab reaches the reveal request at `0x0092E684` and returns
without a focus candidate at `0x0092E68C`. The FrameworkElement
failure path can separately issue NotMovedFocus at `0x0092D35C`.
An admitted changed show on A can issue AnchorVisibleChanged and then
GotAnchor for the current recipient through `0x0091BACB` and
`0x0091BBB3`.

STATIC. The Anchor property text setter selects field +0x1F4
(`0x0093075B..0x00930761`). Its resolver `0x00916BF0` maps
`ArrowLeftSide`, `ArrowLeftSideNo` and `None` to pointer slots
`0x01361150`, `0x01361154` and `0x01361158`, respectively.
The Desktop anchor resource initializer `0x0099DA60` constructs and
writes the two named Arrow slots at `0x0099DAF0` and `0x0099DB67`.
The None slot is in the PE zero-fill region and this initializer leaves
it unchanged. Desktop initialization samples that slot at
`0x0091A034..0x0091A03B` for its initial child selection.

The TextBox GotAnchor cell `0x0106ED68 -> 0x0092C010` supplies the
field's +0x1F4 when its complete owner is the original event source
(`0x0092C037..0x0092C049`). The reached child selector stores a changed
pointer at A+0x2A8 (`0x0091C006`), hides any previous child and
requests Visibility 2 on a nonnull replacement. A null selection
leaves the child slot empty. The selector's child Visibility requests
are separate from the parent Visibility sampled by MoveFocus.

INFERRED. With the same A retained by D, the standard field attached,
and the hide and focus requests admitted, the press can focus the field
while A stays hidden. If A is still hidden at the first admitted local
Tab, the command requests revealing A and supplies no focus candidate
in this arm. An admitted show enables a later Tab to request peer focus
if A stays visible. With the None selection null, a shown gate has no
Arrow child after the admitted child selection. Current callbacks,
other input between requests, resource selection and final pixels remain
conditions. Reproduce with section-mapped PE reads and LLVM 21.0.0
disassembly at the cited locators and the authenticated template above.

### Anchor choice of a gathering command row

MARKUP. The Mining, Felling and Fishing input forms set `Anchor="None"` on
the root Window. Their list row Button `TemplateButton_Command` sets
`Anchor="ArrowLeftSide"`. In the installed forms, templates, styles and skins
only these three templates and their `.sd` copies carry that value. The row
style `BTN_basis_listboxSelect` draws `BTN_basis_listboxSelect_H` for both
SkinHover and SkinAnchored.

STATIC. The change arm for Anchor at `0x0092DC69` acts only on a nonnull
object while the element holds keyboard focus. It passes the object to the
Desktop selector and requests no measure, arrange, style or focus change. The
GotAnchor handler requests the skin status before it reads the Anchor field
(`0x0092C01A..0x0092C049`), so the row frame does not depend on the choice.

INFERRED. The value does not change the Button's layout, tab order, focus or
frame. It selects only the marker shown beside it. A scan for direct
displacements in `0x0090A000..0x009D0000` found no layout, hit-test or tab
order reader of the field. An absent Anchor is not `None`, because the
property inherits and the Window constructor supplies `ArrowLeftSide`. Under
these Windows, a row without the attribute would have no marker.

STATIC. The marker point is the left edge at half the height
(`0x0092B030..0x0092B05B`), limited to the clip and offset up the parent chain.
The renderer subtracts the style's CursorPoint and adds two signed cell
offsets (`0x008E1657..0x008E169A`).

MARKUP. The Anchor style `ArrowLeftSide` in `common/default.style` has
CursorPoint `40,22`. Its skin loops five 44 by 44 cells, 100 ms each. It is
separate from the mouse style `Hand`, which has CursorPoint `7,7`.

INFERRED. At scale 1 with zero cell offsets the marker's box starts 40 units
left of the element and 22 above its middle. Its draw order and hit test are
UNPROVED.

### Standard NamePhase field press

MEASURED. In those authenticated standard carriers, `Label_menu` selects
`ControlTemplate_LabelMenu`. `TextBox_CharaMake_1` and
`TextBox_CharaMake_2` are nested in Labels `Button_MenuBig_1` and
`Button_MenuBig_2`, respectively. Both Labels explicitly set IsTabStop
True. Each TextBox has Height 24, Padding `10,3,0,0` and a containing
Grid with Width 240, with no local Focusable or IsTabStop override. The root
`CharaCustomMain` has IsHitTestVisible False. This is a local hit flag,
not a descendant-pruning rule. The selected bootup style
`TextBox_CharaMake` supplies only Background -> `Window_InputName`.
`system/bootup/bootup.style` is 84445 bytes with SHA-256
`ce35e150d45eb7d2ce3a49314dd4f0b38ddabd10c917b8e6562693813eea5ba3`.
No style-driven focus value is declared by that selected entry.

STATIC. On the plain native TextBox path, `0x0095C300` invokes
TextBoxBase `0x0097D280`, which invokes Control `0x00938C80` at
`0x0097D2AD`. The [Control defaults](sqwt-button-focus-recipient.md#plain-button-gates)
request Focusable true and initialize IsTabStop true. Let T be that
complete current TextBox. The base constructor constructs its embedded
TextBoxScrollViewer at T+0x378 through `0x0097BAA0` at `0x0097D4B7`,
and TextBoxScrollInfo at T+0x1010 through `0x0097BB70` at
`0x0097D4C8`. The latter retains T at its own +0x2A8 at `0x0097BC06`. The names are
`PART_ContentHost` and `PART_TextArea`, respectively, as recorded in
[text parts](../resource/sqwt-tab-scroll-text-parts.md#textbox-and-logcontrol).

The text area's input table `0x010753B4` has PreviewMouseDown slot 43
at cell `0x01075460` -> `0x0092EB90`, the inherited focus-on-press
wrapper. Its original-source and unhandled gates precede the ordinary
text-area MouseDown handler. The text area requests Focusable false
through `0x0093C3C0(0,0,1)` at `0x0097BCAD..0x0097BCBB`. The content host's ScrollViewer base
requests the same value at `0x00973636..0x0097363C`. The TextBox base
supplies T+0x1010 as content to T+0x378 at `0x0097D555..0x0097D562`,
then calls visual and logical child attachment for the content host at
`0x0097D56A` and `0x0097D572`. These are constructor and request sites,
not an observation of a loaded, unchanged parent chain.

INFERRED. When the generic [focus-on-press](#focus-on-press) arm receives
an unhandled left press whose original source is this current text area or
field, current effective input/visibility admission and the attached
logical ancestry can select the nearer owning TextBox before its enclosing
Label. This supports a conditional field-focus operation followed by the
peer Tab route above. It does not justify selecting the text area itself
as the keyboard recipient, or focusing the first field on form load.
The enclosing Labels' explicit tab admission also prevents assuming that a
Window's first-descendant search necessarily chooses a TextBox.

Hit containment, clipping, selected skin hit shape, actual part attachment,
earlier profile bindings or handlers and final focus-request admission
remain conditions. A renderer must identify the exact current field/part
and current owner, rather than assigning an arbitrary field from a click
within the whole Window. Caret placement, text selection and an initial
Show-to-first-field callback are outside this press-focus case.
The method was Ghidra 12.1.4 focused constructor analysis, LLVM 21.0.0
x86-32 disassembly and section-mapped reads of the pinned executable,
plus basename-keyed Blowfish decode and re-encryption of the named carriers.
No original client was executed.

### Standard NamePhase focused caret

MEASURED. In the authenticated NamePhase template above, both exact fields
`TextBox_CharaMake_1` and `TextBox_CharaMake_2` declare CaretIndex 0,
FontSize 13, FontEdge True, Height 24 and Padding `10,3,0,0`.
Their selected bootup `TextBox_CharaMake` style has only the Background
part referencing `Window:Window_InputName`. The current font interface
supplies the caret height.

STATIC. The plain TextBox primary table installed by `0x0095C300`
is `0x0106EDB4`. Its +0x64 cell `0x0106EE18` selects `0x00959CE0`,
which first calls TextBoxBase `0x0097A480` at `0x00959CE8`.
The [changed keyboard-focus notification](../resource/sqwt-window-trigger-order.md#attachment-and-conditional-focus-notifications)
reaches this virtual through `0x0093B700` case 5, table cell
`0x0093BD4C -> 0x0093B927` and virtual call at `0x0093B92F`.
The handler reads
complete TextBox T's IsKeyboardFocusWithin at +0x15D mask 0x20.
At `0x0097A51D..0x0097A547`, it selects Visibility 2 only when
that bit is set and T+0x15A1 is nonzero. Otherwise it selects 1.
The call at `0x0097A54D -> 0x0093C2A0` applies that request to
T+0x12E0, the owned Caret. In the ordinary Visibility mapping these
are Visible and Hidden, respectively.

STATIC. The existing [TextBox ownership chain](#standard-namephase-field-press)
constructs TextBoxScrollInfo S=T+0x1010. Its Caret is S+0x2D0,
which is the same T+0x12E0 receiver. The area constructor calls
Caret construction at `0x0097BC25..0x0097BC37` and attaches that
Caret visually and logically at `0x0097BCDF` and `0x0097BCE7`.
It initializes S+0x591, the same byte as T+0x15A1, to 1 at
`0x0097BC78`. Caret construction sets its separate draw byte
+0x2A4 to 1 at `0x0097B977` and requests Visibility 1 at
`0x0097BA82..0x0097BA85`. Thus construction alone leaves it Hidden.
Actual focus admission and delivered changed notifications are still required.

STATIC. TextBoxScrollInfo draw cell `0x01075564 -> 0x0097A250`
forwards to its owner primary +0x16C, TextBox cell
`0x0106EF20 -> 0x0095A440`. Before the row loop, the draw reads
S's retained caret rectangle through `0x0095A490 -> 0x00979F50`.
With its finite height equal to zero, `0x0095A497..0x0095A563`
builds a rectangle at local (0,0). It obtains height from the current
FontAttribute through `0x00988090`, and width from the truncated
T+0x1960 when S+0x591 is nonzero, otherwise zero. TextBox construction
seeds T+0x1960 to 4.0. The area constructor zeros the retained rectangle
at `0x0097BC3C..0x0097BC60`. The branch tests the retained rectangle height.

The draw passes that rectangle to `0x0097B660` at `0x0095A563`.
The same setter is reached by the [CaretIndex geometry refresh](../resource/sqwt-tab-scroll-text-parts.md#plain-logwidget-caret-rectangle).
It requests the owned Caret's Margin, Width and Height, adjusts the
height for current layout scale and queues redraw only for a changed
rectangle. For a realized first plain row, the existing builder uses
measured text-prefix width minus the horizontal view offset for local X.
The [Caret draw and clock](../resource/sqwt-tab-scroll-text-parts.md#plain-logwidget-caret-draw-sequence)
are owned by this same native Caret class. Its draw cell
`0x0107529C -> 0x0097ABF0` emits solid white and transparent rectangle
holds with a 500-millisecond threshold from each first eligible visitation.
A newly installed stream starts white. Equal rectangles at scale 1
skip the rectangle-driven replacement, while an admitted changed
rectangle can install a fresh stream and restart its white hold.
A new hold epoch requires an admitted stream replacement.

INFERRED for either exact NamePhase field after its current attached
plain TextBox has actually received focus, with the constructed caret byte
retained, current measured geometry/font, and admitted redraw/stream passes.
The same owned caret can show a four-layout-unit editing rectangle at its
current insertion position, including the zero-height initialization
branch before a realized row. Losing keyboard focus requests Hidden.
Its position is local to the native text area, after the field's padding
and layout. Inherited
clipping, scale, colour, draw scheduling, actual field hit and final screen
pixels remain conditions. First-field focus on load, Tab transfer, pointer
insertion-position selection and IME behavior have separate routes.

The method is focused Ghidra 12.1.4 cross-references and LLVM 21.0.0
x86-32 disassembly of the pinned executable, independently corroborated
with Python struct reads of the named table cells, branch operands,
constructor fields and relative call targets. The named carrier attributes
were checked after basename-keyed Blowfish decode and re-encryption.
The native evidence is static.

## Character creation forms

MEASURED. Under `system/bootup/charactercreation`, excluding `.sd.`, `.de.`,
`.fr.` and `.ja.` names, there are 88 `.form` and `.tpl` files (48 Window roots
and 40 ResourceDictionary roots). Element tags count 353 Button, 15
ListBoxItem, 6 CheckBox, 4 ListBox and 2 TextBox, with no MouseBinding.
EventTrigger RoutedEvent counts include 38 MouseEnter, 36 Click, 28 GotAnchor,
11 LostAnchor and 6 MouseLeave.

STATIC. The concrete DesktopWindow subclass with these input tables in the RTTI
catalog is `Application::Main::RaptureElementContainer`. The
`Application::Main::Menu::Bootup::CharacterCreation` classes RacePhase,
NamePhase and CharacterCreationBasePhase have only 2 and 22 slot tables. RTTI
also holds `Sqwt::EventHandler` and `Sqwt::RoutedEventHandler` instantiations
over CharacterCreation classes. That the phase classes are not elements, and
that the creation forms are SQWT windows under this desktop so the sections
above apply to elements on them, are INFERRED. The
[creation pointer joins](sqwt-creation-pointer-joins.md#main-phase-windows)
page gives the shared main phase Window calls. For
[standard WorldSelection](sqwt-creation-pointer-joins.md#standard-worldselection-completion)
the same-reader completion and Show chain is STATIC on the admitted route.
Its [physical pointer source](sqwt-creation-pointer-joins.md#ordinary-world-row-pointer-source)
remains conditional on a current attached Window and eligible hit. The
[character creation menu pointer route](sqwt-creation-menu-pointer.md) traces
the form the menu phases load and the base menu and world row subscriptions.
Other subscription sites were not traced, and how the phase classes receive
Command results is UNKNOWN.

## Open items

- Popup hit layering, including whether popups escape a modal block.
- Hit shaping by HitMargin and the untraced hit test helpers.
- Mouse driven anchor behaviour, and whether `Skin="NULL"` sets skin bit 3.
- DragDrop defaults per class, and Focusable and IsTabStop values not covered by
  [Button focus](sqwt-button-focus-recipient.md#plain-button-gates).
- What the desktop or world does with a point that no Window takes.
- Raise paths beyond those listed and the `0x00964940` skin bit caller.
- The list order and scan in `0x0092E2C0` for MoveFocus codes 7, 8 and 12.
- The neighbour each installed form gives for an arrow, which depends on
  arranged and clipped rectangles.
- The arrow behaviour of the TextBox family and KeyConfigControl KeyDown
  handlers, and the repeat cadence of a held pad direction.
- No live client behaviour was observed.

## Reproduction

1. Check the executable digest.
2. Read 88 bytes at `0x0091D818` and the dword table at `0x0091D760`, then the
   virtual offset of each arm. For names, find every call to `0x0097F6C0` and
   read the pushed literal, the id and routing byte stores and the descriptor
   in ECX.
3. Build a slot matrix from `config/ffxivgame.vtable_slots.jsonl` for the 72
   slot tables of InputElement, FrameworkElement, ButtonBase, ListBox,
   ListBoxItem, Window and DesktopWindow.
4. Disassemble `0x0091E980`, `0x0091E1C0`, `0x0091E360`, `0x0091D210`,
   `0x0091A4E0`, `0x0091AF80`, `0x00927890`, `0x00923090`, `0x00922E10`,
   `0x009238A0`, `0x00939E30`, `0x0093A410`, `0x0093A480`, `0x00930C20`,
   `0x0097F130`, `0x0097ECA0`, `0x0096ED00`, `0x0096EC00`, `0x0096ED40`,
   `0x009640B0`, `0x0092EB90`, `0x0092EA10`, `0x00936F70`, `0x0092E650`,
   `0x00402A30`, `0x00923100`, `0x009237D0`, `0x00923D10`, `0x0092A790`,
   `0x0092A810`, `0x00929980`, `0x0092A5F0` and `0x00932760`.
5. Read the Window setter arms at `0x009258EB..0x00925A50`. Property names come
   from calls to `0x009108E0`.
6. Read Window cells `0x0106A0E4` and `0x01069FF0`, then follow
   `0x00923DC0`, `0x00937CD0`, `0x0092A060`, `0x0093CC20`,
   `0x00912190`, `0x009231F0`, `0x00927910` and `0x00939AA0`.
   Follow the base constructor call at `0x0092471D` to the queue
   insertion and read the drain call and virtual dispatch.
   Check the group and order constructor calls, the float paths through
   `0x009244F0`, `0x0098A8B0` and `0x009B9320`, and the changed-property
   arm at `0x00923B15`.
7. Decode the cited markup, check sizes and hashes and read the cited lines.
8. For row 251 check the enabled range, column types and row span in the
   cited `key_config` resources. Follow the generator at
   `0x00551904..0x005519E6`, the parameter and flag gates, the ordinary
   MouseBinding construction and the context-0 collection. Disassemble
   `0x0091F4B0`, `0x009212A0`, `0x0094DB20`, `0x0094D8E0`,
   `0x00545780`, `0x00929100`, `0x0092D2FD..0x0092D35C` and
   `0x0091D030`. Read the cited dispatch cells from the PE sections.
9. For the GotKeyboardFocus route disassemble `0x0091E86A..0x0091E885`,
   `0x00930D20`, `0x0069CE70` and `0x00928053..0x00928099`, list cross
   references to `0x0135945C` and sweep `.text` for byte stores to `+0x17` of
   a base other than the stack.
10. For the directional search disassemble `0x0092E650`, `0x0092E2C0`,
    `0x0092C920`, `0x0092C540`, `0x0092AF70..0x0092B064`,
    `0x00939E30..0x00939E7C` and `0x00929DB0..0x00929EA3`. For the form
    census, decode every `.form` under `client/sqwt/widget` and count
    `KeyboardNavigation.DirectionalNavigation` by tag.
